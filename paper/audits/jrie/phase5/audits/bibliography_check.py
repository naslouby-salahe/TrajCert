"""Run from paper after latexmk. Reconcile links and refresh only Phase 5 citation locations."""
import json,re,hashlib,subprocess,csv
from pathlib import Path as P
p=P('audits/jrie')
d=p/'phase5/audits'
sources=json.loads((d/'bibliography_sources.json').read_text())
library=json.loads((p/'finalization/library.json').read_text())
docs={k:v for k,v in json.loads((p/'reference_manifest.json').read_text()).items() if v['usage']!='inactive'}
docs.update({v['key']:dict(v,version=v['access']) for v in json.loads((p/'journal_articles.json').read_text()) if v['usage']=='numbered'})
assert set(docs)==set(sources)
head=(p/'phase5/baseline/head').read_text().strip()
def base(f):return subprocess.check_output(['git','show',head+':paper/'+f]).decode()
def citations(read):
 loc={}
 def visit(f):
  for num,line in enumerate(read(f).splitlines(),1):
   for l in re.findall(r'\\input\{([^}]+)\}',line):visit(l+'.tex')
   for group in re.findall(r'\\cite\w*(?:\[[^\]]*\])*\{([^}]+)\}',line):
    for k in group.split(','):loc.setdefault(k,[]).append(f+':'+str(num))
   for k,v in sources.items():
    if 'arxiv' in v and 'arXiv:'+v['arxiv'][-1]+'v'+v['version'] in line:loc.setdefault(k,[]).append(f+':'+str(num))
 visit('main.tex')
 assert loc.keys()==sources.keys()
 return loc
loc=citations(base);current=citations(lambda f:P(f).read_text())
b=base('references.bib')
bib={s.split(',',1)[0].split('{')[-1]:'@'+s for s in b.split('@')[1:]}
bbl=base('main.bbl')
nums={k:i for i,k in enumerate(re.findall(r'\\bibitem\[.*?\]\{([a-zA-Z0-9]+)\}',bbl,re.S),1)}
assert len(nums)==len(bib)==38 and bib.keys()==nums.keys()
assert len(set(re.findall(r'doi\s*=\s*\{([^}]+)',b)))==32
assert len(set(re.findall(r'url\s*=\s*\{([^}]+)',b)))==6
for path,v in library.items():assert hashlib.sha256(P(path).read_bytes()).hexdigest()==v['sha256']
assert P('references.bib').read_text()==b
assert P('main.bbl').read_text()==bbl
pdf=set(subprocess.check_output(['pdfinfo','-url','main.pdf']).decode().lower().split())
rows=[]
for k in sorted(docs,key=lambda k:nums.get(k,99)):
 v=docs[k];s=sources[k]
 local=[f for f,r in library.items() if r['key']==k];status='reading copy'
 if k=='tsiatis2006':status='preface + chapter 6 preview only'
 if k=='osei':status='publisher abstract, closed full text'
 if k=='Wakili2025':local=['../data/raw/HITL-IoT/HITL-IoT_dataset.csv'];status='local CSV, MD5 matches Zenodo'
 version=v.get('version','')
 if k=='Wakili2025':version='Zenodo 17862334, CC BY 4.0 in DataCite'
 if k in bib:
  identity=' '.join(bib[k].split())
  url=re.search(r'(?:url|doi)\s*=\s*\{([^}]+)',bib[k])[1]
  assert url in bbl and s['source'].lower().endswith(url.lower())
  retr='No OpenAlex retraction flag or update found'
  if k=='Wakili2025':retr='DataCite version record, no replacement indicated'
  else:assert s.get('openalex_retracted',True if 'metadata' not in s else s['openalex_proceedings_search'][0][3]) is False
 else:
  version='arXiv:'+s['arxiv'][-1]+'v'+s['version']
  url='https://arxiv.org/abs/'+version.split(':')[1]
  names=s['authors'] if k!='skiredj2026' else ['Skiredj, Abdallah','Skiredj, Abderrahman','El Fallah Seghrouchni, Amal']
  identity=' / '.join(names)+' ('+str(s['publicationYear'])+'). '+s['titles'][0]['title']
  retr='Preprint, no successor or withdrawal located'
 claim=v['claim'].replace('Introduction and related work. ','').replace('Related work and sampling cost. ','')
 if k=='jiang2023':claim='B01. Theorem 3.2 binary normalized columns yield endpoint optimization. Definition 4.1 is the greatest entropy restriction still tightening bounds.'
 if k=='howard2021':claim='B02. General beta-binomial mixture, Proposition 7. Jeffreys mixing here is a specific choice.'
 if k=='cortinovis2026':claim='B03. Mixing distribution can affect size under prior-data conflict, sections 3–4.'
 if k=='skiredj2026':claim='B04. Proposition 2.2: interior feasibility boundary, honest termination probability at most twice the error level for absolute-error criterion.'
 assert (url if url.startswith('https:') else 'https://doi.org/'+url).lower() in pdf,url
 rows.append(['BIB-'+k,k,nums.get(k,'inline'),identity,s['source'],url,' | '.join(loc[k]),' | '.join(current[k]),claim,version,status,' | '.join(local),retr])
print(len(rows),sum(map(len,loc.values())),sum(map(len,current.values())))
with (d/'bibliography_audit.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['id','key','number','bibliographic_identity','metadata_source','identifier_or_url','baseline_citations','checked_citations','scope_and_evidence','local_version','access','local_paths_from_paper','update_screen']);w.writerows(rows)

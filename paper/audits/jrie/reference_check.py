from pathlib import Path
import json, hashlib, subprocess, requests, re, concurrent.futures, xml.etree.ElementTree as ET
d=Path("audits/jrie")
def read(f):return json.loads(Path(f).read_text())
def git(f):return subprocess.check_output(['git','show','83a03148bb8d0bef10a2357c95bd906ecaa08200:paper/'+f]).decode()
base=git('references.bib')
docs=read('audits/original_refs.json')
for k,v in read('audits/security_manifest.json').items():
 i=v['identifier']
 v.update(status='published',local=v['file'],verified_entry=next('@'+a.strip() for a in base.split('@') if '{'+k+',' in a),metadata_source=i if i.startswith('http') else 'https://api.crossref.org/works/'+i,claim=next(line.split('|')[2].strip() for line in Path('audits/security_references.md').read_text().splitlines() if line.startswith('| '+k+',')))
 docs[k]=v
for k,f,entry,url,src,claim,n in [
('bai2026','2026_Bai_SelectiveObservation.pdf','@article{bai2026,author={Bai, Siyang and Fang, Zheng and Chen, Jie},title={{Risk-Controlling Predictive Sets for Time-Series Events Under Selective Observation with Finite-Sample Guarantees}},journal={Axioms},year={2026},volume={15},number={9},pages={706},doi={10.3390/axioms15090706}}','https://api.crossref.org/works/10.3390/axioms15090706','https://mdpi-res.com/d_attachment/axioms/axioms-15-00706/article_deploy/axioms-15-00706.pdf','Assumptions 1 and 2, Theorem 1 and weighted estimator. Randomized audits give silent periods support. Weighting uses conditional ignorability and positivity.',29),
('chen2025','2025_Chen_SelectiveLabels.pdf','@inproceedings{chen2025,author={Chen, Jian and Li, Zhehao and Mao, Xiaojie},title={{Learning with Selectively Labeled Data from Multiple Decision-makers}},booktitle={Proceedings of the 42nd International Conference on Machine Learning},series={Proceedings of Machine Learning Research},volume={267},pages={8480--8519},year={2025},publisher={PMLR},url={https://proceedings.mlr.press/v267/chen25al.html}}','https://proceedings.mlr.press/v267/chen25al.html','https://raw.githubusercontent.com/mlresearch/v267/main/assets/chen25al/chen25al.pdf','Assumption 3.2, Section 5 and Theorem 5.2. Decision-maker assignment as instrument to bound label probabilities under selection, with implications for classification risk.',40)]:
 f=Path('references_pdf')/f
 docs[k]=dict(status='published',local=str(f),verified_entry=entry,metadata_source=url,claim=claim,version='publisher PDF',source=src,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),pages=n)
def fetch(url):
 try:
  r=requests.get(url,timeout=11)
  if r.status_code==429:
   import time
   time.sleep(3)
   r=requests.get(url,timeout=11)
  if r.ok: return r
  return r.status_code
 except Exception as e:return str(e)
def check(pair):
 k,v=pair
 url=v['metadata_source']
 if v.get('local'):
  f=Path(v['local']); assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256']
  if f.suffix=='.pdf':
   assert f.read_bytes()[:5]==b'%PDF-'
   assert int(re.search('Pages: +([0-9]+)',subprocess.check_output(['pdfinfo',f],stderr=subprocess.DEVNULL).decode(errors='ignore'))[1])==v['pages']
   t=subprocess.check_output(['pdftotext',f,'-'],stderr=subprocess.DEVNULL).decode(errors='ignore')
   v['text_length']=len(t)
  else:v['text_length']=len(''.join(ET.parse(f).getroot().itertext()))
 if 'api.' in url:
  doi=url.split('/',4)[-1]
  try:
   r=requests.head('https://doi.org/'+doi,timeout=9,allow_redirects=False)
   v['doi_resolution']=[r.status_code,r.headers.get('location')]
  except Exception as e:v['doi_resolution']=str(e)
 r=fetch(url)
 if isinstance(r,requests.Response):
  if 'crossref' in url:
   m=r.json()['message']; v['registry']={k:m.get(k) for k in ['title','container-title','published','published-print','volume','issue','page','article-number','DOI','type']}
   v['registry']['authors']=[a.get('given','')+' '+a.get('family','') for a in m.get('author',[])]
  elif 'datacite' in url:
   m=r.json()['data']['attributes'];v['registry']={k:m.get(k) for k in ['titles','publicationYear','doi','types','relatedIdentifiers','url']};v['registry']['authors']=[a['name'] for a in m['creators']]
  else:v['registry']=re.findall(r'<meta name="citation_[^>]+>',r.text,re.I) or re.findall(r'@(?:InProceedings|inproceedings).*?\n\}',r.text,re.S) or re.findall('<title>.*?</title>',r.text,re.S)
 else:v['registry_error']=r
 if 'arXiv.' in url:
  id=url.split('arXiv.')[-1];r=fetch('https://arxiv.org/abs/'+id)
  if isinstance(r,requests.Response):v['arxiv']=re.findall(r'<meta name="citation_[^>]+>',r.text,re.I)+re.findall(r'\[v\d+\].{0,80}',r.text)
  title=re.search(r'title *= *\{+(.+?)\}',v['verified_entry'],re.I)[1]
  r=fetch('https://api.crossref.org/works?query.title='+requests.utils.quote(title)+'&rows=3')
  if isinstance(r,requests.Response):v['query']=[[m.get('title'),m.get('DOI')] for m in r.json()['message']['items']]
  else:v['query_error']=r
 print(k,v.get('registry_error',''),str(v.get('doi_resolution',''))[:7],flush=True)
prior=d/'reference_manifest.json'
if prior.exists():
 for k,v in read(prior).items():
  if k in ('scharfstein1999','tsiatis2006','rotnitzky2001'):
   docs[k]=v
   if '--refresh' in __import__('sys').argv:v.pop('registry',None)
if prior.exists() and '--refresh' not in __import__('sys').argv:
 for k,v in read(prior).items():
  if v.get('registry'): docs[k]=v
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(check,[(k,v) for k,v in docs.items() if not v.get('registry')]))
bib=Path('references.bib').read_text()
for k,v in docs.items():
 if isinstance(v.get('registry'),list): v['registry']=[m for m in v['registry'] if not any(x in m for x in ['author_email','author_institution','citation_abstract"'])]
 if 'arxiv' in v:v['arxiv']=[m for m in v['arxiv'] if 'citation_abstract"' not in m]
 v['usage']='numbered' if '{'+k+',' in bib else 'text only' if 'arxiv' in v else 'inactive'
 if v['usage']=='inactive' and v.get('local') in read(d/'finalization/removed.json'):
  v['removed_local']=v.pop('local')
 if v.get('local'):
  assert hashlib.sha256(Path(v['local']).read_bytes()).hexdigest()==v['sha256']
 if v['usage']=='numbered':v['current_entry']=next('@'+a.strip() for a in bib.split('@') if '{'+k+',' in a)
 else:v.pop('current_entry',None)

source=[Path("main.tex"),*sorted(Path("sections").glob("*.tex"))]
for k,v in docs.items():
 v['locations']=[]
 for f in source:
  for number,line in enumerate(f.read_text().splitlines(),1):
   if any(k in g.split(',') for g in re.findall(r'\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}',line)) or ('arxiv' in v and v['metadata_source'].split('arXiv.')[-1] in line):v['locations'].append(f'{f}:{number}')
 if bool(v['locations'])!=(v['usage']!='inactive'):print('Review usage',k,v['locations'])
 if k=='Wakili2025':v['claim']='HITL-IoT review fields and reference release, corroborated by docs/audit/HITL-IoT Provenance Audit.md. Replay statistics are from TrajCert.'
print('Manifest',len(docs),'active',sum(v['usage']=='numbered' for v in docs.values()))
(d/'reference_manifest.json').write_text(json.dumps(docs,indent=2,ensure_ascii=False))

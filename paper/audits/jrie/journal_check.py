from pathlib import Path as P
import hashlib,json,re,subprocess
d=P('audits/jrie')
bib=P('references.bib').read_text()
m=json.loads((d/'journal_articles.json').read_text())
ref=json.loads((d/'reference_manifest.json').read_text())
use={'238':('talpini','Uncertainty and expert labelling. See active learning analysis and unknown classes.'),
'249':('yamashita','Distributed training of tree ensembles for IoT devices. Abstract and method.'),
'253':('islam','Vulnerability prioritization with model explanations. Abstract and prioritization method.'),
'272':('osei','Graph-based Bayesian intrusion uncertainty. Publisher abstract only. No performance claim.'),
'278':('acid','Trade-off in updating cyber-threat intelligence. Abstract and problem formulation.')}
issues={'238':'501--520','249':'9','253':'12','272':'9','278':'14'}
allhash=[]
for a in m:
 k=a['DOI'][-5:-2]
 assert a['status']==200
 a['source']='https://link.springer.com/article/'+a['DOI']
 a['publication']='published'
 a['usage']='screened'
 a['access']='publisher abstract'
 if a.get('path') in json.loads((d/'finalization/removed.json').read_text()):
  a['removed_local']=a.pop('path')
 if 'path' in a:
  p=P(a['path'])
  assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
  assert a['DOI'] in subprocess.check_output(['pdftotext',p,'-']).decode()
  a['access']='publisher PDF'
  a['download']='https://link.springer.com/content/pdf/'+a['DOI']+'.pdf'
  allhash.append(a['sha256'])
 if k not in use:continue
 key,claim=use[k]
 entry=bib.split('@article{'+key+',')[1].split('\n}')[0]
 for x in (a['title'][0],a['DOI'],'volume = {'+a['volume']+'}','number = {'+a['issue']+'}','pages = {'+issues[k]+'}',' and '.join(i['family']+', '+i['given'] for i in a['author'])):assert x in entry,x
 a.update(key=key,claim=claim,usage='numbered',pages_or_article=issues[k],locations=['sections/related_work.tex:'+str(i) for i,l in enumerate(P('sections/related_work.tex').read_text().splitlines(),1) if r'\cite{'+key+'}' in l])
 assert a['locations']
allhash.extend(a['sha256'] for a in ref.values() if a.get('local'))
allhash.append(ref['tsiatis2006']['preview']['sha256'])
assert len(allhash)==len(set(allhash))==41
assert set(re.findall(r'@\w+\{([^,]+),',bib))=={a['key'] for a in m if a['usage']=='numbered'}|{k for k,a in ref.items() if a['usage']=='numbered'}
(d/'journal_articles.json').write_text(json.dumps(m,indent=2))
print('11 journal records, 5 cited, 4 publisher PDFs, 41 unique local reading copies overall')

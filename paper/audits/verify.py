from pathlib import Path as P
import re,json,subprocess,sys
from check import sha
rev=json.loads(P('audits/progress.json').read_text())['baseline']
base=json.loads(P('audits/baseline_manifest.json').read_text())
assert not subprocess.call(['sha256sum','--quiet','-c','audits/research.sha256'])
for p,h in base.items():
 if not p.startswith('paper/') or p.startswith(('paper/scripts','paper/figures')):
  assert sha(P('..')/p)==h,p
assert not subprocess.check_output(['git','status','--porcelain','--','..',':!paper',':!./*']), 'Check status outside paper'
def old(p):return subprocess.check_output(['git','show',rev+':paper/'+str(p)]).decode()
def canon(s):
 for t in [r'\qed',r'\allowbreak',r'\notag',r'\nonumber',r'\displaystyle',r'\begin{aligned}',r'\end{aligned}',r'\begin{gathered}',r'\end{gathered}',r'\\',r'&',r'\quad',r'\qquad',r'\,',r'\!',r'\;']:
  s=s.replace(t,'')
 return re.sub(r'\s+','',s).replace('regionhasrisk','regionhaverisk').replace('infty).','infty),')
def blocks(s):
 return [canon(m[0]) for m in re.finditer(r'\\begin\{(theorem|corollary|proposition|proof|tabular|tikzpicture)\}.*?\\end\{\1\}',s,re.S)]
def displays(s):
 return [canon(m[0]) for m in re.finditer(r'\\\[.*?\\\]|\\begin\{(equation|align\*)\}.*?\\end\{\1\}',s,re.S)]
paths=sorted(P('sections').glob('*.tex'))
for fn in blocks,displays:
 original=[m for p in paths for m in fn(old(p))]
 current=[m for p in paths for m in fn(p.read_text())]
 for m in original:
  if m not in current:print('Investigate',m[:110])
 assert sorted(original)==sorted(current)
 print(fn.__name__,len(original),'match')
for p in paths:
 if p.stem not in ['results','appendix','threshold','inference','limits','identification','discussion']:continue
 def math(s):return [canon(m[0]) for m in re.finditer(r'\$[^$]+\$',s)]
 combined=' '.join(f.read_text() for f in paths)
 missing=set(math(old(p)))-set(math(combined))
 print(p,'inline math to check',missing) if missing else None
print('Tracked external files, figures, scripts, research SHA-256 and Git scope passed')
src='\n'.join(p.read_text() for p in paths+[P('main.tex')])
keys=re.findall(r'@\w+\{([^,]+),',P('references.bib').read_text())
cit={k for g in re.findall(r'\\cite(?:\[.*?\])?\{(.*?)\}',src) for k in g.split(',')}
assert set(keys)==cit and len(keys)==len(cit),(set(keys)^cit)
print(len(cit),'unique cited records')
from collections import Counter
def values(s):return Counter(re.findall(r'\d+(?:\.\d+)?|\.\d+',re.sub(r'\\(?:label|ref)\{[^}]+\}','',s)))
ev=[P('sections/'+p+'.tex') for p in ('results','appendix')]
before=values(' '.join(map(old,ev)))
after=values(' '.join(p.read_text() for p in ev))
print('Evaluation and appendix numeric tokens removed',before-after,'added',after-before)
assert not before-after
docs=[]
for registry in ['original_refs','security_manifest']:
 for k,v in json.loads(P('audits/'+registry+'.json').read_text()).items():
  if k=='Wakili2025':continue
  path=P(v.get('local') or v['file'])
  assert sha(path)==v['sha256'],k
  docs.append(sha(path))
assert len(docs)==len(set(docs))==32
print('32 unique reference document hashes match')
if 'pdf' in sys.argv:
 pdf=subprocess.check_output(['qpdf','--json','main.pdf']).decode()
 bib=P('references.bib').read_text()
 for doi in re.findall(r'doi = \{([^}]+)',bib):assert 'https://doi.org/'+doi in pdf,doi
 for url in re.findall(r'url = \{([^}]+)',bib)+re.findall(r'\\(?:href|url)\{(https.*?)}',src.replace(r'\url{https://doi.org/#1}','')):assert url in pdf,url
 assert set(re.findall(r'\\bibitem\{([^}]+)',P('main.bbl').read_text()))==cit
 print('Reference list and external PDF destinations match sources')

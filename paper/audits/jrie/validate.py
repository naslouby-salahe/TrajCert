from pathlib import Path as P
import re,json,hashlib,subprocess,zipfile,collections,csv
d=P('audits/jrie')
def run(*args):return subprocess.check_output(args)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def read(f):return json.loads(P(f).read_text())
b=read(d/'baseline_manifest.json')
files=sorted(P('sections').glob('*.tex'))
src='\n'.join(p.read_text() for p in [P('main.tex')]+files)
bib=P('references.bib').read_text()
def canon(s):
 s=s.replace(r'\bar\rho','B').replace(r'For $q\le\beta<a+c$, a change','A change').replace('In the remaining range $q\\le\\beta<a+c$, the certifying budgets form the interval','If $q\\le\\beta<a+c$, then the set of certifying budgets is given by')
 for name,base in [(r'I_\theta','X'),('I_a','A'),('I_b','B'),('I_c','C'),('I_u','W')]:s=s.replace(name,base)
 if 'ID & Law &' in s:
  s=re.sub(r'(?m)^(?:ID|\d+) & ','',s).replace('@{}rlrrrrr@{}','@{}lrrrrr@{}')
 if r'Quantity & Operational meaning' in s:
  s=re.sub(r'(?m)^\$(T,H|\\beta,\\delta)\$ & .*',lambda m:m[1],s)

 for t in [r'\qed',r'\allowbreak',r'\notag',r'\nonumber',r'\displaystyle',r'\begin{aligned}',r'\end{aligned}',r'\begin{gathered}',r'\end{gathered}',r'\\',r'&',r'\quad',r'\qquad',r'\,',r'\!',r'\;']:
  s=s.replace(t,'')
 s=re.sub(r'(?<![\d.])\.(?=\d)','0.',s)
 s=s.replace(r'At $\rho=\tau$ it is','At equality it is')
 return re.sub(r'\s+','',s).replace('regionhasrisk','regionhaverisk').replace('infty).','infty),').replace(r'\omega_', 'w_').replace(r'\pi_', 'q_')
def blocks(s,k):
 rx=r'\\begin\{('+k+r')\}.*?\\end\{\1\}'
 if k=='DISPLAY':rx=r'\\\[.*?\\\]|\\begin\{(equation|align\*)\}.*?\\end\{\1\}'
 return collections.Counter(canon(m[0]) for m in re.finditer(rx,s,re.S))
final=read(d/'finalization/baseline_manifest.json')
for rev in [b['original'],b['initial'],final['revision']]:
 def old(p):return run('git','show',rev+':paper/'+str(p))
 original='\n'.join(old(p).decode() for p in files)
 for f in [*P('figures').glob('*.pdf'),*P('scripts').glob('*.py')]:
  assert f.read_bytes()==old(f),f
 print(rev,'figure assets and scripts agree')
 for k in ['theorem|proposition|corollary','proof','DISPLAY','tikzpicture','tabular']:
  orig=blocks(original,k);now=blocks(src,k)
  print(k,orig.total(),now.total(),'recheck',[(v[:68]) for v in orig-now])
  if k in ['theorem|proposition|corollary','tikzpicture','tabular']:assert not orig-now
  if k=='proof':assert now.total()==10 and orig.total()==9
  if rev==final['revision']:assert not orig-now,(k,orig-now)
for f,h in b['files'].items():
 if f.startswith('figures/'):assert sha(f)==h
for f,h in read('audits/baseline_manifest.json').items():
 if not f.startswith('paper/') or f.startswith(('paper/scripts','paper/figures')):assert sha(P('..')/f)==h
assert not run('git','--no-optional-locks','status','--porcelain','--','..',':!./*')
with zipfile.ZipFile(d/'sn.zip') as z:
 for f in P('template').glob('sn-*'):
  assert f.read_bytes()==z.read(next(n for n in z.namelist() if n.endswith('/'+f.name)))
print('Official template byte match. Git scope and historical protected files pass.')
a=re.search(r'\\abstract\{(.*)\}',src)[1]
k=re.search(r'\\keywords\{(.*)\}',src)[1].split(',')
print('Abstract',len(a.split()),'keywords',len(k))
assert 150<=len(a.split())<=250 and 4<=len(k)<=6
keys=re.findall(r'@\w+\{([^,]+),',bib)
cit={k for g in re.findall(r'\\cite(?:\[.*?\])?\{(.*?)\}',src) for k in g.split(',')}
aux=P('main.aux').read_text()
nums=dict(re.findall(r'\\bibcite\{([^}]+)\}\{\{(\d+)\}',aux))
assert set(keys)==cit==set(nums) and len(keys)==len(cit)==38
assert sorted(map(int,nums.values()))==list(range(1,39))
assert P('main.bbl').read_text().count(r'\bibitem[')==38
assert re.search(r'\\newlabel\{thm:cost\}\{\{5\.3\}',aux)
assert len(set(re.findall(r'\\newlabel\{tab:.*?\}\{(table\.[^}]+)\}',aux)))==4
t=run('pdftotext','-layout','main.pdf','-').decode()
assert not re.search(r'(?i)AI disclosure|OpenAI|Codex|artificial intelligence tools|manuscript preparation tools|\.py\b|873c0de|eeb5afa|ce8d86d|IJIS|EJS\b|\?\?',t)
assert 'https://github.com/naslouby-salahe/TrajCert' in t
j=run('qpdf','--json','main.pdf').decode()
dois=re.findall(r'\bdoi\s*=\s*\{([^}]+)',bib)
urls=re.findall(r'\burl\s*=\s*\{([^}]+)',bib)
assert len(set(dois+urls))==38
for u in ['https://doi.org/'+v for v in dois]+urls+re.findall(r'\\(?:href|url)\{(https.*?)}',src)+['https://orcid.org/'+v for v in re.findall(r'\\orcidlink\{([^}]*)\}',src)]: assert u in j,u
print('PDF',len(json.loads(j)['pages']),'pages,',len(dois),'DOIs,',len(urls),'proceedings URLs, 3 ORCIDs, GitHub and 4 preprint anchors')
assert 12<=len(json.loads(j)['pages'])<=40
print(run('qpdf','--check','main.pdf').decode())
log=P('main.log').read_text()
assert not re.search(r'Overfull|Warning:|warning \(|Missing character|undefined references|^!',log,re.M)
print('Underfull boxes',log.count('Underfull'))
assert 'Warning--' not in P('main.blg').read_text()
assert all('yes' in l.split()[-5] for l in run('pdffonts','main.pdf').decode().splitlines()[2:])
print('All fonts embedded. Source, PDF and asset digests')
for p in [*files,P('main.tex'),P('main.pdf'),P('references.bib'),P('main.bbl'),*P('figures').glob('*.pdf'),*P('template').glob('sn-*')]:print(sha(p),p)

assert bib.startswith(run('git','show',final['revision']+':paper/references.bib').decode().rstrip())
assert re.search(r'\\newlabel\{eq:rate\}\{\{7\}',aux)
assert re.findall(r'\\newlabel\{eq:[^}]+\}\{\{(\d+)\}',aux)==list('12345678')
assert not any(x in src+t for x in ['0.00387','0.11063','0.60703','four-band strong contrast at 5,000','all endpoint cases at 20,000','search stopped at its node limit'])
assert '0.01352' in t and 'All splits were interior' in src
assert all(t.count('RQ'+str(i))==1 for i in (1,2,3))
assert 'naslouby.salaheddine5576.doc@uhp.ac.ma' in t and 'gmail.com' not in t
assert all(k in nums for k in ('safe2024','tsiatis2006','rotnitzky2001','scharfstein1999','Wakili2025'))
for k,n in [('prop:eventual','6.3'),('prop:search','6.4'),('sec:costcheck','A.3'),('tab:laws','A1'),('tab:powerall','A2')]:assert '\\newlabel{'+k+'}{{'+n+'}' in aux
assert 'Remark 4.3' in t
for p in [P('main.tex'),*files]:
 old=run('git','show',final['revision']+':paper/'+str(p)).decode()
 if p.name=='main.tex':
  assert old[old.index(r'\title['):old.index(r'\abstract{')].replace('naslouby.salahe@gmail.com','naslouby.salaheddine5576.doc@uhp.ac.ma')==p.read_text().split(r'\abstract{')[0].split(r'\begin{document}'+'\n')[1]
 if p.stem=='identification':
  assert old[old.index('The nesting property'):old.index('A population certificate')].strip() in src
 if p.stem=='threshold':assert old[old.index('To see convergence,'):].strip() in src
 if p.stem=='results':assert old[old.index('At risk at least'):old.index(r'\subsection{What can')].strip() in P('sections/appendix.tex').read_text()
 if p.stem=='discussion':
  assert old[old.index(r'\subsection{Local assurance'):old.index(r'\section{Conclusion}')] in p.read_text()
  assert old[old.index(r'\subsection*{Code and data availability}'):]==p.read_text()[p.read_text().index(r'\subsection*{Code and data availability}'):]
flat=re.sub(r'\s+','',run('pdftotext','-raw','main.pdf','-').decode())
for k,(u,status,dest) in read(d/'finalization/resolution.json').items():
 assert status in (200,301,302,303,307,308)
 assert u in j
 if u not in flat: print('check printed link',k,u)
print('All original formal results, displays, diagrams and proof bodies retained from 23-page baseline. New proposition numbered 6.3.')

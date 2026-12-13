from pathlib import Path as P
import json,hashlib,re,sys
d=P(__file__).parent
a=d.parent
read=lambda p:json.loads(p.read_text())
items=read(a/'reference_manifest.json')
journal=read(a/'journal_articles.json')
src='\n'.join(f.read_text() for f in [P('main.tex'),*P('sections').glob('*.tex')])
bib=P('references.bib').read_text()
keys=set(re.findall(r'@\w+\{([^,]+),',bib))
cited={k for g in re.findall(r'\\cite(?:\[.*?\])?\{(.*?)\}',src) for k in g.split(',')}
assert keys==cited==set(read(d/'resolution.json')) and len(keys)==38
active={};removed={};lib=P('references_pdf')
for k,v in [*items.items(),*((v.get('key'),v) for v in journal)]:
 path=v.get('local') or v.get('path')
 if not path:continue
 p=P(path)
 assert p.parent==lib and not p.is_symlink() and p.resolve().parent==lib.resolve() and not lib.is_symlink()
 intext=re.search(r'arXiv(\d+\.\d+v\d+)',p.name)
 if k in cited or (intext and 'arXiv:'+intext[1] in src):
  active[str(p)]=dict(key=k,sha256=v['sha256'],usage=v['usage'])
 else:
  assert v['usage'] in ['inactive','screened'] and v['DOI' if 'DOI' in v else 'identifier'] not in src+bib
  removed[str(p)]=v['sha256']
preview=items['tsiatis2006']['preview']
active[preview['local']]=dict(key='tsiatis2006',sha256=preview['sha256'],usage='chapter preview')
assert len(active)==41 and len(set(x['sha256'] for x in active.values()))==41
assert sum(x['usage']=='text only' for x in active.values())==4
assert keys-{x['key'] for x in active.values()}=={'osei','Wakili2025'}
for name,row in active.items():assert hashlib.sha256(P(name).read_bytes()).hexdigest()==row['sha256']
if removed:
 assert len(removed)==5
 for name,h in removed.items():
  if P(name).exists():assert hashlib.sha256(P(name).read_bytes()).hexdigest()==h
 (d/'removed.json').write_text(json.dumps(removed,indent=2))
 if '--clean' in sys.argv:
  for name in removed:P(name).unlink(missing_ok=True)
assert set(str(p) for p in lib.iterdir())==set(active)
(d/'library.json').write_text(json.dumps(active,indent=2))
print(len(active),'verified. Four inline references and 36 numbered works including two separate Tsiatis excerpts.')

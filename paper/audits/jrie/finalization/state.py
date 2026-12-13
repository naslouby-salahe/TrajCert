from pathlib import Path as P
import json,hashlib,subprocess,sys
d=P(__file__).parent
def h(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def save(p,o):
 f=d/p;t=f.with_suffix('.tmp');t.write_text(json.dumps(o,indent=2));t.replace(f)
f=d/'progress.json'
def snap():return {str(p):h(p) for g in 'main.tex main.bbl main.pdf sections/*.tex references.bib figures/* template/* scripts/*.py latexmkrc references_pdf/* README.md'.split() for p in P().glob(g) if p.is_file()}
if not f.exists():
 old=json.loads((d.parent/'progress.json').read_text())
 base=dict(revision=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),prior=old['original'],initial_status='clean',files=snap())
 print('prior checkpoint changes',[k for k,v in old['checkpoint'].items() if h(k)!=v])
 if not (d/'baseline_manifest.json').exists():save('baseline_manifest.json',base)
 a={'id':'TrajCert-JRIE-finalization-20261213','phases':{f'F{i:02}':'PENDING' for i in range(24)}}
else:a=json.loads(f.read_text())
for i in range(int(sys.argv[1])+1):a['phases'][f'F{i:02}']='VERIFIED'
a.update(next=sys.argv[2],files=snap(),submission_ready=False)
save('progress.json',a)
(d/'STATE.md').write_text('# '+a['id']+'\n\n'+a['next']+'\n\nCheck progress.json and working tree before resuming. Baseline in baseline_manifest.json. Use the parent JRIE records as historical evidence. Never rerun research or reinstall the former reference library.\n')

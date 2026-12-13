from pathlib import Path as P
import hashlib,json,sys,subprocess
a=P('audits')
def save(f,v):
 t=a/(f+'.tmp');t.write_text(v);t.replace(a/f)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def state(i,next):
 d=dict(campaign='TrajCert-IJIS-20261213',baseline='576cd1aa03c1a2e6e3e66c0222fe2bf16f826f71',original_status='clean',entry='paper/main.tex',phases={f'P{k:02} '+v:('VALIDATED' if k<=i else 'IN_PROGRESS' if k==i+1 else 'PENDING') for k,v in enumerate('recovery baseline reading journal positioning search references opening related mathematics evaluation discussion coherence integrity migration cleanup compile visual compliance review final-integrity delivery repository report'.split())},last=i,next=next,concerns='Cap validity, selected replay, stability and transfer. See audit notes for qualifications.',checkpoint={str(p):sha(p) for p in [*P('sections').glob('*tex'),P('main.tex'),P('references.bib'),P('main.pdf')]})
 save('progress.json',json.dumps(d,indent=2));save('CAMPAIGN_STATE.md','# TrajCert IJIS 20261213\n\nSee progress.json for section status and hashes. Original clean revision is recoverable via git show REV:paper/PATH. Last checkpoint P%02d. Next action — %s\n'%(i,next))
if __name__=='__main__':
 if sys.argv[1]=='base':
  assert not (a/'baseline_manifest.json').exists()
  paths=subprocess.check_output('git -C .. ls-files -z'.split()).decode().strip('\0').split('\0')
  m={p:sha(P('..')/p) for p in paths if (P('..')/p).is_file()}
  save('baseline_manifest.json',json.dumps(m,indent=2))
  save('protected_content_manifest.json',json.dumps({p:h for p,h in m.items() if p.startswith(('paper/figures','paper/sections','paper/main','paper/scripts','src/','results/','configs/','tests/'))},indent=2));state(1,'Read all sources and portfolio')
 else:state(int(sys.argv[1]),sys.argv[2])

import json,hashlib,sys,pathlib as p
d=p.Path('audits/jrie')
def save(name,obj):
 f=d/name
 f.with_suffix('.tmp').write_text(json.dumps(obj,indent=2));f.with_suffix('.tmp').replace(f)
def hashes(patterns):
 return {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for g in patterns.split() for f in p.Path().glob(g) if f.is_file()}
f=d/'progress.json'
if not f.exists():
 a=dict(campaign='TrajCert-JRIE-20261213',original='576cd1aa03c1a2e6e3e66c0222fe2bf16f826f71',initial='83a03148bb8d0bef10a2357c95bd906ecaa08200',git_status='clean',phases={f'P{i:02}':'PENDING' for i in range(31)})
 save('baseline_manifest.json',dict(a,files=hashes('main.* sections/* template/* references.bib latexmkrc README.md figures/*')))
else:a=json.loads(f.read_text())
for i in sys.argv[1].split(','):a['phases']['P'+i.zfill(2)]='VALIDATED'
a.update(next=sys.argv[2],checkpoint=hashes('main.tex main.pdf main.bbl sections/*.tex references.bib template/* latexmkrc figures/*'))
save('progress.json',a)
(d/'CAMPAIGN_STATE.md').write_text('# '+a['campaign']+'\n\n'+a['next']+'\n\nCheck progress.json and Git changes before resuming. Preserve both baseline revisions. Reopen downstream checks on changed hashes. Research inventory in protected.sha256 (run from paper).\n')

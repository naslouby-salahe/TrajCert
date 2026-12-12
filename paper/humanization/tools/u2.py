#!/usr/bin/env python3
"""Campaign-2 tooling: fine-grained prose units, jobs (Phrasly requests), gates, integration, coverage.
Commands:
  units                       list every eligible prose unit with current status
  show UNIT                   print baseline/current text with sentence numbers
  prep JOB SPEC [SPEC..] [-a N]   SPEC = unit or unit:i-j (sentence range). Writes requests2/JOB.aN.txt
  ingest JOB N                restore response (responses2/JOB.aN.txt) to LaTeX candidate and print gate diffs
  accept JOB N EDITS.json     apply surgical edits, gate, write accepted2/JOB.json
  integrate JOB               replace spans in the live files
  retain JOB "reason"         record retained original with reason
  coverage                    per-file coverage table
"""
import re, sys, json, os, hashlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER=os.path.dirname(ROOT)
BASEDIR=ROOT+'/baseline/'
LEDGER=ROOT+'/ledger.json'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_src=open(ROOT+'/tools/build_manifest.py').read().replace("\nmain()\n","\n")
_ns={'__file__':ROOT+'/tools/build_manifest.py'}; exec(_src,_ns)
FILES=_ns['FILES']; segments=_ns['segments']; preproc=_ns['preproc']
OLD=json.load(open(ROOT+'/manifest.json'))
OLD=OLD['segments'] if isinstance(OLD,dict) else OLD
NONPROSE={'main-001','main-004','main-008'}   # preamble, title, MSC/keywords: kept verbatim (not prose)
ENV=re.compile(r'^(\\begin\{(\w+)\}(?:\[[^\]]*\])?(?:\\label\{[^}]*\})?)\s*(.*?)\s*(\\end\{\2\})\s*$',re.S)
DISP=re.compile(r'\\\[.*?\\\]|\\begin\{(equation|align|gather)\*?\}.*?\\end\{\1\*?\}',re.S)
def h(s): return hashlib.sha256(s.encode()).hexdigest()
def read(path): return open(path).read()
def seg_texts(base=False):
    out={}
    for f in FILES:
        t=preproc(f,read((BASEDIR if base else PAPER+'/')+f)); out[f]=[s[1] for s in segments(t)]
    return out
def units():
    """eligible prose units derived from the immutable baseline segmentation; 'cur' read from live files"""
    B=seg_texts(True); C=seg_texts(False); U=[]
    for s in OLD:
        f,i,k=s['file'],s['seg'],s['kind']
        if s['id'] in NONPROSE or k=='struct': continue
        a=B[f][i]; c=C[f][i]
        if k in('prose','item'):
            U.append(dict(id=s['id'],file=f,seg=i,kind='para',a=a,cur=c,old=s['status']))
        elif k=='prot':
            m=ENV.match(a)
            if m and m.group(2) in('theorem','proposition','corollary','lemma','proof'):
                mc=ENV.match(c); U.append(dict(id=s['id'],file=f,seg=i,kind='env',a=m.group(3),cur=mc.group(3),old=s['status']))
            for j,cp in enumerate(caption_spans(a)):
                cc=caption_spans(c)[j]
                U.append(dict(id=s['id']+f'.cap{j+1}',file=f,seg=i,kind='caption',a=cp,cur=cc,old=s['status']))
    return U
def caption_spans(t):
    out=[]; k=0
    while True:
        j=t.find('\\caption{',k)
        if j<0: break
        d=0; p=j+len('\\caption{')-1
        for q in range(p,len(t)):
            if t[q]=='{': d+=1
            elif t[q]=='}':
                d-=1
                if d==0: out.append(t[p+1:q]); k=q; break
    return out
# ------------------------------------------------------------------ request preparation
def mask_math(t):
    m=[]
    def f(x): m.append(x.group(0)); return '\x01%d\x01'%(len(m)-1)
    t=DISP.sub(f,t); t=re.sub(r'(?<!\\)\$[^$]*\$',f,t); return t,m
def unmask(t,m): return re.sub(r'\x01(\d+)\x01',lambda x:m[int(x.group(1))],t)
def sentences(t):
    """split into sentence strings that concatenate (with whitespace) to t; math/display atomic"""
    tm,m=mask_math(t)
    parts=re.split(r'(?<=[.?!])(?:\)|\'\')?(\s+)(?=[A-Z\\\x01\[(])',tm)
    out=[];pos=0
    # re-join keeping separators out
    sent=[];buf=''
    for i,p in enumerate(parts):
        if i%2==0: sent.append(p)
    return [unmask(s,m) for s in sent]
def span_text(unit_text,rng):
    ss=sentences(unit_text)
    if not rng: return unit_text,ss
    a,b=rng; chunk=ss[a-1:b]
    # exact substring from unit text: locate first and last
    s0=unit_text.index(chunk[0]); e=unit_text.index(chunk[-1],s0)+len(chunk[-1])
    return unit_text[s0:e],ss
LINK=re.compile(r'\\href\{[^}]*\}\{((?:[^{}]|\{[^{}]*\})*)\}')
def to_request(tex):
    mp={'eq':[],'cite':[],'ref':[],'emph':[],'link':[],'tt':[],'thou':[]}
    t=re.sub(r'^\\item\s*','',tex)
    def deq(m): mp['eq'].append(m.group(0)); return '[EQ%d]'%len(mp['eq'])
    t=DISP.sub(deq,t)
    def citerep(m):
        mp['cite'].append(m.group(0)); opt=m.group(2); keys=m.group(3).replace(' ','')
        return ('~' if m.group(1) else '')+'[cite:%s%s]'%(keys,('|'+opt.replace('~',' ')) if opt else '')
    t=re.sub(r'(~?)\\cite(?:\[([^\]]*)\])?\{([^}]*)\}',citerep,t)
    t=re.sub(r'(~?)\\(ref|eqref)\{([^}]*)\}',lambda m:(mp['ref'].append(m.group(0)) or ('~' if m.group(1) else '')+'[%s:%s]'%(m.group(2),m.group(3))),t)
    t=re.sub(r'\\url\{([^}]*)\}',lambda m:(mp['link'].append(m.group(0)) or '[url%d]'%len(mp['link'])),t)
    def hl(m):
        mp['link'].append(m.group(0)); inner=re.sub(r'\\texttt\{([^}]*)\}',r'\1',m.group(1)); return '[link%d: %s]'%(len(mp['link']),inner)
    t=LINK.sub(hl,t)
    t=re.sub(r'\\texttt\{([^}]*)\}',lambda m:(mp['tt'].append(m.group(0)) or m.group(1)),t)
    t=re.sub(r'\\emph\{([^{}]*)\}',lambda m:(mp['emph'].append(m.group(1)) or '*'+m.group(1)+'*'),t)
    for n in re.findall(r'\d\{,\}\d{3}',t): mp['thou'].append(n)
    t=t.replace('{,}',',')
    t=t.replace('\\%','%').replace('``','"').replace("''",'"')
    t=re.sub(r'\n\s*','\n',t).strip(); t=re.sub(r'(?<!\n)\n(?!\n)',' ',t)
    return t,mp
def from_response(resp,mp):
    t=resp.strip(); _mm=[]
    t=re.sub(r'(?<!\\)\$[^$]*\$',lambda m:(_mm.append(m.group(0)) or '\x00%d\x00'%(len(_mm)-1)),t)
    t=re.sub(r'\*([^*\n]+)\*',lambda m:'\\emph{%s}'%m.group(1),t)
    t=re.sub(r'\x00(\d+)\x00',lambda m:_mm[int(m.group(1))],t)
    def citeback(m):
        body=m.group(2); key,_,opt=body.partition('|'); key=key.replace(' ','')
        return '~\\cite%s{%s}'%(('['+opt.strip().replace('Theorem ','Theorem~').replace('Definition ','Definition~')+']') if opt else '',key)
    t=re.sub(r'(\s?)~?\[cite:\s*([^\]]*)\]',citeback,t)
    t=re.sub(r'(\s?)~?\[(ref|eqref):([^\]]*)\]',lambda m:'~\\%s{%s}'%(m.group(2),m.group(3).strip()),t)
    t=re.sub(r'(\[EQ\d+\])\s*[.,;]',r'\1',t)
    t=re.sub(r'\s*(\[EQ\d+\])\s*',r' \1 ',t)
    for n,eq in enumerate(mp['eq'],1): t=t.replace(' [EQ%d] '%n,'\n'+eq+'\n').replace('[EQ%d]'%n,'\n'+eq+'\n')
    for n in mp['thou']: t=t.replace(n.replace('{,}',','),n)
    for n,l in enumerate(mp['link'],1):
        mm=LINK.match(l)
        if mm:
            def lk(x,l=l):
                url=re.match(r'\\href\{([^}]*)\}',l).group(1); txt=re.sub(r'\b([0-9a-f]{7})\b',lambda y:'\\texttt{%s}'%y.group(1),x.group(1).strip())
                return '\\href{%s}{%s}'%(url,txt)
            t=re.sub(r'\[link%d:\s*([^\]]*)\]'%n,lk,t)
        else: t=t.replace('[url%d]'%n,l)
    for l in mp['tt']:
        inner=re.match(r'\\texttt\{([^}]*)\}',l).group(1)
        if inner in t and l not in t: t=t.replace(inner,l)
    t=re.sub(r'(?<!\\)%','\\%',t)
    t=re.sub(r'"([^"]*)"',lambda m:'``'+m.group(1)+"''",t)
    return t
def canon(m):
    m=re.sub(r'\s+','',m)
    for a,b in [('\\leqslant','\\le'),('\\leq','\\le'),('\\geqslant','\\ge'),('\\geq','\\ge'),('\\dots','\\ldots'),('\\cdots','\\ldots'),('\\neq','\\ne'),('\\mathrm{','\\mathrm{')]: m=m.replace(a,b)
    return m
def fix_math(b,a):
    am=re.findall(r'(?<!\\)\$[^$]*\$',a); aset=set(am); cmap={}
    for x in am: cmap.setdefault(canon(x),x)
    def rep(m):
        x=m.group(0)
        if x in aset: return x
        return cmap.get(canon(x),x)
    return re.sub(r'(?<!\\)\$[^$]*\$',rep,b)
def stats(tex):
    s={}
    tex=tex.replace('{,}',',')
    s['math']=sorted(re.findall(r'(?<!\\)\$[^$]*\$',tex))
    s['disp']=sorted(re.sub(r'\s+','',m.group(0)) for m in DISP.finditer(tex))
    s['cite']=sorted(re.findall(r'\\cite(?:\[[^\]]*\])?\{[^}]*\}',tex))
    s['ref']=sorted(re.findall(r'\\(?:ref|eqref)\{[^}]*\}',tex))
    s['link']=sorted(re.findall(r'\\(?:href|url)\{[^}]*\}',tex))
    s['nums']=sorted(re.findall(r'\d[\d.,]*\d|\d',re.sub(r'\\(?:ref|eqref|cite|href|url)(?:\[[^\]]*\])?\{[^}]*\}','',re.sub(r'(?<!\\)\$[^$]*\$','',tex))))
    return s
def gate(a,c):
    sa,sc=stats(a),stats(c); bad=[]
    for k in sa:
        if sa[k]!=sc[k]: bad.append((k,[x for x in sa[k] if x not in sc[k]][:10],[x for x in sc[k] if x not in sa[k]][:10]))
    return bad
# ------------------------------------------------------------------ ledger
def led():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {'jobs':{},'retained':{},'exceptions':{}}
def save(l):
    tmp=LEDGER+'.tmp'; json.dump(l,open(tmp,'w'),indent=1); os.replace(tmp,LEDGER)
def parse_spec(sp):
    u,_,r=sp.partition(':')
    rng=None
    if r:
        a,_,b=r.partition('-'); rng=(int(a),int(b or a))
    return u,rng
def unit_by_id(i): return next(u for u in units() if u['id']==i)
def prep(job,specs,att=1):
    U={u['id']:u for u in units()}; l=led(); j=l['jobs'].setdefault(job,{'spans':[],'attempts':{}})
    if not j['spans']:
        for sp in specs:
            u,rng=parse_spec(sp); txt,_=span_text(U[u]['cur'],rng)
            j['spans'].append({'unit':u,'rng':rng,'a':txt,'a_base_unchanged':txt in U[u]['a']})
    parts=[to_request(s['a']) for s in j['spans']]
    req='\n\n'.join(p[0] for p in parts)
    os.makedirs(ROOT+'/requests2',exist_ok=True)
    open(f'{ROOT}/requests2/{job}.a{att}.txt','w').write(req)
    json.dump([p[1] for p in parts],open(f'{ROOT}/requests2/{job}.a{att}.map.json','w'))
    j['attempts'].setdefault(str(att),{})['request_sha']=h(req); j['attempts'][str(att)]['words']=len(req.split())
    save(l); st=json.load(open(ROOT+'/state.json')); st['pending_request']={'job':job,'attempt':att}; json.dump(st,open(ROOT+'/state.json','w'),indent=1)
    print(f'[{job} a{att}: {len(req.split())} words]'); print(req)
def ingest(job,att):
    l=led(); j=l['jobs'][job]
    resp=read(f'{ROOT}/responses2/{job}.a{att}.txt').strip()
    maps=json.load(open(f'{ROOT}/requests2/{job}.a{att}.map.json'))
    paras=[p for p in re.split(r'\n\s*\n',resp) if p.strip()]
    if len(paras)!=len(j['spans']):
        print('NOTE paragraph count',len(paras),'!= spans',len(j['spans']));
        mp={k:[x for m in maps for x in m[k]] for k in maps[0]}
        spans_a=['\n\n'.join(s['a'] for s in j['spans'])]; cands=[fix_math(from_response('\n\n'.join(paras),mp),spans_a[0])]
    else:
        spans_a=[s['a'] for s in j['spans']]; cands=[fix_math(from_response(p,mp),a) for p,mp,a in zip(paras,maps,spans_a)]
    os.makedirs(ROOT+'/candidates2',exist_ok=True)
    json.dump({'a':spans_a,'b':cands},open(f'{ROOT}/candidates2/{job}.a{att}.json','w'),indent=1)
    for a,b in zip(spans_a,cands):
        print('--- B (restored):'); print(b)
        bad=gate(a,b)
        print('GATE:', 'OK' if not bad else bad)
def accept(job,att,edits_path):
    """edits.json: {"c":[ [ [old,new,reason],...] per span ], "allow":false, "use":[true,false..] optional (false=keep A for span)}"""
    cand=json.load(open(f'{ROOT}/candidates2/{job}.a{att}.json')); E=json.load(open(edits_path))
    outs=[]; log=[f'\n### {job} attempt {att}: B -> C\n']
    for k,(a,b) in enumerate(zip(cand['a'],cand['b'])):
        use=E.get('use',[True]*len(cand['a']))[k]
        if not use: outs.append(a); log.append(f'- span {k+1}: B rejected, A kept: {E.get("why",[""]*9)[k]}\n'); continue
        c=b
        for old,new,reason in E['edits'][k]:
            assert c.count(old)==1,('edit target not unique/absent',old)
            c=c.replace(old,new); log.append(f'- span {k+1}: `{old}` -> `{new}` : {reason}\n')
        bad=gate(a,c)
        if bad and not E.get('allow'): raise SystemExit('GATE FAIL span %d: %r'%(k+1,bad))
        if bad: log.append(f'- span {k+1}: allowed gate differences {bad}\n')
        if c==b and not E['edits'][k]: log.append(f'- span {k+1}: B accepted untouched (technical restoration only)\n')
        outs.append(c)
    l=led(); l['jobs'][job]['attempts'][str(att)]['accepted']=outs; l['jobs'][job]['status']='VALIDATED'; l['jobs'][job]['final_attempt']=att; save(l)
    open(ROOT+'/audit2.md','a').write(''.join(log)); print(''.join(log))
def integrate(job):
    l=led(); j=l['jobs'][job]; att=j['final_attempt']; outs=j['attempts'][str(att)]['accepted']
    for s,c in zip(j['spans'],outs):
        U=unit_by_id(s['unit']); path=PAPER+'/'+U['file']; t=read(path)
        if s['a']==c: s['integrated']='kept_original'; continue
        if t.count(s['a'])!=1:
            if c in t: s['integrated']='already'; continue
            raise SystemExit(('span not unique in',U['file'],s['a'][:60],t.count(s['a'])))
        open(path,'w').write(t.replace(s['a'],c)); s['integrated']='yes'
    j['status']='COMPLETED'; save(l); print(job,'integrated',[s['integrated'] for s in j['spans']])
def retain(job,reason):
    l=led(); j=l['jobs'][job]; j['status']='RETAINED'; j['reason']=reason; save(l)
def coverage():
    U=units(); l=led(); rows={}
    # evidence: spans of jobs (campaign 2) + old campaign responses (manifest attempts)
    old_sub={}
    for s in OLD:
        old_sub[s['id']]=os.path.exists(ROOT+'/responses') and any(fn.startswith(s['id']+'.') or ('+' in fn and s['id'] in fn.split('.a')[0].split('+')) for fn in os.listdir(ROOT+'/responses'))
    for u in U:
        r=rows.setdefault(u['file'],dict(units=0,words=0,sub_old=0,changed=0,never=0,words_never=0))
        r['units']+=1; r['words']+=len(u['a'].split())
        base=u['id'].split('.')[0]
        j2=[j for j in l['jobs'].values() if any(s['unit']==u['id'] for s in j['spans'])]
        sub=old_sub.get(base,False) or bool(j2)
        if base in old_sub and u['kind']!='para' and not j2: sub=False   # old attempts concerned the whole segment only for paras
        r['sub_old']+=sub
        r['changed']+=(u['a']!=u['cur'])
        if not sub: r['never']+=1; r['words_never']+=len(u['a'].split())
    for f,r in rows.items(): print(f,r)
import subprocess
def winpath(p): return subprocess.check_output(['wslpath','-w',p]).decode().strip()
def setclip(job,att):
    p=f'{ROOT}/requests2/{job}.a{att}.txt'
    subprocess.check_call(['powershell.exe','-NoProfile','-Command',"Get-Content -Raw -Encoding UTF8 '%s' | Set-Clipboard"%winpath(p)])
    print('clipboard set',job,att)
def getresp(job,att,expect_words=None):
    clip=subprocess.check_output(['powershell.exe','-NoProfile','-Command','[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw']).decode('utf-8').replace('\r','').strip()
    req=open(f'{ROOT}/requests2/{job}.a{att}.txt').read().strip()
    if clip==req or not clip: raise SystemExit('CLIPBOARD STILL HOLDS REQUEST (generation not finished or blocked)')
    open(f'{ROOT}/responses2/{job}.a{att}.txt','w').write(clip+'\n'); print('response saved',len(clip.split()),'words')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='setclip': setclip(sys.argv[2],sys.argv[3]); sys.exit()
    if c=='getresp': getresp(sys.argv[2],sys.argv[3]); sys.exit()
    if c=='units':
        for u in units(): print(u['id'],u['kind'],len(u['a'].split()),'changed' if u['a']!=u['cur'] else 'same',u['old'])
    elif c=='show':
        u=unit_by_id(sys.argv[2]); print('A:',u['a']); print('CUR:',u['cur']);
        for i,s in enumerate(sentences(u['cur']),1): print(i,s)
    elif c=='prep':
        args=sys.argv[3:]; att=1
        if '-a' in args: k=args.index('-a'); att=int(args[k+1]); args=args[:k]+args[k+2:]
        prep(sys.argv[2],args,att)
    elif c=='ingest': ingest(sys.argv[2],sys.argv[3])
    elif c=='accept': accept(sys.argv[2],sys.argv[3],sys.argv[4])
    elif c=='integrate': integrate(sys.argv[2])
    elif c=='retain': retain(sys.argv[2],sys.argv[3])
    elif c=='coverage': coverage()

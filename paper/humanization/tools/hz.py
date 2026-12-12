#!/usr/bin/env python3
"""Humanization helper. Commands: prep ID [attempt] | ingest ID attempt | show ID | status"""
import re, sys, json, os, hashlib, difflib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def h(s): return hashlib.sha256(s.encode()).hexdigest()
def man(): return json.load(open(ROOT+'/manifest.json'))
def save_man(m):
    tmp=ROOT+'/manifest.json.tmp'; json.dump(m,open(tmp,'w'),indent=1); os.replace(tmp,ROOT+'/manifest.json')
def item(m,i): return next(x for x in m if x['id']==i)
DISP=re.compile(r'\\\[.*?\\\]|\\begin\{(equation|align|gather)\*?\}.*?\\end\{\1\*?\}',re.S)
def to_request(tex):
    mp={'eq':[], 'cite':[], 'ref':[], 'emph':[], 'tt':[]}
    t=tex
    t=re.sub(r'^\\item\s*','',t)
    def deq(m): mp['eq'].append(m.group(0)); return '[EQ%d]'%len(mp['eq'])
    t=DISP.sub(deq,t)
    def cite(m):
        mp['cite'].append(m.group(0)); keys=m.group(2) 
        return m.group(1).replace('~',' ')+'[cite: %s]'%keys if False else ('~' if m.group(1)=='~' else m.group(1))+'[cite:%s]'%keys.replace(' ','')
    def citerep(m):
        mp['cite'].append(m.group(0)); opt=m.group(2); keys=m.group(3).replace(' ','')
        return ('~' if m.group(1) else '')+'[cite:%s%s]'%(keys,('|'+opt.replace('~',' ')) if opt else '')
    t=re.sub(r'(~?)\\cite(?:\[([^\]]*)\])?\{([^}]*)\}',citerep,t)
    t=re.sub(r'(~?)\\(ref|eqref)\{([^}]*)\}',lambda m:(mp['ref'].append(m.group(0)) or ('~' if m.group(1) else '')+'[%s:%s]'%(m.group(2),m.group(3))),t)
    t=re.sub(r'\\emph\{([^{}]*)\}',lambda m:(mp['emph'].append(m.group(1)) or '*'+m.group(1)+'*'),t)
    t=t.replace('\\%','%').replace('``','"').replace("''",'"')
    t=re.sub(r'\n\s*','\n',t).strip()
    t=re.sub(r'(?<!\n)\n(?!\n)',' ',t)
    return t,mp
def from_response(resp,orig_tex,mp):
    t=resp.strip()
    _mm=[]
    t=re.sub(r'(?<!\\)\$[^$]*\$',lambda m:(_mm.append(m.group(0)) or '\x00%d\x00'%(len(_mm)-1)),t)
    t=re.sub(r'\*([^*\n]+)\*',lambda m:'\\emph{%s}'%m.group(1),t)
    t=re.sub(r'\x00(\d+)\x00',lambda m:_mm[int(m.group(1))],t)
    # cite / ref tokens
    def citesub(m):
        keys=m.group(2).replace(' ','')
        return '~\\cite{%s}'%keys
    def citeback(m):
        body=m.group(2); key,_,opt=body.partition('|'); key=key.replace(' ','')
        return '~\\cite%s{%s}'%(('['+opt.strip().replace('Theorem ','Theorem~').replace('Definition ','Definition~')+']') if opt else '',key)
    t=re.sub(r'(\s?)~?\[cite:\s*([^\]]*)\]',citeback,t)
    t=re.sub(r'(\s?)~?\[(ref|eqref):([^\]]*)\]',lambda m:'~\\%s{%s}'%(m.group(2),m.group(3).strip()),t)
    for n,eq in enumerate(mp['eq'],1):
        t=t.replace('[EQ%d]'%n,'\n'+eq+'\n')
    t=re.sub(r'(?<!\\)%','\\%',t)
    t=re.sub(r'"([^"]*)"',lambda m:'``'+m.group(1)+"''",t)
    return t
def stats(tex):
    s={}
    s['math']=sorted(re.findall(r'(?<!\\)\$[^$]*\$',tex))
    s['cite']=sorted(re.findall(r'\\cite\{[^}]*\}',tex))
    s['ref']=sorted(re.findall(r'\\(?:ref|eqref)\{[^}]*\}',tex))
    s['nums']=sorted(re.findall(r'\d[\d.,]*\d|\d',re.sub(r'\\(?:ref|eqref|cite)\{[^}]*\}','',tex)))
    return s
if __name__=='__main__':
    c=sys.argv[1]; m=man()
    if c=='prep':
        i=sys.argv[2]; a=sys.argv[3] if len(sys.argv)>3 else '1'
        parts=[to_request(item(m,x)['text']) for x in i.split('+')]
        req='\n\n'.join(p[0] for p in parts)
        open(f'{ROOT}/requests/{i}.a{a}.txt','w').write(req)
        json.dump([p[1] for p in parts],open(f'{ROOT}/requests/{i}.a{a}.map.json','w'))
        st=json.load(open(ROOT+'/state.json')); st['pending_request']={'id':i,'attempt':a,'sha256':h(req)}; json.dump(st,open(ROOT+'/state.json','w'),indent=1)
        print(req)
    elif c=='status':
        from collections import Counter
        print(Counter(x['status'] for x in m))

def mark(i,status,note=''):
    m=man(); it=item(m,i); it['status']=status
    if note: it['note']=note
    save_man(m)
if __name__=='__main__' and sys.argv[1]=='mark':
    mark(sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else '')

def ingest(i,a):
    """raw response -> LaTeX candidate (technical restoration only) in candidates/"""
    os.makedirs(ROOT+'/candidates',exist_ok=True)
    resp=open(f'{ROOT}/responses/{i}.a{a}.txt').read().strip()
    maps=json.load(open(f'{ROOT}/requests/{i}.a{a}.map.json'))
    ids=i.split('+'); m=man()
    paras=[p for p in re.split(r'\n\s*\n',resp) if p.strip()]
    out=[]
    # map restoration uses concatenated maps (eq tokens renumber per id: restore per part when counts match)
    if len(paras)==len(ids):
        for p,x,mp in zip(paras,ids,maps): out.append(('\\item ' if item(m,x)['text'].startswith('\\item') else '')+from_response(p,item(m,x)['text'],mp))
    else:
        mp={'eq':[e for mm in maps for e in mm['eq']]}
        out.append(from_response('\n\n'.join(paras),'',mp)); print('NOTE: paragraph count',len(paras),'!=',len(ids))
    cand='\n\n'.join(out)
    open(f'{ROOT}/candidates/{i}.a{a}.tex','w').write(cand)
    orig='\n\n'.join(item(m,x)['text'] for x in ids)
    so,sc=stats(orig),stats(cand)
    for k in so:
        if so[k]!=sc[k]: print('DIFF',k,'orig-only',[x for x in so[k] if x not in sc[k]][:12],'cand-only',[x for x in sc[k] if x not in so[k]][:12])
    print(cand)
def accept(i,a,edits,reasons,allow=False):
    """apply surgical edits (list of (old,new)) to candidate; write accepted/ + log B->C"""
    cand=open(f'{ROOT}/candidates/{i}.a{a}.tex').read(); c=cand
    for (o,n),r in zip(edits,reasons):
        assert c.count(o)==1,('edit target not unique/absent',o)
        c=c.replace(o,n)
    mm=man(); orig='\n\n'.join(item(mm,x)['text'] for x in i.split('+'))
    so,sc=stats(orig),stats(c); bad=[(k,[x for x in so[k] if x not in sc[k]],[x for x in sc[k] if x not in so[k]]) for k in so if so[k]!=sc[k]]
    if bad and not allow: raise SystemExit('MATH/NUMBER/CITE/REF MISMATCH vs original: '+repr(bad))
    if bad: print('ALLOWED DIFF (verified manually):',bad)
    os.makedirs(ROOT+'/accepted',exist_ok=True)
    open(f'{ROOT}/accepted/{i}.tex','w').write(c)
    log=open(ROOT+'/audit.md','a')
    log.write(f"\n### {i} (attempt {a}) B->C edits\n"+''.join(f"- `{o}` -> `{n}` : {r}\n" for (o,n),r in zip(edits,reasons)) if edits else f"\n### {i} (attempt {a}): accepted untouched (technical restoration only)\n")
    log.close()
    ids=i.split('+'); m=man()
    parts=c.split('\n\n'); assert len(parts)==len(ids),('part count',len(parts),len(ids))
    for x in ids:
        it=item(m,x); it['status']='VALIDATED'; it['accepted']=f'accepted/{i}.tex'; it['edits']=len(edits)
    save_man(m)
def integrate(i):
    ids=i.split('+'); m=man(); c=open(f'{ROOT}/accepted/{i}.tex').read(); parts=c.split('\n\n')
    for x,pt in zip(ids,parts):
        it=item(m,x); path=ROOT+'/../'+it['file']; t=open(path).read()
        if pt in t and it['text'] not in t: it['status']='COMPLETED'; continue
        assert t.count(it['text'])==1,('original not unique in',it['file'],x)
        t=t.replace(it['text'],pt); open(path,'w').write(t); it['status']='COMPLETED'
    save_man(m)
if __name__=='__main__':
    if sys.argv[1]=='ingest': ingest(sys.argv[2],sys.argv[3])

#!/usr/bin/env python3
"""Build manifest.json from the immutable baseline (idempotent: never overwrites)."""
import re, json, hashlib, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE=ROOT+'/baseline/'
FILES=['main.tex','sections/introduction.tex','sections/related_work.tex','sections/identification.tex','sections/limits.tex','sections/inference.tex','sections/threshold.tex','sections/results.tex','sections/discussion.tex','sections/appendix.tex']
PROT=r'(theorem|proposition|corollary|proof|table|figure|tikzpicture|lemma)\*?'
STRUCT=re.compile(r'^\s*(\\(sub)*section\*?\{.*\}(\\label\{[^}]*\})?\s*|\\input\{[^}]*\}\s*|\\begin\{(enumerate|itemize|appendix|document|frontmatter|abstract)\}.*|\\end\{(enumerate|itemize|appendix|document|frontmatter|abstract)\}\s*|\\bibliograph.*|\\label\{[^}]*\}\s*)$')
def h(s): return hashlib.sha256(s.encode()).hexdigest()
def preproc(f,t):
    if f=='main.tex':
        t=t.replace('\\begin{abstract}\n','\\begin{abstract}\n\n').replace('\n\\end{abstract}','\n\n\\end{abstract}')
        t=t.replace('\\end{frontmatter}\n','\\end{frontmatter}\n\n').replace('\\section{Introduction}\n','\\section{Introduction}\n\n')
    return t
def segments(t):
    out=[]; cur=[]; kind=None; depth=0
    def flush():
        nonlocal cur,kind
        if cur: out.append((kind,'\n'.join(cur))); cur=[]; kind=None
    lines=t.split('\n')
    for l in lines:
        mb=len(re.findall(r'\\begin\{'+PROT+r'\}',l)); me=len(re.findall(r'\\end\{'+PROT+r'\}',l))
        if depth>0 or mb>0:
            if kind!='prot': flush(); kind='prot'
            cur.append(l); depth+=mb-me
            if depth<=0: depth=0; flush()
            continue
        if l.strip()=='' : flush(); continue
        if STRUCT.match(l):
            flush(); out.append(('struct',l)); continue
        if l.lstrip().startswith('\\item'):
            flush(); kind='item'; cur.append(l); continue
        if kind is None: kind='prose'
        cur.append(l)
    flush(); return out
def main():
    mp=ROOT+'/manifest.json'
    if os.path.exists(mp): print('manifest exists'); return
    items=[]
    for f in FILES:
        t=preproc(f,open(BASE+f).read())
        segs=segments(t)
        pre=True
        for si,(k,txt) in enumerate(segs):
            if f=='main.tex':
                if '\\section{Introduction}' in txt: pre=False
                if pre and not (k=='prose' and 'TrajCert assumes' in txt):
                    items.append(dict(file=f,seg=si,kind=k,status='PROTECTED',note='preamble/front matter',words=len(txt.split()),text=txt,text_hash=h(txt))); continue
            if k in('prot','struct'):
                items.append(dict(file=f,seg=si,kind=k,status='PROTECTED',note='formal env/figure/table' if k=='prot' else 'structure/heading',words=len(txt.split()),text=txt,text_hash=h(txt))); continue
            items.append(dict(file=f,seg=si,kind=k,status='PENDING',note='',words=len(txt.split()),text=txt,text_hash=h(txt)))
    cnt={}
    for it in items:
        key=it['file'].replace('sections/','').replace('.tex','')
        cnt[key]=cnt.get(key,0)+1
        it['id']=f"{key}-{cnt[key]:03d}"
    json.dump(items,open(mp,'w'),indent=1)
    print(len(items), sum(i['status']=='PENDING' for i in items))
main()

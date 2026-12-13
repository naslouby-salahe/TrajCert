import concurrent.futures as cf,requests,re,json
from pathlib import Path as P
d=P(__file__).parent
links={a.split(',')[0]:('https://doi.org/'+m[2] if m[1]=='doi' else m[2]) for a in re.split(r'@\w+\{',P('references.bib').read_text())[1:] if (m:=re.search(r'(doi|url)\s*=\s*\{([^}]+)',a))}
def check(k):
 u=links[k]
 try:
  r=requests.get(u,allow_redirects=False,stream=True,timeout=15)
  return [u,r.status_code,r.headers.get('location','')]
 except Exception as e:return [u,str(e)]
with cf.ThreadPoolExecutor(7) as pool:out=dict(zip(links,pool.map(check,links)))
(d/'resolution.json').write_text(json.dumps(out,indent=2))
print(len(out),[v[:2] for v in out.values() if v[1] not in [200,301,302,303,307,308]])
for slug in ['submission-guidelines','how-to-publish-with-us']:
 r=requests.get('https://link.springer.com/journal/40860/'+slug,timeout=18)
 t=' '.join(re.sub('<[^>]+>',' ',r.text).split())
 print(r.status_code,slug,[s for s in ['no APC charges','150 to 250','4 to 6 keywords','iicol','12 pages','40 pages','desk rejected','published or accepted','AI assisted copy editing','submission interface','data availability statement'] if s.lower() in t.lower()])
 (d/(slug+'.json')).write_text(json.dumps([m[0] for m in re.finditer(r'.{0,55}(?:no APC charges|150 to 250|4 to 6 keywords|iicol|12 pages|desk rejected|published or accepted|AI assisted copy editing|submission interface|data availability statement).{0,80}',t,re.I)],indent=2))

import json,os,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
env=dict(os.environ,NO_COLOR='1')
L={'en':'"iphone duo"','ko':'("iphone duo" OR "아이폰 듀오" OR 아이폰듀오)','ja':'("iphone duo" OR "iPhoneDuo" OR アイフォンデュオ)','ar':'("iphone duo" OR "ايفون ديو" OR "آيفون ديو")',
 'es':'"iphone duo"','pt':'"iphone duo"','fr':'"iphone duo"','de':'"iphone duo"','tr':'"iphone duo"','id':'"iphone duo"','it':'"iphone duo"','th':'"iphone duo"',
 'zh':'("iphone duo" OR "iPhone Duo")','tl':'"iphone duo"','nl':'"iphone duo"','pl':'"iphone duo"','vi':'"iphone duo"','hi':'"iphone duo"'}
def call(name,q,qt,cursor=None):
    f=f'{name}.json'
    if os.path.exists(f): return 'skip'
    b={'query':q,'queryType':qt,'route':'giraffe'}
    if cursor: b['cursor']=cursor
    p=subprocess.run(['monid','run','-p','anyapi','-e','/twitter.search','-i',json.dumps(b),'-w','90','-o',f,'-j'],capture_output=True,text=True,env=env)
    try: return json.loads(p.stdout).get('status')
    except: return 'parsefail'
def cur(name):
    try: d=json.load(open(f'{name}.json')); return (d.get('data') or {}).get('nextCursor')
    except: return None
pages=int(sys.argv[1])
jobs=[]
for lang,term in L.items():
    for qt in ['Top','Latest']:
        base=f'{lang}_{qt}'; q=f'{term} lang:{lang}'
        if pages==1: jobs.append((base,q,qt,None))
        else:
            prev=base if pages==2 else f'{base}_p{pages-1}'
            c=cur(prev)
            if c and (lang in ('en','ko','ja','ar','es','pt','fr','de') or pages==2): jobs.append((f'{base}_p{pages}',q,qt,c))
extra=['"iphone duo" (crack OR cracked OR broke OR crease)','"iphone duo" (returned OR return OR regret)','"iphone duo" (apps OR "black bars" OR optimized)','"iphone duo" (heavy OR weight OR thick)','"iphone duo" (price OR expensive OR "$1,999" OR worth)','"iphone duo" (camera OR selfie)']
if pages==1:
    for i,q in enumerate(extra): jobs.append((f'enx{i}_Top',q+' lang:en','Top',None))
with ThreadPoolExecutor(6) as ex: print(collections.Counter(ex.map(lambda j:call(*j),jobs)),len(jobs))

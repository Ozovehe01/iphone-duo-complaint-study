import json,os,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
env=dict(os.environ,NO_COLOR='1')
def call(name,ep,params):
    f=f'{name}.json'
    if os.path.exists(f): return name,'skip'
    p=subprocess.run(['monid','run','-p','scrapecreators','-e',ep,'--query',json.dumps(params),'-w','90','-o',f,'-j'],capture_output=True,text=True,env=env)
    try: return name,json.loads(p.stdout).get('status')
    except: return name,'parsefail'
def nxt(name,key):
    try: d=json.load(open(f'{name}.json')); return d.get(key) or (d.get('data') or {}).get(key) if isinstance(d,dict) else None
    except: return None
G=[] # global search
for s in ['relevance','top','new','comment_count']: G.append((f'g_duo_{s}',{'query':'iphone duo','sort':s,'timeframe':'all','trim':True}))
for q in ['iphone duo crack','iphone duo crease','iphone duo problem','iphone duo returned','iphone duo apps','iphone duo camera','iphone duo heavy','iphone duo price worth']:
    G.append((f'g_{q.replace(" ","_")}',{'query':q,'sort':'relevance','timeframe':'all','trim':True}))
for q in ['아이폰 듀오','iPhone Duo Erfahrung','iphone duo avis','iphone duo opinión','ايفون ديو','iPhone Duo レビュー','iphone duo review','iphone duo vale a pena']:
    G.append((f'g_lang_{abs(hash(q))%10**6}',{'query':q,'sort':'relevance','timeframe':'all','trim':True}))
G.append(('gc_duo_top',{'query':'iphone duo','filter':'comments','sort':'top','timeframe':'all','trim':True}))
S=[]
for sub in ['iPhoneDuo','iPhoneDuoFoldable','iPhoneFold']:
    S.append((f's_{sub}_top',{'subreddit':sub,'sort':'top','timeframe':'all'}))
    S.append((f's_{sub}_comments',{'subreddit':sub,'sort':'comments','timeframe':'all'}))
for sub in ['iphone','apple','gadgets','Android','samsung']:
    S.append((f's_{sub}_duo',{'subreddit':sub,'query':'iphone duo','sort':'top','timeframe':'year'}))
C=['Nigeria','Kenya','southafrica','ghana','unitedkingdom','CasualUK','australia','canada','korea','hanguk','japan','de','france','italy','spain','brasil','mexico','argentina','india','pakistan','Philippines','singapore','malaysia','indonesia','dubai','saudiarabia','Egypt','Turkey','VietNam','Thailand','poland','thenetherlands']
for sub in C: S.append((f'c_{sub}',{'subreddit':sub,'query':'iphone duo','sort':'relevance','timeframe':'year'}))
if __name__=='__main__':
    stage=sys.argv[1]
    jobs=[(n,'/reddit/search',p) for n,p in G]+[(n,'/reddit/subreddit-search',p) for n,p in S]
    if stage=='p2':  # page 2/3 for big global + duo subs
        nj=[]
        for n,ep,p in jobs:
            if not (n.startswith('g_duo') or n.startswith('s_iPhoneDuo') or n.startswith('s_iPhoneFold') or n=='gc_duo_top'): continue
            for pg in (2,3):
                prev=n if pg==2 else f'{n}_p2'
                key='after' if ep=='/reddit/search' else 'cursor'
                c=nxt(prev,key)
                if c: nj.append((f'{n}_p{pg}' if pg==2 else f'{n}_p3',ep,{**p,key:c}))
                break  # only one level per run
        jobs=nj
    with ThreadPoolExecutor(6) as ex: print(collections.Counter(r for _,r in ex.map(lambda j:call(*j),jobs)), len(jobs),'jobs')

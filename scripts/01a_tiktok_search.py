import json,sys,os,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
exec(open('/home/claude/study/tt_queries.py').read())
page=int(sys.argv[1])
def job(a):
    mk,i,q=a; name=f"x_{mk}_{i}_p{page}"
    if os.path.exists(f's_{name}.json'): return 'skip'
    params={"query":q,"date_posted":"last-3-months","trim":True,"region":mk}
    if page>1:
        prev=f"s_x_{mk}_{i}_p{page-1}.json"
        try: d=json.load(open(prev))
        except: return 'noprev'
        if len(d.get('search_item_list') or [])<10 or not d.get('cursor'): return 'nomore'
        params['cursor']=str(d['cursor'])
    p=subprocess.run(['monid','run','-p','scrapecreators','-e','/tiktok/search-keyword','--query',json.dumps(params),'-w','90','-o',f's_{name}.json','-j'],capture_output=True,text=True,env=dict(os.environ,NO_COLOR='1'))
    try: d=json.loads(p.stdout); return f"{d.get('status')}"
    except: return 'parsefail'
jobs=[(mk,i,q) for mk,qs in Q.items() for i,q in enumerate(qs)]
with ThreadPoolExecutor(6) as ex: print(collections.Counter(ex.map(job,jobs)))

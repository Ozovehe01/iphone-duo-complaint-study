import json,glob,collections
P={};Cm={}
def walk(d):
    if isinstance(d,dict):
        if d.get('kind')=='t3' and 'data' in d: yield 't3',d['data']; return
        if d.get('kind')=='t1' and 'data' in d: yield 't1',d['data']; return
        if 'title' in d and 'subreddit' in d and 'id' in d: yield 't3',d; return
        if 'body' in d and 'subreddit' in d and 'id' in d: yield 't1',d; return
        for v in d.values(): yield from walk(v)
    elif isinstance(d,list):
        for v in d: yield from walk(v)
for f in glob.glob('/home/claude/study/rd/*.json'):
    try: d=json.load(open(f))
    except: continue
    src=f.split('/')[-1][:-5]
    for k,x in walk(d):
        if k=='t3':
            p=P.setdefault(x['id'],dict(id=x['id'],sub=x.get('subreddit'),title=x.get('title') or '',text=x.get('selftext') or '',score=x.get('score') or x.get('ups'),
               ncom=x.get('num_comments'),created=x.get('created_utc') or x.get('created'),url=x.get('url'),permalink=x.get('permalink'),author=x.get('author'),src=[]))
            p['src'].append(src)
        else:
            Cm.setdefault(x['id'],dict(id=x['id'],sub=x.get('subreddit'),body=x.get('body') or '',score=x.get('score') or x.get('ups'),created=x.get('created_utc') or x.get('created'),link=x.get('link_id') or x.get('permalink'),src=src))
json.dump(P,open('/home/claude/study/rd_posts.json','w')); json.dump(Cm,open('/home/claude/study/rd_comments_search.json','w'))
print('posts',len(P),'| comments(search)',len(Cm))
print(collections.Counter(p['sub'] for p in P.values()).most_common(30))

import json,glob,collections
vids={}
for f in sorted(glob.glob('/home/claude/study/tt/s_*.json')):
    try: d=json.load(open(f))
    except: continue
    for it in d.get('search_item_list') or []:
        a=it.get('aweme_info') or it; vid=a.get('aweme_id')
        if not vid: continue
        au=a.get('author',{}); st=a.get('statistics',{})
        v=vids.setdefault(vid,dict(id=vid,user=au.get('unique_id'),region=a.get('region'),plays=st.get('play_count'),likes=st.get('digg_count'),
           comments=st.get('comment_count'),shares=st.get('share_count'),created=a.get('create_time'),dur=(a.get('video') or {}).get('duration'),desc=a.get('desc') or '',src=[]))
        v['src'].append(f.split('/')[-1])
json.dump(vids,open('/home/claude/study/tt_videos.json','w'))
c=collections.Counter(v['region'] for v in vids.values())
print('unique',len(vids),'| countries',len(c)); print(c.most_common())

import json,os,collections,math,datetime,re
I=json.load(open('items.json')); C={}
for f in os.listdir('codes'): C.update({k:v for k,v in json.load(open('codes/'+f)).items() if k in I})
T=["price_value","lag_glitches","camera","apps_not_optimized","durability_crease","no_face_id","weight_size_buttons","battery_charging","screen_texture_colour","social_status","availability_esim"]
rows=[]
for k,c in C.items():
    i=I[k]; tp=c.get('topics') or {}
    d=i.get('date')
    if not d and i.get('date_rel'): d=None
    rows.append(dict(id=k,platform=i['platform'],cluster=i['cluster'],country=i.get('country'),lang=c.get('lang') or i.get('lang'),date=d,type=c.get('type'),overall=c.get('overall'),
        eng=i.get('engagement'),url=i.get('url'),**{t:tp.get(t) for t in T}))
json.dump(rows,open('rows.json','w'))
op=[r for r in rows if r['type'] in ('review','unboxing') and r['overall'] in ('positive','mixed','negative')]
print('coded',len(rows),'| opinion items',len(op))
print(collections.Counter(r['platform'] for r in op))
print(collections.Counter(r['type'] for r in rows).most_common())

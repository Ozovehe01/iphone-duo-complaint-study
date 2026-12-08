import json,re,datetime,os
def ts(x):
    try: return datetime.datetime.fromtimestamp(float(x),datetime.UTC).strftime('%Y-%m-%d')
    except: return None
CL={ # country -> cluster
 **{c:'Anglosphere' for c in ['US','CA','GB','IE','AU','NZ']},
 **{c:'Europe' for c in ['DE','FR','ES','IT','NL','PL','CH','BE','RO','AT','SE','PT']},
 **{c:'East Asia' for c in ['KR','JP','TW','HK','CN']},
 **{c:'Southeast Asia' for c in ['SG','MY','ID','PH','TH','VN']},
 **{c:'South Asia' for c in ['IN','PK','NP','BD']},
 **{c:'Middle East & N. Africa' for c in ['AE','SA','KW','EG','TR','IR','QA']},
 **{c:'Sub-Saharan Africa' for c in ['NG','GH','KE','ZA','UG']},
 **{c:'Latin America' for c in ['BR','MX','AR','CO','CL','VE','EC','DO']},
}
LANGCL={'en':'Anglosphere','ko':'East Asia','ja':'East Asia','zh':'East Asia','ar':'Middle East & N. Africa','tr':'Middle East & N. Africa','es':'Latin America','pt':'Latin America',
 'fr':'Europe','de':'Europe','it':'Europe','nl':'Europe','pl':'Europe','hi':'South Asia','id':'Southeast Asia','in':'Southeast Asia','tl':'Southeast Asia','th':'Southeast Asia','vi':'Southeast Asia'}
SUBC={'Nigeria':'NG','Kenya':'KE','southafrica':'ZA','ghana':'GH','unitedkingdom':'GB','CasualUK':'GB','australia':'AU','canada':'CA','korea':'KR','hanguk':'KR','japan':'JP','de':'DE','de_Apple':'DE',
 'france':'FR','italy':'IT','spain':'ES','brasil':'BR','mexico':'MX','argentina':'AR','india':'IN','GadgetsIndia':'IN','pakistan':'PK','Philippines':'PH','Tech_Philippines':'PH','singapore':'SG',
 'malaysia':'MY','indonesia':'ID','dubai':'AE','saudiarabia':'SA','Egypt':'EG','Turkey':'TR','VietNam':'VN','Thailand':'TH','poland':'PL','thenetherlands':'NL'}
items={}
# TikTok
V=json.load(open('tt_videos.json'))
EXC={'suna_rp5','dra3c_repair_center'}
for k,v in V.items():
    if v['user'] in EXC: continue
    t=(v.get('transcript') or '')
    items['tt_'+k]=dict(platform='TikTok',country=v['region'],cluster=CL.get(v['region'],'Other'),date=ts(v['created']),engagement=v.get('plays'),
        url=f"https://www.tiktok.com/@{v['user']}/video/{k}",author=v['user'],text=('caption: '+v['desc']+'\ntranscript: '+t)[:3500],has_body=len(t)>40)
# X
X=json.load(open('x_posts.json'))
for k,x in X.items():
    items['x_'+k]=dict(platform='X',country=None,lang=x['lang'],cluster=LANGCL.get(x['lang'],'Other'),date=ts(x['created']),engagement=x.get('views'),likes=x.get('likes'),
        url=x['url'],author=x['user'],text=x['text'][:800],has_body=True,media=[m.get('url') for m in x['media']][:4],is_reply=x.get('isReply'))
# Reddit posts + comments
P=json.load(open('rd_posts.json'))
for k,p in P.items():
    c=SUBC.get(p['sub'])
    items['rp_'+k]=dict(platform='Reddit',sub=p['sub'],country=c,cluster=CL.get(c,'Global (Reddit)') if c else 'Global (Reddit)',date=ts(p['created']),engagement=p.get('score'),ncom=p.get('ncom'),
        url='https://www.reddit.com'+(p.get('permalink') or ''),media_url=p.get('url'),author=p.get('author'),text=('title: '+p['title']+'\n'+(p['text'] or ''))[:1500],has_body=True)
C=json.load(open('rd_comments.json'))
for k,c in C.items():
    pp=P.get(c['post'],{}); cc=SUBC.get(pp.get('sub'))
    items['rc_'+str(k)]=dict(platform='Reddit comment',sub=pp.get('sub'),country=cc,cluster=CL.get(cc,'Global (Reddit)') if cc else 'Global (Reddit)',date=(c.get('created') or '')[:10],engagement=c.get('likes'),
        url='https://www.reddit.com'+(pp.get('permalink') or ''),text=('[reply on post: '+pp.get('title','')[:120]+']\n'+c['text'])[:800],has_body=True)
# YouTube
if os.path.exists('yt_videos.json'):
    Y=json.load(open('yt_videos.json'))
    for k,y in Y.items():
        gl=y['markets'][0].split('_')[0]
        sub=''
        for f in sorted(os.listdir('yt/subs')) if os.path.isdir('yt/subs') else []:
            if f.startswith(k+'.') and f.endswith('-orig.vtt'):
                raw=open('yt/subs/'+f,encoding='utf-8',errors='ignore').read()
                lines=[l for l in raw.splitlines() if l and '-->' not in l and not l.startswith(('WEBVTT','Kind:','Language:')) and not re.match(r'^\d+$',l)]
                out=[]; 
                for l in lines:
                    l=re.sub(r'<[^>]+>','',l).strip()
                    if l and (not out or out[-1]!=l): out.append(l)
                sub=' '.join(out); break
        items['yt_'+k]=dict(platform='YouTube',country=gl,cluster=CL.get(gl,'Other'),date_rel=y.get('published'),engagement=y.get('views'),url='https://www.youtube.com/watch?v='+k,
            author=y.get('channel'),text=('title: '+(y['title'] or '')+'\ndescription: '+y['desc']+'\ntranscript: '+sub)[:6000],has_body=len(sub)>200)
json.dump(items,open('items.json','w'))
import collections
print(collections.Counter(i['platform'] for i in items.values()))

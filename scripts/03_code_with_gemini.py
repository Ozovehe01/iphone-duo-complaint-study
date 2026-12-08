import json, subprocess, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor

os.chdir('/home/claude/study')
I = json.load(open('items.json'))
os.makedirs('codes', exist_ok=True)

HEAD = """You are coding social-media content about Apple's iPhone Duo (a foldable iPhone launched Sept/Oct 2026) for a research study. Items come from TikTok, YouTube, X and Reddit, in many languages; video transcripts are auto-captions and may contain errors.

For EACH item, judge the AUTHOR's own stance on each topic, based only on what they say:
"C" = criticises/complains, "P" = praises, "M" = both. Omit a topic if not discussed or only a neutral spec mention.
Topics: price_value (price, cost, worth the money), lag_glitches (lag, bugs, freezing, software glitches), camera (any camera incl. selfie / under-display / telephoto), apps_not_optimized (apps not fitting the screen, black bars, aspect ratio), durability_crease (crease, cracking, broken screen, fragility, hinge, scratches), no_face_id (Face ID / Touch ID), weight_size_buttons (weight, thickness, button placement, one-handed use, ergonomics), battery_charging, screen_texture_colour (matte / nano-texture finish, colour, reflections, brightness), social_status (how it looks to others, using it in public, status / flex), availability_esim (can't buy it locally, import, stock, eSIM-only).
Also give:
"overall": "positive" | "mixed" | "negative" | "neutral" (neutral = news, ads, questions, no opinion)
"type": "review" (personal opinion/experience) | "news" | "unboxing" | "ad" (shop/retailer selling it) | "question" | "joke" | "other"
"lang": ISO 639-1 code of the main language
"shows": for video items only, list of topics the creator visibly DEMONSTRATES on camera as a problem (e.g. pointing at a crack, showing black bars), judged from phrases like "look at this", "see here"; [] if none or not a video.

Reply with ONLY one JSON object mapping each item id to {"overall":..,"type":..,"lang":..,"shows":[..],"topics":{topic:code}}. No commentary, no markdown.

"""

def batches(ids, budget=int(os.environ.get("BUDGET","22000"))):
    b, n = [], 0
    for k in ids:
        L = len(I[k]['text']) + 40
        if b and n + L > budget:
            yield b; b, n = [], 0
        b.append(k); n += L
    if b: yield b

def call(args):
    name, ids = args
    out = f'codes/{name}.json'
    if os.path.exists(out): return name, 'skip', 0
    body = "\n".join(f"### id={k} [{I[k]['platform']}]\n{re.sub(r'[ \t]+', ' ', I[k]['text'])}\n" for k in ids)
    q = json.dumps({"prompt": HEAD + body, "timeout": 50})
    err = ''
    for attempt in range(3):
        p = subprocess.run(['monid', 'run', '-p', 'litescrape', '-e', '/google/gemini', '--query', q, '-w', '120', '-j'],
                           capture_output=True, text=True, env=dict(os.environ, NO_COLOR='1'))
        try:
            d = json.loads(p.stdout); o = d.get('output')
            txt = o if isinstance(o, str) else (o.get('text') or o.get('response') or o.get('content') or json.dumps(o)) if isinstance(o, dict) else json.dumps(o)
            m = re.search(r'\{.*\}', txt, re.S); res = json.loads(m.group(0))
            res = {k: v for k, v in res.items() if k in ids}
            if len(res) < max(1, len(ids) // 2): raise ValueError(f'only {len(res)}/{len(ids)}')
            json.dump(res, open(out, 'w'))
            return name, 'ok', len(res)
        except Exception as e:
            err = str(e)[:80]
    return name, 'fail:' + err, 0

if __name__ == '__main__':
    plat = sys.argv[1]
    done = set()
    for f in os.listdir('codes'):
        try: done |= set(json.load(open('codes/' + f)))
        except: pass
    ids = [k for k, v in I.items() if v['platform'] == plat and v.get('has_body') and k not in done]
    tag = {'TikTok': 'tt', 'X': 'x', 'Reddit': 'rp', 'Reddit comment': 'rc', 'YouTube': 'yt'}[plat]
    import time; stamp = int(time.time()) % 100000
    jobs = [(f'{tag}_{stamp}_{i:03d}', b) for i, b in enumerate(batches(ids))]
    print(plat, len(ids), 'items in', len(jobs), 'batches', flush=True)
    cnt = collections.Counter()
    with ThreadPoolExecutor(8) as ex:
        for name, st, n in ex.map(call, jobs):
            cnt[st.split(':')[0]] += 1; cnt['items'] += n
    print(dict(cnt))

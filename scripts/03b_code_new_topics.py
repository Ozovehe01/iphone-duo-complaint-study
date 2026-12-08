import json, subprocess, os, re, sys, collections
from concurrent.futures import ThreadPoolExecutor

os.chdir('/home/claude/study')
I = json.load(open('items.json'))
os.makedirs('codes2', exist_ok=True)

HEAD = """You are coding social-media content about Apple's iPhone Duo (a foldable iPhone launched Oct 23 2026) for a research study. Items come from TikTok, YouTube, X and Reddit, in many languages; transcripts are auto-captions and may contain errors.

For EACH item judge the AUTHOR's own stance on two topics only:
"hinge_feel": how the hinge feels or behaves: a bump/bulge under the screen at the crease, lost or uneven resistance, crunching or creaking, stiffness, a click or sound when opening, the screen not lying flat.
"after_sales": the author's experience of Apple or carrier support: replacement, repair, return, warranty/AppleCare, waiting for parts, store staff.
Codes: "C" = complains / bad experience, "P" = praises / good experience, "M" = both. Omit the topic if not discussed.
Reply with ONLY one JSON object mapping each item id to {"topics":{topic:code}} (use {"topics":{}} when neither is discussed). No commentary.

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
    out = f'codes2/{name}.json'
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
            if len(res) < max(1, (len(ids) * 2) // 3): raise ValueError(f'only {len(res)}/{len(ids)}')
            json.dump(res, open(out, 'w'))
            return name, 'ok', len(res)
        except Exception as e:
            err = str(e)[:80]
    return name, 'fail:' + err, 0

if __name__ == '__main__':
    plat = sys.argv[1]
    done = set()
    for f in os.listdir('codes2'):
        try: done |= set(json.load(open('codes2/' + f)))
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

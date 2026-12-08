import json, subprocess, os, re, sys
from concurrent.futures import ThreadPoolExecutor

os.chdir('/home/claude/duo/s2')
V = json.load(open('videos.json'))
TOPICS = ["price_value", "lag_glitches", "camera", "apps_not_optimized", "durability_crease",
          "no_face_id", "weight_size_buttons", "battery_charging", "screen_texture_colour",
          "social_status", "availability_esim"]

PROMPT_HEAD = """You are coding TikTok video transcripts about Apple's iPhone Duo (a foldable iPhone) for a research study. Transcripts may be in any language and may be auto-captions with errors.

For EACH video, judge the creator's stance on each topic below, based only on what they say:
- "C" = the creator criticises / complains about it
- "P" = the creator praises it
- "M" = mixed (both praise and criticism)
- omit the topic if it is not discussed or only mentioned as a neutral spec
Topics: price_value (price, cost, worth the money), lag_glitches (lag, bugs, freezing, software glitches), camera (any camera incl. selfie / under-display / telephoto), apps_not_optimized (apps not fitting the screen, black bars, aspect ratio), durability_crease (crease, cracking, fragility, hinge, scratches), no_face_id (Face ID / Touch ID), weight_size_buttons (weight, thickness, button placement, one-handed use, ergonomics), battery_charging, screen_texture_colour (matte / nano-texture finish, colour, reflections), social_status (how it looks to others, using it in public, status / flex), availability_esim (can't buy it locally, import, eSIM-only).
Also give "overall": "positive", "mixed", "negative" or "neutral" (neutral = unboxing / news / no opinion), and "type": "review" (personal opinion), "news", "unboxing", "skit", or "other".

Reply with ONLY a JSON object mapping each video id to {"overall":..,"type":..,"topics":{topic:code,...}}. No commentary.

"""

def build(ids, cap=3200):
    parts = []
    for k in ids:
        t = re.sub(r'\s+', ' ', V[k].get('transcript') or '')[:cap]
        d = re.sub(r'\s+', ' ', V[k].get('desc') or '')[:200]
        parts.append(f"### id={k}\ncaption: {d}\ntranscript: {t}\n")
    return PROMPT_HEAD + "\n".join(parts)

def call(batch_name, ids):
    prompt = build(ids)
    q = json.dumps({"prompt": prompt, "timeout": 50})
    for attempt in range(3):
        p = subprocess.run(['monid', 'run', '-p', 'litescrape', '-e', '/google/gemini', '--query', q,
                            '-w', '120', '-j'], capture_output=True, text=True,
                           env=dict(os.environ, NO_COLOR='1'))
        out = p.stdout
        open(f'stance/raw_{batch_name}.json', 'w').write(out)
        try:
            d = json.loads(out)
            o = d.get('output')
            txt = o if isinstance(o, str) else json.dumps(o)
            # pull the reply text
            if isinstance(o, dict):
                txt = o.get('text') or o.get('response') or o.get('content') or json.dumps(o)
            m = re.search(r'\{.*\}', txt, re.S)
            res = json.loads(m.group(0))
            # handle escaped/nested
            if not any(k in res for k in ids):
                raise ValueError('ids missing')
            json.dump(res, open(f'stance/res_{batch_name}.json', 'w'))
            return batch_name, 'ok', len(res)
        except Exception as e:
            err = str(e)[:120]
    return batch_name, 'fail', err

if __name__ == '__main__':
    os.makedirs('stance', exist_ok=True)
    ids = json.load(open(sys.argv[1]))
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    batches = [(f"b{i:03d}", ids[i:i + size]) for i in range(0, len(ids), size)]
    batches = [b for b in batches if not os.path.exists(f'stance/res_{b[0]}.json')] if len(sys.argv) <= 3 else batches
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda b: call(*b), batches):
            print(*r, flush=True)

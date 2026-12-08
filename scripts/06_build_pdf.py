# Renders report/report.md (the editable source) into the dark PDF, with a cover and an evidence section.
import os, re, html, json, markdown
REPO = '/home/claude/iphone-duo-complaint-study'
os.chdir(REPO)
md = open('report/report.md').read()

# split off title block (everything before first '---')
body = md.split('---', 1)[1]
# evidence section placeholder -> real grid
import csv
EV = list(csv.reader(open('evidence/evidence.csv')))[1:]
cards = ''.join(f'<div class="ev"><img src="../evidence/{f}"><div class="evc"><b>{html.escape(t)}</b><p>{html.escape(d)}</p><span>{html.escape(c)}</span></div></div>'
                for f, t, d, c, link in EV)
body = re.sub(r"\*\(The 14 frames are in the PDF.*?\)\*", f'<div class="evgrid">{cards}</div><p class="small">Links to every original post: evidence/evidence.csv in the repository.</p>', body, flags=re.S)
h = markdown.markdown(body, extensions=['tables'])
# figures: wrap lone images with caption from alt text
h = re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?></p>', r'<figure><img src="\2"></figure>', h)
h = h.replace('<hr />', '')
# headings: each h2 starts on a new page except a few short ones
NEWPAGE = ['What Apple promised', 'Who I heard from', 'What people complain about', 'Does region matter', 'Retesting', 'How the story moved', 'Promise against reality',
           'Where you listen', 'On fake crack', 'What insiders said', 'The evidence', 'Who this is useful', 'Limits I']
for t in NEWPAGE:
    h = re.sub(rf'<h2>({re.escape(t)}[^<]*)</h2>', r'<h2 class="np">\1</h2>', h)

cover = '''<section class="cover">
<div class="kicker">Research report · December 2026 · version 2</div>
<h1>The iPhone Duo,<br><em>unfiltered.</em></h1>
<p class="cover-sub">What 3,522 posts, videos and comments across TikTok, YouTube, X and Reddit say about Apple's first foldable, and where they disagree with each other.</p>
<div class="cover-meta"><div><span>Window</span>Sept 9 – Dec 8, 2026</div><div><span>Opinion posts</span>1,330</div><div><span>Reach</span>44 countries · 18 languages</div><div><span>Method</span>AI-read, hand-checked, regression</div></div>
</section>'''

CSS = '''
@page{size:A4;margin:16mm 17mm 18mm;background:#0e1120;@bottom-left{content:"The iPhone Duo, unfiltered · v2";color:#6f6d85;font:7.5pt Inter}@bottom-right{content:counter(page);color:#6f6d85;font:7.5pt Inter}}
@page:first{margin:0}
*{box-sizing:border-box}
html,body{background:#0e1120}
body{margin:0;color:#dcd9e6;font-family:Inter,sans-serif;font-size:10.3pt;line-height:1.62}
h1,h2,h3{font-family:Lora,serif;font-weight:400;color:#f2eff7}
h2{font-size:21pt;line-height:1.2;margin:0 0 4mm}
h2.np{break-before:page}
h3{font-size:12.5pt;margin:6mm 0 2mm}
p{margin:0 0 3.2mm;max-width:168mm}
strong{color:#f2eff7;font-weight:600}
em{color:#cfe3f0}
ul,ol{margin:0 0 4mm;padding-left:6mm}
li{margin-bottom:2.2mm}
li::marker{color:#d8a978}
figure{margin:4mm 0 5mm;break-inside:avoid}
figure img{max-width:100%;max-height:118mm;display:block;margin:0 auto;border-radius:3px}
table{border-collapse:collapse;width:100%;font-size:9pt;margin:2mm 0 5mm;break-inside:avoid}
th{text-align:left;color:#9a98ad;font-weight:500;border-bottom:1px solid #2a2f4a;padding:2mm}
td{border-bottom:1px solid #1e2340;padding:2mm;vertical-align:top}
blockquote{border-left:2px solid #d8a978;margin:0;padding-left:4mm}
.small{font-size:8.5pt;color:#9a98ad}
.cover{height:297mm;width:210mm;position:relative;background:#0e1120 url(../export_assets/cover_bg.jpg) center/cover no-repeat;break-after:page}
.cover .kicker{position:absolute;top:22mm;left:20mm;font-size:8.5pt;letter-spacing:.18em;text-transform:uppercase;color:#9cc6e0}
.cover h1{position:absolute;left:20mm;right:20mm;bottom:105mm;font-size:52pt;line-height:1.02;margin:0}
.cover h1 em{font-style:italic;color:#cfe3f0}
.cover-sub{position:absolute;left:20mm;right:30mm;bottom:70mm;font-size:12.5pt;line-height:1.5;color:#d6d3e0;margin:0}
.cover-meta{position:absolute;left:20mm;right:20mm;bottom:24mm;display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;border-top:1px solid #3a4066;padding-top:5mm;font-size:9pt;color:#e9e6ef}
.cover-meta span{display:block;font-size:7.5pt;letter-spacing:.12em;text-transform:uppercase;color:#9a98ad;margin-bottom:1mm}
.evgrid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;margin-top:3mm}
.ev{background:#161a2e;border:1px solid #23284a;border-radius:4px;overflow:hidden;break-inside:avoid}
.ev img{width:100%;height:50mm;object-fit:cover;display:block;background:#000}
.evc{padding:2.5mm 3mm;font-size:7.8pt;line-height:1.45}
.evc b{display:block;color:#9cc6e0;font-weight:500;margin-bottom:1mm}
.evc p{margin:0 0 1mm;color:#d9d5e3}
.evc span{color:#7f7d95}
'''
os.makedirs('export_assets', exist_ok=True)
import shutil; shutil.copy('/home/claude/study/export/cover_bg.jpg', 'export_assets/cover_bg.jpg')
open('report/_render.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cover}{h}</body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(); pg.goto('file://' + os.path.abspath('report/_render.html')); pg.wait_for_timeout(1500)
    pg.pdf(path='report/iPhone Duo Unfiltered v2.pdf', prefer_css_page_size=True, print_background=True)
    b.close()
os.remove('report/_render.html'); shutil.rmtree('export_assets')
print('pdf', os.path.getsize('report/iPhone Duo Unfiltered v2.pdf'))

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
<div class="kicker">Research report · December 2026</div>
<h1>The iPhone Duo, unfiltered</h1>
<p class="cover-sub">What 3,522 posts, videos and comments on TikTok, YouTube, X and Reddit say about Apple's first foldable, and where they disagree with each other.</p>
<table class="cover-meta"><tr><th>Period</th><th>Opinion posts</th><th>Coverage</th><th>Platforms</th></tr>
<tr><td>Sept 9 – Dec 8, 2026</td><td>1,330</td><td>44 countries, 18 languages</td><td>TikTok, YouTube, X, Reddit</td></tr></table>
</section>'''

CSS = '''
@page{size:A4;margin:18mm 18mm 20mm;@bottom-left{content:"The iPhone Duo, unfiltered";color:#888;font:8pt Inter}@bottom-right{content:counter(page);color:#888;font:8pt Inter}}
@page:first{@bottom-left{content:none}@bottom-right{content:none}}
*{box-sizing:border-box}
body{margin:0;color:#1a1a1a;font-family:Inter,sans-serif;font-size:10.5pt;line-height:1.6;background:#fff}
h1,h2,h3{font-family:Lora,serif;font-weight:600;color:#111}
h2{font-size:18pt;line-height:1.25;margin:0 0 4mm;padding-bottom:2mm;border-bottom:1px solid #ddd}
h2.np{break-before:page}
h3{font-size:12.5pt;margin:6mm 0 2mm}
p{margin:0 0 3.2mm}
strong{font-weight:600;color:#111}
em{color:#333}
ul,ol{margin:0 0 4mm;padding-left:6mm}
li{margin-bottom:2mm}
figure{margin:4mm 0 6mm;break-inside:avoid}
figure img{max-width:100%;max-height:120mm;display:block;margin:0 auto;border:1px solid #eee}
table{border-collapse:collapse;width:100%;font-size:9.5pt;margin:2mm 0 5mm;break-inside:avoid}
th{text-align:left;color:#555;font-weight:600;border-bottom:1.5px solid #1a1a1a;padding:1.8mm 2mm}
td{border-bottom:1px solid #e3e3e3;padding:1.8mm 2mm;vertical-align:top}
.small{font-size:8.5pt;color:#666}
.cover{break-after:page}
.cover .kicker{font-size:9pt;letter-spacing:.12em;text-transform:uppercase;color:#1f5f99;margin-top:40mm}
.cover h1{font-size:36pt;line-height:1.1;margin:6mm 0 8mm;border:none}
.cover-sub{font-size:13pt;line-height:1.5;color:#333;max-width:150mm}
table.cover-meta{margin-top:110mm;font-size:9.5pt}
.evgrid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:4mm;margin-top:3mm}
.ev{border:1px solid #ddd;break-inside:avoid}
.ev img{width:100%;height:48mm;object-fit:cover;display:block;background:#000}
.evc{padding:2.5mm 3mm;font-size:8pt;line-height:1.45}
.evc b{display:block;color:#1f5f99;font-weight:600;margin-bottom:1mm}
.evc p{margin:0 0 1mm;color:#222}
.evc span{color:#777}
'''
import shutil
open('report/_render.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{cover}{h}</body></html>')
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(); pg.goto('file://' + os.path.abspath('report/_render.html')); pg.wait_for_timeout(1500)
    pg.pdf(path='report/iPhone Duo Unfiltered v2.pdf', prefer_css_page_size=True, print_background=True)
    b.close()
os.remove('report/_render.html')
print('pdf', os.path.getsize('report/iPhone Duo Unfiltered v2.pdf'))

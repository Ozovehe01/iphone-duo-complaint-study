# Builds the Excel workbook from stats_out.json, stats2_out.json and rows_full.csv. Summary sheet uses live formulas.
import json, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
OUT = '/home/claude/iphone-duo-complaint-study/data/iPhone Duo Study Data.xlsx'
o = json.load(open('stats_out.json')); s2 = json.load(open('stats2_out.json')); R = pd.read_csv('rows_full.csv')
L = {"apps_not_optimized": "Apps don't fit screen", "camera": "Camera", "durability_crease": "Durability / crease", "price_value": "Price / value", "weight_size_buttons": "Weight / size / buttons",
     "no_face_id": "No Face ID", "lag_glitches": "Lag / glitches", "battery_charging": "Battery", "screen_texture_colour": "Matte screen / colour", "availability_esim": "Availability / eSIM",
     "social_status": "Social / status", "hinge_feel": "Hinge feel", "after_sales": "Repair / replacement experience"}
T = list(L); T11 = T[:11]
CL = ['Anglosphere', 'Europe', 'East Asia', 'Southeast Asia', 'South Asia', 'Middle East & N. Africa', 'Sub-Saharan Africa', 'Latin America']
F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True, color='FFFFFF'); FT = Font(name='Arial', size=14, bold=True); FN = Font(name='Arial', size=9, italic=True, color='666666')
HF = PatternFill('solid', fgColor='1F2A44'); thin = Side(style='thin', color='DDDDDD')
SRC = 'Source: 3,522 public TikTok, YouTube, X & Reddit posts (Sept 9 – Dec 8 2026), AI-coded and hand-checked; statistics in Python (statsmodels). Percentages stored as fractions.'
P = lambda v: None if v is None else v / 100
wb = Workbook()
def sheet(name, title, headers, rows, note, widths=None, fmt=None):
    ws = wb.create_sheet(name); ws['A1'] = title; ws['A1'].font = FT; ws['A2'] = note; ws['A2'].font = FN
    for j, h in enumerate(headers, 1):
        c = ws.cell(4, j, h); c.font = FB; c.fill = HF; c.alignment = Alignment(wrap_text=True, vertical='center')
    for i, r in enumerate(rows, 5):
        for j, v in enumerate(r, 1):
            c = ws.cell(i, j, v); c.font = F; c.border = Border(bottom=thin)
            if fmt and j in fmt: c.number_format = fmt[j]
    for j, w in enumerate(widths or [24] * len(headers), 1): ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = 'A5'; return ws
ws = wb.active; ws.title = 'README'
lines = [('iPhone Duo, unfiltered: data workbook (v2)', FT), ('', F), ('Sheets', Font(name='Arial', size=11, bold=True)),
 ('Summary: live formulas over "Coded posts". Filter or edit codes there and the rates update.', F),
 ('Topics: complaint rate by topic, overall and per platform.', F), ('Where you listen: complaint rates for all platforms, without Reddit, video only, and Reddit only.', F),
 ('Promise vs reality: complaint vs praise share for each launch claim.', F), ('Region x Topic, Region tests, Hypotheses: the regional analysis (platform-adjusted).', F),
 ('Weekly, Launch vs later, Daily timeline: how the conversation moved.', F), ('Platform tone, Shop ads: mood by platform; shop ads by region.', F),
 ('Evidence: the 14 frames with links.', F), ('Coded posts: one row per post (3,522), with codes C complaint, P praise, M mixed.', F), ('', F),
 ('Opinion post = review or unboxing with a positive, mixed or negative verdict. Complaint = C or M.', F),
 ('Region: TikTok account country; YouTube search market; X post language; Reddit country subreddit, else Global (Reddit).', F), (SRC, FN)]
for i, (t, f) in enumerate(lines, 1): ws.cell(i, 1, t).font = f
ws.column_dimensions['A'].width = 130
# coded posts
cols = ['id', 'platform', 'cluster', 'country', 'lang', 'date', 'type', 'overall', 'eng', 'url'] + T
C = R[cols].copy(); C['date'] = pd.to_datetime(C['date'], errors='coerce').dt.strftime('%Y-%m-%d'); C = C.astype(object).where(pd.notnull(C), None)
cp = wb.create_sheet('Coded posts')
hdr = ['ID', 'Platform', 'Region', 'Country', 'Language', 'Date', 'Type', 'Verdict', 'Views/score', 'URL'] + [L[t] for t in T] + ['Opinion post? (formula)']
for j, h in enumerate(hdr, 1):
    c = cp.cell(1, j, h); c.font = FB; c.fill = HF; c.alignment = Alignment(wrap_text=True)
n = len(C)
for i, row in enumerate(C.itertuples(index=False), 2):
    for j, v in enumerate(row, 1): cp.cell(i, j, v).font = F
    cp.cell(i, len(hdr), f'=IF(AND(OR(G{i}="review",G{i}="unboxing"),OR(H{i}="positive",H{i}="mixed",H{i}="negative")),1,0)').font = F
for j, w in enumerate([22, 14, 20, 9, 9, 11, 10, 10, 12, 40] + [12] * len(T) + [12], 1): cp.column_dimensions[get_column_letter(j)].width = w
cp.freeze_panes = 'C2'; cp.auto_filter.ref = f'A1:{get_column_letter(len(hdr))}{n + 1}'
last = n + 1; opc = get_column_letter(len(hdr))
sm = wb.create_sheet('Summary', 1)
sm['A1'] = 'Live summary (formulas over "Coded posts")'; sm['A1'].font = FT; sm['A2'] = 'Recalculates from the Coded posts sheet. Matches the "Topics" sheet, which was computed in Python.'; sm['A2'].font = FN
sm['A4'] = 'Posts coded'; sm['B4'] = f"=COUNTA('Coded posts'!A2:A{last})"
sm['A5'] = 'Opinion posts'; sm['B5'] = f"=SUM('Coded posts'!{opc}2:{opc}{last})"
for r in (4, 5): sm[f'A{r}'].font = Font(name='Arial', size=10, bold=True); sm[f'B{r}'].font = F; sm[f'B{r}'].number_format = '#,##0'
for j, h in enumerate(['Topic', 'All opinion posts', 'TikTok', 'YouTube', 'X', 'Reddit'], 1):
    c = sm.cell(7, j, h); c.font = FB; c.fill = HF; c.alignment = Alignment(wrap_text=True)
op = f"'Coded posts'!{opc}2:{opc}{last}"; pl = f"'Coded posts'!B2:B{last}"
for k, t in enumerate(T):
    r = 8 + k; col = get_column_letter(11 + k); rng = f"'Coded posts'!{col}2:{col}{last}"
    sm.cell(r, 1, L[t]).font = F
    sm.cell(r, 2, f'=IFERROR((COUNTIFS({op},1,{rng},"C")+COUNTIFS({op},1,{rng},"M"))/$B$5,0)')
    for j, p in enumerate(['TikTok', 'YouTube', 'X', 'Reddit*'], 3):
        sm.cell(r, j, f'=IFERROR((COUNTIFS({op},1,{rng},"C",{pl},"{p}")+COUNTIFS({op},1,{rng},"M",{pl},"{p}"))/COUNTIFS({op},1,{pl},"{p}"),0)')
    for j in range(2, 7): sm.cell(r, j).number_format = '0.0%'; sm.cell(r, j).font = F
sm.column_dimensions['A'].width = 30
for c in 'BCDEF': sm.column_dimensions[c].width = 16
sheet('Topics', 'Complaint rate by topic and platform (11 original topics)', ['Topic', 'All', 'TikTok', 'YouTube', 'X', 'Reddit'],
      [[L[t]] + [P(o['prev_platform'][p][t]) for p in ['All', 'TikTok', 'YouTube', 'X', 'Reddit']] for t in T11] +
      [[L[t], P(s2['new_topics'][t]['all'])] + [P(s2['new_topics'][t][p]) for p in ['TikTok', 'YouTube', 'X', 'Reddit']] for t in ['hinge_feel', 'after_sales']],
      SRC, [30, 10, 10, 10, 10, 10], {j: '0.0%' for j in range(2, 7)})
V = s2['rank_views']; lenses = ['All platforms', 'Without Reddit', 'Video only (TikTok + YouTube)', 'Reddit only']
sheet('Where you listen', 'Complaint rates under four views of the data', ['Topic'] + [f"{l} (n={V[l]['n']})" for l in lenses],
      [[L[t]] + [P(V[l][t]) for l in lenses] for t in T if t in V['All platforms']], SRC, [30, 16, 16, 20, 16], {j: '0.0%' for j in range(2, 6)})
PV = s2['praise_vs_complaint']
promise = {'durability_crease': '"durable", 100+ part hinge', 'screen_texture_colour': 'nano-texture minimises crease', 'apps_not_optimized': 'Apple apps optimised; new APIs',
           'battery_charging': 'up to 24 h mixed use', 'no_face_id': 'Touch ID on side button', 'camera': 'under-display camera; 48MP', 'weight_size_buttons': 'comfortable one-handed',
           'hinge_feel': 'hinge "effortlessly smooth"', 'price_value': '$1,999', 'availability_esim': '70+ countries Oct 23; eSIM-only'}
sheet('Promise vs reality', 'Launch claims vs complaint and praise share (opinion posts)', ['Topic', 'Apple promise', 'Complain', 'Praise', 'Net (praise − complain)'],
      [[L[t], promise[t], P(PV[t]['complain']), P(PV[t]['praise']), None] for t in promise], 'Promises from Apple Newsroom, Sept 9 2026. ' + SRC, [30, 34, 12, 12, 18], {3: '0.0%', 4: '0.0%', 5: '0.0%'})
pvs = wb['Promise vs reality']
for i in range(5, 5 + len(promise)): pvs.cell(i, 5, f'=D{i}-C{i}').number_format = '0.0%'; pvs.cell(i, 5).font = F
R11 = o['region_topic']
sheet('Region x Topic', 'Complaint rate by region (opinion posts)', ['Region', 'n'] + [L[t] for t in T11],
      [[c, o['cluster_n'][c]] + [P(R11[c][t]) for t in T11] for c in CL], SRC + ' South Asia and Sub-Saharan Africa are small samples.', [24, 7] + [13] * 11, {j: '0.0%' for j in range(3, 14)})
rt = [[L.get(t, 'Overall negative verdict'), v['LR'], v['df'], v['p'], 'yes' if v['p'] < 0.05 else 'no'] for t, v in o['region_effect'].items() if v.get('LR') is not None]
rt += [[L['hinge_feel'], None, None, s2['region_p_hinge_feel'], 'no'], [L['after_sales'], None, None, s2['region_p_after_sales'], 'no']]
sheet('Region tests', 'Does region matter? Logistic regression (region + platform), likelihood-ratio test', ['Topic', 'LR chi-square', 'df', 'p-value', 'Significant (p<0.05)'], rt, SRC, [30, 14, 6, 12, 16], {2: '0.0', 4: '0.0000'})
names = ['West (Anglosphere+Europe) complains more about price than East Asia', 'East Asia complains more about weight, size & buttons than Anglosphere', 'East Asia worries more about cracking than Anglosphere', 'Anglosphere focuses more on the matte screen than other regions']
sheet('Hypotheses', "Pilot study's claims retested", ['ID', 'Claim', 'Group A rate', 'Group B rate', 'n A', 'n B', 'Odds ratio', 'CI low', 'CI high', 'p-value', 'Verdict'],
      [[h['label'].split()[0], names[i], P(h['rate_A']), P(h['rate_B']), h['nA'], h['nB'], h['OR'], h['lo'], h['hi'], h['p'], 'Leans yes, not significant' if h['p'] < 0.1 else 'Not supported'] for i, h in enumerate(o['hypotheses'])],
      SRC, [6, 60, 12, 12, 7, 7, 11, 9, 9, 10, 24], {3: '0.0%', 4: '0.0%', 10: '0.000'})
W2 = s2['weekly2']
sheet('Weekly', 'Weekly share of opinion posts raising each topic (weeks with 15+ posts)', ['Week starting', 'Posts'] + [L[t] for t in T],
      [[k, v['n']] + [P(v[t]) for t in T] for k, v in W2.items()], SRC, [14, 8] + [13] * len(T), {j: '0.0%' for j in range(3, 3 + len(T))})
ph = [[L.get(t, 'Overall negative verdict'), P(v['launch']), P(v['later']), round(v['later'] - v['launch'], 1), v['p']] for t, v in o['phase'].items()]
ph += [[L[t], P(s2[f'phase_{t}']['launch']), P(s2[f'phase_{t}']['later']), round(s2[f'phase_{t}']['later'] - s2[f'phase_{t}']['launch'], 1), s2[f'phase_{t}']['p']] for t in ['hinge_feel', 'after_sales']]
sheet('Launch vs later', 'Before Nov 1 vs from Nov 1, 2026 (chi-square)', ['Topic', 'Before Nov 1', 'From Nov 1', 'Change (pts)', 'p-value'], ph, SRC, [30, 13, 13, 13, 11], {2: '0.0%', 3: '0.0%', 5: '0.0000'})
sheet('Daily timeline', 'Complaint posts per day (all post types)', ['Date', 'Posts', 'Durability', 'Hinge feel', 'Repair/replacement', "Apps don't fit", 'Price'],
      [[k, v['posts'], v['durability'], v['hinge'], v['after_sales'], v['apps'], v['price']] for k, v in sorted(s2['daily'].items())],
      'Counts depend on what search returned; read the shape. Events: Sept 9 keynote; Oct 16 pre-orders; Oct 23 launch; Oct 26 Apple statement; late Nov repair switch; Dec 2 parts shortage.', [12, 8, 11, 11, 16, 13, 8])
sheet('Platform tone', 'Verdict of opinion posts by platform', ['Platform', 'Opinion posts', 'Positive', 'Mixed', 'Negative'],
      [[p, o['op_by_platform'][p], P(v.get('positive', 0)), P(v.get('mixed', 0)), P(v.get('negative', 0))] for p, v in o['verdict_platform'].items()], SRC, [14, 14, 11, 11, 11], {3: '0.0%', 4: '0.0%', 5: '0.0%'})
sheet('Shop ads', 'Share of TikTok iPhone Duo videos that are phone-shop ads', ['Region', 'TikTok videos', 'Shop-ad share'],
      [[c, v['n'], P(v['ad'])] for c, v in o['tt_ad_share'].items() if v['n']], SRC, [24, 14, 14], {3: '0.0%'})
import csv
ev = list(csv.reader(open('/home/claude/iphone-duo-complaint-study/evidence/evidence.csv')))[1:]
es = sheet('Evidence', 'Visual evidence frames (images in the evidence/ folder)', ['File', 'What', 'Description', 'Creator', 'Link'], ev, 'Frames picked by hand at the moment creators show the problem.', [40, 34, 70, 24, 60])
for i in range(5, 5 + len(ev)):
    c = es.cell(i, 5); c.hyperlink = c.value; c.font = Font(name='Arial', size=10, color='0563C1', underline='single')
wb.move_sheet('Coded posts', offset=len(wb.sheetnames))
wb.save(OUT); print('saved')

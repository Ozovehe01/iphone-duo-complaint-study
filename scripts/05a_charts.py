import json, os, math
import numpy as np, pandas as pd
import matplotlib
import matplotlib.ticker
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap

os.chdir('/home/claude/study')
OUT = 'export/charts'; os.makedirs(OUT, exist_ok=True)
o = json.load(open('stats_out.json'))

# ---- palette: night-sky navy, misty off-white, lightning blue, dusk mauve, ember sand
BG = '#0e1120'; PANEL = '#161a2e'; FG = '#e9e6ef'; MUTED = '#9a98ad'; GRID = '#2a2f4a'
BLUE = '#9cc6e0'; MAUVE = '#b18bb8'; SAND = '#d8a978'; TEAL = '#7fb8a4'; RED = '#e0787a'; GREEN = '#86c49a'
SERIES = [BLUE, SAND, MAUVE, TEAL]
CMAP = LinearSegmentedColormap.from_list('night', ['#171b31', '#2c3a63', '#5a7fae', '#9cc6e0', '#eef5fb'])

plt.rcParams.update({
    'font.family': 'Inter', 'font.size': 10.5, 'text.color': FG, 'axes.labelcolor': MUTED,
    'xtick.color': MUTED, 'ytick.color': FG, 'axes.edgecolor': GRID, 'axes.facecolor': BG,
    'figure.facecolor': BG, 'savefig.facecolor': BG, 'axes.titlecolor': FG,
    'axes.spines.top': False, 'axes.spines.right': False, 'svg.fonttype': 'none'})
SERIF = 'Lora'

L = {"apps_not_optimized": "Apps don't fit screen", "camera": "Camera", "durability_crease": "Durability / crease",
     "price_value": "Price / value", "weight_size_buttons": "Weight / size / buttons", "no_face_id": "No Face ID",
     "lag_glitches": "Lag / glitches", "battery_charging": "Battery", "screen_texture_colour": "Matte screen / colour",
     "availability_esim": "Availability / eSIM", "social_status": "Social / status"}
ORDER = sorted(L, key=lambda t: -o['prev_platform']['All'][t])
CL = ['Anglosphere', 'Europe', 'East Asia', 'Southeast Asia', 'South Asia', 'Middle East & N. Africa', 'Sub-Saharan Africa', 'Latin America']
SRC = 'Source: 3,522 public TikTok, YouTube, X & Reddit posts, Sept 9 – Dec 8 2026; AI-coded, hand-checked.'

def frame(fig, title, sub, note=SRC):
    fig.text(0.04, 0.965, title, fontsize=17, family=SERIF, color=FG, va='top')
    fig.text(0.04, 0.905, sub, fontsize=10, color=MUTED, va='top', wrap=True)
    fig.text(0.04, 0.025, note, fontsize=7.5, color=MUTED, va='bottom')

def save(fig, name):
    fig.savefig(f'{OUT}/{name}.png', dpi=300)
    fig.savefig(f'{OUT}/{name}.svg')
    plt.close(fig)

# 01 overall complaint rate
fig = plt.figure(figsize=(10, 6.2)); ax = fig.add_axes([0.27, 0.1, 0.66, 0.74])
vals = [o['prev_platform']['All'][t] for t in ORDER][::-1]; labs = [L[t] for t in ORDER][::-1]
bars = ax.barh(labs, vals, color=[BLUE if v == max(vals) else '#5a7fae' for v in vals], height=0.62)
for b, v in zip(bars, vals): ax.text(v + 0.5, b.get_y() + b.get_height() / 2, f'{v:.1f}%', va='center', fontsize=10, color=FG)
ax.set_xlim(0, max(vals) * 1.15); ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.spines['left'].set_color(GRID)
ax.tick_params(axis='y', length=0)
frame(fig, 'What people complain about', f"Share of {o['n_opinion']:,} opinion posts raising each complaint (a post can raise several)")
save(fig, '01_complaints_overall')

# 02 platform heatmap
plats = ['TikTok', 'YouTube', 'X', 'Reddit']
M = np.array([[o['prev_platform'][p][t] for p in plats] for t in ORDER])
fig = plt.figure(figsize=(10, 6.6)); ax = fig.add_axes([0.27, 0.08, 0.66, 0.74])
ax.imshow(M, cmap=CMAP, aspect='auto', vmin=0, vmax=M.max())
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f'{M[i, j]:.0f}%', ha='center', va='center', fontsize=10, color=BG if M[i, j] > M.max() * 0.6 else FG)
ax.set_xticks(range(4), [f"{p}\n(n={o['op_by_platform'][p]})" for p in plats]); ax.xaxis.tick_top(); ax.tick_params(length=0, colors=FG)
ax.set_yticks(range(len(ORDER)), [L[t] for t in ORDER]); [s.set_visible(False) for s in ax.spines.values()]
frame(fig, 'Each platform complains differently', 'Share of opinion posts raising each complaint, by platform. Video reviews list more specific issues; Reddit focuses on breakage.')
save(fig, '02_complaints_by_platform')

# 03 region heatmap
R = np.array([[o['region_topic'][c][t] for t in ORDER] for c in CL])
fig = plt.figure(figsize=(12.5, 7.2)); ax = fig.add_axes([0.2, 0.06, 0.72, 0.58])
ax.imshow(R, cmap=CMAP, aspect='auto', vmin=0, vmax=R.max())
for i in range(R.shape[0]):
    for j in range(R.shape[1]):
        ax.text(j, i, f'{R[i, j]:.0f}', ha='center', va='center', fontsize=9.5, color=BG if R[i, j] > R.max() * 0.6 else FG)
ax.set_xticks(range(len(ORDER)), [L[t] for t in ORDER], rotation=35, ha='left'); ax.xaxis.tick_top(); ax.tick_params(length=0, colors=FG)
ax.set_yticks(range(len(CL)), [f"{c}  (n={o['cluster_n'][c]})" for c in CL]); [s.set_visible(False) for s in ax.spines.values()]
sig = [t for t, v in o['region_effect'].items() if (v.get('p') or 1) < 0.05 and t in L]
for t in sig:
    j = ORDER.index(t); ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, len(CL), fill=False, ec=SAND, lw=2))
frame(fig, 'Complaints by region', '% of each region\'s opinion posts raising each complaint. Gold outline = region effect significant after controlling for platform (p < 0.05).',
      SRC + ' South Asia and Sub-Saharan Africa are small samples.')
save(fig, '03_complaints_by_region_heatmap')

# 04 region-effect significance
rows = [(t, v['p']) for t, v in o['region_effect'].items() if v.get('p') is not None]
rows.sort(key=lambda r: r[1])
fig = plt.figure(figsize=(10, 6.4)); ax = fig.add_axes([0.3, 0.17, 0.6, 0.67])
labs = [L.get(t, 'Overall negative verdict') for t, _ in rows][::-1]; vals = [-math.log10(max(p, 1e-6)) for _, p in rows][::-1]
cols = [SAND if p < 0.05 else '#4a5378' for _, p in rows][::-1]
ax.barh(labs, vals, color=cols, height=0.6)
ax.axvline(-math.log10(0.05), color=RED, ls='--', lw=1); ax.text(-math.log10(0.05) + 0.05, len(labs) - 0.4, 'p = 0.05', color=RED, fontsize=9)
for i, (t, p) in enumerate(rows[::-1]): ax.text(vals[i] + 0.05, i, f'p={p:.2g}', va='center', fontsize=9, color=MUTED)
ax.set_xlabel('Strength of regional difference  (−log10 p, controlling for platform)'); ax.tick_params(axis='y', length=0)
frame(fig, 'Does region really matter?', 'Only weight/size/buttons and lag/glitches differ significantly by region once platform is accounted for.')
save(fig, '04_region_effect_tests')

# 05 forest plot
H = o['hypotheses']
names = ['H1  West complains more about price\n      than East Asia', 'H2  East Asia complains more about\n      weight, size & buttons', 'H2b East Asia worries more about\n      cracking & crease', 'H3  English speakers focus on the\n      matte screen']
fig = plt.figure(figsize=(11, 5.8)); ax = fig.add_axes([0.33, 0.15, 0.47, 0.66])
for i, h in enumerate(H):
    y = len(H) - 1 - i
    c = GREEN if (h['p'] < 0.05 and h['OR'] > 1) else (SAND if h['p'] < 0.1 else MUTED)
    ax.plot([h['lo'], h['hi']], [y, y], color=c, lw=2.5); ax.plot(h['OR'], y, 'o', color=c, ms=9)
    ax.text(1.03, y, f"OR {h['OR']}  ({h['lo']}–{h['hi']})\np = {h['p']:.2g}", va='center', fontsize=9, color=FG, transform=ax.get_yaxis_transform())
ax.axvline(1, color=MUTED, ls='--', lw=1)
ax.set_xscale('log'); ax.set_xlim(0.3, 4); ax.set_xticks([0.3, 0.5, 1, 2, 4], ['0.3', '0.5', '1', '2', '4']); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.tick_params(axis='x', which='minor', length=0)
ax.set_yticks(range(len(H)), names[::-1], fontsize=9.5); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Odds ratio (platform-adjusted, 95% CI)   ← less likely   |   more likely →')
frame(fig, "Retesting the first study's claims", 'None of the original regional patterns holds clearly on the larger sample; East Asia handling (H2) leans the same way (p≈0.08).')
save(fig, '05_hypotheses_forest_plot')

# 06 weekly lines
W = pd.DataFrame([dict(week=k, **v) for k, v in o['weekly'].items()]); W['week'] = pd.to_datetime(W['week'])
fig = plt.figure(figsize=(11, 6)); ax = fig.add_axes([0.08, 0.13, 0.88, 0.68])
for k, c in zip(['durability_crease', 'price_value', 'apps_not_optimized', 'camera'], SERIES):
    ax.plot(W['week'], W[k], marker='o', color=c, lw=2.2, label=L[k])
ax.axvline(pd.Timestamp('2026-10-19'), color=MUTED, ls=':', lw=1); ax.text(pd.Timestamp('2026-10-20'), ax.get_ylim()[1] * 0.95, 'release week', color=MUTED, fontsize=9)
ax.yaxis.set_major_formatter(lambda v, p: f'{v:.0f}%'); ax.grid(axis='y', color=GRID, lw=0.8); ax.tick_params(axis='y', colors=MUTED)
ax.legend(frameon=False, ncol=4, loc='upper left', bbox_to_anchor=(0, 1.08), labelcolor=FG)
import matplotlib.dates as mdates
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
frame(fig, 'How the conversation moved', 'Weekly share of opinion posts: price at the announcement, cracked screens at release, everyday friction since. Weeks with 15+ posts.')
save(fig, '06_weekly_trends')

# 07 launch vs later dumbbell
P = o['phase']; keys = [k for k in ORDER] + ['negative']
keys.sort(key=lambda k: P[k]['later'] - P[k]['launch'])
fig = plt.figure(figsize=(10, 6.8)); ax = fig.add_axes([0.28, 0.1, 0.62, 0.68])
for i, k in enumerate(keys):
    a, b, p = P[k]['launch'], P[k]['later'], P[k]['p']
    col = (RED if b > a else GREEN) if p < 0.05 else MUTED
    ax.plot([a, b], [i, i], color=col, lw=2); ax.plot(a, i, 'o', color='#5a7fae', ms=7); ax.plot(b, i, 'o', color=col, ms=8)
    ax.text(max(a, b) + 1.2, i, f"{b - a:+.1f} pts" + (' *' if p < 0.05 else ''), va='center', fontsize=9, color=FG if p < 0.05 else MUTED)
ax.set_yticks(range(len(keys)), [L.get(k, 'Overall negative verdict') for k in keys]); ax.tick_params(axis='y', length=0)
ax.xaxis.set_major_formatter(lambda v, p: f'{v:.0f}%'); ax.grid(axis='x', color=GRID, lw=0.8)
ax.plot([], [], 'o', color='#5a7fae', label=f"Before Nov 1 (n={o['phase_n']['launch']})"); ax.plot([], [], 'o', color=RED, label=f"From Nov 1 (n={o['phase_n']['later']})")
ax.legend(frameon=False, ncol=2, loc='upper left', bbox_to_anchor=(0, 1.09), labelcolor=FG)
frame(fig, 'Launch buzz vs. living with it', 'Complaint share before vs. after Nov 1. * = significant change (chi-square p < 0.05). App fit, camera, Face ID and handling complaints all grew.')
save(fig, '07_launch_vs_later')

# 08 platform tone
V = o['verdict_platform']; pl = sorted(V, key=lambda p: V[p].get('negative', 0))
fig = plt.figure(figsize=(10, 4.6)); ax = fig.add_axes([0.16, 0.16, 0.78, 0.58])
left = np.zeros(len(pl))
for k, c in [('positive', GREEN), ('mixed', '#5d6488'), ('negative', RED)]:
    v = np.array([V[p].get(k, 0) for p in pl]); ax.barh([f"{p}  (n={o['op_by_platform'][p]})" for p in pl], v, left=left, color=c, height=0.6, label=k.capitalize())
    for i, (l, w) in enumerate(zip(left, v)):
        if w > 7: ax.text(l + w / 2, i, f'{w:.0f}%', ha='center', va='center', color=BG if k != 'mixed' else FG, fontsize=10)
    left += v
ax.set_xlim(0, 100); ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.tick_params(axis='y', length=0)
ax.legend(frameon=False, ncol=3, loc='upper left', bbox_to_anchor=(0, 1.16), labelcolor=FG)
frame(fig, 'Each platform has its own mood', 'Overall verdict of opinion posts. Reddit and X lean negative; YouTube reviews are mostly mixed.')
save(fig, '08_platform_tone')

# 09 shop ads
A = [(c, v['ad'], v['n']) for c, v in o['tt_ad_share'].items() if v['n']]; A.sort(key=lambda r: r[1])
fig = plt.figure(figsize=(10, 5.2)); ax = fig.add_axes([0.3, 0.12, 0.62, 0.7])
ax.barh([f'{c}  ({n})' for c, _, n in A], [a for _, a, _ in A], color=[RED if a >= 25 else '#5a7fae' for _, a, _ in A], height=0.6)
for i, (_, a, _) in enumerate(A): ax.text(a + 1, i, f'{a:.0f}%', va='center', color=FG)
ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False); ax.tick_params(axis='y', length=0); ax.set_xlim(0, 75)
frame(fig, 'In Africa and the Middle East, TikTok is a shop window', 'Share of each region\'s TikTok iPhone Duo videos that are phone-shop ads rather than opinions (number of videos in brackets).')
save(fig, '09_shop_ads_by_region')

# 10 sample composition
I = pd.DataFrame(json.load(open('rows.json')))
I['plat'] = I['platform'].replace({'Reddit comment': 'Reddit'})
ct = pd.crosstab(I['cluster'], I['plat']).reindex(CL + ['Global (Reddit)']).fillna(0)
fig = plt.figure(figsize=(10, 6.2)); ax = fig.add_axes([0.27, 0.1, 0.66, 0.64])
left = np.zeros(len(ct))
for p, c in zip(['TikTok', 'YouTube', 'X', 'Reddit'], [MAUVE, RED, BLUE, SAND]):
    v = ct[p].values if p in ct else np.zeros(len(ct)); ax.barh(ct.index, v, left=left, color=c, height=0.6, label=p); left += v
for i, t in enumerate(left): ax.text(t + 10, i, f'{int(t):,}', va='center', fontsize=9, color=FG)
ax.invert_yaxis(); ax.tick_params(axis='y', length=0); ax.grid(axis='x', color=GRID, lw=0.8)
ax.legend(frameon=False, ncol=4, loc='upper left', bbox_to_anchor=(0, 1.11), labelcolor=FG)
frame(fig, 'Who we heard from', f"{len(I):,} coded posts, videos and comments by region and platform (X by language; Reddit without a country = Global).")
save(fig, '10_sample_by_region_platform')
print(sorted(os.listdir(OUT)))

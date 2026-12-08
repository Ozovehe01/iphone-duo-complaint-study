# All 13 charts in a plain, standard style (white background, descriptive titles, labelled axes).
import json, os, math
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter, NullFormatter

os.chdir('/home/claude/study')
OUT = '/home/claude/iphone-duo-complaint-study/charts'
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
o = json.load(open('stats_out.json')); s2 = json.load(open('stats2_out.json'))
R = pd.read_csv('rows_full.csv')
OP = R[R['type'].isin(['review', 'unboxing']) & R['overall'].isin(['positive', 'mixed', 'negative'])].copy()
OP['plat'] = OP['platform'].replace({'Reddit comment': 'Reddit'})
N = len(OP)

INK = '#1a1a1a'; GREY = '#5f6368'; LIGHT = '#9aa0a6'; GRID = '#e8e8e8'
BLUE = '#1f5f99'; ORANGE = '#d9822b'; RED = '#c0392b'; GREEN = '#2e8b57'; MIDGREY = '#b8bcc2'; PALEBLUE = '#9ec3e6'
plt.rcParams.update({
    'font.family': 'Inter', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': GREY, 'axes.labelsize': 9.5,
    'xtick.color': GREY, 'ytick.color': INK, 'xtick.labelsize': 9.5, 'ytick.labelsize': 10,
    'axes.edgecolor': '#c8c8c8', 'axes.facecolor': 'white', 'figure.facecolor': 'white', 'savefig.facecolor': 'white',
    'axes.spines.top': False, 'axes.spines.right': False, 'svg.fonttype': 'none', 'legend.fontsize': 9.5})

L = {"durability_crease": "Durability / crease", "weight_size_buttons": "Weight, size, buttons", "price_value": "Price / value",
     "apps_not_optimized": "Apps don't fit screen", "camera": "Camera", "no_face_id": "No Face ID", "hinge_feel": "Hinge feel",
     "lag_glitches": "Lag / glitches", "screen_texture_colour": "Matte screen / colour", "availability_esim": "Availability / eSIM",
     "after_sales": "Repair / replacement", "battery_charging": "Battery", "social_status": "Social / status"}
T = list(L)
CL = ['Anglosphere', 'Europe', 'East Asia', 'Southeast Asia', 'South Asia', 'Middle East & N. Africa', 'Sub-Saharan Africa', 'Latin America']
SHORT = {'Anglosphere': 'US, UK, CA, AU', 'Europe': 'Europe', 'East Asia': 'East Asia', 'Southeast Asia': 'Southeast Asia', 'South Asia': 'South Asia',
         'Middle East & N. Africa': 'Middle East', 'Sub-Saharan Africa': 'Africa', 'Latin America': 'Latin America', 'Global (Reddit)': 'Reddit, no country'}
SOURCE = 'Source: public TikTok, YouTube, X and Reddit posts about the iPhone Duo, Sept 9 – Dec 8, 2026.'
pct = FuncFormatter(lambda v, p: f'{v:.0f}%')
rate = lambda df, t: 100 * df[t].isin(['C', 'M']).mean()
praise = lambda df, t: 100 * df[t].isin(['P', 'M']).mean()

def new_fig(w, h, title, subtitle, rect):
    fig = plt.figure(figsize=(w, h))
    fig.text(0.035, 0.955, title, fontsize=14.5, fontweight='semibold', color=INK, va='top')
    fig.text(0.035, 0.895, subtitle, fontsize=10, color=GREY, va='top')
    ax = fig.add_axes(rect)
    return fig, ax

def finish(fig, name, note=''):
    fig.text(0.035, 0.03, (note + '\n' if note else '') + SOURCE, fontsize=8, color=LIGHT, va='bottom', linespacing=1.5)
    fig.savefig(f'{OUT}/{name}.png', dpi=200); fig.savefig(f'{OUT}/{name}.svg'); plt.close(fig)

def hbar(ax, labels, values, color=BLUE, fmt='{:.0f}%', xmax=None, highlight=None):
    y = np.arange(len(labels))[::-1]
    cols = [color if (highlight is None or highlight(i)) else MIDGREY for i in range(len(values))]
    ax.barh(y, values, color=cols, height=0.62)
    for yi, v in zip(y, values): ax.text(v + (xmax or max(values)) * 0.012, yi, fmt.format(v), va='center', fontsize=9.5, color=INK)
    ax.set_yticks(y, labels); ax.tick_params(axis='y', length=0)
    ax.set_xlim(0, (xmax or max(values)) * 1.12); ax.xaxis.set_major_formatter(pct)
    ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)

# 01 overall
vals = sorted([(L[t], rate(OP, t)) for t in T], key=lambda x: -x[1])
fig, ax = new_fig(10, 6.6, 'Complaints about the iPhone Duo, all platforms',
                  f'Share of {N:,} opinion posts that raise each complaint. A post can raise more than one.', [0.24, 0.13, 0.7, 0.72])
hbar(ax, [v[0] for v in vals], [v[1] for v in vals], highlight=lambda i: i < 4)
ax.set_xlabel('Share of opinion posts')
finish(fig, '01_complaints_overall')

# 02 by platform (heatmap)
plats = ['TikTok', 'YouTube', 'X', 'Reddit']; npl = {p: int((OP.plat == p).sum()) for p in plats}
order = [L[t] for t, _ in sorted([(t, rate(OP, t)) for t in T], key=lambda x: -x[1])]
inv = {v: k for k, v in L.items()}
M = np.array([[rate(OP[OP.plat == p], inv[lab]) for p in plats] for lab in order])
fig, ax = new_fig(9.5, 7, 'Complaints by platform', 'Share of each platform\'s opinion posts that raise each complaint.', [0.25, 0.12, 0.68, 0.7])
ax.imshow(M, cmap='Blues', aspect='auto', vmin=0, vmax=M.max() * 1.05)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f'{M[i, j]:.0f}%', ha='center', va='center', fontsize=9.5, color='white' if M[i, j] > M.max() * 0.55 else INK)
ax.set_xticks(range(4), [f'{p}\n(n = {npl[p]})' for p in plats]); ax.xaxis.tick_top(); ax.tick_params(length=0)
ax.set_yticks(range(len(order)), order); [s.set_visible(False) for s in ax.spines.values()]
finish(fig, '02_complaints_by_platform', 'n = opinion posts on each platform.')

# 03 by region (heatmap, topics as rows)
G = OP[OP.cluster.isin(CL)]
sig = {t for t, v in o['region_effect'].items() if (v.get('p') or 1) < 0.05}
T11 = [t for t in T if t not in ('hinge_feel', 'after_sales')]
rows = sorted(T11, key=lambda t: -rate(G, t))
M = np.array([[rate(G[G.cluster == c], t) for c in CL] for t in rows])
fig, ax = new_fig(11.5, 7.2, 'Complaints by region', 'Share of each region\'s opinion posts that raise each complaint.', [0.21, 0.14, 0.76, 0.64])
ax.imshow(M, cmap='Blues', aspect='auto', vmin=0, vmax=M.max() * 1.05)
for i in range(M.shape[0]):
    for j in range(M.shape[1]):
        ax.text(j, i, f'{M[i, j]:.0f}', ha='center', va='center', fontsize=9.5, color='white' if M[i, j] > M.max() * 0.55 else INK)
ax.set_xticks(range(len(CL)), [f"{SHORT[c]}\n(n = {o['cluster_n'][c]})" for c in CL], fontsize=9); ax.xaxis.tick_top(); ax.tick_params(length=0)
ax.set_yticks(range(len(rows)), [L[t] + ('  *' if t in sig else '') for t in rows]); [s.set_visible(False) for s in ax.spines.values()]
finish(fig, '03_complaints_by_region', 'Numbers are percentages. * = differs significantly by region after accounting for platform (p < 0.05). '
       'South Asia and Africa have small samples.\nX posts are grouped by language and YouTube by search market; Reddit posts without a country are excluded.')

# 04 handling by region with 95% CI
def wilson(k, n, z=1.96):
    if n == 0: return 0, 0, 0
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * p, 100 * (c - h), 100 * (c + h)
stats_ = []
for c in CL:
    sub = G[G.cluster == c]; k = int(sub['weight_size_buttons'].isin(['C', 'M']).sum()); n = len(sub)
    stats_.append((c, n) + wilson(k, n))
stats_.sort(key=lambda x: x[2])
fig, ax = new_fig(10, 6.2, 'Complaints about weight, size and buttons, by region',
                  'Share of each region\'s opinion posts, with 95% confidence intervals. This is the clearest regional difference in the study.', [0.2, 0.2, 0.74, 0.63])
y = np.arange(len(stats_))
ax.barh(y, [s[2] for s in stats_], color=[BLUE if s[0] in ('Middle East & N. Africa', 'Southeast Asia', 'East Asia', 'South Asia') else MIDGREY for s in stats_], height=0.6)
ax.errorbar([s[2] for s in stats_], y, xerr=[[s[2] - s[3] for s in stats_], [s[4] - s[2] for s in stats_]], fmt='none', ecolor=INK, elinewidth=1, capsize=3)
for yi, s in zip(y, stats_): ax.text(s[4] + 1.2, yi, f'{s[2]:.0f}%', va='center', fontsize=9.5)
ax.set_yticks(y, [f'{SHORT[s[0]]}  (n = {s[1]})' for s in stats_]); ax.tick_params(axis='y', length=0)
ax.xaxis.set_major_formatter(pct); ax.set_xlim(0, 95); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
ax.set_xlabel('Share of opinion posts')
finish(fig, '04_handling_by_region', f"Region effect after accounting for platform: p = {o['region_effect']['weight_size_buttons']['p']:.3f} (likelihood-ratio test). Wide bars = small samples.")

# 05 pilot claims retested
H = o['hypotheses']
names = ['US/Europe complain more about price\nthan East Asia', 'East Asia complains more about\nweight, size and buttons', 'East Asia complains more about\ndurability', 'English-speaking posts complain more\nabout the matte screen']
fig, ax = new_fig(10.5, 5.8, 'The pilot study\'s three claims, retested on the full data',
                  'Odds ratio of the first group raising the complaint, compared with the second, after accounting for platform.', [0.3, 0.22, 0.44, 0.6])
for i, h in enumerate(H):
    yv = len(H) - 1 - i; col = BLUE if h['p'] < 0.1 else GREY
    ax.plot([h['lo'], h['hi']], [yv, yv], color=col, lw=2); ax.plot(h['OR'], yv, 'o', color=col, ms=8)
    verdict = 'leans yes, not significant' if h['p'] < 0.1 else 'not supported'
    ax.text(1.04, yv, f"OR {h['OR']:.2f} ({h['lo']:.2f}–{h['hi']:.2f})\np = {h['p']:.2f}, {verdict}", transform=ax.get_yaxis_transform(), va='center', fontsize=9, color=INK)
ax.axvline(1, color=GREY, ls='--', lw=1)
ax.set_xscale('log'); ax.set_xlim(0.3, 4); ax.set_xticks([0.3, 0.5, 1, 2, 4], ['0.3', '0.5', '1', '2', '4']); ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_yticks(range(len(H)), names[::-1], fontsize=9.5); ax.tick_params(axis='y', length=0); ax.set_ylim(-0.6, len(H) - 0.4)
ax.set_xlabel('Odds ratio (log scale).  Left of 1 = less likely, right of 1 = more likely')
finish(fig, '05_pilot_claims_retested', 'Lines show 95% confidence intervals. A line that crosses 1 means no clear difference.')

# 06 weekly trends
W = pd.DataFrame([dict(week=k, **v) for k, v in s2['weekly2'].items()]); W['week'] = pd.to_datetime(W['week'])
keys = [('durability_crease', BLUE), ('price_value', ORANGE), ('apps_not_optimized', GREEN), ('camera', '#7b5ea7')]
fig, ax = new_fig(10.5, 6, 'Weekly share of opinion posts raising each complaint',
                  'Selected complaints. Only weeks with at least 15 opinion posts are shown.', [0.07, 0.16, 0.73, 0.66])
ends = []
for k, c in keys:
    ax.plot(W['week'], W[k], color=c, lw=2, marker='o', ms=4); ends.append([W[k].iloc[-1], k, c])
ends.sort(); gap = 2.8
for i in range(1, len(ends)):
    if ends[i][0] - ends[i - 1][0] < gap: ends[i][0] = ends[i - 1][0] + gap
for yv, k, c in ends:
    ax.text(W['week'].iloc[-1] + pd.Timedelta(days=2), yv, f"{L[k]} ({W[k].iloc[-1]:.0f}%)", color=c, va='center', fontsize=9.5)
ax.axvline(pd.Timestamp('2026-10-23'), color=GREY, ls=':', lw=1)
ax.text(pd.Timestamp('2026-10-23'), ax.get_ylim()[1] * 0.98, 'Launch, Oct 23 ', color=GREY, fontsize=9, va='top', ha='right')
ax.yaxis.set_major_formatter(pct); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d')); ax.set_ylabel('Share of that week\'s opinion posts')
finish(fig, '06_weekly_trends', 'Weeks run Monday to Sunday and are labelled by their first day.')

# 07 before vs after Nov 1
P = dict(o['phase']); P.update({t: s2[f'phase_{t}'] for t in ['hinge_feel', 'after_sales']})
ks = [k for k in T if k in P] + ['negative']
ks.sort(key=lambda k: P[k]['later'] - P[k]['launch'])
lab = lambda k: 'Negative overall verdict' if k == 'negative' else L[k]
fig, ax = new_fig(10.5, 7, 'Complaints before and after November 1',
                  f"Share of opinion posts raising each complaint, before Nov 1 (n = {o['phase_n']['launch']}) and from Nov 1 (n = {o['phase_n']['later']}).", [0.24, 0.16, 0.62, 0.64])
for i, k in enumerate(ks):
    a, b, p = P[k]['launch'], P[k]['later'], P[k]['p']
    ax.plot([a, b], [i, i], color=MIDGREY, lw=2, zorder=1)
    ax.plot(a, i, 'o', color=PALEBLUE, ms=8, zorder=2); ax.plot(b, i, 'o', color=BLUE, ms=8, zorder=3)
    ax.text(max(a, b) + 1.2, i, f"{b - a:+.1f} pts" + (' *' if p < 0.05 else ''), va='center', fontsize=9.5, color=INK if p < 0.05 else GREY)
ax.set_yticks(range(len(ks)), [lab(k) for k in ks]); ax.tick_params(axis='y', length=0)
ax.xaxis.set_major_formatter(pct); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
ax.plot([], [], 'o', color=PALEBLUE, label='Before Nov 1'); ax.plot([], [], 'o', color=BLUE, label='From Nov 1')
ax.legend(frameon=False, ncol=2, loc='lower left', bbox_to_anchor=(0, 1.0)); ax.set_xlabel('Share of opinion posts')
finish(fig, '07_before_after_nov1', '* = change is statistically significant (chi-square test, p < 0.05). pts = percentage points.')

# 08 platform tone
V = o['verdict_platform']; pl = sorted(V, key=lambda p: V[p].get('negative', 0))
fig, ax = new_fig(10, 4.8, 'Overall verdict of opinion posts, by platform', 'Share of each platform\'s opinion posts that are positive, mixed or negative.', [0.17, 0.17, 0.78, 0.55])
left = np.zeros(len(pl))
for k, c in [('positive', GREEN), ('mixed', MIDGREY), ('negative', RED)]:
    v = np.array([V[p].get(k, 0) for p in pl])
    ax.barh([f"{p}  (n = {o['op_by_platform'][p]})" for p in pl], v, left=left, color=c, height=0.6, label=k.capitalize(), edgecolor='white', lw=1)
    for i, (l0, w) in enumerate(zip(left, v)):
        if w >= 6: ax.text(l0 + w / 2, i, f'{w:.0f}%', ha='center', va='center', color='white' if k != 'mixed' else INK, fontsize=9.5)
    left += v
ax.set_xlim(0, 100); ax.xaxis.set_major_formatter(pct); ax.tick_params(axis='y', length=0); ax.spines['left'].set_visible(False)
ax.legend(frameon=False, ncol=3, loc='lower left', bbox_to_anchor=(0, 1.0))
finish(fig, '08_verdict_by_platform')

# 09 shop ads
A = sorted([(SHORT[c], v['ad'], v['n']) for c, v in o['tt_ad_share'].items() if v['n']], key=lambda r: -r[1])
fig, ax = new_fig(10, 5.4, 'TikTok iPhone Duo videos that are phone-shop ads, by region',
                  'Share of each region\'s TikTok videos that are shop or retailer ads rather than personal opinions.', [0.2, 0.15, 0.72, 0.68])
hbar(ax, [f'{a}  (n = {n})' for a, _, n in A], [v for _, v, _ in A], xmax=70, highlight=lambda i: A[i][1] >= 25)
ax.set_xlabel('Share of TikTok videos')
finish(fig, '09_shop_ads_by_region', 'n = TikTok videos found for each region.')

# 10 sample
ct = pd.crosstab(R['cluster'], R['platform'].replace({'Reddit comment': 'Reddit'})).reindex(CL + ['Global (Reddit)']).fillna(0)
fig, ax = new_fig(10, 6.2, 'Posts analysed, by region and platform', f'{len(R):,} posts, videos and comments in total.', [0.21, 0.2, 0.72, 0.6])
left = np.zeros(len(ct)); ylab = [SHORT[c] for c in ct.index]
for p, c in zip(['TikTok', 'YouTube', 'X', 'Reddit'], ['#5b8cc4', RED, INK, ORANGE]):
    v = ct[p].values if p in ct else np.zeros(len(ct)); ax.barh(ylab, v, left=left, color=c, height=0.62, label=p); left += v
for i, t in enumerate(left): ax.text(t + 12, i, f'{int(t):,}', va='center', fontsize=9.5)
ax.invert_yaxis(); ax.tick_params(axis='y', length=0); ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
ax.legend(frameon=False, ncol=4, loc='lower left', bbox_to_anchor=(0, 1.0)); ax.set_xlabel('Number of posts')
finish(fig, '10_posts_by_region_and_platform', 'X posts are grouped by language and YouTube by search market. Reddit posts outside country subreddits are shown separately.')

# 11 video vs reddit
vid = OP[OP.plat.isin(['TikTok', 'YouTube'])]; rd = OP[OP.plat == 'Reddit']
tops = ['weight_size_buttons', 'apps_not_optimized', 'price_value', 'durability_crease', 'camera', 'no_face_id', 'hinge_feel', 'after_sales']
fig, ax = new_fig(10.5, 6.6, 'Video reviews and Reddit complain about different things',
                  'Share of opinion posts raising each complaint: TikTok and YouTube reviews compared with Reddit.', [0.22, 0.13, 0.72, 0.66])
y = np.arange(len(tops))[::-1]; h = 0.38
a = [rate(vid, t) for t in tops]; b = [rate(rd, t) for t in tops]
ax.barh(y + h / 2, a, h, color=BLUE, label=f'TikTok + YouTube (n = {len(vid)})'); ax.barh(y - h / 2, b, h, color=ORANGE, label=f'Reddit (n = {len(rd)})')
for yi, v in zip(y + h / 2, a): ax.text(v + 0.6, yi, f'{v:.0f}%', va='center', fontsize=9)
for yi, v in zip(y - h / 2, b): ax.text(v + 0.6, yi, f'{v:.0f}%', va='center', fontsize=9)
ax.set_yticks(y, [L[t] for t in tops]); ax.tick_params(axis='y', length=0); ax.xaxis.set_major_formatter(pct)
ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False); ax.set_xlim(0, 50)
ax.legend(frameon=False, ncol=2, loc='lower left', bbox_to_anchor=(0, 1.0)); ax.set_xlabel('Share of opinion posts')
finish(fig, '11_video_vs_reddit')

# 12 praise vs complaints
ks = ['screen_texture_colour', 'battery_charging', 'hinge_feel', 'camera', 'weight_size_buttons', 'availability_esim', 'no_face_id', 'durability_crease', 'apps_not_optimized', 'price_value']
ks.sort(key=lambda t: praise(OP, t) - rate(OP, t))
fig, ax = new_fig(10.5, 6.6, 'Praise and complaints for each feature', f'Share of {N:,} opinion posts that praise or complain about each feature.', [0.22, 0.2, 0.72, 0.6])
y = np.arange(len(ks))
c_ = [rate(OP, t) for t in ks]; p_ = [praise(OP, t) for t in ks]
ax.barh(y, [-v for v in c_], color=RED, height=0.6, label='Complain'); ax.barh(y, p_, color=GREEN, height=0.6, label='Praise')
for yi, v in zip(y, c_): ax.text(-v - 0.6, yi, f'{v:.0f}%', ha='right', va='center', fontsize=9.5)
for yi, v in zip(y, p_): ax.text(v + 0.6, yi, f'{v:.0f}%', va='center', fontsize=9.5)
ax.axvline(0, color=GREY, lw=0.8); ax.set_yticks(y, [L[t] for t in ks]); ax.tick_params(axis='y', length=0)
ax.set_xlim(-36, 28); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f'{abs(v):.0f}%'))
ax.grid(axis='x', color=GRID, lw=0.8); ax.set_axisbelow(True); ax.spines['left'].set_visible(False)
ax.legend(frameon=False, ncol=2, loc='lower left', bbox_to_anchor=(0, 1.0)); ax.set_xlabel('Share of opinion posts')
finish(fig, '12_praise_vs_complaints', 'Posts that both praise and criticise a feature are counted on both sides. Most posts mention only a few features, so the two sides do not add up to 100%.')

# 13 timeline
D = pd.DataFrame([dict(day=k, **v) for k, v in s2['daily'].items()]); D['day'] = pd.to_datetime(D['day']); D = D.set_index('day').asfreq('D', fill_value=0)
r = D.rolling(7, min_periods=1).sum()
fig, ax = new_fig(11.5, 6.4, 'Complaint posts over time, with key events', 'Number of posts raising each complaint in the previous 7 days.', [0.07, 0.3, 0.88, 0.49])
for k, c, lab in [('durability', BLUE, 'Durability / crease'), ('apps', GREEN, "Apps don't fit screen"), ('hinge', '#7b5ea7', 'Hinge feel'), ('after_sales', ORANGE, 'Repair / replacement')]:
    ax.plot(r.index, r[k], color=c, lw=2, label=lab)
EV = [('2026-09-09', 'Keynote'), ('2026-09-21', '"Hold us accountable" interview'), ('2026-10-16', 'Pre-orders'), ('2026-10-23', 'Launch'),
      ('2026-10-26', 'Apple statement, iFixit teardown'), ('2026-11-28', 'Repairs replace swaps'), ('2026-12-02', 'Parts shortage reported')]
top = r[['durability', 'apps', 'hinge', 'after_sales']].max().max() * 1.12
for j, (d, t) in enumerate(EV, 1):
    x = pd.Timestamp(d); ax.axvline(x, color=LIGHT, ls=':', lw=1)
    ax.text(x, top, str(j), ha='center', va='center', fontsize=8.5, color='white', bbox=dict(boxstyle='circle,pad=0.25', fc=GREY, ec='none'))
ax.set_ylim(0, top * 1.08); ax.grid(axis='y', color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d')); ax.set_ylabel('Posts in previous 7 days')
ax.legend(frameon=False, ncol=4, loc='lower left', bbox_to_anchor=(0, 1.0))
key = '   '.join(f'{j} {t} ({pd.Timestamp(d):%b %-d})' for j, (d, t) in enumerate(EV, 1))
fig.text(0.07, 0.185, key[:key.index('5 ')], fontsize=8.5, color=INK); fig.text(0.07, 0.155, key[key.index('5 '):], fontsize=8.5, color=INK)
finish(fig, '13_timeline_with_events', 'Counts depend on what each platform\'s search returned, so compare the shape of the lines rather than their exact height.')
print(sorted(os.listdir(OUT)))

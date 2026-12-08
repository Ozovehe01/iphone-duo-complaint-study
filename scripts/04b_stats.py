import json, re, datetime, collections, math, warnings
import pandas as pd, numpy as np
import statsmodels.formula.api as smf
from scipy import stats
warnings.filterwarnings('ignore')
import os
os.chdir('/home/claude/study')

I = json.load(open('items.json'))
R = pd.DataFrame(json.load(open('rows.json')))
T = ["apps_not_optimized", "camera", "durability_crease", "price_value", "weight_size_buttons", "no_face_id",
     "lag_glitches", "battery_charging", "screen_texture_colour", "availability_esim", "social_status"]
LBL = {"apps_not_optimized": "Apps don't fit screen", "camera": "Camera", "durability_crease": "Durability / crease",
       "price_value": "Price / value", "weight_size_buttons": "Weight / size / buttons", "no_face_id": "No Face ID",
       "lag_glitches": "Lag / glitches", "battery_charging": "Battery", "screen_texture_colour": "Matte screen / colour",
       "availability_esim": "Availability / eSIM", "social_status": "Social / status"}

# YouTube dates: convert relative published strings (search done 2026-12-08)
REF = datetime.date(2026, 12, 8)
def rel2date(s):
    if not s: return None
    s = str(s)
    n = re.search(r'(\d+)', s); n = int(n.group(1)) if n else 1
    unit = None
    for pat, days in [(r'day|日|일|天|hari|ngày|gün|dia|día|jour|giorn|dzie|วัน|يوم|din|araw', 1),
                      (r'week|週|주|周|minggu|tuần|hafta|semana|semaine|settiman|tydz|สัปดาห์|أسبوع|hafte|linggo', 7),
                      (r'month|か月|ヶ月|개월|个月|個月|bulan|tháng|ay |ay$|mes|mois|mes|mese|miesi|เดือน|شهر|mahina|buwan', 30),
                      (r'hour|時間|시간|小时|jam|giờ|saat|hora|heure|ora|godz|ชั่วโมง|ساعة|ghant', 0)]:
        if re.search(pat, s, re.I): unit = days; break
    if unit is None: return None
    return (REF - datetime.timedelta(days=n * unit)).isoformat()
for idx, r in R.iterrows():
    if r['platform'] == 'YouTube' and not r['date']:
        R.at[idx, 'date'] = rel2date(I[r['id']].get('date_rel'))

R['date'] = pd.to_datetime(R['date'], errors='coerce')
for t in T: R['c_' + t] = R[t].isin(['C', 'M']).astype(int)
R['negative'] = (R['overall'] == 'negative').astype(int)
OP = R[R['type'].isin(['review', 'unboxing']) & R['overall'].isin(['positive', 'mixed', 'negative'])].copy()
OP['plat'] = OP['platform'].replace({'Reddit comment': 'Reddit'})

out = {}
# 1. sample overview
out['n_items'] = len(R); out['n_opinion'] = len(OP)
out['by_platform'] = R['platform'].value_counts().to_dict()
out['op_by_platform'] = OP['plat'].value_counts().to_dict()
out['op_by_cluster'] = OP['cluster'].value_counts().to_dict()
out['countries_tt'] = int(R[R.platform == 'TikTok']['country'].nunique())
out['date_min'] = str(R['date'].min().date()); out['date_max'] = str(R['date'].max().date())
out['types'] = R['type'].value_counts().to_dict()

# 2. topic prevalence by platform
prev = {}
for p in ['TikTok', 'YouTube', 'X', 'Reddit']:
    s = OP[OP.plat == p]
    prev[p] = {t: round(100 * s['c_' + t].mean(), 1) for t in T}
prev['All'] = {t: round(100 * OP['c_' + t].mean(), 1) for t in T}
out['prev_platform'] = prev

# 3. region x topic (pooled) + logistic regression controlling for platform
CL = ['Anglosphere', 'Europe', 'East Asia', 'Southeast Asia', 'South Asia', 'Middle East & N. Africa', 'Sub-Saharan Africa', 'Latin America']
G = OP[OP.cluster.isin(CL)].copy()  # excludes Global (Reddit) and Other
out['n_regional'] = len(G)
out['cluster_n'] = G['cluster'].value_counts().reindex(CL).fillna(0).astype(int).to_dict()
out['region_topic'] = {c: {t: round(100 * G[G.cluster == c]['c_' + t].mean(), 1) for t in T} for c in CL}
out['region_negative'] = {c: round(100 * G[G.cluster == c]['negative'].mean(), 1) for c in CL}

G['cl'] = pd.Categorical(G['cluster'], categories=CL)
regtest = {}
for t in T + ['negative']:
    y = 'c_' + t if t != 'negative' else 'negative'
    try:
        full = smf.logit(f'{y} ~ C(cl, Treatment("Anglosphere")) + C(plat)', data=G).fit(disp=0, method='bfgs', maxiter=500)
        red = smf.logit(f'{y} ~ C(plat)', data=G).fit(disp=0, method='bfgs', maxiter=500)
        lr = 2 * (full.llf - red.llf); df = full.df_model - red.df_model
        p = stats.chi2.sf(lr, df)
        ors = {}
        for c in CL[1:]:
            k = f'C(cl, Treatment("Anglosphere"))[T.{c}]'
            if k in full.params:
                b = full.params[k]; ci = full.conf_int().loc[k]
                ors[c] = dict(OR=round(math.exp(b), 2), lo=round(math.exp(ci[0]), 2), hi=round(math.exp(ci[1]), 2), p=round(full.pvalues[k], 4))
        regtest[t] = dict(LR=round(lr, 1), df=int(df), p=float(f'{p:.2g}'), OR_vs_Anglosphere=ors)
    except Exception as e:
        regtest[t] = dict(error=str(e)[:80])
out['region_effect'] = regtest

# 4. targeted hypotheses (platform-adjusted)
def hyp(topic, grp_a, grp_b, label):
    s = G[G.cluster.isin(grp_a + grp_b)].copy(); s['A'] = s.cluster.isin(grp_a).astype(int)
    m = smf.logit(f'c_{topic} ~ A + C(plat)', data=s).fit(disp=0, method='bfgs', maxiter=500)
    ci = m.conf_int().loc['A']
    ra = 100 * s[s.A == 1]['c_' + topic].mean(); rb = 100 * s[s.A == 0]['c_' + topic].mean()
    return dict(label=label, rate_A=round(ra, 1), rate_B=round(rb, 1), nA=int(s.A.sum()), nB=int((1 - s.A).sum()),
                OR=round(math.exp(m.params['A']), 2), lo=round(math.exp(ci[0]), 2), hi=round(math.exp(ci[1]), 2), p=float(f"{m.pvalues['A']:.2g}"))
W = ['Anglosphere', 'Europe']; EA = ['East Asia']
out['hypotheses'] = [
    hyp('price_value', W, EA, 'H1 Price complaints: West (Anglosphere+Europe) vs East Asia'),
    hyp('weight_size_buttons', EA, ['Anglosphere'], 'H2 Handling complaints: East Asia vs Anglosphere'),
    hyp('durability_crease', EA, ['Anglosphere'], 'H2b Durability complaints: East Asia vs Anglosphere'),
    hyp('screen_texture_colour', ['Anglosphere'], ['Europe', 'East Asia', 'Southeast Asia', 'Latin America', 'Middle East & N. Africa'], 'H3 Screen/social (UK pattern): Anglosphere vs rest'),
]
# apps universal: range across clusters with n>=30
big = [c for c in CL if out['cluster_n'][c] >= 30]
out['apps_range'] = {c: out['region_topic'][c]['apps_not_optimized'] for c in big}

# 5. time trend (weekly) since release
D = OP.dropna(subset=['date']).copy()
D = D[D.date >= '2026-09-01']
D['week'] = D['date'].dt.to_period('W-SUN').dt.start_time
wk = D.groupby('week').agg(n=('id', 'size'), neg=('negative', 'mean'), **{t: ('c_' + t, 'mean') for t in T})
wk = wk[wk.n >= 15]
out['weekly'] = {str(k.date()): {'n': int(v.n), 'neg': round(100 * v.neg, 1), **{t: round(100 * v[t], 1) for t in T}} for k, v in wk.iterrows()}
# phase comparison: launch window (until Nov 1) vs later
D['phase'] = np.where(D.date < '2026-11-01', 'launch', 'later')
ph = {}
for t in T + ['negative']:
    col = 'c_' + t if t != 'negative' else 'negative'
    a = D[D.phase == 'launch'][col]; b = D[D.phase == 'later'][col]
    tab = [[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]]
    chi, p, _, _ = stats.chi2_contingency(tab) if min(map(min, tab)) >= 0 and a.sum() + b.sum() > 0 else (0, 1, 0, 0)
    ph[t] = dict(launch=round(100 * a.mean(), 1), later=round(100 * b.mean(), 1), p=float(f'{p:.2g}'))
out['phase'] = ph; out['phase_n'] = D['phase'].value_counts().to_dict()

# 6. engagement: TikTok plays by verdict
tt = OP[OP.plat == 'TikTok'].copy(); tt['eng'] = pd.to_numeric(tt['eng'], errors='coerce')
med = tt.groupby('overall')['eng'].median().to_dict()
u = stats.mannwhitneyu(tt[tt.overall == 'negative']['eng'].dropna(), tt[tt.overall == 'positive']['eng'].dropna())
out['tt_engagement'] = dict(median_plays={k: int(v) for k, v in med.items()}, mw_p=float(f'{u.pvalue:.2g}'))
xx = OP[OP.plat == 'X'].copy(); xx['eng'] = pd.to_numeric(xx['eng'], errors='coerce')
out['x_engagement'] = {k: int(v) for k, v in xx.groupby('overall')['eng'].median().to_dict().items()}

# 7. retail/ad share by cluster (TikTok)
tta = R[R.platform == 'TikTok']
out['tt_ad_share'] = {c: dict(n=int((tta.cluster == c).sum()), ad=round(100 * (tta[tta.cluster == c]['type'] == 'ad').mean(), 1)) for c in CL}

# 8. overall verdict by platform
out['verdict_platform'] = {p: OP[OP.plat == p]['overall'].value_counts(normalize=True).mul(100).round(1).to_dict() for p in ['TikTok', 'YouTube', 'X', 'Reddit']}

json.dump(out, open('stats_out.json', 'w'), indent=1, default=str)
R.to_csv('rows_full.csv', index=False)
print(json.dumps({k: out[k] for k in ['n_items', 'n_opinion', 'op_by_platform', 'cluster_n', 'date_min', 'date_max', 'phase_n']}, default=str))
for h in out['hypotheses']: print(h)
print('apps range', out['apps_range'])
for t, v in out['region_effect'].items(): print(t, v.get('LR'), v.get('p'))
print('phase', {t: (v['launch'], v['later'], v['p']) for t, v in out['phase'].items()})
print('engagement', out['tt_engagement'], out['x_engagement'])
print('ads', {c: v for c, v in out['tt_ad_share'].items()})
print('verdict', out['verdict_platform'])

# Second pass: new topics, sensitivity checks, events, promise-vs-reality. Reads rows.json, writes stats2_out.json
import json, math, warnings, datetime, re
import pandas as pd, numpy as np
import statsmodels.formula.api as smf
from scipy import stats
warnings.filterwarnings('ignore')
import os; os.chdir('/home/claude/study')
exec(open('stats.py').read().split('# 1. sample overview')[0].replace("R = pd.DataFrame(json.load(open('rows.json')))", "R = pd.DataFrame(json.load(open('rows.json')))"))
T2 = T + ['hinge_feel', 'after_sales']
for t in ['hinge_feel', 'after_sales']:
    R['c_' + t] = R[t].isin(['C', 'M']).astype(int)
for t in T2: R['p_' + t] = R[t].isin(['P', 'M']).astype(int)
OP = R[R['type'].isin(['review', 'unboxing']) & R['overall'].isin(['positive', 'mixed', 'negative'])].copy()
OP['plat'] = OP['platform'].replace({'Reddit comment': 'Reddit'})
o = {}
o['new_topics'] = {t: {'all': round(100 * OP['c_' + t].mean(), 1), **{p: round(100 * OP[OP.plat == p]['c_' + t].mean(), 1) for p in ['TikTok', 'YouTube', 'X', 'Reddit']}} for t in ['hinge_feel', 'after_sales']}
# all posts (any type) mentioning after-sales complaints, by month
R['month'] = R['date'].dt.to_period('M').astype(str)
o['after_sales_by_month'] = R.groupby('month')['c_after_sales'].sum().to_dict()
o['hinge_by_month'] = R.groupby('month')['c_hinge_feel'].sum().to_dict()
# praise vs complaint per topic (promise held?)
o['praise_vs_complaint'] = {t: {'complain': round(100 * OP['c_' + t].mean(), 1), 'praise': round(100 * OP['p_' + t].mean(), 1)} for t in T2}
# durability sensitivity
o['durability_sensitivity'] = {
    'all': round(100 * OP['c_durability_crease'].mean(), 1),
    'excluding_reddit': round(100 * OP[OP.plat != 'Reddit']['c_durability_crease'].mean(), 1),
    'video_only': round(100 * OP[OP.plat.isin(['TikTok', 'YouTube'])]['c_durability_crease'].mean(), 1),
    'reviews_with_transcript_youtube': round(100 * OP[OP.plat == 'YouTube']['c_durability_crease'].mean(), 1)}
# rank of durability without reddit
nr = OP[OP.plat != 'Reddit']
o['rank_excl_reddit'] = sorted([(t, round(100 * nr['c_' + t].mean(), 1)) for t in T2], key=lambda x: -x[1])[:6]
# region effect for new topics
CL = ['Anglosphere', 'Europe', 'East Asia', 'Southeast Asia', 'South Asia', 'Middle East & N. Africa', 'Sub-Saharan Africa', 'Latin America']
G = OP[OP.cluster.isin(CL)].copy(); G['cl'] = pd.Categorical(G['cluster'], categories=CL)
for t in ['hinge_feel', 'after_sales']:
    try:
        f = smf.logit(f'c_{t} ~ C(cl) + C(plat)', data=G).fit(disp=0, method='bfgs', maxiter=500)
        r = smf.logit(f'c_{t} ~ C(plat)', data=G).fit(disp=0, method='bfgs', maxiter=500)
        o[f'region_p_{t}'] = float(f'{stats.chi2.sf(2*(f.llf-r.llf), f.df_model-r.df_model):.2g}')
    except Exception as e: o[f'region_p_{t}'] = str(e)[:60]
# daily counts for event timeline (all posts with dates, any type) since Sep 1
D = R.dropna(subset=['date']).copy(); D = D[D.date >= '2026-09-01']
D['day'] = D['date'].dt.floor('D')
daily = D.groupby('day').agg(posts=('id', 'size'), durability=('c_durability_crease', 'sum'), hinge=('c_hinge_feel', 'sum'), after_sales=('c_after_sales', 'sum'), apps=('c_apps_not_optimized', 'sum'), price=('c_price_value', 'sum'))
o['daily'] = {str(k.date()): {kk: int(vv) for kk, vv in v.items()} for k, v in daily.iterrows()}
# weekly share incl new topics (opinion)
DD = OP.dropna(subset=['date']).copy(); DD = DD[DD.date >= '2026-09-01']; DD['week'] = DD['date'].dt.to_period('W-SUN').dt.start_time
wk = DD.groupby('week').agg(n=('id', 'size'), **{t: ('c_' + t, 'mean') for t in T2}); wk = wk[wk.n >= 15]
o['weekly2'] = {str(k.date()): {'n': int(v.n), **{t: round(100 * v[t], 1) for t in T2}} for k, v in wk.iterrows()}
# phase for new topics
DD['phase'] = np.where(DD.date < '2026-11-01', 'launch', 'later')
for t in ['hinge_feel', 'after_sales']:
    a = DD[DD.phase == 'launch']['c_' + t]; b = DD[DD.phase == 'later']['c_' + t]
    chi, p, _, _ = stats.chi2_contingency([[a.sum(), len(a) - a.sum()], [b.sum(), len(b) - b.sum()]])
    o[f'phase_{t}'] = dict(launch=round(100 * a.mean(), 1), later=round(100 * b.mean(), 1), p=float(f'{p:.2g}'))
json.dump(o, open('stats2_out.json', 'w'), indent=1, default=str)
R.to_csv('rows_full.csv', index=False)
for k in ['new_topics', 'durability_sensitivity', 'rank_excl_reddit', 'region_p_hinge_feel', 'region_p_after_sales', 'phase_hinge_feel', 'phase_after_sales', 'after_sales_by_month', 'hinge_by_month']: print(k, o[k])
print('praise_vs_complaint', o['praise_vs_complaint'])

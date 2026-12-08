# Charts 11-13: where-you-listen ranking, promise vs reality, event timeline. Same look as charts.py.
exec(open('charts.py').read().split('# 01 overall complaint rate')[0])
import pandas as pd, matplotlib.dates as mdates
s = json.load(open('stats2_out.json'))
L.update({'hinge_feel': 'Hinge feel (bump, resistance)', 'after_sales': 'Repair / replacement experience'})
SRC2 = SRC.replace('3,522', '3,522')

# 11 ranking under three lenses
V = s['rank_views']; lenses = ['All platforms', 'Video only (TikTok + YouTube)', 'Reddit only']
topics = ['durability_crease', 'weight_size_buttons', 'apps_not_optimized', 'price_value', 'camera', 'no_face_id', 'hinge_feel', 'after_sales']
fig = plt.figure(figsize=(11, 6.6)); ax = fig.add_axes([0.27, 0.1, 0.68, 0.7])
cols = {'All platforms': FG, 'Video only (TikTok + YouTube)': BLUE, 'Reddit only': SAND}
for i, t in enumerate(topics[::-1]):
    vals = [V[l][t] for l in lenses]
    ax.plot([min(vals), max(vals)], [i, i], color=GRID, lw=3, zorder=1)
    for l in lenses: ax.plot(V[l][t], i, 'o', ms=9, color=cols[l], zorder=2)
ax.set_yticks(range(len(topics)), [L[t] for t in topics[::-1]]); ax.tick_params(axis='y', length=0)
ax.xaxis.set_major_formatter(lambda v, p: f'{v:.0f}%'); ax.grid(axis='x', color=GRID, lw=0.8)
for l in lenses: ax.plot([], [], 'o', color=cols[l], label=f"{l}  (n={V[l]['n']})")
ax.legend(frameon=False, ncol=3, loc='upper left', bbox_to_anchor=(-0.02, 1.1), labelcolor=FG, fontsize=9.5)
frame(fig, 'Two conversations, not one', 'Share of opinion posts raising each complaint. People reviewing on video talk about living with it; Reddit talks about it breaking.')
save(fig, '11_complaints_by_where_you_listen')

# 12 promise vs reality: praise vs complaint
P = s['praise_vs_complaint']
promise = {'durability_crease': '"durable", 100+ part hinge', 'screen_texture_colour': 'nano-texture hides crease', 'apps_not_optimized': '"Apple apps optimised", new APIs',
           'battery_charging': 'up to 24 h mixed use', 'no_face_id': 'Touch ID on side button', 'camera': 'under-display camera, 48MP', 'weight_size_buttons': '"comfortable one-handed"',
           'hinge_feel': '"effortlessly smooth" hinge', 'price_value': '$1,999 starting price', 'availability_esim': '70+ countries on Oct 23, eSIM-only'}
ks = sorted(promise, key=lambda t: P[t]['praise'] - P[t]['complain'])
fig = plt.figure(figsize=(11.5, 6.8)); ax = fig.add_axes([0.42, 0.1, 0.5, 0.7])
for i, t in enumerate(ks):
    c, p = P[t]['complain'], P[t]['praise']
    ax.barh(i, -c, color=RED, height=0.6); ax.barh(i, p, color=GREEN, height=0.6)
    ax.text(-c - 0.8, i, f'{c:.0f}%', ha='right', va='center', fontsize=9, color=FG); ax.text(p + 0.8, i, f'{p:.0f}%', va='center', fontsize=9, color=FG)
ax.set_yticks(range(len(ks)), [f"{L[t]}\n{promise[t]}" for t in ks], fontsize=9); ax.tick_params(axis='y', length=0)
for lab in ax.get_yticklabels(): lab.set_linespacing(1.3)
ax.axvline(0, color=MUTED, lw=1); ax.set_xlim(-36, 26); ax.xaxis.set_visible(False); ax.spines['bottom'].set_visible(False)
fig.text(0.45, 0.83, '◀ complain', color=RED, fontsize=10); fig.text(0.83, 0.83, 'praise ▶', color=GREEN, fontsize=10)
frame(fig, 'What Apple promised vs. what people said', 'Each launch claim against the share of opinion posts complaining about it (red) or praising it (green). Two promises clearly held.')
save(fig, '12_promise_vs_reality')

# 13 event timeline
D = pd.DataFrame([dict(day=k, **v) for k, v in s['daily'].items()]); D['day'] = pd.to_datetime(D['day']); D = D.set_index('day').asfreq('D', fill_value=0)
r = D.rolling(7, min_periods=1).sum()
fig = plt.figure(figsize=(12, 6.4)); ax = fig.add_axes([0.07, 0.13, 0.9, 0.62])
for k, c, lab in [('durability', BLUE, 'Durability / crease complaints'), ('hinge', MAUVE, 'Hinge-feel complaints'), ('after_sales', SAND, 'Repair / replacement complaints'), ('apps', TEAL, "Apps-don't-fit complaints")]:
    ax.plot(r.index, r[k], color=c, lw=2, label=lab)
EV = [('2026-09-09', 'Keynote'), ('2026-09-21', '"Hold us\naccountable"'), ('2026-10-16', 'Pre-orders'), ('2026-10-23', 'Launch'), ('2026-10-26', 'Apple statement\n+ iFixit'), ('2026-11-28', 'Repairs\nreplace swaps'), ('2026-12-02', 'Parts\nshortage')]
top = r[['durability', 'hinge', 'after_sales', 'apps']].max().max()
for j, (d, t) in enumerate(EV):
    x = pd.Timestamp(d); ax.axvline(x, color=MUTED, ls=':', lw=1)
    ax.text(x, top * (1.18 if j % 2 == 0 else 1.05), t, fontsize=8, color=FG, ha='center', va='bottom')
ax.set_ylim(0, top * 1.4); ax.grid(axis='y', color=GRID, lw=0.8); ax.tick_params(axis='y', colors=MUTED)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d')); ax.set_ylabel('posts per 7 days (rolling)')
ax.legend(frameon=False, ncol=4, loc='upper left', bbox_to_anchor=(0, 1.13), labelcolor=FG, fontsize=9)
frame(fig, 'The story, as it unfolded', 'Complaint posts per rolling week, with the events that moved them. Counts depend on what search returned, so read the shape, not the height.')
save(fig, '13_event_timeline')
print('ok')

"""Journal figures in MATLAB default style (colour order, grid, box). All values read from v3 CSVs/traces."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
ROOT = Path(__file__).resolve().parents[1]; R = ROOT/'results/v3'; FIG = R/'figures_color'; FIG.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT/'src_v3'))
from mstyle import setup, MC
setup()
PARULA = LinearSegmentedColormap.from_list('parula', [(.2422, .1504, .6603), (.2810, .3228, .9579), (.1786, .5289, .9682),
    (.0689, .6948, .8394), (.2161, .7843, .5923), (.6720, .7793, .2227), (.9970, .7659, .2199), (.9769, .9839, .0805)])
T = pd.read_csv(R/'v3_results.csv'); P = pd.read_csv(R/'v3_pooled.csv', index_col=0); PS = pd.read_csv(R/'v3_paired.csv')
D = pd.read_csv(R/'v3_daily.csv')
LBL = {'native': 'Native', 'reactive': 'Reactive', 'scenario_w2': 'Scenario MPC, w=2', 'scenario_w6': 'Scenario MPC, w=6',
       'episode_budget_w2': 'Episode budget, w=2', 'episode_budget_w6': 'Episode budget, w=6',
       'soft_recovery_w2': 'Soft recovery, w=2', 'soft_recovery_w6': 'Soft recovery, w=6',
       'recovery_budget_w6': 'Fixed-margin, w=6', 'graded_w2': 'FGRC, w=2', 'graded_w6': 'FGRC, w=6',
       'fgrc_B010': 'FGRC, B=0.10', 'fgrc_B050': 'FGRC, B=0.50', 'fgrc_twotier': 'Two-tier ladder',
       'fgrc_nostress': 'No stress paths', 'fgrc_lambda0': 'λ = 0 (energy only)'}
COLOR = {'native': '#262626', 'reactive': MC[5], 'scenario_w6': MC[1], 'scenario_w2': MC[1], 'episode_budget_w6': MC[3],
         'soft_recovery_w6': MC[2], 'soft_recovery_w2': MC[2], 'recovery_budget_w6': MC[6], 'graded_w6': MC[0], 'graded_w2': MC[4]}
MAIN = ['reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'graded_w6', 'graded_w2']
CASES = [f'{w}_{g}' for w in ('FEB', 'DEC') for g in 'ABC']
def save(fig, name):
    fig.savefig(FIG/f'{name}.png', dpi=300); fig.savefig(FIG/f'{name}.pdf'); plt.close(fig)

# 1. Occupancy groups and weather of the two windows
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.6))
for j, g in enumerate('ABC'):
    pr = pd.read_csv(ROOT/f'data/v3/presence_{g}.csv', parse_dates=[0], index_col=0)
    wk = pr[pr.index.dayofweek < 5]
    prof = wk.mean(axis=1).groupby(wk.index.hour + wk.index.minute/60).mean()
    a1.plot(prof.index, prof.values, color=MC[j], label=f'Group {g} (channels {5*j+1}–{5*j+5})')
a1.set(xlabel='Hour of day (weekdays)', ylabel='Mean presence probability', title='(a) Measured occupancy groups', xlim=(0, 24))
a1.set_xticks(range(0, 25, 4)); a1.axvspan(14, 18, color=MC[6], alpha=.08, lw=0); a1.legend(fontsize=6, loc='upper left')
for j, (case, lab) in enumerate([('FEB_A', 'February window'), ('DEC_A', 'December window')]):
    tr = pd.read_csv(R/case/'native/control_trace.csv', parse_dates=['local_time'])
    tr = tr[tr.phase == 'control']
    hrs = (tr.local_time - tr.local_time.iloc[0]).dt.total_seconds()/86400
    a2.plot(hrs, tr.outdoor_before, color=MC[j], lw=.8, label=lab)
a2.set(xlabel='Day of control period', ylabel='Outdoor dry-bulb (°C)', title='(b) Outdoor temperature (Melbourne IWEC)')
a2.legend(fontsize=6.5, loc='upper right')
fig.tight_layout(); save(fig, 'fc01_inputs')

# 2. Fixed-margin collapse (published v2 sweep) and FGRC tier use (v3)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.6))
lab = ['0.10', '0.25', '0.50', '0.25\nno margin', 'Soft\n(no screen)']
fb = [100, 82.6, 40.0, 25.7, 0]; br = [6, 2, 1, 1, 0]; sv = [1.054, .151, 3.622, 5.921, 6.713]
x = np.arange(5); a1.bar(x, fb, color=[MC[6], MC[6], MC[1], MC[2], MC[4]], edgecolor='k', lw=.5, width=.65); a1.set_xticks(x, lab, fontsize=6.8)
a1.set(ylabel='Fallback decisions (%)', xlabel='Exposure budget setting (K·h), w = 2', ylim=(0, 128), title='(a) Fixed-margin screen (prior sweep)')
for i in x: a1.text(i, fb[i]+3, f'{br[i]} br.\n{sv[i]:.1f}%', ha='center', fontsize=6.2)
g = T[T.controller == 'graded_w6'].set_index('case').loc[CASES]
bottom = np.zeros(len(g))
for k in range(4):
    v = 100*g[f'tier{k}'].to_numpy()/g.decisions.to_numpy()
    a2.bar(range(len(g)), v, bottom=bottom, color=MC[k], edgecolor='k', lw=.4, width=.65, label=f'Tier {k}')
    bottom += v
a2.set_xticks(range(len(g)), [c.replace('_', ' ') for c in CASES], fontsize=6.8)
a2.set(ylabel='Share of decisions (%)', title='(b) FGRC (w = 6): tier used per decision', ylim=(0, 100))
a2.legend(fontsize=6.2, ncol=4, loc='lower center', bbox_to_anchor=(.5, -.36))
fig.tight_layout(); save(fig, 'fc02_collapse')

# 3. Tier use by hour of day (pooled FGRC w=6)
rows = []
for c in CASES:
    tr = pd.read_csv(R/c/'graded_w6/control_trace.csv', parse_dates=['local_time'])
    tr = tr[(tr.phase == 'control') & (tr.local_time.dt.minute % 15 == 0) & (tr.candidates.fillna(0) > 0)]
    rows.append(tr[['local_time', 'tier', 'admissible', 'decision_seconds']])
TR = pd.concat(rows); TR['hour'] = TR.local_time.dt.hour
share = TR.groupby('hour').tier.value_counts(normalize=True).unstack().fillna(0)*100
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.6))
a1.stackplot(share.index, *[share.get(float(k), 0*share.index) for k in range(4)], colors=MC[:4], labels=[f'Tier {k}' for k in range(4)], step='post', alpha=.9)
a1.set(xlabel='Hour of day', ylabel='Share of decisions (%)', title='(a) Tier selected by hour (pooled)', xlim=(share.index.min(), share.index.max()+1), ylim=(0, 100))
a1.axvline(14, color='k', ls='--', lw=.7); a1.axvline(18, color='k', ls='--', lw=.7); a1.legend(fontsize=6, loc='lower left', ncol=2)
for k in range(4):
    v = TR[TR.tier == k].admissible
    if len(v): a2.hist(v, bins=np.arange(0, 128, 6), color=MC[k], alpha=.65, label=f'Tier {k} (n={len(v)})', edgecolor='k', lw=.3)
a2.set(xlabel='Admissible candidates |𝒜| at the selected tier'.replace('𝒜', 'A'), ylabel='Decisions', title='(b) Size of the admissible set')
a2.legend(fontsize=6)
fig.tight_layout(); save(fig, 'fc03_tier_hour')

# 4. Energy-exposure trade-off
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.8))
mk = dict(zip(MAIN, ['v', 's', 'D', 'o', 'X', '*', 'P']))
for c in MAIN:
    s = T[T.controller == c]
    a1.scatter(s.saving_pct, s.max_exposure, marker=mk[c], s=30 if c != 'graded_w6' else 70, color=COLOR[c], edgecolor='k', lw=.4, label=LBL[c], zorder=3)
    yv = P.loc[c, 'breach_010'] + P.loc[c, 'breach_025']
    a2.scatter(P.loc[c, 'saving_pct'], yv, marker=mk[c], s=55 if c != 'graded_w6' else 110, color=COLOR[c], edgecolor='k', lw=.4, zorder=3)
    off = {'graded_w6': (-34, 7), 'graded_w2': (5, 7), 'soft_recovery_w6': (-10, 7), 'scenario_w6': (5, -2), 'episode_budget_w6': (-60, -10)}.get(c, (5, 2))
    a2.annotate(LBL[c], (P.loc[c, 'saving_pct'], yv), fontsize=6, xytext=off, textcoords='offset points')
a1.axhline(.25, ls='--', color=MC[6], lw=.8); a1.text(.2, .27, 'B = 0.25 K·h', color=MC[6], fontsize=6.5)
a1.set(xlabel='HVAC electricity saving vs native (%)', ylabel='Max episode exposure (K·h)', title='(a) Each replay (six per controller)')
a1.legend(fontsize=5.8, loc='upper left', ncol=2)
a2.set(xlabel='Pooled saving (%)', ylabel='Breaches at 0.10 + 0.25 K·h', title='(b) Pooled over six replays', xlim=(0, 7.8), ylim=(-5, 85))
fig.tight_layout(); save(fig, 'fc04_tradeoff')

# 5. Per-replay saving bars
fig, ax = plt.subplots(figsize=(7.0, 2.6)); wbar = .12
for j, c in enumerate(MAIN):
    s = T[T.controller == c].set_index('case').loc[CASES]
    ax.bar(np.arange(6) + (j-3)*wbar, s.saving_pct, wbar, color=COLOR[c], edgecolor='k', lw=.3, label=LBL[c])
ax.set_xticks(range(6), [c.replace('_', ' ') for c in CASES]); ax.set(ylabel='Saving vs native (%)', title='HVAC electricity saving per replay')
ax.legend(fontsize=6, ncol=4, loc='upper center', bbox_to_anchor=(.5, -.12))
fig.tight_layout(); save(fig, 'fc05_case_savings')

# 6. Decomposition by period
order = ['reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'graded_w6', 'recovery_budget_w6']
parts = [('before_noon', 'Before 12:00', MC[5]), ('precool', '12:00–14:00', MC[2]), ('event', 'Event 14:00–18:00', MC[0]),
         ('recovery', 'Recovery 18:00–20:00', MC[6]), ('late', 'After 20:00', MC[4])]
fig, ax = plt.subplots(figsize=(3.6, 3.1)); x = np.arange(len(order)); pos = np.zeros(len(order)); neg = np.zeros(len(order))
for col, name, color in parts:
    v = P.loc[order, col].to_numpy()
    ax.bar(x, np.where(v > 0, v, 0), bottom=pos, color=color, edgecolor='k', lw=.4, label=name, width=.65)
    ax.bar(x, np.where(v < 0, v, 0), bottom=neg, color=color, edgecolor='k', lw=.4, width=.65)
    pos += np.where(v > 0, v, 0); neg += np.where(v < 0, v, 0)
ax.scatter(x, P.loc[order, 'saving_kwh'], marker='D', color='k', zorder=5, s=14, label='Net')
ax.axhline(0, color='k', lw=.6)
ax.set_xticks(x, ['Reactive', 'Scenario', 'Episode\nbudget', 'Soft\nrecovery', 'FGRC', 'Fixed-\nmargin'], fontsize=6.5)
ax.set(ylabel='Saving vs native (kWh, 6 replays)', ylim=(-12, 215)); ax.legend(fontsize=5.8, ncol=2, loc='upper right')
fig.tight_layout(); save(fig, 'fc06_decomposition')

# 7. Paired forest plot
sel = PS[(PS.metric == 'saving_kwh') & ~PS.b.str.startswith('fgrc_')]
fig, ax = plt.subplots(figsize=(3.6, 2.9)); y = np.arange(len(sel))[::-1]
for yi, (_, r) in zip(y, sel.iterrows()):
    sig = r.ci_low > 0 or r.ci_high < 0
    ax.errorbar(r['mean'], yi, xerr=[[r['mean']-r.ci_low], [r.ci_high-r['mean']]], fmt='o', color=MC[0] if sig else MC[1], ms=4, lw=1, capsize=2.5)
ax.axvline(0, color='k', lw=.7, ls='--')
ax.set_yticks(y, [f"{LBL[a].replace('Scenario MPC','Scenario')} − {LBL[b].replace('Scenario MPC','Scenario')}" for a, b in zip(sel.a, sel.b)], fontsize=6)
ax.set(xlabel='Mean daily saving difference (kWh/day)', title='Paired event-day differences (95% CI)')
fig.tight_layout(); save(fig, 'fc07_paired')

# 8. Exposure tail
fig, ax = plt.subplots(figsize=(3.5, 2.7))
for cid in ['native', 'scenario_w6', 'soft_recovery_w6', 'episode_budget_w6', 'recovery_budget_w6', 'graded_w6']:
    e = np.sort(np.concatenate([pd.read_csv(R/c/cid/'visit_exposure.csv').exposure_Kh.to_numpy() for c in CASES]))
    ax.step(e, 1 - np.arange(len(e))/len(e), where='post', color=COLOR[cid], lw=2 if cid == 'graded_w6' else 1.1,
            ls='--' if cid == 'native' else '-', label=LBL[cid])
ax.set_yscale('log'); ax.set(xlim=(0, .9), ylim=(1e-3, 1), xlabel='Occupied-episode exposure X (K·h)', ylabel='P(exposure > X)', title='Exposure exceedance (pooled episodes)')
ax.axvline(.25, color=MC[6], lw=.7, ls=':'); ax.axvline(.10, color=MC[6], lw=.7, ls=':'); ax.legend(fontsize=6)
fig.tight_layout(); save(fig, 'fc08_tail')

# 9. Closed-loop trace
fig, axs = plt.subplots(3, 1, figsize=(7.0, 4.6), sharex=True)
day = pd.Timestamp('2020-02-14')
for cid, ls, lw in [('native', '--', 1.0), ('recovery_budget_w6', ':', 1.4), ('soft_recovery_w6', '-', 1.0), ('graded_w6', '-', 1.7)]:
    tr = pd.read_csv(R/'FEB_A'/cid/'control_trace.csv', parse_dates=['local_time']).set_index('local_time')
    d = tr.loc[day:day+pd.Timedelta(hours=23, minutes=55)]; h = (d.index - day).total_seconds()/3600
    axs[0].plot(h, d.temperature_after_2, ls=ls, color=COLOR[cid], lw=lw, label=LBL[cid])
    axs[1].step(h, d.setpoint_2, where='post', ls=ls, color=COLOR[cid], lw=lw)
    ex = d.presence_2*(np.maximum(d.temperature_after_2-25, 0) + np.maximum(22-d.temperature_after_2, 0))/12
    axs[2].plot(h, ex.cumsum(), ls=ls, color=COLOR[cid], lw=lw); occ = d.presence_2.to_numpy()
for a in axs:
    lo, hi = a.get_ylim()
    a.fill_between(np.r_[h, h[-1]+1/12], lo, hi, where=np.r_[occ, occ[-1]] > 0, step='post', color=MC[5], alpha=.12, lw=0, zorder=0)
    a.axvspan(14, 18, ymin=0, ymax=.05, color=MC[6]); a.set_ylim(lo, hi)
axs[0].axhspan(22, 25, color=MC[4], alpha=.08); axs[0].set_ylabel('Room 2 air\ntemperature (°C)'); axs[0].legend(fontsize=6.3, ncol=4, loc='upper left')
axs[1].set_ylabel('Cooling\nsetpoint (°C)'); axs[2].set_ylabel('Cumulative occupied\nexposure (K·h)')
axs[2].set(xlabel='Hour of day, 14 February (blue shading: room occupied; red bar: DR event window)', xlim=(6, 21))
fig.tight_layout(); save(fig, 'fc09_trace')

# 10. Daily saving heatmap
ev = D[pd.to_datetime(D.date).dt.dayofweek < 5].copy(); ev['key'] = ev.case + ' ' + pd.to_datetime(ev.date).dt.strftime('%m-%d')
H = ev[ev.controller.isin(MAIN)].pivot_table(index='controller', columns='key', values='saving_kwh').loc[MAIN]
fig, ax = plt.subplots(figsize=(7.0, 2.6))
im = ax.imshow(H.values, aspect='auto', cmap=PARULA, vmin=-1, vmax=np.nanpercentile(H.values, 99))
ax.set_yticks(range(len(MAIN)), [LBL[c] for c in MAIN], fontsize=6.5); ax.grid(False)
ticks = [i for i, k in enumerate(H.columns) if i == 0 or k.split()[0] != H.columns[i-1].split()[0]]
ax.set_xticks(ticks, [H.columns[i].split()[0].replace('_', ' ') for i in ticks], fontsize=6.5)
for t in ticks[1:]: ax.axvline(t-.5, color='w', lw=1.2)
ax.set(xlabel='Weekday in control period (grouped by replay)', title='Daily HVAC electricity saving vs native (kWh)')
fig.colorbar(im, ax=ax, pad=.01, fraction=.03)
fig.tight_layout(); save(fig, 'fc10_heatmap')

# 11. Ablation
ABL = ['graded_w6', 'fgrc_B010', 'fgrc_B050', 'fgrc_twotier', 'fgrc_nostress', 'fgrc_lambda0']
ABL = [a for a in ABL if a in P.index and P.loc[a].notna().saving_kwh]
if len(ABL) > 1:
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(7.0, 2.6)); x = np.arange(len(ABL))
    names = ['Base', 'B=\n0.10', 'B=\n0.50', 'Two-\ntier', 'No\nstress', 'λ=0']
    names = [dict(zip(['graded_w6', 'fgrc_B010', 'fgrc_B050', 'fgrc_twotier', 'fgrc_nostress', 'fgrc_lambda0'], names))[a] for a in ABL]
    a1.bar(x, P.loc[ABL, 'saving_pct'], color=MC[:len(ABL)], edgecolor='k', lw=.4); a1.set(ylabel='Pooled saving (%)', title='(a) Energy')
    a2.bar(x, P.loc[ABL, 'max_exposure'], color=MC[:len(ABL)], edgecolor='k', lw=.4); a2.axhline(.25, color=MC[6], ls='--', lw=.8)
    a2.set(ylabel='Max exposure (K·h)', title='(b) Worst episode')
    a3.bar(x-.18, P.loc[ABL, 'breach_010'], .36, color=MC[1], edgecolor='k', lw=.4, label='> 0.10')
    a3.bar(x+.18, P.loc[ABL, 'breach_025'], .36, color=MC[6], edgecolor='k', lw=.4, label='> 0.25')
    a3.set(ylabel='Episodes', title='(c) Breaches'); a3.legend(fontsize=6)
    for a in (a1, a2, a3): a.set_xticks(x, names, fontsize=6)
    fig.tight_layout(); save(fig, 'fc11_ablation')

# 12. Runtime
fig, ax = plt.subplots(figsize=(3.5, 2.5))
ax.hist(TR.decision_seconds, bins=40, color=MC[0], edgecolor='k', lw=.3)
ax.axvline(TR.decision_seconds.quantile(.95), color=MC[6], ls='--', lw=.9, label=f'p95 = {TR.decision_seconds.quantile(.95):.2f} s')
ax.set(xlabel='Decision time per 900 s step (s)', ylabel='Decisions', title='FGRC computation time per decision'); ax.legend(fontsize=6.5)
fig.tight_layout(); save(fig, 'fc12_runtime')
print('colour figures written', FIG)

# 0. Schematic plan of the five-zone plant (areas from EnergyPlus eio; schematic, not to exact scale)
from matplotlib.patches import Polygon as Poly
Wd, Ht, dp = 30.5, 15.2, 3.7
zones = {1: [(0, 0), (Wd, 0), (Wd-dp, dp), (dp, dp)], 2: [(Wd, 0), (Wd, Ht), (Wd-dp, Ht-dp), (Wd-dp, dp)],
         3: [(Wd, Ht), (0, Ht), (dp, Ht-dp), (Wd-dp, Ht-dp)], 4: [(0, Ht), (0, 0), (dp, dp), (dp, Ht-dp)],
         5: [(dp, dp), (Wd-dp, dp), (Wd-dp, Ht-dp), (dp, Ht-dp)]}
info = {1: (99.2, 21.8, 11), 2: (42.7, 9.1, 5), 3: (96.5, 20.9, 11), 4: (42.7, 9.1, 5), 5: (182.5, 0.0, 20)}
cen = {1: (Wd/2, dp/2), 2: (Wd-dp/2, Ht/2), 3: (Wd/2, Ht-dp/2), 4: (dp/2, Ht/2), 5: (Wd/2, Ht/2)}
fig, ax = plt.subplots(figsize=(6.0, 3.3)); ax.grid(False)
for z, pts in zones.items():
    ax.add_patch(Poly(pts, closed=True, fc=MC[z-1], alpha=.28, ec='k', lw=1))
    a, wa, n = info[z]; x, y = cen[z]
    txt = f'Zone {z}\n{a:.0f} m², N̄={n}' + (f'\nwin. {wa:.0f} m²' if wa else '')
    if z in (2, 4): ax.text(x, y, f'Z{z}\n{a:.0f} m²\nN̄={n}', ha='center', va='center', fontsize=6.3)
    else: ax.text(x, y, txt.replace('\n', '   ', 1) if z != 5 else txt, ha='center', va='center', fontsize=6.6 if z != 5 else 8)
for seg in [((4, 0), (26.5, 0)), ((Wd, 3), (Wd, 12.2)), ((4, Ht), (26.5, Ht)), ((0, 3), (0, 12.2))]:
    ax.plot(*zip(*seg), color=MC[5], lw=3.2, solid_capstyle='butt')
ax.set(xlim=(-1.5, Wd+1.5), ylim=(-2.2, Ht+1.2), aspect='equal'); ax.axis('off')
ax.annotate('', (Wd, -1.3), (0, -1.3), arrowprops=dict(arrowstyle='<->', lw=.7)); ax.text(Wd/2, -1.9, '≈30.5 m', ha='center', fontsize=7)
ax.annotate('', (Wd+.9, Ht), (Wd+.9, 0), arrowprops=dict(arrowstyle='<->', lw=.7)); ax.text(Wd+1.2, Ht/2, '≈15.2 m', rotation=90, va='center', fontsize=7)

ax.set_title('Five-zone plant: conditioned floor 463.6 m², 2.44 m ceiling, return plenum above', fontsize=8)
fig.tight_layout(); save(fig, 'fc00_plan')

"""Conference figures (grayscale-safe, 300 dpi PNG + PDF)."""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT = Path(__file__).resolve().parents[1]; R = ROOT/'results/v3'; FIG = R/'figures'; FIG.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Times', 'DejaVu Serif'], 'font.size': 9,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300})
T = pd.read_csv(R/'v3_results.csv'); P = pd.read_csv(R/'v3_pooled.csv', index_col=0); PS = pd.read_csv(R/'v3_paired.csv')
LBL = {'native': 'Native', 'reactive': 'Reactive', 'scenario_w2': 'Scenario MPC, w=2', 'scenario_w6': 'Scenario MPC, w=6',
       'episode_budget_w2': 'Episode budget, w=2', 'episode_budget_w6': 'Episode budget, w=6',
       'soft_recovery_w2': 'Soft recovery, w=2', 'soft_recovery_w6': 'Soft recovery, w=6',
       'recovery_budget_w6': 'Fixed-margin budget, w=6', 'graded_w2': 'FGRC, w=2', 'graded_w6': 'FGRC, w=6'}
def save(fig, name):
    fig.savefig(FIG/f'{name}.png', bbox_inches='tight'); fig.savefig(FIG/f'{name}.pdf', bbox_inches='tight'); plt.close(fig)

# Fig 1: controller structure with the feasibility ladder
fig, ax = plt.subplots(figsize=(7.2, 2.9)); ax.axis('off'); ax.set_xlim(0, 100); ax.set_ylim(0, 36)
def box(x, y, w, h, txt, bold=False, fc='white'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='square,pad=0', fc=fc, ec='black', lw=.9))
    ax.text(x+w/2, y+h/2, txt, ha='center', va='center', fontsize=6.6, fontweight='bold' if bold else 'normal')
def arrow(x1, y1, x2, y2): ax.annotate('', (x2, y2), (x1, y1), arrowprops=dict(arrowstyle='-|>', lw=.8, color='black'))
box(0, 22, 17, 10, 'Measured presence\n+ weather history')
box(20.5, 22, 18, 10, 'Occupancy scenarios (32)\n+ thermal models (5)')
box(42, 22, 18, 10, 'Roll out 126 actions\nwith feedback\nrecovery', True)
box(63.5, 22, 15, 10, 'Score\n$J=J_E+\\lambda J_X$')
box(82, 22, 18, 10, 'Apply first command\n23.3–29.4 °C\nhold 15 min')
for a, b in [(17, 20.5), (38.5, 42), (60, 63.5), (78.5, 82)]: arrow(a, 27, b, 27)
tiers = ['Tier 0: full error\nenvelope + stress paths', 'Tier 1: half envelope\n+ stress paths',
         'Tier 2: nominal\nprediction only', 'Tier 3: no screen\n(soft objective)']
for i, t in enumerate(tiers):
    box(16+i*21, 3, 19, 10, t, fc='0.93' if i < 3 else '0.82')
    if i: arrow(16+i*21-2, 8, 16+i*21, 8)
ax.text(16, 15.2, 'Feasibility ladder: choose min J in the first non-empty tier (exposure ≤ B)', fontsize=6.8, style='italic')
arrow(71, 22, 71, 17.5)
save(fig, 'fig1_fgrc')

# Fig 2: fallback collapse (published v2 sweep) and FGRC tier use (v3)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.4))
lab = ['0.10', '0.25', '0.50', '0.25\nno margin', 'Soft\n(no screen)']
fb = [100, 82.6, 40.0, 25.7, 0]; br = [6, 2, 1, 1, 0]; sv = [1.054, .151, 3.622, 5.921, 6.713]
x = np.arange(5); a1.bar(x, fb, color='0.55', edgecolor='black', lw=.6); a1.set_xticks(x, lab, fontsize=7)
a1.set_ylabel('Fallback decisions (%)'); a1.set_xlabel('Exposure budget setting (K·h), w=2')
for i in x: a1.text(i, fb[i]+3, f'{br[i]} br.\n{sv[i]:.1f}%', ha='center', fontsize=6.5)
a1.set_ylim(0, 125); a1.set_title('(a) Fixed-margin screen: tighter → more fallback', fontsize=8)
g = T[T.controller == 'graded_w6']; cases = list(g.case)
bottom = np.zeros(len(g))
for k, col in enumerate(['tier0', 'tier1', 'tier2', 'tier3']):
    v = 100*g[col].to_numpy()/g.decisions.to_numpy()
    a2.bar(range(len(g)), v, bottom=bottom, color=['0.2', '0.45', '0.7', '0.92'][k], edgecolor='black', lw=.5, label=f'Tier {k}')
    bottom += v
a2.set_xticks(range(len(g)), [c.replace('_', ' ') for c in cases], fontsize=7); a2.set_ylabel('Share of decisions (%)')
a2.set_title('(b) FGRC, w=6: tier used per decision', fontsize=8); a2.legend(fontsize=6.5, ncol=4, loc='upper center', bbox_to_anchor=(.5, -.18), frameon=False)
save(fig, 'fig2_collapse')

# Fig 3: energy-exposure trade-off (six replays + pooled)
show = ['reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'graded_w6', 'graded_w2']
mk = dict(zip(show, ['v', 's', 'D', 'o', 'x', '*', 'P']))
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.7))
for c in show:
    s = T[T.controller == c]
    a1.scatter(s.saving_pct, s.max_exposure, marker=mk[c], s=22, facecolor='none' if c not in ('recovery_budget_w6',) else 'black',
               edgecolor='black', lw=.7, label=LBL[c])
    a2.scatter(P.loc[c, 'saving_pct'], P.loc[c, 'breach_010'] + P.loc[c, 'breach_025'], marker=mk[c], s=40, color='black', facecolor='none' if c != 'recovery_budget_w6' else 'black')
    off = {'graded_w6': (-30, 8), 'graded_w2': (6, 8)}.get(c, (5, 2))
    a2.annotate(LBL[c].replace(', ', '\n'), (P.loc[c, 'saving_pct'], P.loc[c, 'breach_010'] + P.loc[c, 'breach_025']), fontsize=6, xytext=off, textcoords='offset points')
a1.axhline(.25, ls='--', color='0.4', lw=.7); a1.set_xlabel('HVAC electricity saving vs native (%)'); a1.set_ylabel('Max occupied-episode exposure (K·h)')
a1.set_title('(a) Each replay (6 per controller)', fontsize=8); a1.legend(fontsize=6, frameon=False, loc='upper left')
a2.set_xlabel('Pooled saving (%)'); a2.set_ylabel('Breaches at 0.10 + 0.25 K·h (pooled)'); a2.set_title('(b) Pooled over six replays', fontsize=8); a2.set_xlim(0, 7.6); a2.set_ylim(-5, 85)
save(fig, 'fig3_tradeoff')

# Fig 4: where the saving comes from (pooled, kWh)
order = ['reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'graded_w6', 'recovery_budget_w6']
parts = [('before_noon', 'Before 12:00', '0.85'), ('precool', '12:00–14:00', '0.65'), ('event', 'Event 14:00–18:00', '0.2'),
         ('recovery', 'Recovery 18:00–20:00', 'white'), ('late', 'After 20:00', '0.5')]
fig, ax = plt.subplots(figsize=(3.5, 3.0)); x = np.arange(len(order))
pos = np.zeros(len(order)); neg = np.zeros(len(order))
for col, name, color in parts:
    v = P.loc[order, col].to_numpy()
    ax.bar(x, np.where(v > 0, v, 0), bottom=pos, color=color, edgecolor='black', lw=.5, label=name, hatch='//' if col == 'recovery' else None)
    ax.bar(x, np.where(v < 0, v, 0), bottom=neg, color=color, edgecolor='black', lw=.5, hatch='//' if col == 'recovery' else None)
    pos += np.where(v > 0, v, 0); neg += np.where(v < 0, v, 0)
ax.scatter(x, P.loc[order, 'saving_kwh'], marker='D', color='black', zorder=5, s=14, label='Net')
ax.axhline(0, color='black', lw=.6); ax.set_xticks(x, [LBL[o].replace(', ', '\n').replace('Fixed-margin budget','Fixed-\nmargin').replace('Episode budget','Episode\nbudget').replace('Scenario MPC','Scenario').replace('Soft recovery','Soft\nrecovery') for o in order], fontsize=6.5)
ax.set_ylabel('Saving vs native (kWh, 6 replays)'); ax.set_ylim(-12, 175); ax.legend(fontsize=6.5, ncol=3, frameon=False, loc='upper center', bbox_to_anchor=(.5, 1.25))
save(fig, 'fig4_decomposition')

# Fig 5: paired day-level differences (forest plot)
sel = PS[PS.metric == 'saving_kwh']
fig, ax = plt.subplots(figsize=(3.6, 2.6)); y = np.arange(len(sel))[::-1]
ax.errorbar(sel['mean'], y, xerr=[sel['mean']-sel.ci_low, sel.ci_high-sel['mean']], fmt='o', color='black', ms=3, lw=.8, capsize=2)
ax.axvline(0, color='0.5', lw=.7, ls='--'); ax.set_yticks(y, [f"{LBL[a]} − {LBL[b].replace('Scenario MPC','Scenario')}".replace('Fixed-margin budget','Fixed-margin') for a, b in zip(sel.a, sel.b)], fontsize=6.5)
ax.set_xlabel('Mean daily saving difference (kWh/event day)')
save(fig, 'fig5_paired')
print('figures written to', FIG)

# Fig 6: tail of occupied-episode exposure (pooled ECDF complement)
fig, ax = plt.subplots(figsize=(3.4, 2.5))
styles = {'scenario_w6': ('-', '0.6'), 'soft_recovery_w6': ('-', '0.0'), 'episode_budget_w6': ('--', '0.3'),
          'recovery_budget_w6': (':', '0.0'), 'graded_w6': ('-', '0.0'), 'native': ('-.', '0.5')}
for cid, (ls, col) in styles.items():
    e = np.concatenate([pd.read_csv(R/c/cid/'visit_exposure.csv').exposure_Kh.to_numpy() for c in T.case.unique()])
    e = np.sort(e); y = 1 - np.arange(len(e))/len(e)
    ax.step(e, y, where='post', ls=ls, color=col, lw=1.8 if cid == 'graded_w6' else 1.0, label=LBL[cid])
ax.set_yscale('log'); ax.set_xlim(0, .9); ax.set_ylim(1e-3, 1); ax.axvline(.25, color='0.5', lw=.6, ls='--')
ax.set_xlabel('Occupied-episode exposure X (K·h)'); ax.set_ylabel('Share of episodes exceeding X'); ax.legend(fontsize=6, frameon=False)
save(fig, 'fig6_tail')

# Fig 7: closed-loop trace, FEB_A, room 2, 14 Feb (episode breached by the fixed-margin screen in the original study)
fig, axs = plt.subplots(3, 1, figsize=(7.0, 4.2), sharex=True)
day = pd.Timestamp('2020-02-14')
for cid, ls, col, lw in [('native', '--', '0.5', .9), ('recovery_budget_w6', ':', '0.0', 1.2), ('soft_recovery_w6', '-', '0.55', 1.0), ('graded_w6', '-', '0.0', 1.4)]:
    tr = pd.read_csv(R/'FEB_A'/cid/'control_trace.csv', parse_dates=['local_time']).set_index('local_time')
    d = tr.loc[day:day+pd.Timedelta(hours=23, minutes=55)]
    h = (d.index - day).total_seconds()/3600
    axs[0].plot(h, d.temperature_after_2, ls=ls, color=col, lw=lw, label=LBL[cid])
    axs[1].step(h, d.setpoint_2, where='post', ls=ls, color=col, lw=lw)
    ex = d.presence_2*np.maximum(d.temperature_after_2-25, 0)/12 + d.presence_2*np.maximum(22-d.temperature_after_2, 0)/12
    axs[2].plot(h, ex.cumsum(), ls=ls, color=col, lw=lw)
    occ = d.presence_2.to_numpy()
for a in axs:
    lo, hi = a.get_ylim()
    a.fill_between(np.r_[h, h[-1]+1/12], lo, hi, where=np.r_[occ, occ[-1]] > 0, step='post', color='0.92', lw=0, zorder=0)
    a.set_ylim(lo, hi)
    a.axvspan(14, 18, ymin=0, ymax=.04, color='black')
axs[0].axhspan(22, 25, color='0.85', alpha=.4); axs[0].set_ylabel('Room 2 air\ntemperature (°C)'); axs[0].legend(fontsize=6.5, ncol=4, frameon=False, loc='upper left')
axs[1].set_ylabel('Cooling\nsetpoint (°C)'); axs[2].set_ylabel('Cumulative occupied\nexposure (K·h)')
axs[2].set_xlabel('Hour of day, 14 February (shaded: room occupied; black bar: DR event)'); axs[2].set_xlim(6, 21)
save(fig, 'fig7_trace')
print('extra figures done')

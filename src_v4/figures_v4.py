"""Figures for the two-climate, two-authority study (MATLAB default look)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src_v3')); sys.path.insert(0, str(ROOT/'src'))
from mstyle import setup, MC
setup()
A = ROOT/'results/v4/analysis'; OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
P = pd.read_csv(A/'v4_pooled.csv', index_col=[0, 1]); T = pd.read_csv(A/'v4_results.csv'); PS = pd.read_csv(A/'v4_paired.csv')
CFG = ['MEL_SP', 'MEL_AS', 'DEL_SP', 'DEL_AS']
CFGL = {'MEL_SP': 'Melbourne, L0', 'MEL_AS': 'Melbourne, L0+L1', 'DEL_SP': 'New Delhi, L0', 'DEL_AS': 'New Delhi, L0+L1'}
CTL = ['native', 'reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6', 'graded_w6']
CTLL = {'native': 'Native', 'reactive': 'Reactive', 'scenario_w6': 'Scenario', 'episode_budget_w6': 'Episode budget',
        'soft_recovery_w6': 'Soft recovery', 'recovery_budget_w6': 'Fixed-margin', 'penalty_w6': 'Exact penalty',
        'graded_w6': 'FGRC', 'graded_w2': 'FGRC (w=2)'}
COL = {'native': '#7f7f7f', 'reactive': MC[2], 'scenario_w6': MC[5], 'episode_budget_w6': MC[4], 'soft_recovery_w6': MC[1],
       'recovery_budget_w6': MC[6], 'penalty_w6': MC[3], 'graded_w6': MC[0], 'graded_w2': '#4a90d9'}
def save(fig, name):
    fig.savefig(OUT/f'{name}.pdf'); fig.savefig(OUT/f'{name}.png', dpi=220); plt.close(fig)
def g(cfg, ctl, col):
    try: return P.loc[(cfg, ctl), col]
    except KeyError: return np.nan

# fv01: layered savings for every configuration
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.4), sharey=False)
scopes = [('total_pct', 'Whole period'), ('ophours_pct', 'Operating hours'), ('event_pct', 'Event window'), ('peak_pct', 'Event peak')]
for ax, cfg in zip(axs.flat, CFG):
    x = np.arange(len(CTL)); wdt = .2
    for k, (col, lab) in enumerate(scopes):
        ax.bar(x + (k-1.5)*wdt, [g(cfg, c, col) for c in CTL], wdt, label=lab, color=MC[k], edgecolor='none')
    ax.axhline(0, color='k', lw=.6); ax.set_xticks(x); ax.set_xticklabels([CTLL[c] for c in CTL], rotation=40, ha='right', fontsize=6.5)
    ax.set_title(CFGL[cfg]); ax.set_ylabel('Reduction vs L0 native (%)')
h, l = axs[0, 0].get_legend_handles_labels(); fig.tight_layout(rect=(0, 0, 1, .95))
fig.legend(h, l, ncol=4, loc='upper center', fontsize=7); save(fig, 'fv01_layers')

# fv02: energy-comfort plane by configuration
fig, axs = plt.subplots(1, 4, figsize=(7.4, 2.5), sharey=True)
for ax, cfg in zip(axs, CFG):
    for c in CTL + ['graded_w2']:
        sub = T[(T.config == cfg) & (T.controller == c)]
        if not len(sub): continue
        sav = 100*(sub.ophours_ref_kwh - sub.ophours_kwh)/sub.ophours_ref_kwh
        ax.scatter(sav, sub.max_exposure, s=14 if not c.startswith('graded') else 22, color=COL[c],
                   marker='o' if not c.startswith('graded') else 's', label=CTLL[c], edgecolor='k' if c.startswith('graded') else 'none', lw=.4)
    ax.axhline(.25, ls='--', color='k', lw=.6); ax.set_title(CFGL[cfg]); ax.set_xlabel('Op.-hours saving (%)')
axs[0].set_ylabel('Worst episode (K h)'); axs[-1].legend(fontsize=5.5, loc='upper left', bbox_to_anchor=(1.02, 1))
fig.tight_layout(); save(fig, 'fv02_tradeoff')

# fv03: breach heat map
ctl2 = [c for c in CTL if c != 'native'] + ['graded_w2']
M = np.array([[g(cfg, c, 'breach_010') for cfg in CFG] for c in ctl2], dtype=float)
M2 = np.array([[g(cfg, c, 'breach_025') for cfg in CFG] for c in ctl2], dtype=float)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0))
from matplotlib.colors import LinearSegmentedColormap
parula = LinearSegmentedColormap.from_list('p', ['#352a87', '#0f5cdd', '#1481d6', '#06a4ca', '#2eb7a4', '#87bf77', '#d1bb59', '#fec832', '#f9fb0e'])
for ax, mat, t in zip(axs, [M, M2], ['Episodes > 0.10 K h', 'Episodes > 0.25 K h']):
    im = ax.imshow(mat, cmap=parula, aspect='auto'); ax.grid(False)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            if np.isfinite(mat[i, j]): ax.text(j, i, int(mat[i, j]), ha='center', va='center', fontsize=6.5, color='w' if mat[i, j] < np.nanmax(mat)*.6 else 'k')
    ax.set_xticks(range(4)); ax.set_xticklabels([CFGL[c].replace(', ', '\n') for c in CFG], fontsize=6)
    ax.set_yticks(range(len(ctl2))); ax.set_yticklabels([CTLL[c] for c in ctl2], fontsize=6.5); ax.set_title(t)
    fig.colorbar(im, ax=ax, fraction=.04)
fig.tight_layout(); save(fig, 'fv03_breaches')

# fv04: tier shares by configuration
fig, ax = plt.subplots(figsize=(4.6, 2.6))
bottom = np.zeros(len(CFG))
for k in range(4):
    v = np.array([g(cfg, 'graded_w6', f'tier{k}')/g(cfg, 'graded_w6', 'decisions')*100 for cfg in CFG])
    ax.bar(range(4), v, .55, bottom=bottom, color=MC[k], label=f'Tier {k}'); bottom += v
ax.set_xticks(range(4)); ax.set_xticklabels([CFGL[c].replace(', ', '\n') for c in CFG], fontsize=6.5); ax.set_ylabel('Share of decisions (%)')
ax.legend(ncol=4, fontsize=6, loc='upper center', bbox_to_anchor=(.5, 1.18)); fig.tight_layout(); save(fig, 'fv04_tiers')

# fv05: paired FGRC differences against each baseline (event-day saving)
base = ['native', 'reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6']
fig, ax = plt.subplots(figsize=(6.4, 3.0))
for j, cfg in enumerate(CFG):
    sub = PS[(PS.config == cfg) & (PS.metric == 'day_saving')].set_index('b')
    for i, b in enumerate(base):
        if b not in sub.index: continue
        r = sub.loc[b]; y = i + (j-1.5)*.18
        ax.errorbar(r['mean'], y, xerr=[[r['mean']-r.ci_low], [r.ci_high-r['mean']]], fmt='o', ms=3, color=MC[j], label=CFGL[cfg] if i == 0 else None, lw=.9)
ax.axvline(0, color='k', lw=.6); ax.set_yticks(range(len(base))); ax.set_yticklabels(['vs '+CTLL[b] for b in base], fontsize=6.5)
ax.invert_yaxis(); ax.set_xlabel('FGRC minus baseline, daily saving (kWh d$^{-1}$, 95% CI)'); ax.legend(fontsize=6, loc='lower right')
fig.tight_layout(); save(fig, 'fv05_paired')

# fv06: weather of the four windows
sys.path.insert(0, str(ROOT/'src_v4'))
from accounting_v3 import read
fig, ax = plt.subplots(figsize=(6.4, 2.4))
for k, (cfg, case, lab) in enumerate([('MEL_SP', 'FEB_A', 'Melbourne Feb'), ('MEL_SP', 'DEC_A', 'Melbourne Dec'),
                                      ('DEL_SP', 'FEB_A', 'New Delhi (Jun)'), ('DEL_SP', 'DEC_A', 'New Delhi (May)')]):
    run = (ROOT/'results/v3'/case/'native') if cfg == 'MEL_SP' else (ROOT/'results/v4'/cfg/case/'native')
    t, m = read(run); t = t[t.index >= pd.Timestamp(m['control_start'])]
    hrs = (t.index - t.index[0]).total_seconds()/86400
    ax.plot(hrs, t.outdoor_before, lw=.7, color=MC[k], label=lab)
ax.set_xlabel('Day of control period'); ax.set_ylabel('Outdoor dry bulb (°C)'); ax.legend(ncol=4, fontsize=6, loc='upper center', bbox_to_anchor=(.5, 1.2))
fig.tight_layout(); save(fig, 'fv06_weather')
print('ok')

# fv07: extreme-heat failure mode (New Delhi L0+L1, replay Dec-A -> 18 May, room 3)
run = ROOT/'results/v4/DEL_AS/DEC_A/graded_w6'
t, m = read(run); s = t.loc['2020-05-18 07:00':'2020-05-18 17:00']
fig, axs = plt.subplots(3, 1, figsize=(6.6, 4.6), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1, 1]))
ax = axs[0]; z = 3
occ = s[f'presence_{z}'] > 0
ax.fill_between(s.index, 21.5, 30, where=occ, color=MC[5], alpha=.15, lw=0, label='Occupied')
ax.axhspan(22, 25, color='#77AC30', alpha=.12, lw=0)
ax.step(s.index, s[f'setpoint_{z}'], where='post', color=MC[1], lw=1, label='Cooling setpoint')
ax.plot(s.index, s[f'temperature_mean_{z}'], color=MC[0], lw=1.3, label='Zone air')
ax.set_ylim(22.5, 30); ax.set_ylabel('Temperature (°C)'); ax.legend(ncol=3, fontsize=6, loc='upper left')
ax2 = ax.twinx(); ax2.plot(s.index, s.outdoor_before, color='#7f7f7f', lw=.8, ls='--'); ax2.set_ylabel('Outdoor (°C)', color='#7f7f7f'); ax2.grid(False)
dec = s[s.index.minute % 15 == 0]
axs[1].step(dec.index, dec['tier'], where='post', color=MC[3]); axs[1].set_ylabel('Tier $j^\\star$'); axs[1].set_yticks([0, 1, 2, 3]); axs[1].set_ylim(-.3, 3.3)
X = (s[f'exposure_{z}']).cumsum()
axs[2].plot(s.index, X, color=MC[6]); axs[2].axhline(.25, ls='--', color='k', lw=.6); axs[2].set_ylabel('Exposure (K h)')
import matplotlib.dates as mdates
axs[2].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M')); axs[2].set_xlabel('18 May (simulated), New Delhi')
fig.tight_layout(); save(fig, 'fv07_heatfail')
print('fv07 ok')

# fv08: flexibility delivered per event day
D = pd.read_csv(A/'v4_daily.csv')
fctl = ['reactive', 'scenario_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6', 'graded_w6']
fig, axs = plt.subplots(1, 4, figsize=(7.4, 2.8), sharey=False)
for ax, cfg in zip(axs, CFG):
    data = [1000*D[(D.config == cfg) & (D.controller == c)].event_saving.values/4/463.6 for c in ['native'] + fctl]
    bp = ax.boxplot(data, widths=.6, patch_artist=True, showfliers=False, medianprops=dict(color='k', lw=.8))
    for patch, c in zip(bp['boxes'], ['native'] + fctl): patch.set_facecolor(COL[c]); patch.set_alpha(.85)
    ax.axhline(0, color='k', lw=.6); ax.set_title(CFGL[cfg], fontsize=7.5)
    ax.set_xticks(range(1, len(fctl)+2)); ax.set_xticklabels([CTLL[c] for c in ['native'] + fctl], rotation=60, ha='right', fontsize=6)
axs[0].set_ylabel('Event-window demand\nreduction (W m$^{-2}$)')
fig.tight_layout(); save(fig, 'fv08_flex')
print('fv08 ok')

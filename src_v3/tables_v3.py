"""Generate LaTeX result tables directly from the v3 CSVs (no hand-typed numbers)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; R = ROOT/'results/v3'
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
T = pd.read_csv(R/'v3_results.csv'); P = pd.read_csv(R/'v3_pooled.csv', index_col=0); PS = pd.read_csv(R/'v3_paired.csv')
C = pd.read_csv(R/'v3_criterion.csv')
CASES = [f'{w}_{g}' for w in ('FEB', 'DEC') for g in 'ABC']; CH = ['Feb--A', 'Feb--B', 'Feb--C', 'Dec--A', 'Dec--B', 'Dec--C']
L = {'native': 'Native', 'reactive': 'Reactive', 'scenario_w2': 'Scenario MPC ($w=2$)', 'scenario_w6': 'Scenario MPC ($w=6$)',
     'episode_budget_w2': 'Episode budget ($w=2$)', 'episode_budget_w6': 'Episode budget ($w=6$)',
     'soft_recovery_w2': 'Soft recovery ($w=2$)', 'soft_recovery_w6': 'Soft recovery ($w=6$)',
     'recovery_budget_w6': 'Fixed-margin ($w=6$)', 'graded_w2': '\\textbf{FGRC} ($w=2$)', 'graded_w6': '\\textbf{FGRC} ($w=6$)',
     'fgrc_B010': 'FGRC, $B=0.10$', 'fgrc_B050': 'FGRC, $B=0.50$', 'fgrc_twotier': 'FGRC, two tiers $\\kappa=(1,0)$',
     'fgrc_nostress': 'FGRC, no stress paths', 'fgrc_lambda0': 'FGRC, $\\lambda=0$'}
MAINALL = ['reactive', 'scenario_w2', 'scenario_w6', 'episode_budget_w2', 'episode_budget_w6', 'soft_recovery_w2',
           'soft_recovery_w6', 'recovery_budget_w6', 'graded_w2', 'graded_w6']
MAIN6 = ['reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'graded_w6', 'graded_w2']
ABL = [a for a in ['graded_w6', 'fgrc_B010', 'fgrc_B050', 'fgrc_twotier', 'fgrc_nostress', 'fgrc_lambda0'] if a in P.index and not np.isnan(P.loc[a, 'saving_kwh'])]
CHK = '\\checkmark'
def f(x, d=2): return '--' if pd.isna(x) else f'{x:,.{d}f}'
def table(name, caption, label, colspec, header, rows, wide=False, size='\\footnotesize', note=None):
    env = 'table*' if wide else 'table'
    s = [f'\\begin{{{env}}}[!htbp]', '\\centering', f'\\caption{{{caption}}}', f'\\label{{{label}}}', size,
         '\\begin{adjustbox}{max width=\\linewidth}', f'\\begin{{tabular}}{{{colspec}}}', '\\toprule', header + '\\\\', '\\midrule']
    s += [r if r.strip() == '\\midrule' else r + '\\\\' for r in rows]
    s += ['\\bottomrule', '\\end{tabular}', '\\end{adjustbox}']
    if note: s += ['\\par\\smallskip', f'\\parbox{{\\linewidth}}{{\\scriptsize {note}}}']
    s += [f'\\end{{{env}}}']
    (OUT/f'{name}.tex').write_text('\n'.join(s) + '\n')

# Replay design
nat = T[T.controller == 'native'].set_index('case').loc[CASES]
win = {'FEB': ('5 Feb', '12--21 Feb', '22--23 Feb', 8), 'DEC': ('25 Nov', '2--13 Dec', '14--15 Dec', 10)}
rows = []
for c, h in zip(CASES, CH):
    w = win[c[:3]]; g = c[-1]; ch = {'A': '1--5', 'B': '6--10', 'C': '11--15'}[g]
    rows.append(f'{h} & {ch} & {w[0]} & {w[1]} & {w[2]} & {w[3]} & {int(nat.loc[c, "visits"])} & {f(nat.loc[c, "native_kwh"], 1)} & {f(nat.loc[c, "max_exposure"], 3)}')
rows.append(f'\\midrule\nTotal & 15 channels & & & & {sum(win[c[:3]][3] for c in CASES)} & {int(nat.visits.sum())} & {f(nat.native_kwh.sum(), 1)} & {f(nat.max_exposure.max(), 3)}')
table('t_replays', 'Replay design. Each replay crosses one season window with one disjoint group of measured classroom presence channels. Native electricity and maximum episode exposure refer to the scored period under the native schedule.',
      'tab:replays', 'lcccccccc', 'Replay & Channels & Warm-up from & Control & Native tail & Event days & Episodes & Native HVAC (kWh) & Native max $X$ (K\\,h)', rows, wide=True)

# Predictor validation
m = json.load(open(ROOT/'data/controller_model_v1.json')); v = m['validation']; s2 = v['independent_action_seed_check']
rows = [f'Zone {i+1} one-step RMSE (K) & {f(v["one_step_rmse_K"][i], 3)} & {f(s2["one_step_rmse_K"][i], 3)} & 0.35' for i in range(5)]
rows += [f'Three-hour rollout MAE (K) & {f(v["three_hour_rollout_mae_K"], 3)} & -- & --',
         f'Three-hour p95 worst-zone error (K) & {f(v["three_hour_rollout_p95_worst_zone_error_K"], 3)} & {f(s2["three_hour_p95_worst_zone_error_K"], 3)} & 1.50',
         f'Interval HVAC electricity MAE (kWh) & {f(v["power_step_mae_kwh"], 4)} & {f(s2["power_step_mae_kwh"], 4)} & --',
         f'Training / validation intervals & {m["train_rows"]:,} / {v and m["validation_rows"]:,} & -- & --',
         f'Ridge penalty $\\lambda_R$ & {m["ridge_alpha"]:.0f} & -- & --']
table('t_validation', 'Hold-out accuracy of the thermal--electrical predictor (ensemble of five ridge models). The independent check repeats validation with a different excitation seed on the same held-out days without refitting. Thresholds were fixed before model selection.',
      'tab:validation', 'lccc', 'Metric & Hold-out & Independent seed & Gate', rows)

# Linearization
LS = pd.read_csv(R/'linear_summary.csv'); OP = pd.read_csv(R/'linear_operating_point.csv'); BD = pd.read_csv(R/'linear_bode.csv')
rows = [f'{r.member.replace("mean", "Mean model")} & {f(r.rho, 4)} & {f(r.tau_h, 2)} & {int(r.n_complex)} & {f(r.dc_diag_min, 3)}--{f(r.dc_diag_max, 3)} & {f(r.dc_off_max, 3)} & {int(r.ctrb_rank)} & {int(r.obsv_rank)} & {f(r.dP_du*12, 3)}' for r in LS.itertuples()]
table('t_linear', 'Properties of the linearized predictor $(F,G,C)$ for the mean model and each ensemble member at the afternoon operating point. $\\rho(F)$: spectral radius; $\\tau$: dominant time constant $-T_s/\\ln\\rho$; DC gain: steady-state $\\partial T_i/\\partial u_i$ (diagonal) and largest cross-zone gain; ranks of the controllability and observability matrices ($n=15$); $\\partial P/\\partial u$: instantaneous HVAC power change for a uniform \\SI{1}{\\kelvin} setpoint increase.',
      'tab:linear', 'lcccccccc', 'Model & $\\rho(F)$ & $\\tau$ (h) & Complex poles & DC gain (diag.) & Max cross gain & rank $\\mathcal C$ & rank $\\mathcal O$ & $\\partial P/\\partial u$ (kW/K)', rows, wide=True)
rows = [f'Zone {int(b.zone)} & {f(OP.T0[i], 2)} & {f(OP.occ0[i], 2)} & {f(b.dc_dB, 2)} & {f(b.bw_rad_s*1e3, 2)} & {f(b.bw_period_h, 2)}' for i, b in enumerate(BD.itertuples())]
table('t_bode', f'Operating point and frequency response of the zone setpoint-to-temperature channels (mean model). Operating point: weekday 14:00--16:00 native means, outdoor {OP.Tout[0]:.1f}\\,\\si{{\\celsius}}, direct solar {OP.solar[0]:.0f}\\,W\\,m$^{{-2}}$. Bandwidth: first frequency at which gain falls \\SI{{3}}{{\\deci\\bel}} below its DC value.',
      'tab:bode', 'lccccc', 'Channel & $T_0$ (\\si{\\celsius}) & $\\bar o$ & DC gain (dB) & $\\omega_{\\mathrm{BW}}$ ($10^{-3}$\\,rad/s) & $2\\pi/\\omega_{\\mathrm{BW}}$ (h)', rows)

# Pooled main
rng = T.groupby('controller').saving_pct.agg(['min', 'max'])
rows = []
for c in MAINALL:
    r = P.loc[c]; fb = '--' if c == 'reactive' else f(100*r.fallback/max(r.decisions, 1), 1)
    rows.append(f'{L[c]} & {f(r.saving_pct)} & {f(rng.loc[c, "min"])}--{f(rng.loc[c, "max"])} & {f(r.saving_kwh, 1)} & {f(r.event_saving_kwh, 1)} & {f(r.max_exposure, 3)} & {int(r.breach_010)} & {int(r.breach_025)} & {int(r.breach_050)} & {fb}')
table('t_pooled', f'Pooled results over six replays (54 event days, {int(P.loc["native", "visits"])} occupied episodes, native electricity {P.loc["native", "native_kwh"]:,.1f}\\,kWh). Range: lowest--highest replay. Breaches count occupied episodes above the threshold. Fallback: share of predictive decisions taken by the fallback rule (tier~3 for FGRC).',
      'tab:pooled', 'lccccccccc', 'Controller & Saving (\\%) & Range (\\%) & Saving (kWh) & Event red. (kWh) & Max $X$ (K\\,h) & $>0.10$ & $>0.25$ & $>0.50$ & Fallback (\\%)', rows, wide=True)

# Per-replay saving + breaches, and max exposure
rows = [f'Native HVAC (kWh) & ' + ' & '.join(f(nat.loc[c, 'native_kwh'], 1) for c in CASES), '\\midrule']
for c in MAINALL:
    s = T[T.controller == c].set_index('case').loc[CASES]
    rows.append(f'{L[c]} & ' + ' & '.join(f'{f(s.loc[k, "saving_pct"])} ({int(s.loc[k, "breach_025"])}/{int(s.loc[k, "breach_010"])})' for k in CASES))
table('t_cases', 'Saving (\\%) for each replay; in parentheses, breaches above 0.25 / 0.10\\,K\\,h.', 'tab:cases', 'l' + 'c'*6, ' & ' + ' & '.join(CH), rows, wide=True)
rows = []
for c in ['native'] + MAINALL:
    s = T[T.controller == c].set_index('case').loc[CASES]
    rows.append(f'{L[c]} & ' + ' & '.join(f(s.loc[k, 'max_exposure'], 3) for k in CASES) + f' & {f(s.event_saving_kwh.sum(), 1)}')
table('t_maxexp', 'Worst occupied-episode exposure (K\\,h) in each replay, and pooled event-window reduction (kWh).', 'tab:maxexp', 'l' + 'c'*7, ' & ' + ' & '.join(CH) + ' & Event red.', rows, wide=True)

# Decision diagnostics
rows = []
for c in ['scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'graded_w2', 'graded_w6'] + [a for a in ABL if a != 'graded_w6']:
    r = P.loc[c]; n = max(r.decisions, 1)
    t = [f(100*r[f"tier{k}"]/n, 1) if (c.startswith('graded') or c.startswith('fgrc')) else '--' for k in range(4)]
    rows.append(f'{L[c]} & {int(r.decisions):,} & {f(100*r.fallback/n, 1)} & ' + ' & '.join(t) + f' & {f(r.admissible_mean, 1)} & {f(r.dec_mean_s, 3)} & {f(r.dec_p95_s, 3)}')
table('t_decisions', 'Decision diagnostics pooled over six replays. Tier shares are given for FGRC variants (for the two-tier ladder, tier~1 is the nominal screen and tier~2 the unscreened set). $|\\bar{\\mathcal A}|$: mean number of admissible candidates at the selected tier. Runtime: wall-clock time per decision (mean of replay means; worst replay 95th percentile) on an Apple M4 laptop with eight replays running in parallel.',
      'tab:decisions', 'lcccccccccc', 'Controller & Decisions & Fallback (\\%) & Tier 0 & Tier 1 & Tier 2 & Tier 3 & $|\\bar{\\mathcal A}|$ & Mean (s) & p95 (s)', rows, wide=True)

# Decomposition
rows = []
for c in MAIN6:
    r = P.loc[c]; tot = r.saving_kwh
    rows.append(f'{L[c]} & ' + ' & '.join(f(r[k], 1) for k in ['before_noon', 'precool', 'event', 'recovery', 'late']) + f' & {f(tot, 1)} & {f(100*r.event/tot if tot else np.nan, 1)} & {f(r.other_days_saving, 2)}')
table('t_decomp', 'Attribution of pooled HVAC electricity savings (kWh, six replays) to daily periods. Negative values indicate additional consumption relative to native operation. Non-event days: the two native tail days of each replay plus weekends.',
      'tab:decomp', 'lcccccccc', 'Controller & $<$12:00 & 12--14 & Event 14--18 & Recovery 18--20 & $>$20:00 & Net & Event share (\\%) & Non-event days', rows, wide=True)

# Peaks, cost, PPD
rows = []
for c in ['native'] + MAIN6:
    r = P.loc[c]
    rows.append(f'{L[c]} & {f(r.event_peak_kw, 2)} & {f(r.rebound_kw, 2)} & {f(r.cost_saving, 2)} & {f(r.ppd, 2)}')
table('t_peaks', 'Demand-side indicators averaged over event days and replays: mean of the daily maximum 5-min HVAC power within the event window, mean rebound (post-event peak minus native post-event peak), pooled tariff-weighted cost saving (cost units), and occupied-hour mean PPD computed with assumed clothing, activity and air speed (indicative only).',
      'tab:peaks', 'lcccc', 'Controller & Event peak (kW) & Rebound $\\Delta$ (kW) & Cost saving & Occupied PPD (\\%)', rows)

# Paired statistics
rows = []
for r in PS[PS.metric == 'saving_kwh'].itertuples():
    p = '$<$0.001' if r.wilcoxon_p is not None and not pd.isna(r.wilcoxon_p) and r.wilcoxon_p < 1e-3 else f(r.wilcoxon_p, 3)
    a = L[r.a].replace('\\textbf{FGRC}', 'FGRC'); b = L[r.b].replace('\\textbf{FGRC}', 'FGRC')
    e = PS[(PS.a == r.a) & (PS.b == r.b) & (PS.metric == 'event_saving_kwh')].iloc[0]
    rows.append(f'{a} vs {b} & {f(r.mean, 3)} & [{f(r.ci_low, 3)}, {f(r.ci_high, 3)}] & {r.wins}/{r.n_days} & {p} & {f(e["mean"], 3)} & [{f(e.ci_low, 3)}, {f(e.ci_high, 3)}]')
table('t_paired', 'Paired event-day comparisons (54 days). Differences are $a-b$ in daily HVAC electricity saving and in event-window saving (kWh/day), with 95\\,\\% bootstrap confidence intervals (20\\,000 resamples), number of days on which $a$ saved more, and Wilcoxon signed-rank $p$-value for the daily saving.',
      'tab:paired', 'lcccccc', 'Comparison ($a$ vs $b$) & $\\Delta$ daily & 95\\,\\% CI & Wins & $p$ & $\\Delta$ event & 95\\,\\% CI', rows, wide=True)

# Criterion
rows = []
for c in [x for x in MAINALL if x != 'scenario_w2'] + [a for a in ABL if a != 'graded_w6']:
    sub = C[C.controller == c].set_index('case')
    if sub.empty: continue
    marks = ['\\checkmark' if sub.loc[k, 'passes'] else '--' for k in CASES if k in sub.index]
    pooled = '\\checkmark' if ('POOLED' in sub.index and sub.loc['POOLED', 'passes']) else '--'
    npass = sum(m == CHK for m in marks)
    rows.append(f'{L[c]} & ' + ' & '.join(marks) + f' & {pooled} & {npass}/6')
table('t_criterion', 'Pre-declared dominance criterion against scenario MPC ($w=2$): no more HVAC electricity, no less event reduction and no more breaches above \\SI{0.25}{\\kelvin\\hour}, with at least one strict improvement.',
      'tab:criterion', 'l' + 'c'*8, ' & ' + ' & '.join(CH) + ' & Pooled & Passed', rows, wide=True)

# Ablation
if len(ABL) > 1:
    rows = []
    for c in ABL:
        r = P.loc[c]; n = max(r.decisions, 1)
        nm = 'FGRC (base, $w=6$)' if c == 'graded_w6' else L[c]
        rows.append(f'{nm} & {f(r.saving_pct)} & {f(rng.loc[c, "min"])}--{f(rng.loc[c, "max"])} & {f(r.event_saving_kwh, 1)} & {f(r.max_exposure, 3)} & {int(r.breach_010)} & {int(r.breach_025)} & {f(100*r.fallback/n, 1)}')
    table('t_ablation', 'Ablation and sensitivity of FGRC (all at $w=6$, six replays). Each row changes one design element of the base controller ($B=0.25$\\,K\\,h, $\\kappa=(1,\\tfrac12,0)$, stress paths in tiers 0--1, $\\lambda=1$). Unscreened: share of decisions taken in the last (unscreened) tier.',
          'tab:ablation', 'lccccccc', 'Variant & Saving (\\%) & Range (\\%) & Event red. (kWh) & Max $X$ (K\\,h) & $>0.10$ & $>0.25$ & Unscreened (\\%)', rows, wide=True)
print('tables:', sorted(p.name for p in OUT.glob('*.tex')))

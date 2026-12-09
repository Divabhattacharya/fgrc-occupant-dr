"""LaTeX tables and in-text values for the v4 study, generated from the analysis CSVs.

In-text values are written as \\vv{CONFIG-controller-metric}, e.g. \\vval{DEL_AS-graded_w6-total_pct}.
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; A = ROOT/'results/v4/analysis'
OUT = Path(sys.argv[1]); (OUT/'tables').mkdir(parents=True, exist_ok=True)
P = pd.read_csv(A/'v4_pooled.csv', index_col=[0, 1]); T = pd.read_csv(A/'v4_results.csv'); PS = pd.read_csv(A/'v4_paired.csv')
CFG = ['MEL_SP', 'MEL_AS', 'DEL_SP', 'DEL_AS']
CFGL = {'MEL_SP': 'Melbourne, L0 (setpoints)', 'MEL_AS': 'Melbourne, L0+L1 (setpoints + ventilation)',
        'DEL_SP': 'New Delhi, L0 (setpoints)', 'DEL_AS': 'New Delhi, L0+L1 (setpoints + ventilation)'}
CTL = ['native', 'reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6', 'graded_w2', 'graded_w6']
L = {'native': 'Native', 'reactive': 'Reactive', 'scenario_w6': 'Scenario MPC', 'episode_budget_w6': 'Episode budget',
     'soft_recovery_w6': 'Soft recovery', 'recovery_budget_w6': 'Fixed-margin', 'penalty_w6': 'Exact penalty ($\\rho=100$)',
     'graded_w2': '\\textbf{FGRC} ($w=2$)', 'graded_w6': '\\textbf{FGRC} ($w=6$)'}
def f(x, d=1): return '--' if pd.isna(x) else f'{x:,.{d}f}'
def table(name, caption, label, colspec, header, rows, size='\\footnotesize', note=None):
    s = ['\\begin{table}[!htbp]', '\\centering', f'\\caption{{{caption}}}', f'\\label{{{label}}}', size,
         '\\begin{adjustbox}{max width=\\linewidth}', f'\\begin{{tabular}}{{{colspec}}}', '\\toprule', header + '\\\\', '\\midrule']
    s += [r if r.strip().startswith('\\midrule') or r.strip().startswith('\\addlinespace') else r + '\\\\' for r in rows]
    s += ['\\bottomrule', '\\end{tabular}', '\\end{adjustbox}']
    if note: s += ['\\par\\smallskip', f'\\parbox{{\\linewidth}}{{\\scriptsize {note}}}']
    s += ['\\end{table}']
    (OUT/'tables'/f'{name}.tex').write_text('\n'.join(s) + '\n')

# Layered savings table
rows = []
for cfg in CFG:
    rows.append(f'\\multicolumn{{10}}{{@{{}}l}}{{\\textit{{{CFGL[cfg]}}}}}')
    for c in CTL:
        if (cfg, c) not in P.index: continue
        r = P.loc[(cfg, c)]
        rows.append(f'\\quad {L[c]} & {f(r.total_pct)} & {f(r.ophours_pct)} & {f(r.event_pct)} & {f(r.peak_pct)} & {f(r.total_own_pct)} & '
                    f'{f(r.max_exposure, 3)} & {int(r.breach_010)} & {int(r.breach_025)} & {int(r.zero_breach_cases)}/6')
    if cfg != CFG[-1]: rows.append('\\midrule')
table('t_layered', 'Layered savings across climates and actuation layers (six replays per configuration). Reductions are relative to the setpoint-only (L0) native controller of the same climate and replay, accumulated over the whole scored period, scheduled operating hours of event days (06--20\\,h), the event window (14--18\\,h) and the mean daily 5-min event-window peak. ``Own native\'\' refers to the native controller of the same configuration, isolating the supervisory layer. Exposure columns: worst occupied episode and number of episodes above 0.10 and \\SI{0.25}{\\kelvin\\hour}; last column: replays with no \\SI{0.25}{\\kelvin\\hour} breach.',
      'tab:layered', '@{}lrrrrrrrrr@{}',
      'Controller & Whole & Op.\\ hours & Event & Peak & vs own & Worst & $>0.10$ & $>0.25$ & Clean\\\\ & (\\%) & (\\%) & (\\%) & (\\%) & native (\\%) & (K\\,h) & & & replays', rows)

# Paired comparisons
rows = []
for cfg in CFG:
    sub = PS[(PS.config == cfg) & (PS.metric == 'day_saving')]
    if not len(sub): continue
    rows.append(f'\\multicolumn{{8}}{{@{{}}l}}{{\\textit{{{CFGL[cfg]}}}}}')
    for _, r in sub.iterrows():
        p = '$<$0.001' if r.wilcoxon_p < .001 else f'{r.wilcoxon_p:.3f}'
        sp = '--' if pd.isna(r.sign_p) else f'{r.sign_p:.3f}'
        rows.append(f'\\quad vs {L[r.b]} & {r.n_days} & {r["mean"]:+.2f} & [{r.ci_low:+.2f}, {r.ci_high:+.2f}] & {r.wins} & {p} & {r.replay_wins}/{r.replays} & {sp}')
    if cfg != CFG[-1]: rows.append('\\midrule')
table('t_v4paired', 'Paired comparison of FGRC ($w=6$) with each baseline: difference in daily HVAC electricity saving on event days (positive: FGRC saves more), with 95\\,\\% bootstrap confidence interval, days on which FGRC saved more, Wilcoxon signed-rank $p$, and replay-level sign test on event-day energy.',
      'tab:v4paired', '@{}lrrcrrrr@{}', 'Comparison & Days & Mean (kWh\\,d$^{-1}$) & 95\\,\\% CI & Wins & $p_{\\mathrm W}$ & Replays & $p_{\\mathrm{sign}}$', rows)

# Configuration table
rows = []
meta = {}
for cfg in CFG:
    nat = T[(T.config == cfg) & (T.controller == 'native')]
    ref = nat.total_ref_kwh.sum(); own = nat.total_kwh.sum()
    rows.append(f'{CFGL[cfg]} & {f(ref, 0)} & {f(own, 0)} & {f(nat.ophours_kwh.sum(), 0)} & {f(nat.event_kwh.sum(), 0)} & {f(nat.peak_kw.mean(), 2)} & {int(nat.visits.sum())}')
table('t_configs', 'Native operation of the four plant configurations, summed over six replays: L0 native electricity (reference), native electricity of the configuration, its operating-hours and event-window electricity, mean event-window peak and number of occupied episodes.',
      'tab:configs', '@{}lrrrrrr@{}', 'Configuration & L0 native (kWh) & Native (kWh) & Op.\\ hours (kWh) & Event (kWh) & Peak (kW) & Episodes', rows)

# Commissioning table
rows = []
for cfg, m in [('MEL_SP', ROOT/'data/controller_model_v1.json'), ('MEL_AS', ROOT/'results/v4/thermal_MEL_AS/model.json'),
               ('DEL_SP', ROOT/'results/v4/thermal_DEL_SP/model.json'), ('DEL_AS', ROOT/'results/v4/thermal_DEL_AS/model.json')]:
    v = json.loads(m.read_text())['validation']
    rmse = v['one_step_rmse_K']
    rows.append(f'{CFGL[cfg]} & {min(rmse):.3f}--{max(rmse):.3f} & {v["three_hour_rollout_p95_worst_zone_error_K"]:.2f} & {"pass" if v["gate_passed"] else "fail"}')
table('t_commission', 'Thermal--electrical predictor identified separately for each configuration from its own two-week randomized-setpoint commissioning run: hold-out one-step zone RMSE, 95th-percentile worst-zone three-hour rollout error and the pre-declared validation gate.',
      'tab:commission', '@{}lccc@{}', 'Configuration & One-step RMSE (K) & 3-h p95 error (K) & Gate', rows)

# In-text values
lines = ['\\makeatletter', '\\newcommand{\\vval}[1]{\\@ifundefined{vv@#1}{\\textbf{??}}{\\csname vv@#1\\endcsname}}']
for (cfg, c), r in P.iterrows():
    for col, d in [('total_pct', 1), ('eventday_pct', 1), ('ophours_pct', 1), ('event_pct', 1), ('peak_pct', 1), ('total_own_pct', 1),
                   ('ophours_own_pct', 1), ('event_own_pct', 1), ('max_exposure', 3), ('breach_010', 0), ('breach_025', 0), ('zero_breach_cases', 0),
                   ('total_kwh', 0), ('total_ref_kwh', 0), ('peak_kw', 2), ('peak_ref_kw', 2), ('rebound_kw', 2), ('dec_mean_s', 2), ('dec_p95_s', 2),
                   ('tier0', 0), ('tier1', 0), ('tier2', 0), ('tier3', 0), ('decisions', 0), ('fallback', 0)]:
        if col in r and pd.notna(r[col]): lines.append(f'\\expandafter\\def\\csname vv@{cfg}-{c}-{col}\\endcsname{{{r[col]:,.{d}f}}}')
    if 'decisions' in r and pd.notna(r.decisions) and r.decisions > 0:
        for k in range(4):
            if pd.notna(r.get(f'tier{k}')): lines.append(f'\\expandafter\\def\\csname vv@{cfg}-{c}-tier{k}pct\\endcsname{{{100*r[f"tier{k}"]/r.decisions:.1f}}}')
        if pd.notna(r.get('fallback')): lines.append(f'\\expandafter\\def\\csname vv@{cfg}-{c}-fallbackpct\\endcsname{{{100*r.fallback/r.decisions:.1f}}}')
for _, r in PS.iterrows():
    k = f'{r.config}-{r.a}-{r.b}-{r.metric}'
    for col, d in [('mean', 2), ('ci_low', 2), ('ci_high', 2), ('wins', 0), ('n_days', 0), ('replay_wins', 0)]:
        lines.append(f'\\expandafter\\def\\csname vv@{k}-{col}\\endcsname{{{r[col]:.{d}f}}}')
    lines.append(f'\\expandafter\\def\\csname vv@{k}-p\\endcsname{{{"<0.001" if r.wilcoxon_p < .001 else f"{r.wilcoxon_p:.3f}"}}}')
lines.append('\\makeatother')
(OUT/'numbers_v4.tex').write_text('\n'.join(lines) + '\n')
print('tables ok')

# Flexibility offered to the electricity system
F = pd.read_csv(A/'v4_flex.csv').set_index(['config', 'controller'])
rows = []
FCTL = ['native', 'reactive', 'scenario_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6', 'graded_w6']
for cfg in CFG:
    rows.append(f'\\multicolumn{{8}}{{@{{}}l}}{{\\textit{{{CFGL[cfg]}}}}}')
    for c in FCTL:
        if (cfg, c) not in F.index: continue
        r = F.loc[(cfg, c)]
        rows.append(f'\\quad {L[c]} & {r.kw:.2f} & {r.wm2:.2f} & {r.p10:.2f} & {r.share_pos:.0f} & {r.pct:.1f} & {r.peak_d:+.2f} & {r.reb:+.2f}')
    if cfg != CFG[-1]: rows.append('\\midrule')
table('t_flex', 'Demand flexibility delivered to the electricity system during DR events (six replays, 54 event days per configuration), relative to native setpoint control in the same climate: mean reduction of HVAC power over the four-hour event window (absolute and per unit floor area, 463.6\\,m$^2$), the reduction exceeded on 90\\,\\% of event days (firm reduction, P10), the share of event days with any reduction, the event-window energy reduction, the change in mean daily 5-min event peak (positive: lower peak) and the mean post-event rebound (18--20\\,h; negative: no rebound).',
      'tab:flex', '@{}lrrrrrrr@{}', 'Controller & Mean & Mean & Firm (P10) & Days with & Event energy & Peak & Rebound\\\\ & (kW) & (W\\,m$^{-2}$) & (kW) & reduction (\\%) & reduction (\\%) & change (kW) & (kW)', rows)
fl = []
for (cfg, c), r in F.iterrows():
    for col, d in [('kw', 2), ('wm2', 1), ('p10', 2), ('share_pos', 0), ('pct', 1), ('peak_d', 2), ('reb', 2)]:
        if pd.notna(r[col]): fl.append(f'\\expandafter\\def\\csname vv@{cfg}-{c}-flex_{col}\\endcsname{{{r[col]:.{d}f}}}')
with open(OUT/'numbers_v4.tex', 'r') as fh: txt = fh.read()
txt = txt.replace('\\makeatother', '\n'.join(fl) + '\n\\makeatother')
(OUT/'numbers_v4.tex').write_text(txt)
print('flex ok')

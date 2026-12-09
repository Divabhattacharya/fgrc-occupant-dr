"""Write every result number used in the manuscript as LaTeX macros + tables.

No number in the paper is typed by hand; all come from the v3 CSVs (and the
published v2 sweep for the fixed-margin budget settings, read from evidence).
"""
import json, re
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]; R = ROOT/'results/v3'
OUT = Path(__import__('sys').argv[1]); OUT.mkdir(parents=True, exist_ok=True)
T = pd.read_csv(R/'v3_results.csv'); P = pd.read_csv(R/'v3_pooled.csv', index_col=0)
PS = pd.read_csv(R/'v3_paired.csv'); C = pd.read_csv(R/'v3_criterion.csv')
V2 = pd.read_csv(ROOT.parent.parent/'outputs/Occupant_Centric_Control_Journal_20261208/evidence/controller_comparison.csv')

macros = {}
def m(name, value, fmt='{:.2f}'):
    macros[re.sub(r'[^A-Za-z]', '', name)] = fmt.format(value) if not isinstance(value, str) else value
alpha = {'native': 'Nat', 'reactive': 'Rea', 'scenario_w2': 'ScnTwo', 'scenario_w6': 'ScnSix', 'episode_budget_w2': 'EpbTwo',
         'episode_budget_w6': 'EpbSix', 'soft_recovery_w2': 'SoftTwo', 'soft_recovery_w6': 'SoftSix',
         'recovery_budget_w6': 'FixSix', 'graded_w2': 'FgTwo', 'graded_w6': 'FgSix'}
for cid, a in alpha.items():
    if cid not in P.index: continue
    r = P.loc[cid]
    m(a+'Save', r.saving_pct); m(a+'SaveKwh', r.saving_kwh, '{:.1f}'); m(a+'Event', r.event_saving_kwh, '{:.1f}')
    m(a+'Maxexp', r.max_exposure, '{:.3f}'); m(a+'BrTen', r.breach_010, '{:.0f}'); m(a+'BrQuarter', r.breach_025, '{:.0f}')
    m(a+'BrHalf', r.breach_050, '{:.0f}'); m(a+'Dec', r.decisions, '{:,.0f}'); m(a+'Visits', r.visits, '{:.0f}')
    m(a+'Cost', r.cost_saving, '{:.1f}'); m(a+'ZeroCases', r.cases_with_zero_breach_025, '{:.0f}')
    if r.decisions: m(a+'Fallback', 100*r.fallback/r.decisions, '{:.1f}')
    for k in range(4):
        if r.decisions and 'Fg' in a: m(a+'Tier'+'ABCD'[k], 100*r[f'tier{k}']/r.decisions, '{:.1f}')
    tot = r.saving_kwh
    if tot: m(a+'EventShare', 100*r.event/tot, '{:.0f}'); m(a+'OtherDaysShare', 100*r.other_days_saving/tot, '{:.0f}')
    s = T[T.controller == cid].saving_pct; m(a+'SaveMin', s.min()); m(a+'SaveMax', s.max())
m('NatKwh', P.loc['native', 'hvac_kwh'], '{:,.1f}'); m('NatVisits', P.loc['native', 'visits'], '{:.0f}')
m('NatMaxexp', P.loc['native', 'max_exposure'], '{:.3f}')
m('EventDays', int(PS.n_days.iloc[0]), '{:d}')
for _, r in PS[PS.a.isin(alpha) & PS.b.isin(alpha) & (PS.a != PS.b.str.replace('w6','w2'))].iterrows():
    key = alpha[r.a] + 'vs' + alpha[r.b] + ('Ev' if r.metric.startswith('event') else 'Day')
    m(key+'Mean', r['mean'], '{:+.3f}'); m(key+'Lo', r.ci_low, '{:+.3f}'); m(key+'Hi', r.ci_high, '{:+.3f}')
    m(key+'Wins', r.wins, '{:.0f}'); m(key+'P', r.wilcoxon_p if pd.notna(r.wilcoxon_p) else 1, '{:.3f}')
    m(key+'Total', r.total, '{:+.2f}')
passes = C[C.case != 'POOLED'].groupby('controller').passes.sum()
for cid, a in alpha.items():
    if cid in passes.index: m(a+'Passes', passes[cid], '{:.0f}')
pooled_pass = C[C.case == 'POOLED'].set_index('controller').passes
m('PooledPassList', ', '.join(sorted(pooled_pass[pooled_pass].index)) if pooled_pass.any() else 'none', '{}')
# v2 fixed-margin sweep (published primary case)
v2 = V2.set_index(V2.columns[0])
(OUT/'numbers.tex').write_text('\n'.join(f'\\newcommand{{\\R{k}}}{{{v}}}' for k, v in macros.items()) + '\n')

# Table: per-replay main metrics
def fmt_case(c): return {'FEB': 'Feb', 'DEC': 'Dec'}[c[:3]] + '--' + c[-1]
cases = ['FEB_A', 'FEB_B', 'FEB_C', 'DEC_A', 'DEC_B', 'DEC_C']
lab = {'reactive': 'Reactive', 'scenario_w2': 'Scenario MPC ($w=2$)', 'scenario_w6': 'Scenario MPC ($w=6$)',
       'episode_budget_w2': 'Episode budget ($w=2$)', 'episode_budget_w6': 'Episode budget ($w=6$)',
       'soft_recovery_w2': 'Soft recovery ($w=2$)', 'soft_recovery_w6': 'Soft recovery ($w=6$)',
       'recovery_budget_w6': 'Fixed-margin budget ($w=6$)', 'graded_w2': '\\textbf{FGRC} ($w=2$)', 'graded_w6': '\\textbf{FGRC} ($w=6$)'}
rows = []
for cid in lab:
    r = P.loc[cid]
    fb = f'{100*r.fallback/r.decisions:.1f}' if r.decisions else '--'
    rows.append(f"{lab[cid]} & {r.saving_pct:.2f} & {T[T.controller==cid].saving_pct.min():.2f}--{T[T.controller==cid].saving_pct.max():.2f} & "
                f"{r.event_saving_kwh:.1f} & {r.max_exposure:.3f} & {int(r.breach_010)} & {int(r.breach_025)} & {fb} \\\\")
(OUT/'table_pooled.tex').write_text('\n'.join(rows) + '\n')
rows = []
for cid in ['scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'graded_w6']:
    vals = []
    for c in cases:
        x = T[(T.controller == cid) & (T.case == c)].iloc[0]
        vals.append(f'{x.saving_pct:.2f} ({int(x.breach_025)})')
    rows.append(lab[cid] + ' & ' + ' & '.join(vals) + ' \\\\')
nat = [f"{T[(T.controller=='native')&(T.case==c)].hvac_kwh.iloc[0]:.1f}" for c in cases]
(OUT/'table_cases.tex').write_text('Native electricity (kWh) & ' + ' & '.join(nat) + ' \\\\\n\\midrule\n' + '\n'.join(rows) + '\n')
print(len(macros), 'macros'); print(open(OUT/'numbers.tex').read()[:3000])

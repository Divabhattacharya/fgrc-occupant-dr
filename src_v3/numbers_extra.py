"""Extra LaTeX macros: ablation, linearization, runtime, peaks (read from CSVs)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; R = ROOT/'results/v3'; OUT = Path(sys.argv[1])
P = pd.read_csv(R/'v3_pooled.csv', index_col=0); T = pd.read_csv(R/'v3_results.csv'); PS = pd.read_csv(R/'v3_paired.csv')
LS = pd.read_csv(R/'linear_summary.csv'); BD = pd.read_csv(R/'linear_bode.csv')
m = []
def mac(n, v): m.append(f'\\newcommand{{\\{n}}}{{{v}}}')
names = {'fgrc_B010': 'AblBTen', 'fgrc_B050': 'AblBHalf', 'fgrc_twotier': 'AblTwo', 'fgrc_nostress': 'AblNoStress', 'fgrc_lambda0': 'AblLamZero', 'graded_w6': 'AblBase'}
rng = T.groupby('controller').saving_pct.agg(['min', 'max'])
for k, n in names.items():
    if k not in P.index or pd.isna(P.loc[k, 'saving_kwh']): continue
    r = P.loc[k]
    mac(n+'Save', f'{r.saving_pct:.2f}'); mac(n+'Event', f'{r.event_saving_kwh:.1f}'); mac(n+'Maxexp', f'{r.max_exposure:.3f}')
    mac(n+'BrTen', int(r.breach_010)); mac(n+'BrQuarter', int(r.breach_025)); mac(n+'Unscreened', f'{100*r.fallback/max(r.decisions,1):.1f}')
    mac(n+'SaveMin', f'{rng.loc[k,"min"]:.2f}'); mac(n+'SaveMax', f'{rng.loc[k,"max"]:.2f}')
    for j, t in enumerate('ABCD'): mac(n+'Tier'+t, f'{100*r[f"tier{j}"]/max(r.decisions,1):.1f}')
    if k != 'graded_w6':
        s = PS[(PS.a == 'graded_w6') & (PS.b == k) & (PS.metric == 'saving_kwh')]
        if len(s): s = s.iloc[0]; mac(n+'DiffMean', f'{s["mean"]:+.3f}'); mac(n+'DiffLo', f'{s.ci_low:+.3f}'); mac(n+'DiffHi', f'{s.ci_high:+.3f}'); mac(n+'DiffP', f'{s.wilcoxon_p:.3f}' if s.wilcoxon_p >= 1e-3 else '<0.001')
s = PS[(PS.a == 'graded_w2') & (PS.b == 'graded_w6') & (PS.metric == 'saving_kwh')].iloc[0]
mac('FgTwovsSixMean', f'{s["mean"]:+.3f}'); mac('FgTwovsSixLo', f'{s.ci_low:+.3f}'); mac('FgTwovsSixHi', f'{s.ci_high:+.3f}')
mean = LS[LS.member == 'mean'].iloc[0]
mac('LinRho', f'{mean.rho:.4f}'); mac('LinTau', f'{mean.tau_h:.1f}'); mac('LinTauMin', f'{LS.tau_h.min():.1f}'); mac('LinTauMax', f'{LS.tau_h.max():.1f}')
mac('LinRhoMax', f'{LS.rho.max():.4f}'); mac('LinDcMin', f'{mean.dc_diag_min:.2f}'); mac('LinDcMax', f'{mean.dc_diag_max:.2f}')
mac('LinCross', f'{mean.dc_off_max:.2f}'); mac('LinPowerGain', f'{mean.dP_du*12:.2f}')
mac('LinBwFastH', f'{BD.bw_period_h.min():.2f}'); mac('LinBwSlowH', f'{BD.bw_period_h.max():.1f}')
fg = P.loc['graded_w6']; mac('FgSixDecMean', f'{fg.dec_mean_s:.2f}'); mac('FgSixDecPNF', f'{fg.dec_p95_s:.2f}'); mac('FgSixAdm', f'{fg.admissible_mean:.0f}')
mac('FixSixAdm', f'{P.loc["recovery_budget_w6"].admissible_mean:.0f}' if not pd.isna(P.loc["recovery_budget_w6"].admissible_mean) else '--')
for k, n in [('native', 'Nat'), ('graded_w6', 'FgSix'), ('soft_recovery_w6', 'SoftSix'), ('recovery_budget_w6', 'FixSix'), ('scenario_w6', 'ScnSix'), ('reactive', 'Rea'), ('episode_budget_w6', 'EpbSix')]:
    r = P.loc[k]; mac(n+'Peak', f'{r.event_peak_kw:.2f}'); mac(n+'Rebound', f'{r.rebound_kw:.2f}'); mac(n+'PPD', f'{r.ppd:.2f}')
    mac(n+'Before', f'{r.before_noon:.1f}'); mac(n+'Precool', f'{r.precool:.1f}'); mac(n+'Recov', f'{r.recovery:.1f}')
OUT.write_text('\n'.join(m) + '\n'); print(len(m), 'macros')

"""Aggregate the v3 matrix: per-case results, pooled totals, paired statistics, figures."""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src_v3')); sys.path.insert(0, str(ROOT/'src'))
from accounting_v3 import compare
from run_v3 import POLICIES
R = ROOT/'results/v3'; FIG = R/'figures'; FIG.mkdir(exist_ok=True)
CASES = [f'{w}_{g}' for w in ('FEB', 'DEC') for g in 'ABC']
ABL = ['fgrc_B010', 'fgrc_B050', 'fgrc_twotier', 'fgrc_nostress', 'fgrc_lambda0']
IDS = [p[0] for p in POLICIES] + ABL
NOSCREEN = {'fgrc_twotier': 2.0}

rows, daily = [], []
for case in CASES:
    nat = R/case/'native'
    for pid in IDS:
        run = R/case/pid
        if not (run/'run.json').exists(): print('missing', case, pid); continue
        s = compare(run, nat)
        d = pd.read_csv(run/'daily_accounting.csv'); d['case'] = case; d['controller'] = pid
        tr = pd.read_csv(run/'control_trace.csv', parse_dates=['local_time'])
        ctl = tr[tr.phase == 'control']
        dec = ctl[ctl.local_time.dt.minute % 15 == 0]
        dec = dec[dec.get('candidates', pd.Series(0, index=dec.index)).fillna(0) > 0] if 'candidates' in dec else dec.iloc[0:0]
        tiers = dec['tier'].value_counts().to_dict() if 'tier' in dec else {}
        n_dec = len(dec)
        fb = int((dec['feasible'] == False).sum()) if 'feasible' in dec else 0
        rec_peak = d['recovery_peak_5min_kw'].max()
        evd = d[pd.to_datetime(d.date).dt.dayofweek < 5]
        rows.append(dict(case=case, window=case[:3], group=case[-1], controller=pid,
            hvac_kwh=s['hvac_kwh'], native_kwh=s['hvac_kwh']+s['saving_kwh'], saving_kwh=s['saving_kwh'],
            saving_pct=s['saving_pct'], event_saving_kwh=s['event_saving_kwh'], cost_saving=s['cost_saving_units'],
            max_exposure=s['max_visit_exposure_Kh'], visits=s['visits'],
            breach_010=s['visit_breaches']['0.1'], breach_025=s['visit_breaches']['0.25'], breach_050=s['visit_breaches']['0.5'],
            decisions=n_dec, fallback=fb if not (pid.startswith('graded') or pid.startswith('fgrc')) else int(tiers.get(NOSCREEN.get(pid, 3.0), 0)),
            dec_mean_s=dec['decision_seconds'].mean() if 'decision_seconds' in dec else np.nan,
            dec_p95_s=dec['decision_seconds'].quantile(.95) if 'decision_seconds' in dec else np.nan,
            admissible_mean=dec['admissible'].mean() if 'admissible' in dec else np.nan,
            event_peak_kw=evd.event_peak_5min_kw.mean(), rebound_kw=evd.rebound_peak_delta_5min_kw.mean(),
            tier0=tiers.get(0.0, 0), tier1=tiers.get(1.0, 0), tier2=tiers.get(2.0, 0), tier3=tiers.get(3.0, 0),
            recovery_peak_kw=rec_peak, ppd=s['occupied_mean_ppd_assumed_inputs'],
            before_noon=d.before_noon_saving_kwh.sum(), precool=d.precool_saving_kwh.sum(), event=d.event_saving_kwh.sum(),
            recovery=d.recovery_saving_kwh.sum(), late=d.late_saving_kwh.sum(),
            event_days_saving=evd.saving_kwh.sum(), other_days_saving=d.saving_kwh.sum()-evd.saving_kwh.sum()))
        daily.append(d)
T = pd.DataFrame(rows); D = pd.concat(daily)
T.to_csv(R/'v3_results.csv', index=False); D.to_csv(R/'v3_daily.csv', index=False)

# Pooled over all six replays
P = T.groupby('controller').agg(hvac_kwh=('hvac_kwh', 'sum'), native_kwh=('native_kwh', 'sum'), saving_kwh=('saving_kwh', 'sum'),
    event_saving_kwh=('event_saving_kwh', 'sum'), max_exposure=('max_exposure', 'max'), visits=('visits', 'sum'),
    breach_010=('breach_010', 'sum'), breach_025=('breach_025', 'sum'), breach_050=('breach_050', 'sum'),
    decisions=('decisions', 'sum'), fallback=('fallback', 'sum'), tier0=('tier0', 'sum'), tier1=('tier1', 'sum'),
    tier2=('tier2', 'sum'), tier3=('tier3', 'sum'), cost_saving=('cost_saving', 'sum'),
    before_noon=('before_noon', 'sum'), precool=('precool', 'sum'), event=('event', 'sum'), recovery=('recovery', 'sum'),
    dec_mean_s=('dec_mean_s', 'mean'), dec_p95_s=('dec_p95_s', 'max'), admissible_mean=('admissible_mean', 'mean'),
    event_peak_kw=('event_peak_kw', 'mean'), rebound_kw=('rebound_kw', 'mean'), ppd=('ppd', 'mean'),
    late=('late', 'sum'), event_days_saving=('event_days_saving', 'sum'), other_days_saving=('other_days_saving', 'sum')).reindex(IDS)
P['saving_pct'] = 100*P.saving_kwh/P.native_kwh
P['cases_with_zero_breach_025'] = T.groupby('controller').apply(lambda g: int((g.breach_025 == 0).sum())).reindex(IDS)
P.to_csv(R/'v3_pooled.csv')

# Paired day-level statistics (weekday event days in the control period)
D['date_ts'] = pd.to_datetime(D.date)
ev = D[(D.date_ts.dt.dayofweek < 5)]
ev = ev[ev.apply(lambda r: r.date_ts < pd.Timestamp({'FEB': '2020-02-22', 'DEC': '2019-12-14'}[r.case[:3]]), axis=1)]
def paired(a, b, col='saving_kwh'):
    x = ev[ev.controller == a].set_index(['case', 'date'])[col]; y = ev[ev.controller == b].set_index(['case', 'date'])[col]
    d = (x - y).dropna().to_numpy()
    rng = np.random.default_rng(7); bs = np.array([rng.choice(d, len(d)).mean() for _ in range(20000)])
    w = stats.wilcoxon(d) if np.any(d != 0) else None
    return dict(a=a, b=b, metric=col, n_days=len(d), mean=float(d.mean()), total=float(d.sum()),
                ci_low=float(np.quantile(bs, .025)), ci_high=float(np.quantile(bs, .975)),
                wins=int((d > 0).sum()), wilcoxon_p=float(w.pvalue) if w else None)
pairs = [('soft_recovery_w6', 'scenario_w6'), ('soft_recovery_w2', 'scenario_w2'), ('graded_w6', 'recovery_budget_w6'),
         ('graded_w6', 'soft_recovery_w6'), ('graded_w6', 'episode_budget_w6'), ('graded_w6', 'scenario_w6'),
         ('graded_w2', 'scenario_w2'), ('episode_budget_w6', 'scenario_w6'), ('reactive', 'scenario_w6'),
         ('graded_w2', 'graded_w6')] + [('graded_w6', a) for a in ABL]
PS = [paired(a, b, c) for a, b in pairs for c in ('saving_kwh', 'event_saving_kwh')]
pd.DataFrame(PS).to_csv(R/'v3_paired.csv', index=False)

# Pre-declared joint criterion vs scenario w=2, per case and pooled
crit = []
for case in CASES + ['POOLED']:
    sub = T[T.case == case].set_index('controller') if case != 'POOLED' else P
    if 'scenario_w2' not in sub.index: continue
    r = sub.loc['scenario_w2']
    for pid in IDS:
        if pid in ('native', 'scenario_w2') or pid not in sub.index: continue
        x = sub.loc[pid]
        conds = [x.hvac_kwh <= r.hvac_kwh + 1e-9, x.event_saving_kwh >= r.event_saving_kwh - 1e-9, x.breach_025 <= r.breach_025]
        strict = [x.hvac_kwh < r.hvac_kwh - 1e-9, x.event_saving_kwh > r.event_saving_kwh + 1e-9, x.breach_025 < r.breach_025]
        crit.append(dict(case=case, controller=pid, passes=bool(all(conds) and any(strict))))
C = pd.DataFrame(crit); C.to_csv(R/'v3_criterion.csv', index=False)
print(P[['saving_pct', 'event_saving_kwh', 'max_exposure', 'breach_010', 'breach_025', 'decisions', 'fallback', 'tier0', 'tier1', 'tier2', 'tier3']].round(3).to_string())
print(pd.DataFrame(PS).round(3).to_string())
print(C.pivot(index='controller', columns='case', values='passes').to_string())
print(T.pivot(index='controller', columns='case', values='saving_pct').round(2).to_string())
print(T.pivot(index='controller', columns='case', values='breach_025').to_string())
print(T.pivot(index='controller', columns='case', values='max_exposure').round(3).to_string())

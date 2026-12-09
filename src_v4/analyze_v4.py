"""Aggregate the v4 matrix with layered savings reporting.

Every run is scored against the setpoint-only native controller of the same climate and replay
(the "plant reference"). Savings are reported over five accounting scopes:
  total     control + recovery days (all hours)
  eventday  weekday control days (all hours)
  ophours   weekday control days, 06-20 h (scheduled occupied hours)
  event     weekday control days, 14-18 h (high-tariff event window)
  peak      mean over event days of the 5-min peak HVAC electric demand inside the event window
"""
import json, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src_v4')); sys.path.insert(0, str(ROOT/'src_v3')); sys.path.insert(0, str(ROOT/'src'))
from accounting_v3 import read, visits
from run_v4 import POLICIES
OUT = ROOT/'results/v4/analysis'; OUT.mkdir(parents=True, exist_ok=True)
CASES = [f'{w}_{g}' for w in ('FEB', 'DEC') for g in 'ABC']
IDS = [p[0] for p in POLICIES]
CONFIGS = ['MEL_SP', 'MEL_AS', 'DEL_SP', 'DEL_AS']


def rundir(cfg, case, pid):
    return ROOT/'results/v3'/case/pid if cfg == 'MEL_SP' else ROOT/'results/v4'/cfg/case/pid


def reference(cfg, case):
    return rundir('MEL_SP' if cfg.startswith('MEL') else 'DEL_SP', case, 'native')


CACHE = {}
def load(run):
    if run not in CACHE: CACHE[run] = read(run)
    return CACHE[run]


def score(cfg, case, pid):
    t, m = load(rundir(cfg, case, pid)); n, _ = load(reference(cfg, case)); o, _ = load(rundir(cfg, case, 'native'))
    if not t.index.equals(n.index): raise ValueError('unpaired clocks')
    cs, ce = pd.Timestamp(m['control_start']), pd.Timestamp(m['control_end'])
    idx = t.index; wk = idx.dayofweek < 5; h = idx.hour
    scopes = {'total': idx >= cs, 'eventday': (idx >= cs) & (idx < ce) & wk,
              'ophours': (idx >= cs) & (idx < ce) & wk & (h >= 6) & (h < 20),
              'event': (idx >= cs) & (idx < ce) & wk & (h >= 14) & (h < 18)}
    r = dict(config=cfg, case=case, window=case[:3], group=case[-1], controller=pid)
    for k, mk in scopes.items():
        r[f'{k}_kwh'] = t.hvac_kwh[mk].sum(); r[f'{k}_ref_kwh'] = n.hvac_kwh[mk].sum(); r[f'{k}_own_kwh'] = o.hvac_kwh[mk].sum()
    ev = scopes['event']; days = pd.Series(idx[ev].date, index=idx[ev])
    r['peak_kw'] = (t.hvac_kwh[ev].groupby(days.values).max()*12).mean()
    r['peak_ref_kw'] = (n.hvac_kwh[ev].groupby(days.values).max()*12).mean()
    rec = (idx >= cs) & (idx < ce) & wk & (h >= 18) & (h < 20)
    rd = pd.Series(idx[rec].date, index=idx[rec])
    r['rebound_kw'] = ((t.hvac_kwh[rec] - n.hvac_kwh[rec])*12).groupby(rd.values).max().mean()
    r['cost_saving'] = float((n.cost_units - t.cost_units)[scopes['total']].sum())
    eps = [v for v in visits(t) if pd.Timestamp(v['last_occupied']) >= cs]
    x = np.array([v['exposure_Kh'] for v in eps])
    r.update(visits=len(x), max_exposure=x.max(), breach_010=int((x > .1+1e-9).sum()), breach_025=int((x > .25+1e-9).sum()),
             breach_050=int((x > .5+1e-9).sum()), p95_exposure=np.quantile(x, .95))
    occ = [t.loc[(idx >= cs) & (t[f'presence_{i}'] > 0), f'ppd_{i}'] for i in range(1, 6)]
    r['ppd'] = pd.concat(occ).mean()
    if 'oa_kgs' in t: r['oa_kgs_mean'] = t.loc[scopes['ophours'], 'oa_kgs'].mean()
    dec = t[(idx >= cs) & (idx < ce) & (idx.minute % 15 == 0)]
    if 'candidates' in dec and dec['candidates'].fillna(0).gt(0).any():
        dec = dec[dec['candidates'].fillna(0) > 0]; tiers = dec['tier'].value_counts() if 'tier' in dec else pd.Series(dtype=float)
        r['decisions'] = len(dec)
        for k in range(4): r[f'tier{k}'] = int(tiers.get(float(k), 0))
        r['tier_pen'] = int(tiers.get(-2.0, 0))
        r['fallback'] = (int((dec['feasible'] == False).sum()) if 'feasible' in dec else 0) if not pid.startswith('graded') else r['tier3']
        dsec = dec['decision_seconds'].dropna() if 'decision_seconds' in dec else pd.Series(dtype=float)
        r['dec_mean_s'] = dsec.mean(); r['dec_p95_s'] = dsec.quantile(.95) if len(dsec) else np.nan
    # day-level paired data (weekday control days)
    daily = []
    for d in sorted(set(idx[scopes['eventday']].date)):
        md = (idx.date == d)
        mev = md & (h >= 14) & (h < 18)
        daily.append(dict(config=cfg, case=case, controller=pid, date=str(d),
                          day_saving=float((n.hvac_kwh - t.hvac_kwh)[md].sum()), event_saving=float((n.hvac_kwh - t.hvac_kwh)[mev].sum()),
                          day_ref=float(n.hvac_kwh[md].sum()), event_ref=float(n.hvac_kwh[mev].sum())))
    return r, daily


rows, daily = [], []
for cfg in CONFIGS:
    for case in CASES:
        for pid in IDS:
            if not (rundir(cfg, case, pid)/'run.json').exists(): print('missing', cfg, case, pid); continue
            try:
                r, d = score(cfg, case, pid); rows.append(r); daily += d
            except Exception as e: print('FAIL', cfg, case, pid, e)
T = pd.DataFrame(rows); D = pd.DataFrame(daily)
T.to_csv(OUT/'v4_results.csv', index=False); D.to_csv(OUT/'v4_daily.csv', index=False)

agg = {c: 'sum' for c in T if c.endswith('_kwh') or c in ('visits', 'breach_010', 'breach_025', 'breach_050', 'cost_saving', 'decisions',
                                                          'tier0', 'tier1', 'tier2', 'tier3', 'tier_pen', 'fallback')}
agg.update(max_exposure='max', p95_exposure='max', peak_kw='mean', peak_ref_kw='mean', rebound_kw='mean', ppd='mean',
           dec_mean_s='mean', dec_p95_s='max')
if 'oa_kgs_mean' in T: agg['oa_kgs_mean'] = 'mean'
agg = {k: v for k, v in agg.items() if k in T}
P = T.groupby(['config', 'controller']).agg(agg)
for k in ('total', 'eventday', 'ophours', 'event'):
    P[f'{k}_pct'] = 100*(P[f'{k}_ref_kwh'] - P[f'{k}_kwh'])/P[f'{k}_ref_kwh']          # vs plant reference
    P[f'{k}_own_pct'] = 100*(P[f'{k}_own_kwh'] - P[f'{k}_kwh'])/P[f'{k}_own_kwh']      # vs own-configuration native
P['peak_pct'] = 100*(P.peak_ref_kw - P.peak_kw)/P.peak_ref_kw
P['zero_breach_cases'] = T.groupby(['config', 'controller']).apply(lambda g: int((g.breach_025 == 0).sum()))
P = P.reindex(pd.MultiIndex.from_product([CONFIGS, IDS])).dropna(how='all')
P.to_csv(OUT/'v4_pooled.csv')


def paired(cfg, a, b, col):
    x = D[(D.config == cfg) & (D.controller == a)].set_index(['case', 'date'])[col]
    y = D[(D.config == cfg) & (D.controller == b)].set_index(['case', 'date'])[col]
    d = (x - y).dropna().to_numpy()
    if not len(d): return None
    rng = np.random.default_rng(7); bs = np.array([rng.choice(d, len(d)).mean() for _ in range(20000)])
    w = stats.wilcoxon(d) if np.any(d != 0) else None
    # replay-level sign test on the scope total
    xr = T[(T.config == cfg) & (T.controller == a)].set_index('case'); yr = T[(T.config == cfg) & (T.controller == b)].set_index('case')
    sc = {'day_saving': 'eventday', 'event_saving': 'event'}[col]
    dr = (yr[f'{sc}_kwh'] - xr[f'{sc}_kwh']).dropna()
    sign = stats.binomtest(int((dr > 0).sum()), int((dr != 0).sum())).pvalue if (dr != 0).any() else None
    return dict(config=cfg, a=a, b=b, metric=col, n_days=len(d), mean=d.mean(), total=d.sum(), ci_low=np.quantile(bs, .025),
                ci_high=np.quantile(bs, .975), wins=int((d > 0).sum()), wilcoxon_p=w.pvalue if w else None,
                replay_wins=int((dr > 0).sum()), replays=len(dr), sign_p=sign)


PS = []
for cfg in CONFIGS:
    for b in ['native', 'reactive', 'scenario_w6', 'episode_budget_w6', 'soft_recovery_w6', 'recovery_budget_w6', 'penalty_w6']:
        for col in ('day_saving', 'event_saving'):
            p = paired(cfg, 'graded_w6', b, col)
            if p: PS.append(p)
PS = pd.DataFrame(PS); PS.to_csv(OUT/'v4_paired.csv', index=False)

show = ['total_pct', 'eventday_pct', 'ophours_pct', 'event_pct', 'peak_pct', 'total_own_pct', 'max_exposure', 'breach_010', 'breach_025', 'zero_breach_cases']
with pd.option_context('display.width', 250):
    print(P[[c for c in show if c in P]].round(3).to_string())
    print(PS.round(4).to_string())

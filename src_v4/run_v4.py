"""v4 matrix: plant configuration x window x occupancy group x controller.

Configurations
  DEL_SP  New Delhi, setpoint authority only            (model/envelope commissioned on DEL_SP)
  DEL_AS  New Delhi, setpoint + demand-controlled OA    (model/envelope commissioned on DEL_AS)
  MEL_AS  Melbourne, setpoint + demand-controlled OA    (model/envelope commissioned on MEL_AS)
  MEL_SP  Melbourne, setpoint only: the v3 study (results/v3); only the penalty baseline is added here.
Delhi windows are the Melbourne source windows shifted by whole weeks into the Delhi cooling season.
"""
import argparse, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('ENERGYPLUS_ROOT', str(ROOT.parent/'occupancy_controller/vendor/EnergyPlus-26.2.0-4bd7a1f26f-Darwin-macOS14.0-arm64'))
WINDOWS = {'FEB': dict(start='2020-02-05', control_start='2020-02-12', control_end='2020-02-22', end='2020-02-24'),
           'DEC': dict(start='2019-11-25', control_start='2019-12-02', control_end='2019-12-14', end='2019-12-16')}
CONFIGS = {  # name: climate, airside, {window: shift_days}
    'DEL_SP': ('delhi', 0, {'DEC': 161, 'FEB': 119}),
    'DEL_AS': ('delhi', 1, {'DEC': 161, 'FEB': 119}),
    'MEL_AS': ('melbourne', 1, {'DEC': 0, 'FEB': 0})}
POLICIES = [('native', 'native', .25, 0, {}), ('reactive', 'reactive', .25, 0, {}),
            ('scenario_w6', 'predictive_scenario', 1, 6, {}), ('episode_budget_w6', 'visit_budget', .25, 6, {}),
            ('soft_recovery_w6', 'recovery_predictive', 1, 6, {}), ('recovery_budget_w6', 'recovery_budget', .25, 6, {}),
            ('penalty_w6', 'recovery_graded', .25, 6, {'FGRC_MODE': 'penalty', 'FGRC_RHO': '100'}),
            ('graded_w2', 'recovery_graded', .25, 2, {}), ('graded_w6', 'recovery_graded', .25, 6, {})]


def run(cfg, window, group, pid, policy, budget, weight, env):
    if cfg == 'MEL_SP':
        out = ROOT/'results/v3'/f'{window}_{group}'/pid; script = 'src_v3/simulate_v3.py'
        extra = ['--thermal', str(ROOT/'data/controller_model_v1.json')]
    else:
        clim, air, shifts = CONFIGS[cfg]; out = ROOT/'results/v4'/cfg/f'{window}_{group}'/pid; script = 'src_v4/simulate_v4.py'
        extra = ['--thermal', str(ROOT/f'results/v4/thermal_{cfg}/model.json'), '--calibration', str(ROOT/f'results/v4/envelope_{cfg}.json'),
                 '--climate', clim, '--airside', str(air), '--shift-days', str(shifts[window])]
    if (out/'run.json').exists(): return 'cached'
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(ROOT/script), '--policy', policy, '--out', str(out), '--budget', str(budget),
           '--service-weight', str(weight), '--forecast', str(ROOT/f'data/v3/forecast_{group}.npz'),
           '--presence', str(ROOT/f'data/v3/presence_{group}.csv'), *extra]
    for k, v in WINDOWS[window].items(): cmd += ['--'+k.replace('_', '-'), v]
    t = time.monotonic()
    with open(str(out)+'.log', 'w') as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, **env})
    return f'rc={r.returncode} {time.monotonic()-t:.0f}s'


def main(a):
    jobs = [(c, w, g, *p) for c in a.configs for w in WINDOWS for g in 'ABC' for p in POLICIES
            if c != 'MEL_SP' or p[0] == 'penalty_w6']
    jobs.sort(key=lambda j: j[3] != 'native')
    with ThreadPoolExecutor(a.workers) as ex:
        for j, msg in zip(jobs, ex.map(lambda j: run(*j), jobs)): print(*j[:4], msg, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--configs', nargs='+', default=['DEL_SP', 'DEL_AS', 'MEL_AS', 'MEL_SP']); p.add_argument('--workers', type=int, default=8)
    main(p.parse_args())

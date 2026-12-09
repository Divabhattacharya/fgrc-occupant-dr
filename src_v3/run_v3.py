"""Run the v3 matrix: occupancy groups x windows x controllers, in parallel."""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src_v3')); sys.path.insert(0, str(ROOT/'src'))
os.environ.setdefault('ENERGYPLUS_ROOT', str(ROOT.parent/'occupancy_controller/vendor/EnergyPlus-26.2.0-4bd7a1f26f-Darwin-macOS14.0-arm64'))
WINDOWS = {'FEB': dict(start='2020-02-05', control_start='2020-02-12', control_end='2020-02-22', end='2020-02-24'),
           'DEC': dict(start='2019-11-25', control_start='2019-12-02', control_end='2019-12-14', end='2019-12-16')}
POLICIES = [('native', 'native', .25, 0), ('reactive', 'reactive', .25, 0),
            ('scenario_w2', 'predictive_scenario', 1, 2), ('scenario_w6', 'predictive_scenario', 1, 6),
            ('episode_budget_w2', 'visit_budget', .25, 2), ('episode_budget_w6', 'visit_budget', .25, 6),
            ('soft_recovery_w2', 'recovery_predictive', 1, 2), ('soft_recovery_w6', 'recovery_predictive', 1, 6),
            ('recovery_budget_w6', 'recovery_budget', .25, 6),
            ('graded_w2', 'recovery_graded', .25, 2), ('graded_w6', 'recovery_graded', .25, 6)]


def run(case_dir, window, group, pid, policy, budget, weight):
    out = case_dir/pid
    if (out/'run.json').exists():
        return pid, 'cached'
    cmd = [sys.executable, str(ROOT/'src_v3/simulate_v3.py'), '--policy', policy, '--out', str(out),
           '--budget', str(budget), '--service-weight', str(weight),
           '--thermal', str(ROOT/'data/controller_model_v1.json'),
           '--forecast', str(ROOT/f'data/v3/forecast_{group}.npz'), '--presence', str(ROOT/f'data/v3/presence_{group}.csv')]
    for k, v in WINDOWS[window].items():
        cmd += ['--'+k.replace('_', '-'), v]
    t = time.monotonic()
    with open(str(out)+'.log', 'w') as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
    return pid, f'rc={r.returncode} {time.monotonic()-t:.0f}s'


def main(a):
    jobs = []
    for window in a.windows:
        for group in a.groups:
            case = ROOT/'results/v3'/f'{window}_{group}'; case.mkdir(parents=True, exist_ok=True)
            for pid, policy, budget, weight in POLICIES:
                if a.only and pid not in a.only: continue
                jobs.append((case, window, group, pid, policy, budget, weight))
    # natives first so comparisons are possible as soon as other runs finish
    jobs.sort(key=lambda j: j[3] != 'native')
    with ThreadPoolExecutor(a.workers) as ex:
        for (pid, msg), j in zip(ex.map(lambda j: run(*j), jobs), jobs):
            print(j[1], j[2], pid, msg, flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--windows', nargs='+', default=list(WINDOWS)); p.add_argument('--groups', nargs='+', default=['A', 'B', 'C'])
    p.add_argument('--only', nargs='*'); p.add_argument('--workers', type=int, default=8)
    main(p.parse_args())

"""FGRC sensitivity/ablation runs on all six replays (w=6)."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src_v3'))
from run_v3 import WINDOWS
os.environ.setdefault('ENERGYPLUS_ROOT', str(ROOT.parent/'occupancy_controller/vendor/EnergyPlus-26.2.0-4bd7a1f26f-Darwin-macOS14.0-arm64'))
VARIANTS = {'fgrc_B010': (.10, {}), 'fgrc_B050': (.50, {}),
            'fgrc_twotier': (.25, {'FGRC_KAPPA': '1,0', 'FGRC_STRESS': '1,0'}),
            'fgrc_nostress': (.25, {'FGRC_KAPPA': '1,0.5,0', 'FGRC_STRESS': '0,0,0'}),
            'fgrc_lambda0': (.25, {'FGRC_LAMBDA': '0'})}
def run(case, window, group, vid):
    budget, env = VARIANTS[vid]; out = ROOT/'results/v3'/case/vid
    if (out/'run.json').exists(): return 'cached'
    cmd = [sys.executable, str(ROOT/'src_v3/simulate_v3.py'), '--policy', 'recovery_graded', '--out', str(out),
           '--budget', str(budget), '--service-weight', '6', '--thermal', str(ROOT/'data/controller_model_v1.json'),
           '--forecast', str(ROOT/f'data/v3/forecast_{group}.npz'), '--presence', str(ROOT/f'data/v3/presence_{group}.csv')]
    for k, v in WINDOWS[window].items(): cmd += ['--'+k.replace('_', '-'), v]
    t = time.monotonic()
    with open(str(out)+'.log', 'w') as log:
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, **env})
    return f'rc={r.returncode} {time.monotonic()-t:.0f}s'
jobs = [(f'{w}_{g}', w, g, v) for w in WINDOWS for g in 'ABC' for v in VARIANTS]
with ThreadPoolExecutor(8) as ex:
    for j, msg in zip(jobs, ex.map(lambda j: run(*j), jobs)): print(*j, msg, flush=True)

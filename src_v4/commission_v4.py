"""Commission, fit and calibrate the thermal-electrical predictor for each v4 plant configuration."""
import os, subprocess, sys, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; PY = sys.executable
os.environ.setdefault('ENERGYPLUS_ROOT', str(ROOT.parent/'occupancy_controller/vendor/EnergyPlus-26.2.0-4bd7a1f26f-Darwin-macOS14.0-arm64'))
CONFIGS = {  # name: (climate, airside, shift_days for source 2019-11-04 commissioning window)
    'DEL_SP': ('delhi', 0, 154), 'DEL_AS': ('delhi', 1, 154), 'MEL_AS': ('melbourne', 1, 63)}
OUT = ROOT/'results/v4/commission'
def run(name):
    clim, air, shift = CONFIGS[name]; out = OUT/name; out.parent.mkdir(parents=True, exist_ok=True)
    log = open(str(out)+'.log', 'a')
    if not (out/'run.json').exists():
        subprocess.run([PY, str(ROOT/'src_v4/simulate_v4.py'), '--policy', 'commission', '--out', str(out), '--seed', '404',
            '--presence', str(ROOT/'data/v3/presence_A.csv'), '--forecast', str(ROOT/'data/v3/forecast_A.npz'),
            '--start', '2019-11-04', '--control-start', '2019-11-11', '--control-end', '2019-11-25', '--end', '2019-11-25',
            '--shift-days', str(shift), '--climate', clim, '--airside', str(air)], stdout=log, stderr=subprocess.STDOUT, check=True)
    model = ROOT/f'results/v4/thermal_{name}'
    if not (model/'model.json').exists():
        r = subprocess.run([PY, str(ROOT/'src/fit_thermal.py'), '--run', str(out), '--out', str(model), '--alpha', '100'], stdout=log, stderr=subprocess.STDOUT)
        if r.returncode: return f'{name}: FIT FAILED (see log)'
    env = ROOT/f'results/v4/envelope_{name}.json'
    if not env.exists():
        subprocess.run([PY, str(ROOT/'src/calibrate_recovery.py'), '--model', str(model/'model.json'), '--run', str(out), '--out', str(env)], stdout=log, stderr=subprocess.STDOUT, check=True)
    v = json.loads((model/'model.json').read_text())['validation']
    return f"{name}: rmse {max(v['one_step_rmse_K']):.3f} p95 {v['three_hour_rollout_p95_worst_zone_error_K']:.3f} gate {v['gate_passed']}"
with ThreadPoolExecutor(3) as ex:
    for m in ex.map(run, CONFIGS): print(m, flush=True)

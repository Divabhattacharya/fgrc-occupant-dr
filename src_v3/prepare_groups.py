"""Build three disjoint five-room occupancy groups from the 16 Study-07 channels.

Group A = channels 1-5 (original study), B = 6-10, C = 11-15. Each group's channels
are mapped to plant zones 1-5 so the unchanged controller code can be reused.
"""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
GROUPS = {'A': [1, 2, 3, 4, 5], 'B': [6, 7, 8, 9, 10], 'C': [11, 12, 13, 14, 15]}
wide = pd.read_csv(ROOT/'data/development_v2/07/presence_pretest.csv', index_col=0)
fc = np.load(ROOT/'results/forecast_v1/07/development_predictions_ns.npz')
for g, ch in GROUPS.items():
    sub = wide[[str(c) for c in ch]].copy(); sub.columns = ['1', '2', '3', '4', '5']
    sub.to_csv(ROOT/f'data/v3/presence_{g}.csv')
    keep = np.isin(fc['room'], ch)
    remap = {c: i+1 for i, c in enumerate(ch)}
    np.savez(ROOT/f'data/v3/forecast_{g}.npz', time=fc['time'][keep], p=fc['p'][keep], y=fc['y'][keep],
             room=np.array([remap[int(r)] for r in fc['room'][keep]]))
    print(g, ch, int(keep.sum()))

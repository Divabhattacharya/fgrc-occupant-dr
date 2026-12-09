"""Local linearization of the identified ridge thermal predictor and classical
control-system plots (pole-zero map, step response, Bode). Computed in Python
with numpy/scipy; plotted in MATLAB Control System Toolbox style."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd, scipy.linalg as sla
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from control import thermal_features
from mstyle import setup, MC
setup()
OUT = ROOT/'results/v3/figures_color'; TAB = ROOT/'results/v3'
m = json.load(open(ROOT/'data/controller_model_v1.json'))
coef, icpt, mu, sc = (np.array(m[k]) for k in ('coef', 'intercept', 'mean', 'scale'))
TS = 300.0
# Operating point: native weekday 14:00-16:00 means across all six replays.
rows = []
for case in sorted((ROOT/'results/v3').glob('*_[ABC]')):
    t = pd.read_csv(case/'native/control_trace.csv', parse_dates=['local_time'])
    t = t[(t.phase != 'warmup') & (t.local_time.dt.day_of_week < 5) & (t.local_time.dt.hour.between(14, 15))]
    rows.append(t)
op = pd.concat(rows)
T0 = np.array([op[f'temperature_before_{i}'].mean() for i in range(1, 6)])
Tout0, sol0 = op.outdoor_before.mean(), op.solar_before.mean()
SP0 = np.full(5, 23.9); OCC0 = np.array([op[f'presence_{i}'].mean() for i in range(1, 6)])
CLOCK = pd.Timestamp('2020-02-12 15:00')

def step(x, u, w, member):
    T, L, M = x[:5], x[5:10], x[10:]
    occ, tout, sol = w[:5], w[5], w[6]
    f = (thermal_features(T, L, u, occ, tout, sol, CLOCK, M) - mu) / sc
    c = coef.mean(0) if member is None else coef[member]
    b = icpt.mean(0) if member is None else icpt[member]
    pred = c @ f + b
    Tn = T + pred[:5]
    return np.r_[Tn, T, M + (Tn - M)/72], pred[5]

def jac(fun, z0, h=1e-4):
    y0 = fun(z0); J = np.zeros((len(np.atleast_1d(y0)), len(z0)))
    for i in range(len(z0)):
        e = np.zeros_like(z0); e[i] = h
        J[:, i] = (np.atleast_1d(fun(z0+e)) - np.atleast_1d(fun(z0-e))) / (2*h)
    return J

x0 = np.r_[T0, T0, T0]; w0 = np.r_[OCC0, Tout0, sol0]
lin = {}
for mem in [None, 0, 1, 2, 3, 4]:
    F = jac(lambda x: step(x, SP0, w0, mem)[0], x0)
    G = jac(lambda u: step(x0, u, w0, mem)[0], SP0)
    E = jac(lambda w: step(x0, SP0, w, mem)[0], w0)
    hP = jac(lambda z: step(z[:15], z[15:], w0, mem)[1], np.r_[x0, SP0])[0]
    lin[mem] = dict(F=F, G=G, E=E, hx=hP[:15], hu=hP[15:])
C = np.c_[np.eye(5), np.zeros((5, 10))]
L0 = lin[None]; F, G = L0['F'], L0['G']
np.savez(TAB/'linear_model.npz', F=F, G=G, E=L0['E'], C=C, x0=x0, w0=w0, u0=SP0)

def zeros_siso(F, g, c, d=0.):
    n = len(F)
    A = np.block([[F, g[:, None]], [c[None, :], np.array([[d]])]])
    B = np.zeros((n+1, n+1)); B[:n, :n] = np.eye(n)
    z = sla.eigvals(A, B); return z[np.isfinite(z)]

# ---- table: poles, time constants, DC gains, controllability
summary = []
for mem, L in lin.items():
    ev = np.linalg.eigvals(L['F']); r = np.abs(ev)
    dom = ev[np.argmax(r)]
    dc = C @ np.linalg.solve(np.eye(15) - L['F'], L['G'])
    ctrb = np.hstack([np.linalg.matrix_power(L['F'], k) @ L['G'] for k in range(15)])
    obsv = np.vstack([C @ np.linalg.matrix_power(L['F'], k) for k in range(15)])
    summary.append(dict(member='mean' if mem is None else f'M{mem+1}', rho=r.max(),
        tau_h=-TS/np.log(r.max())/3600, n_complex=int((np.abs(ev.imag) > 1e-9).sum()),
        dc_diag_min=np.diag(dc).min(), dc_diag_max=np.diag(dc).max(),
        dc_off_max=np.abs(dc - np.diag(np.diag(dc))).max(),
        ctrb_rank=np.linalg.matrix_rank(ctrb, tol=1e-9), obsv_rank=np.linalg.matrix_rank(obsv, tol=1e-9),
        stable=bool(r.max() < 1), dP_du=L['hu'].sum()))
pd.DataFrame(summary).to_csv(TAB/'linear_summary.csv', index=False)
pd.DataFrame(dict(T0=T0, occ0=OCC0)).assign(Tout=Tout0, solar=sol0).to_csv(TAB/'linear_operating_point.csv', index=False)
print(pd.DataFrame(summary).round(4).to_string())
print('operating point', T0.round(2), Tout0, sol0, OCC0.round(2))

# ---- Figure: pole-zero map (MATLAB pzmap style)
fig, ax = plt.subplots(figsize=(3.5, 3.3))
th = np.linspace(0, 2*np.pi, 400); ax.plot(np.cos(th), np.sin(th), ':', color='0.45', lw=.8)
for j, (mem, L) in enumerate(lin.items()):
    ev = np.linalg.eigvals(L['F']); col = MC[j % 7]
    ax.plot(ev.real, ev.imag, 'x', color=col, ms=6, mew=1.2, label='mean model' if mem is None else f'member {mem+1}')
    z = zeros_siso(L['F'], L['G'][:, 0], C[0])
    z = z[np.abs(z) < 3]
    ax.plot(z.real, z.imag, 'o', mfc='none', color=col, ms=5, mew=1)
ax.set(xlabel='Real Axis', ylabel='Imaginary Axis', title='Pole-Zero Map (discrete, Tₛ = 300 s)', xlim=(-1.15, 1.15), ylim=(-1.15, 1.15), aspect='equal')
ax.legend(fontsize=6, loc='lower left', ncol=2)
fig.tight_layout(); [fig.savefig(OUT/f'ctl_pzmap.{e}', dpi=300) for e in ('png', 'pdf')]; plt.close(fig)
# zoom
fig, ax = plt.subplots(figsize=(3.5, 3.3))
ax.plot(np.cos(th), np.sin(th), ':', color='0.45', lw=.8)
for j, (mem, L) in enumerate(lin.items()):
    ev = np.linalg.eigvals(L['F']); ax.plot(ev.real, ev.imag, 'x', color=MC[j % 7], ms=6, mew=1.2)
ax.set(xlim=(.6, 1.04), ylim=(-.2, .2), xlabel='Real Axis', ylabel='Imaginary Axis', title='Pole-Zero Map (zoom near z = 1)')
fig.tight_layout(); [fig.savefig(OUT/f'ctl_pzmap_zoom.{e}', dpi=300) for e in ('png', 'pdf')]; plt.close(fig)

# ---- Figure: step response, +1 K setpoint step in each zone (diagonal), 6 h
N = 72
def stepresp(F, G, j):
    x = np.zeros(15); y = []
    for k in range(N+1):
        y.append(C @ x); x = F @ x + G[:, j]
    return np.array(y)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.7))
tt = np.arange(N+1)*TS
for j in range(5):
    y = stepresp(F, G, j)
    axs[0].step(tt/3600, y[:, j], where='post', color=MC[j], lw=1.2, label=f'Zone {j+1}')
y = np.zeros((N+1, 5)); x = np.zeros(15)
for k in range(N+1): y[k] = C @ x; x = F @ x + G.sum(1)
for j in range(5): axs[1].step(tt/3600, y[:, j], where='post', color=MC[j], lw=1.2)
P = []; x = np.zeros(15)
for k in range(N+1): P.append(L0['hx'] @ x + L0['hu'].sum()); x = F @ x + G.sum(1)
ax2 = axs[1].twinx(); ax2.step(tt/3600, np.array(P)*12, where='post', color='k', ls='--', lw=1)
ax2.set_ylabel('ΔHVAC power (kW)'); ax2.grid(False)
axs[0].set(title='Step Response: Tₛₚ,ᵢ → Tᵢ', xlabel='Time (hours)', ylabel='Amplitude (K per K)')
axs[1].set(title='Step Response: all setpoints +1 K', xlabel='Time (hours)', ylabel='ΔT (K)')
axs[0].legend(fontsize=6.5, loc='center right', bbox_to_anchor=(1, .6))
fig.tight_layout(); [fig.savefig(OUT/f'ctl_step.{e}', dpi=300) for e in ('png', 'pdf')]; plt.close(fig)
pd.DataFrame(dict(t_h=tt/3600, dP_kW=np.array(P)*12, **{f'dT{j+1}': y[:, j] for j in range(5)})).to_csv(TAB/'linear_step.csv', index=False)

# ---- Figure: Bode diagram (zone setpoint i → zone temp i), per zone, mean model
wN = np.pi/TS; w = np.logspace(np.log10(wN)-4, np.log10(wN), 400)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(3.6, 3.9), sharex=True)
bode = {}
for j in range(5):
    H = np.array([(C @ np.linalg.solve(np.exp(1j*wi*TS)*np.eye(15) - F, G[:, j]))[j] for wi in w])
    bode[j] = H
    a1.semilogx(w, 20*np.log10(np.abs(H)), color=MC[j], lw=1.1, label=f'Zone {j+1}')
    a2.semilogx(w, np.unwrap(np.angle(H))*180/np.pi, color=MC[j], lw=1.1)
a1.set(ylabel='Magnitude (dB)', title='Bode Diagram'); a2.set(ylabel='Phase (deg)', xlabel='Frequency (rad/s)')
for a in (a1, a2): a.axvline(wN, color='k', lw=.8)
a1.legend(fontsize=6, ncol=2, loc='lower left')
fig.tight_layout(); [fig.savefig(OUT/f'ctl_bode.{e}', dpi=300) for e in ('png', 'pdf')]; plt.close(fig)
bw = []
for j, H in bode.items():
    mag = 20*np.log10(np.abs(H)); dc = mag[0]
    idx = np.flatnonzero(mag < dc-3); bw.append(w[idx[0]] if len(idx) else np.nan)
pd.DataFrame(dict(zone=range(1, 6), dc_dB=[20*np.log10(abs(bode[j][0])) for j in range(5)], bw_rad_s=bw,
    bw_period_h=[2*np.pi/b/3600 for b in bw])).to_csv(TAB/'linear_bode.csv', index=False)
print(pd.read_csv(TAB/'linear_bode.csv').round(4).to_string())

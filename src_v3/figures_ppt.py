"""Extra figures for the BTP presentation (requested by the supervisor).
Usage: python figures_ppt.py <results_dir> <outdir>
  results_dir = work/visit_controller/results
Figures: p1_power_profile, p2_zone_temps, p3_forecaster, p4_thermal_fit"""
import sys, json, glob
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.6})
REPLAYS = ["FEB_A", "FEB_B", "FEB_C", "DEC_A", "DEC_B", "DEC_C"]
METERS = ["Cooling:Electricity [J](TimeStep)", "Fans:Electricity [J](TimeStep)",
          "Heating:Electricity [J](TimeStep)", "Pumps:Electricity [J](TimeStep)"]


def daily_profiles(run):
    """HVAC power (kW) per 5-min step for each scored weekday (event day)."""
    tr = pd.read_csv(run / "control_trace.csv", usecols=["local_time", "phase"])
    m = pd.read_csv(run / "eplusmtr.csv")
    p = m[METERS].sum(axis=1).to_numpy()[: len(tr)] / 300.0 / 1000.0
    t = pd.to_datetime(tr["local_time"])
    df = pd.DataFrame({"t": t, "phase": tr["phase"], "kw": p})
    df = df[(df.phase == "control") & (df.t.dt.dayofweek < 5)]
    df["day"] = df.t.dt.date; df["slot"] = df.t.dt.hour * 12 + df.t.dt.minute // 5
    piv = df.pivot_table(index="day", columns="slot", values="kw")
    return piv.dropna()


def profiles(cfg, pol):
    out = []
    for rp in REPLAYS:
        run = R / "v4" / cfg / rp / pol
        if (run / "eplusmtr.csv").exists():
            out.append(daily_profiles(run))
    return pd.concat(out) if out else None


# ---------------------------------------------------------------- P1 power profile
fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), sharey=False)
sets = [("MEL_AS", "Melbourne, setpoints + ventilation", "MEL_SP"),
        ("DEL_AS", "New Delhi, setpoints + ventilation", "DEL_SP")]
lines = [("native", "Native (setpoints only)", "#7f7f7f", "--", "SP"),
         ("native", "Native + ventilation", "#2b2b2b", "-", "AS"),
         ("recovery_budget_w6", "Fixed-margin MPC", "#d98c1f", "-", "AS"),
         ("scenario_w6", "Scenario MPC", "#6a51a3", "-", "AS"),
         ("graded_w6", "FGRC (proposed)", "#1f5fa8", "-", "AS")]
for ax, (cfg, title, spcfg) in zip(axs, sets):
    for pol, lab, col, ls, which in lines:
        c = spcfg if which == "SP" else cfg
        if c == "MEL_SP":  # setpoint-only Melbourne runs live in results/v3
            dfs = [daily_profiles(R / "v3" / rp / pol) for rp in REPLAYS if (R / "v3" / rp / pol / "eplusmtr.csv").exists()]
            P = pd.concat(dfs) if dfs else None
        else:
            P = profiles(c, pol)
        if P is None:
            continue
        hrs = np.array(P.columns) / 12.0
        mean = P.mean().to_numpy()
        ax.plot(hrs, mean, color=col, ls=ls, lw=1.6, label=f"{lab}")
        if pol == "graded_w6":
            lo, hi = P.quantile(0.1).to_numpy(), P.quantile(0.9).to_numpy()
            ax.fill_between(hrs, lo, hi, color=col, alpha=0.13, lw=0)
    ax.axvspan(14, 18, color="#f2d7b6", alpha=0.45, lw=0, zorder=0)
    ax.text(16, ax.get_ylim()[1] * 0.97, "DR event", ha="center", va="top", fontsize=9, color="#8a5a12")
    ax.set_xlim(5, 21); ax.set_xticks(range(6, 22, 2)); ax.set_xlabel("Hour of day")
    ax.set_title(title, fontsize=10.5, loc="left", fontweight="bold")
axs[0].set_ylabel("HVAC electric power (kW)")
axs[1].legend(loc="upper left", fontsize=8, frameon=False)
fig.text(0.01, 0.005, "Mean over 54 event days (6 replays); shaded band: 10th–90th percentile of FGRC across days.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / "p1_power_profile.png", dpi=220); plt.close(fig)

# ---------------------------------------------------------------- P2 five-zone temperatures
run = R / "v4" / "DEL_AS" / "FEB_A" / "graded_w6"
tr = pd.read_csv(run / "control_trace.csv"); tr["t"] = pd.to_datetime(tr.local_time)
tr = tr[(tr.phase == "control") & (tr.t.dt.dayofweek < 5)]
day = sorted(tr.t.dt.date.unique())[3]
d = tr[tr.t.dt.date == day]
h = d.t.dt.hour + d.t.dt.minute / 60
fig, axs = plt.subplots(5, 1, figsize=(11, 6.2), sharex=True)
for i, ax in enumerate(axs, start=1):
    occ = d[f"presence_{i}"].to_numpy() > 0
    ax.fill_between(h, 21.0, 21.6, where=occ, color="#1f5fa8", step="post", lw=0, label="Occupied")
    ax.axhspan(22, 25, color="#e9f3e2", lw=0, zorder=0)
    ax.step(h, d[f"setpoint_{i}"], where="post", color="#999999", lw=1.0, label="Cooling setpoint")
    ax.plot(h, d[f"temperature_after_{i}"], color="#1f2f4a", lw=1.5, label="Zone air temperature")
    ax.set_ylim(21.0, 30); ax.set_yticks([22, 25, 28]); ax.set_ylabel(f"Zone {i}\n(°C)", fontsize=9)
    for xv in (14, 18):
        ax.axvline(xv, color="#c26a00", ls="--", lw=0.9)
axs[0].legend(loc="upper left", ncol=3, fontsize=8, frameon=False)
axs[-1].set_xlim(6, 20); axs[-1].set_xticks(range(6, 21, 2)); axs[-1].set_xlabel("Hour of day")
fig.suptitle(f"FGRC, New Delhi with ventilation control, replay FEB A, {pd.Timestamp(day):%d %B} (simulated); "
             "green band = comfort band 22–25 °C; dashed lines = DR event; blue strip = zone occupied", fontsize=9.5, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(OUT / "p2_zone_temps.png", dpi=220); plt.close(fig)

# ---------------------------------------------------------------- P3 forecaster accuracy
fc = pd.read_csv(R / "forecast_v1" / "forecast_comparison.csv", dtype={"study": str})
fc = fc[fc.study == "07"]
d = np.load(R / "forecast_v1" / "07" / "development_predictions.npz")
p, y = d["p"], d["y"]
hz = [3, 6, 12, 24, 36]
f1, mae = [], []
for k in hz:
    pk, yk = p[:, k - 1], y[:, k - 1]
    pred = pk >= 0.5
    tp = np.sum(pred & (yk > 0.5)); fp = np.sum(pred & (yk <= 0.5)); fn = np.sum(~pred & (yk > 0.5))
    f1.append(2 * tp / (2 * tp + fp + fn)); mae.append(np.mean(np.abs(pk - yk)))
fig, axs = plt.subplots(1, 2, figsize=(11, 3.7))
names = {"neural_ensemble": ("Neural ensemble (used)", "#1f5fa8", "o"), "logistic": ("Logistic regression", "#d98c1f", "s"),
         "persistence": ("Persistence", "#7f7f7f", "^"), "calendar": ("Calendar profile", "#2b2b2b", "x")}
for m, (lab, col, mk) in names.items():
    s = fc[fc.method == m].sort_values("horizon_minutes")
    axs[0].plot(s.horizon_minutes, s.brier, marker=mk, color=col, lw=1.5, label=lab)
axs[0].set_xlabel("Forecast horizon (min)"); axs[0].set_ylabel("Brier score (lower is better)")
axs[0].set_xticks([15, 30, 60, 120, 180]); axs[0].legend(fontsize=8, frameon=False)
axs[0].set_title("(a) Presence forecast error vs. baselines", loc="left", fontsize=10, fontweight="bold")
x = np.array([15, 30, 60, 120, 180])
axs[1].plot(x, f1, marker="o", color="#1f5fa8", lw=1.6, label="F1 score (threshold 0.5)")
axs[1].plot(x, mae, marker="s", color="#d98c1f", lw=1.6, label="MAE of presence probability")
for xi, a, b in zip(x, f1, mae):
    axs[1].annotate(f"{a:.2f}", (xi, a), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
    axs[1].annotate(f"{b:.2f}", (xi, b), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8)
axs[1].set_ylim(0, 1.05); axs[1].set_xticks([15, 30, 60, 120, 180]); axs[1].set_xlabel("Forecast horizon (min)")
axs[1].legend(fontsize=8, frameon=False, loc="center right")
axs[1].set_title("(b) Neural ensemble: F1 and MAE", loc="left", fontsize=10, fontweight="bold")
fig.text(0.01, 0.005, f"Development split of the measured occupancy study, {len(p):,} forecast origins, 5 rooms.",
         fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(OUT / "p3_forecaster.png", dpi=220); plt.close(fig)
json.dump({"horizon_min": x.tolist(), "f1": [float(v) for v in f1], "mae": [float(v) for v in mae]},
          open(OUT / "p3_forecaster.json", "w"), indent=1)

# ---------------------------------------------------------------- P4 thermal predictor fit
rows = []
for cfg, lab in [("MEL", "Melbourne L0"), ("MEL_AS", "Melbourne L0+L1"), ("DEL_SP", "New Delhi L0"),
                 ("DEL_AS", "New Delhi L0+L1")]:
    f = R / "v4" / f"thermal_{cfg}" / "model.json"
    if cfg == "MEL":
        rows.append((lab, [0.051, 0.079, 0.071, 0.073, 0.045], 1.379))   # Table 5 of the manuscript
        continue
    v = json.load(open(f))["validation"]
    rows.append((lab, v["one_step_rmse_K"], v["three_hour_rollout_p95_worst_zone_error_K"]))
fig, axs = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [2.2, 1]})
w = 0.19
cols = ["#9ecae1", "#4292c6", "#fdae6b", "#d94801"]
for k, (lab, rm, _) in enumerate(rows):
    axs[0].bar(np.arange(5) + (k - 1.5) * w, rm, w, color=cols[k], label=lab, edgecolor="white")
axs[0].axhline(0.35, color="#b00020", ls="--", lw=1.2); axs[0].text(4.45, 0.36, "pre-set gate 0.35 K", ha="right",
                                                                      fontsize=8, color="#b00020")
axs[0].set_xticks(range(5)); axs[0].set_xticklabels([f"Zone {i}" for i in range(1, 6)])
axs[0].set_ylabel("One-step RMSE (K)"); axs[0].set_ylim(0, 0.4); axs[0].legend(fontsize=8, frameon=False, ncol=2)
axs[0].set_title("(a) Hold-out one-step error vs. EnergyPlus", loc="left", fontsize=10, fontweight="bold")
axs[1].bar(range(4), [r[2] for r in rows], color=cols, edgecolor="white")
axs[1].axhline(1.5, color="#b00020", ls="--", lw=1.2); axs[1].text(3.4, 1.53, "gate 1.5 K", ha="right", fontsize=8,
                                                                   color="#b00020")
for i, r in enumerate(rows):
    axs[1].text(i, r[2] + 0.03, f"{r[2]:.2f}", ha="center", fontsize=8)
axs[1].set_xticks(range(4)); axs[1].set_xticklabels(["MEL\nL0", "MEL\nL0+L1", "DEL\nL0", "DEL\nL0+L1"], fontsize=8)
axs[1].set_ylabel("p95 worst-zone error (K)"); axs[1].set_ylim(0, 1.75)
axs[1].set_title("(b) Three-hour rollout", loc="left", fontsize=10, fontweight="bold")
fig.tight_layout(); fig.savefig(OUT / "p4_thermal_fit.png", dpi=220); plt.close(fig)
print("done")

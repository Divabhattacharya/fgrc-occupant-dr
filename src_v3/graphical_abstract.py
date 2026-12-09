"""Graphical abstract for the FGRC manuscript (Applied Energy).
Usage: python graphical_abstract.py <outdir>   -> graphical_abstract.{pdf,png,tif}"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, Ellipse, FancyArrowPatch
from matplotlib import font_manager

out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
names = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"

W, H = 13.33, 6.3
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
K = "#111111"; G = "#e9e9e9"; G2 = "#d4d4d4"; RED = "#c0392b"; BLUE = "#1f4e79"


def rbox(x, y, w, h, fc="white", ec=K, lw=1.3, r=0.12, ls="-", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, ls=ls, zorder=z)
    ax.add_patch(p); return p


def sbox(x, y, w, h, fc=G, ec=K, lw=1.2, z=3):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z))


def t(x, y, s, size=10, w="normal", ha="center", va="center", c=K, z=6, **kw):
    ax.text(x, y, s, fontsize=size, fontweight=w, ha=ha, va=va, color=c, zorder=z, **kw)


def arr(x1, y1, x2, y2, lw=1.8, c=K, z=5, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14, lw=lw, color=c,
                                 zorder=z, linestyle=ls, shrinkA=0, shrinkB=0))


def bullets(x, y, items, size=8.6, dy=0.22, c=K):
    for k, s in enumerate(items):
        if s.startswith("  "):       # continuation line: indent, no bullet
            t(x + 0.13, y - k * dy, s.strip(), size=size, ha="left", c=c)
        else:
            t(x, y - k * dy, "• " + s, size=size, ha="left", c=c)


# ---------------------------------------------------------------- frame + title
ax.add_patch(Rectangle((0.05, 0.05), W - 0.1, H - 0.1, fc="white", ec=K, lw=1.6, zorder=1))
t(0.25, H - 0.32, "FGRC: Feasibility-graded model predictive control for comfort-protected cooling demand "
  "response in temperate and hot climates", size=12.5, w="bold", ha="left")

top = H - 0.62          # top of the diagram band
bot = 2.55              # bottom of the diagram band
mid = (top + bot) / 2

# ---------------------------------------------------------------- 1. real-world inputs
t(1.05, top - 0.12, "Real-world\ninputs", size=10.5, w="bold")
# mini occupancy trace
ox, oy, ow, oh = 0.3, mid + 0.05, 1.5, 0.95
ax.add_patch(Rectangle((ox, oy), ow, oh, fc="white", ec=K, lw=1.0, zorder=3))
xs = [0, .12, .12, .3, .3, .42, .42, .55, .55, .78, .78, .9, .9, 1]
ys = [0, 0, .7, .7, .35, .35, .9, .9, .5, .5, .8, .8, 0, 0]
ax.plot([ox + 0.08 + v * (ow - 0.16) for v in xs], [oy + 0.1 + v * (oh - 0.25) for v in ys], color=BLUE, lw=1.4,
        zorder=4)
t(ox + ow / 2, oy - 0.16, "Measured room occupancy", size=8)
# climates
cy = mid - 0.95
for k, (city, temp) in enumerate([("Melbourne", "temperate"), ("New Delhi", "hot, 40–42 °C")]):
    yy = cy - k * 0.5
    ax.add_patch(Ellipse((0.47, yy), 0.24, 0.24, fc="#f2c14e" if k else "#9cc3e6", ec=K, lw=0.9, zorder=4))
    t(0.68, yy + 0.06, city, size=8.6, w="bold", ha="left")
    t(0.68, yy - 0.12, temp, size=7.6, ha="left", c="#444444")
arr(1.9, mid, 2.25, mid)

# ---------------------------------------------------------------- 2. database cylinder
t(3.15, top - 0.12, "Database", size=10.5, w="bold")
cx0, cw = 2.3, 1.75
cyl_top, cyl_bot = mid + 0.95, mid - 1.05
ax.add_patch(Rectangle((cx0, cyl_bot), cw, cyl_top - cyl_bot, fc=G, ec="none", zorder=2))
ax.plot([cx0, cx0], [cyl_bot, cyl_top], color=K, lw=1.3, zorder=3)
ax.plot([cx0 + cw, cx0 + cw], [cyl_bot, cyl_top], color=K, lw=1.3, zorder=3)
ax.add_patch(Ellipse((cx0 + cw / 2, cyl_bot), cw, 0.32, fc=G, ec=K, lw=1.3, zorder=2.5))
ax.add_patch(Ellipse((cx0 + cw / 2, cyl_top), cw, 0.32, fc="white", ec=K, lw=1.3, zorder=3))
bullets(cx0 + 0.12, mid + 0.52, ["Occupancy (6 replays)", "Typical-year weather", "Building geometry",
                                 "DR events 14–18 h", "Time-of-use tariff", "Comfort band 22–25 °C"],
        size=8.2, dy=0.27)
arr(4.1, mid, 4.45, mid)

# ---------------------------------------------------------------- 3. virtual building (dashed)
vx0, vx1 = 4.5, 9.45
rbox(vx0, bot + 0.05, vx1 - vx0, top - bot - 0.05, ec=K, lw=1.6, ls=(0, (5, 3)), r=0.18, z=1.5)
t((vx0 + vx1) / 2, top - 0.12, "Virtual building (EnergyPlus 26.2, 5-min step)", size=10.5, w="bold")
# red dashed: environment + controller
ex0, ex1 = 4.62, 7.58
rbox(ex0, bot + 0.2, ex1 - ex0, top - bot - 0.55, ec=RED, lw=1.5, ls=(0, (4, 3)), r=0.15, z=1.8)
t(5.35, top - 0.48, "Environment", size=9.5, w="bold")
t(6.8, top - 0.48, "FGRC supervisor", size=9.5, w="bold")
# 5-zone plan icon
px, py, pw, ph = 4.85, mid - 0.05, 1.0, 0.8
ax.add_patch(Rectangle((px, py), pw, ph, fc="#cfe2f3", ec=K, lw=1.0, zorder=3))
ax.add_patch(Rectangle((px + 0.25, py + 0.22), pw - 0.5, ph - 0.44, fc="#fbe5d6", ec=K, lw=0.8, zorder=4))
for (a, b) in [((px, py), (px + 0.25, py + 0.22)), ((px + pw, py), (px + pw - 0.25, py + 0.22)),
               ((px, py + ph), (px + 0.25, py + ph - 0.22)), ((px + pw, py + ph), (px + pw - 0.25, py + ph - 0.22))]:
    ax.plot([a[0], b[0]], [a[1], b[1]], color=K, lw=0.8, zorder=4)
t(px + pw / 2, py - 0.18, "5-zone VAV office", size=8)
t(px + pw / 2, py - 0.38, "463.6 m²", size=7.6, c="#444444")
bullets(4.74, py - 0.62, ["L0: zone setpoints", "L1: occupancy-based", "  outdoor air (DCV)"], size=7.8, dy=0.21)
# ladder
lx, lw_ = 6.12, 1.36
tiers = [("Tier 0  full margin", "#3b3b3b", "white"), ("Tier 1  half margin", "#6e6e6e", "white"),
         ("Tier 2  no margin", "#bdbdbd", K), ("Tier 3  soft optimum", "white", K)]
ly = top - 0.95
for k, (lab, fc, tc) in enumerate(tiers):
    yy = ly - k * 0.5
    sbox(lx, yy, lw_, 0.3, fc=fc, lw=1.0)
    t(lx + lw_ / 2, yy + 0.15, lab, size=7.6, c=tc, w="bold")
    if k < 3:
        arr(lx + lw_ / 2, yy, lx + lw_ / 2, yy - 0.19, lw=1.1)
        t(lx + lw_ / 2 + 0.08, yy - 0.1, "if empty", size=6.8, ha="left", c=RED, style="italic")
t(lx + lw_ / 2, ly - 1.75, "Optimize within the strictest\nnon-empty tier: never\nwithout a command",
  size=7.5, c="#333333", style="italic")
# setpoint arrow env <-> controller
arr(6.08, mid + 0.75, 5.9, mid + 0.55, lw=1.2)
arr(5.9, mid + 0.05, 6.08, mid - 0.15, lw=1.2, c=BLUE)
t(5.97, mid + 0.33, "u", size=8, w="bold")
# preprocessing
ppx, ppw = 7.72, 1.6
rbox(ppx, mid - 0.95, ppw, 2.0, fc="white", lw=1.3, r=0.1)
t(ppx + ppw / 2, mid + 0.85, "Preprocessing", size=9.5, w="bold")
bullets(ppx + 0.08, mid + 0.55, ["Commissioning run", "Thermal ensemble", "  (5 ridge models)",
                                 "Occupancy scenarios", "  (32 + 5 stress)", "Error envelope",
                                 "Budget B = 0.25 K h"], size=7.8, dy=0.21)
arr(ppx, mid + 0.05, ex1 + 0.02, mid + 0.05, lw=1.3)
arr(vx1, mid + 0.55, 9.75, mid + 0.55)

# ---------------------------------------------------------------- 4. experiments -> KPIs -> outcome
rbox(9.8, mid + 0.15, 1.5, 0.95, fc=G, r=0.08)
t(10.55, mid + 0.75, "Experiment\nsimulations", size=9.2, w="bold")
t(10.55, mid + 0.33, "264 runs · 9 controllers", size=7.4)
arr(10.55, mid + 0.15, 10.55, mid - 0.3)
rbox(9.8, mid - 1.25, 1.5, 0.95, fc=G, r=0.08)
t(10.55, mid - 0.55, "Evaluation\nKPIs", size=9.2, w="bold")
t(10.55, mid - 1.02, "energy · exposure\n· grid flexibility", size=7.2)
arr(11.3, mid - 0.78, 11.55, mid - 0.2)
rbox(11.6, mid - 0.95, 1.5, 1.9, fc="white", lw=1.6, r=0.1)
t(12.35, mid + 0.35, "Firm,\ncomfort-\nprotected\ndemand\nreduction", size=9.6, w="bold", linespacing=1.15)
t(12.35, mid - 0.65, "29.0 % HVAC saving\n5.0 W m⁻² in events", size=7.2, c="#333333")
# dashed feedback from KPIs to preprocessing (tuning loop) omitted: no tuning on test periods

# ---------------------------------------------------------------- bottom: summary + highlights
sy, sh = 0.22, 2.1
rbox(0.25, sy, 5.55, sh, lw=1.4, r=0.15)
t(3.02, sy + sh - 0.25, "Summary", size=11, w="bold")
summ = ["Fixed comfort margins compound on accumulated discomfort and",
        "   leave MPC without an admissible command (54.5–85.7 % of decisions).",
        "FGRC applies nested, progressively looser comfort tests, so the",
        "   optimizer stays in control at every decision.",
        "Evaluated with measured occupancy in Melbourne and New Delhi,",
        "   with setpoint (L0) and ventilation (L1) control."]
for k, s in enumerate(summ):
    t(0.42, sy + sh - 0.6 - k * 0.235, ("• " if not s.startswith("   ") else "  ") + s.strip(),
      size=8.6, ha="left")
rbox(6.0, sy, 7.08, sh, lw=1.4, r=0.15)
t(9.54, sy + sh - 0.25, "Highlights", size=11, w="bold")
hl = ["Ventilation reset + FGRC cut HVAC electricity by 29.0 % in New Delhi (31.2 % in events).",
      "Demand reduction delivered on 100 % of event days, without post-event rebound.",
      "Beat both margin-based controllers on energy in every setting (p < 0.001).",
      "Savings-first MPCs saved 30–31 % but caused 2–4× more serious discomfort.",
      "Comfort protection fails when the model meets heat beyond its calibration."]
for k, s in enumerate(hl):
    t(6.17, sy + sh - 0.6 - k * 0.27, "• " + s, size=8.6, ha="left")

out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "graphical_abstract.pdf")
fig.savefig(out / "graphical_abstract.png", dpi=300)
fig.savefig(out / "graphical_abstract.tif", dpi=300, pil_kwargs={"compression": "tiff_lzw"})
print("saved", out)

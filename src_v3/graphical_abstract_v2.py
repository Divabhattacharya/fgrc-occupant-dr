"""Graphical abstract (journal style) for the FGRC manuscript.
Usage: python graphical_abstract_v2.py <outdir> -> graphical_abstract.{pdf,png,tif}"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, Rectangle, Polygon, Ellipse, FancyArrowPatch, Circle, Arc)

out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
plt.rcParams["font.family"] = "DejaVu Sans"
W, H = 12.0, 4.6
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0.4, 5.0); ax.axis("off")
OR = "#e07b1a"; DK = "#4d4d4d"; K = "#1a1a1a"; GR = "#7f7f7f"; LG = "#f2f2f2"


def t(x, y, s, size=8, c=K, w="normal", ha="center", va="center", **kw):
    ax.text(x, y, s, fontsize=size, color=c, fontweight=w, ha=ha, va=va, zorder=10, **kw)


def arr(p1, p2, c=K, lw=1.3, rad=0.0, ms=11, ls="-", z=5):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=c, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0, zorder=z))


def poly_arrow(pts, c=K, lw=1.3):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1], ys[:-1], color=c, lw=lw, zorder=5, solid_capstyle="butt")
    arr(pts[-2], pts[-1], c=c, lw=lw)


def fat_arrow(x0, y, x1, label=None, sub=None, h=0.26):
    """open block arrow like the example (white fill, dark outline)."""
    hl = 0.18
    pts = [(x0, y - h / 2), (x1 - hl, y - h / 2), (x1 - hl, y - h / 2 - 0.08), (x1, y),
           (x1 - hl, y + h / 2 + 0.08), (x1 - hl, y + h / 2), (x0, y + h / 2)]
    ax.add_patch(Polygon(pts, closed=True, fc="white", ec=K, lw=1.1, zorder=4))
    if label:
        t((x0 + x1 - hl) / 2, y, label, size=7.2)
    if sub:
        t((x0 + x1) / 2, y - 0.36, sub, size=7.0, c="#333333")


def rbox(x, y, w, h, fc="white", ec=K, lw=1.1, r=0.06, ls="-", z=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw,
                                ls=ls, zorder=z))


def cylinder_h(x, y, w, h, text, fc=DK, ec=OR):
    """horizontal dark cylinder with orange edge (as in the example)."""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec="none", zorder=3))
    ax.plot([x, x + w], [y, y], color=ec, lw=1.6, zorder=4)
    ax.plot([x, x + w], [y + h, y + h], color=ec, lw=1.6, zorder=4)
    ax.add_patch(Ellipse((x, y + h / 2), 0.16, h, fc=fc, ec=ec, lw=1.6, zorder=4))
    ax.add_patch(Ellipse((x + w, y + h / 2), 0.16, h, fc=fc, ec=ec, lw=1.6, zorder=4))
    t(x + w / 2, y + h / 2, text, size=7.2, c="white", w="bold")


def database(x, y, w=0.55, h=0.6):
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec="none", zorder=3))
    ax.plot([x - w / 2] * 2, [y - h / 2, y + h / 2], color=K, lw=1.1, zorder=4)
    ax.plot([x + w / 2] * 2, [y - h / 2, y + h / 2], color=K, lw=1.1, zorder=4)
    for yy in (y - h / 2, y - h / 6, y + h / 6):
        ax.add_patch(Arc((x, yy), w, 0.18, theta1=180, theta2=360, color=K, lw=1.1, zorder=4))
    ax.add_patch(Ellipse((x, y + h / 2), w, 0.18, fc="white", ec=K, lw=1.1, zorder=4))


def sun(x, y, r=0.17):
    ax.add_patch(Circle((x, y), r, fc="#f6c344", ec=K, lw=1.0, zorder=4))
    for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
        ax.plot([x + 1.35 * r * np.cos(a), x + 1.8 * r * np.cos(a)], [y + 1.35 * r * np.sin(a), y + 1.8 * r * np.sin(a)],
                color=K, lw=1.0, zorder=4)


def house(x, y, s=1.0):
    w, h = 0.9 * s, 0.55 * s
    ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc="white", ec=K, lw=1.3, zorder=4))
    ax.add_patch(Polygon([(x - w / 2 - 0.1, y + h / 2), (x, y + h / 2 + 0.42 * s), (x + w / 2 + 0.1, y + h / 2)],
                         closed=True, fc="white", ec=K, lw=1.3, zorder=4))
    for i in range(3):   # windows = 5-zone hint
        ax.add_patch(Rectangle((x - w / 2 + 0.1 + i * 0.27 * s, y - 0.02), 0.16 * s, 0.14 * s, fc=DK, ec="none",
                               zorder=5))
    ax.add_patch(Rectangle((x - 0.07, y - h / 2), 0.14, 0.2, fc=DK, ec="none", zorder=5))


def person(x, y, s=0.12):
    ax.add_patch(Circle((x, y + 1.3 * s), 0.55 * s, fc="white", ec=K, lw=1.0, zorder=5))
    ax.add_patch(Arc((x, y - 0.2 * s), 1.6 * s, 1.8 * s, theta1=0, theta2=180, color=K, lw=1.0, zorder=5))


def tower(x, y, s=1.0):
    pts = [(x - 0.22 * s, y - 0.35 * s), (x, y + 0.4 * s), (x + 0.22 * s, y - 0.35 * s)]
    ax.plot(*zip(*pts), color=K, lw=1.2, zorder=4)
    ax.plot([x - 0.2 * s, x + 0.2 * s], [y + 0.18 * s, y + 0.18 * s], color=K, lw=1.2, zorder=4)
    ax.plot([x - 0.13 * s, x + 0.13 * s], [y - 0.05 * s, y - 0.05 * s], color=K, lw=1.0, zorder=4)
    ax.plot([x - 0.12 * s, x + 0.08 * s], [y - 0.05 * s, y + 0.18 * s], color=K, lw=0.8, zorder=4)
    ax.plot([x + 0.12 * s, x - 0.08 * s], [y - 0.05 * s, y + 0.18 * s], color=K, lw=0.8, zorder=4)


def brace(x0, x1, y, label):
    ax.plot([x0, x0], [y - 0.15, y], color=OR, lw=1.1, ls=(0, (3, 2)), zorder=2)
    ax.plot([x1, x1], [y - 0.15, y], color=OR, lw=1.1, ls=(0, (3, 2)), zorder=2)
    xm = (x0 + x1) / 2
    ax.plot([x0, xm - 0.1, xm, xm + 0.1, x1], [y, y, y + 0.1, y, y], color=OR, lw=1.3, zorder=2)
    t(xm, y + 0.28, label, size=9, c=OR, w="bold")


# --------------------------------------------------------------- braces
brace(0.25, 4.35, 4.45, "Offline identification")
brace(4.45, 11.75, 4.45, "Online demand-response operation")

# --------------------------------------------------------------- offline (left)
database(0.75, 3.35)
t(0.75, 2.72, "Measured occupancy\n(ASHRAE OB database)", size=6.8)
sun(0.75, 1.85)
t(0.75, 1.4, "Typical-year weather\nMelbourne · New Delhi", size=6.8)
# commissioning box (orange outline like the example)
rbox(1.75, 2.55, 1.45, 1.05, ec=OR, lw=1.5)
t(2.475, 3.32, "Commissioning run", size=7.2, w="bold")
t(2.475, 2.92, "2 weeks of native\noperation per climate", size=6.6)
arr((1.1, 3.35), (1.75, 3.15))
arr((1.1, 1.95), (1.75, 2.75))
t(1.36, 2.42, "Calibration", size=6.4, rotation=58, c="#333333")
# identified model
cylinder_h(1.85, 1.17, 1.3, 0.68, "Thermal\nensemble +\nscenarios")
arr((2.475, 2.55), (2.475, 1.85))
t(2.6, 2.2, "Identification", size=6.4, ha="left", c="#333333")
# pre-computation arrow to diamond
fat_arrow(3.35, 3.05, 4.65, "Envelope", sub=None)
t(4.0, 2.7, "error bounds,\nbudget B", size=6.5, c="#333333")
poly_arrow([(3.23, 1.5), (3.62, 1.5), (3.62, 2.25), (4.9, 2.7)], lw=1.1)

# --------------------------------------------------------------- diamond (agent)
dx, dy = 5.4, 3.05
ax.add_patch(Polygon([(dx - 0.72, dy), (dx, dy + 0.55), (dx + 0.72, dy), (dx, dy - 0.55)], closed=True,
                     fc=DK, ec=OR, lw=2.2, zorder=6))
t(dx, dy + 0.08, "FGRC", size=10, c="white", w="bold")
t(dx, dy - 0.2, "supervisor", size=7.5, c="white", w="bold")

# real-time data (dashed box with icons), above-right like the example
rbox(5.95, 3.75, 2.15, 0.62, ls=(0, (4, 2)), lw=1.0, r=0.08)
person(6.3, 3.98); person(6.48, 3.98)
t(6.4, 3.83, "Occupancy", size=6.2)
ax.add_patch(Rectangle((6.95, 3.93), 0.25, 0.3, fc=LG, ec=K, lw=0.9, zorder=5))
ax.add_patch(Rectangle((7.02, 4.02), 0.11, 0.12, fc=DK, ec="none", zorder=6))
t(7.08, 3.83, "BMS", size=6.2)
sun(7.7, 4.1, r=0.09)
t(7.7, 3.83, "Forecast", size=6.2)
poly_arrow([(5.95, 4.06), (5.4, 4.06), (5.4, 3.62)], lw=1.2)
t(5.3, 3.8, "Real-time\ndata", size=6.4, c="#333333", ha="right")

# graded comfort tests (ladder) under the diamond
t(5.58, 0.9, "Graded comfort tests: optimize in the strictest non-empty tier", size=7, w="bold")
tiers = ["Tier 0\nfull margin", "Tier 1\nhalf margin", "Tier 2\nno margin", "Tier 3\nsoft optimum"]
fills = ["#262626", "#4d4d4d", "#8c8c8c", "#d9d9d9"]
tcol = ["white", "white", "white", K]
x = 3.9
for k, (lab, fc, tc) in enumerate(zip(tiers, fills, tcol)):
    rbox(x, 1.1, 0.74, 0.6, fc=fc, ec=OR if k == 0 else K, lw=1.3 if k == 0 else 0.9, r=0.05)
    t(x + 0.37, 1.4, lab, size=6.1, c=tc, w="bold")
    if k < 3:
        arr((x + 0.74, 1.4), (x + 0.88, 1.4), lw=1.0, ms=8)
    x += 0.88
t(5.58, 0.68, "if no command passes, move one tier to the right", size=6.2, c=OR, style="italic")
arr((5.4, 1.7), (5.4, 2.5), lw=1.3)
t(5.5, 2.15, "admissible\ncommands", size=6.2, ha="left", c="#333333")

# --------------------------------------------------------------- actuation -> building
fat_arrow(6.15, 3.05, 7.75, "Deployment", sub="L0: zone setpoints (15 min)\nL1: occupancy-based outdoor air")
house(8.45, 3.1)
person(8.2, 2.42, s=0.09); person(8.45, 2.42, s=0.09); person(8.7, 2.42, s=0.09)
t(8.45, 2.15, "EnergyPlus 5-zone office", size=6.8)

# feedback: measured temperature & occupancy -> exposure -> tests
cylinder_h(8.0, 1.1, 1.0, 0.6, "Exposure\nK h per stay")
arr((8.45, 2.02), (8.5, 1.72))
t(8.58, 1.88, "T, o", size=6.4, ha="left", c="#333333")
poly_arrow([(7.92, 1.4), (7.4, 1.4)], lw=1.2)
t(7.66, 1.22, "budget left", size=6.2, c="#333333")
# continuous loop (curved, like the example)
arr((9.05, 3.35), (9.2, 1.45), rad=-0.45, lw=1.6, c=K)
t(9.42, 2.4, "Every 5 min", size=6.4, rotation=90, c="#333333")

# --------------------------------------------------------------- grid side
fat_arrow(9.45, 3.05, 10.45, "DR event", sub=None)
t(9.95, 2.7, "14:00–18:00", size=6.4, c="#333333")
tower(11.05, 3.15, s=1.1)
t(11.05, 2.5, "Electricity grid", size=6.8)
rbox(9.85, 0.55, 1.95, 1.55, fc=LG, ec=OR, lw=1.5, r=0.08)
t(10.83, 1.88, "Outcome (264 runs)", size=7.2, w="bold")
for k, s in enumerate(["29.0 % HVAC saving, New Delhi", "31.2 % during DR events", "5.0 W m⁻² firm reduction",
                       "on 100 % of event days", "no post-event rebound"]):
    t(9.97, 1.6 - k * 0.2, "• " + s, size=6.2, ha="left")
arr((11.05, 2.38), (11.05, 2.12), lw=1.1)

out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "graphical_abstract.pdf")
fig.savefig(out / "graphical_abstract.png", dpi=300)
fig.savefig(out / "graphical_abstract.tif", dpi=300, pil_kwargs={"compression": "tiff_lzw"})
print("saved", out)

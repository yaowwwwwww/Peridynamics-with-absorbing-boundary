from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

from plot_style import PALETTE, apply_paper_style


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "output" / "sci_manuscript" / "figures"
apply_paper_style()

fig, ax = plt.subplots(figsize=(12.0, 6.6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 6.6)
ax.axis("off")


def arrow(x1, y1, x2, y2, color="#555555", lw=1.5, ms=14, rad=0.0):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=ms,
            linewidth=lw,
            color=color,
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=2,
            shrinkB=2,
        )
    )


def panel(x, y, w, h, title, color, label):
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.035,rounding_size=0.08",
        facecolor="white",
        edgecolor=color,
        linewidth=1.3,
    )
    ax.add_patch(p)
    ax.add_patch(Rectangle((x, y + h - 0.42), w, 0.42, facecolor=color, edgecolor=color))
    ax.text(x + 0.12, y + h - 0.21, label, color="white", weight="bold", fontsize=10, va="center")
    ax.text(x + w / 2, y + h - 0.21, title, color="white", weight="bold", fontsize=10, ha="center", va="center")


def slope_icon(x, y, scale=1.0, joints=None, face_color="#eeeeee"):
    pts = np.array(
        [
            [0.0, 0.0],
            [2.0, 0.0],
            [2.0, 0.45],
            [1.35, 0.45],
            [1.03, 1.45],
            [0.0, 1.45],
        ]
    )
    pts[:, 0] = x + scale * pts[:, 0]
    pts[:, 1] = y + scale * pts[:, 1]
    ax.add_patch(Polygon(pts, closed=True, facecolor=face_color, edgecolor="#444444", linewidth=0.9))
    ax.plot([x + 1.03 * scale, x + 1.35 * scale], [y + 1.45 * scale, y + 0.45 * scale], color="#333333", lw=1.0)
    if joints:
        for (x1, y1, x2, y2, c) in joints:
            ax.plot(
                [x + x1 * scale, x + x2 * scale],
                [y + y1 * scale, y + y2 * scale],
                color=c,
                lw=2.0,
                solid_capstyle="round",
            )


def sine_record(x, y, w, h, color):
    t = np.linspace(0, 1, 220)
    env = np.exp(-((t - 0.45) / 0.24) ** 2)
    sig = np.sin(2 * np.pi * 9.5 * t) * env
    ax.plot(x + w * t, y + h * (0.5 + 0.42 * sig), color=color, lw=1.25)
    ax.plot([x, x + w], [y + 0.5 * h, y + 0.5 * h], color="#bbbbbb", lw=0.7)


def small_heatmap(x, y, w, h):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#fff7bc", edgecolor="none"))
    ax.add_patch(Ellipse((x + 0.70 * w, y + 0.68 * h), 0.46 * w, 0.48 * h, color="#d7301f", alpha=0.80))
    ax.add_patch(Ellipse((x + 0.52 * w, y + 0.48 * h), 0.55 * w, 0.40 * h, color="#fc8d59", alpha=0.75))
    ax.add_patch(Ellipse((x + 0.35 * w, y + 0.28 * h), 0.50 * w, 0.30 * h, color="#fed976", alpha=0.80))
    ax.add_patch(Rectangle((x, y), w, h, fill=False, ec="#444444", lw=0.8))


# Main panels
panel(0.35, 3.75, 2.55, 2.45, "Seismic input", PALETTE["blue"], "1")
panel(3.25, 3.75, 2.55, 2.45, "PD slope model", PALETTE["purple"], "2")
panel(6.15, 3.75, 2.55, 2.45, "Joint architecture", PALETTE["orange"], "3")
panel(9.05, 3.75, 2.55, 2.45, "Dynamic response", PALETTE["green"], "4")

panel(3.25, 0.45, 5.45, 2.45, "Mechanistic interpretation", "#555555", "5")

# Panel 1: ground motions and spectra
sine_record(0.65, 5.05, 1.95, 0.70, PALETTE["blue"])
for i, c in enumerate([PALETTE["blue"], PALETTE["orange"], PALETTE["green"]]):
    ax.plot([0.72, 2.48], [4.40 - 0.17 * i, 4.40 - 0.17 * i], color=c, lw=1.4)
ax.text(1.62, 4.12, "recorded motions +\nfrequency-controlled pulses", ha="center", va="top", fontsize=8.4)

# Panel 2: model, absorbing boundaries, monitors
slope_icon(3.60, 4.20, 0.95, joints=[(0.80, 0.24, 1.20, 1.05, PALETTE["orange"])])
ax.plot([3.60, 5.50], [4.20, 4.20], color=PALETTE["blue"], lw=2.0)
ax.plot([5.50, 5.50], [4.20, 4.62], color=PALETTE["blue"], lw=2.0)
for px, py in [(4.62, 5.35), (4.74, 4.96), (4.86, 4.57)]:
    ax.scatter(px, py, s=16, color=PALETTE["red"], edgecolor="white", lw=0.4, zorder=4)
ax.text(4.52, 4.02, "absorbing boundary\nand monitoring paths", ha="center", va="top", fontsize=8.4)

# Panel 3: architecture variants
joint_cases = [
    [(0.55, 0.20, 0.90, 0.95, PALETTE["orange"]), (1.15, 0.20, 1.42, 0.82, PALETTE["orange"])],
    [(0.62, 0.23, 1.04, 1.10, PALETTE["orange"]), (0.96, 0.18, 1.32, 0.92, PALETTE["orange"])],
    [(0.60, 0.18, 1.18, 0.78, PALETTE["orange"]), (0.86, 0.18, 1.44, 0.78, PALETTE["orange"])],
]
for k, joints in enumerate(joint_cases):
    slope_icon(6.35 + 0.70 * k, 4.85, 0.36, joints=joints, face_color="#f3f3f3")
ax.text(7.42, 4.47, "bridge length, overlap,\nposition and inclination", ha="center", va="top", fontsize=8.4)

# Panel 4: observables
small_heatmap(9.35, 4.92, 0.95, 0.62)
ax.plot([10.58, 11.30], [5.50, 5.05], color=PALETTE["green"], lw=1.2)
ax.plot([10.58, 11.30], [5.10, 4.88], color=PALETTE["orange"], lw=1.2)
ax.plot([10.58, 11.30], [4.75, 4.72], color=PALETTE["blue"], lw=1.2)
ax.text(10.35, 4.30, "PGA fields, monitoring paths,\ndisplacement evolution", ha="center", va="top", fontsize=8.4)

# Mechanistic interpretation panel
ax.text(
    5.98,
    2.42,
    "Architecture-controlled redistribution of wave paths and localized seismic demand",
    color="#333333",
    fontsize=8.6,
    ha="center",
    va="center",
)

slope_icon(3.65, 0.90, 0.62, joints=[(0.55, 0.18, 0.90, 1.03, PALETTE["orange"]), (1.03, 0.18, 1.34, 0.93, PALETTE["orange"])])
for yy in [1.08, 1.30, 1.52]:
    arrow(3.35, yy, 4.05, yy + 0.18, PALETTE["blue"], lw=1.0, ms=9)
arrow(5.20, 1.45, 6.40, 1.78, PALETTE["blue"], lw=1.4, ms=12, rad=0.20)
arrow(5.20, 1.20, 6.42, 1.02, PALETTE["blue"], lw=1.4, ms=12, rad=-0.16)
small_heatmap(7.03, 1.08, 1.10, 0.78)
ax.text(4.12, 0.74, "structural paths", ha="center", va="top", fontsize=8.0)
ax.text(5.80, 0.74, "redistributed motion", ha="center", va="top", fontsize=8.0)
ax.text(7.58, 0.74, "localized demand", ha="center", va="top", fontsize=8.0)

# Cross-panel arrows and feedback to interpretation
arrow(2.93, 4.98, 3.20, 4.98)
arrow(5.83, 4.98, 6.10, 4.98)
arrow(8.73, 4.98, 9.00, 4.98)
arrow(7.45, 3.72, 7.10, 2.92, "#777777", lw=1.2, ms=12)
arrow(10.25, 3.72, 8.40, 2.92, "#777777", lw=1.2, ms=12, rad=-0.08)

ax.text(
    6.0,
    6.42,
    "Research logic for identifying discontinuity-controlled seismic dynamic response",
    ha="center",
    va="top",
    fontsize=12.2,
    weight="bold",
)

OUT.mkdir(parents=True, exist_ok=True)
target = OUT / "20_dynamic_response_mechanism.png"
fig.savefig(target, dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(target)

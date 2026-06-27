from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = RESULTS / "figures"
PGA = 9.577004
apply_paper_style()


def load(case, name):
    return np.genfromtxt(RESULTS / case / name, delimiter=",", names=True)


def peak_factors(data, fields):
    return np.array([np.max(np.abs(data[field])) / PGA for field in fields])


cases = [
    ("00_homogeneous", "Homogeneous"),
    ("10_bridge_00", "0 m rock bridge"),
    ("14_bridge_12", "12 m rock bridge"),
    ("22_overlap_12", "12 m overlap"),
]
fig = plt.figure(figsize=(12.0, 6.8), constrained_layout=True)
gs = fig.add_gridspec(2, 3, width_ratios=[0.72, 1.0, 1.0])
ax_geometry = fig.add_subplot(gs[:, 0])
axes = np.array([
    [fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[0, 2])],
    [fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[1, 2])],
])

outline_x = np.array([-30.0, 30.0, 30.0, 10.0, 0.0, -30.0, -30.0])
outline_y = np.array([-25.0, -25.0, -15.0, -15.0, 25.0, 25.0, -25.0])
paths = [
    (
        np.array([9.75, 7.75, 5.75, 3.75, 1.75, -0.25]),
        np.array([-14.75, -6.75, 1.25, 9.25, 17.25, 24.75]),
        "Slope face",
        PALETTE["orange"],
        "o",
    ),
    (
        np.array([-0.25, -5.25, -10.25, -15.25, -20.25, -25.25]),
        np.full(6, 24.75),
        "Crest path",
        PALETTE["blue"],
        "s",
    ),
    (
        np.full(6, -25.25),
        np.array([-14.75, -6.75, 1.25, 9.25, 17.25, 24.75]),
        "Interior path",
        PALETTE["green"],
        "^",
    ),
]
ax_geometry.fill(outline_x, outline_y, color="#eeeeee", ec="0.25", lw=1.0)
for px, py, label, color, marker in paths:
    ax_geometry.plot(px, py, color=color, marker=marker, lw=1.5, ms=4.2, label=label)
    for idx, (xx, yy) in enumerate(zip(px, py), start=1):
        if label == "Slope face":
            xx, ha, va = xx + 1.5, "left", "center"
        elif label == "Crest path":
            yy, ha, va = yy - 2.0, "center", "top"
        else:
            xx, ha, va = xx + 1.5, "left", "center"
        ax_geometry.text(xx, yy, str(idx), color=color, fontsize=7, ha=ha, va=va)
ax_geometry.set_aspect("equal", adjustable="box")
ax_geometry.set_xlim(-33, 33)
ax_geometry.set_ylim(-28, 29)
ax_geometry.set_xlabel("x (m)")
ax_geometry.set_ylabel("y (m)")
ax_geometry.set_title("(a) Monitoring paths and sequence")
compact_legend(ax_geometry, loc="lower left")
polish_axes(ax_geometry, grid=False)

x = np.arange(1, 7)
for letter, (ax, (case, title)) in zip("bcde", zip(axes.flat, cases)):
    face = peak_factors(load(case, "monitors_face.csv"), [f"ax{i}" for i in range(1, 7)])
    crest = peak_factors(load(case, "monitors_crest.csv"), [f"ax{i}" for i in range(6, 12)])
    inside = peak_factors(load(case, "monitors_inside.csv"), [f"ax{i}" for i in range(16, 10, -1)])
    ax.plot(x, face, "o-", color=PALETTE["orange"], lw=1.5, label="Slope face")
    ax.plot(x, crest, "s-", color=PALETTE["blue"], lw=1.5, label="Crest path")
    ax.plot(x, inside, "^-", color=PALETTE["green"], lw=1.5, label="Interior path")
    ax.axhline(1.0, color="black", ls="--", lw=1.0)
    ax.set_title(f"({letter}) {title}")
    ax.set_xticks(x)
    polish_axes(ax)
    compact_legend(ax)
for ax in axes[:, 0]:
    ax.set_ylabel("PGA factor")
for ax in axes[1, :]:
    ax.set_xlabel("Monitoring sequence")
fig.savefig(OUT / "12_monitoring_path_comparison.png", dpi=240)
plt.close(fig)
print(OUT / "12_monitoring_path_comparison.png")

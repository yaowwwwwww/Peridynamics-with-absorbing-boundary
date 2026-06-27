from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import apply_paper_style, scientific_colorbar


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "22_overlap_12"
OUT = ROOT / "results" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
TIMES = [4, 8, 11, 12, 14, 20]
DEFORMATION_SCALE = 1000.0
apply_paper_style()


def load_snapshot(time_s):
    step = int(round(time_s / 1.0e-4))
    return np.genfromtxt(
        RESULTS / f"snapshot_{step:06d}.csv", delimiter=",", names=True
    )


joint_lines = np.loadtxt(ROOT / "cases" / "22_overlap_12.joints", skiprows=1)
snapshots = [load_snapshot(time_s) for time_s in TIMES]
vmax = max(float(np.nanmax(data["umag"] * 1000.0)) for data in snapshots)

fig, axes = plt.subplots(2, 3, figsize=(11.8, 7.3), constrained_layout=True)
letters = "abcdef"
for ax, letter, time_s, data in zip(axes.ravel(), letters, TIMES, snapshots):
    x_deformed = data["x"] + DEFORMATION_SCALE * data["ux"]
    y_deformed = data["y"] + DEFORMATION_SCALE * data["uy"]
    displacement_mm = data["umag"] * 1000.0
    image = ax.scatter(
        x_deformed,
        y_deformed,
        c=displacement_mm,
        s=6,
        marker="s",
        linewidths=0,
        cmap="turbo",
        vmin=0.0,
        vmax=vmax,
        rasterized=True,
    )
    for x1, y1, x2, y2 in np.atleast_2d(joint_lines):
        ax.plot([x1, x2], [y1, y2], color="white", lw=2.0, zorder=3)
        ax.plot([x1, x2], [y1, y2], color="black", lw=0.7, zorder=4)
    ax.set_aspect("equal")
    ax.set_xlim(-32, 32)
    ax.set_ylim(-27, 27)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title(
        f"({letter}) t={time_s} s; max |u|={np.nanmax(displacement_mm):.3f} mm",
    )

cbar = fig.colorbar(
    image,
    ax=axes.ravel().tolist(),
    label="Relative displacement magnitude (mm)",
    shrink=0.88,
)
scientific_colorbar(cbar)
fig.suptitle(
    f"O12 displacement evolution (deformation magnified {DEFORMATION_SCALE:.0f}x)",
)
path = OUT / "15_displacement_evolution_o12.png"
fig.savefig(path, dpi=240)
plt.close(fig)
print(path)

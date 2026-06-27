from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import apply_paper_style, scientific_colorbar


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CASES = ROOT / "cases"
OUT = RESULTS / "figures"
OUT.mkdir(parents=True, exist_ok=True)
INPUT_PGA = 9.577004
apply_paper_style()


def load_csv(path):
    return np.genfromtxt(path, delimiter=",", names=True)


def field(case):
    return load_csv(RESULTS / case / "field_peaks.csv")


def joint_segments(case):
    path = CASES / f"{case}.joints"
    lines = path.read_text().strip().splitlines()
    return np.array([[float(v) for v in line.split()] for line in lines[1:]])


def scatter_field(ax, data, values, title, vmin=None, vmax=None, cmap="viridis"):
    image = ax.scatter(
        data["x"], data["y"], c=values, s=7, marker="s", linewidths=0,
        cmap=cmap, vmin=vmin, vmax=vmax, rasterized=True
    )
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    return image


# Full-field PGA response for representative non-fracturing cases.
response_cases = [
    ("00_homogeneous", "(a) Homogeneous"),
    ("10_bridge_00", "(b) B0: zero rock bridge"),
    ("14_bridge_12", "(c) B12: 12 m rock bridge"),
    ("20_overlap_00", "(d) O0: zero overlap"),
    ("22_overlap_12", "(e) O12: 12 m overlap"),
]
fig, axes = plt.subplots(2, 3, figsize=(12.2, 7.2), constrained_layout=True)
flat_axes = axes.ravel()
for ax, (case, label) in zip(flat_axes, response_cases):
    d = field(case)
    im = scatter_field(
        ax, d, d["peak_abs_ax"] / INPUT_PGA, label,
        vmin=0.9, vmax=1.7, cmap="turbo"
    )
    for x1, y1, x2, y2 in joint_segments(case):
        ax.plot([x1, x2], [y1, y2], color="white", lw=2.2, zorder=3)
        ax.plot([x1, x2], [y1, y2], color="black", lw=0.8, zorder=4)
flat_axes[-1].axis("off")
cbar = fig.colorbar(im, ax=flat_axes.tolist(), label="Horizontal PGA factor", shrink=0.86)
scientific_colorbar(cbar)
fig.savefig(OUT / "05_full_field_pga_response.png", dpi=240)
plt.close(fig)


# Failure diagnostics: fracture-induced acceleration, displacement, and incremental damage.
failure_cases = [
    ("40_failure_single", "Single joint"),
    ("41_failure_overlap", "Overlapping joints"),
]
fig, axes = plt.subplots(2, 3, figsize=(13.5, 8.2), constrained_layout=True)
for row, (case, label) in enumerate(failure_cases):
    d = field(case)
    initial = load_csv(RESULTS / case / "snapshot_010000.csv")
    delta_damage = np.maximum(d["final_damage"] - initial["damage"], 0.0)
    im0 = scatter_field(
        axes[row, 0], d, np.log10(np.maximum(d["peak_abs_ax"] / INPUT_PGA, 1e-6)),
        f"{label}: log10 PGA factor", vmin=0.0, vmax=2.1, cmap="magma"
    )
    im1 = scatter_field(
        axes[row, 1], d, np.log10(np.maximum(d["peak_umag"], 1e-6)),
        f"{label}: log10 max |u| (m)", vmin=-3.0, vmax=0.8, cmap="viridis"
    )
    im2 = scatter_field(
        axes[row, 2], d, delta_damage,
        f"{label}: incremental damage", vmin=0.0, vmax=1.0, cmap="inferno"
    )
fig.colorbar(im0, ax=axes[:, 0], label="log10(PGA factor)", shrink=0.82)
fig.colorbar(im1, ax=axes[:, 1], label="log10(max |u| / m)", shrink=0.82)
fig.colorbar(im2, ax=axes[:, 2], label="Damage increase", shrink=0.82)
fig.savefig(OUT / "06_failure_field_diagnostics.png", dpi=240)
plt.close(fig)


# Damage threshold and newly failed directed bonds versus time.
fig, axes = plt.subplots(2, 1, figsize=(10.5, 7.0), sharex=True, constrained_layout=True)
colors = ["#1f77b4", "#d62728"]
for color, (case, label) in zip(colors, failure_cases):
    damage = load_csv(RESULTS / case / "damage_count.csv")
    bonds = load_csv(RESULTS / case / "new_bond_breaks.csv")
    cumulative = np.cumsum(bonds["tensile_directed_bonds"])
    axes[0].plot(damage["time"], damage["damaged_points"], color=color, lw=1.6, label=label)
    axes[1].plot(bonds["time"], cumulative, color=color, lw=1.6, label=label)
axes[0].set_ylabel("Particles with D > 0.5")
axes[1].set_ylabel("Cumulative tensile\ndirected-bond failures")
axes[1].set_xlabel("Time (s)")
for ax in axes:
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
fig.savefig(OUT / "07_damage_and_bond_break_history.png", dpi=240)
plt.close(fig)

print(f"Field figures written to {OUT}")

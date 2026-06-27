import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUT = RESULTS / "figures"
SUMMARY_DIR = RESULTS / "multi_motion"
OUT.mkdir(parents=True, exist_ok=True)

MOTIONS = {
    "Wolong": {
        "input": ROOT / "input" / "wolong20-40.txt",
        "base": RESULTS,
        "cases": {
            "H": "00_homogeneous",
            "B0": "10_bridge_00",
            "B12": "14_bridge_12",
            "O12": "22_overlap_12",
        },
    },
    "Helena": {
        "input": ROOT / "input" / "multi_motion" / "helena_hmc180_scaled.txt",
        "base": RESULTS / "multi_motion" / "helena_hmc180",
        "cases": {"H": "homogeneous", "B0": "bridge_00", "B12": "bridge_12", "O12": "overlap_12"},
    },
    "Northridge": {
        "input": ROOT / "input" / "multi_motion" / "northridge_rinaldi228_scaled.txt",
        "base": RESULTS / "multi_motion" / "northridge_rinaldi228",
        "cases": {"H": "homogeneous", "B0": "bridge_00", "B12": "bridge_12", "O12": "overlap_12"},
    },
}
CASE_ORDER = ["H", "B0", "B12", "O12"]
COLORS = {"H": PALETTE["black"], "B0": PALETTE["orange"], "B12": PALETTE["green"], "O12": PALETTE["purple"]}


def load_csv(path):
    return np.genfromtxt(path, delimiter=",", names=True, invalid_raise=False)


rows = []
for motion, config in MOTIONS.items():
    input_pga = float(np.max(np.abs(np.loadtxt(config["input"])[:, 1])))
    for case in CASE_ORDER:
        case_dir = config["base"] / config["cases"][case]
        monitor = load_csv(case_dir / "monitors_face.csv")
        profile = np.asarray(
            [np.nanmax(np.abs(monitor[f"ax{i}"])) / input_pga for i in range(1, 7)]
        )
        field = load_csv(case_dir / "field_peaks.csv")
        rows.append(
            {
                "motion": motion,
                "case": case,
                **{f"point_{i + 1}": profile[i] for i in range(6)},
                "max_face_factor": float(np.max(profile)),
                "hotspot_point": int(np.argmax(profile) + 1),
                "max_field_factor": float(np.nanmax(field["peak_abs_ax"]) / input_pga),
            }
        )

summary_path = SUMMARY_DIR / "multi_motion_summary.csv"
with summary_path.open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)


def row(motion, case):
    return next(item for item in rows if item["motion"] == motion and item["case"] == case)


apply_paper_style()
fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.2), constrained_layout=True)
motions = list(MOTIONS)
x = np.arange(len(CASE_ORDER))
width = 0.23
for index, motion in enumerate(motions):
    values = [row(motion, case)["max_face_factor"] for case in CASE_ORDER]
    axes[0, 0].bar(x + (index - 1) * width, values, width, label=motion)
axes[0, 0].set_xticks(x, CASE_ORDER)
axes[0, 0].set_ylim(0.9, 2.0)
axes[0, 0].set_title("(a) Maximum slope-face PGA factors")
axes[0, 0].set_ylabel("PGA factor")
compact_legend(axes[0, 0])

profile_axes = [axes[0, 1], axes[1, 0], axes[1, 1]]
for ax, motion, letter in zip(profile_axes, motions, "bcd"):
    for case in CASE_ORDER:
        values = [row(motion, case)[f"point_{i}"] for i in range(1, 7)]
        ax.plot(range(1, 7), values, marker="o", ms=4, lw=1.45,
                color=COLORS[case], label=case)
    ax.set_title(f"({letter}) {motion}")
    ax.set_xlabel("Slope-face monitoring point")
    ax.set_ylabel("PGA factor")
    ax.set_xticks(range(1, 7))
    ax.set_ylim(0.85, 1.95)
    polish_axes(ax)
    compact_legend(ax, ncol=2)
polish_axes(axes[0, 0])
response_path = OUT / "16_multi_motion_response.png"
fig.savefig(response_path, dpi=240)
plt.close(fig)


def joint_segments(case):
    mapping = {
        "H": "00_homogeneous.joints",
        "B0": "10_bridge_00.joints",
        "B12": "14_bridge_12.joints",
        "O12": "22_overlap_12.joints",
    }
    lines = (ROOT / "cases" / mapping[case]).read_text().strip().splitlines()[1:]
    return np.asarray([[float(v) for v in line.split()] for line in lines]) if lines else np.empty((0, 4))


field_motions = ["Helena", "Northridge"]
fig, axes = plt.subplots(2, 4, figsize=(12.8, 6.7), constrained_layout=True)
for row_index, motion in enumerate(field_motions):
    config = MOTIONS[motion]
    input_pga = float(np.max(np.abs(np.loadtxt(config["input"])[:, 1])))
    for col_index, case in enumerate(CASE_ORDER):
        ax = axes[row_index, col_index]
        field = load_csv(config["base"] / config["cases"][case] / "field_peaks.csv")
        image = ax.scatter(
            field["x"], field["y"], c=field["peak_abs_ax"] / input_pga,
            s=5, marker="s", linewidths=0, cmap="turbo", vmin=0.9, vmax=2.1,
            rasterized=True,
        )
        for x1, y1, x2, y2 in joint_segments(case):
            ax.plot([x1, x2], [y1, y2], color="white", lw=1.8)
            ax.plot([x1, x2], [y1, y2], color="black", lw=0.6)
        ax.set_aspect("equal")
        ax.set_xlim(-32, 32)
        ax.set_ylim(-27, 27)
        ax.set_title(f"{motion}: {case}")
        ax.set_xlabel("x (m)")
        if col_index == 0:
            ax.set_ylabel("y (m)")
fig.colorbar(image, ax=axes.ravel().tolist(), label="Horizontal PGA factor", shrink=0.86)
field_path = OUT / "17_multi_motion_field_maps.png"
fig.savefig(field_path, dpi=240)
plt.close(fig)

print(summary_path)
print(response_path)
print(field_path)

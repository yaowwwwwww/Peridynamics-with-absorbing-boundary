from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "figures"
MANUSCRIPT_OUT = ROOT.parent / "output" / "sci_manuscript" / "figures"
apply_paper_style()

# Lengzhuguan records of the 22 November 2014 Kangding Ms 6.3 earthquake.
# The horizontal PGA at the Guza reference station was 16.4 gal.
station_labels = ["1", "2", "3", "4", "5 outer", "5 inner"]
ew_pga = np.array([188.1, 70.4, 49.9, 35.0, 24.9, 22.5])
ns_pga = np.array([147.6, 69.9, 62.4, 26.4, 22.7, 19.8])
reference_pga = 16.4

# Wolong numerical slope-face factors from the present study.
points = np.arange(1, 7)
numerical = {
    "H": np.array([1.0064, 1.0755, 1.0742, 1.0581, 1.0269, 1.0256]),
    "B0": np.array([0.9915, 1.1317, 1.4690, 1.4919, 1.2178, 0.9981]),
    "B12": np.array([1.0025, 1.0999, 1.0988, 1.0667, 1.0743, 1.0422]),
    "O12": np.array([0.9877, 1.1341, 1.5100, 1.5353, 1.2396, 0.9797]),
}

fig = plt.figure(figsize=(12.0, 4.2), constrained_layout=True)
gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.18, 1.25])
ax0 = fig.add_subplot(gs[0, 0])
ax1 = fig.add_subplot(gs[0, 1])
ax2 = fig.add_subplot(gs[0, 2])

# Schematic section redrawn from the published monitoring layout.
x_profile = np.array([0, 80, 180, 280, 390, 500, 610, 720, 820, 900])
y_profile = np.array([1400, 1516, 1478, 1430, 1405, 1518, 1460, 1520, 1620, 1686])
ax0.fill_between(
    x_profile, 1380, y_profile, color="#eeeeee", edgecolor="0.3", linewidth=1.0
)
stations = {
    "1": (80, 1516),
    "2": (180, 1478),
    "3": (500, 1518),
    "4": (720, 1520),
    "5": (900, 1686),
}
for label, (x, y) in stations.items():
    ax0.scatter(
        x, y, s=28, color=PALETTE["red"], edgecolor="white", linewidth=0.6, zorder=3
    )
    ax0.text(x, y + 18, label, ha="center", va="bottom", fontsize=8.5)
ax0.text(105, 1555, "isolated ridge", ha="center", fontsize=8.2)
ax0.text(500, 1557, "slope break", ha="center", fontsize=8.2)
ax0.text(805, 1450, "linear slope", ha="center", fontsize=8.2, rotation=48)
ax0.set_xlim(-15, 930)
ax0.set_ylim(1380, 1740)
ax0.set_xlabel("Schematic horizontal position")
ax0.set_ylabel("Elevation (m)")
ax0.set_title("(a) Lengzhuguan field section")
ax0.set_xticks([])
polish_axes(ax0, grid=False)

x = np.arange(len(station_labels))
ax1.plot(x, ew_pga / reference_pga, "o-", color=PALETTE["orange"], label="EW")
ax1.plot(x, ns_pga / reference_pga, "s-", color=PALETTE["blue"], label="NS")
ax1.axhline(
    1.0, color="black", linestyle="--", linewidth=1.0, label="Guza reference"
)
ax1.set_xticks(x, station_labels, rotation=28, ha="right")
ax1.set_ylabel("Recorded horizontal PGA factor")
ax1.set_title("(b) Kangding earthquake recordings")
ax1.set_ylim(0, 12.4)
compact_legend(ax1, loc="upper right")
polish_axes(ax1)

styles = {
    "H": (PALETTE["black"], "o"),
    "B0": (PALETTE["orange"], "s"),
    "B12": (PALETTE["green"], "^"),
    "O12": (PALETTE["purple"], "D"),
}
for case, values in numerical.items():
    color, marker = styles[case]
    ax2.plot(points, values, marker=marker, color=color, label=case)
ax2.axhline(1.0, color="black", linestyle="--", linewidth=1.0)
ax2.set_xticks(points)
ax2.set_xlabel("Slope-face monitoring point (low to high)")
ax2.set_ylabel("Numerical PGA factor")
ax2.set_title("(c) Present Wolong simulations")
ax2.set_ylim(0.9, 1.62)
compact_legend(ax2, ncol=2, loc="upper left")
polish_axes(ax2)

OUT.mkdir(parents=True, exist_ok=True)
MANUSCRIPT_OUT.mkdir(parents=True, exist_ok=True)
for target in [
    OUT / "19_field_monitoring_comparison.png",
    MANUSCRIPT_OUT / "19_field_monitoring_comparison.png",
]:
    fig.savefig(target, dpi=300)
plt.close(fig)
print(MANUSCRIPT_OUT / "19_field_monitoring_comparison.png")

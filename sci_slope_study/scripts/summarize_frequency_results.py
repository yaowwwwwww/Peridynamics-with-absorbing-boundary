from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results" / "frequency_sensitivity"
OUT = ROOT / "results" / "figures"
PGA = 9.577004
frequencies = [2, 5, 10]
cases = [
    ("homogeneous", "Homogeneous"),
    ("bridge_00", "0 m bridge"),
    ("bridge_12", "12 m bridge"),
    ("overlap_12", "12 m overlap"),
]


def profile(frequency, case):
    path = BASE / f"{frequency:02d}hz" / case / "monitors_face.csv"
    data = np.genfromtxt(path, delimiter=",", names=True)
    # Some subnormal Fortran values are printed without an E marker and parsed as
    # NaN; they are effectively zero and do not affect nanmax peak statistics.
    return np.array([
        np.nanmax(np.abs(data[f"ax{i}"])) / PGA for i in range(1, 7)
    ])


rows = []
profiles = {}
for frequency in frequencies:
    for case, label in cases:
        values = profile(frequency, case)
        profiles[(frequency, case)] = values
        rows.append((frequency, case, *values, values.max(), values.argmax() + 1))

summary = BASE / "frequency_summary.csv"
with summary.open("w", encoding="utf-8") as f:
    f.write("frequency_hz,case,A1,A2,A3,A4,A5,A6,max_factor,peak_point\n")
    for row in rows:
        f.write(",".join([str(row[0]), row[1]] + [f"{v:.6f}" for v in row[2:-1]] + [str(row[-1])]) + "\n")

apply_paper_style()
fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.2), constrained_layout=True)
colors = [PALETTE["black"], PALETTE["orange"], PALETTE["green"], PALETTE["purple"]]
markers = ["o", "s", "^", "D"]
for (case, label), color, marker in zip(cases, colors, markers):
    axes[0, 0].plot(frequencies, [profiles[(f, case)].max() for f in frequencies],
                    marker=marker, color=color, lw=1.7, label=label)
axes[0, 0].set_title("(a) Maximum slope-face response")
axes[0, 0].set_xlabel("Ricker central frequency (Hz)")
axes[0, 0].set_ylabel("Maximum PGA factor")
axes[0, 0].set_xticks(frequencies)
compact_legend(axes[0, 0])

x = np.arange(1, 7)
for ax, frequency, tag in zip(axes.flat[1:], frequencies, ["(b)", "(c)", "(d)"]):
    for (case, label), color, marker in zip(cases, colors, markers):
        ax.plot(x, profiles[(frequency, case)], marker=marker, color=color, lw=1.5, label=label)
    ax.set_title(f"{tag} {frequency} Hz slope-face profiles")
    ax.set_xlabel("Slope-face monitoring point")
    ax.set_ylabel("PGA factor")
    ax.set_xticks(x)
    compact_legend(ax, ncol=2)
for ax in axes.flat:
    polish_axes(ax)
fig.savefig(OUT / "13_frequency_sensitivity.png", dpi=240)
plt.close(fig)

print(summary)
print(OUT / "13_frequency_sensitivity.png")

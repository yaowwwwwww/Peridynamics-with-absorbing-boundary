from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import (
    PALETTE,
    apply_paper_style,
    compact_legend,
    polish_axes,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CASES = ROOT / "cases"
OUT = RESULTS / "figures"
OUT.mkdir(parents=True, exist_ok=True)
INPUT_PGA = 9.577004
apply_paper_style()


def csv(path):
    return np.genfromtxt(path, delimiter=",", names=True)


def joint_segments(name):
    lines = (CASES / name).read_text().strip().splitlines()
    return np.array([[float(v) for v in line.split()] for line in lines[1:]])


def draw_domain(ax, color="#e7e7e7"):
    pts = csv(RESULTS / "00_homogeneous" / "snapshot_010000.csv")
    ax.scatter(pts["x"], pts["y"], s=3, marker="s", color=color, linewidths=0, zorder=0)
    ax.set_aspect("equal")
    ax.set_xlim(-32, 32)
    ax.set_ylim(-27, 27)
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    return pts


def plot_segments(ax, segments, label, color, style="-", width=2.0):
    first = True
    for x1, y1, x2, y2 in segments:
        ax.plot([x1, x2], [y1, y2], style, color=color, lw=width,
                label=label if first else None)
        first = False


# Figure A: model, monitoring layout, and all geometry families.
fig, axes = plt.subplots(2, 2, figsize=(11.4, 8.1), constrained_layout=True)
pts = draw_domain(axes[0, 0])
face_ids = np.array([2480, 3724, 4904, 6020, 7072, 8000]) - 1
crest_ids = np.array([8000, 7990, 7980, 7970, 7960, 7950]) - 1
inside_ids = np.array([2410, 3658, 4842, 5962, 7018, 7950]) - 1
for ids, label, color, marker in [
    (face_ids, "Slope face", PALETTE["orange"], "o"),
    (crest_ids, "Crest", PALETTE["blue"], "s"),
    (inside_ids, "Interior", PALETTE["green"], "^"),
]:
    axes[0, 0].scatter(pts["x"][ids], pts["y"][ids], s=42, marker=marker,
                       color=color, edgecolor="white", linewidth=0.5, label=label, zorder=3)
axes[0, 0].set_title("(a) Slope model and monitoring groups")
compact_legend(axes[0, 0], loc="center left")

draw_domain(axes[0, 1])
for name, label, color, style in [
    ("10_bridge_00.joints", "0 m", PALETTE["orange"], "-"),
    ("12_bridge_04.joints", "4 m", PALETTE["purple"], "--"),
    ("14_bridge_12.joints", "12 m", PALETTE["blue"], ":"),
]:
    plot_segments(axes[0, 1], joint_segments(name), label, color, style)
axes[0, 1].set_title("(b) Representative rock-bridge cases")
compact_legend(axes[0, 1])

draw_domain(axes[1, 0])
for name, label, color, style in [
    ("20_overlap_00.joints", "0 m", PALETTE["purple"], "-"),
    ("21_overlap_06.joints", "6 m", PALETTE["orange"], "--"),
    ("22_overlap_12.joints", "12 m", PALETTE["green"], ":"),
]:
    plot_segments(axes[1, 0], joint_segments(name), label, color, style)
axes[1, 0].set_title("(c) Joint-overlap cases")
compact_legend(axes[1, 0])

draw_domain(axes[1, 1])
plot_segments(axes[1, 1], joint_segments("30_three_joint_upper.joints"),
              "Upper position", PALETTE["orange"], "-")
plot_segments(axes[1, 1], joint_segments("31_three_joint_lower.joints"),
              "Lower position", PALETTE["blue"], "--")
axes[1, 1].set_title("(d) Relative-position cases")
compact_legend(axes[1, 1])
for ax in axes.flat:
    polish_axes(ax, grid=False)
fig.savefig(OUT / "09_model_cases_monitoring.png", dpi=240)
plt.close(fig)


# Load slope-face PGA factors for all response cases.
summary = np.genfromtxt(RESULTS / "summary.csv", delimiter=",", names=True,
                        dtype=None, encoding="utf-8")
names = np.char.strip(np.atleast_1d(summary["case"]).astype(str), '"')


def row(case):
    idx = np.where(names == case)[0][0]
    return summary[idx]


def number(value):
    return float(str(value).strip('"'))


def profile(case):
    r = row(case)
    return np.array([number(r[f"A{i}"]) for i in range(1, 7)], dtype=float)


# Figure B: all parameter-response information in one four-panel figure.
fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.5), constrained_layout=True)
base = number(row("00_homogeneous")["max_face_factor"])
bridge_cases = ["10_bridge_00", "11_bridge_02", "12_bridge_04", "13_bridge_08", "14_bridge_12"]
overlap_cases = ["20_overlap_00", "21_overlap_06", "22_overlap_12"]
bridge_x = np.array([0, 2, 4, 8, 12])
overlap_x = np.array([0, 6, 12])
axes[0, 0].plot(bridge_x, [number(row(c)["max_face_factor"]) for c in bridge_cases],
                "o-", color=PALETTE["orange"], lw=1.8, label="Rock-bridge series")
axes[0, 0].plot(overlap_x, [number(row(c)["max_face_factor"]) for c in overlap_cases],
                "s-", color=PALETTE["green"], lw=1.8, label="Overlap series")
axes[0, 0].axhline(base, color="black", ls="--", lw=1.3, label="Homogeneous")
axes[0, 0].set_xlabel("Bridge or projected-overlap length (m)")
axes[0, 0].set_ylabel("Maximum slope-face PGA factor")
axes[0, 0].set_title("(a) Maximum-response trends")
polish_axes(axes[0, 0])
compact_legend(axes[0, 0])

x = np.arange(1, 7)
for case, label in zip(bridge_cases, ["0 m", "2 m", "4 m", "8 m", "12 m"]):
    axes[0, 1].plot(x, profile(case), marker="o", lw=1.7, label=label)
axes[0, 1].plot(x, profile("00_homogeneous"), "k--", lw=1.3, label="Homogeneous")
axes[0, 1].set_title("(b) Rock-bridge response profiles")

for case, label in zip(overlap_cases, ["0 m", "6 m", "12 m"]):
    axes[1, 0].plot(x, profile(case), marker="o", lw=1.8, label=label)
axes[1, 0].plot(x, profile("00_homogeneous"), "k--", lw=1.3, label="Homogeneous")
axes[1, 0].set_title("(c) Overlap response profiles")

for case, label, marker in [
    ("30_three_joint_upper", "Upper position", "o"),
    ("31_three_joint_lower", "Lower position", "s"),
    ("00_homogeneous", "Homogeneous", "^"),
]:
    axes[1, 1].plot(x, profile(case), marker=marker, lw=1.8, label=label)
axes[1, 1].set_title("(d) Relative-position response profiles")

for ax in axes.flat[1:]:
    ax.set_xlabel("Slope-face monitoring point (low to high)")
    ax.set_ylabel("PGA factor")
    ax.set_xticks(x)
    polish_axes(ax)
    compact_legend(ax, ncol=2)
fig.savefig(OUT / "10_parametric_response_overview.png", dpi=240)
plt.close(fig)


# Figure C: Wolong input-output comparison at point 4.
input_data = np.loadtxt(ROOT / "input" / "wolong20-40.txt")
time = csv(RESULTS / "00_homogeneous" / "monitors_face.csv")["time"]
input_interp = np.interp(time, input_data[:, 0], input_data[:, 1])
selected = [
    ("00_homogeneous", "Homogeneous"),
    ("10_bridge_00", "0 m bridge"),
    ("14_bridge_12", "12 m bridge"),
    ("22_overlap_12", "12 m overlap"),
]


def spectrum(signal, dt):
    window = np.hanning(signal.size)
    amp = np.abs(np.fft.rfft((signal - signal.mean()) * window)) * 2.0 / window.sum()
    freq = np.fft.rfftfreq(signal.size, dt)
    return freq, amp


def band_spectral_ratio(freq, response_amp, input_amp, width=0.5, max_frequency=15.0):
    edges = np.arange(0.0, max_frequency + width, width)
    centers = 0.5 * (edges[:-1] + edges[1:])
    response_band = np.full(centers.size, np.nan)
    input_band = np.full(centers.size, np.nan)
    for i, (left, right) in enumerate(zip(edges[:-1], edges[1:])):
        mask = (freq >= left) & (freq < right)
        if np.any(mask):
            response_band[i] = np.sqrt(np.mean(response_amp[mask] ** 2))
            input_band[i] = np.sqrt(np.mean(input_amp[mask] ** 2))
    valid = input_band >= 0.02 * np.nanmax(input_band)
    ratio = np.full_like(response_band, np.nan)
    ratio[valid] = response_band[valid] / input_band[valid]
    return centers, ratio

f_in, a_in = spectrum(input_interp, time[1] - time[0])
fig = plt.figure(figsize=(11.8, 6.2), constrained_layout=True)
gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.0, 1.12])
time_axes = [
    fig.add_subplot(gs[0, 0]),
    fig.add_subplot(gs[0, 1]),
    fig.add_subplot(gs[1, 0]),
    fig.add_subplot(gs[1, 1]),
]
spectral_ax = fig.add_subplot(gs[:, 2])
strong = (time >= 8.0) & (time <= 15.0)

for letter, ax, (case, label) in zip("abcd", time_axes, selected):
    ax.plot(
        time[strong][::20],
        input_interp[strong][::20],
        color="0.25",
        lw=1.0,
        ls="--",
        label="Input",
    )
    d = csv(RESULTS / case / "monitors_face.csv")
    response_strong = (d["time"] >= 8.0) & (d["time"] <= 15.0)
    ax.plot(
        d["time"][response_strong][::20],
        d["ax4"][response_strong][::20],
        lw=1.0,
        color=PALETTE["orange"],
        label="Response",
    )
    ax.set_xlim(8, 15)
    ax.set_title(f"({letter}) {label}")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Acceleration (m/s$^2$)")
    polish_axes(ax)
    compact_legend(ax)

for case, label in selected:
    d = csv(RESULTS / case / "monitors_face.csv")
    freq, amp = spectrum(d["ax4"], d["time"][1] - d["time"][0])
    centers, ratio = band_spectral_ratio(freq, amp, a_in)
    spectral_ax.plot(centers, ratio, marker="o", ms=3, lw=1.2, label=label)
spectral_ax.axhline(1.0, color="0.35", lw=0.8, ls="--")
spectral_ax.set_xlim(0, 15)
spectral_ax.set_title("(e) Spectral amplification")
spectral_ax.set_xlabel("Frequency-band centre (Hz)")
spectral_ax.set_ylabel("0.5-Hz-band RMS ratio")
polish_axes(spectral_ax)
compact_legend(spectral_ax)
fig.savefig(OUT / "11_input_time_frequency_response.png", dpi=240)
plt.close(fig)

print(f"Manuscript figures written to {OUT}")

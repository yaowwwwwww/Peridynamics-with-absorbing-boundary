from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

RECORDS = [
    ("Wolong", ROOT / "input" / "wolong20-40.txt", PALETTE["blue"]),
    ("Helena--HMC180", ROOT / "input" / "multi_motion" / "helena_hmc180_scaled.txt", PALETTE["orange"]),
    ("Northridge--Rinaldi228", ROOT / "input" / "multi_motion" / "northridge_rinaldi228_scaled.txt", PALETTE["green"]),
]


def read(path):
    data = np.loadtxt(path)
    return data[:, 0], data[:, 1]


def spectrum(time, acceleration):
    dt = np.median(np.diff(time))
    values = acceleration - acceleration.mean()
    amplitude = np.abs(np.fft.rfft(values))
    frequency = np.fft.rfftfreq(len(values), dt)
    amplitude /= amplitude.max()
    dominant = frequency[1 + np.argmax(amplitude[1:])]
    return frequency, amplitude, dominant


apply_paper_style()
fig, axes = plt.subplots(2, 2, figsize=(11.4, 6.8), constrained_layout=True)
time_axes = [axes[0, 0], axes[0, 1], axes[1, 0]]
panel_labels = ["(a)", "(b)", "(c)"]
for ax, panel, (name, path, color) in zip(time_axes, panel_labels, RECORDS):
    time, acceleration = read(path)
    frequency, amplitude, dominant = spectrum(time, acceleration)
    ax.plot(time, acceleration, color=color, lw=0.9)
    ax.axhline(0.0, color="0.5", lw=0.55)
    ax.set_xlim(0, 20)
    ax.set_ylim(-10.2, 10.2)
    ax.set_title(f"{panel} {name}: $f_d$={dominant:.2f} Hz")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Acceleration (m/s$^2$)")
    polish_axes(ax)

spectral_ax = axes[1, 1]
for name, path, color in RECORDS:
    time, acceleration = read(path)
    frequency, amplitude, dominant = spectrum(time, acceleration)
    mask = frequency <= 15.0
    spectral_ax.plot(
        frequency[mask],
        amplitude[mask],
        color=color,
        lw=1.5,
        label=f"{name} ({dominant:.2f} Hz)",
    )
spectral_ax.set_title("(d) Normalized Fourier amplitude spectra")
spectral_ax.set_xlabel("Frequency (Hz)")
spectral_ax.set_ylabel("Normalized amplitude")
spectral_ax.set_xlim(0, 15)
spectral_ax.set_ylim(0, 1.05)
polish_axes(spectral_ax)
compact_legend(spectral_ax)

path = OUT / "14_ground_motion_suite.png"
fig.savefig(path, dpi=240)
plt.close(fig)
print(path)

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parent
C = (24.4e9 / 2480.0) ** 0.5
T0 = 0.02
XS, XP, LENGTH = 100.25, 350.25, 500.0
T_INC = T0 + (XP - XS) / C
T_REF = T0 + ((LENGTH - XS) + (LENGTH - XP)) / C
HALF_WINDOW = 0.025


def load(case):
    return np.genfromtxt(ROOT / case / "probe.csv", delimiter=",", names=True)


def peak_in(data, center):
    mask = np.abs(data["time"] - center) <= HALF_WINDOW
    return np.max(np.abs(data["probe_v"][mask]))


absorbing = load("absorbing")
reflecting = load("reflecting")
rows = []
for name, data in (("reflecting", reflecting), ("absorbing", absorbing)):
    incident = peak_in(data, T_INC)
    reflected = peak_in(data, T_REF)
    rows.append((name, incident, reflected, reflected / incident))

with (ROOT / "reflection_summary.csv").open("w", encoding="utf-8") as f:
    f.write("boundary,incident_peak_velocity,reflected_peak_velocity,reflection_coefficient\n")
    for row in rows:
        f.write(f"{row[0]},{row[1]:.9e},{row[2]:.9e},{row[3]:.6f}\n")

fig, ax = plt.subplots(figsize=(10.5, 4.8), constrained_layout=True)
ax.plot(reflecting["time"], reflecting["probe_v"], lw=1.4, label="Reflecting right boundary")
ax.plot(absorbing["time"], absorbing["probe_v"], lw=1.4, label="Viscous right boundary")
ax.axvspan(T_INC - HALF_WINDOW, T_INC + HALF_WINDOW, color="green", alpha=0.10, label="Incident window")
ax.axvspan(T_REF - HALF_WINDOW, T_REF + HALF_WINDOW, color="red", alpha=0.08, label="Reflected window")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Probe velocity (m/s)")
ax.grid(alpha=0.25)
ax.legend(frameon=False, ncol=2)
ax.set_title("One-dimensional PD boundary-reflection test")
fig.savefig(ROOT / "boundary_reflection_1d.png", dpi=240)
plt.close(fig)

print((ROOT / "reflection_summary.csv").read_text())

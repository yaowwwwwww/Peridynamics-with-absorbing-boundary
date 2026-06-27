from pathlib import Path

import numpy as np


root = Path(__file__).resolve().parents[1]
out = root / "input" / "frequency_sensitivity"
out.mkdir(parents=True, exist_ok=True)

dt = 1.0e-3
time = np.arange(0.0, 10.0 + dt / 2, dt)
pga = 9.577004
t0 = 2.0

for frequency in (2.0, 5.0, 10.0):
    z = np.pi * frequency * (time - t0)
    acceleration = pga * (1.0 - 2.0 * z**2) * np.exp(-z**2)
    path = out / f"ricker_{int(frequency):02d}hz.txt"
    np.savetxt(path, np.column_stack([time, acceleration]), fmt="%.6f %.10e")
    print(path)

from pathlib import Path
import math
import sys


def main():
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    dt = 0.001
    duration = 6.0
    fc = 5.0
    t0 = 0.8
    pga = 9.577004
    values = []
    n = int(duration / dt) + 1
    for i in range(n):
        t = i * dt
        x = math.pi * fc * (t - t0)
        values.append((1.0 - 2.0 * x * x) * math.exp(-x * x))
    scale = pga / max(abs(v) for v in values)
    with out.open("w") as f:
        for i, a in enumerate(values):
            f.write(f"{i * dt:.6f} {a * scale:.10e}\n")


if __name__ == "__main__":
    main()

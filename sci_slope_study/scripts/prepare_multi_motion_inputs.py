import json
import re
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "input" / "multi_motion" / "raw"
OUT = ROOT / "input" / "multi_motion"
TARGET_PGA = 9.577004
DURATION = 20.0
TAPER_DURATION = 0.5


def read_at2(path):
    text = path.read_text()
    match = re.search(r"NPTS=\s*(\d+),\s*DT=\s*([0-9.]+)", text)
    if not match:
        raise ValueError(f"Cannot read AT2 header: {path}")
    npts, dt = int(match.group(1)), float(match.group(2))
    values = np.fromstring("\n".join(text.splitlines()[4:]), sep=" ")
    if len(values) != npts:
        raise ValueError(f"Expected {npts} values in {path}, found {len(values)}")
    return values, dt


def read_rinaldi(path):
    data = json.loads(path.read_text())
    return np.asarray(data["accel_data"], dtype=float), float(data["dT"]), data["info"]


def process(values_g, dt):
    target_n = int(round(DURATION / dt)) + 1
    peak_index = int(np.argmax(np.abs(values_g)))
    start = max(0, min(len(values_g) - target_n, peak_index - int(round(8.0 / dt))))
    segment = values_g[start : start + target_n].copy()
    if len(segment) < target_n:
        segment = np.pad(segment, (0, target_n - len(segment)))

    t = np.arange(target_n) * dt
    coeff = np.polyfit(t, segment, 1)
    segment -= np.polyval(coeff, t)
    taper_n = int(round(TAPER_DURATION / dt))
    taper = np.ones(target_n)
    ramp = np.sin(np.linspace(0.0, np.pi / 2.0, taper_n + 1)) ** 2
    taper[: taper_n + 1] = ramp
    taper[-(taper_n + 1) :] = ramp[::-1]
    segment *= taper

    acceleration = segment * 9.80665
    original_processed_pga = float(np.max(np.abs(acceleration)))
    acceleration *= TARGET_PGA / original_processed_pga
    spectrum = np.abs(np.fft.rfft(acceleration - acceleration.mean()))
    frequency = np.fft.rfftfreq(len(acceleration), dt)
    dominant_frequency = float(frequency[1 + np.argmax(spectrum[1:])])
    return t, acceleration, start * dt, original_processed_pga, dominant_frequency


def write_record(name, values, dt, source, description):
    t, acceleration, start_time, original_pga, dominant_frequency = process(values, dt)
    path = OUT / f"{name}_scaled.txt"
    np.savetxt(path, np.column_stack([t, acceleration]), fmt="%.6f\t%.9f")
    return {
        "name": name,
        "description": description,
        "source": source,
        "original_dt_s": dt,
        "selected_window_start_s": start_time,
        "selected_duration_s": DURATION,
        "detrend": "linear",
        "taper_s": TAPER_DURATION,
        "processed_unscaled_pga_m_s2": original_pga,
        "scaled_pga_m_s2": TARGET_PGA,
        "dominant_fourier_frequency_hz": dominant_frequency,
        "output": str(path.relative_to(ROOT)),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    helena, helena_dt = read_at2(RAW / "RSN1_HELENA_HMC180.AT2")
    rinaldi, rinaldi_dt, rinaldi_info = read_rinaldi(RAW / "Rinaldi.json")
    metadata = [
        write_record(
            "helena_hmc180",
            helena,
            helena_dt,
            "NHERI SimCenter GroundMotionUtilities; PEER RSN1",
            "1935 Helena Montana-01, Carroll College, 180 component",
        ),
        write_record(
            "northridge_rinaldi228",
            rinaldi,
            rinaldi_dt,
            "NHERI SimCenter MDOF example; PEER RSN1063",
            rinaldi_info,
        ),
    ]
    (OUT / "metadata.json").write_text(json.dumps(metadata, indent=2))
    for item in metadata:
        print(item)


if __name__ == "__main__":
    main()

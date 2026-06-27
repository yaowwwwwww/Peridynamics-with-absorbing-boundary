from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from plot_style import (
    PALETTE,
    apply_paper_style,
    compact_legend,
    polish_axes,
    scientific_colorbar,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
ANGLE_RESULTS = RESULTS / "angle_sensitivity"
OUT = RESULTS / "figures"
OUT.mkdir(parents=True, exist_ok=True)

INPUT_FILE = ROOT / "input" / "wolong20-40.txt"
SUMMARY_CSV = ANGLE_RESULTS / "angle_summary.csv"
apply_paper_style()


def load_input_pga():
    data = np.loadtxt(INPUT_FILE)
    if data.ndim == 1:
        acc = data
    else:
        acc = data[:, -1]
    return float(np.nanmax(np.abs(acc)))


def clean_numeric_text(path: Path) -> str:
    text = path.read_text()
    # Some Fortran runtimes write subnormal values as strings such as
    # -0.49407-323.  They are effectively zero for the present peak extraction.
    import re

    text = re.sub(r"(?<=[0-9])([+-])([0-9]{3})(?=[,\n\r])", r"E\1\2", text)
    return text


def load_csv(path: Path):
    from io import StringIO

    return np.genfromtxt(StringIO(clean_numeric_text(path)), delimiter=",", names=True)


def case_dir(series: str, angle: int) -> Path:
    if angle == 60:
        return RESULTS / ("10_bridge_00" if series == "B0" else "22_overlap_12")
    name = ("bridge00" if series == "B0" else "overlap12") + f"_angle{angle}"
    return ANGLE_RESULTS / name


def load_joint_file(series: str, angle: int):
    if angle == 60:
        path = ROOT / "cases" / ("10_bridge_00.joints" if series == "B0" else "22_overlap_12.joints")
    else:
        name = {
            ("B0", 45): "50_bridge_00_angle45.joints",
            ("B0", 75): "51_bridge_00_angle75.joints",
            ("O12", 45): "52_overlap_12_angle45.joints",
            ("O12", 75): "53_overlap_12_angle75.joints",
        }[(series, angle)]
        path = ROOT / "cases" / name
    data = np.loadtxt(path, skiprows=1)
    return np.atleast_2d(data)


def monitor_factors(path: Path, pga: float):
    data = load_csv(path)
    factors = []
    for i in range(1, 7):
        factors.append(float(np.nanmax(np.abs(data[f"ax{i}"])) / pga))
    return np.array(factors)


def field_factor(path: Path, pga: float):
    data = load_csv(path)
    return float(np.nanmax(np.abs(data["peak_abs_ax"])) / pga)


def read_case(series: str, angle: int, pga: float):
    cdir = case_dir(series, angle)
    face = monitor_factors(cdir / "monitors_face.csv", pga)
    return {
        "series": series,
        "angle": angle,
        "dir": cdir,
        "face": face,
        "max_face": float(np.nanmax(face)),
        "hotspot": int(np.nanargmax(face) + 1),
        "max_field": field_factor(cdir / "field_peaks.csv", pga),
    }


def write_summary(rows):
    header = [
        "series",
        "angle_deg",
        "max_face_factor",
        "hotspot_point",
        "max_field_factor",
        *[f"face_p{i}" for i in range(1, 7)],
    ]
    lines = [",".join(header)]
    for row in rows:
        values = [
            row["series"],
            str(row["angle"]),
            f"{row['max_face']:.6f}",
            str(row["hotspot"]),
            f"{row['max_field']:.6f}",
            *[f"{v:.6f}" for v in row["face"]],
        ]
        lines.append(",".join(values))
    SUMMARY_CSV.write_text("\n".join(lines) + "\n")


def plot_summary(rows):
    angles = [45, 60, 75]
    by_series = {series: [r for r in rows if r["series"] == series] for series in ["B0", "O12"]}
    by_series = {k: sorted(v, key=lambda r: r["angle"]) for k, v in by_series.items()}

    fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.0), constrained_layout=True)

    ax = axes[0]
    for series, marker, color in [("B0", "o", PALETTE["orange"]), ("O12", "s", PALETTE["green"])]:
        vals = [r["max_face"] for r in by_series[series]]
        ax.plot(angles, vals, marker=marker, color=color, lw=1.7, label=series)
        for x, y in zip(angles, vals):
            ax.text(x, y + 0.025, f"{y:.2f}", ha="center", va="bottom", fontsize=9)
    ax.set_xlabel("Joint inclination angle (deg)")
    ax.set_ylabel("Maximum slope-face PGA factor")
    ax.set_xticks(angles)
    polish_axes(ax)
    compact_legend(ax)
    ax.set_title("(a) Maximum response")

    for ax, series, title in zip(axes[1:], ["B0", "O12"], ["(b) B0 slope-face profiles", "(c) O12 slope-face profiles"]):
        for row, marker in zip(by_series[series], ["o", "^", "s"]):
            ax.plot(np.arange(1, 7), row["face"], marker=marker, lw=1.55, label=f"{row['angle']}°")
        ax.set_xlabel("Slope-face monitoring point")
        ax.set_ylabel("PGA factor")
        ax.set_xticks(np.arange(1, 7))
        polish_axes(ax)
        compact_legend(ax)
        ax.set_title(title)

    path = OUT / "18_angle_sensitivity.png"
    fig.savefig(path, dpi=240)
    plt.close(fig)
    return path


def plot_field_maps(rows, pga: float):
    selected = {(r["series"], r["angle"]): r for r in rows}
    vmax = max(r["max_field"] for r in rows)
    fig, axes = plt.subplots(2, 3, figsize=(11.8, 7.0), constrained_layout=True)
    letters = iter("abcdef")
    image = None
    for i, series in enumerate(["B0", "O12"]):
        for j, angle in enumerate([45, 60, 75]):
            ax = axes[i, j]
            row = selected[(series, angle)]
            data = load_csv(row["dir"] / "field_peaks.csv")
            image = ax.scatter(
                data["x"],
                data["y"],
                c=np.abs(data["peak_abs_ax"]) / pga,
                s=6,
                marker="s",
                linewidths=0,
                cmap="turbo",
                vmin=0.0,
                vmax=vmax,
                rasterized=True,
            )
            for x1, y1, x2, y2 in load_joint_file(series, angle):
                ax.plot([x1, x2], [y1, y2], color="white", lw=2.0, zorder=3)
                ax.plot([x1, x2], [y1, y2], color="black", lw=0.7, zorder=4)
            ax.set_aspect("equal")
            ax.set_xlim(-32, 32)
            ax.set_ylim(-27, 27)
            ax.set_xlabel("x (m)")
            ax.set_ylabel("y (m)")
            ax.set_title(f"({next(letters)}) {series}, {angle}°, max={row['max_field']:.2f}")
    cbar = fig.colorbar(image, ax=axes.ravel().tolist(), label="Horizontal PGA factor", shrink=0.86)
    scientific_colorbar(cbar)
    path = OUT / "19_angle_field_maps.png"
    fig.savefig(path, dpi=240)
    plt.close(fig)
    return path


def main():
    pga = load_input_pga()
    rows = []
    for series in ["B0", "O12"]:
        for angle in [45, 60, 75]:
            rows.append(read_case(series, angle, pga))
    write_summary(rows)
    fig1 = plot_summary(rows)
    fig2 = plot_field_maps(rows, pga)
    print(f"PGA={pga:.6f}")
    print(SUMMARY_CSV)
    print(fig1)
    print(fig2)
    for row in rows:
        print(
            f"{row['series']} {row['angle']} deg: max_face={row['max_face']:.3f}, "
            f"hotspot=P{row['hotspot']}, max_field={row['max_field']:.3f}"
        )


if __name__ == "__main__":
    main()

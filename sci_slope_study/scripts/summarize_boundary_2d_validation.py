from pathlib import Path
from io import StringIO

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.tri as mtri


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "results" / "boundary_2d_validation"
OUT = ROOT / "results" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def load_csv(path):
    text = path.read_text()
    return np.genfromtxt(StringIO(text), delimiter=",", names=True)


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x) ** 2)))


def load_snapshot(case_dir, step):
    return load_csv(case_dir / f"snapshot_{step:06d}.csv")


def main():
    visc_dir = BASE / "2d_viscous"
    undamped_dir = BASE / "2d_undamped"
    visc = load_csv(visc_dir / "monitors_face.csv")
    undamped = load_csv(undamped_dir / "monitors_face.csv")
    t = visc["time"]

    # Point 4 is in the middle-upper slope face and is representative for
    # the response region used in the main paper.
    series = {
        "P3": ("ax3", "ay3"),
        "P4": ("ax4", "ay4"),
        "P5": ("ax5", "ay5"),
    }
    late_mask = (t >= 2.5) & (t <= 6.0)
    early_mask = (t >= 0.0) & (t <= 2.0)

    rows = []
    for label, (ax_name, ay_name) in series.items():
        v_abs = np.sqrt(visc[ax_name] ** 2 + visc[ay_name] ** 2)
        u_abs = np.sqrt(undamped[ax_name] ** 2 + undamped[ay_name] ** 2)
        late_v = rms(v_abs[late_mask])
        late_u = rms(u_abs[late_mask])
        early_v = rms(v_abs[early_mask])
        early_u = rms(u_abs[early_mask])
        rows.append(
            {
                "point": label,
                "early_rms_viscous": early_v,
                "early_rms_undamped": early_u,
                "late_rms_viscous": late_v,
                "late_rms_undamped": late_u,
                "late_reduction_percent": 100.0 * (1.0 - late_v / late_u),
            }
        )

    summary = BASE / "boundary_2d_summary.csv"
    with summary.open("w") as f:
        f.write(
            "point,early_rms_viscous,early_rms_undamped,late_rms_viscous,"
            "late_rms_undamped,late_reduction_percent\n"
        )
        for row in rows:
            f.write(
                f"{row['point']},{row['early_rms_viscous']:.8e},"
                f"{row['early_rms_undamped']:.8e},{row['late_rms_viscous']:.8e},"
                f"{row['late_rms_undamped']:.8e},{row['late_reduction_percent']:.3f}\n"
            )

    snapshot_step = 30000
    snapshot_time = 3.0
    snap_v = load_snapshot(visc_dir, snapshot_step)
    snap_u = load_snapshot(undamped_dir, snapshot_step)
    amag_v = np.sqrt(snap_v["ax_absolute"] ** 2 + snap_v["ay"] ** 2)
    amag_u = np.sqrt(snap_u["ax_absolute"] ** 2 + snap_u["ay"] ** 2)
    common_vmax = np.percentile(np.r_[amag_u, amag_v], 99.5)
    field_levels = np.linspace(0.0, common_vmax, 25)

    fig = plt.figure(figsize=(12.0, 7.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 0.72])
    axes = [
        fig.add_subplot(gs[0, 0]),
        fig.add_subplot(gs[0, 1]),
        fig.add_subplot(gs[1, :]),
    ]

    cmap = "viridis"
    for ax, snap, amag, title in [
        (axes[0], snap_u, amag_u, f"(a) Undamped field, t = {snapshot_time:.1f} s"),
        (axes[1], snap_v, amag_v, f"(b) Viscous field, t = {snapshot_time:.1f} s"),
    ]:
        tri = mtri.Triangulation(snap["x"], snap["y"])
        cf = ax.tricontourf(tri, amag, levels=field_levels, cmap=cmap, extend="max")
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(title)
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m)")
        ax.set_xlim(-30, 30)
        ax.set_ylim(-25, 25)
        fig.colorbar(cf, ax=ax, label=r"$|a|$ (m/s$^2$)")

    ax_name, ay_name = series["P4"]
    axes[2].plot(
        t,
        np.sqrt(undamped[ax_name] ** 2 + undamped[ay_name] ** 2),
        label="undamped",
        lw=1.2,
        color="#d95f02",
    )
    axes[2].plot(
        t,
        np.sqrt(visc[ax_name] ** 2 + visc[ay_name] ** 2),
        label="viscous",
        lw=1.2,
        color="#1b9e77",
    )
    axes[2].axvspan(2.5, 6.0, color="0.85", alpha=0.35, label="late-time window")
    axes[2].set_title("(c) Representative response at P4")
    axes[2].set_xlabel("Time (s)")
    axes[2].set_ylabel(r"$|a|$ (m/s$^2$)")
    axes[2].legend(frameon=False, ncol=3)
    axes[2].grid(True, alpha=0.25)

    fig_path = OUT / "20_boundary_2d_validation.png"
    fig.savefig(fig_path, dpi=240)
    plt.close(fig)

    print(summary)
    print(fig_path)
    for row in rows:
        print(
            f"{row['point']}: late RMS viscous={row['late_rms_viscous']:.4e}, "
            f"undamped={row['late_rms_undamped']:.4e}, "
            f"reduction={row['late_reduction_percent']:.1f}%"
        )


if __name__ == "__main__":
    main()

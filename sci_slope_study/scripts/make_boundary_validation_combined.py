from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
from plot_style import PALETTE, apply_paper_style, compact_legend, polish_axes, scientific_colorbar


ROOT = Path(__file__).resolve().parents[1]
VAL1D = ROOT / "validation" / "boundary_1d"
VAL2D = ROOT / "results" / "boundary_2d_validation"
OUT = ROOT / "results" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def load_csv(path):
    return np.genfromtxt(path, delimiter=",", names=True)


def main():
    apply_paper_style()
    # One-dimensional normal-incidence check.
    c = (24.4e9 / 2480.0) ** 0.5
    t0 = 0.02
    xs, xp, length = 100.25, 350.25, 500.0
    t_inc = t0 + (xp - xs) / c
    t_ref = t0 + ((length - xs) + (length - xp)) / c
    half_window = 0.025
    reflecting = load_csv(VAL1D / "reflecting" / "probe.csv")
    absorbing = load_csv(VAL1D / "absorbing" / "probe.csv")

    # Two-dimensional homogeneous slope-domain check.
    visc_dir = VAL2D / "2d_viscous"
    undamped_dir = VAL2D / "2d_undamped"
    visc = load_csv(visc_dir / "monitors_face.csv")
    undamped = load_csv(undamped_dir / "monitors_face.csv")
    t = visc["time"]
    snap_v = load_csv(visc_dir / "snapshot_030000.csv")
    snap_u = load_csv(undamped_dir / "snapshot_030000.csv")
    amag_v = np.sqrt(snap_v["ax_absolute"] ** 2 + snap_v["ay"] ** 2)
    amag_u = np.sqrt(snap_u["ax_absolute"] ** 2 + snap_u["ay"] ** 2)
    vmax = np.percentile(np.r_[amag_u, amag_v], 99.5)
    levels = np.linspace(0.0, vmax, 25)

    fig = plt.figure(figsize=(11.2, 7.0), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[0.78, 1.0])
    ax1d = fig.add_subplot(gs[0, 0])
    ax_p4 = fig.add_subplot(gs[0, 1])
    ax_u = fig.add_subplot(gs[1, 0])
    ax_v = fig.add_subplot(gs[1, 1])

    ax1d.plot(
        reflecting["time"],
        reflecting["probe_v"],
        lw=1.25,
        color=PALETTE["orange"],
        label="undamped right boundary",
    )
    ax1d.plot(
        absorbing["time"],
        absorbing["probe_v"],
        lw=1.25,
        color=PALETTE["green"],
        label="viscous right boundary",
    )
    ax1d.axvspan(t_inc - half_window, t_inc + half_window, color="green", alpha=0.10)
    ax1d.axvspan(t_ref - half_window, t_ref + half_window, color="red", alpha=0.08)
    ax1d.set_title("(a) One-dimensional boundary-reflection check")
    ax1d.set_xlabel("Time (s)")
    ax1d.set_ylabel("Probe velocity (m/s)")
    ax1d.set_xlim(0.06, 0.23)
    compact_legend(ax1d, loc="upper right")
    polish_axes(ax1d)

    contour = None
    for ax, snap, amag, title in [
        (ax_u, snap_u, amag_u, "(c) Undamped field, t = 3.0 s"),
        (ax_v, snap_v, amag_v, "(d) Viscous field, t = 3.0 s"),
    ]:
        tri = mtri.Triangulation(snap["x"], snap["y"])
        contour = ax.tricontourf(tri, amag, levels=levels, cmap="viridis", extend="max")
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(title)
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m)")
        ax.set_xlim(-30, 30)
        ax.set_ylim(-25, 25)
    cbar = fig.colorbar(contour, ax=[ax_u, ax_v], shrink=0.88, label=r"$|a|$ (m/s$^2$)")
    scientific_colorbar(cbar)

    ax_name, ay_name = "ax4", "ay4"
    ax_p4.plot(
        t,
        np.sqrt(undamped[ax_name] ** 2 + undamped[ay_name] ** 2),
        label="undamped",
        lw=1.2,
        color=PALETTE["orange"],
    )
    ax_p4.plot(
        t,
        np.sqrt(visc[ax_name] ** 2 + visc[ay_name] ** 2),
        label="viscous",
        lw=1.2,
        color=PALETTE["green"],
    )
    ax_p4.axvspan(1.0, 2.2, color="0.85", alpha=0.35, label="late response")
    ax_p4.set_title("(b) Representative two-dimensional response at P4")
    ax_p4.set_xlabel("Time (s)")
    ax_p4.set_ylabel(r"$|a|$ (m/s$^2$)")
    ax_p4.set_xlim(0.45, 2.2)
    compact_legend(ax_p4, loc="upper right")
    polish_axes(ax_p4)

    out = OUT / "01_boundary_validation_combined.png"
    fig.savefig(out, dpi=240)
    plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator, ScalarFormatter
from cycler import cycler


PALETTE = {
    "blue": "#1f77b4",
    "orange": "#d95f02",
    "green": "#1b9e77",
    "purple": "#7570b3",
    "red": "#d62728",
    "gray": "#4d4d4d",
    "black": "#111111",
}


def apply_paper_style():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.8,
            "ytick.labelsize": 8.8,
            "legend.fontsize": 8.6,
            "figure.dpi": 120,
            "savefig.dpi": 300,
            "axes.linewidth": 0.8,
            "grid.linewidth": 0.5,
            "lines.linewidth": 1.45,
            "lines.markersize": 4.2,
            "axes.prop_cycle": cycler(
                color=[
                    PALETTE["blue"],
                    PALETTE["orange"],
                    PALETTE["green"],
                    PALETTE["purple"],
                    PALETTE["red"],
                    PALETTE["gray"],
                ]
            ),
        }
    )


def polish_axes(ax, grid=True):
    if grid:
        ax.grid(True, alpha=0.22)
    ax.tick_params(direction="out", length=3.2, width=0.8)
    for spine in ax.spines.values():
        spine.set_linewidth(0.8)


def compact_legend(ax, **kwargs):
    defaults = {"frameon": False, "handlelength": 2.0, "borderpad": 0.2, "labelspacing": 0.25}
    defaults.update(kwargs)
    return ax.legend(**defaults)


def scientific_colorbar(cbar):
    formatter = ScalarFormatter(useMathText=True)
    formatter.set_powerlimits((-2, 2))
    cbar.formatter = formatter
    cbar.locator = MaxNLocator(nbins=5)
    cbar.update_ticks()
    cbar.ax.tick_params(length=3.0, width=0.8)


def add_slope_face_inset(ax, bounds):
    """Add a compact slope schematic identifying slope-face points P1--P6."""
    inset = ax.inset_axes(bounds)
    outline_x = np.array([-30.0, 30.0, 30.0, 10.0, 0.0, -30.0, -30.0])
    outline_y = np.array([-25.0, -25.0, -15.0, -15.0, 25.0, 25.0, -25.0])
    face_x = np.array([9.75, 7.75, 5.75, 3.75, 1.75, -0.25])
    face_y = np.array([-14.75, -6.75, 1.25, 9.25, 17.25, 24.75])

    inset.fill(outline_x, outline_y, color="#eeeeee", ec="0.25", lw=0.8, zorder=0)
    inset.plot([10.0, 0.0], [-15.0, 25.0], color=PALETTE["orange"], lw=2.0, zorder=2)
    inset.scatter(
        face_x,
        face_y,
        s=14,
        color=PALETTE["blue"],
        edgecolor="white",
        linewidth=0.4,
        zorder=3,
    )
    for i, (x, y) in enumerate(zip(face_x, face_y), start=1):
        inset.text(x + 2.0, y, f"P{i}", fontsize=6.4, va="center", ha="left")

    inset.set_xlim(-32, 32)
    inset.set_ylim(-27, 28)
    inset.set_aspect("equal", adjustable="box")
    inset.set_xticks([])
    inset.set_yticks([])
    inset.set_title("Slope-face points", fontsize=7.0, pad=1.5)
    inset.set_facecolor("white")
    for spine in inset.spines.values():
        spine.set_color("0.45")
        spine.set_linewidth(0.7)
    return inset

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle

from plot_style import PALETTE, apply_paper_style


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "output" / "sci_manuscript" / "figures"
apply_paper_style()

fig, ax = plt.subplots(figsize=(8.6, 4.7))
ax.set_aspect("equal")
ax.set_xlim(-35, 37)
ax.set_ylim(-30, 31)
ax.axis("off")

# Domain outline used in the simulations.
outline = np.array(
    [
        [-30.0, -25.0],
        [30.0, -25.0],
        [30.0, -15.0],
        [10.0, -15.0],
        [0.0, 25.0],
        [-30.0, 25.0],
    ]
)
ax.add_patch(
    Polygon(
        outline,
        closed=True,
        facecolor="#f2f2f2",
        edgecolor="#333333",
        linewidth=1.2,
        zorder=1,
    )
)

# Free boundaries.
ax.plot([-30, 0, 10, 30], [25, 25, -15, -15], color=PALETTE["green"], lw=2.2, zorder=3)
ax.text(-13.0, 27.8, "traction-free ground surface", color=PALETTE["green"], fontsize=9.2, ha="center")
ax.text(15.0, -12.3, "traction-free slope face", color=PALETTE["green"], fontsize=9.2, rotation=-76, ha="center")

# Absorbing boundaries.
abs_color = PALETTE["blue"]
ax.plot([-30, 30], [-25, -25], color=abs_color, lw=3.0, zorder=4)
ax.plot([-30, -30], [-25, 25], color=abs_color, lw=3.0, zorder=4)
ax.plot([30, 30], [-25, -15], color=abs_color, lw=3.0, zorder=4)

# Dashpot symbols along the absorbing boundaries.
def dashpot_vertical(x, y, direction=1):
    ax.plot([x, x], [y, y + 1.8 * direction], color=abs_color, lw=0.9)
    ax.add_patch(Rectangle((x - 1.0, y + 1.8 * direction), 2.0, 1.2 * direction, fill=False, ec=abs_color, lw=0.9))
    ax.plot([x, x], [y + 3.0 * direction, y + 4.2 * direction], color=abs_color, lw=0.9)


def dashpot_horizontal(x, y, direction=1):
    ax.plot([x, x + 1.8 * direction], [y, y], color=abs_color, lw=0.9)
    ax.add_patch(Rectangle((x + 1.8 * direction, y - 1.0), 1.2 * direction, 2.0, fill=False, ec=abs_color, lw=0.9))
    ax.plot([x + 3.0 * direction, x + 4.2 * direction], [y, y], color=abs_color, lw=0.9)


for x in np.linspace(-22, 22, 6):
    dashpot_vertical(x, -27.8, direction=1)
for y in np.linspace(-17, 17, 5):
    dashpot_horizontal(-33.0, y, direction=1)
for y in np.linspace(-22, -18, 2):
    dashpot_horizontal(33.0, y, direction=-1)

ax.text(0, -29.0, "viscous absorbing boundary:  t = -c v", color=abs_color, fontsize=9.5, ha="center")
ax.text(-34.2, 1.0, "absorbing\nside", color=abs_color, fontsize=8.8, ha="center", rotation=90)
ax.text(34.2, -20.0, "absorbing\nside", color=abs_color, fontsize=8.8, ha="center", rotation=90)

# Input motion and outgoing wave paths.
for start, end in [
    ((-19.0, -20.5), (9.0, -20.5)),
    ((-20.0, -7.5), (7.0, -7.5)),
    ((-21.0, 5.5), (-2.0, 5.5)),
]:
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=15,
            color=PALETTE["orange"],
            lw=1.55,
            zorder=5,
        )
    )
ax.text(
    -7.0,
    -14.8,
    r"ground acceleration history, $a_g$",
    color=PALETTE["orange"],
    fontsize=8.9,
    ha="center",
)

wave_color = "#777777"
wave_center = (-9.0, 2.2)
for width, height, theta1, theta2 in [
    (12, 9, 205, 335),
    (19, 15, 205, 335),
    (27, 22, 205, 335),
]:
    ax.add_patch(
        Arc(
            wave_center,
            width,
            height,
            theta1=theta1,
            theta2=theta2,
            color=wave_color,
            lw=1.0,
            linestyle="--",
            alpha=0.7,
            zorder=2,
        )
    )
for end, rad in [
    ((-29.0, 8.0), 0.08),
    ((-7.5, -24.0), -0.03),
    ((28.8, -19.0), -0.12),
]:
    ax.add_patch(
        FancyArrowPatch(
            wave_center,
            end,
            arrowstyle="->",
            mutation_scale=11,
            color=wave_color,
            lw=1.1,
            linestyle="--",
            connectionstyle=f"arc3,rad={rad}",
            zorder=2,
        )
    )
ax.text(-9.0, 8.2, "outgoing waves", color=wave_color, fontsize=8.8, ha="center")

# Monitoring points.
face_x = np.array([9.75, 7.75, 5.75, 3.75, 1.75, -0.25])
face_y = np.array([-14.75, -6.75, 1.25, 9.25, 17.25, 24.75])
ax.scatter(face_x, face_y, s=24, color=PALETTE["red"], edgecolor="white", linewidth=0.5, zorder=6)
for i, (x, y) in enumerate(zip(face_x, face_y), start=1):
    ax.text(x + 1.4, y + 0.4, f"P{i}", fontsize=7.2, color=PALETTE["red"], va="center")
ax.text(5.9, 14.6, "slope-face\nmonitoring points", color=PALETTE["red"], fontsize=8.7, ha="left")

OUT.mkdir(parents=True, exist_ok=True)
target = OUT / "02_absorbing_boundary_schematic.png"
fig.savefig(target, dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print(target)

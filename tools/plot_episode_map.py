"""Visualize a Thaw episode map: zones, routes, thaw gates, resource types.

Current use: design-time sketching for the new 4-agent 36k-tick config
(11 zones, interconnected). Zone/route data is hardcoded below; once the
TOML lands we can switch to parsing it via config_feasibility.load_episode.

Run: python3 tools/plot_episode_map.py
Output: /tmp/map_interconnected.png
"""

import math
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ---- Map data (matches the sketch in a local plan note)

# (zone_id, x, y, thaw_gate, [resource_types], label)
# resource_types: T=thermal (geothermal_ore), P=power (cryo_crystal), B=biofilter (xenoflora)
ZONES = [
    (0,    0,    0,   0.0, [],          "Base"),
    (1,    0,   85,   0.0, ["T"],       "N inner"),
    (2,   85,   -5,   0.0, ["P", "B"],  "E inner (combo)"),
    (3,   -5,  -85,   0.0, ["B", "T"],  "S inner (combo)"),
    (4,  -85,   10,   0.0, ["B"],       "W inner"),
    (5, -140,  115,   0.3, ["P", "B"],  "NW mid"),
    (6,  135,  120,   0.3, ["P", "B"],  "NE mid (P always)"),
    (7, -150, -100,   0.3, ["T", "B"],  "SW mid"),
    (8,  145, -105,   0.3, ["P", "B"],  "SE mid"),
    (9,   15, -225,   0.5, ["T"],       "Far S (rich)"),
    (10, -10,  220,   0.7, ["P"],       "Far N (rich)"),
]

# (zone_a, zone_b)
ROUTES = [
    # Spokes from Base
    (0, 1), (0, 2), (0, 3), (0, 4),
    # Inner ring
    (1, 2), (2, 3), (3, 4), (4, 1),
    # Inner-to-mid direct
    (1, 5), (2, 6), (4, 7), (3, 8),
    # Inner-to-mid diagonal (each mid reachable via 2 different inners)
    (4, 5), (1, 6), (3, 7), (2, 8),
    # Far spokes
    (3, 9), (1, 10),
    # Far backups (redundant paths to far zones for flood-tolerance)
    (7, 9), (5, 10),
]

# Lane -> colour
LANE_COLOUR = {"T": "#e15759", "P": "#4e79a7", "B": "#59a14f"}
LANE_NAME = {"T": "Thermal", "P": "Power", "B": "Biofilter"}


def euclid(a, b):
    dx, dy = a[1] - b[1], a[2] - b[2]
    return math.sqrt(dx * dx + dy * dy)


def draw_wedge(ax, cx, cy, r, theta_deg_start, theta_deg_end, color):
    w = mpatches.Wedge(
        (cx, cy), r, theta_deg_start, theta_deg_end,
        facecolor=color, edgecolor="black", linewidth=0.8, alpha=0.85,
    )
    ax.add_patch(w)


def main():
    fig, ax = plt.subplots(figsize=(11, 11))
    by_id = {z[0]: z for z in ZONES}

    # Draw routes first (behind zones)
    for a, b in ROUTES:
        za, zb = by_id[a], by_id[b]
        d = euclid(za, zb)
        ax.plot([za[1], zb[1]], [za[2], zb[2]], color="#bbbbbb", linewidth=1.4, zorder=1)
        mx, my = (za[1] + zb[1]) / 2, (za[2] + zb[2]) / 2
        ax.text(mx, my, f"{d:.0f}", fontsize=7, color="#444",
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8),
                zorder=2)

    # Draw zones as colored circles / half-and-half wedges
    zone_radius = 14
    for z in ZONES:
        zid, x, y, thaw, resources, label = z
        if not resources:  # base
            circ = mpatches.Circle((x, y), zone_radius, facecolor="#444444",
                                   edgecolor="black", linewidth=1.2, zorder=3)
            ax.add_patch(circ)
        elif len(resources) == 1:
            color = LANE_COLOUR[resources[0]]
            circ = mpatches.Circle((x, y), zone_radius, facecolor=color,
                                   edgecolor="black", linewidth=1.0, zorder=3, alpha=0.9)
            ax.add_patch(circ)
        else:  # combo: split into wedges
            n = len(resources)
            for i, r in enumerate(resources):
                draw_wedge(ax, x, y, zone_radius, i * 360 / n, (i + 1) * 360 / n,
                           LANE_COLOUR[r])

        # Zone id inside the circle
        ax.text(x, y, f"Z{zid}", fontsize=10, fontweight="bold", color="white",
                ha="center", va="center", zorder=4)

        # Label below
        ax.text(x, y - zone_radius - 8, label, fontsize=8, ha="center", va="top",
                color="black", zorder=4)

        # Thaw gate annotation above
        if thaw > 0:
            ax.text(x, y + zone_radius + 4, f"thaw ≥ {thaw:.1f}",
                    fontsize=8, ha="center", va="bottom",
                    color="#aa5500", fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.18", fc="#fff3cc", ec="#aa5500",
                             linewidth=0.6),
                    zorder=4)

    # Legend
    handles = [
        mpatches.Patch(facecolor="#444444", edgecolor="black", label="Base / outpost"),
        mpatches.Patch(facecolor=LANE_COLOUR["T"], edgecolor="black", label="Thermal (geothermal_ore)"),
        mpatches.Patch(facecolor=LANE_COLOUR["P"], edgecolor="black", label="Power (cryo_crystal)"),
        mpatches.Patch(facecolor=LANE_COLOUR["B"], edgecolor="black", label="Biofilter (xenoflora_sample)"),
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=9, framealpha=0.95)

    # Summary stats
    lengths = [euclid(by_id[a], by_id[b]) for a, b in ROUTES]
    stats = (
        f"Zones: {len(ZONES)}  |  Routes: {len(ROUTES)}  |  "
        f"Route length min/mean/max: {min(lengths):.0f} / "
        f"{sum(lengths)/len(lengths):.0f} / {max(lengths):.0f}"
    )
    ax.text(0.5, 0.01, stats, transform=ax.transAxes, fontsize=9,
            ha="center", va="bottom",
            bbox=dict(boxstyle="round,pad=0.3", fc="#f0f0f0", ec="#999"))

    ax.set_title("route_interconnected: 4 agents, 36k ticks, 11 zones", fontsize=12)
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.3)

    # Pad view slightly beyond the farthest zone
    xs = [z[1] for z in ZONES]; ys = [z[2] for z in ZONES]
    pad = 40
    ax.set_xlim(min(xs) - pad, max(xs) + pad)
    ax.set_ylim(min(ys) - pad, max(ys) + pad)

    out = "/tmp/map_interconnected.png"
    plt.tight_layout()
    plt.savefig(out, dpi=140, bbox_inches="tight")
    print(f"Saved {out}")
    print(stats)


if __name__ == "__main__":
    main()

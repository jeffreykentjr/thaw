"""Plot agent traces from a dp_replay_agent.py JSONL log.

Usage:
  python3 tools/plot_agent_traces.py --jsonl /tmp/replay_interconnected.jsonl \\
      --out-dir /tmp/replay_plots/

Reads structured per-tick records emitted by dp_replay_agent's
`--jsonl-log PATH` flag and renders four plots:

  1. energy.png       -- per-agent energy over time (4 stacked subplots)
  2. buffers.png      -- thermal/power/biofilter buffers over time
  3. positions.png    -- agent paths overlaid on a 2D position plot
                          (color = agent, marker = round_idx for context)
  4. action_ribbon.png -- per-agent timeline colored by action_dispatched
                           (one row per agent, x = tick)

Each plot uses matplotlib only; no extra deps.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


# Color palette for action types in the ribbon plot.
ACTION_COLOR = {
    "move_to":   "#4e79a7",
    "move":      "#4e79a7",
    "gather":    "#f28e2b",
    "process":   "#9c755f",
    "deposit":   "#59a14f",
    "noop":      "#bbbbbb",
    "repel":     "#e15759",
    "send_message": "#b07aa1",
}
AGENT_COLORS = ["#e15759", "#4e79a7", "#59a14f", "#f28e2b"]


def load_jsonl(path: Path) -> list[dict]:
    records: list[dict] = []
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                print(f"warn: skipping malformed line: {e}", file=sys.stderr)
    print(f"Loaded {len(records)} records from {path}", file=sys.stderr)
    return records


def group_by_agent(records: list[dict]) -> dict[int, list[dict]]:
    by_agent: dict[int, list[dict]] = defaultdict(list)
    for r in records:
        by_agent[r["agent_id"]].append(r)
    for aid in by_agent:
        by_agent[aid].sort(key=lambda r: r["tick"])
    return dict(by_agent)


def plot_energy(by_agent: dict[int, list[dict]], out: Path) -> None:
    """Per-agent energy timeline. One subplot per agent."""
    n = len(by_agent)
    fig, axes = plt.subplots(n, 1, figsize=(14, 2.6 * n), sharex=True)
    if n == 1:
        axes = [axes]
    for i, aid in enumerate(sorted(by_agent)):
        ticks = [r["tick"] for r in by_agent[aid] if r["self_state"].get("energy") is not None]
        energy = [r["self_state"]["energy"] for r in by_agent[aid] if r["self_state"].get("energy") is not None]
        axes[i].plot(ticks, energy, color=AGENT_COLORS[aid % len(AGENT_COLORS)], linewidth=0.7)
        axes[i].axhline(y=20, color="#aa5500", linestyle=":", linewidth=0.6, alpha=0.6,
                        label="exhaustion recovery threshold (20)")
        axes[i].axhline(y=0, color="#cc0000", linestyle="-", linewidth=0.6, alpha=0.4)
        axes[i].set_ylabel(f"agent {aid}\nenergy", fontsize=9)
        axes[i].set_ylim(-5, 110)
        axes[i].grid(True, alpha=0.3)
        axes[i].legend(loc="lower right", fontsize=7)
    axes[-1].set_xlabel("sim tick")
    fig.suptitle(f"Agent energy over time", fontsize=11)
    fig.tight_layout()
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Wrote {out}")


def _lane_buffer(record: dict, lane: str):
    """Read a lane's buffer value across both old and new JSONL schemas.

    Old schema: top-level `buffers: {thermal, power, biofilter}` (numbers).
    New schema: `base_status: {thermal: {buffer, ...}, power: {...}, ...}`.
    """
    bs = record.get("base_status")
    if isinstance(bs, dict):
        sub = bs.get(lane)
        if isinstance(sub, dict):
            return sub.get("buffer")
    bufs = record.get("buffers") or {}
    return bufs.get(lane)


def plot_buffers(records: list[dict], out: Path) -> None:
    """Thermal/Power/Biofilter buffer over time -- shared across agents.

    Records from any agent should give the same buffer levels at a given
    tick (buffers are global). We pick agent 0's records as a stable
    sampler.
    """
    a0 = [r for r in records if r["agent_id"] == 0
          and _lane_buffer(r, "thermal") is not None]
    a0.sort(key=lambda r: r["tick"])
    ticks = [r["tick"] for r in a0]
    fig, ax = plt.subplots(figsize=(14, 5))
    for lane, color in [("thermal", "#e15759"), ("power", "#4e79a7"), ("biofilter", "#59a14f")]:
        vals = [_lane_buffer(r, lane) for r in a0]
        ax.plot(ticks, vals, color=color, linewidth=0.9, label=lane.capitalize())
    ax.axhline(y=0, color="#cc0000", linestyle="-", linewidth=0.5, alpha=0.4)
    ax.set_xlabel("sim tick")
    ax.set_ylabel("buffer units")
    ax.set_title("Outpost subsystem buffers over time")
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Wrote {out}")


def plot_positions(by_agent: dict[int, list[dict]], out: Path) -> None:
    """Per-agent path traces in 2D position space, colored by tick fraction."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 14))
    axes = axes.flatten()
    for i, aid in enumerate(sorted(by_agent)):
        ax = axes[i]
        records = [r for r in by_agent[aid]
                   if r["self_state"].get("position") is not None]
        xs = [r["self_state"]["position"]["x"] for r in records]
        ys = [r["self_state"]["position"]["y"] for r in records]
        ticks = [r["tick"] for r in records]
        if ticks:
            sc = ax.scatter(xs, ys, c=ticks, cmap="viridis", s=2, alpha=0.6)
            cbar = fig.colorbar(sc, ax=ax)
            cbar.set_label("tick", fontsize=8)
        ax.scatter([0], [0], marker="*", s=200, color="black", label="outpost")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title(f"Agent {aid} path (n={len(xs)})")
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.3)
        ax.legend(loc="upper left", fontsize=8)
    fig.suptitle("Per-agent position traces over the run", fontsize=11)
    fig.tight_layout()
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Wrote {out}")


def plot_action_ribbon(by_agent: dict[int, list[dict]], out: Path) -> None:
    """One horizontal lane per agent. Each tick painted by action type.

    For dispatch records we use the action_dispatched. For obs_tick
    records (no dispatch) we paint a translucent stripe so the gap
    between dispatches is visible without dominating the plot.
    """
    n = len(by_agent)
    fig, ax = plt.subplots(figsize=(16, 0.6 * n + 1.5))
    height = 0.7
    seen_actions: set[str] = set()
    for i, aid in enumerate(sorted(by_agent)):
        y = i
        records = by_agent[aid]
        for r in records:
            tick = r["tick"]
            if r.get("event") == "dispatch":
                action = r.get("action_dispatched", "noop") or "noop"
                # Normalize move_to -> move for color matching
                action_color_key = action if action in ACTION_COLOR else action.split("_")[0]
                color = ACTION_COLOR.get(action_color_key, "#dddddd")
                seen_actions.add(action_color_key)
                # Draw a 1-tick-wide bar. Adjacent same-color ticks blend.
                ax.add_patch(plt.Rectangle(
                    (tick - 0.5, y - height / 2), 1, height,
                    facecolor=color, edgecolor="none",
                ))
        ax.text(-0.01, y, f"agent {aid}", ha="right", va="center",
                fontsize=10, transform=ax.get_yaxis_transform())
    ax.set_yticks(range(n))
    ax.set_yticklabels([])
    ax.set_ylim(-0.5, n - 0.5)
    if records:
        all_ticks = [r["tick"] for rec_list in by_agent.values() for r in rec_list]
        ax.set_xlim(min(all_ticks), max(all_ticks))
    ax.set_xlabel("sim tick")
    ax.set_title("Per-agent action ribbon (one row per agent, color = action_dispatched)")
    handles = [
        mpatches.Patch(facecolor=ACTION_COLOR[a], label=a)
        for a in sorted(seen_actions) if a in ACTION_COLOR
    ]
    ax.legend(handles=handles, loc="upper right", fontsize=8, ncol=len(handles))
    ax.grid(True, alpha=0.3, axis="x")
    fig.tight_layout()
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Wrote {out}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot agent traces from a dp_replay_agent JSONL log."
    )
    parser.add_argument("--jsonl", type=Path, required=True,
                        help="Path to JSONL log emitted by --jsonl-log.")
    parser.add_argument("--out-dir", type=Path, default=Path("/tmp/replay_plots"),
                        help="Directory to write PNGs into (created if missing).")
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    records = load_jsonl(args.jsonl)
    if not records:
        print("No records loaded; nothing to plot.", file=sys.stderr)
        sys.exit(1)
    by_agent = group_by_agent(records)
    plot_energy(by_agent, args.out_dir / "energy.png")
    plot_buffers(records, args.out_dir / "buffers.png")
    plot_positions(by_agent, args.out_dir / "positions.png")
    plot_action_ribbon(by_agent, args.out_dir / "action_ribbon.png")
    print(f"\nDone. Plots in {args.out_dir}/")


if __name__ == "__main__":
    main()

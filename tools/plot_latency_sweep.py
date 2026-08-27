#!/usr/bin/env python3
"""Plot the K x CoV x schedule_mode sweep produced by run_latency_sweep.py.

Reads summary.jsonl from a sweep directory and emits five figures:
  1. reward_vs_K.png       - total_reward vs K, faceted by episode, cv as
                             color, schedule_mode in title.
  2. throughput_vs_K.png   - mean_throughput vs K, same facets/coloring.
  3. survival_vs_K.png     - survival_ticks vs K, same facets/coloring.
  4. outcome_heatmap.png   - win/loss by (K, cv) per facet, cell label is
                             total_reward.
  5. cv_effect.png         - reward vs cv at fixed K, to show how much
                             jitter alone perturbs each cell.

Both reward and throughput are sim-authoritative now (post the dispatch-
time reward emission migration). Reward credits per-event values
(GATHER, PROCESS, DEPOSIT scaled by buffer-fraction, ACTION_FAILURE
penalty, INTERRUPT penalty); throughput counts deposits per tick.

Usage:
    python3 tools/plot_latency_sweep.py \\
        tools/runs/latency_sweep_20260430_135909/

Plots are saved next to summary.jsonl.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def _import_matplotlib():
    """Import matplotlib lazily so load_sweep and the label helpers stay
    usable (and unit-testable) without a plotting stack installed."""
    import matplotlib
    import matplotlib.colors
    import matplotlib.patches
    import matplotlib.pyplot as plt
    return matplotlib, plt


def load_sweep(sweep_dir: Path) -> pd.DataFrame:
    """Read summary.jsonl, flatten the result dict, return a DataFrame.

    When multiple seeds are present per (agent, episode, K, cv, mode) cell,
    the DataFrame retains all rows -- aggregation is done at plot time.
    """
    summary = sweep_dir / "summary.jsonl"
    if not summary.exists():
        raise FileNotFoundError(f"summary.jsonl not found in {sweep_dir}")
    rows = []
    with summary.open() as f:
        for line in f:
            rec = json.loads(line)
            base = {
                "agent": rec.get("agent"),
                "episode": rec.get("episode"),
                "K": rec.get("action_interval_ticks"),
                "cv": rec.get("action_interval_jitter_cv"),
                "mode": rec.get("schedule_mode") or "-",
                "seed": rec.get("seed"),
                "status": rec.get("status"),
                "elapsed_s": rec.get("elapsed_seconds"),
            }
            res = rec.get("result") or {}
            gate = res.get("gate")
            gate = gate if isinstance(gate, dict) else {}
            base.update({
                "outcome": res.get("outcome"),
                "survival_ticks": res.get("survival_ticks"),
                "total_reward": res.get("total_reward"),
                "mean_throughput": res.get("mean_throughput"),
                "rate_limit_skips": res.get("rate_limit_skips", 0),
                # Realized-cadence metrics (#184): the gate's max(1, round())
                # clamp means the requested (K, cv) is not what was actually
                # delivered, so figures must carry the realized values.
                # Records from before the gate instrumentation lack
                # result.gate and yield None here (handled at plot time).
                "realized_mean_gap": gate.get("realized_mean_gap"),
                "realized_cv": gate.get("realized_cv"),
                "missed_boundary_redraws": gate.get("missed_boundary_redraws"),
            })
            rows.append(base)
    df = pd.DataFrame(rows)
    # K and cv defaults for plotting.
    df["K"] = df["K"].fillna(0).astype(int)
    df["cv"] = df["cv"].fillna(0.0).astype(float)
    return df


def _aggregate_per_cell(sub: pd.DataFrame, metric: str
                        ) -> tuple[list[int], list[float], list[float], list[bool]]:
    """For one (agent, episode, mode, cv) facet, aggregate across seeds.

    Returns (Ks, mean, std, any_loss) sorted by K.
    """
    if sub.empty:
        return [], [], [], []
    grouped = sub.groupby("K")
    Ks = sorted(grouped.groups.keys())
    means: list[float] = []
    stds: list[float] = []
    any_loss: list[bool] = []
    for K in Ks:
        cell = grouped.get_group(K)
        values = cell[metric].dropna()
        means.append(float(values.mean()) if not values.empty else float("nan"))
        stds.append(float(values.std(ddof=0)) if len(values) > 1 else 0.0)
        any_loss.append((cell["outcome"] != "win").any())
    return Ks, means, stds, any_loss


def _facet_label(agent: str, episode: str, mode: str) -> str:
    if agent == "heuristic":
        return f"{agent} | {episode}"
    return f"{agent} | {episode} | {mode}"


def _facets(df: pd.DataFrame) -> list[tuple[str, str, str]]:
    """Yield distinct (agent, episode, mode) facets in stable order.

    Ordered so each EPISODE forms one row in the 2x3 plot grid:
    Row 1 = route_phased (18000-tick horizon).
    Row 2 = route_interconnected (36000-tick horizon).
    Within each row the columns are heuristic, dp_replay/first_feasible,
    dp_replay/exhaustive (3 columns).
    """
    seen: list[tuple[str, str, str]] = []
    episode_order = ("route_phased", "route_interconnected")
    column_specs = (
        ("heuristic", "-"),
        ("dp_replay", "first_feasible"),
        ("dp_replay", "exhaustive"),
    )
    for episode in episode_order:
        for agent, mode in column_specs:
            sub = df[(df["agent"] == agent) & (df["episode"] == episode)
                     & (df["mode"] == mode)]
            if not sub.empty:
                seen.append((agent, episode, mode))
    return seen


def _cv_palette(cvs: list[float]) -> dict[float, tuple]:
    matplotlib, _ = _import_matplotlib()
    cmap = matplotlib.colormaps.get_cmap("viridis")
    return {cv: cmap(i / max(1, len(cvs) - 1))
            for i, cv in enumerate(sorted(cvs))}


def _cv_labels(df: pd.DataFrame) -> dict[float, str]:
    """Legend labels per nominal cv, annotated with the realized jitter
    actually delivered (#184). The gate's max(1, round()) clamp means high
    nominal cv is not realized at small K, so the nominal number alone
    mislabels the condition. Realized cv is strongly K-dependent for the
    same reason, so the label shows the min-max range across K rather than
    a pooled mean (per-cell values are in the heatmap). Records without
    gate metadata (old sweeps) keep the plain nominal label."""
    labels = {}
    for cv in sorted(df["cv"].unique()):
        realized = df[df["cv"] == cv]["realized_cv"].dropna()
        if len(realized):
            lo, hi = realized.min(), realized.max()
            if f"{lo:.2f}" == f"{hi:.2f}":
                labels[cv] = f"cv={cv:g} (realized {lo:.2f})"
            else:
                labels[cv] = f"cv={cv:g} (realized {lo:.2f}-{hi:.2f})"
        else:
            labels[cv] = f"cv={cv:g}"
    return labels


def _plot_metric_vs_K(df: pd.DataFrame, out_path: Path, *, metric: str,
                      ylabel: str, title: str) -> None:
    _, plt = _import_matplotlib()
    facets = _facets(df)
    rows = 2  # one per episode (route_phased, route_interconnected)
    cols = 3  # heuristic, dp_replay/first_feasible, dp_replay/exhaustive
    fig, axes = plt.subplots(
        rows, cols, figsize=(5.0 * cols, 3.5 * rows),
        squeeze=False, sharex=True, sharey="row",
    )
    cvs = sorted(df["cv"].unique())
    palette = _cv_palette(cvs)
    cv_labels = _cv_labels(df)

    for idx, (agent, episode, mode) in enumerate(facets):
        ax = axes[idx // cols][idx % cols]
        sub = df[(df["agent"] == agent) & (df["episode"] == episode)
                 & (df["mode"] == mode) & (df["status"] == "ok")]
        for cv in cvs:
            cs = sub[sub["cv"] == cv]
            if cs.empty:
                continue
            Ks, means, stds, any_loss = _aggregate_per_cell(cs, metric)
            if not Ks:
                continue
            means_arr = np.asarray(means, dtype=float)
            stds_arr = np.asarray(stds, dtype=float)
            ax.plot(Ks, means_arr, "o-",
                    color=palette[cv], label=cv_labels[cv])
            if (stds_arr > 0).any():
                ax.fill_between(Ks, means_arr - stds_arr, means_arr + stds_arr,
                                color=palette[cv], alpha=0.18, linewidth=0)
            for K, m, lost in zip(Ks, means, any_loss):
                if lost:
                    ax.scatter([K], [m], marker="x", color="red", s=70, zorder=5)
        ax.set_title(_facet_label(agent, episode, mode), fontsize=10)
        ax.set_xlabel("K (requested action interval ticks)")
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.3)
    # Linear x-axis covering the active range; K=0 anchors the left.
    Ks_all = sorted(df["K"].unique())
    if Ks_all:
        x_lo = max(0, min(Ks_all) - 2)
        x_hi = max(Ks_all) + 5
        for r in range(rows):
            for c in range(cols):
                axes[r][c].set_xlim(x_lo, x_hi)
                axes[r][c].set_xticks([k for k in Ks_all if k >= 0])
    handles, labels = axes[0][0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="lower center",
                   ncol=len(cvs), frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(title, fontsize=12)
    fig.tight_layout(rect=(0.0, 0.03, 1.0, 0.97))
    fig.savefig(str(out_path), dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {out_path}")


def plot_reward_vs_K(df: pd.DataFrame, out_path: Path) -> None:
    _plot_metric_vs_K(
        df, out_path, metric="total_reward", ylabel="total reward",
        title="Total reward vs K (red x = loss/incomplete)",
    )


def plot_throughput_vs_K(df: pd.DataFrame, out_path: Path) -> None:
    _plot_metric_vs_K(
        df, out_path, metric="mean_throughput",
        ylabel="mean throughput (deposits / tick)",
        title="Mean throughput vs K (red x = loss/incomplete)",
    )


def plot_survival_vs_K(df: pd.DataFrame, out_path: Path) -> None:
    """Survival ticks vs K, faceted by episode (rows) and agent/mode (cols).

    Each row shares y so the cliff after K_max is visible at the same
    scale across columns. Episode horizon is marked as a dashed line.
    """
    _, plt = _import_matplotlib()
    facets = _facets(df)
    rows = 2
    cols = 3
    fig, axes = plt.subplots(
        rows, cols, figsize=(5.0 * cols, 3.5 * rows),
        squeeze=False, sharex=True, sharey="row",
    )
    cvs = sorted(df["cv"].unique())
    palette = _cv_palette(cvs)
    cv_labels = _cv_labels(df)

    for idx, (agent, episode, mode) in enumerate(facets):
        ax = axes[idx // cols][idx % cols]
        sub = df[(df["agent"] == agent) & (df["episode"] == episode)
                 & (df["mode"] == mode) & (df["status"] == "ok")]
        for cv in cvs:
            cs = sub[sub["cv"] == cv]
            if cs.empty:
                continue
            Ks, means, stds, any_loss = _aggregate_per_cell(cs, "survival_ticks")
            if not Ks:
                continue
            means_arr = np.asarray(means, dtype=float)
            stds_arr = np.asarray(stds, dtype=float)
            ax.plot(Ks, means_arr, "o-", color=palette[cv],
                    label=cv_labels[cv])
            if (stds_arr > 0).any():
                ax.fill_between(Ks, means_arr - stds_arr, means_arr + stds_arr,
                                color=palette[cv], alpha=0.18, linewidth=0)
        if not sub.empty:
            wins = sub[sub["outcome"] == "win"]
            if not wins.empty:
                horizon = int(wins["survival_ticks"].max())
                ax.axhline(horizon, color="gray", linestyle=":", alpha=0.6,
                           label=f"horizon ({horizon})")
        ax.set_title(_facet_label(agent, episode, mode), fontsize=10)
        ax.set_xlabel("K (requested action interval ticks)")
        ax.set_ylabel("survival ticks")
        ax.grid(alpha=0.3)
    Ks_all = sorted(df["K"].unique())
    if Ks_all:
        x_lo = max(0, min(Ks_all) - 2)
        x_hi = max(Ks_all) + 5
        for r in range(rows):
            for c in range(cols):
                axes[r][c].set_xlim(x_lo, x_hi)
                axes[r][c].set_xticks([k for k in Ks_all if k >= 0])
    handles, labels = axes[0][0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="lower center",
                   ncol=len(cvs) + 1, frameon=False,
                   bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("Survival ticks vs K", fontsize=12)
    fig.tight_layout(rect=(0.0, 0.03, 1.0, 0.97))
    fig.savefig(str(out_path), dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {out_path}")


def plot_outcome_heatmap(df: pd.DataFrame, out_path: Path) -> None:
    """One heatmap per (agent, episode, mode); cells are K x cv.

    Layout: one episode per row (route_phased on top, route_interconnected
    on bottom), 3 columns (heuristic, dp_replay/first_feasible,
    dp_replay/exhaustive).
    """
    matplotlib, plt = _import_matplotlib()
    facets = _facets(df)
    rows = 2
    cols = 3
    fig, axes = plt.subplots(rows, cols, figsize=(5.0 * cols, 3.5 * rows),
                             squeeze=False)
    Ks = sorted(df["K"].unique())
    cvs = sorted(df["cv"].unique())

    # Encode outcomes: win=2, incomplete=1, loss=0
    code = {"win": 2, "incomplete": 1, "loss": 0}
    cmap_levels = ["#d62728", "#ff7f0e", "#2ca02c"]
    cmap = matplotlib.colors.ListedColormap(cmap_levels)

    for idx, (agent, episode, mode) in enumerate(facets):
        ax = axes[idx // cols][idx % cols]
        sub = df[(df["agent"] == agent) & (df["episode"] == episode)
                 & (df["mode"] == mode) & (df["status"] == "ok")]
        grid = np.full((len(cvs), len(Ks)), np.nan)
        # Aggregate across seeds: cell color = "win" if ALL seeds won;
        # "incomplete" if some won + some not; "loss" if no seeds won.
        for cv in cvs:
            for K in Ks:
                cell = sub[(sub["cv"] == cv) & (sub["K"] == K)]
                if cell.empty:
                    continue
                outcomes = cell["outcome"].tolist()
                wins = sum(1 for o in outcomes if o == "win")
                if wins == len(outcomes):
                    code_val = code["win"]
                elif wins == 0:
                    code_val = code["loss"]
                else:
                    code_val = code["incomplete"]
                grid[cvs.index(cv), Ks.index(K)] = code_val

        ax.imshow(grid, cmap=cmap, vmin=0, vmax=2, aspect="auto",
                  origin="lower")
        # Annotate each cell with mean(total_reward) over seeds; a second
        # line shows wins/total when not unanimous; a final line carries
        # the realized cadence (#184): g = realized mean gap in ticks,
        # mb = missed-boundary redraws summed over seeds. Cells from old
        # records without gate metadata omit that line.
        for i, cv in enumerate(cvs):
            for j, K in enumerate(Ks):
                cell = sub[(sub["cv"] == cv) & (sub["K"] == K)]
                if cell.empty:
                    continue
                rew = cell["total_reward"].mean()
                if pd.isna(rew):
                    continue
                outcomes = cell["outcome"].tolist()
                wins = sum(1 for o in outcomes if o == "win")
                label = f"{rew:.1f}"
                if 0 < wins < len(outcomes):
                    label += f"\n{wins}/{len(outcomes)}w"
                realized = cell["realized_mean_gap"].dropna()
                if len(realized):
                    label += f"\ng={realized.mean():.1f}"
                    missed = cell["missed_boundary_redraws"].dropna()
                    if len(missed):
                        label += f" mb={missed.sum():.0f}"
                ax.text(j, i, label, ha="center", va="center",
                        fontsize=7, color="white")
        ax.set_xticks(range(len(Ks)))
        ax.set_xticklabels(Ks)
        ax.set_yticks(range(len(cvs)))
        ax.set_yticklabels([f"{cv:g}" for cv in cvs])
        ax.set_xlabel("K (requested)")
        ax.set_ylabel("cv (nominal)")
        ax.set_title(_facet_label(agent, episode, mode), fontsize=10)
    for j in range(len(facets), rows * cols):
        axes[j // cols][j % cols].set_visible(False)

    # Legend for outcome colors.
    
    legend_handles = [
        matplotlib.patches.Patch(color=cmap_levels[2], label="win"),
        matplotlib.patches.Patch(color=cmap_levels[1], label="incomplete"),
        matplotlib.patches.Patch(color=cmap_levels[0], label="loss"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=3,
               frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle(
        "Outcome heatmap (cell: total_reward; g = realized mean gap ticks, "
        "mb = missed boundary redraws)",
        fontsize=12,
    )
    fig.tight_layout(rect=(0.0, 0.03, 1.0, 0.97))
    fig.savefig(str(out_path), dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {out_path}")


def plot_cv_effect(df: pd.DataFrame, out_path: Path) -> None:
    """One subplot per K (only Ks where any facet wins); reward vs cv."""
    matplotlib, plt = _import_matplotlib()
    facets = _facets(df)
    Ks = sorted(df["K"].unique())
    # Only include Ks where at least one facet won, to focus the view.
    interesting_Ks = []
    for K in Ks:
        if (df[(df["K"] == K) & (df["status"] == "ok")
               & (df["outcome"] == "win")]).empty:
            continue
        interesting_Ks.append(K)

    n = len(interesting_Ks)
    if n == 0:
        print(f"  skipping cv_effect: no winning runs found")
        return
    cols = min(4, n)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(4.0 * cols, 3.0 * rows),
                             squeeze=False, sharey=False)
    facet_palette = matplotlib.colormaps.get_cmap("tab10")
    facet_color = {f: facet_palette(i % 10) for i, f in enumerate(facets)}
    facet_marker = {
        ("heuristic", "-"): "o",
        ("dp_replay", "first_feasible"): "s",
        ("dp_replay", "exhaustive"): "D",
    }

    for idx, K in enumerate(interesting_Ks):
        ax = axes[idx // cols][idx % cols]
        for facet in facets:
            agent, episode, mode = facet
            sub = df[(df["agent"] == agent) & (df["episode"] == episode)
                     & (df["mode"] == mode) & (df["K"] == K)
                     & (df["status"] == "ok")]
            if sub.empty:
                continue
            marker = facet_marker.get((agent, mode), "o")
            grouped = sub.groupby("cv")
            cv_xs = sorted(grouped.groups.keys())
            mean_y = [grouped.get_group(c)["total_reward"].mean() for c in cv_xs]
            std_y = [
                grouped.get_group(c)["total_reward"].std(ddof=0)
                if len(grouped.get_group(c)) > 1 else 0.0
                for c in cv_xs
            ]
            ax.errorbar(cv_xs, mean_y, yerr=std_y, marker=marker,
                        linestyle="-", color=facet_color[facet],
                        label=_facet_label(agent, episode, mode),
                        capsize=2)
            # Red x where any seed lost.
            for c in cv_xs:
                cg = grouped.get_group(c)
                if (cg["outcome"] != "win").any():
                    ax.scatter([c], [cg["total_reward"].mean()],
                               marker="x", color="red", s=80, zorder=5)
        ax.set_title(f"K={K}", fontsize=10)
        ax.set_xlabel("nominal cv (jitter CoV; realized cv is lower at "
                      "small K, see heatmap)")
        ax.set_ylabel("total reward")
        ax.grid(alpha=0.3)
    for j in range(len(interesting_Ks), rows * cols):
        axes[j // cols][j % cols].set_visible(False)

    handles, labels = axes[0][0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="lower center", ncol=3,
                   frameon=False, bbox_to_anchor=(0.5, -0.04), fontsize=8)
    fig.suptitle("Effect of jitter (cv) on reward at fixed K", fontsize=12)
    fig.tight_layout(rect=(0.0, 0.05, 1.0, 0.97))
    fig.savefig(str(out_path), dpi=120, bbox_inches="tight")
    plt.close(fig)
    print(f"  wrote {out_path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep_dir", type=Path,
                        help="Sweep output dir containing summary.jsonl")
    parser.add_argument("--out-dir", type=Path, default=None,
                        help="Where to save figures (default: sweep_dir)")
    args = parser.parse_args(argv)

    if args.out_dir is None:
        args.out_dir = args.sweep_dir
    args.out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading {args.sweep_dir / 'summary.jsonl'} ...")
    df = load_sweep(args.sweep_dir)
    print(f"  {len(df)} rows; {(df['status']=='ok').sum()} ok, "
          f"{(df['status']!='ok').sum()} non-ok")

    print("\nRendering plots:")
    plot_reward_vs_K(df, args.out_dir / "reward_vs_K.png")
    plot_throughput_vs_K(df, args.out_dir / "throughput_vs_K.png")
    plot_survival_vs_K(df, args.out_dir / "survival_vs_K.png")
    plot_outcome_heatmap(df, args.out_dir / "outcome_heatmap.png")
    plot_cv_effect(df, args.out_dir / "cv_effect.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())

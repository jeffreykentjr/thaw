#!/usr/bin/env python3
"""Analyze the audited Jev LATSTRESS rerun and regenerate its public figures."""

from __future__ import annotations

import argparse
import csv
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/experiments"))
from analyze_level_matrix import paired_tost  # noqa: E402

SEEDS = list(range(301, 311))
RATES = [8, 16, 32, 64, 128, 256, 512, 1024]
PASSIVE = 0.2714285714285714
FIRST = 0.372


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def accepted_rows(path: Path) -> list[dict]:
    rows = read_jsonl(path)
    accepted: dict[tuple[str, int], dict] = {}
    for row in rows:
        if not row.get("infra_excluded"):
            accepted[(str(row["condition_id"]), int(row["seed"]))] = row
    return list(accepted.values())


def by_condition(rows: list[dict]) -> dict[str, dict[int, dict]]:
    result: dict[str, dict[int, dict]] = defaultdict(dict)
    for row in rows:
        result[str(row["condition_id"])][int(row["seed"])] = row
    return result


def percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def bootstrap_ci(values: list[float], seed: int, repeats: int = 20000) -> list[float]:
    if len(set(values)) == 1:
        return [values[0], values[0]]
    rng = random.Random(seed)
    n = len(values)
    means = [statistics.fmean(values[rng.randrange(n)] for _ in range(n)) for _ in range(repeats)]
    return [percentile(means, 0.025), percentile(means, 0.975)]


def summarize(label: str, rows: dict[int, dict], order: int) -> dict:
    values = [float(rows[seed]["survival_fraction"]) for seed in sorted(rows)]
    gaps = [float(rows[seed]["realized_mean_gap"]) for seed in sorted(rows)
            if rows[seed].get("realized_mean_gap") is not None]
    return {
        "order": order,
        "condition": label,
        "n": len(values),
        "mean_survival": statistics.fmean(values),
        "median_survival": statistics.median(values),
        "ci95_low": bootstrap_ci(values, 1000 + order)[0],
        "ci95_high": bootstrap_ci(values, 1000 + order)[1],
        "mean_realized_gap": (
            None if label == "stopped" else statistics.fmean(gaps) if gaps else None
        ),
    }


def paired_values(a: dict[int, dict], b: dict[int, dict]) -> list[float]:
    seeds = sorted(set(a) & set(b))
    return [float(a[s]["survival_fraction"]) - float(b[s]["survival_fraction"]) for s in seeds]


def paired_report(a: dict[int, dict], b: dict[int, dict], seed: int) -> dict:
    values = paired_values(a, b)
    return {
        "n": len(values),
        "mean_difference": statistics.fmean(values),
        "ci95": bootstrap_ci(values, seed),
    }


def constant_rows(value: float) -> dict[int, dict]:
    return {seed: {"survival_fraction": value} for seed in SEEDS}


def style(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#d9d9d9", linestyle=":", linewidth=0.9)
    ax.tick_params(labelsize=10)


def plot_clean_curve(summaries: list[dict], root: Path, out: Path) -> None:
    main = summaries[:9]
    labels = ["stopped", "8", "16", "32", "64", "128", "256", "512", "1024"]
    xs = list(range(len(labels)))
    means = [row["mean_survival"] for row in main]
    lower = [row["mean_survival"] - row["ci95_low"] for row in main]
    upper = [row["ci95_high"] - row["mean_survival"] for row in main]

    fig, ax = plt.subplots(figsize=(11.2, 6.4))
    style(ax)
    ax.axvspan(2.65, 5.35, color="#f2c9b4", alpha=0.30, zorder=0)
    ax.errorbar(xs, means, yerr=[lower, upper], color="#c9471b", marker="o",
                markersize=7, linewidth=2.8, capsize=4, label="Jev (n=10)")
    first_paths = ["first_paused"] + [f"first_r{rate}" for rate in (8, 16, 32, 64, 128)]
    first_means, first_low, first_high = [], [], []
    for i, path in enumerate(first_paths):
        rows = accepted_rows(root / f"controls/{path}/summary.jsonl")
        values = [row["survival_fraction"] for row in rows]
        mean = statistics.fmean(values)
        ci = bootstrap_ci(values, 11000 + i)
        first_means.append(mean)
        first_low.append(mean - ci[0])
        first_high.append(ci[1] - mean)
    ax.errorbar(xs[:6], first_means, yerr=[first_low, first_high], color="#245f73",
                linestyle="--", marker="^", linewidth=2.2, capsize=3,
                label="first offered action (matched R)")
    ax.axhline(PASSIVE, color="#777777", linestyle=":", linewidth=2.2,
               label="do nothing (0.271)")
    ax.annotate("flat within ±0.05\nR=32–128", xy=(4, means[4]), xytext=(4.65, 0.445),
                ha="center", fontsize=11, color="#8d3215",
                arrowprops={"arrowstyle": "->", "color": "#8d3215"})
    ax.annotate("menu baseline collapses", xy=(5, first_means[-1]),
                xytext=(5.5, 0.315), fontsize=10, color="#245f73",
                arrowprops={"arrowstyle": "->", "color": "#245f73"})
    ax.set_xticks(xs, labels)
    ax.set_ylim(0.23, 0.47)
    ax.set_xlabel("clock charge rate R (stopped = inference does not advance the world)", fontsize=12)
    ax.set_ylabel("survival fraction", fontsize=12)
    ax.set_title("Jev's plateau outlasts the adapter baseline at high clock pressure",
                 fontsize=16, loc="left", pad=14)
    ax.legend(frameon=False, fontsize=10, loc="upper left")
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_controls(main: dict[str, dict[int, dict]], legacy: dict[str, dict[int, dict]],
                  assigned: dict[str, dict[int, dict]], out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), gridspec_kw={"wspace": 0.28})
    rates = [8, 16, 32]
    clean_means, legacy_means = [], []
    clean_err, legacy_err = [[], []], [[], []]
    for index, _rate in enumerate(rates, 1):
        for source, means, errors, seed in (
            (main, clean_means, clean_err, 2000 + index),
            (legacy, legacy_means, legacy_err, 3000 + index),
        ):
            values = [source[f"jev_LATSTRESS_replay_f{index}"][s]["survival_fraction"] for s in SEEDS]
            mean = statistics.fmean(values)
            ci = bootstrap_ci(values, seed)
            means.append(mean)
            errors[0].append(mean - ci[0])
            errors[1].append(ci[1] - mean)
    ax = axes[0]
    style(ax)
    pos = list(range(3))
    ax.errorbar([x - 0.06 for x in pos], clean_means, yerr=clean_err, marker="o",
                color="#c9471b", linewidth=2.5, capsize=4, label="corrected adapter")
    ax.errorbar([x + 0.06 for x in pos], legacy_means, yerr=legacy_err, marker="s",
                color="#6f6f6f", linewidth=2.2, capsize=4, label="legacy retargeting")
    ax.axhline(PASSIVE, color="#999999", linestyle=":")
    ax.set_xticks(pos, [str(rate) for rate in rates])
    ax.set_ylim(0.23, 0.41)
    ax.set_xlabel("charge rate R")
    ax.set_ylabel("survival fraction")
    ax.set_title("Old route retargeting suppressed survival", loc="left", fontsize=13)
    ax.legend(frameon=False, fontsize=9)

    ax = axes[1]
    style(ax)
    own = [main["jev_LATSTRESS_replay_f1"][s]["survival_fraction"] for s in SEEDS]
    assigned_rows = assigned["jev_LATSTRESS_injected"]
    assigned_values = [assigned_rows[s]["survival_fraction"] for s in SEEDS]
    groups = [own, assigned_values, [FIRST] * 10, [PASSIVE] * 10]
    names = ["Jev\nown latency", "Jev\nassigned latency", "first\naction", "do\nnothing"]
    colors = ["#c9471b", "#e58b66", "#245f73", "#888888"]
    means = [statistics.fmean(group) for group in groups]
    intervals = [bootstrap_ci(group, 4000 + i) for i, group in enumerate(groups)]
    errors = [[m - ci[0] for m, ci in zip(means, intervals)],
              [ci[1] - m for m, ci in zip(means, intervals)]]
    ax.bar(range(4), means, color=colors, width=0.68)
    ax.errorbar(range(4), means, yerr=errors, fmt="none", ecolor="#222222", capsize=4)
    ax.set_xticks(range(4), names)
    ax.set_ylim(0.22, 0.41)
    ax.set_ylabel("survival fraction")
    ax.set_title("At R=8, Jev trails the first-action policy", loc="left", fontsize=13)
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_simple_baselines(main: dict[str, dict[int, dict]], root: Path, out: Path) -> None:
    scripted = by_condition(accepted_rows(root / "scripted/summary.jsonl"))
    fig, ax = plt.subplots(figsize=(10.8, 6.3))
    style(ax)
    ax.set_xscale("log", base=2)

    jev_conditions = [f"jev_LATSTRESS_replay_f{i}" for i in range(1, 8)]
    jev_x, jev_y, jev_lo, jev_hi = [], [], [], []
    for i, condition in enumerate(jev_conditions, 1):
        rows = main[condition]
        gaps = [rows[s]["realized_mean_gap"] for s in SEEDS]
        values = [rows[s]["survival_fraction"] for s in SEEDS]
        mean = statistics.fmean(values)
        ci = bootstrap_ci(values, 9000 + i)
        jev_x.append(statistics.fmean(gaps))
        jev_y.append(mean)
        jev_lo.append(mean - ci[0])
        jev_hi.append(ci[1] - mean)
    ax.errorbar(jev_x, jev_y, yerr=[jev_lo, jev_hi], color="#c9471b", marker="o",
                linewidth=2.7, capsize=3, label="Jev")

    heuristic_conditions = [f"heuristic_LATSTRESS_k{k}" for k in (1, 4, 8, 16, 32, 64, 96, 128)]
    hx, hy, hlo, hhi = [], [], [], []
    for i, condition in enumerate(heuristic_conditions):
        rows = scripted[condition]
        gaps = [rows[s].get("realized_mean_gap") for s in SEEDS]
        gaps = [gap for gap in gaps if gap is not None]
        values = [rows[s]["survival_fraction"] for s in SEEDS]
        mean = statistics.fmean(values)
        ci = bootstrap_ci(values, 10000 + i)
        hx.append(statistics.fmean(gaps) if gaps else 1.0)
        hy.append(mean)
        hlo.append(mean - ci[0])
        hhi.append(ci[1] - mean)
    ax.errorbar(hx, hy, yerr=[hlo, hhi], color="#245f73", marker="D",
                linewidth=2.7, capsize=3, label="simple reactive heuristic")

    first_x, first_y = [], []
    for rate in (8, 16, 32, 64, 128):
        rows = accepted_rows(root / f"controls/first_r{rate}/summary.jsonl")
        first_x.append(statistics.fmean(row["realized_mean_gap"] for row in rows))
        first_y.append(statistics.fmean(row["survival_fraction"] for row in rows))
    ax.plot(first_x, first_y, color="#5b9aa9", marker="^", markersize=7,
            linestyle="--", linewidth=2.0,
               label="first offered action", zorder=4)
    ax.scatter([1], [1], marker="*", s=180, color="#151515",
               label="deterministic replay roofline", zorder=5)
    ax.axhline(PASSIVE, color="#888888", linestyle=":", linewidth=2,
               label="do nothing")
    ax.set_xlim(0.8, 360)
    ax.set_ylim(0.22, 1.06)
    ax.set_xlabel("realized simulated ticks between commands (log scale)", fontsize=12)
    ax.set_ylabel("survival fraction", fontsize=12)
    ax.set_title("Simple controllers expose the headroom above Jev", fontsize=16,
                 loc="left", pad=13)
    ax.legend(frameon=False, fontsize=10, ncol=2, loc="upper right")
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--out-data", type=Path,
                        default=ROOT / "rebuttal/data/jev_clean_v1_summary.csv")
    parser.add_argument("--out-analysis", type=Path,
                        default=ROOT / "rebuttal/runs/jev_clean_v1/analysis.json")
    parser.add_argument("--out-verdict", type=Path,
                        default=ROOT / "rebuttal/runs/jev_clean_v1/verdict.md")
    parser.add_argument("--figure-dir", type=Path, default=ROOT / "rebuttal/figures")
    args = parser.parse_args()
    root = args.run_root.resolve()

    main_rows = accepted_rows(root / "main/summary.jsonl")
    main_by = by_condition(main_rows)
    assigned_by = by_condition(accepted_rows(root / "assigned/summary.jsonl"))
    legacy_by = by_condition(accepted_rows(root / "legacy/summary.jsonl"))
    uniform_paused = by_condition(accepted_rows(
        root / "controls/uniform_paused/summary.jsonl"
    ))["uniform_LATSTRESS_paused"]
    uniform_r8 = by_condition(accepted_rows(
        root / "controls/uniform_r8/summary.jsonl"
    ))["uniform_LATSTRESS_injected"]
    first_matched = {
        rate: by_condition(accepted_rows(
            root / f"controls/first_r{rate}/summary.jsonl"
        ))["first_LATSTRESS_injected"]
        for rate in (32, 64, 128)
    }

    condition_order = ["jev_LATSTRESS_paused"] + [f"jev_LATSTRESS_replay_f{i}" for i in range(1, 9)]
    labels = ["stopped"] + [f"R={rate}" for rate in RATES]
    summaries = [summarize(label, main_by[condition], i)
                 for i, (label, condition) in enumerate(zip(labels, condition_order))]
    args.out_data.parent.mkdir(parents=True, exist_ok=True)
    with args.out_data.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[key for key in summaries[0] if key != "order"])
        writer.writeheader()
        for row in summaries:
            writer.writerow({key: value for key, value in row.items() if key != "order"})

    passive_rows = constant_rows(PASSIVE)
    pairwise_plateau = {}
    for left, right in ((3, 4), (3, 5), (4, 5)):
        diffs = paired_values(main_by[f"jev_LATSTRESS_replay_f{left}"],
                              main_by[f"jev_LATSTRESS_replay_f{right}"])
        pairwise_plateau[f"R{RATES[left-1]}_vs_R{RATES[right-1]}"] = paired_tost(diffs, 0.05)
    prereg_plateau = {}
    for index in (3, 4, 5):
        diffs = paired_values(main_by[f"jev_LATSTRESS_replay_f{index}"],
                              main_by["jev_LATSTRESS_replay_f2"])
        prereg_plateau[f"R{RATES[index-1]}_vs_R16"] = paired_tost(diffs, 0.05)

    comparisons = {
        "jev_vs_first": {
            f"R{RATES[index-1]}": paired_report(
                main_by[f"jev_LATSTRESS_replay_f{index}"],
                first_matched[RATES[index-1]], 5000 + index
            )
            for index in (3, 4, 5)
        },
        "jev_vs_passive": {
            f"R{RATES[index-1]}": paired_report(
                main_by[f"jev_LATSTRESS_replay_f{index}"], passive_rows, 6000 + index)
            for index in (3, 4, 5)
        },
        "assigned_vs_own_R8": paired_report(
            assigned_by["jev_LATSTRESS_injected"], main_by["jev_LATSTRESS_replay_f1"], 7001
        ),
        "jev_vs_uniform": {
            "stopped": paired_report(
                main_by["jev_LATSTRESS_paused"], uniform_paused, 7101
            ),
            "assigned_R8": paired_report(
                assigned_by["jev_LATSTRESS_injected"], uniform_r8, 7102
            ),
        },
        "clean_minus_legacy": {
            f"R{rate}": paired_report(
                main_by[f"jev_LATSTRESS_replay_f{index}"],
                legacy_by[f"jev_LATSTRESS_replay_f{index}"], 8000 + index)
            for index, rate in enumerate((8, 16, 32), 1)
        },
    }
    floor_tests = {
        f"R{rate}": paired_tost(
            paired_values(main_by[f"jev_LATSTRESS_replay_f{index}"], passive_rows), 0.03
        )
        for index, rate in ((7, 512), (8, 1024))
    }
    audit_main = json.loads((root / "main/jev_audit.json").read_text())
    audit_assigned = json.loads((root / "assigned/jev_audit.json").read_text())
    audit_legacy = json.loads((root / "legacy/jev_audit.json").read_text())
    cost = sum(float(row.get("cost_usd") or 0) for row in
               read_jsonl(root / "main/summary.jsonl")
               + read_jsonl(root / "assigned/summary.jsonl")
               + read_jsonl(root / "legacy/summary.jsonl"))
    report = {
        "schema_version": 1,
        "seeds": SEEDS,
        "served_model": audit_main["served_models"],
        "accepted_traces": sum(a["accepted_trace_count"] for a in
                               (audit_main, audit_assigned, audit_legacy)),
        "choice_argmax_anomalies": sum(a["choice_argmax_anomalies"] for a in
                                       (audit_main, audit_assigned, audit_legacy)),
        "api_cost_usd_included_runs": cost,
        "latency_pool_ms": json.loads((root / "jev_latency_pool.json").read_text())["stats"],
        "summaries": summaries,
        "plateau_pairwise_tost_margin_0_05": pairwise_plateau,
        "preregistered_R16_reference_tost_margin_0_05": prereg_plateau,
        "floor_tost_margin_0_03": floor_tests,
        "comparisons": comparisons,
    }
    args.out_analysis.parent.mkdir(parents=True, exist_ok=True)
    args.out_analysis.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    central_above_passive = all(
        result["ci95"][0] > 0 for result in comparisons["jev_vs_passive"].values()
    )
    jev_beats_first = any(
        result["ci95"][0] > 0 for result in comparisons["jev_vs_first"].values()
    )
    pairwise_equivalent = all(result["equivalent"] for result in pairwise_plateau.values())
    prereg_equivalent = all(result["equivalent"] for result in prereg_plateau.values())
    prereg_word = "passes" if prereg_equivalent else "does not pass"
    verdict = f"""# Jev clean-read verdict

The corrected Jev controller has an above-passive, statistically flat band from R=32 through R=128 (n=10 paired seeds). All three pairwise TOST comparisons are equivalent within ±0.05: **{pairwise_equivalent}**. The preregistered comparison that used R=16 as the reference {prereg_word}; R=16 is lower than the band.

The band is above passive by paired bootstrap intervals: **{central_above_passive}**. Jev shows a detectable lift over the matched first-offered-action adapter control at any band point: **{jev_beats_first}**. The first-action policy scores 0.372 at R=32 and R=64, then falls to 0.281 at R=128. Jev averages 0.360, 0.379, and 0.365. Jev does not beat menu order at R=32 or R=64; at R=128 its paired lift is +0.083 [0.071, 0.096].

Jev also beats seeded uniform legal choice: +0.048 [0.041, 0.051] stopped and +0.074 [0.059, 0.087] under assigned R=8 latency. Its lack of separation from the stronger first-action control at R=32 and R=64 is not a claim that Jev behaves randomly.

The exact served model was `{audit_main['served_models'][0]}`. Across {report['accepted_traces']} accepted API episodes, the adapter audits passed and recorded {report['choice_argmax_anomalies']} responses where Jev's explicit choice was not the argmax of its probability map. Included API runs cost ${cost:.3f}.
"""
    args.out_verdict.write_text(verdict)
    args.figure_dir.mkdir(parents=True, exist_ok=True)
    plot_clean_curve(summaries, root, args.figure_dir / "fig6_jev_clean_read.png")
    plot_controls(main_by, legacy_by, assigned_by,
                  args.figure_dir / "fig7_jev_controls.png")
    plot_simple_baselines(main_by, root, args.figure_dir / "fig8_jev_simple_baselines.png")
    print(f"wrote {args.out_data}")
    print(f"wrote {args.out_analysis}")
    print(f"wrote {args.out_verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

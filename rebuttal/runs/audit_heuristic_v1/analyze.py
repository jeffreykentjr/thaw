#!/usr/bin/env python3
"""Per-(variant, K) summary of the stream B heuristic sweep.

Reads summary.jsonl next to this file and writes analysis.json plus a
Markdown table (analysis.md). Reports, per cell: episodes, wins, median
survival fraction, min and max survival ticks, median realized mean gap,
and median dispatch count. Also prints the paired K=1 and K=32/48 contrasts
the audit asks about.
"""

from __future__ import annotations

import json
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
VARIANT_ORDER = ["v1", "v1_commit", "v2_lane", "v1_runway"]


def med(values):
    vals = [v for v in values if v is not None]
    return round(statistics.median(vals), 3) if vals else None


def main() -> int:
    rows = [
        json.loads(line)
        for line in (HERE / "summary.jsonl").read_text().splitlines()
        if line.strip()
    ]
    cells = defaultdict(list)
    for r in rows:
        cells[(r["variant"], r["interval_k"])].append(r)

    table = []
    for (variant, k), rs in sorted(
        cells.items(), key=lambda kv: (VARIANT_ORDER.index(kv[0][0]), kv[0][1])
    ):
        errors = [r for r in rs if r.get("outcome") == "error"]
        ok = [r for r in rs if r.get("outcome") != "error"]
        surv = [r["survival_ticks"] for r in ok]
        table.append({
            "variant": variant,
            "interval_k": k,
            "episodes": len(rs),
            "errors": len(errors),
            "wins": sum(1 for r in ok if r["win"]),
            "median_survival_fraction": med(r["survival_fraction"] for r in ok),
            "min_survival_ticks": min(surv) if surv else None,
            "max_survival_ticks": max(surv) if surv else None,
            "median_realized_mean_gap": med(r["realized_mean_gap"] for r in ok),
            "median_realized_dispatch_count": med(
                r["realized_dispatch_count"] for r in ok
            ),
            "median_steps": med(r["steps"] for r in ok),
            "median_wall_seconds": med(r["wall_seconds"] for r in ok),
        })

    # Seed-paired win contrasts against v1 at each K.
    by_key = {(r["variant"], r["interval_k"], r["seed"]): r for r in rows}
    contrasts = []
    for variant in VARIANT_ORDER[1:]:
        for k in sorted({kk for (_, kk) in cells}):
            better = worse = same = 0
            for seed in sorted({r["seed"] for r in rows}):
                a = by_key.get(("v1", k, seed))
                b = by_key.get((variant, k, seed))
                if not a or not b or "error" in (a["outcome"], b["outcome"]):
                    continue
                if b["survival_ticks"] > a["survival_ticks"]:
                    better += 1
                elif b["survival_ticks"] < a["survival_ticks"]:
                    worse += 1
                else:
                    same += 1
            contrasts.append({
                "variant": variant, "interval_k": k,
                "seeds_better_than_v1": better,
                "seeds_worse_than_v1": worse,
                "seeds_equal_to_v1": same,
            })

    out = {"cells": table, "paired_contrasts_vs_v1": contrasts}

    lines = [
        "| variant | K | n | wins | median S | min surv | max surv | "
        "median gap | median dispatches |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c in table:
        lines.append(
            f"| {c['variant']} | {c['interval_k']} | {c['episodes']} | "
            f"{c['wins']} | {c['median_survival_fraction']} | "
            f"{c['min_survival_ticks']} | {c['max_survival_ticks']} | "
            f"{c['median_realized_mean_gap']} | "
            f"{c['median_realized_dispatch_count']} |"
        )
    lines += [
        "",
        "| variant | K | better than v1 | worse than v1 | equal |",
        "|---|---:|---:|---:|---:|",
    ]
    for c in contrasts:
        lines.append(
            f"| {c['variant']} | {c['interval_k']} | "
            f"{c['seeds_better_than_v1']} | {c['seeds_worse_than_v1']} | "
            f"{c['seeds_equal_to_v1']} |"
        )
    # Optional K=1 probes (offset_probe.py): startup-offset translation and
    # the mechanism probes run against scratch agent copies.
    for name in ("offset_probe.jsonl", "mechanism_probe.jsonl"):
        path = HERE / name
        if not path.exists():
            continue
        probe_rows = [
            json.loads(line) for line in path.read_text().splitlines() if line.strip()
        ]
        probe_rows.sort(key=lambda r: (r["probe"], r["variant"], r["startup_advance_ticks"]))
        out[name] = probe_rows
        lines += [
            "",
            f"{name}",
            "",
            "| probe | variant | startup offset | outcome | survival ticks | steps |",
            "|---|---|---:|---|---:|---:|",
        ]
        for r in probe_rows:
            lines.append(
                f"| {r['probe']} | {r['variant']} | {r['startup_advance_ticks']} | "
                f"{r['outcome']} | {r['survival_ticks']} | {r['steps']} |"
            )
    (HERE / "analysis.json").write_text(json.dumps(out, indent=2) + "\n")
    (HERE / "analysis.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

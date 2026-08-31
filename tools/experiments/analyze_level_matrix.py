#!/usr/bin/env python3
"""Phase-1 survival-curve analysis builder (workstream S6).

Reads a level-matrix run's summary.jsonl (one JSON object per attempt, schema
in docs/experiments/phase1_design.md Section 2.3 and the S4/S5/S6 contract) and
emits per-cell survival estimands plus the secondary analyses.

Estimation-first (#191): no ANOVA or omnibus NHST across configured cells. Exactly
four preregistered confirmatory contrasts (paused vs latency replay per model x
level), Holm-adjusted; everything else is exploratory.

No heavy dependencies: Wilson via math, bootstrap via random (seeded), patterned
on tools/rebuttal/analyze_evidence.py. Reads summary.jsonl as plain JSON per the
contract; does not import the runner.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

# Normalized outcomes (contract). Capability failures are KEPT: they are the
# measurement, never excluded (#192 soundness principle). Infra/provider are
# excluded from denominators but tallied. plan_divergence invalidates a
# dp_replay episode (roofline suspended, cell flagged; #197).
CAPABILITY_FAILURES = ("loss",)
INFRA_OUTCOMES = ("infrastructure_failure", "provider_failure")
CENSORED_OUTCOMES = ("action_budget_exhausted", "wall_budget_exhausted")

# Cell-invalid threshold: a cell with more than this fraction of unrecoverable
# infra exclusions is invalid and must be rerun after the infra fix (Section 4).
INFRA_INVALID_THRESHOLD = 0.20

# Realized-vs-nominal cadence tolerance (#184, design Section 4 / G0 check 4).
# For the scripted stratum the nominal dispatch gap is K ticks, so the median
# realized gap must land within this fraction of K or the cell is flagged for
# relabel. The LLM stratum has no nominal action-gap: measured inference
# latency is replayed as explicit base-tick advancement, while paused is
# latency-free. Those cells are therefore labeled by realized cadence only.
CADENCE_TOLERANCE = 0.20

Z95 = 1.959963984540054


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]


def mean(values: list[float]) -> float | None:
    return statistics.mean(values) if values else None


def wilson(wins: int, n: int, z: float = Z95) -> list[float]:
    if n == 0:
        return [0.0, 1.0]
    p = wins / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [max(0.0, center - margin), min(1.0, center + margin)]


def is_zero_variance(values: list[float]) -> bool:
    """A cell is deterministic when its per-seed S values carry no variance.
    A single value is trivially zero-variance. Zero-variance cells are flagged
    and get NO interval (#190)."""
    if len(values) <= 1:
        return True
    first = values[0]
    return all(value == first for value in values)


def cell_rng_seed(base_seed: int, cell_key: tuple) -> int:
    """Derive an independent, iteration-order-free seed per cell so the same
    input plus the same base seed always yields the same CI (determinism)."""
    payload = f"{base_seed}|{'|'.join(str(part) for part in cell_key)}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")


def bootstrap_median_ci(
    values: list[float], repeats: int, seed: int, alpha: float = 0.05
) -> list[float] | None:
    """Percentile bootstrap CI for the median, resampling the per-seed S
    values with replacement (B repeats, seeded rng). Returns None for a
    zero-variance cell (no interval on a degenerate cell, #190)."""
    if is_zero_variance(values):
        return None
    import random

    rng = random.Random(seed)
    n = len(values)
    medians = []
    for _ in range(repeats):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        medians.append(statistics.median(sample))
    medians.sort()
    lo = medians[int(round((repeats - 1) * (alpha / 2)))]
    hi = medians[int(round((repeats - 1) * (1 - alpha / 2)))]
    return [lo, hi]


def km_curve(episodes: list[dict]) -> list[dict]:
    """Kaplan-Meier survival curve over ticks for one cell.

    An episode is an event (death) at survival_ticks unless it is a win, in
    which case it is right-censored at max_ticks (survival_ticks == max_ticks).
    Returns step points {tick, survival, at_risk, deaths}, starting at (0, 1)."""
    points = [{"tick": 0, "survival": 1.0, "at_risk": len(episodes), "deaths": 0}]
    if not episodes:
        return points
    deaths_at: dict[int, int] = defaultdict(int)
    leaving_at: dict[int, int] = defaultdict(int)
    for episode in episodes:
        tick = int(episode["survival_ticks"])
        leaving_at[tick] += 1
        if episode["is_death"]:
            deaths_at[tick] += 1
    at_risk = len(episodes)
    survival = 1.0
    for tick in sorted(leaving_at):
        deaths = deaths_at.get(tick, 0)
        if at_risk > 0 and deaths > 0:
            survival *= 1 - deaths / at_risk
            points.append(
                {
                    "tick": tick,
                    "survival": survival,
                    "at_risk": at_risk,
                    "deaths": deaths,
                }
            )
        at_risk -= leaving_at[tick]
    return points


def latest_attempts(rows: list[dict]) -> list[dict]:
    """Keep the latest attempt per (condition_id, seed)."""
    latest: dict[tuple, dict] = {}
    for row in rows:
        key = (row.get("condition_id"), row.get("seed"))
        current = latest.get(key)
        if current is None or int(row.get("attempt", 1)) >= int(
            current.get("attempt", 1)
        ):
            latest[key] = row
    return list(latest.values())


def classify(row: dict) -> str:
    """Partition a row for exclusion accounting. Priority order matters: smoke
    first (seed 0 never enters any denominator), then infra, then dp_replay
    plan_divergence, then missing survival, else included."""
    if row.get("seed") == 0:
        return "smoke"
    if row.get("infra_excluded") is True or row.get("outcome") in INFRA_OUTCOMES:
        return "infra"
    if row.get("controller") == "dp_replay" and (
        row.get("plan_divergence") is True
        or row.get("outcome") == "plan_divergence"
    ):
        return "plan_divergence"
    if row.get("survival_fraction") is None:
        return "no_survival"
    return "included"


def realized_gap_of(episodes: list[dict]) -> float | None:
    """Cell realized-cadence label (#184): the median of per-episode realized
    mean gaps. Cells are labeled from instrumentation, never nominal."""
    gaps = [
        float(episode["realized_mean_gap"])
        for episode in episodes
        if episode.get("realized_mean_gap") is not None
    ]
    if not gaps:
        return None
    return statistics.median(gaps)


def _first_str_field(rows: list[dict], key: str):
    for row in rows:
        value = row.get(key)
        if isinstance(value, str):
            return value
    return None


def cadence_tolerance_check(
    stratum, cadence_nominal, realized_gap
) -> dict | None:
    """Realized-vs-nominal cadence guard (#184). Only defined for the scripted
    stratum, where the nominal dispatch gap is K ticks. Returns None when not
    applicable (LLM stratum, missing K, K <= 1 where the gate is inactive and
    realized gap is ~1 by construction, or no realized gap measured)."""
    if stratum != "scripted" or realized_gap is None:
        return None
    if not isinstance(cadence_nominal, dict):
        return None
    nominal_k = cadence_nominal.get("interval_k")
    if not isinstance(nominal_k, (int, float)) or nominal_k <= 1:
        return None
    deviation = abs(realized_gap - nominal_k) / nominal_k
    return {
        "nominal_k": nominal_k,
        "realized_gap": realized_gap,
        "deviation_frac": deviation,
        "within_tolerance": deviation <= CADENCE_TOLERANCE,
    }


def _account(rows: list[dict]) -> dict:
    accounting = {
        "included": 0,
        "infra": 0,
        "smoke": 0,
        "plan_divergence": 0,
        "no_survival": 0,
    }
    for row in rows:
        accounting[classify(row)] += 1
    return accounting


def _is_censored(row: dict) -> bool:
    return row.get("censored") is True or row.get("outcome") in CENSORED_OUTCOMES


def build_cell(
    cell_key: tuple,
    rows: list[dict],
    base_seed: int,
    repeats: int,
    *,
    attempt_rows: list[dict] | None = None,
) -> dict:
    controller, level, cadence_arm = cell_key
    final_accounting = _account(rows)
    accounting = _account(attempt_rows if attempt_rows is not None else rows)
    included: list[dict] = []
    for row in rows:
        category = classify(row)
        if category == "included":
            included.append(row)

    terminal = [row for row in included if not _is_censored(row)]
    censored = [row for row in included if _is_censored(row)]
    lower_values = [float(row["survival_fraction"]) for row in included]
    upper_values = [
        1.0 if _is_censored(row) else float(row["survival_fraction"])
        for row in included
    ]
    median_bounds = (
        [statistics.median(lower_values), statistics.median(upper_values)]
        if lower_values else None
    )
    median_identified = bool(
        median_bounds and abs(median_bounds[0] - median_bounds[1]) < 1e-12
    )
    s_values = [float(row["survival_fraction"]) for row in terminal]
    seeds = [row.get("seed") for row in included]
    n = len(included)

    non_smoke = sum(v for k, v in accounting.items() if k != "smoke")
    infra_fraction = accounting["infra"] / non_smoke if non_smoke else 0.0

    km_episodes = [
        {
            "survival_ticks": row["survival_ticks"],
            "is_death": row.get("outcome") != "win" and not _is_censored(row),
        }
        for row in included
        if row.get("survival_ticks") is not None
    ]

    stratum = rows[0].get("stratum")
    realized_gap = realized_gap_of(included)
    cadence_nominal = rows[0].get("cadence_nominal")
    cell: dict = {
        "controller": controller,
        "level": level,
        "cadence_arm": cadence_arm,
        "stratum": stratum,
        "realized_gap": realized_gap,
        "cadence_nominal": cadence_nominal,
        "gap_unit": _first_str_field(rows, "gap_unit"),
        "cadence_mode": _first_str_field(rows, "cadence_mode"),
        "cadence_tolerance": cadence_tolerance_check(
            stratum, cadence_nominal, realized_gap
        ),
        "n": n,
        "n_terminal": len(terminal),
        "n_censored": len(censored),
        "seeds": sorted(s for s in seeds if s is not None),
        "s_values_by_seed": {
            str(row.get("seed")): float(row["survival_fraction"])
            for row in terminal
        },
        "s_bounds_by_seed": {
            str(row.get("seed")): [
                float(row["survival_fraction"]),
                1.0 if _is_censored(row) else float(row["survival_fraction"]),
            ]
            for row in included
        },
        "accounting": accounting,
        "final_accounting": final_accounting,
        "infra_fraction": infra_fraction,
        "cell_invalid_infra": infra_fraction > INFRA_INVALID_THRESHOLD,
        "plan_divergence_flagged": accounting["plan_divergence"] > 0,
    }

    if n == 0:
        cell.update(
            {
                "median_s": None,
                "median_s_ci95": None,
                "p_s1": None,
                "p_s1_wilson95": None,
                "deterministic": None,
                "km_curve": km_curve(km_episodes),
            }
        )
        return cell

    deterministic = is_zero_variance(lower_values) and is_zero_variance(upper_values)
    wins = sum(1 for row in terminal if row.get("outcome") == "win")
    p_bounds = [wins / n, (wins + len(censored)) / n]
    cell.update(
        {
            "median_s": median_bounds[0] if median_identified else None,
            "median_s_bounds": median_bounds,
            "median_s_ci95": (
                bootstrap_median_ci(
                    lower_values, repeats, cell_rng_seed(base_seed, cell_key)
                ) if not censored else None
            ),
            "p_s1": p_bounds[0] if p_bounds[0] == p_bounds[1] else None,
            "p_s1_bounds": p_bounds,
            # Wilson ONLY on stochastic cells; a zero-variance cell is flagged
            # and carries no interval (#190).
            "p_s1_wilson95": (
                None if deterministic or censored else wilson(wins, n)
            ),
            "deterministic": deterministic,
            "km_curve": km_curve(km_episodes),
        }
    )
    return cell


def build_cells(
    rows: list[dict], base_seed: int, repeats: int,
    *, all_attempt_rows: list[dict] | None = None,
) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        key = (row.get("controller"), row.get("level"), row.get("cadence_arm"))
        groups[key].append(row)
    attempt_groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in all_attempt_rows or rows:
        key = (row.get("controller"), row.get("level"), row.get("cadence_arm"))
        attempt_groups[key].append(row)
    cells = [
        build_cell(
            key, groups[key], base_seed, repeats,
            attempt_rows=attempt_groups.get(key, groups[key]),
        )
        for key in sorted(groups, key=lambda k: tuple(str(p) for p in k))
    ]
    return cells


# dp_replay's K=1 cell is the latency-free roofline certification and is
# excluded from latency-axis fall points (a single best-case point would
# masquerade as "never falls"). dp_replay CAN also run as a measured cadence
# arm at K>1 (divergence-policy report, --dp-k-grid); those cells are
# summarized separately in dp_replay_under_k rather than mixed into the
# heuristic's fall-point figures.
ROOFLINE_CONTROLLER = "dp_replay"


def fall_points(cells: list[dict]) -> list[dict]:
    """Per (controller, level): the realized-gap value at which median S first
    drops below 0.5, reported as a bracket between adjacent realized-gap grid
    points (a short grid does not support a point estimate). Uses the REALIZED
    gap for the grid, not nominal (#184). Excludes the roofline controller,
    which is measured at one cadence only and has no fall point on this axis."""
    by_controller_level: dict[tuple, list[dict]] = defaultdict(list)
    for cell in cells:
        if (
            cell["n"] == 0
            or cell["realized_gap"] is None
            or cell.get("median_s") is None
        ):
            continue
        if cell["controller"] == ROOFLINE_CONTROLLER:
            continue
        by_controller_level[(cell["controller"], cell["level"])].append(cell)

    results = []
    for (controller, level), members in sorted(
        by_controller_level.items(), key=lambda item: (str(item[0][0]), str(item[0][1]))
    ):
        ordered = sorted(members, key=lambda cell: cell["realized_gap"])
        grid = [
            {
                "realized_gap": cell["realized_gap"],
                "cadence_arm": cell["cadence_arm"],
                "median_s": cell["median_s"],
            }
            for cell in ordered
        ]
        bracket: dict | None = None
        status = "no_crossing"
        if ordered and ordered[0]["median_s"] < 0.5:
            # Already fallen at the smallest gap: fall point is below the grid.
            status = "below_grid"
            bracket = {
                "lower_gap": None,
                "upper_gap": ordered[0]["realized_gap"],
                "lower_arm": None,
                "upper_arm": ordered[0]["cadence_arm"],
            }
        else:
            for left, right in zip(ordered, ordered[1:]):
                if left["median_s"] >= 0.5 and right["median_s"] < 0.5:
                    status = "bracketed"
                    bracket = {
                        "lower_gap": left["realized_gap"],
                        "upper_gap": right["realized_gap"],
                        "lower_arm": left["cadence_arm"],
                        "upper_arm": right["cadence_arm"],
                    }
                    break
            else:
                # Never crosses: fall point is above the largest grid gap.
                if ordered:
                    status = "above_grid"
                    bracket = {
                        "lower_gap": ordered[-1]["realized_gap"],
                        "upper_gap": None,
                        "lower_arm": ordered[-1]["cadence_arm"],
                        "upper_arm": None,
                    }
        results.append(
            {
                "controller": controller,
                "level": level,
                "status": status,
                "bracket": bracket,
                "grid": grid,
            }
        )
    return results


def _is_paused(cell: dict) -> bool:
    return cell["cadence_arm"] == "paused"


def _is_realtime(cell: dict) -> bool:
    # Historical campaigns called continuously advancing arms ``rt_*``.
    # Corrected canonical-timing campaigns call the measured-latency arms
    # ``replay_*``. Both are the non-paused side of the preregistered paired
    # contrast; excluding replay arms silently empties the confirmatory family.
    arm = str(cell["cadence_arm"])
    return arm.startswith("rt") or arm.startswith("replay_")


def _rt_high_cell(realtime_cells: list[dict]) -> dict | None:
    """Realtime-high is the realtime arm under the most cadence stress: the
    largest realized gap (ties broken by the highest nominal tick_rate). Chosen
    from instrumentation, not by arm name (#184)."""
    if not realtime_cells:
        return None

    def stress(cell: dict) -> tuple:
        gap = cell["realized_gap"] if cell["realized_gap"] is not None else -1.0
        return (gap, str(cell["cadence_arm"]))

    return max(realtime_cells, key=stress)


def paired_diffs(paused: dict, rt_high: dict) -> dict:
    """Seed-paired S difference paused-minus-realtime-high over the common seed
    subset (#192: identical seed sets across arms)."""
    paused_by_seed = paused["s_values_by_seed"]
    rt_by_seed = rt_high["s_values_by_seed"]
    common = sorted(
        set(paused_by_seed) & set(rt_by_seed), key=lambda seed: int(seed)
    )
    diffs = [paused_by_seed[seed] - rt_by_seed[seed] for seed in common]
    return {
        "seeds": [int(seed) for seed in common],
        "diffs": diffs,
        "n_pairs": len(diffs),
        "mean_diff": mean(diffs),
    }


def sign_flip_p_value(diffs: list[float], seed: int, max_exact: int = 20) -> float | None:
    """Two-sided paired sign-flip (permutation) test on the paired differences.
    Exact enumeration for small n, else seeded Monte Carlo. No scipy."""
    non_zero = [d for d in diffs if d != 0.0]
    n = len(non_zero)
    if n == 0:
        return None
    observed = abs(sum(non_zero))
    if n <= max_exact:
        count = 0
        total = 1 << n
        for mask in range(total):
            flipped = sum(
                d if (mask >> i) & 1 else -d for i, d in enumerate(non_zero)
            )
            if abs(flipped) >= observed - 1e-12:
                count += 1
        return count / total
    import random

    rng = random.Random(seed)
    repeats = 20000
    count = 0
    for _ in range(repeats):
        flipped = sum(d if rng.random() < 0.5 else -d for d in non_zero)
        if abs(flipped) >= observed - 1e-12:
            count += 1
    return count / repeats


def holm_adjust(pairs: list[tuple[str, float]]) -> dict[str, float]:
    """Holm step-down adjustment across the confirmatory family."""
    m = len(pairs)
    ordered = sorted(pairs, key=lambda item: item[1])
    adjusted: dict[str, float] = {}
    running = 0.0
    for rank, (name, p_value) in enumerate(ordered):
        candidate = min(1.0, (m - rank) * p_value)
        running = max(running, candidate)
        adjusted[name] = running
    return adjusted


def latency_cost_and_contrasts(
    cells: list[dict], base_seed: int, repeats: int = 10000
) -> dict:
    """Secondary (2) latency cost per model x level (paused minus RT-high) and
    (3) the four preregistered confirmatory contrasts with Holm adjustment."""
    by_model_level: dict[tuple, dict[str, list[dict]]] = defaultdict(
        lambda: {"paused": [], "realtime": []}
    )
    for cell in cells:
        if cell.get("stratum") != "llm" or cell["n"] == 0:
            continue
        key = (cell["controller"], cell["level"])
        if _is_paused(cell):
            by_model_level[key]["paused"].append(cell)
        elif _is_realtime(cell):
            by_model_level[key]["realtime"].append(cell)

    latency_cost = []
    contrast_pvalues: list[tuple[str, float]] = []
    contrasts_raw: dict[str, dict] = {}
    for (model, level), arms in sorted(
        by_model_level.items(), key=lambda item: (str(item[0][0]), str(item[0][1]))
    ):
        if not arms["paused"] or not arms["realtime"]:
            continue
        paused = arms["paused"][0]
        rt_high = _rt_high_cell(arms["realtime"])
        name = f"{model}_{level}"
        estimable = paused.get("n_censored", 0) == 0 and rt_high.get("n_censored", 0) == 0
        pairs = paired_diffs(paused, rt_high) if estimable else {
            "seeds": [], "diffs": [], "n_pairs": 0, "mean_diff": None,
        }
        contrast_seed = cell_rng_seed(base_seed, ("contrast", model, level))
        p_value = sign_flip_p_value(pairs["diffs"], contrast_seed)
        ci = bootstrap_median_ci(
            pairs["diffs"],
            repeats,
            cell_rng_seed(base_seed, ("latency", model, level)),
        ) if pairs["n_pairs"] > 1 else None
        entry = {
            "model": model,
            "level": level,
            "rt_high_arm": rt_high["cadence_arm"],
            "rt_high_realized_gap": rt_high["realized_gap"],
            "n_pairs": pairs["n_pairs"],
            "seeds": pairs["seeds"],
            "mean_paused_minus_rthigh": pairs["mean_diff"],
            "median_diff_ci95": ci,
            "p_value_raw": p_value,
            "status": "estimable" if estimable else "not_estimable_censoring",
            "censored_paused": paused.get("n_censored", 0),
            "censored_replay": rt_high.get("n_censored", 0),
        }
        latency_cost.append(entry)
        contrasts_raw[name] = entry
        # A defined contrast (both arms present) always stays in the Holm
        # family. When every paired diff is 0 the permutation p is undefined;
        # it contributes p = 1.0 rather than dropping out, so an all-null
        # contrast cannot shrink the family and make the surviving contrasts
        # optimistically less conservative (review finding: family < 4).
        contrast_pvalues.append((name, 1.0 if p_value is None else p_value))

    holm = holm_adjust(contrast_pvalues) if contrast_pvalues else {}
    confirmatory = []
    for name, entry in contrasts_raw.items():
        confirmatory.append(
            {
                "contrast": name,
                "model": entry["model"],
                "level": entry["level"],
                "n_pairs": entry["n_pairs"],
                "mean_paused_minus_rthigh": entry["mean_paused_minus_rthigh"],
                "p_value_raw": entry["p_value_raw"],
                "p_value_holm": holm.get(name),
                "status": entry["status"],
            }
        )
    confirmatory.sort(key=lambda item: item["contrast"])
    return {
        "latency_cost": latency_cost,
        "confirmatory_contrasts": confirmatory,
        "family_size": len(contrast_pvalues),
        "note": (
            "Estimation-first. These four paused-vs-latency-replay contrasts "
            "(2 models x 2 levels) are the only confirmatory tests; "
            "Holm-adjusted. Every other quantity here is exploratory."
        ),
    }


HOLDABLE_WIN_THRESHOLD = 0.9


def heuristic_gap_curve(cells: list[dict], level: str) -> list[tuple]:
    """(realized_gap, median_S) points for the heuristic on `level`, sorted by
    realized gap. K=1's gate is inactive so it reports no realized gap, but it
    dispatches every tick -- treat it as gap = 1.0."""
    pts = []
    for c in cells:
        if c["controller"] != "heuristic" or c["level"] != level or c["n"] == 0:
            continue
        gap = c["realized_gap"]
        if gap is None:
            nk = (c.get("cadence_nominal") or {}).get("interval_k")
            gap = float(nk) if nk is not None else None
        if gap is not None and c["median_s"] is not None:
            pts.append((gap, c["median_s"]))
    return sorted(pts)


def interp_median_s(curve: list[tuple], gap: float):
    """Linear interpolation of the heuristic median S at a realized gap.
    Returns (lower_point, upper_point, interpolated_S) or None if the curve is
    empty; clamps to the end points outside the measured range."""
    if not curve:
        return None
    if gap <= curve[0][0]:
        return (None, curve[0], curve[0][1])
    if gap >= curve[-1][0]:
        return (curve[-1], None, curve[-1][1])
    for lo, hi in zip(curve, curve[1:]):
        if lo[0] <= gap <= hi[0]:
            frac = (gap - lo[0]) / (hi[0] - lo[0])
            return (lo, hi, lo[1] + frac * (hi[1] - lo[1]))
    return None


def holdable_gap_threshold(curve: list[tuple],
                           win: float = HOLDABLE_WIN_THRESHOLD):
    """Largest realized gap at which the heuristic still holds (median S >=
    win). Below this cadence the level is holdable; above it, not even the
    greedy baseline holds. None if the heuristic never reaches `win`."""
    held = [gap for gap, s in curve if s >= win]
    return max(held) if held else None


def matched_cadence_comparison(cells: list[dict]) -> dict:
    """The HONEST cross-stratum comparison (replaces the earlier ordering
    claim, which compared scripted K=1 against a different LLM dispatch
    protocol and mislabeled that as 'matched cadence'). We compare each
    corrected non-blocking LLM cell to the heuristic AT THE LLM'S OWN realized
    gap (interpolated on the heuristic's gap-vs-S curve), and
    report the holdable-cadence threshold -- the gap below which the level is
    holdable at all. At matched cadence the LLM and heuristic are comparable.
    This is descriptive/exploratory, not a confirmatory test."""
    per_level = {}
    for level in ("L0", "L1"):
        curve = heuristic_gap_curve(cells, level)
        threshold = holdable_gap_threshold(curve)
        llm_rows = []
        for c in cells:
            if (c["stratum"] != "llm" or c["level"] != level
                    or c["n"] == 0 or c["realized_gap"] is None
                    or c.get("median_s") is None):
                continue
            matched = interp_median_s(curve, c["realized_gap"])
            heur_s = matched[2] if matched else None
            lo_pt = matched[0] if matched else None
            hi_pt = matched[1] if matched else None
            # Trust label for the interpolated value: the audit showed the
            # gap-vs-S curve has cliffs, so an interpolation across a wide
            # unmeasured segment is not evidence. Report the measured bracket
            # (nearest curve points below/above the LLM's gap) and the
            # segment width so readers can see how far the interpolation
            # reaches; prefer quoting the bracket over the point estimate
            # whenever the segment is wide.
            segment_width = (
                round(hi_pt[0] - lo_pt[0], 1)
                if lo_pt is not None and hi_pt is not None else None
            )
            llm_rows.append({
                "controller": c["controller"],
                "cadence_arm": c["cadence_arm"],
                "realized_gap": c["realized_gap"],
                "llm_median_s": c["median_s"],
                "heuristic_matched_median_s": heur_s,
                "heuristic_bracket_below": (
                    {"realized_gap": round(lo_pt[0], 1),
                     "median_s": round(lo_pt[1], 3)}
                    if lo_pt is not None else None
                ),
                "heuristic_bracket_above": (
                    {"realized_gap": round(hi_pt[0], 1),
                     "median_s": round(hi_pt[1], 3)}
                    if hi_pt is not None else None
                ),
                "interp_segment_width": segment_width,
                "llm_at_or_below_heuristic": (
                    None if heur_s is None
                    else c["median_s"] <= heur_s + 1e-9),
                # Above the heuristic-holdable regime. When the heuristic
                # never holds this level at ANY cadence (threshold None -- e.g.
                # L1, which only the DP roofline holds), the LLM's cadence is
                # trivially outside the heuristic-holdable regime, so True.
                "gap_exceeds_holdable_threshold": (
                    threshold is None or c["realized_gap"] > threshold),
            })
        per_level[level] = {
            "heuristic_gap_curve": [
                {"realized_gap": round(g, 1), "median_s": round(s, 3)}
                for g, s in curve
            ],
            "holdable_gap_threshold": (
                None if threshold is None else round(threshold, 1)),
            "llm_cells": sorted(
                llm_rows, key=lambda r: (r["controller"], r["realized_gap"])),
        }
    return {
        "per_level": per_level,
        "note": (
            "Descriptive/exploratory. Each LLM cell is compared to the "
            "heuristic AT THE LLM'S OWN realized gap. The gap-vs-S curve has "
            "cliffs, so the measured bracket (nearest curve points below and "
            "above the LLM's gap) is the evidence; the interpolated point is "
            "quotable only when interp_segment_width is small. "
            "holdable_gap_threshold is the largest realized gap where the "
            f"heuristic still holds (median S >= {HOLDABLE_WIN_THRESHOLD}); "
            "use the observed threshold rather than assuming where an LLM "
            "arm must fall."
        ),
    }


def dp_replay_under_k(rows: list[dict]) -> dict:
    """dp_replay as a measured cadence arm (divergence-policy report,
    K > 1): how the latency-free-optimal schedule degrades when executed
    late, per level. The trust-review audit reinstated these cells after
    the phase-1 assumption that they were unmeasurable turned out to be a
    mislabel of the #197 gate. Divergence covariates (round overruns) are
    carried so lateness is visible next to survival. Descriptive."""
    per_level: dict = {}
    for row in rows:
        if row.get("controller") != "dp_replay":
            continue
        # Same exclusion contract as the cell tables: smoke seed 0 and
        # infra-excluded rows never enter a denominator. Report-mode
        # divergence rows classify as included (plan_divergence stays
        # False), which is the point of the arm.
        if classify(row) != "included":
            continue
        nominal_k = (row.get("cadence_nominal") or {}).get("interval_k")
        if nominal_k is None or nominal_k <= 1:
            continue
        per_level.setdefault(row["level"], {}).setdefault(
            nominal_k, []
        ).append(row)
    out = {}
    for level, by_k in sorted(per_level.items()):
        arms = []
        for k, cell_rows in sorted(by_k.items()):
            s_vals = [
                r["survival_fraction"] for r in cell_rows
                if r.get("survival_fraction") is not None
            ]
            gaps = [
                r["realized_mean_gap"] for r in cell_rows
                if r.get("realized_mean_gap") is not None
            ]
            overruns = [
                r["overrun_rounds"] for r in cell_rows
                if r.get("overrun_rounds") is not None
            ]
            max_overruns = [
                r["max_round_overrun_ticks"] for r in cell_rows
                if r.get("max_round_overrun_ticks") is not None
            ]
            arms.append({
                "nominal_k": k,
                "n": len(cell_rows),
                "realized_gap": (
                    round(statistics.median(gaps), 1) if gaps else None),
                "median_s": (
                    round(statistics.median(s_vals), 3) if s_vals else None),
                "wins": sum(1 for r in cell_rows if r.get("outcome") == "win"),
                "median_overrun_rounds": (
                    statistics.median(overruns) if overruns else None),
                "median_max_round_overrun_ticks": (
                    statistics.median(max_overruns) if max_overruns else None),
            })
        out[level] = arms
    return {
        "per_level": out,
        "note": (
            "dp_replay executed under a K-gate runs the schedule in order, "
            "late (nothing is skipped); outcome is the sim's true win/loss "
            "(divergence-policy report), with round-overrun covariates. "
            "The K=1 roofline certification (#197 hard gate) is separate "
            "and unchanged."
        ),
    }


def build_analysis(
    summary_path: Path | list[Path] | tuple[Path, ...],
    base_seed: int,
    repeats: int,
) -> dict:
    summary_paths = (
        [summary_path] if isinstance(summary_path, Path) else list(summary_path)
    )
    raw_rows = [
        row for path in summary_paths for row in read_jsonl(path)
    ]
    rows = latest_attempts(raw_rows)
    cells = build_cells(rows, base_seed, repeats, all_attempt_rows=raw_rows)
    return {
        "source": (
            str(summary_paths[0])
            if len(summary_paths) == 1
            else [str(path) for path in summary_paths]
        ),
        "raw_attempts": len(raw_rows),
        "latest_attempts": len(rows),
        "bootstrap": {"repeats": repeats, "seed": base_seed, "method": "percentile"},
        "cells": cells,
        "fall_points": fall_points(cells),
        "latency_and_contrasts": latency_cost_and_contrasts(
            cells, base_seed, repeats
        ),
        "matched_cadence": matched_cadence_comparison(cells),
        "dp_replay_under_k": dp_replay_under_k(rows),
    }


def _fmt(value, spec: str = ".3f") -> str:
    if value is None:
        return "-"
    return format(value, spec)


def _median_ci_cell(cell: dict) -> str:
    ci = cell.get("median_s_ci95")
    if ci is None:
        if cell.get("deterministic"):
            return "deterministic"
        return f"no interval (n={cell.get('n', 0)})"
    return f"[{ci[0]:.3f}, {ci[1]:.3f}]"


def _median_cell(cell: dict) -> str:
    bounds = cell.get("median_s_bounds")
    if cell.get("median_s") is None and bounds is not None:
        return f"unidentified [{bounds[0]:.3f}, {bounds[1]:.3f}]"
    return _fmt(cell.get("median_s"))


def _p_s1_cell(cell: dict) -> str:
    """P(S=1) with a Wilson interval where variance exists, else a marker
    saying why no interval is shown (#190)."""
    ci = cell.get("p_s1_wilson95")
    if ci is None:
        if cell.get("deterministic"):
            return f"deterministic ({_fmt(cell.get('p_s1'), '.2f')})"
        return f"no interval (n={cell.get('n', 0)})"
    return f"[{ci[0]:.2f}, {ci[1]:.2f}]"


def _p_s1_point(cell: dict) -> str:
    bounds = cell.get("p_s1_bounds")
    if cell.get("p_s1") is None and bounds is not None:
        return f"unidentified [{bounds[0]:.2f}, {bounds[1]:.2f}]"
    return _fmt(cell.get("p_s1"), ".2f")


def _cell_label(cell: dict) -> str:
    gap = cell.get("realized_gap")
    unit = cell.get("gap_unit")
    if gap is not None:
        gap_str = f"realized gap {gap:.1f}"
        if unit:
            gap_str += f" {unit}"
    else:
        gap_str = "realized gap n/a"
    return f"{cell['controller']}/{cell['level']}/{cell['cadence_arm']} ({gap_str})"


def render_report(analysis: dict) -> str:
    lines = [
        "# Phase-1 level-matrix survival analysis",
        "",
        f"Source: {analysis['source']}",
        f"Raw attempts: {analysis['raw_attempts']}; "
        f"latest-attempt rows: {analysis['latest_attempts']}",
        f"Bootstrap: percentile, B={analysis['bootstrap']['repeats']}, "
        f"seed={analysis['bootstrap']['seed']} (resample seeds).",
        "",
        "Cells are labeled by REALIZED cadence, not nominal (#184). Wilson and "
        "bootstrap intervals are shown only on stochastic cells; zero-variance "
        "cells are flagged with no interval (#190). Estimation-first: no ANOVA "
        "across cells (#191); only the four Holm-adjusted contrasts are "
        "confirmatory.",
        "",
        "dp_replay's K=1 cell is the LATENCY-FREE roofline: the ceiling for "
        "the latency axis, certified under the #197 hard gate. Where the run "
        "includes dp_replay K>1 cells (--dp-k-grid, divergence-policy "
        "report), they measure how the schedule degrades when executed late "
        "and are summarized in their own section, separate from the "
        "heuristic's fall points.",
        "",
        "## Per-cell survival",
        "",
        "| Cell (realized cadence) | n | median S | median S 95% CI | P(S=1) | "
        "P(S=1) 95% | flags |",
        "|---|---:|---:|---|---:|---|---|",
    ]
    for cell in analysis["cells"]:
        flags = []
        if cell.get("deterministic"):
            flags.append("deterministic")
        if cell.get("plan_divergence_flagged"):
            flags.append("plan_divergence")
        if cell.get("cell_invalid_infra"):
            flags.append("infra_invalid")
        tol = cell.get("cadence_tolerance")
        if tol is not None and not tol["within_tolerance"]:
            flags.append(
                f"cadence_off_{tol['deviation_frac'] * 100:.0f}pct"
            )
        lines.append(
            f"| {_cell_label(cell)} | {cell['n']} | {_median_cell(cell)} | "
            f"{_median_ci_cell(cell)} | {_p_s1_point(cell)} | "
            f"{_p_s1_cell(cell)} | {', '.join(flags) or '-'} |"
        )

    lines += [
        "",
        "## Exclusion accounting",
        "",
        "infra_excluded and seed-0 (smoke) rows are excluded from denominators "
        "but tallied here; dp_replay plan_divergence episodes are excluded from "
        "the roofline estimand and flag the cell (#197). Terminal losses are "
        "measurements; action/wall caps are right-censored. Attempt accounting "
        "uses every retry while final measurements use the latest attempt.",
        "",
        "| Cell | final measurements | attempts | attempt infra | smoke | "
        "plan div | no survival | infra frac | invalid |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for cell in analysis["cells"]:
        acc = cell["accounting"]
        final_acc = cell["final_accounting"]
        attempts = sum(acc.values())
        lines.append(
            f"| {cell['controller']}/{cell['level']}/{cell['cadence_arm']} | "
            f"{final_acc['included']} | {attempts} | {acc['infra']} | {acc['smoke']} | "
            f"{acc['plan_divergence']} | {acc['no_survival']} | "
            f"{cell['infra_fraction']:.2f} | "
            f"{'YES' if cell['cell_invalid_infra'] else '-'} |"
        )

    lines += ["", "## Fall points (median S < 0.5, realized-gap bracket)", ""]
    lines += [
        "| Controller | Level | status | bracket (realized gap) |",
        "|---|---|---|---|",
    ]
    for entry in analysis["fall_points"]:
        bracket = entry["bracket"]
        if bracket is None:
            bracket_str = "-"
        else:
            lo = bracket["lower_gap"]
            hi = bracket["upper_gap"]
            lo_str = f"{lo:.1f}" if lo is not None else "below"
            hi_str = f"{hi:.1f}" if hi is not None else "above"
            bracket_str = f"[{lo_str}, {hi_str}]"
        lines.append(
            f"| {entry['controller']} | {entry['level']} | {entry['status']} | "
            f"{bracket_str} |"
        )

    lc = analysis["latency_and_contrasts"]
    lines += [
        "",
        "## Latency cost and confirmatory contrasts",
        "",
        lc["note"],
        "",
        "| Contrast | status | n pairs | mean (paused - replay) | p raw | p Holm |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for entry in lc["confirmatory_contrasts"]:
        lines.append(
            f"| {entry['contrast']} | {entry['status']} | {entry['n_pairs']} | "
            f"{_fmt(entry['mean_paused_minus_rthigh'])} | "
            f"{_fmt(entry['p_value_raw'])} | {_fmt(entry['p_value_holm'])} |"
        )

    mc = analysis["matched_cadence"]
    lines += [
        "",
        "## Cross-stratum comparison at MATCHED realized cadence",
        "",
        mc["note"],
        "",
    ]
    for level in ("L0", "L1"):
        pl = mc["per_level"][level]
        thr = pl["holdable_gap_threshold"]
        curve = ", ".join(
            f"gap {p['realized_gap']}->{p['median_s']}"
            for p in pl["heuristic_gap_curve"]
        )
        lines += [
            f"### {level}",
            "",
            f"Heuristic gap->median_S curve: {curve}.",
            f"Holdable-cadence threshold (largest gap the heuristic still "
            f"holds, S>={HOLDABLE_WIN_THRESHOLD}): "
            f"{thr if thr is not None else 'never holds'}.",
            "",
            "| LLM cell | realized gap | LLM median S | heuristic S at same "
            "gap | measured bracket (below / above) | segment width | "
            "LLM <= heuristic | gap above holdable threshold |",
            "|---|---:|---:|---:|---|---:|---|---|",
        ]
        for r in pl["llm_cells"]:
            lo = r.get("heuristic_bracket_below")
            hi = r.get("heuristic_bracket_above")
            bracket = (
                (f"gap {lo['realized_gap']}->{lo['median_s']}" if lo else "-")
                + " / "
                + (f"gap {hi['realized_gap']}->{hi['median_s']}" if hi else "-")
            )
            lines.append(
                f"| {r['controller']}/{r['cadence_arm']} | "
                f"{_fmt(r['realized_gap'], '.1f')} | "
                f"{_fmt(r['llm_median_s'])} | "
                f"{_fmt(r['heuristic_matched_median_s'])} | "
                f"{bracket} | "
                f"{_fmt(r.get('interp_segment_width'), '.1f')} | "
                f"{r['llm_at_or_below_heuristic']} | "
                f"{r['gap_exceeds_holdable_threshold']} |"
            )
        lines.append("")

    dpk = analysis.get("dp_replay_under_k") or {}
    if dpk.get("per_level"):
        lines += [
            "## dp_replay under a K-gate (measured cadence arm)",
            "",
            dpk["note"],
            "",
        ]
        for level, arms in dpk["per_level"].items():
            lines += [
                f"### {level}",
                "",
                "| nominal K | n | realized gap | median S | wins | "
                "median overrun rounds | median max round overrun (ticks) |",
                "|---:|---:|---:|---:|---:|---:|---:|",
            ]
            for a in arms:
                lines.append(
                    f"| {a['nominal_k']} | {a['n']} | "
                    f"{_fmt(a['realized_gap'], '.1f')} | "
                    f"{_fmt(a['median_s'])} | {a['wins']} | "
                    f"{_fmt(a['median_overrun_rounds'], '.0f')} | "
                    f"{_fmt(a['median_max_round_overrun_ticks'], '.0f')} |"
                )
            lines.append("")
    return "\n".join(lines) + "\n"


def resolve_summary_path(target: Path) -> Path:
    if target.is_dir():
        return target / "summary.jsonl"
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "runs",
        type=Path,
        nargs="+",
        help="one or more run directories containing summary.jsonl, or "
        "summary.jsonl paths; rows are combined before latest-attempt filtering",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="output directory for analysis.json and report.md "
        "(default: <run>/analysis)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="base rng seed for the bootstrap and permutation tests "
        "(determinism)",
    )
    parser.add_argument(
        "--bootstrap",
        type=int,
        default=10000,
        help="bootstrap resample count B (default 10000)",
    )
    args = parser.parse_args()

    summary_paths = [resolve_summary_path(run) for run in args.runs]
    missing = [path for path in summary_paths if not path.exists()]
    if missing:
        parser.error(
            "summary.jsonl not found: " + ", ".join(str(path) for path in missing)
        )

    out_dir = args.out_dir
    if out_dir is None:
        first_run = args.runs[0]
        base = first_run if first_run.is_dir() else summary_paths[0].parent
        out_dir = base / "analysis"
    out_dir.mkdir(parents=True, exist_ok=True)

    analysis = build_analysis(summary_paths, args.seed, args.bootstrap)
    (out_dir / "analysis.json").write_text(
        json.dumps(analysis, indent=2, sort_keys=False) + "\n"
    )
    report_path = out_dir / "report.md"
    report_path.write_text(render_report(analysis))
    print(report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

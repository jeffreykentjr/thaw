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


BASE_LEVELS = ("L0", "L1")


def level_order(levels) -> list[str]:
    """Report order for level labels: L0 and L1 first when present, then
    every other label (axis and gradient levels) sorted."""
    present = {str(level) for level in levels if level is not None}
    head = [level for level in BASE_LEVELS if level in present]
    return head + sorted(present - set(BASE_LEVELS))


_RATE_FIELDS = ("cadence_nominal.tick_rate", "latency_replay_rate")


def _replay_rates(row: dict) -> tuple:
    nominal = row.get("cadence_nominal")
    nominal_rate = nominal.get("tick_rate") if isinstance(nominal, dict) else None
    return (nominal_rate, row.get("latency_replay_rate"))


def latest_attempts(rows: list[dict]) -> list[dict]:
    """Keep the latest attempt per (condition_id, seed).

    Rows that share a key but carry different replay rates are refused: the
    replay arm is named by its position in --llm-rt-rates (replay_f<index>),
    not by the rate, so runs at two rates share condition ids and the dedupe
    would silently keep one rate's row over the other's
    (docs/experiments/timing_correction.md, replay-rate decision)."""
    latest: dict[tuple, dict] = {}
    rates: dict[tuple, tuple] = {}
    for row in rows:
        key = (row.get("condition_id"), row.get("seed"))
        row_rates = _replay_rates(row)
        seen = rates.get(key)
        if seen is not None:
            for field, before, now in zip(_RATE_FIELDS, seen, row_rates):
                if before is None or now is None:
                    continue
                if float(before) != float(now):
                    raise ValueError(
                        f"replay rate collision for condition {key[0]!r} "
                        f"seed {key[1]}: {field} is {before} in one row and "
                        f"{now} in another; replay_f<index> names the position "
                        f"in --llm-rt-rates, not the rate, so runs at "
                        f"different rates must be analyzed separately "
                        f"(docs/experiments/timing_correction.md)"
                    )
        rates[key] = tuple(
            now if now is not None else before
            for before, now in zip(seen or (None, None), row_rates)
        )
        current = latest.get(key)
        if current is None or int(row.get("attempt", 1)) >= int(
            current.get("attempt", 1)
        ):
            latest[key] = row
    return list(latest.values())


def is_scenario_result(row: dict) -> bool:
    """Recognize scenario rows even when a censored row has no terminal mode."""
    return (row.get("mode") == "scenario" or row.get("scenario_results") is not None
            or row.get("outcome") in ("partial", "timeout")
            or row.get("config") in ("flood_recovery_supply_dev",
                                     "flood_recovery_supply_control_dev"))


def classify(row: dict) -> str:
    """Partition a row for exclusion accounting. Priority order matters: smoke
    first (seed 0 never enters any denominator), then infra, then dp_replay
    plan_divergence, then missing survival, else included."""
    if is_scenario_result(row):
        raise ValueError("scenario results are not endurance survival data; "
                         "use analyze_recovery_pilot.py for the recovery mission")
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


def _median_int_field(rows: list[dict], key: str) -> float | None:
    values = [
        float(row[key]) for row in rows
        if isinstance(row.get(key), (int, float)) and not isinstance(row.get(key), bool)
    ]
    return statistics.median(values) if values else None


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
        "median_latency_replay_total_ticks": _median_int_field(
            included, "latency_replay_total_ticks"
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


def row_controller_key(row: dict):
    """The controller a row is grouped under. A per-agent LLM row (summary
    field architecture, run_level_matrix --architecture) is its own
    controller, controller + its condition-id suffix from "_peragent" on
    ("_peragent", or with the P1 messaging and scripted-seat suffixes
    "_peragentmsg", "_peragentmsgnowake", "_peragent_seat1heuristiccomms"
    and so on), so it is never pooled with the centralized rows of the same
    arm or with another per-agent variant."""
    controller = row.get("controller")
    if row.get("architecture") == "per-agent" and controller is not None:
        condition_id = str(row.get("condition_id") or "")
        index = condition_id.find("_peragent")
        if index >= 0:
            return controller + condition_id[index:]
        return f"{controller}_peragent"
    return controller


def build_cells(
    rows: list[dict], base_seed: int, repeats: int,
    *, all_attempt_rows: list[dict] | None = None,
) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        key = (row_controller_key(row), row.get("level"), row.get("cadence_arm"))
        groups[key].append(row)
    attempt_groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in all_attempt_rows or rows:
        key = (row_controller_key(row), row.get("level"), row.get("cadence_arm"))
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


def paired_diff_bounds(paused: dict, rt_high: dict) -> dict:
    """Partial identification of the paused-minus-realtime-high S contrast when
    some episodes are right-censored (a cap hit while the episode was alive).

    Each cell carries s_bounds_by_seed: [lower, upper] per seed, where a
    censored episode is bounded [observed_survival_fraction, 1.0] and a terminal
    one collapses to a point. The per-seed difference is then bounded

        [paused_lower - rt_upper, paused_upper - rt_lower]

    and the mean paired difference is bounded by the means of those endpoints
    over the common seed set (#278). sign_identified is True when those bounds
    exclude zero, i.e. the sign of the mean paired difference is determined
    regardless of how the censored episodes resolve.

    This function does NOT return a worst-case p-value. A valid box-maximum p
    for a sign-flip test is a non-convex combinatorial optimization (the p
    depends on the whole diff vector jointly, not on each |diff| separately),
    and a per-coordinate heuristic is anti-conservative -- it can manufacture
    significance on a genuinely null contrast. Significance gating for a
    censored contrast is therefore handled conservatively by the caller (it
    contributes 1.0 to the confirmatory family); the bounds and sign here are
    descriptive partial-identification output, and the preferred remedy remains
    a targeted rerun of the censored episode to make the contrast estimable."""
    pb = paused["s_bounds_by_seed"]
    rb = rt_high["s_bounds_by_seed"]
    common = sorted(set(pb) & set(rb), key=lambda seed: int(seed))
    lower_diffs = [pb[s][0] - rb[s][1] for s in common]
    upper_diffs = [pb[s][1] - rb[s][0] for s in common]
    mean_lower = mean(lower_diffs)
    mean_upper = mean(upper_diffs)
    sign_identified = mean_lower is not None and (
        mean_lower > 0.0 or mean_upper < 0.0
    )
    return {
        "seeds": [int(s) for s in common],
        "n_pairs": len(common),
        "mean_diff_bounds": (
            [mean_lower, mean_upper] if mean_lower is not None else None
        ),
        "sign_identified": sign_identified,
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


# --------------------------------------------------------------------------- #
# Preregistered statistics beyond the sign-flip family (Amendment 1): paired
# TOST equivalence, a futility stopping rule, and the injected-latency
# re-anchor. Pure stdlib; every quantity is deterministic given the inputs.
# --------------------------------------------------------------------------- #
def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function (Lentz)."""
    max_iter = 300
    eps = 3.0e-14
    tiny = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    """I_x(a, b) for 0 <= x <= 1."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_beta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(ln_beta + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, df: int) -> float:
    """Student t cumulative distribution function via the regularized
    incomplete beta (no scipy)."""
    if df <= 0:
        raise ValueError("df must be positive")
    x = df / (df + t * t)
    tail = 0.5 * regularized_incomplete_beta(df / 2.0, 0.5, x)
    return 1.0 - tail if t >= 0 else tail


def t_quantile(p: float, df: int) -> float:
    """Inverse of t_cdf by bisection (accurate to about 1e-10)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = -1000.0, 1000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def paired_tost(diffs: list[float], margin: float, alpha: float = 0.05) -> dict:
    """Two one-sided paired t-tests of the mean difference against
    [-margin, +margin]. equivalent is True when both one-sided p values are
    below alpha, which is the same as the (1 - 2 alpha) CI lying inside the
    margin. Returns None fields with a reason when the test is undefined."""
    n = len(diffs)
    base = {
        "n": n, "margin": margin, "alpha": alpha, "mean": None, "sd": None,
        "se": None, "df": None, "t_lower": None, "t_upper": None,
        "p_lower": None, "p_upper": None, "p_tost": None, "ci90": None,
        "equivalent": None, "reason": None,
    }
    if n < 2:
        base["reason"] = "fewer than two paired differences"
        return base
    m = statistics.fmean(diffs)
    sd = statistics.stdev(diffs)
    base["mean"] = m
    base["sd"] = sd
    if sd == 0.0:
        base["reason"] = "zero variance across pairs"
        # A degenerate sample still has a point estimate: equivalence holds
        # exactly when every difference sits inside the margin.
        base["equivalent"] = abs(m) < margin
        return base
    se = sd / math.sqrt(n)
    df = n - 1
    t_lower = (m + margin) / se
    t_upper = (m - margin) / se
    p_lower = 1.0 - t_cdf(t_lower, df)
    p_upper = t_cdf(t_upper, df)
    tq = t_quantile(1.0 - alpha, df)
    base.update({
        "se": se, "df": df, "t_lower": t_lower, "t_upper": t_upper,
        "p_lower": p_lower, "p_upper": p_upper,
        "p_tost": max(p_lower, p_upper),
        "ci90": [m - tq * se, m + tq * se],
        "equivalent": p_lower < alpha and p_upper < alpha,
    })
    return base


def bootstrap_mean_ci(
    values: list[float], alpha: float, seed: int, repeats: int = 10000
) -> list[float] | None:
    """Percentile bootstrap CI for the mean at level 1 - alpha."""
    if len(values) < 2 or is_zero_variance(values):
        return None
    import random

    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(repeats):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        means.append(sum(sample) / n)
    means.sort()
    lo = means[int(round((repeats - 1) * (alpha / 2)))]
    hi = means[int(round((repeats - 1) * (1 - alpha / 2)))]
    return [lo, hi]


def futility_check(
    diffs: list[float], min_mean_diff: float, seeds: list[int] | None = None
) -> dict:
    """Futility stopping rule on the first paired differences of a running
    campaign: stop the cell when the mean paired difference is below
    min_mean_diff. Alpha-free: it can only stop, never declare."""
    n = len(diffs)
    m = statistics.fmean(diffs) if n else None
    return {
        "n": n,
        "seeds": list(seeds) if seeds is not None else None,
        "mean_diff": m,
        "min_mean_diff": min_mean_diff,
        "stop": (m is not None and m < min_mean_diff),
        "note": (
            "Stopping rule for the running campaign, evaluated on the first "
            "seeds only; not an inference about the effect."
        ),
    }


def _is_injected(cell: dict) -> bool:
    return str(cell["cadence_arm"]) == "injected"


def llm_arms_by_model_level(cells: list[dict]) -> dict[tuple, dict]:
    """Group LLM cells into paused / realtime-high / injected per
    (controller, level). The injected arm is neither paused nor realtime and
    never enters the confirmatory family."""
    grouped: dict[tuple, dict] = {}
    for cell in cells:
        if cell.get("stratum") != "llm" or cell["n"] == 0:
            continue
        key = (cell["controller"], cell["level"])
        slot = grouped.setdefault(
            key, {"paused": None, "realtime": [], "injected": None}
        )
        if _is_paused(cell):
            slot["paused"] = slot["paused"] or cell
        elif _is_injected(cell):
            slot["injected"] = slot["injected"] or cell
        elif _is_realtime(cell):
            slot["realtime"].append(cell)
    for slot in grouped.values():
        slot["rt_high"] = _rt_high_cell(slot["realtime"])
    return grouped


def _primary_for(primary_result, model: str, level: str):
    """The confirmatory entry gating an injected cell: an explicit dict, or
    the entry matching the cell's model and level from a list of contrasts
    (never "the last entry")."""
    if primary_result is None:
        return None
    if isinstance(primary_result, dict):
        return primary_result
    want = f"{model}_{level}"
    for entry in primary_result:
        if entry.get("contrast") == want or (
            entry.get("model") == model and entry.get("level") == level
        ):
            return entry
    return None


def injected_latency_contrast(
    cells: list[dict],
    primary_result,
    base_seed: int,
    repeats: int = 10000,
    alpha: float = 0.05,
) -> list[dict] | None:
    """Injected-latency re-anchor (Amendment 1 B5): injected minus paused per
    (controller, level), tested fixed-sequence after the primary. Returns None
    when no injected cell exists so existing reports render unchanged."""
    grouped = llm_arms_by_model_level(cells)
    entries = []
    for (model, level), slot in sorted(
        grouped.items(), key=lambda item: (str(item[0][0]), str(item[0][1]))
    ):
        paused = slot["paused"]
        injected = slot["injected"]
        if injected is None or paused is None:
            continue
        rt_high = slot["rt_high"]
        clean = paired_diffs(injected, paused)
        p_raw = sign_flip_p_value(
            clean["diffs"], cell_rng_seed(base_seed, ("injected", model, level))
        )
        bounds = paired_diff_bounds(injected, paused)
        estimable = (
            paused.get("n_censored", 0) == 0
            and injected.get("n_censored", 0) == 0
        )
        primary = _primary_for(primary_result, model, level)
        gate_p = None
        gate_significant = False
        if primary is not None:
            # The family p (p_value_holm) is the family p on both paths: the
            # raw p under a single primary, the Holm p under a family, and
            # 1.0 when the primary is censored. A censored primary therefore
            # never opens the gate, whatever its clean-pair p.
            gate_p = primary.get("p_value_holm")
            flag = primary.get("significant")
            if flag is None:
                flag = gate_p is not None and gate_p < alpha
            gate_significant = bool(flag) and gate_p is not None and gate_p < alpha
        if not gate_significant or not estimable:
            verdict = "descriptive_only"
        elif p_raw is not None and p_raw < alpha:
            verdict = "significant"
        else:
            verdict = "not_significant"
        entries.append({
            "model": model,
            "level": level,
            "n_pairs": clean["n_pairs"],
            "seeds": clean["seeds"],
            "diffs": clean["diffs"],
            "mean_injected_minus_paused": clean["mean_diff"],
            "mean_diff_bounds": bounds["mean_diff_bounds"],
            "sign_identified": bounds["sign_identified"],
            "p_value_raw": p_raw,
            "alpha": alpha,
            "estimable": estimable,
            "censored_paused": paused.get("n_censored", 0),
            "censored_injected": injected.get("n_censored", 0),
            "gate": (
                f"{primary.get('model')}_{primary.get('level')}"
                if primary else None
            ),
            "gate_p": gate_p,
            "gate_significant": gate_significant,
            "verdict": verdict,
            "dose": {
                "paused_realized_gap": paused.get("realized_gap"),
                "injected_realized_gap": injected.get("realized_gap"),
                "replay_realized_gap": (
                    rt_high.get("realized_gap") if rt_high else None
                ),
                "paused_median_replay_ticks": paused.get(
                    "median_latency_replay_total_ticks"
                ),
                "injected_median_replay_ticks": injected.get(
                    "median_latency_replay_total_ticks"
                ),
                "replay_median_replay_ticks": (
                    rt_high.get("median_latency_replay_total_ticks")
                    if rt_high else None
                ),
            },
            "note": (
                "Fixed-sequence secondary: tested at alpha only when the "
                "primary contrast is significant; descriptive otherwise."
            ),
        })
    return entries or None


def _design_field(prereg, name: str):
    """A design field as plain dicts (prereg.py holds frozen dataclasses;
    the analysis code reads mapping-style)."""
    import dataclasses

    design = getattr(prereg, "design", prereg)
    if isinstance(design, dict):
        value = design.get(name)
    else:
        value = getattr(design, name, None)

    def plain(obj):
        if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
            return dataclasses.asdict(obj)
        if isinstance(obj, (list, tuple)):
            return [plain(x) for x in obj]
        return obj

    return plain(value)


def prereg_analysis(
    lc: dict, cells: list[dict], prereg, base_seed: int, repeats: int
) -> tuple[dict, dict]:
    """Apply the preregistered roles to the full-family latency_cost output.
    Returns the replaced latency_and_contrasts block and the prereg block."""
    grouped = llm_arms_by_model_level(cells)
    by_name = {f"{e['model']}_{e['level']}": e for e in lc["latency_cost"]}

    def diffs_for(controller: str, level: str) -> dict | None:
        slot = grouped.get((controller, level))
        if not slot or slot["paused"] is None or slot["rt_high"] is None:
            return None
        return paired_diffs(slot["paused"], slot["rt_high"])

    primary_spec = _design_field(prereg, "primary") or {}
    alpha = float(primary_spec.get("alpha", 0.05))
    primary_name = f"{primary_spec.get('controller')}_{primary_spec.get('level')}"
    primary_entry = by_name.get(primary_name)
    confirmatory = []
    if primary_entry is not None:
        p_raw = primary_entry["p_value_raw"] if primary_entry["gates_significance"] else None
        family_p = p_raw if primary_entry["gates_significance"] else 1.0
        confirmatory.append({
            "contrast": primary_name,
            "model": primary_entry["model"],
            "level": primary_entry["level"],
            "n_pairs": primary_entry["n_pairs"],
            "mean_paused_minus_rthigh": primary_entry["mean_paused_minus_rthigh"],
            "mean_diff_bounds": primary_entry["mean_diff_bounds"],
            "sign_identified": primary_entry["sign_identified"],
            "p_value_raw": primary_entry["p_value_raw"],
            "gates_significance": primary_entry["gates_significance"],
            # Single test at alpha: no adjustment. The key is kept for schema
            # stability and equals the family p (1.0 when censored).
            "p_value_holm": family_p,
            "alpha": alpha,
            "significant": (family_p is not None and family_p < alpha),
            "status": primary_entry["status"],
            "role": "primary",
        })

    equivalence = []
    for spec in _design_field(prereg, "equivalence") or ():
        name = f"{spec['controller']}_{spec['level']}"
        entry = by_name.get(name)
        d = diffs_for(spec["controller"], spec["level"])
        if entry is None or d is None:
            continue
        margin = float(spec["margin"])
        secondary = spec.get("secondary_margin")
        eq_alpha = float(spec.get("alpha", 0.05))
        tost = paired_tost(d["diffs"], margin, eq_alpha)
        tost_secondary = (
            paired_tost(d["diffs"], float(secondary), eq_alpha)
            if secondary is not None else None
        )
        equivalence.append({
            "contrast": name,
            "model": spec["controller"],
            "level": spec["level"],
            "role": "equivalence",
            "n_pairs": d["n_pairs"],
            "seeds": d["seeds"],
            "mean_paused_minus_rthigh": d["mean_diff"],
            "margin": margin,
            "tost": tost,
            "secondary_margin": secondary,
            "tost_secondary": tost_secondary,
            "mean_ci90_bootstrap": bootstrap_mean_ci(
                d["diffs"], 0.10,
                cell_rng_seed(base_seed, ("equivalence", spec["controller"], spec["level"])),
                repeats,
            ),
            "mean_diff_bounds": entry["mean_diff_bounds"],
            "sign_identified": entry["sign_identified"],
            "status": entry["status"],
            "censored_paused": entry["censored_paused"],
            "censored_replay": entry["censored_replay"],
            # Complete-case TOST gates an equivalence claim only when no
            # episode is censored (censoring is informative: a capped-alive
            # episode was surviving well). Otherwise the TOST is descriptive
            # and the claim rests on a targeted rerun.
            "gates_equivalence": entry["status"] == "estimable",
            "equivalent": (
                tost["equivalent"] if entry["status"] == "estimable" else None
            ),
        })

    descriptive = []
    for spec in _design_field(prereg, "descriptive") or ():
        name = f"{spec['controller']}_{spec['level']}"
        entry = by_name.get(name)
        if entry is None:
            continue
        descriptive.append({
            "contrast": name, "role": "descriptive",
            "n_pairs": entry["n_pairs"],
            "mean_paused_minus_rthigh": entry["mean_paused_minus_rthigh"],
            "mean_diff_bounds": entry["mean_diff_bounds"],
            "median_diff_ci95": entry["median_diff_ci95"],
            "status": entry["status"],
            "note": "Descriptive manipulation check; no test.",
        })

    futility = None
    fut_spec = _design_field(prereg, "futility")
    if fut_spec:
        if "controller" in fut_spec and "level" in fut_spec:
            controller, level = str(fut_spec["controller"]), str(fut_spec["level"])
        else:
            controller, level = str(fut_spec["contrast"]).rsplit("_", 1)
        d = diffs_for(controller, level)
        if d is not None:
            after_n = int(fut_spec["after_n"])
            campaign_seeds = [int(x) for x in (_design_field(prereg, "campaign_seeds") or [])]
            # B4: the look happens after seeds 1..after_n of the campaign are
            # settled in both arms, never after the first after_n clean pairs
            # in whatever order they arrived.
            look_seeds = campaign_seeds[:after_n] if campaign_seeds else sorted(d["seeds"])[:after_n]
            by_seed = dict(zip(d["seeds"], d["diffs"]))
            missing = [seed for seed in look_seeds if seed not in by_seed]
            present = [seed for seed in look_seeds if seed in by_seed]
            futility = futility_check(
                [by_seed[seed] for seed in present],
                float(fut_spec["min_mean_diff"]),
                seeds=present,
            )
            futility["contrast"] = fut_spec.get("contrast") or f"{controller}_{level}"
            futility["after_n"] = after_n
            futility["look_seeds"] = look_seeds
            futility["missing_seeds"] = missing
            futility["applicable"] = not missing and len(present) == after_n
            if missing:
                futility["stop"] = False
                futility["note"] = (
                    "not applicable: seeds "
                    f"{missing} have no clean pair yet (censored, infra, or unrun)"
                )

    new_lc = dict(lc)
    new_lc["confirmatory_contrasts"] = confirmatory
    new_lc["family_size"] = len(confirmatory)
    new_lc["note"] = (
        f"Preregistered roles ({getattr(prereg, 'name', 'prereg')}): the single "
        f"confirmatory contrast is {primary_name} at alpha {alpha} (no "
        "multiplicity family). Equivalence cells use paired TOST; descriptive "
        "cells carry no test. latency_cost lists every model x level."
    )
    prereg_block = {
        "name": getattr(prereg, "name", "prereg"),
        "primary": confirmatory[0] if confirmatory else None,
        "equivalence": equivalence,
        "descriptive": descriptive,
        "futility": futility,
    }
    return new_lc, prereg_block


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
        estimable = (
            paused.get("n_censored", 0) == 0
            and rt_high.get("n_censored", 0) == 0
        )
        contrast_seed = cell_rng_seed(base_seed, ("contrast", model, level))
        # Clean paired differences over seeds terminal in BOTH arms. When no
        # episode is censored these ARE the full sample.
        clean = paired_diffs(paused, rt_high)
        clean_p = sign_flip_p_value(clean["diffs"], contrast_seed)
        ci = bootstrap_median_ci(
            clean["diffs"],
            repeats,
            cell_rng_seed(base_seed, ("latency", model, level)),
        ) if clean["n_pairs"] > 1 else None

        if estimable:
            status = "estimable"
            bounds = None
            sign_identified = None
            # No censoring: the clean pairs are the full sample and their
            # sign-flip p gates significance.
            family_p = clean_p
        else:
            # Partial identification (#278): a censored episode no longer voids
            # the whole contrast. Report the clean-pair point estimate and the
            # mean-difference bounds descriptively, but do NOT let a censored
            # contrast gate significance: contribute 1.0 to the confirmatory
            # family. A per-coordinate "worst-case" sign-flip p is
            # anti-conservative and can manufacture significance (red-team
            # CRITICAL), and a valid box-maximum p is intractable here.
            # Complete-case p is also unsafe because censoring is informative
            # (a capped-alive episode was surviving well, so dropping it biases
            # the replay arm downward). The sound path to a significant censored
            # contrast is a targeted rerun that makes it estimable.
            bounds_info = paired_diff_bounds(paused, rt_high)
            bounds = bounds_info["mean_diff_bounds"]
            sign_identified = bounds_info["sign_identified"]
            status = (
                "partially_identified"
                if sign_identified or clean["n_pairs"] > 0
                else "not_estimable_censoring"
            )
            family_p = 1.0
        entry = {
            "model": model,
            "level": level,
            "rt_high_arm": rt_high["cadence_arm"],
            "rt_high_realized_gap": rt_high["realized_gap"],
            "n_pairs": clean["n_pairs"],
            "seeds": clean["seeds"],
            "mean_paused_minus_rthigh": (
                clean["mean_diff"] if clean["n_pairs"] else None
            ),
            "mean_diff_bounds": bounds,
            "sign_identified": sign_identified,
            "median_diff_ci95": ci,
            # Complete-case sign-flip p over the clean pairs. Gates significance
            # ONLY when the contrast is fully estimable; for a censored contrast
            # it is descriptive and does not enter the Holm family.
            "p_value_raw": clean_p,
            "gates_significance": estimable,
            "status": status,
            "censored_paused": paused.get("n_censored", 0),
            "censored_replay": rt_high.get("n_censored", 0),
        }
        latency_cost.append(entry)
        contrasts_raw[name] = entry
        # A defined contrast (both arms present) always stays in the Holm
        # family so the family size is stable (review finding: family < 4). An
        # estimable contrast contributes its real p; a censored contrast
        # contributes 1.0 and therefore cannot manufacture a significant Holm
        # verdict.
        contrast_pvalues.append((name, 1.0 if family_p is None else family_p))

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
                "mean_diff_bounds": entry["mean_diff_bounds"],
                "sign_identified": entry["sign_identified"],
                "p_value_raw": entry["p_value_raw"],
                "gates_significance": entry["gates_significance"],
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
    for level in level_order(c["level"] for c in cells):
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
    prereg=None,
) -> dict:
    summary_paths = (
        [summary_path] if isinstance(summary_path, Path) else list(summary_path)
    )
    raw_rows = [
        row for path in summary_paths for row in read_jsonl(path)
    ]
    if any(is_scenario_result(row) for row in raw_rows):
        raise ValueError("scenario results are not endurance survival data; "
                         "use analyze_recovery_pilot.py for the recovery mission")
    rows = latest_attempts(raw_rows)
    cells = build_cells(rows, base_seed, repeats, all_attempt_rows=raw_rows)
    lc = latency_cost_and_contrasts(cells, base_seed, repeats)
    prereg_block = None
    if prereg is not None:
        lc, prereg_block = prereg_analysis(lc, cells, prereg, base_seed, repeats)
    injected_spec = _design_field(prereg, "injected") if prereg is not None else None
    if injected_spec:
        gate_name = f"{injected_spec['controller']}_{injected_spec['level']}"
    else:
        gate_name = None
    contrasts = [
        dict(entry, family_size=lc["family_size"])
        for entry in lc["confirmatory_contrasts"]
    ]
    if gate_name is not None:
        contrasts = [c for c in contrasts if c.get("contrast") == gate_name]
    injected = injected_latency_contrast(cells, contrasts, base_seed, repeats)
    analysis = {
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
        "latency_and_contrasts": lc,
        "matched_cadence": matched_cadence_comparison(cells),
        "dp_replay_under_k": dp_replay_under_k(rows),
    }
    if prereg_block is not None:
        analysis["prereg"] = prereg_block
    if injected is not None:
        analysis["injected_latency_contrast"] = injected
    return analysis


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

    prereg = analysis.get("prereg")
    if prereg:
        lines += _render_prereg_sections(prereg)
    injected = analysis.get("injected_latency_contrast")
    if injected:
        lines += _render_injected_section(injected)

    mc = analysis["matched_cadence"]
    lines += [
        "",
        "## Cross-stratum comparison at MATCHED realized cadence",
        "",
        mc["note"],
        "",
    ]
    for level, pl in mc["per_level"].items():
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


def _render_prereg_sections(prereg: dict) -> list[str]:
    lines = [
        "",
        f"## Preregistered analysis ({prereg['name']})",
        "",
    ]
    primary = prereg.get("primary")
    if primary:
        lines += [
            f"Primary contrast {primary['contrast']}: n pairs {primary['n_pairs']}, "
            f"mean (paused - replay) {_fmt(primary['mean_paused_minus_rthigh'])}, "
            f"p {_fmt(primary['p_value_raw'])} at alpha {primary['alpha']}, "
            f"status {primary['status']}, "
            f"{'significant' if primary['significant'] else 'not significant'}.",
        ]
    else:
        lines.append("Primary contrast: not present in this run.")
    if prereg.get("equivalence"):
        lines += [
            "",
            "Equivalence cells (paired TOST; equivalent when both one-sided p "
            "values are below alpha):",
            "",
            "| Contrast | n pairs | mean | 90pct CI (t) | margin | p TOST | equivalent | secondary margin | p TOST secondary | status |",
            "|---|---:|---:|---|---:|---:|---|---:|---:|---|",
        ]
        for e in prereg["equivalence"]:
            t = e["tost"]
            ts = e.get("tost_secondary") or {}
            ci = t.get("ci90")
            ci_txt = f"[{_fmt(ci[0])}, {_fmt(ci[1])}]" if ci else "-"
            lines.append(
                f"| {e['contrast']} | {e['n_pairs']} | "
                f"{_fmt(e['mean_paused_minus_rthigh'])} | {ci_txt} | "
                f"{e['margin']} | {_fmt(t.get('p_tost'), '.4f')} | "
                f"{e['equivalent']} | {e.get('secondary_margin')} | "
                f"{_fmt(ts.get('p_tost'), '.4f')} | {e['status']} |"
            )
    if prereg.get("descriptive"):
        lines += ["", "Descriptive cells (no test):", ""]
        for e in prereg["descriptive"]:
            lines.append(
                f"- {e['contrast']}: n pairs {e['n_pairs']}, mean "
                f"{_fmt(e['mean_paused_minus_rthigh'])}, status {e['status']}."
            )
    fut = prereg.get("futility")
    if fut:
        lines += [
            "",
            f"Futility look on {fut['contrast']} after {fut['after_n']} seeds "
            f"(seeds {fut['seeds']}): mean paired difference "
            f"{_fmt(fut['mean_diff'])} against the floor {fut['min_mean_diff']}; "
            f"{'STOP' if fut['stop'] else 'continue'}"
            f"{'' if fut['applicable'] else ' (not yet applicable: fewer seeds than the look)'}. "
            + fut["note"],
        ]
    return lines


def _render_injected_section(entries: list[dict]) -> list[str]:
    lines = [
        "",
        "## Injected-latency re-anchor (fixed-sequence after the primary)",
        "",
        "| Contrast | n pairs | mean (injected - paused) | p raw | gate | gate p | verdict | bounds |",
        "|---|---:|---:|---:|---|---:|---|---|",
    ]
    for e in entries:
        b = e.get("mean_diff_bounds")
        b_txt = f"[{_fmt(b[0])}, {_fmt(b[1])}]" if b else "-"
        lines.append(
            f"| {e['model']}_{e['level']} | {e['n_pairs']} | "
            f"{_fmt(e['mean_injected_minus_paused'])} | {_fmt(e['p_value_raw'])} | "
            f"{e['gate']} | {_fmt(e['gate_p'])} | {e['verdict']} | {b_txt} |"
        )
        d = e["dose"]
        lines.append("")
        lines.append(
            f"Dose check {e['model']}_{e['level']}: realized gap paused "
            f"{_fmt(d['paused_realized_gap'], '.1f')}, injected "
            f"{_fmt(d['injected_realized_gap'], '.1f')}, replay "
            f"{_fmt(d['replay_realized_gap'], '.1f')}; median replay ticks "
            f"injected {_fmt(d['injected_median_replay_ticks'], '.0f')} vs replay "
            f"{_fmt(d['replay_median_replay_ticks'], '.0f')}."
        )
    lines.append("")
    lines.append(entries[0]["note"])
    return lines


def load_prereg(name: str):
    """Resolve a preregistration by name from tools/experiments/prereg.py."""
    import importlib
    import sys as _sys

    here = str(Path(__file__).resolve().parent)
    if here not in _sys.path:
        _sys.path.insert(0, here)
    module = importlib.import_module("prereg")
    key = name.upper()
    if not hasattr(module, key):
        raise ValueError(f"unknown preregistration {name!r}")
    return getattr(module, key)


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
    parser.add_argument(
        "--prereg",
        choices=["amendment1"],
        default=None,
        help="apply the preregistered roles (single primary, equivalence "
        "cells, futility look, injected re-anchor); omit to keep the "
        "historical Holm-of-4 family",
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

    prereg = load_prereg(args.prereg) if args.prereg else None
    analysis = build_analysis(summary_paths, args.seed, args.bootstrap, prereg=prereg)
    (out_dir / "analysis.json").write_text(
        json.dumps(analysis, indent=2, sort_keys=False) + "\n"
    )
    report_path = out_dir / "report.md"
    report_path.write_text(render_report(analysis))
    print(report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

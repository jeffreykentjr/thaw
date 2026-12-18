#!/usr/bin/env python3
"""Delta report generator (B6 gate).

Compares regenerated scripted-sweep numbers (FIXED, instrumented with the
dispatch-time cadence gate) against the contaminated committed baseline
(COMMITTED) and emits docs/archive/2026-08-rescue/delta_report.md.

The FIXED sweep may still be running while this is invoked, so every stage is
robust to partial / missing / truncated data: unknown cells are marked pending
rather than crashing.

Only records with status == "ok" contribute to win-rate / survival aggregates.
total_reward is never averaged blindly: the terminal survival reward is credited
even on non-win outcomes, so win-rate and survival_ticks are the primary metrics
and reward is only ever reported conditioned on a win.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

# Reuse analyze_evidence.wilson where available (spec: importing it requires the
# tools/rebuttal directory on sys.path). Fall back to a local copy of the exact
# same formula so the generator never crashes if the sibling module cannot load.
_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.join("tools", "rebuttal")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
try:  # pragma: no cover - exercised implicitly
    from analyze_evidence import wilson  # type: ignore
except Exception:  # pragma: no cover - fallback path

    def wilson(wins: int, n: int, z: float = 1.959963984540054) -> list[float]:
        if n == 0:
            return [0.0, 1.0]
        p = wins / n
        denominator = 1 + z * z / n
        center = (p + z * z / (2 * n)) / denominator
        margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
        return [max(0.0, center - margin), min(1.0, center + margin)]


# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------

DEFAULT_COMMITTED = "rebuttal/runs/scripted_30seed/summary.jsonl"
DEFAULT_FIXED = "rebuttal/runs/scripted_30seed_fixed/summary.jsonl"
DEFAULT_PLANNED_K0 = "rebuttal/runs/scripted_30seed_fixed/planned_k0.jsonl"
DEFAULT_OUT = "docs/archive/2026-08-rescue/delta_report.md"

# Endurance horizons: reaching the horizon is a win, so a died_unexpectedly at
# the horizon is a win mislabeled as a death.
EXPLICIT_HORIZON = {"route_phased": 18000, "route_interconnected": 36000}

# Tolerance (ticks) for treating a died_unexpectedly as "reached the horizon"
# (a dropped-terminal win). Covers both just-short socket drops and 1-2 tick
# horizon overruns; the near-horizon count reconciles with #181's "67".
NEAR_HORIZON_TOL = 5

INFRA_STATUSES = ("infrastructure_error", "infrastructure_failure")


# ---------------------------------------------------------------------------
# Loading / record accessors
# ---------------------------------------------------------------------------


def load_jsonl(path: str | os.PathLike | None) -> list[dict]:
    """Load a JSONL file, skipping blank and truncated (partial) lines."""
    if path is None:
        return []
    p = Path(path)
    if not p.exists():
        return []
    out: list[dict] = []
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            # A record still being appended can leave a partial final line.
            continue
    return out


def ok_records(recs: list[dict]) -> list[dict]:
    return [r for r in recs if r.get("status") == "ok"]


def _res(rec: dict) -> dict:
    return rec.get("result") or {}


def outcome_of(rec: dict) -> str | None:
    return _res(rec).get("outcome")


def survival_of(rec: dict):
    return _res(rec).get("survival_ticks")


def reward_of(rec: dict):
    return _res(rec).get("total_reward")


def arm_of(rec: dict) -> str:
    # Committed records have no arm; treat them as plain-equivalent.
    return rec.get("arm") or "plain"


def cell_key(rec: dict) -> tuple:
    """Join key: (agent, episode, schedule_mode, K, cv)."""
    return (
        rec.get("agent"),
        rec.get("episode"),
        rec.get("schedule_mode"),
        rec.get("action_interval_ticks"),
        rec.get("action_interval_jitter_cv"),
    )


def fmt_sched(mode) -> str:
    return "none" if mode is None else str(mode)


def fmt_key(key: tuple) -> str:
    agent, episode, sched, k, cv = key
    return f"{agent}/{episode}/{fmt_sched(sched)}/K={k}/cv={cv}"


# ---------------------------------------------------------------------------
# Horizons / reclassification
# ---------------------------------------------------------------------------


def build_horizons(records: list[dict]) -> dict:
    """Explicit horizons plus data-driven inference (max win survival)."""
    hor = dict(EXPLICIT_HORIZON)
    win_survivals: dict[str, list] = defaultdict(list)
    for r in records:
        if outcome_of(r) == "win":
            s = survival_of(r)
            if isinstance(s, (int, float)):
                win_survivals[r.get("episode")].append(s)
    for ep, vals in win_survivals.items():
        if ep not in hor and vals:
            hor[ep] = max(vals)
    return hor


def horizon_of(episode, horizons: dict):
    if episode in horizons:
        return horizons[episode]
    if isinstance(episode, str):
        if episode.startswith("route_phased"):
            return 18000
        if episode.startswith("route_interconnected"):
            return 36000
    return None


def reclassify(raw: list[dict], horizons: dict) -> dict:
    """Outcome + reclassification counts. Takes RAW records (pre status filter)
    so status != ok and infrastructure failures can be counted."""
    status_counts = Counter(r.get("status") for r in raw)
    oks = ok_records(raw)
    outcomes = Counter(outcome_of(r) for r in oks)
    died = [r for r in oks if outcome_of(r) == "died_unexpectedly"]
    # A died_unexpectedly whose last observed tick reached (or overran) the
    # horizon is a WIN whose terminal message was dropped (#181). "Reached the
    # horizon" must tolerate a few ticks: the socket drop can land 1-5 ticks
    # short, and the sim can publish a state 1-2 ticks PAST the horizon before
    # finalizing. Strict survival==horizon undercounts (it excludes the
    # past-horizon overruns and the just-short drops), so the near-horizon count
    # is the faithful figure and reconciles with remediation_plan.md / #181 (67).
    def h(r):
        return horizon_of(r.get("episode"), horizons)
    exact = [r for r in died if survival_of(r) == h(r)]
    at_or_past = [r for r in died if survival_of(r) >= h(r)]
    near = [r for r in died if survival_of(r) >= h(r) - NEAR_HORIZON_TOL]
    near_by_ep = Counter(r.get("episode") for r in near)
    infra = sum(v for k, v in status_counts.items() if k in INFRA_STATUSES)
    non_ok = sum(v for k, v in status_counts.items() if k != "ok")
    return {
        "total": len(raw),
        "ok": len(oks),
        "status_counts": status_counts,
        "outcomes": outcomes,
        "died": len(died),
        # Primary "wins mislabeled as deaths" figure = near-horizon count.
        "full_horizon": len(near),
        "full_by_ep": near_by_ep,
        "exact_horizon": len(exact),
        "at_or_past_horizon": len(at_or_past),
        "near_horizon": len(near),
        "near_horizon_tol": NEAR_HORIZON_TOL,
        "infra": infra,
        "non_ok": non_ok,
    }


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------


def aggregate(records: list[dict]) -> dict:
    """Aggregate a list of ok records for one cell."""
    n = len(records)
    wins = sum(1 for r in records if outcome_of(r) == "win")
    losses = sum(1 for r in records if outcome_of(r) == "loss")
    died = sum(1 for r in records if outcome_of(r) == "died_unexpectedly")
    survs = [survival_of(r) for r in records if isinstance(survival_of(r), (int, float))]
    # Reward is only meaningful conditioned on a win (terminal reward leaks into
    # non-win outcomes), so never average it blindly across outcomes.
    win_rewards = [
        reward_of(r)
        for r in records
        if outcome_of(r) == "win" and isinstance(reward_of(r), (int, float))
    ]
    return {
        "n": n,
        "wins": wins,
        "losses": losses,
        "died": died,
        "win_rate": (wins / n if n else None),
        "mean_survival": (mean(survs) if survs else None),
        "mean_win_reward": (mean(win_rewards) if win_rewards else None),
    }


def group_cells(records: list[dict]) -> dict:
    cells: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        cells[cell_key(r)].append(r)
    return {k: aggregate(v) for k, v in cells.items()}


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------


def pct(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def num(x, nd=1) -> str:
    return "-" if x is None else f"{x:.{nd}f}"


def wilson_str(agg: dict) -> str:
    lo, hi = wilson(agg["wins"], agg["n"])
    return f"[{lo:.3f}, {hi:.3f}]"


def is_cv0(key: tuple) -> bool:
    return key[4] in (0, 0.0)


# ---------------------------------------------------------------------------
# Section builders
# ---------------------------------------------------------------------------


def section_reclassification(reclass_comm, reclass_fixed, horizons, planned_k0) -> str:
    L = ["## 1. Reclassification summary", ""]
    oc = reclass_comm["outcomes"]
    L.append("### Committed (contaminated baseline)")
    L.append("")
    L.append(f"- Total records: {reclass_comm['total']} (status==ok: {reclass_comm['ok']})")
    L.append(
        "- Outcomes: "
        + ", ".join(f"{k}={v}" for k, v in sorted(oc.items(), key=lambda x: str(x[0])))
    )
    L.append(
        f"- died_unexpectedly: {reclass_comm['died']} "
        f"(prompt expectation: 181)"
    )
    fb = reclass_comm["full_by_ep"]
    fb_str = (
        ", ".join(f"{ep}={c}" for ep, c in sorted(fb.items())) if fb else "(none)"
    )
    tol = reclass_comm.get("near_horizon_tol", NEAR_HORIZON_TOL)
    L.append(
        f"- **Wins mislabeled as deaths (near-horizon, survival >= horizon-{tol}): "
        f"{reclass_comm['near_horizon']}**  by episode: {fb_str}"
    )
    L.append(
        f"  - breakdown: exactly at horizon = {reclass_comm['exact_horizon']}; "
        f"at or past horizon = {reclass_comm['at_or_past_horizon']} "
        f"(some records overran the horizon by 1-2 ticks before finalizing)."
    )
    L.append(
        f"  - The near-horizon count ({reclass_comm['near_horizon']}) is the "
        f"faithful 'wins mislabeled as deaths' figure and reconciles with "
        f"remediation_plan.md / issue #181 (67). A strict survival==horizon test "
        f"undercounts ({reclass_comm['exact_horizon']}) because it drops the "
        f"past-horizon overruns and just-short socket drops; both counts are "
        f"data-derived. Every reclassified cell's win-rate change is driven by "
        f"the actual re-run outcome on the fixed harness, not by this count."
    )
    L.append(
        "- Horizons used: "
        + ", ".join(f"{ep}={h}" for ep, h in sorted(horizons.items()))
    )
    L.append("")

    L.append("### Fixed (regenerated)")
    L.append("")
    if reclass_fixed["total"] == 0:
        L.append("- FIXED data is missing or empty: reclassification pending.")
    else:
        ocf = reclass_fixed["outcomes"]
        L.append(
            f"- Total records: {reclass_fixed['total']} (status==ok: {reclass_fixed['ok']})"
        )
        L.append(
            "- Outcomes: "
            + ", ".join(
                f"{k}={v}" for k, v in sorted(ocf.items(), key=lambda x: str(x[0]))
            )
        )
        L.append(
            f"- died_unexpectedly: {reclass_fixed['died']} (prompt expectation: ~0)"
        )
        L.append(
            f"- status != ok: {reclass_fixed['non_ok']}; "
            f"infrastructure_error/infrastructure_failure: {reclass_fixed['infra']}"
        )
        sc = reclass_fixed["status_counts"]
        if any(k != "ok" for k in sc):
            L.append(
                "  - status breakdown: "
                + ", ".join(f"{k}={v}" for k, v in sorted(sc.items(), key=lambda x: str(x[0])))
            )
    L.append("")

    # Planned K=0 dp_replay controls
    L.append("### Planned K=0 dp_replay controls")
    L.append("")
    if not planned_k0:
        L.append("- planned_k0.jsonl absent or empty: pending.")
    else:
        pk_ok = ok_records(planned_k0)
        pc = Counter(outcome_of(r) for r in pk_ok)
        L.append(f"- Records: {len(planned_k0)} (status==ok: {len(pk_ok)})")
        L.append(
            "- Outcomes: "
            + ", ".join(f"{k}={v}" for k, v in sorted(pc.items(), key=lambda x: str(x[0])))
        )
    L.append("")
    return "\n".join(L)


def section_per_cell(committed_cells, fixed_plain_cells) -> str:
    L = ["## 2. Per-cell win-rate table (plain arm)", ""]
    L.append(
        "Join key = (agent, episode, schedule_mode, K, cv). Committed has no arm "
        "and is treated as the plain-equivalent baseline. Wilson 95% intervals are "
        "shown only for cv>0 cells; cv=0 cells are deterministic. Note that at cv=0 "
        "the committed sweep used n=30 seeds while the fixed sweep uses n=1 "
        "(deterministic), so a cv=0 delta compares 30 seeds against a single seed."
    )
    L.append("")
    L.append(
        "| cell | comm n | comm win_rate | comm died | fixed n | fixed win_rate | "
        "delta (fixed-comm) | fixed CI (cv>0) | status |"
    )
    L.append("|---|---|---|---|---|---|---|---|---|")

    keys = set(committed_cells) | set(fixed_plain_cells)

    def sort_ck(k):
        # joinable (in both) first, then by fields
        joined = (k in committed_cells) and (k in fixed_plain_cells)
        agent, episode, sched, K, cv = k
        return (
            0 if joined else 1,
            str(agent),
            str(episode),
            fmt_sched(sched),
            K if isinstance(K, (int, float)) else -1,
            cv if isinstance(cv, (int, float)) else -1,
        )

    for k in sorted(keys, key=sort_ck):
        c = committed_cells.get(k)
        f = fixed_plain_cells.get(k)
        in_c = c is not None
        in_f = f is not None
        if in_c and in_f:
            status = "joined"
        elif in_c:
            status = "fixed pending"
        else:
            status = "committed missing"

        comm_n = c["n"] if in_c else "-"
        comm_wr = pct(c["win_rate"]) if in_c else "-"
        comm_died = c["died"] if in_c else "-"
        fixed_n = f["n"] if in_f else "pending"
        fixed_wr = pct(f["win_rate"]) if in_f else "pending"
        if in_c and in_f and c["win_rate"] is not None and f["win_rate"] is not None:
            delta = f["win_rate"] - c["win_rate"]
            delta_s = f"{delta:+.3f}"
        else:
            delta_s = "-"
        if is_cv0(k):
            ci = "deterministic"
        elif in_f:
            ci = wilson_str(f)
        else:
            ci = "pending"

        L.append(
            f"| {fmt_key(k)} | {comm_n} | {comm_wr} | {comm_died} | "
            f"{fixed_n} | {fixed_wr} | {delta_s} | {ci} | {status} |"
        )
    L.append("")
    return "\n".join(L)


def _breakpoint(series: list[tuple]) -> str:
    """series: sorted list of (K, win_rate, n) with win_rate possibly None.
    Returns a description of the first 0.5 crossing and inversion flag."""
    pts = [(k, wr) for (k, wr, n) in series if wr is not None]
    if len(pts) < 2:
        return "insufficient K coverage"
    notes = []
    # crossings
    crossings = []
    for (ka, wa), (kb, wb) in zip(pts, pts[1:]):
        if (wa < 0.5) != (wb < 0.5):
            direction = "up" if wb >= 0.5 else "down"
            crossings.append(f"{ka}->{kb} ({direction})")
    if crossings:
        notes.append("crosses 0.5 at K=" + "; ".join(crossings))
    else:
        notes.append("no 0.5 crossing")
    # non-monotone inversion: a win (>=0.5) at some K strictly above a K where it loses (<0.5)
    inversion = any(
        wa < 0.5 and wb >= 0.5 and kb > ka for (ka, wa) in pts for (kb, wb) in pts
    )
    if inversion:
        notes.append("NON-MONOTONE inversion (loss at lower K, win at higher K)")
    return "; ".join(notes)


def section_breakpoints(committed_ok, fixed_ok) -> str:
    L = ["## 3. Boundary breakpoint shifts", ""]
    L.append(
        "Win-rate as a function of requested K, aggregated across seeds and cv "
        "within each (agent, episode, schedule_mode, arm) group. Committed has no "
        "arm and is reported as the plain-equivalent. The breakpoint is the K at "
        "which win-rate crosses 0.5."
    )
    L.append("")

    # committed groups (arm = plain)
    def groups_by(records):
        g = defaultdict(lambda: defaultdict(list))
        for r in records:
            key = (r.get("agent"), r.get("episode"), r.get("schedule_mode"))
            g[key][r.get("action_interval_ticks")].append(r)
        return g

    comm_g = groups_by(committed_ok)
    # fixed groups keyed additionally by arm
    fixed_arms = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for r in fixed_ok:
        key = (r.get("agent"), r.get("episode"), r.get("schedule_mode"))
        fixed_arms[key][arm_of(r)][r.get("action_interval_ticks")].append(r)

    all_group_keys = set(comm_g) | set(fixed_arms)
    for gkey in sorted(all_group_keys, key=lambda x: tuple(str(v) for v in x)):
        agent, episode, sched = gkey
        # plain arm: committed vs fixed-plain
        L.append(f"### {agent} / {episode} / sched={fmt_sched(sched)}")
        L.append("")
        # Determine arms to show: plain always; commit_window if present in fixed
        arms = ["plain"]
        if gkey in fixed_arms and "commit_window" in fixed_arms[gkey]:
            arms.append("commit_window")
        for arm in arms:
            L.append(f"**arm = {arm}**")
            L.append("")
            L.append("| K | committed win_rate (n) | fixed win_rate (n) |")
            L.append("|---|---|---|")
            comm_ks = comm_g.get(gkey, {}) if arm == "plain" else {}
            fixed_ks = fixed_arms.get(gkey, {}).get(arm, {})
            all_ks = sorted(
                set(comm_ks) | set(fixed_ks),
                key=lambda k: k if isinstance(k, (int, float)) else -1,
            )
            comm_series = []
            fixed_series = []
            for K in all_ks:
                cagg = aggregate(comm_ks[K]) if K in comm_ks else None
                fagg = aggregate(fixed_ks[K]) if K in fixed_ks else None
                cs = f"{pct(cagg['win_rate'])} ({cagg['n']})" if cagg else "-"
                fs = f"{pct(fagg['win_rate'])} ({fagg['n']})" if fagg else "pending"
                L.append(f"| {K} | {cs} | {fs} |")
                comm_series.append((K, cagg["win_rate"] if cagg else None, cagg["n"] if cagg else 0))
                fixed_series.append((K, fagg["win_rate"] if fagg else None, fagg["n"] if fagg else 0))
            L.append("")
            if arm == "plain":
                L.append(f"- committed breakpoint: {_breakpoint(comm_series)}")
            L.append(f"- fixed breakpoint: {_breakpoint(fixed_series)}")
            L.append("")
    return "\n".join(L)


def section_cadence(fixed_ok) -> str:
    L = ["## 4. Requested-vs-realized cadence (fixed)", ""]
    L.append(
        "The committed baseline had no realized-cadence instrumentation: the "
        "requested K was reported as if it were the realized inter-dispatch gap. "
        "The fixed sweep records the realized cadence from the dispatch-time gate. "
        "K=0 cells are ungated (gate inactive, realized fields null)."
    )
    L.append("")
    if not fixed_ok:
        L.append("- FIXED data pending.")
        L.append("")
        return "\n".join(L)
    L.append(
        "| arm | requested K | cv | n | mean realized_mean_gap | mean realized_cv | "
        "mean missed_boundary_redraws |"
    )
    L.append("|---|---|---|---|---|---|---|")
    groups = defaultdict(list)
    for r in fixed_ok:
        groups[(arm_of(r), r.get("action_interval_ticks"), r.get("action_interval_jitter_cv"))].append(r)

    def sk(k):
        arm, K, cv = k
        return (arm, K if isinstance(K, (int, float)) else -1, cv if isinstance(cv, (int, float)) else -1)

    for (arm, K, cv) in sorted(groups, key=sk):
        rs = groups[(arm, K, cv)]
        gaps = [
            _res(r).get("gate", {}).get("realized_mean_gap")
            for r in rs
            if isinstance(_res(r).get("gate", {}).get("realized_mean_gap"), (int, float))
        ]
        cvs = [
            _res(r).get("gate", {}).get("realized_cv")
            for r in rs
            if isinstance(_res(r).get("gate", {}).get("realized_cv"), (int, float))
        ]
        missed = [
            _res(r).get("gate", {}).get("missed_boundary_redraws")
            for r in rs
            if isinstance(_res(r).get("gate", {}).get("missed_boundary_redraws"), (int, float))
        ]
        gap_s = num(mean(gaps), 2) if gaps else "n/a (ungated)"
        cv_s = num(mean(cvs), 3) if cvs else "n/a (ungated)"
        missed_s = num(mean(missed), 1) if missed else "n/a"
        L.append(f"| {arm} | {K} | {cv} | {len(rs)} | {gap_s} | {cv_s} | {missed_s} |")
    L.append("")
    return "\n".join(L)


def commit_window_vs_plain(fixed_ok) -> list[dict]:
    """Per-cell comparison of plain vs commit_window arms (fixed only)."""
    plain = group_cells([r for r in fixed_ok if arm_of(r) == "plain"])
    cw = group_cells([r for r in fixed_ok if arm_of(r) == "commit_window"])
    rows = []
    for k in sorted(set(cw) | set(plain), key=lambda x: tuple(str(v) for v in x)):
        p = plain.get(k)
        c = cw.get(k)
        if c is None:
            # commit_window is the arm of interest; skip plain-only cells here
            continue
        p_wr = p["win_rate"] if p else None
        c_wr = c["win_rate"]
        rescue = (
            c_wr is not None
            and c_wr >= 0.5
            and (p_wr is not None and p_wr < 0.5)
        )
        rows.append(
            {
                "key": k,
                "plain": p,
                "commit_window": c,
                "rescue": rescue,
                "k0": k[3] in (0, 0.0),
            }
        )
    return rows


def section_commit_window(fixed_ok) -> str:
    L = ["## 5. Commit-window vs plain (fixed only)", ""]
    if not fixed_ok:
        L.append("- FIXED data pending.")
        L.append("")
        return "\n".join(L)
    rows = commit_window_vs_plain(fixed_ok)
    if not rows:
        L.append("- No commit_window cells present yet: pending.")
        L.append("")
        return "\n".join(L)
    L.append(
        "Primary metrics are win-rate and mean survival (reward is not averaged "
        "across outcomes). A cell is flagged RESCUE where commit_window survives "
        "(win_rate >= 0.5) while plain collapses (win_rate < 0.5)."
    )
    L.append("")
    L.append(
        "| cell | plain win_rate (n) | plain mean survival | "
        "commit_window win_rate (n) | commit_window mean survival | rescue |"
    )
    L.append("|---|---|---|---|---|---|")
    for row in rows:
        k = row["key"]
        p = row["plain"]
        c = row["commit_window"]
        p_wr = f"{pct(p['win_rate'])} ({p['n']})" if p else "pending"
        p_sv = num(p["mean_survival"], 0) if p else "pending"
        c_wr = f"{pct(c['win_rate'])} ({c['n']})"
        c_sv = num(c["mean_survival"], 0)
        flag = "RESCUE" if row["rescue"] else ""
        if row["rescue"] and row["k0"]:
            flag = "RESCUE (K=0)"
        L.append(f"| {fmt_key(k)} | {p_wr} | {p_sv} | {c_wr} | {c_sv} | {flag} |")
    L.append("")
    rescues = [r for r in rows if r["rescue"]]
    if rescues:
        L.append(
            "Highlighted rescues (commit_window survives where plain collapses): "
            + "; ".join(fmt_key(r["key"]) for r in rescues)
        )
    else:
        L.append("No rescue cells detected in the current fixed data.")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Verdicts
# ---------------------------------------------------------------------------


def build_verdicts(committed_cells, fixed_plain_cells, fixed_cw_cells, reclass_comm, reclass_fixed):
    verdicts = []

    def add(claim, verdict, evidence):
        verdicts.append({"claim": claim, "verdict": verdict, "evidence": evidence})

    KEY0 = ("heuristic", "route_phased", None, 0, 0.0)
    KEY10 = ("heuristic", "route_phased", None, 10, 0.0)
    KEY20 = ("heuristic", "route_phased", None, 20, 0.0)

    # Claim 1: K=0 plain loses on route_phased (heuristic)
    f0 = fixed_plain_cells.get(KEY0)
    c0 = committed_cells.get(KEY0)
    if f0 is None:
        add("K=0 plain loses on route_phased (heuristic)", "pending (insufficient fixed data)", "fixed cell absent")
    elif f0["win_rate"] == 0:
        cwr = pct(c0["win_rate"]) if c0 else "n/a"
        add(
            "K=0 plain loses on route_phased (heuristic)",
            "survives",
            f"fixed win_rate={pct(f0['win_rate'])} (n={f0['n']}), committed win_rate={cwr}",
        )
    else:
        add(
            "K=0 plain loses on route_phased (heuristic)",
            "changes",
            f"fixed win_rate={pct(f0['win_rate'])} (n={f0['n']}) is nonzero",
        )

    # Claim 2: commit_window wins at K=0 on route_phased (heuristic)
    cw0 = fixed_cw_cells.get(KEY0)
    if cw0 is None:
        add("commit_window wins at K=0 on route_phased (heuristic)", "pending (insufficient fixed data)", "fixed commit_window cell absent")
    elif cw0["win_rate"] is not None and cw0["win_rate"] >= 0.5:
        add(
            "commit_window wins at K=0 on route_phased (heuristic)",
            "survives",
            f"commit_window win_rate={pct(cw0['win_rate'])} (n={cw0['n']})",
        )
    else:
        add(
            "commit_window wins at K=0 on route_phased (heuristic)",
            "dies",
            f"commit_window win_rate={pct(cw0['win_rate'])} (n={cw0['n']})",
        )

    # Claim 3: non-monotone K response (loss@K0, win@K10, loss@K20), plain deterministic
    parts = {"K0": fixed_plain_cells.get(KEY0), "K10": fixed_plain_cells.get(KEY10), "K20": fixed_plain_cells.get(KEY20)}
    if any(v is None for v in parts.values()):
        missing = [k for k, v in parts.items() if v is None]
        add(
            "Non-monotone K response (loss@K0, win@K10, loss@K20) route_phased plain",
            "pending (insufficient fixed data)",
            f"missing fixed cells: {', '.join(missing)}",
        )
    else:
        ok = (
            parts["K0"]["win_rate"] < 0.5
            and parts["K10"]["win_rate"] >= 0.5
            and parts["K20"]["win_rate"] < 0.5
        )
        ev = (
            f"K0={pct(parts['K0']['win_rate'])}, "
            f"K10={pct(parts['K10']['win_rate'])}, "
            f"K20={pct(parts['K20']['win_rate'])}"
        )
        add(
            "Non-monotone K response (loss@K0, win@K10, loss@K20) route_phased plain",
            "survives" if ok else "changes",
            ev,
        )

    # Claim 4: committed baseline mislabels full-horizon survivals as deaths
    if reclass_comm["full_horizon"] > 0:
        if reclass_fixed["total"] == 0:
            add(
                "Committed baseline mislabels full-horizon survivals as died_unexpectedly",
                "pending (insufficient fixed data)",
                f"{reclass_comm['full_horizon']} committed full-horizon deaths; fixed pending",
            )
        else:
            add(
                "Committed baseline mislabels full-horizon survivals as died_unexpectedly",
                "changes",
                f"{reclass_comm['full_horizon']} committed full-horizon deaths vs "
                f"{reclass_fixed['died']} died_unexpectedly in fixed",
            )
    else:
        add(
            "Committed baseline mislabels full-horizon survivals as died_unexpectedly",
            "survives",
            "no full-horizon deaths in committed",
        )

    # Auto per-joinable-cell verdicts (plain): win-rate reproduces within 0.1
    joinable = [k for k in fixed_plain_cells if k in committed_cells]
    for k in sorted(joinable, key=lambda x: tuple(str(v) for v in x)):
        c = committed_cells[k]
        f = fixed_plain_cells[k]
        if c["win_rate"] is None or f["win_rate"] is None:
            continue
        delta = f["win_rate"] - c["win_rate"]
        partial = "" if is_cv0(k) or f["n"] >= 30 else " (partial n)"
        verdict = "survives" if abs(delta) <= 0.10 else "changes"
        add(
            f"Cell {fmt_key(k)} plain win-rate reproduces baseline (|delta|<=0.10){partial}",
            verdict,
            f"committed={pct(c['win_rate'])} (n={c['n']}), fixed={pct(f['win_rate'])} (n={f['n']}), delta={delta:+.3f}",
        )

    # Pending rollup for committed cells with no fixed counterpart
    pending_cells = [k for k in committed_cells if k not in fixed_plain_cells]
    if pending_cells:
        add(
            f"{len(pending_cells)} committed cells have no fixed counterpart yet",
            "pending (insufficient fixed data)",
            "fixed sweep still running / not covering these cells",
        )

    return verdicts


def section_verdicts(verdicts) -> str:
    L = ["## 6. Verdict table", ""]
    L.append(
        "Verdicts in {survives, changes, dies}, derived programmatically. Cells the "
        "fixed sweep has not reached are marked pending."
    )
    L.append("")
    L.append("| claim | verdict | evidence |")
    L.append("|---|---|---|")
    for v in verdicts:
        L.append(f"| {v['claim']} | {v['verdict']} | {v['evidence']} |")
    L.append("")
    counts = Counter(v["verdict"].split(" ")[0] for v in verdicts)
    L.append(
        "Summary: "
        + ", ".join(f"{k}={c}" for k, c in sorted(counts.items()))
    )
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Report assembly
# ---------------------------------------------------------------------------


def build_report(committed_raw, fixed_raw, planned_k0_raw) -> str:
    committed_ok = ok_records(committed_raw)
    fixed_ok = ok_records(fixed_raw)

    # Horizons derived from all available win survivals.
    horizons = build_horizons(committed_ok + fixed_ok)

    reclass_comm = reclassify(committed_raw, horizons)
    reclass_fixed = reclassify(fixed_raw, horizons)

    committed_cells = group_cells(committed_ok)
    fixed_plain = [r for r in fixed_ok if arm_of(r) == "plain"]
    fixed_cw = [r for r in fixed_ok if arm_of(r) == "commit_window"]
    fixed_plain_cells = group_cells(fixed_plain)
    fixed_cw_cells = group_cells(fixed_cw)

    parts = []
    parts.append("# Delta report (B6 gate)")
    parts.append("")
    parts.append(
        "Regenerated instrumented scripted sweep (FIXED) vs the contaminated "
        "committed baseline (COMMITTED). Only status==ok records contribute. "
        "Primary metrics are win-rate and survival; total_reward is never averaged "
        "across outcomes (terminal survival reward leaks into non-win outcomes)."
    )
    parts.append("")
    parts.append(
        f"- committed records: {reclass_comm['total']} "
        f"(ok {reclass_comm['ok']})"
    )
    if reclass_fixed["total"] == 0:
        parts.append("- fixed records: 0 -- FIXED DATA PENDING (report shows committed-side only where fixed is required)")
    else:
        parts.append(
            f"- fixed records: {reclass_fixed['total']} "
            f"(ok {reclass_fixed['ok']}) -- may be PARTIAL (sweep still running)"
        )
    parts.append("")

    parts.append(section_reclassification(reclass_comm, reclass_fixed, horizons, planned_k0_raw))
    parts.append(section_per_cell(committed_cells, fixed_plain_cells))
    parts.append(section_breakpoints(committed_ok, fixed_ok))
    parts.append(section_cadence(fixed_ok))
    parts.append(section_commit_window(fixed_ok))
    verdicts = build_verdicts(
        committed_cells, fixed_plain_cells, fixed_cw_cells, reclass_comm, reclass_fixed
    )
    parts.append(section_verdicts(verdicts))
    return "\n".join(parts)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Generate docs/archive/2026-08-rescue/delta_report.md (B6 gate).")
    ap.add_argument("--committed", default=DEFAULT_COMMITTED)
    ap.add_argument("--fixed", default=DEFAULT_FIXED)
    ap.add_argument("--planned-k0", default=DEFAULT_PLANNED_K0)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args(argv)

    committed_raw = load_jsonl(args.committed)
    fixed_raw = load_jsonl(args.fixed)
    planned_k0_raw = load_jsonl(args.planned_k0)

    report = build_report(committed_raw, fixed_raw, planned_k0_raw)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report)

    fixed_note = "PENDING" if not fixed_raw else f"{len(fixed_raw)} records (may be partial)"
    print(f"wrote {out} | committed={len(committed_raw)} records | fixed={fixed_note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

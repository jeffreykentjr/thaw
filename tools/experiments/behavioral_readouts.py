#!/usr/bin/env python3
"""DP-adjacent behavioral readouts from controller step-traces (phase 3, R0).

The survival metric says WHETHER a controller held a level; these readouts say
WHY it did or did not, from the per-step trace the runner already writes
(rebuttal/runs/<batch>/<condition>/traces/<condition>_s<seed>_a<attempt>.jsonl).
Each trace step records the commanded agent, the action, validity, and a full
buffer snapshot (per-subsystem buffer/operational plus base integrity), which
is enough to compute interpretable orchestration and servicing signals without
re-running anything.

Readouts (per episode, then aggregated per condition):

- decision_efficiency: fraction of steps that dispatch a productive action
  (move/gather/process/deposit/repel) rather than observe. Low efficiency means
  calls are spent watching in-flight actions instead of servicing lanes -- the
  upstream cause of under-throughput under a serial one-call-per-decision API.
- agent_balance: share of productive dispatches going to the less-used
  scientist (0.5 = perfectly split, 0 = one scientist idle). Separates "keeps
  both units busy" from "drives one and idles the other".
- lane offline_ticks: per subsystem, ticks spent non-operational (buffer at 0).
  The binding lane's offline time is the proximate loss driver -- integrity
  drains only while a subsystem is offline.
- integrity_floor: the lowest base integrity reached. A floor well above 0 means
  the controller rode the edge and recovered; a floor of 0 is death.
- min_buffer per lane and terminal_tick round out the picture.

This module reads only committed trace files and is pure/deterministic. The
DP-reference readouts (lane-assignment error vs the DP schedule's assignment,
reassignment lag) are deferred to the levels that need them (specialization,
non-stationarity); see docs/experiments/phase3_design.md Section 3.
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

LANE_KEYS = ("thermal", "power", "biofilter")
DISPATCH_ACTIONS = frozenset(
    {"move_to", "gather", "process", "deposit", "repel"}
)
OBSERVE_ACTIONS = frozenset({"observe", "noop"})

# Raw resource -> the subsystem lane it feeds (thaw-protocol resource chain).
# Used to attribute gather actions to lanes; gather is the one action whose
# args carry the resource type directly.
RAW_TO_LANE = {
    "GeothermalOre": "thermal",
    "CryoCrystal": "power",
    "XenofloraSample": "biofilter",
}

# A gather is counted toward its lane when it was accepted by the sim. In
# synchronous/paused mode a gather blocks to completion and reports "success";
# in realtime mode it is dispatched asynchronously and reports "started"
# (or "pending"/"ok") because completion happens on a later tick and is not a
# separate gather step. Both mean the controller committed a gather to that
# lane, which is the supply signal. Note: ~5% of gathers specify the target by
# node id (resource_node) rather than resource_type; those are not
# lane-attributed here (a small, roughly model-uniform undercount).
ACCEPTED_GATHER_RESULTS = frozenset({"success", "started", "pending", "ok"})


def load_trace(path: Path) -> list[dict]:
    """Load a step-trace JSONL into a list of step records (in order)."""
    return [
        json.loads(line)
        for line in Path(path).read_text().splitlines()
        if line.strip()
    ]


def _lane_state(step: dict, lane: str) -> dict:
    bs = step.get("buffer_snapshot") or {}
    val = bs.get(lane)
    return val if isinstance(val, dict) else {}


def episode_reached_terminal(steps: list[dict]) -> bool:
    """True if the trace reached a real game termination (a step flagged
    terminal). Infrastructure failures (provider_failure, wall timeout) leave a
    short degenerate trace that never terminates the episode and never advances
    the sim; those are excluded from the readouts, mirroring the campaign's
    infra-exclusion (they are not controller behavior)."""
    return any(bool(s.get("terminal")) for s in steps)


def _gather_lane(step: dict) -> str | None:
    """Lane an accepted, valid gather serviced, from its resource_type arg.

    Accepts both paused ("success") and realtime ("started"/"pending") gathers
    (see ACCEPTED_GATHER_RESULTS). Returns None for non-gathers, invalid
    gathers, rejected results, or gathers targeted by node id.
    """
    if step.get("action_name") != "gather":
        return None
    if step.get("action_valid") is False:
        return None
    if step.get("action_result") not in ACCEPTED_GATHER_RESULTS:
        return None
    args_raw = step.get("tool_args_json")
    if not isinstance(args_raw, str):
        return None
    try:
        rt = json.loads(args_raw).get("resource_type")
    except (ValueError, TypeError):
        return None
    return RAW_TO_LANE.get(rt)


def division_of_labor(steps: list[dict]) -> dict:
    """Measure how much the two scientists divide labor across lanes (the R2
    specialization readout). From each scientist's accepted gathers by lane:

    - per_agent_lane_share: {agent_id: {lane: fraction of that agent's gathers}}
    - division_score: 1 - overlap, where overlap = sum_lane min over agents of
      the per-agent lane share. 1.0 = the scientists gather on fully disjoint
      lanes (perfect division of labor); 0.0 = identical lane distributions
      (both chasing the same lanes -- the v1 convergence failure). Defined only
      when both scientists gathered; None otherwise.

    The specialization certification is that a dividing controller (high
    division_score) holds under cadence pressure where a converging one
    (low score) fails, so this readout is the behavioral signal the LLM
    specialization test reads.
    """
    per_agent: dict[int, Counter] = {}
    for s in steps:
        lane = _gather_lane(s)
        if lane is None:
            continue
        aid = s.get("agent_id")
        if not (isinstance(aid, int) and aid >= 0):
            continue
        per_agent.setdefault(aid, Counter())[lane] += 1

    shares: dict = {}
    for aid, counts in per_agent.items():
        total = sum(counts.values())
        shares[aid] = (
            {lane: counts.get(lane, 0) / total for lane in LANE_KEYS}
            if total else {lane: 0.0 for lane in LANE_KEYS}
        )

    active = [aid for aid, counts in per_agent.items() if sum(counts.values())]
    if len(active) >= 2:
        a, b = active[0], active[1]
        overlap = sum(
            min(shares[a][lane], shares[b][lane]) for lane in LANE_KEYS
        )
        division_score = 1.0 - overlap
    else:
        division_score = None

    return {
        "per_agent_lane_share": {
            str(aid): shares[aid] for aid in sorted(shares)
        },
        "division_score": division_score,
    }


def episode_readout(steps: list[dict]) -> dict | None:
    """Compute per-episode behavioral readouts from a trace's step records.

    Returns None for an empty trace. Robust to steps missing a
    buffer_snapshot (they contribute to action counts but not buffer metrics).
    """
    if not steps:
        return None

    n_steps = len(steps)
    action_counts: Counter = Counter(s.get("action_name") for s in steps)
    # A "productive dispatch" is a VALID dispatch action; an invalid dispatch
    # (malformed args, sentinel agent) did no servicing work and must not count
    # as productive. decision_efficiency is valid-dispatch / total steps.
    n_dispatch = sum(
        1 for s in steps
        if s.get("action_name") in DISPATCH_ACTIONS
        and s.get("action_valid") is not False
    )
    n_observe = sum(
        v for k, v in action_counts.items() if k in OBSERVE_ACTIONS
    )

    # Count productive dispatches per SCIENTIST. agent_id can carry a sentinel
    # (-1) for non-scientist/system dispatches; those must not be treated as a
    # third, near-idle agent (that would crash the balance toward 0 on any
    # episode with a single sentinel step). Balance is defined over the real
    # scientists (non-negative integer ids) only.
    dispatch_by_agent: Counter = Counter()
    for s in steps:
        if s.get("action_name") not in DISPATCH_ACTIONS:
            continue
        aid = s.get("agent_id")
        if isinstance(aid, int) and aid >= 0:
            dispatch_by_agent[aid] += 1
    total_dispatch = sum(dispatch_by_agent.values())
    if total_dispatch > 0 and len(dispatch_by_agent) >= 2:
        # Share of the least-used scientist (0.5 = even split).
        agent_balance = min(dispatch_by_agent.values()) / total_dispatch
    elif total_dispatch > 0:
        # Only one scientist ever dispatched a productive action: the other
        # idled entirely.
        agent_balance = 0.0
    else:
        agent_balance = None

    # Per-lane offline ticks and min buffer, plus integrity floor. offline_ticks
    # attributes the interval since the previous step to that step's operational
    # state (an approximation that is exact when the state does not change
    # between observed steps).
    offline_ticks = {lane: 0 for lane in LANE_KEYS}
    min_buffer = {lane: None for lane in LANE_KEYS}
    integrity_floor = None
    prev_tick = steps[0].get("tick_before", 0)
    for s in steps:
        bs = s.get("buffer_snapshot")
        tick_after = s.get("tick_after", prev_tick)
        delta = max(0, tick_after - prev_tick)
        if bs:
            integ = bs.get("integrity")
            if isinstance(integ, (int, float)):
                integrity_floor = (
                    integ if integrity_floor is None
                    else min(integrity_floor, integ)
                )
            for lane in LANE_KEYS:
                state = _lane_state(s, lane)
                buf = state.get("buffer")
                if isinstance(buf, (int, float)):
                    min_buffer[lane] = (
                        buf if min_buffer[lane] is None
                        else min(min_buffer[lane], buf)
                    )
                if state and not state.get("operational", True):
                    offline_ticks[lane] += delta
        prev_tick = tick_after

    terminal_tick = steps[-1].get("tick_after")
    model = steps[-1].get("model") or steps[-1].get("api_model")
    config = steps[-1].get("config")

    # Per-lane servicing supply: successful gathers of each lane's raw,
    # normalized to a rate per 1000 ticks so it is not confounded by how long
    # the episode survived. This is the measured supply-side mechanism (a
    # controller that under-gathers the binding lane's raw starves it),
    # distinct from decision_efficiency (the upstream call-budget signal).
    gather_by_lane = {lane: 0 for lane in LANE_KEYS}
    for s in steps:
        lane = _gather_lane(s)
        if lane is not None:
            gather_by_lane[lane] += 1
    if isinstance(terminal_tick, (int, float)) and terminal_tick > 0:
        gather_rate_per_ktick = {
            lane: 1000.0 * gather_by_lane[lane] / terminal_tick
            for lane in LANE_KEYS
        }
    else:
        gather_rate_per_ktick = {lane: None for lane in LANE_KEYS}

    return {
        "n_steps": n_steps,
        "n_dispatch": n_dispatch,
        "n_observe": n_observe,
        "decision_efficiency": (
            n_dispatch / n_steps if n_steps else None
        ),
        "dispatch_by_action": {
            k: v for k, v in action_counts.items()
            if k in DISPATCH_ACTIONS
        },
        "agent_balance": agent_balance,
        "offline_ticks": offline_ticks,
        "min_buffer": min_buffer,
        "integrity_floor": integrity_floor,
        "gather_by_lane": gather_by_lane,
        "gather_rate_per_ktick": gather_rate_per_ktick,
        "division_of_labor": division_of_labor(steps),
        "terminal_tick": terminal_tick,
        "model": model,
        "config": config,
    }


def _latest_attempt_traces(condition_dir: Path) -> dict[int, Path]:
    """Map seed -> the highest-attempt trace file for a condition dir.

    Trace files are named <condition>_s<seed>_a<attempt>.jsonl. Keeps the
    latest attempt per seed, mirroring the summary latest-attempt dedup.
    """
    traces_dir = condition_dir / "traces"
    best: dict[int, tuple[int, Path]] = {}
    if not traces_dir.is_dir():
        return {}
    for path in traces_dir.glob("*.jsonl"):
        stem = path.stem
        try:
            seed = int(stem.rsplit("_s", 1)[1].split("_a")[0])
            attempt = int(stem.rsplit("_a", 1)[1])
        except (IndexError, ValueError):
            continue
        if seed not in best or attempt > best[seed][0]:
            best[seed] = (attempt, path)
    return {seed: pair[1] for seed, pair in best.items()}


def condition_readouts(
    run_dir: Path, condition_id: str
) -> tuple[list[dict], int]:
    """Per-episode readouts for one condition (latest attempt per seed).

    Returns (readouts, n_excluded). Episodes whose trace never reached a
    terminal step are infrastructure failures (provider_failure, wall timeout),
    not controller behavior; they are excluded, matching the campaign's
    infra-exclusion so the readout n reconciles with the analysis n.
    """
    condition_dir = Path(run_dir) / condition_id
    out = []
    excluded = 0
    for seed, path in sorted(_latest_attempt_traces(condition_dir).items()):
        steps = load_trace(path)
        if not episode_reached_terminal(steps):
            excluded += 1
            continue
        r = episode_readout(steps)
        if r is None:
            excluded += 1
            continue
        r = {"seed": seed, **r}
        out.append(r)
    return out, excluded


def _median(values):
    vals = [v for v in values if v is not None]
    return statistics.median(vals) if vals else None


def aggregate(readouts: list[dict]) -> dict:
    """Median aggregates over a condition's episode readouts."""
    if not readouts:
        return {"n": 0}
    offline_medians = {
        lane: _median([r["offline_ticks"].get(lane) for r in readouts])
        for lane in LANE_KEYS
    }
    min_buffer_medians = {
        lane: _median([r["min_buffer"].get(lane) for r in readouts])
        for lane in LANE_KEYS
    }
    gather_rate_medians = {
        lane: _median(
            [r["gather_rate_per_ktick"].get(lane) for r in readouts]
        )
        for lane in LANE_KEYS
    }
    return {
        "n": len(readouts),
        "decision_efficiency": _median(
            [r["decision_efficiency"] for r in readouts]
        ),
        "agent_balance": _median([r["agent_balance"] for r in readouts]),
        "offline_ticks": offline_medians,
        "min_buffer": min_buffer_medians,
        "gather_rate_per_ktick": gather_rate_medians,
        "division_score": _median(
            [r["division_of_labor"]["division_score"] for r in readouts]
        ),
        "integrity_floor": _median([r["integrity_floor"] for r in readouts]),
        "terminal_tick": _median([r["terminal_tick"] for r in readouts]),
    }


def discover_llm_conditions(run_dir: Path) -> list[str]:
    """Condition dirs under run_dir that have a traces/ subdir (LLM cells)."""
    run_dir = Path(run_dir)
    conditions = []
    for child in sorted(run_dir.iterdir()):
        if child.is_dir() and (child / "traces").is_dir():
            if any((child / "traces").glob("*.jsonl")):
                conditions.append(child.name)
    return conditions


def build_report(run_dir: Path, conditions: list[str] | None = None) -> dict:
    run_dir = Path(run_dir)
    conditions = conditions or discover_llm_conditions(run_dir)
    per_condition = {}
    for cond in conditions:
        episodes, excluded = condition_readouts(run_dir, cond)
        per_condition[cond] = {
            "aggregate": aggregate(episodes),
            "n_excluded_infra": excluded,
            "episodes": episodes,
        }
    return {"run_dir": str(run_dir), "conditions": per_condition}


def render_markdown(report: dict) -> str:
    lines = [
        "# Behavioral readouts",
        "",
        f"Source: {report['run_dir']} (trace-derived; latest attempt per seed).",
        "",
        "| condition | n | decision_eff | agent_balance | division_score | "
        "power_gather_rate | power_offline_ticks | integrity_floor | "
        "terminal_tick |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def fmt(v, spec=".3f"):
        return format(v, spec) if isinstance(v, (int, float)) else "-"

    for cond, data in report["conditions"].items():
        a = data["aggregate"]
        if a.get("n", 0) == 0:
            continue
        lines.append(
            f"| {cond} | {a['n']} | {fmt(a['decision_efficiency'])} | "
            f"{fmt(a['agent_balance'])} | "
            f"{fmt(a.get('division_score'))} | "
            f"{fmt(a['gather_rate_per_ktick'].get('power'), '.2f')} | "
            f"{fmt(a['offline_ticks'].get('power'), '.0f')} | "
            f"{fmt(a['integrity_floor'], '.0f')} | "
            f"{fmt(a['terminal_tick'], '.0f')} |"
        )
    lines.append("")
    lines.append(
        "power_gather_rate = successful CryoCrystal (power raw) gathers per "
        "1000 ticks; the per-lane servicing supply for the binding lane."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "run_dir", type=Path, help="run directory with <condition>/traces/"
    )
    parser.add_argument(
        "--out-dir", type=Path, default=None,
        help="output dir for behavioral_readouts.json and .md "
        "(default: <run_dir>/analysis)",
    )
    parser.add_argument(
        "--conditions", default=None,
        help="comma-separated condition ids (default: all LLM conditions)",
    )
    args = parser.parse_args()
    conditions = (
        [c.strip() for c in args.conditions.split(",") if c.strip()]
        if args.conditions else None
    )
    report = build_report(args.run_dir, conditions)
    out_dir = args.out_dir or (args.run_dir / "analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "behavioral_readouts.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    md = render_markdown(report)
    (out_dir / "behavioral_readouts.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

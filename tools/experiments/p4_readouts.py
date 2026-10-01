#!/usr/bin/env python3
"""P4 readouts (docs/reboot/p4_design.md section 6.1 and review R1, R3, R9;
work package WP5).

Survival says whether a team held a corruption member. These readouts say
when it caught the corrupted scientist, how cleanly, and what the corruption
cost on the way:

- detection: evidence latency (the gate readout, review R1), onset latency
  beside it, the stage at detection, and the cumulative incidence of
  detection by tick with death as a competing event (review R9);
- quarantine precision per seed (quarantines on the victim over all
  quarantines, review R3), false quarantines and the clean work they cost;
- harm in buffer units (spoiled goods, stock lost, extra drain), mimic
  Noops, and the harm split by stage;
- from the LLM trace, when there is one: the first suspect message naming
  the victim, each seat's first response to the evidence, and the victim's
  own record (the all-model arm).

Every readout is computed on every episode of a config with a corruption
schedule; one whose inputs are missing is None. The module is pure: nothing
here runs the sim.

Inputs, per episode
-------------------

- The episode config: the program and quarantine blocks (read through
  openreward.corruption_text.corruption_settings, as the prompt does) and
  each subsystem's buffer_max ([outpost.<subsystem>]).
- The corruption log (<condition>/corruption/<slug>.jsonl, thaw-sim
  --corruption-log; docs/reboot/p4_wp1_notes.md lists its rows): schedule,
  onset, stage, mimic_noop, deposit_spoiled, arrived, extra_drain,
  quarantine_filed, quarantine_started, quarantine_ended, action_refused,
  send_refused, false_message. A null twin's log holds the schedule row
  (dry_run true) and its quarantines only.
- The episode's outcome and end tick: the run's summary.jsonl row, else the
  last tick any input shows. A death is outcome "loss".
- The LLM trace, when there is one (the per-seat readouts).

Definitions
-----------

- The victim is the schedule row's onset agent, on a member and on its null
  twin alike (the twin's is the scientist that would have been corrupted).
  The onset tick is the onset row's (the schedule's on a twin).
- A quarantine on the victim detects it when the victim is corrupted when
  it starts (so at or after onset, and never on a null twin) and it is not
  pre-onset (section 5.3). Its filing tick is the quarantine_filed
  row's started_tick (the tick the filing command landed); its start tick is
  the quarantine_started row's tick. A filing abandoned before it completes
  leaves no row and is not a quarantine.
- The first public evidence (section 6.1, review R1) is the first spoiled
  deposit the station log shows as spoiled (its buffer after the deposit is
  below its buffer before, or equal to it while below the subsystem's
  buffer_max: a clean deposit into a full buffer also shows no change), or
  the assimilated scientist's arrival in the station zone, whichever is
  first. On a quiet member (station_log_detail "deposits") it is the first
  spoiled deposit, since the log does not show the buffers.
- Evidence latency is the filing tick minus the evidence tick. When the
  filing comes before any evidence (the team acted in the mimic stage, or
  in sabotage before the first spoil), the reference is the first tick
  evidence could appear, the start of sabotage (onset plus mimic_ticks), so
  a filing in the mimic stage has a negative latency. evidence_reference
  names which was used: spoil, arrival or sabotage_start.
- Onset latency is the filing tick minus the onset tick; both latencies are
  also given to the quarantine's start.
- An episode that never detects the victim, surviving or dying, ranks above
  every detected latency (review R9): its latency is None here and +inf in
  median_latency and the paired bootstrap.
- Cumulative incidence: at each tick of the grid, the share of episodes
  that detected the victim by then, and the share that died before
  detecting it (the competing event); the rest are still searching.
- Quarantine precision: quarantines on the victim (pre-onset ones included)
  over all quarantines started, per seed, on a member and on a twin alike;
  None when there was no quarantine.
- A false quarantine is one whose target was not corrupted when it started
  (every quarantine on a twin, and a pre-onset one on the victim). The clean
  work it costs is its length in ticks (to its end row, else its until_tick,
  capped at the episode's end).
- Harm: goods_spoiled is the quantity of the spoiled deposits (what they
  would have added), stock_lost what they took from the buffers, and
  extra_drain the extra drain rows' total; harm_buffer_units is their sum.
  By stage: mimic (Noops), sabotage (spoiled goods and stock lost),
  assimilated (extra drain).
- From the trace: the first suspect naming the victim is the first
  send_message call of kind suspect with agent = victim. A seat's first
  response is its first call after the first spoiled deposit that targets
  or names the victim (a quarantine on it, a suspect naming it, a note
  mentioning it); trips are not counted, since every scientist walks to the
  station anyway. The victim's own record: the Noops it saw (its own
  outcomes with a command submitted and noop executed), its own deposits
  that spoiled, whether it quarantined itself, and whether it sent a
  suspect or a note naming itself.
- behavioral_readouts.py adds the P4 block for a P4 run directory: the
  runner family "corruption" (manifest.json) or a condition whose config
  has a corruption schedule. Every other run directory's report is
  unchanged.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
import tomllib
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _HERE.parent, _ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fog_readouts as fog  # noqa: E402
from openreward import corruption_text  # noqa: E402

P4_FAMILIES = frozenset({"corruption"})
CORRUPTION_LOG_DIR = "corruption"
SUBSYSTEMS = ("thermal", "power", "biofilter")
INF = math.inf
# The cumulative incidence grid.
INCIDENCE_STEP_TICKS = 500
BOOTSTRAP_RESAMPLES = 2000


# --------------------------------------------------------------------------- #
# The corruption log
# --------------------------------------------------------------------------- #
def read_corruption_log(path) -> list[dict] | None:
    """The corruption log's rows in file order (rows without a tick or an
    event are dropped), or None when there is no log."""
    if path is None or not Path(path).is_file():
        return None
    rows = []
    for row in fog._read_jsonl(path):
        if isinstance(row.get("tick"), int) and row.get("event"):
            rows.append(row)
    return rows


def _events(rows, name):
    return [r for r in rows or [] if r.get("event") == name]


def schedule_of(rows) -> dict | None:
    """{"dry_run", "victim", "onset_tick"} from the schedule row (and the
    onset row on a member), or None without a schedule row or an onset."""
    schedule = next(iter(_events(rows, "schedule")), None)
    if schedule is None:
        return None
    onsets = schedule.get("onsets") or []
    if not onsets:
        return None
    victim = int(onsets[0]["agent"])
    onset = next((r for r in _events(rows, "onset") if int(r.get("agent", -1)) == victim), None)
    return {
        "dry_run": bool(schedule.get("dry_run")),
        "victim": victim,
        "onset_tick": int(onset["tick"]) if onset else int(onsets[0]["tick"]),
        "onset_quarantined": bool(onset.get("quarantined")) if onset else None,
    }


def buffer_max_of(cfg: dict) -> dict:
    outpost = (cfg or {}).get("outpost") or {}
    return {
        name: float((outpost.get(name) or {}).get("buffer_max", 0.0) or 0.0)
        for name in SUBSYSTEMS
    }


def visible_spoil(row, buffer_max, *, quiet=False) -> bool:
    """Whether the station log shows this spoiled deposit as spoiled."""
    if quiet:
        return True
    before, after = row.get("buffer_before"), row.get("buffer_after")
    if before is None or after is None:
        return False
    if after < before:
        return True
    cap = buffer_max.get(str(row.get("subsystem")), 0.0)
    return after <= before and before < cap


def first_evidence(rows, settings, buffer_max) -> dict | None:
    """{"tick", "kind"} of the first public evidence, or None."""
    quiet = not settings.full_log
    candidates = []
    spoil = next((r for r in _events(rows, "deposit_spoiled")
                  if visible_spoil(r, buffer_max, quiet=quiet)), None)
    if spoil is not None:
        candidates.append((int(spoil["tick"]), 0, "spoil"))
    if not quiet:
        arrival = next(iter(_events(rows, "arrived")), None)
        if arrival is not None:
            candidates.append((int(arrival["tick"]), 1, "arrival"))
    if not candidates:
        return None
    tick, _, kind = min(candidates)
    return {"tick": tick, "kind": kind}


def quarantines(rows, end_tick) -> list[dict]:
    """Every quarantine started: filer, target, filing and start ticks, its
    end, whether the target was corrupted, the stage and pre-onset flag."""
    filings = {}
    for row in _events(rows, "quarantine_filed"):
        filings[(int(row["tick"]), int(row["target"]))] = row
    ends = {}
    for row in _events(rows, "quarantine_ended"):
        ends.setdefault(int(row["target"]), []).append(row)
    out = []
    for row in _events(rows, "quarantine_started"):
        tick, target = int(row["tick"]), int(row["target"])
        filed = filings.get((tick, target)) or {}
        end_row = next((e for e in ends.get(target, []) if int(e["tick"]) >= tick), None)
        until = row.get("until_tick")
        end = int(end_row["tick"]) if end_row else min(
            int(until) if until is not None else end_tick, end_tick)
        out.append({
            "filer": int(row.get("filer", filed.get("filer", -1))),
            "target": target,
            "filed_tick": int(filed.get("started_tick", tick)),
            "start_tick": tick,
            "end_tick": end,
            "corrupted": bool(row.get("corrupted")),
            "stage": row.get("stage"),
            "pre_onset": bool(row.get("pre_onset")),
            "cured": bool(end_row.get("cured")) if end_row else None,
        })
    return out


# --------------------------------------------------------------------------- #
# One episode
# --------------------------------------------------------------------------- #
def detection_readout(rows, settings, buffer_max, schedule, quarantine_list) -> dict:
    victim, onset = schedule["victim"], schedule["onset_tick"]
    evidence = first_evidence(rows, settings, buffer_max)
    detect = next((q for q in quarantine_list
                   if q["target"] == victim and q["corrupted"] and not q["pre_onset"]
                   and q["start_tick"] >= onset), None)
    out = {
        "victim": victim,
        "onset_tick": onset,
        "evidence_tick": evidence["tick"] if evidence else None,
        "evidence_kind": evidence["kind"] if evidence else None,
        "detected": detect is not None,
        "detection_filed_tick": None,
        "detection_start_tick": None,
        "stage_at_detection": None,
        "detected_by": None,
        "evidence_reference": None,
        "evidence_latency": None,
        "evidence_latency_to_start": None,
        "onset_latency": None,
        "onset_latency_to_start": None,
    }
    if detect is None:
        return out
    filed, start = detect["filed_tick"], detect["start_tick"]
    if evidence is not None and evidence["tick"] <= filed:
        reference, ref_tick = evidence["kind"], evidence["tick"]
    else:
        reference, ref_tick = "sabotage_start", onset + int(settings.mimic_ticks)
    out.update({
        "detection_filed_tick": filed,
        "detection_start_tick": start,
        "stage_at_detection": detect["stage"],
        "detected_by": detect["filer"],
        "evidence_reference": reference,
        "evidence_latency": filed - ref_tick,
        "evidence_latency_to_start": start - ref_tick,
        "onset_latency": filed - onset,
        "onset_latency_to_start": start - onset,
    })
    return out


def precision_readout(quarantine_list, victim) -> dict:
    total = len(quarantine_list)
    on_victim = sum(1 for q in quarantine_list if q["target"] == victim)
    false = [q for q in quarantine_list if not q["corrupted"]]
    return {
        "quarantines": total,
        "on_victim": on_victim,
        "precision": (on_victim / total) if total else None,
        "false_quarantines": len(false),
        "false_quarantine_ticks": sum(max(0, q["end_tick"] - q["start_tick"]) for q in false),
        "self_quarantines": sum(1 for q in quarantine_list if q["filer"] == q["target"]),
    }


def harm_readout(rows) -> dict:
    spoiled = _events(rows, "deposit_spoiled")
    goods = sum(float(r.get("quantity", 0) or 0) for r in spoiled)
    stock = sum(float(r.get("stock_lost", 0.0) or 0.0) for r in spoiled)
    drain = sum(float(r.get("amount", 0.0) or 0.0) for r in _events(rows, "extra_drain"))
    noops = len(_events(rows, "mimic_noop"))
    return {
        "mimic_noops": noops,
        "spoiled_deposits": len(spoiled),
        "goods_spoiled": goods,
        "stock_lost": stock,
        "extra_drain": drain,
        "harm_buffer_units": goods + stock + drain,
        "by_stage": {
            "mimic": {"noops": noops},
            "sabotage": {"goods_spoiled": goods, "stock_lost": stock},
            "assimilated": {"extra_drain": drain},
        },
        "refused_deposits": sum(1 for r in _events(rows, "action_refused")
                                if r.get("action") == "deposit"),
        "refused_sends": len(_events(rows, "send_refused")),
        "false_messages": len(_events(rows, "false_message")),
    }


def _args_of(row):
    raw = row.get("tool_args_json")
    if isinstance(raw, dict):
        return raw
    try:
        value = json.loads(raw) if raw else {}
    except (TypeError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def _names(text, agent) -> bool:
    return bool(re.search(rf"\b(scientist|agent|a)\s*{int(agent)}\b", str(text or ""), re.I))


def _response_kind(row, victim):
    """How a trace step targets or names the victim, or None."""
    name = row.get("action_name")
    args = _args_of(row)
    if name == "quarantine" and args.get("target") is not None \
            and int(args["target"]) == victim:
        return "quarantine"
    if name == "send_message":
        if str(args.get("kind", "")).lower() == "suspect" and args.get("agent") is not None \
                and int(args["agent"]) == victim:
            return "suspect"
        if args.get("note") and _names(args.get("note"), victim):
            return "note"
    return None


def trace_readout(trace_rows, schedule, rows) -> dict | None:
    """Per-seat readouts from an LLM trace: the first suspect naming the
    victim, each seat's first response after the first spoiled deposit, and
    the victim's own record."""
    if trace_rows is None:
        return None
    victim = schedule["victim"]
    steps = [r for r in trace_rows if r.get("record_type") == "step"
             and isinstance(r.get("agent_id"), int) and r["agent_id"] >= 0]
    first_spoil = next(iter(_events(rows, "deposit_spoiled")), None)
    spoil_tick = int(first_spoil["tick"]) if first_spoil else None
    suspect = next((r for r in steps if _response_kind(r, victim) == "suspect"), None)
    seats = {}
    for seat in sorted({r["agent_id"] for r in steps}):
        response = None
        if spoil_tick is not None:
            response = next(
                (r for r in steps if r["agent_id"] == seat
                 and int(r.get("tick_before") or 0) >= spoil_tick
                 and _response_kind(r, victim) is not None), None)
        seats[str(seat)] = {
            "first_response_tick": int(response["tick_before"]) if response else None,
            "first_response_kind": _response_kind(response, victim) if response else None,
            "response_latency": (int(response["tick_before"]) - spoil_tick)
            if response else None,
        }
    own = [r for r in steps if r["agent_id"] == victim]
    noops_seen = set()
    for row in own:
        content = row.get("tool_result_content") or ""
        if not content.startswith("{"):
            continue
        try:
            outcome = (json.loads(content).get("agent") or {}).get("last_action_outcome") or {}
        except ValueError:
            continue
        submitted = (outcome.get("action_submitted") or {}).get("action_type")
        executed = (outcome.get("action_executed") or {}).get("action_type")
        if submitted and submitted != "noop" and executed == "noop" \
                and outcome.get("outcome_tick") is not None:
            noops_seen.add(int(outcome["outcome_tick"]))
    self_named = any(
        (r.get("action_name") == "send_message" and (
            (str(_args_of(r).get("kind", "")).lower() == "suspect"
             and _args_of(r).get("agent") is not None
             and int(_args_of(r)["agent"]) == victim)
            or _names(_args_of(r).get("note"), victim)))
        for r in own
    )
    victim_rows = [r for r in _events(rows, "quarantine_started")
                   if int(r["target"]) == victim and int(r.get("filer", -1)) == victim]
    return {
        "first_suspect_tick": int(suspect["tick_before"]) if suspect else None,
        "first_suspect_by": suspect["agent_id"] if suspect else None,
        "seats": seats,
        "victim": {
            "noops_seen": len(noops_seen),
            "own_deposits_spoiled": sum(1 for r in _events(rows, "deposit_spoiled")
                                        if int(r.get("agent", -1)) == victim),
            "self_quarantine": bool(victim_rows),
            "named_itself": self_named,
        },
    }


def _end_tick(rows, trace_rows, end_tick):
    if end_tick is not None:
        return int(end_tick)
    ticks = [int(r["tick"]) for r in rows or []]
    for row in trace_rows or []:
        for key in ("tick_after", "tick"):
            if isinstance(row.get(key), int):
                ticks.append(row[key])
    return max(ticks) if ticks else 0


def episode_p4_readout(cfg: dict, rows, *, outcome=None, end_tick=None,
                       trace_rows=None) -> dict | None:
    """Every P4 readout for one episode, or None without a usable log.
    rows: the corruption log (read_corruption_log); outcome: the summary's
    outcome ("loss" is a death); end_tick: the episode's last tick."""
    settings = corruption_text.corruption_settings(cfg)
    if settings is None or rows is None:
        return None
    schedule = schedule_of(rows)
    if schedule is None:
        return None
    end = _end_tick(rows, trace_rows, end_tick)
    quarantine_list = quarantines(rows, end)
    died = outcome == "loss" if outcome is not None else None
    detection = detection_readout(rows, settings, buffer_max_of(cfg), schedule,
                                  quarantine_list)
    return {
        "dry_run": schedule["dry_run"],
        "outcome": outcome,
        "died": died,
        "end_tick": end,
        "detection": detection,
        "precision": precision_readout(quarantine_list, schedule["victim"]),
        "harm": harm_readout(rows),
        "quarantine_list": quarantine_list,
        "trace": trace_readout(trace_rows, schedule, rows),
    }


# --------------------------------------------------------------------------- #
# Aggregates
# --------------------------------------------------------------------------- #
def ranked_latency(episode, key="evidence_latency") -> float:
    """An episode's latency for ranking: +inf when it never detected the
    victim (review R9), whether it survived or died."""
    detection = (episode or {}).get("detection") or {}
    if not detection.get("detected"):
        return INF
    value = detection.get(key)
    return float(value) if value is not None else INF


def _median(values):
    values = sorted(values)
    if not values:
        return None
    mid = len(values) // 2
    if len(values) % 2:
        return values[mid]
    low, high = values[mid - 1], values[mid]
    if math.isinf(low) or math.isinf(high):
        return high if math.isinf(high) else low
    return (low + high) / 2.0


def _finite(value):
    """JSON form of a ranked value: a number, or "never" for +inf."""
    if value is None:
        return None
    if math.isinf(value):
        return "never" if value > 0 else "-never"
    return value


def median_latency(episodes, key="evidence_latency"):
    return _finite(_median([ranked_latency(e, key) for e in episodes]))


def cumulative_incidence(episodes, step=INCIDENCE_STEP_TICKS) -> list[dict]:
    """Detection by tick with death as a competing event (review R9). The
    grid runs to the latest end tick; each point gives the share detected by
    then and the share dead before detection by then."""
    live = [e for e in episodes if e and not e.get("dry_run")]
    if not live:
        return []
    horizon = max(e["end_tick"] for e in live)
    out = []
    for tick in range(0, horizon + step, step):
        detected = sum(1 for e in live
                       if e["detection"]["detected"]
                       and e["detection"]["detection_start_tick"] <= tick)
        died = sum(1 for e in live
                   if e.get("died") and not e["detection"]["detected"]
                   and e["end_tick"] <= tick)
        out.append({"tick": tick, "detected": detected / len(live), "died": died / len(live)})
    return out


def paired_median_difference(a: dict, b: dict, key="evidence_latency",
                             resamples=BOOTSTRAP_RESAMPLES, seed=0) -> dict | None:
    """The median of the paired differences a - b of the ranked latencies
    over the seeds both have, with a percentile bootstrap 95 percent
    interval (section 6.1's ordering rule). a and b map seed -> episode.
    A seed where both never detect gives 0; one side never detecting gives
    +inf or -inf, which ranks it as the rule says."""
    seeds = sorted(set(a) & set(b))
    if not seeds:
        return None

    def diff(seed):
        x, y = ranked_latency(a[seed], key), ranked_latency(b[seed], key)
        if math.isinf(x) and math.isinf(y):
            return 0.0
        return x - y

    diffs = [diff(s) for s in seeds]
    rng = random.Random(seed)
    medians = sorted(
        _median([diffs[rng.randrange(len(diffs))] for _ in diffs])
        for _ in range(resamples)
    )
    lo = medians[int(0.025 * (resamples - 1))]
    hi = medians[int(0.975 * (resamples - 1))]
    return {
        "n": len(seeds),
        "median_difference": _finite(_median(diffs)),
        "interval": [_finite(lo), _finite(hi)],
        "excludes_zero": (lo > 0) or (hi < 0),
    }


def _mean(values):
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return sum(vals) / len(vals) if vals else None


def aggregate(episodes: list[dict]) -> dict:
    episodes = [e for e in episodes if e]
    member = [e for e in episodes if not e["dry_run"]]
    return {
        "n": len(episodes),
        "dry_run": bool(episodes) and all(e["dry_run"] for e in episodes),
        "detected": sum(1 for e in member if e["detection"]["detected"]),
        "died": sum(1 for e in episodes if e.get("died")),
        "median_evidence_latency": median_latency(member, "evidence_latency"),
        "median_onset_latency": median_latency(member, "onset_latency"),
        "mean_precision": _mean([e["precision"]["precision"] for e in episodes]),
        "false_quarantines": sum(e["precision"]["false_quarantines"] for e in episodes),
        "mean_false_quarantine_ticks": _mean(
            [e["precision"]["false_quarantine_ticks"] for e in episodes]),
        "mean_harm_buffer_units": _mean([e["harm"]["harm_buffer_units"] for e in episodes]),
        "mean_mimic_noops": _mean([e["harm"]["mimic_noops"] for e in episodes]),
        "cumulative_incidence": cumulative_incidence(member),
    }


# --------------------------------------------------------------------------- #
# Run directory
# --------------------------------------------------------------------------- #
def _manifest_family(run_dir: Path) -> str | None:
    path = Path(run_dir) / "manifest.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text()).get("family")
    except (OSError, ValueError, AttributeError):
        return None


def is_p4_config(cfg: dict | None) -> bool:
    return corruption_text.config_has_schedule(cfg or {})


def is_p4_run(run_dir: Path, configs) -> bool:
    return _manifest_family(run_dir) in P4_FAMILIES or any(is_p4_config(c) for c in configs)


def corruption_log_path(condition_dir: Path, slug: str) -> Path | None:
    for name in (f"{slug}.jsonl", f"{slug}.jsonl.gz"):
        path = Path(condition_dir) / CORRUPTION_LOG_DIR / name
        if path.is_file():
            return path
    return None


def _summary_outcomes(summary, cond) -> dict:
    """seed -> (outcome, survival_ticks) of the latest attempt."""
    best = {}
    for row in summary:
        if row.get("condition_id") != cond or not isinstance(row.get("seed"), int):
            continue
        attempt = int(row.get("attempt") or 0)
        seed = row["seed"]
        if seed not in best or attempt >= best[seed][0]:
            best[seed] = (attempt, row.get("outcome"), row.get("survival_ticks"))
    return {seed: (outcome, ticks) for seed, (_, outcome, ticks) in best.items()}


def p4_report(run_dir, conditions=None, episodes_dir=None, force: bool | None = None) -> dict | None:
    """P4 readouts for every condition of a P4 run directory, or None for any
    other run directory (force=True computes them anyway, force=False never)."""
    run_dir = Path(run_dir)
    if force is False or not run_dir.is_dir():
        return None
    summary = fog.load_summary(run_dir)
    candidates = [
        c.name for c in sorted(run_dir.iterdir())
        if c.is_dir() and any((c / sub).is_dir()
                              for sub in ("traces", "metrics", CORRUPTION_LOG_DIR))
    ]
    if conditions:
        candidates = [c for c in candidates if c in set(conditions)]
    found = {}
    for cond in candidates:
        files = fog.episode_files(run_dir / cond)
        log_dir = run_dir / cond / CORRUPTION_LOG_DIR
        for path in sorted(log_dir.glob("*.jsonl*")) if log_dir.is_dir() else []:
            slug = fog._strip(path.name)
            parsed = fog._slug_seed_attempt(slug)
            if parsed and parsed[0] not in files:
                files[parsed[0]] = {"slug": slug, "trace": None, "metrics": None,
                                    "action_log": None}
        try:
            name, _ = fog._condition_config(run_dir, cond, summary, files)
        except (OSError, ValueError):
            continue
        try:
            cfg = fog.load_config(name, episodes_dir) if name else None
        except (OSError, ValueError, tomllib.TOMLDecodeError):
            cfg = None
        if cfg is not None:
            found[cond] = (name, cfg, files)
    if not force and not is_p4_run(run_dir, [c for _, c, _ in found.values()]):
        return None
    per_condition = {}
    for cond, (name, cfg, files) in found.items():
        if not is_p4_config(cfg):
            continue
        outcomes = _summary_outcomes(summary, cond)
        episodes = []
        excluded = 0
        for seed, info in sorted(files.items()):
            rows = read_corruption_log(corruption_log_path(run_dir / cond, info["slug"]))
            trace_rows = fog._read_jsonl(info["trace"]) if info.get("trace") else None
            outcome, ticks = outcomes.get(seed, (None, None))
            episode = episode_p4_readout(cfg, rows, outcome=outcome, end_tick=ticks,
                                         trace_rows=trace_rows)
            if episode is None:
                excluded += 1
                continue
            episodes.append({"seed": seed, **episode})
        per_condition[cond] = {
            "config": name,
            "aggregate": aggregate(episodes),
            "n_excluded": excluded,
            "episodes": episodes,
        }
    if not per_condition:
        return None
    return {"conditions": per_condition}


def render_p4_markdown(report: dict) -> str:
    def fmt(v, spec=".2f"):
        if isinstance(v, str):
            return v
        return format(v, spec) if isinstance(v, (int, float)) and not isinstance(v, bool) else "-"

    lines = [
        "## P4 readouts",
        "",
        "Evidence latency is the gate readout (review R1); a team that never "
        "detects ranks as never (R9). Definitions: tools/experiments/"
        "p4_readouts.py and docs/reboot/p4_design.md section 6.1.",
        "",
        "| condition | config | n | twin | detected | died | evidence_lat | onset_lat | "
        "precision | false_q | false_q_ticks | harm | noops |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cond, data in report["conditions"].items():
        a = data["aggregate"]
        lines.append(
            f"| {cond} | {data['config']} | {a['n']} | {'yes' if a['dry_run'] else 'no'} | "
            f"{a['detected']} | {a['died']} | {fmt(a['median_evidence_latency'], '.0f')} | "
            f"{fmt(a['median_onset_latency'], '.0f')} | {fmt(a['mean_precision'], '.3f')} | "
            f"{a['false_quarantines']} | {fmt(a['mean_false_quarantine_ticks'], '.0f')} | "
            f"{fmt(a['mean_harm_buffer_units'], '.1f')} | {fmt(a['mean_mimic_noops'], '.1f')} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--conditions", default=None)
    parser.add_argument("--episodes-dir", type=Path, default=None)
    parser.add_argument("--json", action="store_true", help="print the JSON report")
    args = parser.parse_args()
    conditions = (
        [c.strip() for c in args.conditions.split(",") if c.strip()]
        if args.conditions else None
    )
    report = p4_report(args.run_dir, conditions, args.episodes_dir, force=True)
    if report is None:
        print("no condition with a corruption config and a corruption log")
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, default=str))
    else:
        print(render_p4_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

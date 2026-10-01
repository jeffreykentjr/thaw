#!/usr/bin/env python3
"""P1 closeout readouts: the fog and messaging readouts on the paid runs.

Pools the P1 phase B run directories by arm, runs behavioral_readouts.py
(with its fog block) on each directory, and adds the pooled readouts the
closeout needs (docs/reboot/p1_readouts.md):

- fog: team coverage by tick, first-seen tick of each zone, dry arrivals
  (empty visits), sighting-to-gather latency, duplicate trips;
- messaging: messages by kind and receipt status, bandwidth use, uptake beside
  the placebo rate, wakes and the ticks they cut, and what each wake
  interrupted;
- lanes: offline ticks and the first offline tick per lane, gathers per lane;
- cadence: the realized per-scientist gap and the charged fraction (assigned
  latency ticks per controller over the ticks survived).

Every readout comes from the committed readout functions in fog_readouts.py
and behavioral_readouts.py; this script only pools and compares. Intervals
are percentile bootstrap over episodes (10000 resamples, seed 0).

Usage:

    .venv/bin/python tools/experiments/p1_closeout_readouts.py \
        --out-dir rebuttal/runs/reboot_p1_readouts_v1
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

import behavioral_readouts as br  # noqa: E402
import fog_readouts as fr  # noqa: E402

ALT = Path("~/code/thaw-alt/rebuttal/runs")
INTEGRATE = Path("~/code/thaw-integrate/rebuttal/runs")

# arm -> (label, [(run root, batch dir)], condition id)
ARMS = {
    "luna_r60": (
        "Luna, fogged, gate arm (B1)",
        [(ALT, f"reboot_p1_B1_r60_{b}") for b in "abcd"],
        "luna_FOGR60_assigned16_peragentmsg",
    ),
    "luna_open": (
        "Luna, full vision, gate arm (B1)",
        [(ALT, f"reboot_p1_B1_open_{b}") for b in "ab"],
        "luna_FOGOPEN_assigned16_peragentmsg",
    ),
    "terra_r60": (
        "Terra, fogged, gate arm (B2)",
        [(ALT, f"reboot_p1_B2_r60_s{i}") for i in range(1, 10)],
        "terra_FOGR60_assigned16_peragentmsg",
    ),
    "terra_open": (
        "Terra, full vision, gate arm (B2)",
        [(ALT, f"reboot_p1_B2_open_s{i}") for i in range(1, 4)],
        "terra_FOGOPEN_assigned16_peragentmsg",
    ),
    "luna_silent": (
        "Luna, fogged, silent (B3)",
        [(ALT, f"reboot_p1_B3_silent_{b}") for b in "ab"],
        "luna_FOGR60_assigned16_peragent",
    ),
    "luna_nowake": (
        "Luna, fogged, messaging, wake off (B3)",
        [(ALT, f"reboot_p1_B3_nowake_{b}") for b in "ab"],
        "luna_FOGR60_assigned16_peragentmsgnowake",
    ),
    "luna_seat": (
        "Luna seat 0, scripted heuristic_comms seat 1 (B3)",
        [(INTEGRATE, "reboot_p1_B3_seat_v2")],
        "luna_FOGR60_assigned16_peragentmsg_seat1heuristiccomms",
    ),
    "luna_seatmis": (
        "Luna seat 0, scripted seat 1 mistaken at 0.03 (B3)",
        [(INTEGRATE, "reboot_p1_B3_seatmis_v2")],
        "luna_FOGR60_assigned16_peragentmsg_seat1heuristiccommsmis03tick",
    ),
    "luna_central": (
        "Luna, fogged, centralized, 8 ticks per command (B3)",
        [(INTEGRATE, f"reboot_p1_B3_central_v2{b}") for b in "ab"],
        "luna_FOGR60_assigned8",
    ),
}

LANES = br.LANE_KEYS
COVERAGE_CHECKPOINTS = (250, 500, 1000, 2000, 4000, 8000)
ZONES_OF_INTEREST = ("1", "2", "3", "4")


# --------------------------------------------------------------------------- #
# Statistics
# --------------------------------------------------------------------------- #
def mean(values):
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return sum(vals) / len(vals) if vals else None


def boot_mean(values, resamples=10000, seed=0):
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not vals:
        return None, None, None
    rng = random.Random(seed)
    n = len(vals)
    means = sorted(sum(rng.choice(vals) for _ in range(n)) / n for _ in range(resamples))
    return sum(vals) / n, means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


def boot_diff(a, b, resamples=10000, seed=0):
    """Mean of a minus mean of b, with a percentile bootstrap interval that
    resamples each group independently."""
    a = [v for v in a if isinstance(v, (int, float)) and not isinstance(v, bool)]
    b = [v for v in b if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not a or not b:
        return None, None, None
    rng = random.Random(seed)
    diffs = sorted(
        sum(rng.choice(a) for _ in a) / len(a) - sum(rng.choice(b) for _ in b) / len(b)
        for _ in range(resamples)
    )
    return (sum(a) / len(a) - sum(b) / len(b),
            diffs[int(0.025 * resamples)], diffs[int(0.975 * resamples) - 1])


def boot_ratio(pairs, resamples=10000, seed=0):
    """Pooled ratio sum(num) / sum(den) over episodes, bootstrap by episode."""
    pairs = [(n, d) for n, d in pairs if d]
    if not pairs:
        return None, None, None
    rng = random.Random(seed)
    k = len(pairs)
    vals = []
    for _ in range(resamples):
        sample = [rng.choice(pairs) for _ in range(k)]
        den = sum(d for _, d in sample)
        vals.append(sum(n for n, _ in sample) / den if den else 0.0)
    vals.sort()
    point = sum(n for n, _ in pairs) / sum(d for _, d in pairs)
    return point, vals[int(0.025 * resamples)], vals[int(0.975 * resamples) - 1]


# --------------------------------------------------------------------------- #
# Per-episode extras
# --------------------------------------------------------------------------- #
def lane_first_offline(steps):
    """lane -> first tick_after at which the lane's snapshot is not
    operational, or None."""
    out = {lane: None for lane in LANES}
    for s in steps:
        bs = s.get("buffer_snapshot")
        if not isinstance(bs, dict):
            continue
        for lane in LANES:
            state = bs.get(lane)
            if isinstance(state, dict) and state.get("operational") is False and out[lane] is None:
                out[lane] = s.get("tick_after")
    return out


def charges(steps):
    """Assigned-latency ticks charged, per agent id, from the trace rows."""
    per = Counter()
    for s in steps:
        c = s.get("assigned_charge_ticks")
        aid = s.get("agent_id")
        if isinstance(c, int) and c > 0 and isinstance(aid, int) and aid >= 0:
            per[aid] += c
    return dict(per)


def turns_by_agent(steps, scripted=()):
    """Model turns (rows with a model response) per agent, and command turns
    (charged) per agent, leaving out scripted seats."""
    turns, commands = Counter(), Counter()
    for s in steps:
        aid = s.get("agent_id")
        if not (isinstance(aid, int) and aid >= 0) or str(aid) in scripted:
            continue
        if s.get("model_response"):
            turns[aid] += 1
        if isinstance(s.get("assigned_charge_ticks"), int) and s["assigned_charge_ticks"] > 0:
            commands[aid] += 1
    return dict(turns), dict(commands)


def wake_context(steps, tracks):
    """For each wake: what the woken scientist was doing (metrics-log action
    at the wake tick), what the call it was waiting in was, what its first
    turn after the wake did, and whether that turn replaced an action still
    in flight when it landed."""
    by_agent = defaultdict(list)
    for s in steps:
        aid = s.get("agent_id")
        if isinstance(aid, int) and aid >= 0 and s.get("record_type") in (None, "step"):
            by_agent[aid].append(s)
    track_index = {
        a: {row["tick"]: row for row in rows} for a, rows in tracks.items()
    }
    out = []
    for aid, rows in by_agent.items():
        for i, s in enumerate(rows):
            if s.get("action_name") != fr.WAKE_ACTION:
                continue
            tick = s.get("tick", s.get("tick_before"))
            doing = (track_index.get(aid, {}).get(tick) or {}).get("action")
            # The interrupted clock call is written after the wake row, with
            # wait_status woken_by_message; the model's response to the wake
            # is the first model turn after it.
            later = rows[i + 1:]
            if later and (later[0].get("tool_metadata") or {}).get("wait_status") == "woken_by_message":
                later = later[1:]
            nxt = next((r for r in later if r.get("model_response")
                        and r.get("action_name") != "compaction"), None)
            response = nxt.get("action_name") if nxt else None
            charged = bool(nxt and isinstance(nxt.get("assigned_charge_ticks"), int)
                           and nxt["assigned_charge_ticks"] > 0)
            preempted = False
            if nxt is not None and response in ("move_to", "gather", "process", "deposit"):
                land = nxt.get("tick_before")
                before = (track_index.get(aid, {}).get(land) or {}).get("action") if isinstance(land, int) else None
                preempted = before in ("move", "gather", "process")
            # The last dispatch before the wake, to tell a changed plan from a
            # re-issued one.
            prev = next(
                (r for r in reversed(rows[:i]) if r.get("action_name") in fr.DISPATCH_ACTIONS
                 and r.get("action_valid") is not False),
                None,
            )
            same = None
            if prev is not None and nxt is not None and response in fr.DISPATCH_ACTIONS:
                same = (prev.get("action_name"), prev.get("tool_args_json")) == (
                    nxt.get("action_name"), nxt.get("tool_args_json"))
            out.append({
                "agent": aid, "tick": tick, "ticks_cut": s.get("ticks_cut"),
                "waiting_call": s.get("waiting_call"), "doing": doing,
                "response": response, "charged": charged, "preempted": preempted,
                "same_as_last_dispatch": same,
            })
    out.sort(key=lambda w: (w["tick"] or 0, w["agent"]))
    return out


def gaps_by_agent(steps):
    """Mean ticks between a scientist's consecutive charged commands (the
    landing ticks), per agent."""
    ticks = defaultdict(list)
    for s in steps:
        aid = s.get("agent_id")
        c = s.get("assigned_charge_ticks")
        if isinstance(aid, int) and aid >= 0 and isinstance(c, int) and c > 0:
            if isinstance(s.get("tick_before"), int):
                ticks[aid].append(s["tick_before"])
    out = {}
    for aid, ts in ticks.items():
        ts.sort()
        if len(ts) > 1:
            out[str(aid)] = (ts[-1] - ts[0]) / (len(ts) - 1)
    return out


def zone_activity(fmap, tracks, events):
    """Accepted gathers by zone and raw type, the first accepted gather tick
    at each zone, and move decisions to each zone."""
    gathers = Counter()
    first_gather = {}
    for d in events["decisions"]:
        if d["action"] != "gather":
            continue
        zone = fr._gather_zone(fmap, tracks, d)
        nxt = fr._next_decision_tick(events, d["agent"], d["tick"])
        end = nxt if nxt is not None else d["tick"] + 10 ** 9
        if zone is None or not fr._gather_accepted(tracks, d, end):
            continue
        gathers[f"{zone}:{d['resource_type']}"] += 1
        if zone not in first_gather:
            first_gather[zone] = d["tick"]
    moves = Counter(
        d["target_zone"] for d in events["decisions"]
        if d["action"] == "move_to" and d["target_zone"] is not None
    )
    return {
        "gathers": dict(gathers),
        "first_gather": {str(z): t for z, t in first_gather.items()},
        "moves_to": {str(z): n for z, n in moves.items()},
    }


def empty_visits(fmap, tracks, events):
    """Visits that end without a gather: fog_readouts.dry_arrivals, which
    takes a trip's arrival from the scientist's position at its target zone
    and counts a trip whose wanted type is unknown as wanting any type. This
    only adds the count by zone. events must have had its route moves
    resolved (episode_fog_readout does that)."""
    dry = fr.dry_arrivals(fmap, tracks, events, items=True)
    by_zone = Counter(str(item["zone"]) for item in dry["items"])
    return {"visits": dry["gather_arrivals"], "empty": dry["dry"],
            "empty_by_zone": dict(by_zone)}


def episode_record(fmap_base, cond_dir, info, summary_row):
    rows = fr._read_jsonl(info["trace"])
    header = next((r for r in rows if r.get("record_type") == "episode_header"), {})
    steps = [r for r in rows if r.get("record_type") in (None, "step")]
    records = fr.read_metrics(info["metrics"])
    r_header = header.get("perception_range")
    fmap = fr.fog_map(fmap_base, r_header)
    events = fr.events_from_rows(rows, source="trace")
    fog = fr.episode_fog_readout(fmap, records, events)
    beh = br.episode_readout(steps, info["metrics"])
    tracks = fr.agent_tracks(records) if records else {}
    cov = fog["map_coverage"] or {}
    first_seen = cov.get("zone_first_seen") or {}
    coverage = {str(t): fr.coverage_at(cov, t) for t in COVERAGE_CHECKPOINTS}
    ch = charges(steps)
    turns, commands = turns_by_agent(steps, tuple((header.get("scripted_seats") or {}).keys()))
    survived = summary_row.get("survival_ticks") or beh.get("terminal_tick")
    architecture = header.get("architecture")
    controllers = 1 if architecture == "centralized" else max(1, len(ch) or 2)
    charged_total = sum(ch.values())
    msgs = fog["messages"] or {}
    upt = fog["uptake"] or {}
    wakes = wake_context(steps, tracks)
    bw = fog["bandwidth"] or {}
    zones = zone_activity(fmap, tracks, events)
    z4 = first_seen.get("4")
    return {
        "seed": info["seed"],
        "slug": info["slug"],
        "survival": summary_row.get("survival_fraction"),
        "survival_ticks": survived,
        "won": summary_row.get("survival_fraction") == 1.0,
        "realized_gap": summary_row.get("realized_mean_gap"),
        "latency_replay_total_ticks": summary_row.get("latency_replay_total_ticks"),
        "charged_ticks": ch,
        "charged_total": charged_total,
        "controllers": controllers,
        "charged_fraction": (charged_total / controllers / survived) if survived else None,
        "model_turns": turns,
        "command_turns": commands,
        "deposits": {
            "2000": summary_row.get("deposits_by_2000"),
            "4000": summary_row.get("deposits_by_4000"),
            "8000": summary_row.get("deposits_by_8000"),
            "total": summary_row.get("deposits_total"),
        },
        "coverage": coverage,
        "coverage_end": (cov.get("team") or {}).get("end"),
        "zone_first_seen": {z: first_seen.get(z) for z in ZONES_OF_INTEREST},
        "zone_first_seen_all": first_seen,
        "zone4_seen_by_12000": 1.0 if (z4 is not None and z4 <= 12000) else 0.0,
        "zone4_first_gather": zones["first_gather"].get("4"),
        "zone_activity": zones,
        "power_gathers_zone3": zones["gathers"].get("3:CryoCrystal", 0),
        "power_gathers_zone4": zones["gathers"].get("4:CryoCrystal", 0),
        "moves_to_inaccessible": sum(zones["moves_to"].get(z, 0) for z in ("5", "6")),
        "empty_visits": empty_visits(fmap, tracks, events),
        "gap_by_agent": gaps_by_agent(steps),
        "gap_per_scientist": mean(list(gaps_by_agent(steps).values())),
        "gap_spread": (
            max(gaps_by_agent(steps).values()) - min(gaps_by_agent(steps).values())
            if len(gaps_by_agent(steps)) > 1 else None
        ),
        "discovery_tick_accessible": cov.get("discovery_tick_accessible"),
        "dry": fog["dry_arrivals"],
        "revisit": {k: (fog["revisit_efficiency"] or {}).get(k)
                    for k in ("arrivals", "productive", "revisits", "efficiency")},
        "sighting_to_gather": {
            "median": (fog["sighting_to_gather"] or {}).get("median_latency"),
            "per_zone": {
                str(v["zone"]) + ":" + str(v["type"]): v["latency"]
                for v in ((fog["sighting_to_gather"] or {}).get("per_node") or {}).values()
            },
            "n_seen_never_gathered": (fog["sighting_to_gather"] or {}).get("n_seen_never_gathered"),
        },
        "messages": {k: msgs.get(k) for k in ("attempted", "charged", "cost", "by_kind",
                                                "by_status", "crosscheck_ok")},
        "bandwidth": {k: bw.get(k) for k in ("charged", "available", "utilization",
                                             "zero_budget_share")},
        "uptake": {
            "rendered": upt.get("rendered"),
            "uptake": upt.get("uptake"),
            "placebo": upt.get("placebo_uptake"),
            "sighting": upt.get("sighting"),
            "claim": upt.get("claim"),
        },
        "wakes": {k: (fog["wakes"] or {}).get(k) for k in ("wakes", "ticks_cut", "changed",
                                                           "changed_share")},
        "wake_context": wakes,
        "duplicate": {k: (fog["duplicate_trips"] or {}).get(k)
                      for k in ("trips", "duplicate_pairs", "duplicate_rate")},
        "lanes": {
            "offline_ticks": beh["offline_ticks"],
            "first_offline": lane_first_offline(steps),
            "gather_by_lane": beh["gather_by_lane"],
            "gather_rate_per_ktick": beh["gather_rate_per_ktick"],
            "min_buffer": beh["min_buffer"],
        },
        "decision_efficiency": beh["decision_efficiency"],
        "agent_balance": beh["agent_balance"],
        "division_score": beh["division_of_labor"]["division_score"],
    }


def latest_summary_rows(run_dir: Path, condition: str) -> dict[int, dict]:
    rows = fr.load_summary(run_dir)
    best = {}
    for r in rows:
        if r.get("condition_id") != condition or not isinstance(r.get("seed"), int):
            continue
        if r.get("seed") not in best or (r.get("attempt") or 0) > (best[r["seed"]].get("attempt") or 0):
            best[r["seed"]] = r
    return best


def arm_episodes(arm):
    _, dirs, condition = ARMS[arm]
    out, excluded = [], []
    for root, batch in dirs:
        run_dir = root / batch
        cond_dir = run_dir / condition
        summaries = latest_summary_rows(run_dir, condition)
        files = fr.episode_files(cond_dir)
        for seed, info in sorted(files.items()):
            row = summaries.get(seed) or {}
            if (row.get("infra_excluded") or row.get("outcome") == "infrastructure_failure"
                    or info["trace"] is None):
                excluded.append({"batch": batch, "seed": seed, "reason": row.get("outcome")})
                continue
            config = fr.load_config(row.get("config") or "fog_r60_1x")
            info = dict(info, seed=seed)
            rec = episode_record(config, cond_dir, info, row)
            rec["batch"] = batch
            out.append(rec)
    return out, excluded


# --------------------------------------------------------------------------- #
# Pooled summaries
# --------------------------------------------------------------------------- #
def g(e, *path):
    for key in path:
        if not isinstance(e, dict):
            return None
        e = e.get(key)
    return e


def arm_summary(eps):
    def m(*path):
        return boot_mean([g(e, *path) for e in eps])

    by_kind, by_status = Counter(), Counter()
    for e in eps:
        by_kind.update(g(e, "messages", "by_kind") or {})
        by_status.update(g(e, "messages", "by_status") or {})
    n = len(eps)
    uptake_pairs = [
        ((g(e, "uptake", "uptake") or 0) * (g(e, "uptake", "rendered") or 0),
         g(e, "uptake", "rendered") or 0) for e in eps
    ]
    placebo_pairs = [
        ((g(e, "uptake", "placebo") or 0) * (g(e, "uptake", "rendered") or 0),
         g(e, "uptake", "rendered") or 0) for e in eps if g(e, "uptake", "placebo") is not None
    ]
    diff_pairs = []
    for e in eps:
        rendered = g(e, "uptake", "rendered") or 0
        if rendered and g(e, "uptake", "placebo") is not None:
            diff_pairs.append(((g(e, "uptake", "uptake") - g(e, "uptake", "placebo")) * rendered,
                               rendered))
    kinds = {}
    for kind in fr.UPTAKE_KINDS:
        rendered = sum(g(e, "uptake", kind, "rendered") or 0 for e in eps)
        taken = sum(g(e, "uptake", kind, "taken_up") or 0 for e in eps)
        pl = [(g(e, "uptake", kind, "placebo_uptake") * g(e, "uptake", kind, "rendered"),
               g(e, "uptake", kind, "rendered"))
              for e in eps if g(e, "uptake", kind, "placebo_uptake") is not None]
        kinds[kind] = {
            "rendered": rendered, "taken_up": taken,
            "uptake": taken / rendered if rendered else None,
            "placebo": (sum(a for a, _ in pl) / sum(b for _, b in pl)) if pl else None,
        }
    wakes = [w for e in eps for w in e["wake_context"]]
    wake_summary = {
        "total": len(wakes),
        "per_episode": boot_mean([len(e["wake_context"]) for e in eps]),
        "ticks_cut_per_episode": boot_mean([g(e, "wakes", "ticks_cut") for e in eps]),
        "waiting_call": dict(Counter(w["waiting_call"] for w in wakes)),
        "doing": dict(Counter(w["doing"] for w in wakes)),
        "response": dict(Counter(w["response"] for w in wakes)),
        "charged": sum(1 for w in wakes if w["charged"]),
        "preempted": sum(1 for w in wakes if w["preempted"]),
        "same_as_last_dispatch": sum(1 for w in wakes if w["same_as_last_dispatch"]),
        "charged_ticks_per_episode": boot_mean([
            16 * sum(1 for w in e["wake_context"] if w["charged"]) for e in eps
        ]),
    }
    first_offline_lane = Counter()
    for e in eps:
        fo = {k: v for k, v in e["lanes"]["first_offline"].items() if v is not None}
        if fo:
            first_offline_lane[min(fo, key=fo.get)] += 1
        else:
            first_offline_lane["none"] += 1
    return {
        "n": n,
        "wins": sum(1 for e in eps if e["won"]),
        "survival": m("survival"),
        "realized_gap": m("realized_gap"),
        "charged_fraction": m("charged_fraction"),
        "coverage": {str(t): m("coverage", str(t)) for t in COVERAGE_CHECKPOINTS},
        "coverage_end": m("coverage_end"),
        "zone_first_seen": {z: m("zone_first_seen", z) for z in ZONES_OF_INTEREST},
        "zone_never_seen": {
            z: sum(1 for e in eps if g(e, "zone_first_seen", z) is None) for z in ZONES_OF_INTEREST
        },
        "discovery_tick_accessible": m("discovery_tick_accessible"),
        "zone4_seen_by_12000": m("zone4_seen_by_12000"),
        "zone4_first_gather": m("zone4_first_gather"),
        "power_gathers_zone3": m("power_gathers_zone3"),
        "power_gathers_zone4": m("power_gathers_zone4"),
        "moves_to_inaccessible": m("moves_to_inaccessible"),
        "gap_by_agent_range": [
            min((v for e in eps for v in e["gap_by_agent"].values()), default=None),
            max((v for e in eps for v in e["gap_by_agent"].values()), default=None),
        ],
        "gap_agent_spread": m("gap_spread"),
        "gap_per_scientist": m("gap_per_scientist"),
        "model_turns_per_episode": boot_mean([sum(e["model_turns"].values()) for e in eps]),
        "command_turns_per_episode": boot_mean([sum(e["command_turns"].values()) for e in eps]),
        "dry": boot_ratio([(g(e, "dry", "dry"), g(e, "dry", "gather_arrivals")) for e in eps]),
        "dry_counts": [sum(g(e, "dry", "dry") or 0 for e in eps),
                       sum(g(e, "dry", "gather_arrivals") or 0 for e in eps)],
        "empty_visits": boot_ratio(
            [(g(e, "empty_visits", "empty"), g(e, "empty_visits", "visits")) for e in eps]),
        "empty_visits_per_episode": m("empty_visits", "empty"),
        "empty_visits_by_zone": dict(sum((Counter(g(e, "empty_visits", "empty_by_zone") or {})
                                          for e in eps), Counter())),
        "revisit_efficiency": boot_ratio(
            [(g(e, "revisit", "productive"), g(e, "revisit", "arrivals")) for e in eps]),
        "sighting_to_gather_median": m("sighting_to_gather", "median"),
        "duplicate_rate": boot_ratio(
            [(g(e, "duplicate", "duplicate_pairs"), g(e, "duplicate", "trips")) for e in eps]),
        "duplicate_pairs_per_episode": m("duplicate", "duplicate_pairs"),
        "trips_per_episode": m("duplicate", "trips"),
        "messages_per_episode": m("messages", "attempted"),
        "messages_by_kind": {k: v / n for k, v in by_kind.items()} if n else {},
        "messages_by_status": {k: v / n for k, v in by_status.items()} if n else {},
        "bandwidth_utilization": m("bandwidth", "utilization"),
        "zero_budget_share": m("bandwidth", "zero_budget_share"),
        "rendered_per_episode": m("uptake", "rendered"),
        "uptake": boot_ratio(uptake_pairs),
        "placebo": boot_ratio(placebo_pairs),
        "uptake_minus_placebo": boot_ratio(diff_pairs),
        "uptake_by_kind": kinds,
        "wakes": wake_summary,
        "offline_ticks": {lane: m("lanes", "offline_ticks", lane) for lane in LANES},
        "gather_rate_per_ktick": {lane: m("lanes", "gather_rate_per_ktick", lane) for lane in LANES},
        "first_offline_lane": dict(first_offline_lane),
        "decision_efficiency": m("decision_efficiency"),
        "agent_balance": m("agent_balance"),
        "division_score": m("division_score"),
        "deposits_4000": m("deposits", "4000"),
        "deposits_8000": m("deposits", "8000"),
    }


def win_loss(eps):
    """Wins minus losses on every readout that is defined for both before the
    earliest loss: coverage and deposits by tick, first-seen ticks, lanes."""
    wins = [e for e in eps if e["won"]]
    losses = [e for e in eps if not e["won"]]
    fields = {
        "coverage_500": ("coverage", "500"),
        "coverage_1000": ("coverage", "1000"),
        "coverage_2000": ("coverage", "2000"),
        "coverage_4000": ("coverage", "4000"),
        "zone3_first_seen": ("zone_first_seen", "3"),
        "zone4_first_seen": ("zone_first_seen", "4"),
        "zone1_first_seen": ("zone_first_seen", "1"),
        "zone4_seen_by_12000": ("zone4_seen_by_12000",),
        "zone4_first_gather": ("zone4_first_gather",),
        "power_gathers_zone3": ("power_gathers_zone3",),
        "power_gathers_zone4": ("power_gathers_zone4",),
        "moves_to_inaccessible": ("moves_to_inaccessible",),
        "empty_visits": ("empty_visits", "empty"),
        "survival": ("survival",),
        "discovery_tick_accessible": ("discovery_tick_accessible",),
        "deposits_4000": ("deposits", "4000"),
        "deposits_8000": ("deposits", "8000"),
        "power_gather_rate": ("lanes", "gather_rate_per_ktick", "power"),
        "thermal_gather_rate": ("lanes", "gather_rate_per_ktick", "thermal"),
        "biofilter_gather_rate": ("lanes", "gather_rate_per_ktick", "biofilter"),
        "power_offline_ticks": ("lanes", "offline_ticks", "power"),
        "thermal_offline_ticks": ("lanes", "offline_ticks", "thermal"),
        "biofilter_offline_ticks": ("lanes", "offline_ticks", "biofilter"),
        "power_first_offline": ("lanes", "first_offline", "power"),
        "realized_gap": ("realized_gap",),
        "gap_per_scientist": ("gap_per_scientist",),
        "gap_spread": ("gap_spread",),
        "charged_fraction": ("charged_fraction",),
        "sighting_to_gather_median": ("sighting_to_gather", "median"),
        "duplicate_rate": ("duplicate", "duplicate_rate"),
        "messages": ("messages", "attempted"),
        "wakes": ("wakes", "wakes"),
        "division_score": ("division_score",),
        "agent_balance": ("agent_balance",),
        "decision_efficiency": ("decision_efficiency",),
    }
    out = {"n_wins": len(wins), "n_losses": len(losses), "fields": {}}
    for name, path in fields.items():
        wv = [g(e, *path) for e in wins]
        lv = [g(e, *path) for e in losses]
        out["fields"][name] = {
            "wins_mean": mean(wv), "losses_mean": mean(lv),
            "wins_missing": sum(1 for v in wv if v is None),
            "losses_missing": sum(1 for v in lv if v is None),
            "diff": boot_diff(wv, lv),
        }
    out["zone4_never_seen"] = {
        "wins": sum(1 for e in wins if g(e, "zone_first_seen", "4") is None),
        "losses": sum(1 for e in losses if g(e, "zone_first_seen", "4") is None),
    }
    out["first_offline_lane"] = {
        "wins": dict(Counter(
            min({k: v for k, v in e["lanes"]["first_offline"].items() if v is not None} or {"none": 0},
                key=lambda k: e["lanes"]["first_offline"].get(k) or 0)
            for e in wins)),
        "losses": dict(Counter(
            min({k: v for k, v in e["lanes"]["first_offline"].items() if v is not None} or {"none": 0},
                key=lambda k: e["lanes"]["first_offline"].get(k) or 0)
            for e in losses)),
    }
    return out


def comparisons(arms_eps):
    """The between-arm contrasts the closeout asks for."""
    def per(arm, *path):
        return [g(e, *path) for e in arms_eps.get(arm, [])]

    out = {}
    for a, b in (("terra_r60", "luna_r60"), ("luna_open", "luna_r60"),
                 ("luna_silent", "luna_r60"), ("luna_nowake", "luna_r60"),
                 ("luna_silent", "luna_nowake"), ("luna_seat", "luna_r60")):
        key = f"{a}_minus_{b}"
        out[key] = {}
        for name, path in (
            ("survival", ("survival",)),
            ("coverage_1000", ("coverage", "1000")),
            ("coverage_2000", ("coverage", "2000")),
            ("coverage_4000", ("coverage", "4000")),
            ("zone4_first_seen", ("zone_first_seen", "4")),
            ("zone4_seen_by_12000", ("zone4_seen_by_12000",)),
            ("power_gathers_zone4", ("power_gathers_zone4",)),
            ("moves_to_inaccessible", ("moves_to_inaccessible",)),
            ("duplicate_rate", ("duplicate", "duplicate_rate")),
            ("power_gather_rate", ("lanes", "gather_rate_per_ktick", "power")),
            ("power_offline_ticks", ("lanes", "offline_ticks", "power")),
            ("realized_gap", ("realized_gap",)),
            ("charged_fraction", ("charged_fraction",)),
            ("sighting_to_gather_median", ("sighting_to_gather", "median")),
            ("division_score", ("division_score",)),
            ("deposits_4000", ("deposits", "4000")),
        ):
            out[key][name] = boot_diff(per(a, *path), per(b, *path))
    return out


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #
def f(v, spec=".3f"):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return format(v, spec)
    return "-"


def ci(t, spec=".3f"):
    if not t or t[0] is None:
        return "-"
    return f"{f(t[0], spec)} [{f(t[1], spec)}, {f(t[2], spec)}]"


def render(report):
    L = ["# P1 closeout readouts (pooled by arm)", "",
         "Generated by tools/experiments/p1_closeout_readouts.py. Intervals are "
         "percentile bootstrap over episodes. Pooled ratios (dry, duplicate, "
         "uptake) are sums over episodes, bootstrapped by episode.", ""]
    arms = report["arms"]
    L += ["## Survival, cadence", "",
          "| arm | n | wins | survival | team gap (summary) | per-scientist gap | "
          "per-scientist range | scientist spread | charged fraction | model turns/ep | "
          "commands/ep |",
          "|---|---:|---:|---|---|---|---|---:|---|---:|---:|"]
    for arm, s in arms.items():
        lo, hi = s["gap_by_agent_range"]
        L.append(f"| {arm} | {s['n']} | {s['wins']} | {ci(s['survival'])} | "
                 f"{ci(s['realized_gap'], '.1f')} | {ci(s['gap_per_scientist'], '.1f')} | "
                 f"{f(lo, '.1f')} to {f(hi, '.1f')} | "
                 f"{f(s['gap_agent_spread'][0], '.1f')} | {ci(s['charged_fraction'])} | "
                 f"{f(s['model_turns_per_episode'][0], '.0f')} | "
                 f"{f(s['command_turns_per_episode'][0], '.0f')} |")
    L += ["", "## Fog", "",
          "| arm | cov@500 | cov@1000 | cov@2000 | cov@4000 | zone 3 seen | zone 4 seen | "
          "zone 4 never | zone 4 by 12000 | dry | revisit eff | empty visits | empty/ep | "
          "sight-to-gather | dup rate | dup pairs/ep |",
          "|---|---|---|---|---|---|---|---:|---:|---|---|---|---:|---|---|---:|"]
    for arm, s in arms.items():
        L.append(
            f"| {arm} | {f(s['coverage']['500'][0])} | {ci(s['coverage']['1000'])} | "
            f"{f(s['coverage']['2000'][0])} | {f(s['coverage']['4000'][0])} | "
            f"{f(s['zone_first_seen']['3'][0], '.0f')} | {ci(s['zone_first_seen']['4'], '.0f')} | "
            f"{s['zone_never_seen']['4']} | {f(s['zone4_seen_by_12000'][0], '.2f')} | "
            f"{ci(s['dry'])} | {ci(s['revisit_efficiency'])} | {ci(s['empty_visits'])} | "
            f"{f(s['empty_visits_per_episode'][0], '.1f')} | "
            f"{f(s['sighting_to_gather_median'][0], '.0f')} | {ci(s['duplicate_rate'])} | "
            f"{f(s['duplicate_pairs_per_episode'][0], '.1f')} |")
    L += ["", "## Lanes", "",
          "| arm | power gathers/kt | thermal gathers/kt | bio gathers/kt | power offline | "
          "thermal offline | bio offline | first lane offline | division | "
          "cryo gathers z3/ep | cryo gathers z4/ep | moves to z5/z6 per ep |",
          "|---|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|"]
    for arm, s in arms.items():
        gr, off = s["gather_rate_per_ktick"], s["offline_ticks"]
        L.append(
            f"| {arm} | {ci(gr['power'], '.2f')} | {f(gr['thermal'][0], '.2f')} | "
            f"{f(gr['biofilter'][0], '.2f')} | {f(off['power'][0], '.0f')} | "
            f"{f(off['thermal'][0], '.0f')} | {f(off['biofilter'][0], '.0f')} | "
            f"{s['first_offline_lane']} | {f(s['division_score'][0])} | "
            f"{f(s['power_gathers_zone3'][0], '.1f')} | {f(s['power_gathers_zone4'][0], '.1f')} | "
            f"{f(s['moves_to_inaccessible'][0], '.1f')} |")
    L += ["", "## Messaging", "",
          "| arm | msgs/ep | by kind (per ep) | by status (per ep) | bw util | rendered/ep | "
          "uptake | placebo | uptake minus placebo |",
          "|---|---|---|---|---|---:|---|---|---|"]
    for arm, s in arms.items():
        kinds = ", ".join(f"{k} {v:.1f}" for k, v in sorted(s["messages_by_kind"].items()))
        stats = ", ".join(f"{k} {v:.1f}" for k, v in sorted(s["messages_by_status"].items()))
        L.append(
            f"| {arm} | {ci(s['messages_per_episode'], '.1f')} | {kinds or '-'} | {stats or '-'} | "
            f"{f(s['bandwidth_utilization'][0])} | {f(s['rendered_per_episode'][0], '.1f')} | "
            f"{ci(s['uptake'])} | {ci(s['placebo'])} | {ci(s['uptake_minus_placebo'])} |")
    L += ["", "Uptake by kind (pooled):", ""]
    for arm, s in arms.items():
        parts = []
        for kind, k in s["uptake_by_kind"].items():
            parts.append(f"{kind} {k['taken_up']}/{k['rendered']} = {f(k['uptake'])} "
                         f"(placebo {f(k['placebo'])})")
        L.append(f"- {arm}: " + "; ".join(parts))
    L += ["", "## Wakes", "",
          "| arm | wakes/ep | ticks cut/ep | waiting in | scientist doing | first response | "
          "charged | preempted | same as last |",
          "|---|---|---|---|---|---|---:|---:|---:|"]
    for arm, s in arms.items():
        w = s["wakes"]
        if not w["total"]:
            continue
        L.append(
            f"| {arm} | {ci(w['per_episode'], '.1f')} | {f(w['ticks_cut_per_episode'][0], '.0f')} | "
            f"{w['waiting_call']} | {w['doing']} | {w['response']} | {w['charged']} of {w['total']} | "
            f"{w['preempted']} | {w['same_as_last_dispatch']} |")
    wl = report["win_loss"]
    for name, block in wl.items():
        L += ["", f"## Wins against losses: {name} "
                  f"({block['n_wins']} wins, {block['n_losses']} losses)", "",
              "| readout | wins | losses | wins minus losses [95%] |",
              "|---|---:|---:|---|"]
        for field, v in block["fields"].items():
            spec = ".3f" if any(t in field for t in ("coverage", "rate", "fraction", "score",
                                                     "balance", "efficiency")) else ".1f"
            miss = ""
            if v["wins_missing"] or v["losses_missing"]:
                miss = f" (missing {v['wins_missing']}/{v['losses_missing']})"
            L.append(f"| {field}{miss} | {f(v['wins_mean'], spec)} | {f(v['losses_mean'], spec)} | "
                     f"{ci(v['diff'], spec)} |")
        L.append(f"\nZone 4 never seen: wins {block['zone4_never_seen']['wins']}, "
                 f"losses {block['zone4_never_seen']['losses']}. First lane offline: "
                 f"{block['first_offline_lane']}.")
    L += ["", "## Between-arm differences (a minus b)", ""]
    for key, block in report["comparisons"].items():
        L.append(f"- {key}: " + "; ".join(
            f"{name} {ci(v, '.3f' if 'coverage' in name or 'rate' in name or name in ('survival', 'charged_fraction', 'division_score') else '.1f')}"
            for name, v in block.items()))
    L.append("")
    return "\n".join(L)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--skip-per-dir", action="store_true",
                        help="do not rerun behavioral_readouts.py per run directory")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if not args.skip_per_dir:
        for arm, (_, dirs, condition) in ARMS.items():
            for root, batch in dirs:
                report = br.build_report(root / batch, [condition])
                d = args.out_dir / "per_dir" / batch
                d.mkdir(parents=True, exist_ok=True)
                (d / "behavioral_readouts.json").write_text(
                    json.dumps(report, indent=2, sort_keys=True) + "\n")
                (d / "behavioral_readouts.md").write_text(br.render_markdown(report))

    arms_eps, excluded, arms = {}, {}, {}
    for arm in ARMS:
        eps, exc = arm_episodes(arm)
        arms_eps[arm] = eps
        excluded[arm] = exc
        arms[arm] = arm_summary(eps)
    luna_fog_peragent = [e for a in ("luna_r60", "luna_silent", "luna_nowake")
                         for e in arms_eps[a]]
    luna_seats = [e for a in ("luna_seat", "luna_seatmis") for e in arms_eps[a]]
    report = {
        "arms": arms,
        "labels": {a: ARMS[a][0] for a in ARMS},
        "sources": {a: [str(r / b / ARMS[a][2]) for r, b in ARMS[a][1]] for a in ARMS},
        "excluded": excluded,
        "win_loss": {
            "luna_r60 (gate arm)": win_loss(arms_eps["luna_r60"]),
            "Luna fogged, both seats Luna (gate, silent, wake off)": win_loss(luna_fog_peragent),
            "Luna seat 0 with a scripted seat 1 (both B3 seat arms)": win_loss(luna_seats),
            "Luna centralized": win_loss(arms_eps["luna_central"]),
        },
        "comparisons": comparisons(arms_eps),
    }
    (args.out_dir / "p1_readouts_pooled.json").write_text(
        json.dumps(report, indent=1, sort_keys=True) + "\n")
    (args.out_dir / "p1_readouts_episodes.json").write_text(
        json.dumps(arms_eps, indent=1, sort_keys=True) + "\n")
    md = render(report)
    (args.out_dir / "p1_readouts_pooled.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

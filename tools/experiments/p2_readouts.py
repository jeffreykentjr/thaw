#!/usr/bin/env python3
"""P2 readouts (docs/reboot/p2_design.md section 4, work package WP4).

The survival fraction says whether a team held a P2 condition. These
readouts say why, one group per card:

- B1a depletion: the collapse tick, each scientist's first dispatch that
  shows it knows, the reassignment lag against the DP's own switch, dry
  dispatches to the dead node, and the power lane's share of the team's
  work before and after the collapse;
- B1b thaw front: unlock uptake, the share of late supply drawn from
  unlocked nodes, deliveries by thaw phase against the drain multiplier, and
  the lowest buffer per phase;
- B2a specialization: the division score over pairs of scientists, the
  lane-assignment error against the DP's per-round assignment, cluster
  crossings, and the supply rate by lane;
- B2b scale: effective agents (inverse Simpson of productive dispatch
  shares) beside busy fraction, processing contention, duplicate trips, and
  lane coverage.

Every readout is computed on every episode; a readout whose inputs are
missing is None (the depletion group without a plague, lane coverage without
buffer snapshots). The module is pure: nothing here runs the sim.

Inputs, per episode
-------------------

- The episode config (episodes/<config>.toml): zones, routes, resource
  nodes, the outpost's processing slots and buffer maxima, the thaw block,
  and any `at_tick` plague (the collapse).
- The sim metrics log (<condition>/metrics/<slug>.bin): per tick, each
  scientist's position and action_type, goods_delivered_this_tick,
  thaw_progress and accessible_resource_nodes.
- Controller rows, when there are any:
  - the LLM trace (<condition>/traces/<slug>.jsonl[.gz]). A dispatched
    gather names its node in tool_metadata.gather_node_id (WP3; a top-level
    gather_node_id is read too); a process refused for lack of a slot says
    "all processing slots occupied" in its outcome detail; buffer_snapshot
    gives the lane buffers at the row's tick_after.
  - the scripted action log (<condition>/actions/<slug>.jsonl, written by
    heuristic_agent.py --action-log): params.resource_node on a gather,
    params.target_zone on a move.
  Without either, gathers are read from the metrics log alone: a gather
  starts where a scientist's action_type turns to "gather", at the zone it
  stands in, and its type is known only in a zone with one resource type.

Conventions
-----------

- Node ids are the sim's, derived from the config as spawn_world allocates
  them (config_node_ids; the same rule as dp_replay_agent.config_node_id_map).
- A gather's lane is its raw type's lane: GeothermalOre thermal, CryoCrystal
  power, XenofloraSample biofilter.
- A productive dispatch is a valid move_to, gather, process, deposit or
  repel. Its lane: a gather's own; a move's, the lane of that scientist's
  next accepted gather; a process or deposit's, the lane of its last one.
- A scientist's lane in a DP round is the lane of its accepted gathers that
  start in the round, "combo:<a>+<b>" when they span two lanes (the DP's
  name for a combined trip), and "idle" when it gathers nothing there.
- Clusters are the connected parts of the route graph once the outpost zone
  is removed. A crossing is a move from a zone of one cluster to a zone of
  another, read from the metrics log's stays (fog_readouts.stays).
- Effective agents is 1 / sum(p_i^2) over the configured scientists, p_i a
  scientist's share of the team's productive dispatches (from the metrics
  log alone, the ticks its action_type turns to a productive action; the
  readout's "source" says which); busy fraction is a scientist's share of
  ticks whose action_type is not "noop".
- behavioral_readouts.py adds the P2 block for a P2 run directory: a runner
  family in P2_FAMILIES (manifest.json) or a condition on a P2-only member
  config. Every other run directory's report is unchanged.
"""

from __future__ import annotations

import argparse
import bisect
import itertools
import json
import math
import statistics
import sys
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
if str(_HERE.parent) not in sys.path:
    sys.path.insert(0, str(_HERE.parent))

import fog_readouts as fog  # noqa: E402

REPO_ROOT = _HERE.parents[1]
DEFAULT_EPISODES_DIR = REPO_ROOT / "episodes"
DEFAULT_SCHEDULES_DIR = DEFAULT_EPISODES_DIR / "schedules"

LANES = ("thermal", "power", "biofilter")
TYPE_LANE = {
    "GeothermalOre": "thermal",
    "CryoCrystal": "power",
    "XenofloraSample": "biofilter",
}
SIM_RESOURCE_TYPES = ("geothermal_ore", "cryo_crystal", "xenoflora_sample")
DISPATCH_ACTIONS = fog.DISPATCH_ACTIONS
ACCEPTED_GATHER_RESULTS = fog.ACCEPTED_GATHER_RESULTS
SLOT_DETAIL = "all processing slots occupied"
# The thaw-front phases of the B1b card (p2_design.md section 4.2): before
# the outpost zone starts thawing, until the first unlock, and after.
THAW_PHASE_BOUNDS = (6000, 11000)
# Mirrors tick_base (simulation.rs:4170): drains x (1 + 0.5 x mean thaw).
DRAIN_THAW_COEFF = 0.5
# Lane coverage: a lane is short below this fraction of its buffer_max.
COVERAGE_FRACTION = 0.25
# P2 run directories: the runner families WP2 adds, and the member configs
# only P2 uses. behavioral_readouts adds the P2 block for these.
P2_FAMILIES = frozenset({"deplete", "thawfront", "scalem", "spec"})
P2_MEMBER_CONFIGS = frozenset({"deplete_1x", "scalem3_1x", "scalem4_1x", "frontfog_1x"})


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
def config_node_ids(cfg: dict) -> dict[int, int]:
    """sim node id -> config resource index, as spawn_world allocates ids:
    past the largest zone id, route id and agent count, in TOML order,
    skipping unknown types (dp_replay_agent.config_node_id_map)."""
    zones = (cfg.get("map") or {}).get("zones") or []
    routes = (cfg.get("map") or {}).get("routes") or []
    max_zone = max((int(z["zone_id"]) for z in zones), default=0)
    max_route = max((int(r["route_id"]) for r in routes), default=0)
    agent_count = int((cfg.get("agents") or {}).get("count", 0))
    next_id = max(max_zone, max_route, agent_count) + 1
    out = {}
    for index, res in enumerate(cfg.get("resources") or []):
        if res.get("resource_type") not in SIM_RESOURCE_TYPES:
            continue
        out[next_id] = index
        next_id += 1
    return out


def _thaw_level(zone_pos, init, cfg, ticks):
    """Zone thaw after `ticks` ticks (config_feasibility.thaw_level_after_ticks)."""
    thaw = cfg.get("thaw") or {}
    rate = float(thaw.get("thaw_rate", 0.0) or 0.0)
    acc = float(thaw.get("acceleration", 0.0) or 0.0)
    influence = 0.0
    for center in thaw.get("thaw_centers") or []:
        pos = center.get("position") or {}
        dist = max(1.0, math.dist(zone_pos, (float(pos.get("x", 0.0)), float(pos.get("y", 0.0)))))
        influence += float(center.get("intensity", 1.0)) / (1.0 + dist * 0.01)
    if ticks <= 0:
        return init
    return min(1.0, init + influence * (ticks * rate + acc * ticks * (ticks - 1) / 2.0))


def _ticks_to_thaw(zone_pos, init, cfg, threshold, horizon):
    if init >= threshold:
        return 0
    if _thaw_level(zone_pos, init, cfg, horizon) < threshold:
        return None
    lo, hi = 0, horizon
    while lo < hi:
        mid = (lo + hi) // 2
        if _thaw_level(zone_pos, init, cfg, mid) >= threshold:
            hi = mid
        else:
            lo = mid + 1
    return lo


def _clusters(zones, routes, outpost):
    """zone -> cluster id: connected components of the route graph with the
    outpost zone removed (the outpost itself gets None)."""
    adjacency = defaultdict(set)
    for a, b, _rid in routes:
        if outpost in (a, b):
            continue
        adjacency[a].add(b)
        adjacency[b].add(a)
    cluster = {outpost: None}
    next_id = 0
    for zone in sorted(zones):
        if zone in cluster:
            continue
        stack = [zone]
        while stack:
            z = stack.pop()
            if z in cluster:
                continue
            cluster[z] = next_id
            stack.extend(adjacency[z] - set(cluster))
        next_id += 1
    return cluster


def p2_map(cfg: dict) -> dict:
    """The parts of an episode config the P2 readouts use."""
    fmap = fog.fog_map(cfg)
    zones = fmap["zones"]
    zone_init = {
        int(z["zone_id"]): float(z.get("initial_thaw_level", 0.0))
        for z in (cfg.get("map") or {}).get("zones") or []
    }
    horizon = int(cfg.get("max_ticks") or 18000)
    ids = {index: node_id for node_id, index in config_node_ids(cfg).items()}
    nodes = []
    for index, res in enumerate(cfg.get("resources") or []):
        if index not in ids:
            continue
        zone = int(res["zone_id"])
        gate = float(res.get("requires_thaw_level", 0.0) or 0.0)
        wire = fog.wire_resource_type(res.get("resource_type"))
        unlock = (
            0 if zone_init.get(zone, 0.0) >= gate
            else _ticks_to_thaw(zones[zone], zone_init.get(zone, 0.0), cfg, gate, horizon)
        )
        nodes.append({
            "index": index, "node_id": ids[index], "zone": zone, "type": wire,
            "lane": TYPE_LANE.get(wire), "requires_thaw_level": gate,
            "unlock_tick": unlock,
        })
    zone_types = defaultdict(set)
    for n in nodes:
        zone_types[n["zone"]].add(n["type"])
    plagues = []
    for dis in cfg.get("disasters") or []:
        trigger = dis.get("trigger") or {}
        effect = dis.get("effect") or {}
        if trigger.get("type") == "at_tick" and effect.get("type") == "plague":
            plagues.append({
                "tick": int(trigger["tick"]),
                "type": fog.wire_resource_type(effect.get("resource_type")),
                "zones": [int(z) for z in effect.get("zones") or []],
            })
    outpost_cfg = cfg.get("outpost") or {}
    outpost = fmap["outpost_zone"]
    route_list = fmap["routes"]
    return {
        "fmap": fmap,
        "zones": zones,
        "routes": route_list,
        "outpost_zone": outpost,
        "nodes": nodes,
        "node_by_id": {n["node_id"]: n for n in nodes},
        "zone_types": {z: sorted(t) for z, t in zone_types.items()},
        "processing_slots": int(outpost_cfg.get("processing_slots", 2) or 2),
        "agent_count": int((cfg.get("agents") or {}).get("count", 2) or 2),
        "buffer_max": {
            lane: float((outpost_cfg.get(lane) or {}).get("buffer_max", 100.0) or 100.0)
            for lane in LANES
        },
        "plagues": sorted(plagues, key=lambda p: p["tick"]),
        "clusters": _clusters(zones, route_list, outpost),
        "horizon": horizon,
        "thaws": any(
            float((cfg.get("thaw") or {}).get(key, 0.0) or 0.0) > 0
            for key in ("thaw_rate", "acceleration")
        ),
        "outpost_full_interference_tick": _ticks_to_thaw(
            zones[outpost], zone_init.get(outpost, 0.0), cfg, 1.0, horizon,
        ) if outpost in zones else None,
    }


def load_schedule(config_name: str | None, schedules_dir: Path | None = None) -> dict | None:
    """The committed exhaustive DP schedule of a config, or None."""
    if not config_name:
        return None
    path = Path(schedules_dir or DEFAULT_SCHEDULES_DIR) / f"schedule_{config_name}_exhaustive.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


# --------------------------------------------------------------------------- #
# Controller rows -> decisions
# --------------------------------------------------------------------------- #
def gather_node_id(row) -> int | None:
    """The node a dispatched gather used: gather_node_id (WP3; top level or in
    tool_metadata), else the resource_node the command named."""
    for value in (row.get("gather_node_id"),
                  (row.get("tool_metadata") or {}).get("gather_node_id")):
        if isinstance(value, int) and not isinstance(value, bool):
            return value
    node = fog.row_args(row).get("resource_node")
    return node if isinstance(node, int) and not isinstance(node, bool) else None


def outcome_detail(row) -> str | None:
    """A row's outcome detail: tool_metadata.detail, detail, or the acting
    scientist's last_action_outcome in the rendered observation."""
    for value in ((row.get("tool_metadata") or {}).get("detail"), row.get("detail")):
        if isinstance(value, str):
            return value
    content = row.get("tool_result_content")
    if isinstance(content, str) and content.startswith("{"):
        try:
            obs = json.loads(content)
        except ValueError:
            return None
        outcome = ((obs.get("agent") or {}) if isinstance(obs, dict) else {}).get(
            "last_action_outcome") or {}
        detail = outcome.get("detail")
        return detail if isinstance(detail, str) else None
    return None


def _zone_at_tick(pmap, tracks, agent, tick):
    return fog._zone_of_agent(pmap["fmap"], tracks, agent, tick)


def _metrics_gather_after(tracks, agent, start, end):
    return fog._gather_started(tracks, agent, start, end if end is not None else start + 60)


def decisions_from_rows(rows, source: str, pmap: dict, tracks: dict | None = None) -> list[dict]:
    """Normalize trace rows (source "trace") or action log rows (source
    "action_log") into productive dispatch decisions:
    {agent, tick, action, target_zone, gather_type, node, zone, type, lane,
    accepted, slot_refused}."""
    tracks = tracks or {}
    out = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if row.get("record_type") not in (None, "step", "action"):
            continue
        action = row.get("action_name")
        agent = row.get("agent_id")
        tick = fog.row_tick(row, source)
        if action not in DISPATCH_ACTIONS or row.get("action_valid") is False:
            continue
        if not (isinstance(agent, int) and agent >= 0) or not isinstance(tick, int):
            continue
        args = fog.row_args(row)
        d = {
            "agent": agent, "tick": tick, "action": action, "target_zone": None,
            "gather_type": None, "node": None, "zone": None, "type": None,
            "lane": None, "accepted": None, "slot_refused": False,
        }
        if action == "move_to":
            tz = args.get("target_zone", row.get("target_zone"))
            if isinstance(tz, int):
                d["target_zone"] = tz
            elif isinstance(args.get("target_route"), int):
                here = _zone_at_tick(pmap, tracks, agent, tick)
                for a, b, rid in pmap["routes"]:
                    if rid == args["target_route"] and here in (a, b):
                        d["target_zone"] = b if here == a else a
            d["gather_type"] = fog.wire_resource_type(
                row.get("gather_type", args.get("gather_type")))
        elif action == "gather":
            node = gather_node_id(row)
            d["node"] = node
            info = pmap["node_by_id"].get(node) if node is not None else None
            if info is not None:
                d["zone"], d["type"] = info["zone"], info["type"]
            else:
                d["type"] = fog.wire_resource_type(
                    row.get("resource_type", args.get("resource_type")))
                zone = row.get("zone_id", args.get("zone_id"))
                d["zone"] = zone if isinstance(zone, int) else _zone_at_tick(
                    pmap, tracks, agent, tick)
                if d["type"] is None and d["zone"] is not None:
                    kinds = pmap["zone_types"].get(d["zone"]) or []
                    d["type"] = kinds[0] if len(kinds) == 1 else None
            d["lane"] = TYPE_LANE.get(d["type"])
            if row.get("action_result") is not None:
                d["accepted"] = row.get("action_result") in ACCEPTED_GATHER_RESULTS
            elif isinstance(row.get("accepted"), bool):
                d["accepted"] = row["accepted"]
        elif action == "process":
            detail = outcome_detail(row)
            d["slot_refused"] = bool(detail and SLOT_DETAIL in detail)
        out.append(d)
    out.sort(key=lambda d: (d["tick"], d["agent"]))
    # A gather with no recorded result (an action log) is accepted when the
    # metrics log shows the scientist gathering before its next decision;
    # without a metrics log it is taken as accepted.
    for i, d in enumerate(out):
        if d["action"] != "gather" or d["accepted"] is not None:
            continue
        if not tracks:
            d["accepted"] = True
            continue
        nxt = next((e["tick"] for e in out[i + 1:] if e["agent"] == d["agent"]), None)
        d["accepted"] = _metrics_gather_after(tracks, d["agent"], d["tick"], nxt)
    return out


def decisions_from_metrics(tracks: dict, pmap: dict) -> list[dict]:
    """Gathers read from the metrics log alone: a gather starts on each tick
    a scientist's action_type turns to "gather"."""
    out = []
    for agent, rows in tracks.items():
        prev = None
        for row in rows:
            if row["action"] == "gather" and (prev is None or prev["action"] != "gather"
                                              or row["tick"] != prev["tick"] + 1):
                zone = fog.zone_at(pmap["fmap"], row["x"], row["y"])
                kinds = pmap["zone_types"].get(zone) or []
                kind = kinds[0] if len(kinds) == 1 else None
                out.append({
                    "agent": agent, "tick": row["tick"], "action": "gather",
                    "target_zone": None, "gather_type": None, "node": None,
                    "zone": zone, "type": kind, "lane": TYPE_LANE.get(kind),
                    "accepted": True, "slot_refused": False,
                })
            prev = row
    out.sort(key=lambda d: (d["tick"], d["agent"]))
    return out


def action_starts_from_metrics(tracks: dict) -> list[dict]:
    """Productive dispatches read from the metrics log alone, for effective
    agents without controller rows: each tick a scientist's action_type
    turns to a productive action (a move retargeted in flight is one)."""
    productive = {"move", "gather", "process", "deposit", "repel"}
    out = []
    for agent, rows in tracks.items():
        prev = None
        for row in rows:
            if row["action"] in productive and (
                    prev is None or prev["action"] != row["action"]
                    or row["tick"] != prev["tick"] + 1):
                out.append({"agent": agent, "tick": row["tick"], "action": row["action"]})
            prev = row
    out.sort(key=lambda d: (d["tick"], d["agent"]))
    return out


def snapshots_from_rows(rows) -> list[tuple[int, dict]]:
    """(tick, {lane: buffer}) from each trace row's buffer_snapshot, stamped at
    its tick_after, tick-ascending."""
    out = []
    for row in rows or []:
        bs = row.get("buffer_snapshot") if isinstance(row, dict) else None
        if not isinstance(bs, dict):
            continue
        tick = row.get("tick_after", row.get("tick_before"))
        if not isinstance(tick, int):
            continue
        buffers = {}
        for lane in LANES:
            state = bs.get(lane)
            if isinstance(state, dict) and isinstance(state.get("buffer"), (int, float)):
                buffers[lane] = float(state["buffer"])
        if buffers:
            out.append((tick, buffers))
    out.sort(key=lambda s: s[0])
    return out


# --------------------------------------------------------------------------- #
# Shared helpers
# --------------------------------------------------------------------------- #
def accepted_gathers(decisions) -> list[dict]:
    return [d for d in decisions if d["action"] == "gather" and d["accepted"]]


def dispatch_lanes(decisions) -> list[tuple[dict, str | None]]:
    """Each productive dispatch with its lane (see the module conventions)."""
    by_agent = defaultdict(list)
    for d in decisions:
        by_agent[d["agent"]].append(d)
    out = []
    for agent, ds in by_agent.items():
        last = None
        gathers = [(i, d) for i, d in enumerate(ds) if d["action"] == "gather"
                   and d["accepted"] and d["lane"]]
        for i, d in enumerate(ds):
            if d["action"] == "gather":
                lane = d["lane"] if d["accepted"] else None
                if lane:
                    last = lane
            elif d["action"] == "move_to":
                nxt = next((g for j, g in gathers if j > i), None)
                lane = nxt["lane"] if nxt else None
            else:
                lane = last
            out.append((d, lane))
    out.sort(key=lambda item: (item[0]["tick"], item[0]["agent"]))
    return out


def end_tick_of(tracks, decisions, pmap) -> int:
    ticks = [rows[-1]["tick"] for rows in tracks.values() if rows]
    if ticks:
        return max(ticks)
    if decisions:
        return max(d["tick"] for d in decisions)
    return pmap["horizon"]


def _per_ktick(count, span):
    return 1000.0 * count / span if span and span > 0 else None


# --------------------------------------------------------------------------- #
# Readouts
# --------------------------------------------------------------------------- #
def division_score(gathers, agents=None) -> dict:
    """Mean over pairs of active scientists of 1 - overlap of their lane
    shares (the two-scientist division score of behavioral_readouts, over
    pairs). None with fewer than two scientists gathering."""
    counts = defaultdict(Counter)
    for g in gathers:
        if g["lane"]:
            counts[g["agent"]][g["lane"]] += 1
    shares = {
        a: {lane: c[lane] / sum(c.values()) for lane in LANES}
        for a, c in counts.items() if sum(c.values())
    }
    active = sorted(shares)
    pairs = [
        1.0 - sum(min(shares[a][lane], shares[b][lane]) for lane in LANES)
        for a, b in itertools.combinations(active, 2)
    ]
    return {
        "per_agent_lane_share": {str(a): shares[a] for a in active},
        "division_score": statistics.fmean(pairs) if pairs else None,
        "pairs": len(pairs),
    }


def effective_agents(decisions, agent_count: int) -> dict:
    """Inverse Simpson index of productive dispatch shares over the
    configured scientists (decision 7)."""
    counts = Counter(d["agent"] for d in decisions)
    total = sum(counts.values())
    if not total:
        return {"effective_agents": None, "dispatch_share": {}}
    shares = {a: counts.get(a, 0) / total for a in range(max(agent_count, max(counts) + 1))}
    return {
        "effective_agents": 1.0 / sum(p * p for p in shares.values()),
        "dispatch_share": {str(a): s for a, s in sorted(shares.items())},
    }


def busy_fraction(tracks, agent_count: int) -> dict | None:
    """Per scientist, the share of metrics ticks whose action_type is not
    "noop"; the team's mean and sum (behavior_metrics' busy fraction)."""
    if not tracks:
        return None
    per = {}
    for a in range(agent_count):
        rows = tracks.get(a) or []
        per[str(a)] = (
            sum(1 for r in rows if r["action"] not in ("noop", None)) / len(rows)
            if rows else 0.0
        )
    return {"per_agent": per, "mean": statistics.fmean(per.values()),
            "sum": sum(per.values())}


def supply_rate(gathers, end_tick) -> dict:
    """Accepted gathers per 1000 ticks by lane."""
    counts = Counter(g["lane"] for g in gathers if g["lane"])
    return {lane: _per_ktick(counts.get(lane, 0), end_tick) for lane in LANES}


def _round_label(lanes):
    lanes = sorted(set(lanes))
    if not lanes:
        return "idle"
    if len(lanes) == 1:
        return lanes[0]
    return "combo:" + "+".join(lanes)


def lane_assignment_error(gathers, schedule, agent_count: int, end_tick: int) -> dict | None:
    """Per DP round up to the episode's end: the team's lane labels (one per
    scientist) against the DP's assignment counts. The round's error is the
    share of scientists that would have to change label to match the DP
    (half the L1 distance of the counts, over N); the episode's is the mean
    over rounds weighted by the ticks each round covers."""
    rounds = (schedule or {}).get("rounds") or []
    if not rounds:
        return None
    by_agent = defaultdict(list)
    for g in gathers:
        if g["lane"]:
            by_agent[g["agent"]].append(g)
    total_w = 0.0
    total_e = 0.0
    per_round = []
    for r in rounds:
        start, end = int(r["start_tick"]), int(r["end_tick"])
        if start >= end_tick:
            break
        stop = min(end, end_tick)
        labels = Counter()
        for a in range(agent_count):
            lanes = [g["lane"] for g in by_agent.get(a, []) if start <= g["tick"] < stop]
            labels[_round_label(lanes)] += 1
        want = Counter({k: int(v) for k, v in (r.get("assignment") or {}).items()})
        keys = set(labels) | set(want)
        error = sum(abs(labels.get(k, 0) - want.get(k, 0)) for k in keys) / (2.0 * agent_count)
        weight = stop - start
        total_w += weight
        total_e += weight * error
        per_round.append({"start": start, "end": stop, "team": dict(labels),
                          "dp": dict(want), "error": error})
    return {
        "error": total_e / total_w if total_w else None,
        "rounds": len(per_round),
        "per_round": per_round,
    }


def crossings(tracks, pmap, end_tick) -> dict | None:
    """Moves from one cluster to another (via the outpost), per scientist per
    1000 ticks, from the metrics log's stays."""
    if not tracks:
        return None
    clusters = pmap["clusters"]
    if len({c for c in clusters.values() if c is not None}) < 2:
        return {"per_agent": {}, "per_agent_per_ktick": {}, "total": 0,
                "per_scientist_per_ktick": 0.0}
    per = {}
    for agent, rows in tracks.items():
        last = None
        n = 0
        for stay in fog.stays(pmap["fmap"], rows):
            cluster = clusters.get(stay["zone"])
            if cluster is None:
                continue
            if last is not None and cluster != last:
                n += 1
            last = cluster
        per[str(agent)] = n
    rates = {a: _per_ktick(n, end_tick) for a, n in per.items()}
    vals = [v for v in rates.values() if v is not None]
    return {
        "per_agent": per,
        "per_agent_per_ktick": rates,
        "total": sum(per.values()),
        "per_scientist_per_ktick": statistics.fmean(vals) if vals else None,
    }


def depletion(decisions, gathers, pmap, schedule, end_tick) -> dict | None:
    """B1a: the collapse of the first at_tick plague. None without one."""
    if not pmap["plagues"]:
        return None
    plague = pmap["plagues"][0]
    t, kind, dead = plague["tick"], plague["type"], set(plague["zones"])
    alive = sorted({n["zone"] for n in pmap["nodes"]
                    if n["type"] == kind and n["zone"] not in dead})
    agents = range(pmap["agent_count"])
    first_aware = {}
    for a in agents:
        found = None
        for d in decisions:
            if d["agent"] != a or d["tick"] < t:
                continue
            if d["action"] == "move_to" and d["target_zone"] in alive and \
                    d["gather_type"] in (None, kind):
                found = d["tick"]
                break
            if d["action"] == "gather" and d["type"] == kind and d["zone"] in alive:
                found = d["tick"]
                break
        first_aware[str(a)] = None if found is None else found - t
    after = [g for g in gathers if g["tick"] >= t and g["type"] == kind and g["zone"] in alive]
    per_agent_lag = {}
    for a in agents:
        mine = [g["tick"] for g in after if g["agent"] == a]
        per_agent_lag[str(a)] = (min(mine) - t) if mine else None
    team_lag = (min(g["tick"] for g in after) - t) if after else None
    dp_switch = _dp_switch_tick(schedule, pmap, dead, kind)
    dp_lag = None if dp_switch is None else dp_switch - t
    dead_zone_types = {z: pmap["zone_types"].get(z) or [] for z in dead}
    dry_moves = sum(
        1 for d in decisions
        if d["action"] == "move_to" and d["tick"] >= t and d["target_zone"] in dead
        and (d["gather_type"] == kind
             or (d["gather_type"] is None and dead_zone_types.get(d["target_zone"]) == [kind]))
    )
    dry_gathers = sum(
        1 for d in decisions
        if d["action"] == "gather" and d["tick"] >= t and d["zone"] in dead
        and d["type"] in (kind, None)
    )
    lane = TYPE_LANE.get(kind)
    before = [lane_ for d, lane_ in dispatch_lanes(decisions) if d["tick"] < t and lane_]
    later = [lane_ for d, lane_ in dispatch_lanes(decisions) if d["tick"] >= t and lane_]
    return {
        "collapse_tick": t,
        "collapsed_type": kind,
        "collapsed_zones": sorted(dead),
        "reached": end_tick >= t,
        "first_aware_after": first_aware,
        "reassignment_lag": team_lag,
        "reassignment_lag_per_agent": per_agent_lag,
        "dp_switch_lag": dp_lag,
        "lag_minus_dp": (team_lag - dp_lag) if team_lag is not None and dp_lag is not None else None,
        "dry_moves": dry_moves,
        "dry_gathers": dry_gathers,
        "lane_share_before": (sum(1 for x in before if x == lane) / len(before)) if before else None,
        "lane_share_after": (sum(1 for x in later if x == lane) / len(later)) if later else None,
    }


def _dp_switch_tick(schedule, pmap, dead, kind):
    """The start of the DP's first round from which its trips for this type
    use only nodes outside the dead zones (the planner's switch)."""
    rounds = (schedule or {}).get("rounds") or []
    if not rounds:
        return None
    index_zone = {f"config:{n['index']}": n["zone"] for n in pmap["nodes"] if n["type"] == kind}

    def zones_of(r):
        used = set()
        for trip in r.get("trip_dispatches") or []:
            for node in [trip.get("node_id"), *(trip.get("node_ids") or [])]:
                if node in index_zone:
                    used.add(index_zone[node])
        return used

    last_dead = None
    for i, r in enumerate(rounds):
        if zones_of(r) & dead:
            last_dead = i
    for i, r in enumerate(rounds):
        if (last_dead is None or i > last_dead) and zones_of(r) - dead:
            return int(r["start_tick"])
    return None


def thaw_front(gathers, records, pmap, snapshots, end_tick,
               phase_bounds=THAW_PHASE_BOUNDS) -> dict | None:
    """B1b: unlock uptake, late supply from unlocked nodes, deliveries and
    the drain multiplier by phase, and the lowest buffer per phase."""
    gated = [n for n in pmap["nodes"] if n["requires_thaw_level"] > 0]
    unlocks = []
    observed = []
    if records:
        prev = None
        for rec in records:
            count = rec.get("accessible_resource_nodes")
            if isinstance(count, int):
                if prev is not None and count > prev:
                    observed.extend([rec["tick"]] * (count - prev))
                prev = count
    ordered = sorted((n for n in gated if n["unlock_tick"] is not None),
                     key=lambda n: (n["unlock_tick"], n["index"]))
    for i, n in enumerate(ordered):
        tick = observed[i] if len(observed) == len(ordered) else n["unlock_tick"]
        if tick is None or tick > end_tick:
            continue
        first = next((g["tick"] for g in gathers if g["tick"] >= tick
                      and g["zone"] == n["zone"] and g["type"] == n["type"]), None)
        unlocks.append({"zone": n["zone"], "type": n["type"], "unlock_tick": tick,
                        "config_unlock_tick": n["unlock_tick"],
                        "uptake_lag": None if first is None else first - tick})
    first_unlock = min((u["unlock_tick"] for u in unlocks), default=None)
    late_share = None
    if first_unlock is not None:
        late = [g for g in gathers if g["tick"] >= first_unlock]
        opened = {(u["zone"], u["type"]) for u in unlocks}
        if late:
            late_share = sum(1 for g in late if (g["zone"], g["type"]) in opened) / len(late)
    phases = []
    bounds = [0, *phase_bounds, end_tick + 1]
    for lo, hi in zip(bounds, bounds[1:]):
        if lo >= end_tick + 1 or hi <= lo:
            continue
        entry = {"start": lo, "end": hi - 1, "goods_per_ktick": None,
                 "drain_multiplier": None, "lowest_buffer": None, "lowest_lane": None}
        if records:
            span = [r for r in records if lo <= r["tick"] < hi]
            if span:
                goods = sum(int(r.get("goods_delivered_this_tick") or 0) for r in span)
                entry["goods_per_ktick"] = _per_ktick(goods, len(span))
                thaw = [float(r.get("thaw_progress") or 0.0) for r in span]
                entry["drain_multiplier"] = 1.0 + DRAIN_THAW_COEFF * statistics.fmean(thaw)
        low = None
        for tick, buffers in snapshots or []:
            if lo <= tick < hi:
                for lane, value in buffers.items():
                    if low is None or value < low[0]:
                        low = (value, lane)
        if low is not None:
            entry["lowest_buffer"], entry["lowest_lane"] = low
        phases.append(entry)
    lags = [u["uptake_lag"] for u in unlocks if u["uptake_lag"] is not None]
    return {
        "unlocks": unlocks,
        "median_uptake_lag": statistics.median(lags) if lags else None,
        "late_supply_from_unlocked": late_share,
        "phases": phases,
    }


def contention(decisions, tracks, pmap, end_tick) -> dict:
    """B2b: processes refused for lack of a slot (from the trace's outcome
    detail) per 1000 ticks, and ticks a scientist waited at the outpost to
    process while every slot was busy: at the outpost zone, not processing,
    every slot held by a scientist whose action_type is "process", and its
    next dispatch a process (without controller rows, any such tick)."""
    refused = sum(1 for d in decisions if d["action"] == "process" and d["slot_refused"])
    wait = None
    if tracks:
        slots = pmap["processing_slots"]
        by_tick = defaultdict(dict)
        for agent, rows in tracks.items():
            for r in rows:
                by_tick[r["tick"]][agent] = r
        next_by_agent = defaultdict(list)
        for d in decisions:
            next_by_agent[d["agent"]].append((d["tick"], d["action"]))
        wait = 0
        outpost = pmap["outpost_zone"]
        for tick, rows in by_tick.items():
            busy = sum(1 for r in rows.values() if r["action"] == "process")
            if busy < slots:
                continue
            for agent, r in rows.items():
                if r["action"] == "process":
                    continue
                if fog.zone_at(pmap["fmap"], r["x"], r["y"]) != outpost:
                    continue
                pending = next_by_agent.get(agent)
                if pending:
                    i = bisect.bisect_left(pending, (tick, ""))
                    if i >= len(pending) or pending[i][1] != "process":
                        continue
                wait += 1
    return {
        "slot_refusals": refused,
        "slot_refusals_per_ktick": _per_ktick(refused, end_tick),
        "slot_wait_ticks": wait,
    }


def lane_coverage(decisions, snapshots, pmap, end_tick) -> dict | None:
    """Ticks with a lane below COVERAGE_FRACTION of its buffer_max and no
    scientist on that lane (a scientist is on the lane of its latest
    productive dispatch, see dispatch_lanes). Needs buffer snapshots, so it
    is None on an action log or a metrics log alone. Buffers hold their last
    snapshot until the next one."""
    if not snapshots:
        return None
    ticks_by_agent = defaultdict(list)
    lanes_by_agent = defaultdict(list)
    for d, lane in dispatch_lanes(decisions):
        ticks_by_agent[d["agent"]].append(d["tick"])
        lanes_by_agent[d["agent"]].append(lane)
    agents = list(range(pmap["agent_count"]))
    uncovered = Counter()
    short = Counter()
    points = sorted({0, *[t for t, _ in snapshots], *[d["tick"] for d in decisions], end_tick})
    snap_ticks = [t for t, _ in snapshots]
    for lo, hi in zip(points, points[1:]):
        i = bisect.bisect_right(snap_ticks, lo) - 1
        if i < 0:
            continue
        buffers = snapshots[i][1]
        covered = set()
        for a in agents:
            j = bisect.bisect_right(ticks_by_agent.get(a) or [], lo) - 1
            if j >= 0 and lanes_by_agent[a][j]:
                covered.add(lanes_by_agent[a][j])
        for lane in LANES:
            value = buffers.get(lane)
            if value is None or value >= COVERAGE_FRACTION * pmap["buffer_max"][lane]:
                continue
            short[lane] += hi - lo
            if lane not in covered:
                uncovered[lane] += hi - lo
    return {
        "short_ticks": {lane: short.get(lane, 0) for lane in LANES},
        "uncovered_ticks": {lane: uncovered.get(lane, 0) for lane in LANES},
        "uncovered_total": sum(uncovered.values()),
    }


def duplicate_trips(cfg, records, rows, source) -> dict | None:
    """Two scientists moving to the same zone for the same type with
    overlapping travel (fog_readouts.duplicate_trips)."""
    if not records or rows is None:
        return None
    fmap = fog.fog_map(cfg)
    tracks = fog.agent_tracks(records)
    events = fog.events_from_rows(rows, source=source)
    fog._resolve_moves(fmap, tracks, events)
    out = fog.duplicate_trips(fmap, tracks, events)
    return out


def messages_after(rows, tick) -> dict | None:
    """frontfog_1x: messages sent (charged) and delivered on or after the tick
    the outpost's interference is at its maximum."""
    if rows is None or tick is None:
        return None
    sent = delivered = 0
    for row in rows:
        for receipt in fog.row_receipts(row):
            rtick = receipt.get("tick")
            if not isinstance(rtick, int) or rtick < tick:
                continue
            if receipt.get("status") in fog.CHARGED_STATUSES:
                sent += 1
            if receipt.get("status") == "delivered":
                delivered += 1
    return {"from_tick": tick, "sent": sent, "delivered": delivered}


def episode_p2_readout(cfg: dict, records=None, rows=None, source: str | None = None,
                       schedule: dict | None = None) -> dict:
    """Every P2 readout for one episode. records: the decoded metrics log or
    None; rows: trace rows (source "trace") or action log rows (source
    "action_log") or None; schedule: the config's DP schedule or None."""
    pmap = p2_map(cfg)
    tracks = fog.agent_tracks(records) if records else {}
    if rows is not None:
        decisions = decisions_from_rows(rows, source or "trace", pmap, tracks)
    else:
        decisions = decisions_from_metrics(tracks, pmap)
    gathers = accepted_gathers(decisions)
    end_tick = end_tick_of(tracks, decisions, pmap)
    snapshots = snapshots_from_rows(rows) if rows is not None and source == "trace" else []
    if rows is not None:
        productive, productive_source = decisions, source or "trace"
    else:
        productive, productive_source = action_starts_from_metrics(tracks), "metrics"
    fogged = fog.is_fogged(pmap["fmap"])
    return {
        "end_tick": end_tick,
        "source": source if rows is not None else ("metrics" if records else None),
        "gathers": len(gathers),
        "gathers_untyped": sum(1 for g in gathers if g["type"] is None),
        "supply_rate": supply_rate(gathers, end_tick),
        "division": division_score(gathers),
        "lane_assignment_error": lane_assignment_error(
            gathers, schedule, pmap["agent_count"], end_tick),
        "crossings": crossings(tracks, pmap, end_tick),
        "effective_agents": (
            {**effective_agents(productive, pmap["agent_count"]), "source": productive_source}
            if productive else None
        ),
        "busy_fraction": busy_fraction(tracks, pmap["agent_count"]),
        "contention": contention(decisions if rows is not None else [], tracks, pmap, end_tick),
        "duplicate_trips": duplicate_trips(cfg, records, rows, source or "trace"),
        "lane_coverage": lane_coverage(decisions, snapshots, pmap, end_tick),
        "depletion": depletion(decisions, gathers, pmap, schedule, end_tick),
        "thaw_front": thaw_front(gathers, records, pmap, snapshots, end_tick)
        if pmap["thaws"] else None,
        "messages_after_interference": messages_after(
            rows, pmap["outpost_full_interference_tick"]) if fogged else None,
    }


# --------------------------------------------------------------------------- #
# Run directory
# --------------------------------------------------------------------------- #
def _get(d, *path):
    for key in path:
        if not isinstance(d, dict):
            return None
        d = d.get(key)
    return d


def _median(values):
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return statistics.median(vals) if vals else None


AGGREGATE_FIELDS = {
    "division_score": ("division", "division_score"),
    "lane_assignment_error": ("lane_assignment_error", "error"),
    "crossings_per_ktick": ("crossings", "per_scientist_per_ktick"),
    "power_supply_rate": ("supply_rate", "power"),
    "effective_agents": ("effective_agents", "effective_agents"),
    "busy_sum": ("busy_fraction", "sum"),
    "slot_refusals_per_ktick": ("contention", "slot_refusals_per_ktick"),
    "slot_wait_ticks": ("contention", "slot_wait_ticks"),
    "duplicate_rate": ("duplicate_trips", "duplicate_rate"),
    "uncovered_ticks": ("lane_coverage", "uncovered_total"),
    "reassignment_lag": ("depletion", "reassignment_lag"),
    "lag_minus_dp": ("depletion", "lag_minus_dp"),
    "dry_moves": ("depletion", "dry_moves"),
    "power_share_before": ("depletion", "lane_share_before"),
    "power_share_after": ("depletion", "lane_share_after"),
    "unlock_uptake_lag": ("thaw_front", "median_uptake_lag"),
    "late_supply_from_unlocked": ("thaw_front", "late_supply_from_unlocked"),
}


def aggregate(episodes: list[dict]) -> dict:
    out = {"n": len(episodes)}
    for name, path in AGGREGATE_FIELDS.items():
        out[name] = _median([_get(e, *path) for e in episodes])
    return out


def _manifest_family(run_dir: Path) -> str | None:
    path = Path(run_dir) / "manifest.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text()).get("family")
    except (OSError, ValueError, AttributeError):
        return None


def is_p2_run(run_dir: Path, config_names) -> bool:
    """A run directory gets the P2 block when its runner family is a P2
    family or some condition runs a config only P2 uses."""
    return (_manifest_family(run_dir) in P2_FAMILIES
            or bool(set(config_names) & P2_MEMBER_CONFIGS))


def p2_report(run_dir, conditions=None, episodes_dir=None, schedules_dir=None,
              force: bool | None = None) -> dict | None:
    """P2 readouts for every condition of a P2 run directory, or None for any
    other run directory (force=True computes them anyway, force=False never)."""
    run_dir = Path(run_dir)
    if force is False or not run_dir.is_dir():
        return None
    summary = fog.load_summary(run_dir)
    candidates = [
        c.name for c in sorted(run_dir.iterdir())
        if c.is_dir() and ((c / "traces").is_dir() or (c / "metrics").is_dir())
    ]
    if conditions:
        candidates = [c for c in candidates if c in set(conditions)]
    found = {}
    for cond in candidates:
        files = fog.episode_files(run_dir / cond)
        try:
            name, _ = fog._condition_config(run_dir, cond, summary, files)
        except (OSError, ValueError):
            continue
        if name:
            found[cond] = (name, files)
    if not force and not is_p2_run(run_dir, [n for n, _ in found.values()]):
        return None
    per_condition = {}
    for cond, (name, files) in found.items():
        try:
            cfg = fog.load_config(name, episodes_dir)
        except (OSError, ValueError, tomllib.TOMLDecodeError):
            cfg = None
        if cfg is None:
            continue
        schedule = load_schedule(Path(str(name)).stem, schedules_dir)
        episodes = []
        excluded = 0
        for seed, info in sorted(files.items()):
            rows, source = None, None
            if info["trace"] is not None:
                rows = fog._read_jsonl(info["trace"])
                if not any(r.get("terminal") for r in rows):
                    excluded += 1
                    continue
                source = "trace"
            elif info["action_log"] is not None:
                rows = fog._read_jsonl(info["action_log"])
                source = "action_log"
            records = fog.read_metrics(info["metrics"])
            if records is None and rows is None:
                excluded += 1
                continue
            episodes.append({"seed": seed, **episode_p2_readout(
                cfg, records, rows, source, schedule)})
        per_condition[cond] = {
            "config": name,
            "aggregate": aggregate(episodes),
            "n_excluded": excluded,
            "episodes": episodes,
        }
    if not per_condition:
        return None
    return {"conditions": per_condition}


def render_p2_markdown(report: dict) -> str:
    def fmt(v, spec=".3f"):
        return format(v, spec) if isinstance(v, (int, float)) and not isinstance(v, bool) else "-"

    lines = [
        "## P2 readouts",
        "",
        "Medians over episodes. Definitions: tools/experiments/p2_readouts.py "
        "and docs/reboot/p2_design.md section 4.",
        "",
        "| condition | config | n | division | lane_err | crossings/kt | power/kt | "
        "eff_agents | busy_sum | slot_refusals/kt | slot_wait | dup_rate | uncovered | "
        "reassign_lag | lag-DP | dry_moves | power_share before/after | unlock_lag | "
        "late_unlocked |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|",
    ]
    for cond, data in report["conditions"].items():
        a = data["aggregate"]
        lines.append(
            f"| {cond} | {data['config']} | {a['n']} | {fmt(a['division_score'])} | "
            f"{fmt(a['lane_assignment_error'])} | {fmt(a['crossings_per_ktick'], '.2f')} | "
            f"{fmt(a['power_supply_rate'], '.2f')} | {fmt(a['effective_agents'], '.2f')} | "
            f"{fmt(a['busy_sum'], '.2f')} | {fmt(a['slot_refusals_per_ktick'], '.2f')} | "
            f"{fmt(a['slot_wait_ticks'], '.0f')} | {fmt(a['duplicate_rate'])} | "
            f"{fmt(a['uncovered_ticks'], '.0f')} | {fmt(a['reassignment_lag'], '.0f')} | "
            f"{fmt(a['lag_minus_dp'], '.0f')} | {fmt(a['dry_moves'], '.0f')} | "
            f"{fmt(a['power_share_before'])}/{fmt(a['power_share_after'])} | "
            f"{fmt(a['unlock_uptake_lag'], '.0f')} | {fmt(a['late_supply_from_unlocked'])} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--conditions", default=None)
    parser.add_argument("--episodes-dir", type=Path, default=None)
    parser.add_argument("--schedules-dir", type=Path, default=None)
    parser.add_argument("--json", action="store_true", help="print the JSON report")
    args = parser.parse_args()
    conditions = (
        [c.strip() for c in args.conditions.split(",") if c.strip()]
        if args.conditions else None
    )
    report = p2_report(args.run_dir, conditions, args.episodes_dir, args.schedules_dir,
                       force=True)
    if report is None:
        print("no condition with a readable config and episode files")
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_p2_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

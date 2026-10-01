#!/usr/bin/env python3
"""Fog and messaging readouts (P1, work package WP5).

The survival fraction says whether a team held a fogged condition. These
readouts say why: how fast the team saw the map, whether its trips found
something to gather, how long a seen node waited for its first gather, what
the team said on the channel, whether the listener acted on it, and whether
two scientists made the same trip at once. The definitions are section 6 of
docs/reboot/p1_design.md; the trace fields they read are fixed in its
section 4.4.

The module is pure: every readout is a function of the episode config, the
sim metrics log and the controller's event rows, and nothing here runs the
sim. behavioral_readouts.py calls fog_report() for a run directory and prints
the fog block only when some condition's perception range is below the map
extent, so full-vision run directories produce the same report as before.

Inputs, per episode
-------------------

- The episode config (episodes/<config>.toml): zone centers, the outpost
  zone, the resource nodes, agents.perception_range and the bandwidth block
  (max, refill_per_tick, refill_every_ticks with default 1).
- The sim metrics log (<condition>/metrics/<slug>.bin, decoded by
  tools/decode_metrics.read_records): one record per tick with, per agent,
  position_x, position_y, action_type ("move", "gather", "noop", ...),
  messages_sent (charged sends this tick), messages_received and
  bandwidth_used (max minus remaining).
- Controller rows, from either source:
  - the LLM trace (<condition>/traces/<slug>.jsonl[.gz]). Decisions are step
    rows with agent_id >= 0 whose action is a dispatch (move_to, gather,
    process, deposit, repel); the decision tick is tick_before, the tick of
    the observation the command answered. A send_message step row carries
    message_receipt (one receipt or a list). A step row that rendered an
    observation carries inbox_rendered. A wake is a control row with
    action_name "wake_on_message".
  - the scripted action log (<condition>/actions/<slug>.jsonl, written by
    heuristic_agent.py --action-log). Each row has agent_id, tick,
    action_name and params (move_to: target_zone; gather: resource_node).
    WP3 extends it with the same optional fields the trace uses:
    gather_type on a move (the raw type the move is for), resource_type and
    zone_id on a gather, message_receipt or message_receipts on a send, and
    inbox_rendered on the row of the tick the scientist read its inbox.

Receipts follow section 4.1: {tick, target, kind, cost, status,
delivered_to}. Inbox keys are (from, tick, seq): the sender, the message's
sim tick (the tick on its receipt) and its 0-based position among the
sender's messages of that tick (a sighting with a note gives seq 0 and 1).
An inbox_rendered entry is a [from, tick, seq] list or a dict with those keys;
a dict may also carry kind, zone and resource_type, which are used when the
sender's rows do not give the content.

Conventions
-----------

- A scientist sees a zone when the zone center is within R of its position
  (the sim's filter is distance <= R). Nodes sit at their zone's center, so a
  node is seen exactly when its zone is.
- Power-down shrinks R by 0.75 in the sim. The readouts model it from the
  controller rows' buffer_snapshot (power.operational, the sim's
  health > 0 and buffer > 0 rule), stamped at the row's tick_after: power is
  taken as up before the first snapshot, and the last known status holds
  between rows. Scripted action logs carry no snapshot, so their coverage
  and sightings use R throughout and power_down_unmodeled stays None.
- With items=True the readouts that count items also list them ("items"):
  every dry arrival, every gathered node's sighting-to-gather wait, every
  duplicate trip pair and every rendered message's uptake, each with its
  ticks and scientists. The lists add up to the counts; the viewer's sidecar
  (tools/viewer/build_sidecar.py) reads them. Without it every readout is
  exactly what it was, so reports do not grow.
- The row parsers row_args, row_receipts, row_render_keys, row_tick and
  row_power, and events_from_rows, are public so the sidecar builder parses
  rows the same way.
- A scientist is at a zone when it is within ARRIVAL_RADIUS of the zone
  center. A stay is a maximal run of ticks at one zone. A stay stops when
  the scientist holds still during it: some tick whose position equals the
  previous record's (within STATIONARY_EPSILON), or whose action_type is
  neither "move" nor missing. Zones passed through on a route are crossed
  without holding still, so they are left out. The position test is what
  finds a scientist that arrives, looks and leaves: the metrics log keeps
  a scientist's last action_type until its next command lands, so after a
  move the log reads "move" through the whole stay.
- A trip is a move decision to a non-outpost zone. It arrives at the first
  stay at its target zone that lasts to the decision tick or later and
  starts no later than the scientist's next move decision (or the end of
  the log). Reaching the target counts, whether or not the scientist holds
  still there. The trip's interval runs from the decision tick to the start
  of that stay, or to the next move decision when it never arrives.
"""

from __future__ import annotations

import argparse
import bisect
import itertools
import json
import math
import random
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

from episode_metrics import open_text, resolve_trace  # noqa: E402

REPO_ROOT = _HERE.parents[1]
DEFAULT_EPISODES_DIR = REPO_ROOT / "episodes"

COVERAGE_TICKS = (1000, 2000, 4000)
ARRIVAL_RADIUS = 0.25
STATIONARY_EPSILON = 1e-6
UPTAKE_WINDOW_TICKS = 120
BOOTSTRAP_RESAMPLES = 10000
BOOTSTRAP_SEED = 0
BOOTSTRAP_ALPHA = 0.05
D8_THRESHOLD = 0.9
D8_STRUCK_K = 1
D8_SUBTHRESHOLD_REGION_POINTS = 2

DISPATCH_ACTIONS = frozenset({"move_to", "gather", "process", "deposit", "repel"})
ACCEPTED_GATHER_RESULTS = frozenset({"success", "started", "pending", "ok"})
CHARGED_STATUSES = frozenset({"delivered", "out_of_range"})
WAKE_ACTION = "wake_on_message"
SEND_ACTION = "send_message"

RESOURCE_TYPE_NAMES = {
    "geothermal_ore": "GeothermalOre",
    "cryo_crystal": "CryoCrystal",
    "xenoflora_sample": "XenofloraSample",
}
KIND_NAMES = {
    "resourcesighting": "sighting",
    "resource_sighting": "sighting",
    "sighting": "sighting",
    "intent": "claim",
    "claim": "claim",
    "note": "note",
}
UPTAKE_KINDS = ("sighting", "claim")


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
def wire_resource_type(name):
    """Config snake_case or wire CamelCase -> wire CamelCase (None passes)."""
    if not isinstance(name, str):
        return None
    return RESOURCE_TYPE_NAMES.get(name, name)


def message_kind(kind):
    """Receipt payload variant or tool kind -> sighting / claim / note / other."""
    if not isinstance(kind, str):
        return "unknown"
    return KIND_NAMES.get(kind.strip().lower(), kind.strip().lower())


def fog_map(config: dict, perception_range: float | None = None) -> dict:
    """The parts of an episode config the readouts use.

    perception_range overrides agents.perception_range (the trace header
    records the value a run used).
    """
    zones = {}
    zone_thaw = {}
    for z in (config.get("map") or {}).get("zones") or []:
        pos = z.get("position") or {}
        zones[int(z["zone_id"])] = (float(pos.get("x", 0.0)), float(pos.get("y", 0.0)))
        zone_thaw[int(z["zone_id"])] = float(z.get("initial_thaw_level", 0.0))
    routes = [
        (int(r["zone_a"]), int(r["zone_b"]), int(r.get("route_id", i)))
        for i, r in enumerate((config.get("map") or {}).get("routes") or [])
    ]
    nodes = []
    for index, res in enumerate(config.get("resources") or []):
        zone = int(res["zone_id"])
        nodes.append({
            "index": index,
            "zone": zone,
            "type": wire_resource_type(res.get("resource_type")),
            "accessible": zone_thaw.get(zone, 0.0)
            >= float(res.get("requires_thaw_level", 0.0)),
        })
    agents = config.get("agents") or {}
    bandwidth = agents.get("bandwidth") or {}
    if perception_range is None:
        perception_range = agents.get("perception_range", 10000.0)
    outpost = config.get("outpost") or {}
    extent = 0.0
    for a, b in itertools.combinations(zones.values(), 2):
        extent = max(extent, math.dist(a, b))
    return {
        "zones": zones,
        "routes": routes,
        "outpost_zone": int(outpost.get("zone_id", 0)),
        "nodes": nodes,
        "perception_range": float(perception_range),
        "extent": extent,
        "bandwidth": {
            "max": int(bandwidth.get("max", 10)),
            "refill_per_tick": int(bandwidth.get("refill_per_tick", 1)),
            "refill_every_ticks": max(1, int(bandwidth.get("refill_every_ticks", 1))),
        },
    }


def is_fogged(fmap: dict) -> bool:
    """True when some zone can be out of view: R below the largest distance
    between two zone centers. Every position on the map lies on a route
    between zone centers, so at R at or above that distance every scientist
    sees every zone from anywhere."""
    return fmap["perception_range"] < fmap["extent"]


def load_config(name_or_path, episodes_dir: Path | None = None) -> dict | None:
    """Parse episodes/<name>.toml (or a path). None when it does not exist."""
    if not name_or_path:
        return None
    text = str(name_or_path)
    path = Path(text)
    if not (text.endswith(".toml") or "/" in text):
        path = Path(episodes_dir or DEFAULT_EPISODES_DIR) / f"{text}.toml"
    elif not path.is_absolute() and not path.is_file():
        path = REPO_ROOT / path
    if not path.is_file():
        return None
    with path.open("rb") as handle:
        return tomllib.load(handle)


# --------------------------------------------------------------------------- #
# Metrics log
# --------------------------------------------------------------------------- #
def read_metrics(path) -> list[dict] | None:
    """Decoded TickMetrics records, or None when the file is unusable."""
    if path is None:
        return None
    path = Path(path)
    if not path.is_file():
        return None
    from decode_metrics import read_records

    try:
        records = [
            r for r in read_records(str(path))
            if isinstance(r, dict) and isinstance(r.get("tick"), int)
        ]
    except Exception:
        return None
    return records or None


def agent_tracks(records) -> dict[int, list[dict]]:
    """agent id -> per-tick rows {tick, x, y, action, sent, received, used},
    tick-ascending."""
    tracks: dict[int, list[dict]] = defaultdict(list)
    for rec in records or []:
        for a in rec.get("per_agent") or []:
            if not isinstance(a, dict) or not isinstance(a.get("agent_id"), int):
                continue
            tracks[a["agent_id"]].append({
                "tick": rec["tick"],
                "x": float(a.get("position_x", 0.0)),
                "y": float(a.get("position_y", 0.0)),
                "action": a.get("action_type"),
                "sent": int(a.get("messages_sent") or 0),
                "received": int(a.get("messages_received") or 0),
                "used": int(a.get("bandwidth_used") or 0),
            })
    for rows in tracks.values():
        rows.sort(key=lambda r: r["tick"])
    return dict(tracks)


def zone_at(fmap: dict, x: float, y: float, radius: float = ARRIVAL_RADIUS):
    best, best_d = None, None
    for zid, center in fmap["zones"].items():
        d = math.dist((x, y), center)
        if d <= radius and (best_d is None or d < best_d):
            best, best_d = zid, d
    return best


def _zone_of_agent(fmap, tracks, agent, tick):
    """The zone the agent is at on the last record at or before tick."""
    rows = tracks.get(agent) or []
    i = bisect.bisect_right(rows, tick, key=lambda r: r["tick"])
    if i == 0:
        return None
    found = rows[i - 1]
    return zone_at(fmap, found["x"], found["y"])


def _held_still(row, prev) -> bool:
    """Whether the scientist is stopped on this record: its action is not a
    move, or its position did not change since the previous record. A
    missing action (before the first command) counts on position alone."""
    if row["action"] not in ("move", None):
        return True
    if prev is None or row["tick"] != prev["tick"] + 1:
        return False
    return math.dist((row["x"], row["y"]), (prev["x"], prev["y"])) <= STATIONARY_EPSILON


def stays(fmap: dict, track: list[dict]) -> list[dict]:
    """Maximal runs of ticks at one zone: {zone, arrive, leave, stopped,
    gathered}. leave is the last tick at the zone. stopped is True when the
    scientist holds still at some tick of the stay (see _held_still)."""
    out = []
    current = None
    prev = None
    for row in track:
        zone = zone_at(fmap, row["x"], row["y"])
        if current is not None and zone == current["zone"] and row["tick"] == current["leave"] + 1:
            current["leave"] = row["tick"]
        else:
            if current is not None:
                out.append(current)
            current = None
            if zone is not None:
                current = {"zone": zone, "arrive": row["tick"], "leave": row["tick"],
                           "stopped": False, "gathered": False}
        if current is not None:
            if _held_still(row, prev):
                current["stopped"] = True
            if row["action"] == "gather":
                current["gathered"] = True
        prev = row
    if current is not None:
        out.append(current)
    return out


# --------------------------------------------------------------------------- #
# Controller rows -> events
# --------------------------------------------------------------------------- #
def row_args(row) -> dict:
    """A row's tool arguments: tool_args_json (trace), params (action log)
    or tool_args, as a dict ({} when none parse)."""
    raw = row.get("tool_args_json")
    if isinstance(raw, str):
        try:
            value = json.loads(raw)
        except ValueError:
            value = None
        if isinstance(value, dict):
            return value
    params = row.get("params")
    if isinstance(params, dict):
        return params
    args = row.get("tool_args")
    return args if isinstance(args, dict) else {}


def row_receipts(row) -> list[dict]:
    """A row's message receipts in send order, from message_receipt (one or
    a list) and message_receipts."""
    out = []
    for key in ("message_receipt", "message_receipts"):
        value = row.get(key)
        if isinstance(value, dict):
            out.append(value)
        elif isinstance(value, list):
            out.extend(v for v in value if isinstance(v, dict))
    return out


def row_render_keys(row) -> list[dict]:
    """A row's inbox_rendered entries as dicts with from, tick and seq (and
    whatever content a dict entry carries)."""
    out = []
    for entry in row.get("inbox_rendered") or []:
        if isinstance(entry, dict):
            key = dict(entry)
            key["from"] = entry.get("from", entry.get("sender"))
        elif isinstance(entry, (list, tuple)) and len(entry) >= 2:
            key = {"from": entry[0], "tick": entry[1],
                   "seq": entry[2] if len(entry) > 2 else 0}
        else:
            continue
        key.setdefault("seq", 0)
        out.append(key)
    return out


# The names before UI-R made the parsers public.
_args = row_args
_receipts = row_receipts
_render_keys = row_render_keys


def row_tick(row, source: str):
    """The tick a row's decision answers: tick_before on a trace row, tick on
    an action log row, else tick; None when neither is an int."""
    tick = row.get("tick_before") if source == "trace" else row.get("tick")
    if not isinstance(tick, int):
        tick = row.get("tick") if isinstance(row.get("tick"), int) else None
    return tick


def row_power(row):
    """(tick, operational) from a row's buffer_snapshot, stamped at the
    row's tick_after (the snapshot is the latest observation when the row is
    written), else its tick_before or tick; None without one."""
    bs = row.get("buffer_snapshot")
    if not (isinstance(bs, dict) and isinstance(bs.get("power"), dict)):
        return None
    operational = bs["power"].get("operational")
    if not isinstance(operational, bool):
        return None
    for key in ("tick_after", "tick_before", "tick"):
        if isinstance(row.get(key), int):
            return row[key], operational
    return None


def node_map_from_trace(rows) -> dict[int, dict]:
    """node_id -> {type, zone} from every JSON observation in the trace
    (world blocks and available_actions.can_gather)."""
    out: dict[int, dict] = {}
    for row in rows:
        content = row.get("tool_result_content")
        if not isinstance(content, str) or not content.startswith("{"):
            continue
        try:
            obs = json.loads(content)
        except ValueError:
            continue
        if not isinstance(obs, dict):
            continue
        for zone in obs.get("world") or []:
            if not isinstance(zone, dict):
                continue
            for res in zone.get("resources") or []:
                if isinstance(res, dict) and isinstance(res.get("node_id"), int):
                    entry = out.setdefault(res["node_id"], {})
                    entry.setdefault("type", wire_resource_type(res.get("type")))
                    entry.setdefault("zone", zone.get("zone_id"))
        aa = obs.get("available_actions")
        if isinstance(aa, dict):
            for g in aa.get("can_gather") or []:
                if isinstance(g, dict) and isinstance(g.get("node_id"), int):
                    entry = out.setdefault(g["node_id"], {})
                    entry.setdefault("type", wire_resource_type(g.get("resource_type")))
    return out


def events_from_rows(rows, *, source: str) -> dict:
    """Normalize trace rows (source "trace") or action log rows (source
    "action_log") into decisions, sends, renders and wakes."""
    rows = [r for r in rows if isinstance(r, dict)]
    header = next((r for r in rows if r.get("record_type") == "episode_header"), None)
    node_map = node_map_from_trace(rows) if source == "trace" else {}
    decisions, sends, renders, wakes = [], [], [], []
    power_down_rows = 0
    power = []
    for row in rows:
        rtype = row.get("record_type")
        if rtype == "episode_header":
            continue
        action = row.get("action_name")
        tick = row_tick(row, source)
        if action == WAKE_ACTION or rtype == WAKE_ACTION:
            agent = row.get("scientist")
            if not isinstance(agent, int):
                agent = row.get("agent_id")
            wtick = row.get("tick", tick)
            if isinstance(agent, int) and agent >= 0 and isinstance(wtick, int):
                wakes.append({
                    "agent": agent, "tick": wtick,
                    "ticks_cut": row.get("ticks_cut"),
                    "call": row.get("waiting_call", row.get("call")),
                })
            continue
        if rtype not in (None, "step", "action"):
            continue
        sample = row_power(row)
        if sample is not None:
            power.append(sample)
            if sample[1] is False:
                power_down_rows += 1
        agent = row.get("agent_id")
        if not (isinstance(agent, int) and agent >= 0) or not isinstance(tick, int):
            continue
        keys = row_render_keys(row)
        if keys:
            renders.append({"agent": agent, "tick": tick, "keys": keys})
        receipts = row_receipts(row)
        if action == SEND_ACTION or receipts:
            args = row_args(row)
            for seq, receipt in enumerate(receipts):
                sends.append({"agent": agent, "tick": tick, "seq": seq,
                              "receipt": receipt, "args": args})
        if action not in DISPATCH_ACTIONS or row.get("action_valid") is False:
            continue
        args = row_args(row)
        decision = {
            "agent": agent, "tick": tick, "action": action,
            "target_zone": None, "target_route": None, "gather_type": None,
            "resource_type": None, "resource_node": None, "zone": None,
            "accepted": None,
        }
        if action == "move_to":
            tz = args.get("target_zone", row.get("target_zone"))
            decision["target_zone"] = tz if isinstance(tz, int) else None
            tr = args.get("target_route")
            decision["target_route"] = tr if isinstance(tr, int) else None
            gt = row.get("gather_type", args.get("gather_type"))
            decision["gather_type"] = wire_resource_type(gt)
        elif action == "gather":
            node = args.get("resource_node")
            decision["resource_node"] = node if isinstance(node, int) else None
            rt = row.get("resource_type", args.get("resource_type"))
            if rt is None and isinstance(node, int):
                rt = (node_map.get(node) or {}).get("type")
            decision["resource_type"] = wire_resource_type(rt)
            zone = row.get("zone_id", args.get("zone_id"))
            if zone is None and isinstance(node, int):
                zone = (node_map.get(node) or {}).get("zone")
            decision["zone"] = zone if isinstance(zone, int) else None
            if "action_result" in row and row.get("action_result") is not None:
                decision["accepted"] = row.get("action_result") in ACCEPTED_GATHER_RESULTS
            elif isinstance(row.get("accepted"), bool):
                decision["accepted"] = row["accepted"]
        decisions.append(decision)
    decisions.sort(key=lambda d: (d["tick"], d["agent"]))
    # Stable by tick: rows of one tick keep their order, so the last row
    # written at a tick sets the status held after it.
    power.sort(key=lambda p: p[0])
    return {
        "source": source,
        "header": header,
        "decisions": decisions,
        "sends": sends,
        "renders": renders,
        "wakes": wakes,
        "power_down_rows": power_down_rows if source == "trace" else None,
        # (tick, operational) samples from buffer_snapshot, tick-ascending.
        "power": power,
    }


def _resolve_moves(fmap, tracks, events):
    """Fill target_zone for route moves from the agent's zone at the decision."""
    for d in events["decisions"]:
        if d["action"] != "move_to" or d["target_zone"] is not None:
            continue
        if d["target_route"] is None:
            continue
        here = _zone_of_agent(fmap, tracks, d["agent"], d["tick"])
        for a, b, rid in fmap["routes"]:
            if rid == d["target_route"] and here in (a, b):
                d["target_zone"] = b if here == a else a


def _gather_zone(fmap, tracks, d):
    if d["zone"] is not None:
        return d["zone"]
    return _zone_of_agent(fmap, tracks, d["agent"], d["tick"])


def _gather_started(tracks, agent, start, end):
    rows = tracks.get(agent) or []
    i = bisect.bisect_right(rows, start, key=lambda r: r["tick"])
    while i < len(rows) and rows[i]["tick"] <= end:
        if rows[i]["action"] == "gather":
            return True
        i += 1
    return False


def _gather_accepted(tracks, d, end):
    """A gather decision's acceptance: the row's result when it has one, else
    the metrics log shows the agent gathering after the decision."""
    if d["accepted"] is not None:
        return d["accepted"]
    return _gather_started(tracks, d["agent"], d["tick"], end)


def _next_decision_tick(events, agent, after_tick, action=None):
    for d in events["decisions"]:
        if d["agent"] == agent and d["tick"] > after_tick:
            if action is None or d["action"] == action:
                return d["tick"]
    return None


# --------------------------------------------------------------------------- #
# Power-down
# --------------------------------------------------------------------------- #
POWER_DOWN_PERCEPTION_FACTOR = 0.75


def power_status_at(power, tick: int) -> bool:
    """Whether power is up at tick: the last sample at or before it; up
    before the first sample and with no samples."""
    if not power:
        return True
    i = bisect.bisect_right(power, tick, key=lambda p: p[0])
    return True if i == 0 else bool(power[i - 1][1])


def perception_range_at(fmap: dict, power, tick: int) -> float:
    """R at tick: perception_range, times 0.75 while power is down."""
    r = fmap["perception_range"]
    if power and not power_status_at(power, tick):
        return r * POWER_DOWN_PERCEPTION_FACTOR
    return r


# --------------------------------------------------------------------------- #
# Readouts
# --------------------------------------------------------------------------- #
def map_coverage(fmap: dict, tracks: dict, ticks=COVERAGE_TICKS, power=None) -> dict:
    """Fraction of zones seen by tick t, team and per scientist, at each t in
    ticks and at the end; the first tick every zone was seen; and discovery
    ticks, the first tick every node-bearing zone (and every zone with an
    accessible node) had been seen by some scientist. power is the
    (tick, operational) samples of events_from_rows; R shrinks by 0.75 while
    power is down."""
    zones = fmap["zones"]
    first_seen: dict[int, dict[int, int]] = {}
    end_tick = None
    for agent, rows in tracks.items():
        seen = first_seen.setdefault(agent, {})
        for row in rows:
            end_tick = row["tick"] if end_tick is None else max(end_tick, row["tick"])
            r = perception_range_at(fmap, power, row["tick"])
            for zid, center in zones.items():
                if zid not in seen and math.dist((row["x"], row["y"]), center) <= r:
                    seen[zid] = row["tick"]
    if end_tick is None or not zones:
        return {"available": False}
    team_seen: dict[int, int] = {}
    for seen in first_seen.values():
        for zid, t in seen.items():
            team_seen[zid] = min(t, team_seen.get(zid, t))

    def fraction(seen, t):
        return sum(1 for v in seen.values() if v <= t) / len(zones)

    checkpoints = [int(t) for t in ticks]
    team = {str(t): fraction(team_seen, t) for t in checkpoints}
    team["end"] = fraction(team_seen, end_tick)
    per_agent = {}
    for agent in sorted(first_seen):
        vals = {str(t): fraction(first_seen[agent], t) for t in checkpoints}
        vals["end"] = fraction(first_seen[agent], end_tick)
        per_agent[str(agent)] = vals

    def all_seen_tick(zone_ids):
        zone_ids = set(zone_ids)
        if not zone_ids or any(z not in team_seen for z in zone_ids):
            return None
        return max(team_seen[z] for z in zone_ids)

    node_zones = {n["zone"] for n in fmap["nodes"]}
    accessible_zones = {n["zone"] for n in fmap["nodes"] if n["accessible"]}
    return {
        "available": True,
        "team": team,
        "per_agent": per_agent,
        "full_coverage_tick": all_seen_tick(zones),
        "discovery_tick": all_seen_tick(node_zones),
        "discovery_tick_accessible": all_seen_tick(accessible_zones),
        "zone_first_seen": {str(z): team_seen.get(z) for z in sorted(zones)},
        "end_tick": end_tick,
    }


def coverage_at(coverage: dict, tick: int) -> float | None:
    """Team coverage at any tick from map_coverage's zone_first_seen."""
    if not coverage.get("available"):
        return None
    seen = coverage["zone_first_seen"]
    return sum(1 for v in seen.values() if v is not None and v <= tick) / len(seen)


def revisit_efficiency(fmap: dict, tracks: dict) -> dict:
    """Productive arrivals over all arrivals at non-outpost zones; productive
    means a gather starts before the scientist leaves. An arrival is a stay
    in which the scientist holds still (stays()), so zones crossed on a
    route are not counted. Also counts revisits (arrivals at a zone the
    scientist had arrived at before)."""
    per_agent = {}
    total = productive = revisits = 0
    for agent in sorted(tracks):
        arrivals = [
            s for s in stays(fmap, tracks[agent])
            if s["stopped"] and s["zone"] != fmap["outpost_zone"]
        ]
        visited = set()
        a_revisits = 0
        for s in arrivals:
            if s["zone"] in visited:
                a_revisits += 1
            visited.add(s["zone"])
        a_prod = sum(1 for s in arrivals if s["gathered"])
        per_agent[str(agent)] = {
            "arrivals": len(arrivals),
            "productive": a_prod,
            "revisits": a_revisits,
            "efficiency": a_prod / len(arrivals) if arrivals else None,
        }
        total += len(arrivals)
        productive += a_prod
        revisits += a_revisits
    return {
        "arrivals": total,
        "productive": productive,
        "revisits": revisits,
        "efficiency": productive / total if total else None,
        "per_agent": per_agent,
    }


def _trips(fmap, tracks, events) -> list[dict]:
    """Move decisions to non-outpost zones with their arrival stay, wanted
    type and travel interval."""
    stays_by_agent = {a: stays(fmap, rows) for a, rows in tracks.items()}
    end_tick = max((rows[-1]["tick"] for rows in tracks.values() if rows), default=None)
    decisions = events["decisions"]
    trips = []
    for i, d in enumerate(decisions):
        if d["action"] != "move_to" or d["target_zone"] is None:
            continue
        if d["target_zone"] == fmap["outpost_zone"]:
            continue
        agent, zone = d["agent"], d["target_zone"]
        next_move = _next_decision_tick(events, agent, d["tick"], "move_to")
        horizon = next_move if next_move is not None else end_tick
        arrival = None
        for s in stays_by_agent.get(agent, []):
            if s["zone"] != zone or s["leave"] < d["tick"]:
                continue
            if horizon is not None and s["arrive"] > horizon:
                break
            arrival = s
            break
        wanted = d["gather_type"]
        if wanted is None:
            nxt = next((e for e in decisions[i + 1:] if e["agent"] == agent), None)
            if nxt is not None and nxt["action"] == "gather":
                wanted = nxt["resource_type"]
                if wanted is None:
                    wanted = "any"
        end = arrival["arrive"] if arrival else horizon
        trips.append({
            "agent": agent, "zone": zone, "start": d["tick"],
            "end": end if end is not None else d["tick"],
            "arrival": arrival, "wanted": wanted,
        })
    return trips


def dry_arrivals(fmap: dict, tracks: dict, events: dict, items: bool = False) -> dict:
    """Trips that arrive at their non-outpost zone and gather nothing there:
    no accepted gather of the wanted type by the scientist at that zone
    between the move decision and the end of the stay. These are also the
    empty visits of docs/reboot/p1_readouts.md.

    The wanted type is the move row's declared gather_type (the scripted
    action log), else the type of the scientist's next decision when that
    is a gather (the LLM trace), else "any": a scientist that arrives, finds
    nothing it can gather and moves on made a dry arrival, whatever it went
    for. Moves that never reach their zone are left out. gather_arrivals
    counts every trip that arrives.
    """
    trips = [t for t in _trips(fmap, tracks, events) if t["arrival"] is not None]
    dry = 0
    listed = []
    for t in trips:
        t = dict(t, wanted=t["wanted"] or "any")
        stay = t["arrival"]
        found = False
        for d in events["decisions"]:
            if d["agent"] != t["agent"] or d["action"] != "gather":
                continue
            if not (t["start"] <= d["tick"] <= stay["leave"]):
                continue
            if _gather_zone(fmap, tracks, d) not in (None, t["zone"]):
                continue
            if t["wanted"] != "any" and d["resource_type"] not in (None, t["wanted"]):
                continue
            if _gather_accepted(tracks, d, stay["leave"] + 1):
                found = True
                break
        if not found:
            dry += 1
            listed.append({
                "agent": t["agent"], "zone": t["zone"], "type": t["wanted"],
                "tick": stay["arrive"], "span": [t["start"], stay["arrive"]],
                "leave": stay["leave"],
            })
    out = {
        "gather_arrivals": len(trips),
        "dry": dry,
        "dry_fraction": dry / len(trips) if trips else None,
    }
    if items:
        # One per dry arrival: the trip's decision tick to its arrival.
        out["items"] = listed
    return out


def sighting_to_gather_latency(fmap: dict, tracks: dict, events: dict, power=None,
                               items: bool = False) -> dict:
    """Per node, ticks from the first tick any scientist had it in view to its
    first accepted gather by any scientist; the median over gathered nodes.
    power as in map_coverage."""
    first_seen = {}
    for rows in tracks.values():
        for row in rows:
            r = perception_range_at(fmap, power, row["tick"])
            for node in fmap["nodes"]:
                center = fmap["zones"].get(node["zone"])
                if center is None:
                    continue
                if math.dist((row["x"], row["y"]), center) <= r:
                    t = first_seen.get(node["index"])
                    if t is None or row["tick"] < t:
                        first_seen[node["index"]] = row["tick"]
    first_gather = {}
    first_gatherer = {}
    for d in events["decisions"]:
        if d["action"] != "gather":
            continue
        zone = _gather_zone(fmap, tracks, d)
        if zone is None:
            continue
        candidates = [
            n for n in fmap["nodes"]
            if n["zone"] == zone and (d["resource_type"] is None or n["type"] == d["resource_type"])
        ]
        if len(candidates) != 1:
            continue
        nxt = _next_decision_tick(events, d["agent"], d["tick"])
        end = nxt if nxt is not None else d["tick"] + 10 ** 9
        if not _gather_accepted(tracks, d, end):
            continue
        idx = candidates[0]["index"]
        if idx not in first_gather or d["tick"] < first_gather[idx]:
            first_gather[idx] = d["tick"]
            first_gatherer[idx] = [d["agent"]]
        elif d["tick"] == first_gather[idx] and d["agent"] not in first_gatherer[idx]:
            first_gatherer[idx].append(d["agent"])
    per_node = {}
    latencies = []
    listed = []
    for node in fmap["nodes"]:
        seen = first_seen.get(node["index"])
        gathered = first_gather.get(node["index"])
        lat = gathered - seen if seen is not None and gathered is not None else None
        if lat is not None:
            latencies.append(lat)
            listed.append({
                "node": node["index"], "zone": node["zone"], "type": node["type"],
                "tick": seen, "span": [seen, gathered], "latency": lat,
                "agents": sorted(first_gatherer[node["index"]]),
            })
        per_node[str(node["index"])] = {
            "zone": node["zone"], "type": node["type"],
            "first_seen": seen, "first_gather": gathered, "latency": lat,
        }
    out = {
        "median_latency": statistics.median(latencies) if latencies else None,
        "n_gathered": len(latencies),
        "n_seen_never_gathered": sum(
            1 for n in fmap["nodes"]
            if n["index"] in first_seen and n["index"] not in first_gather
        ),
        "per_node": per_node,
    }
    if items:
        # One per gathered node: first in view to first gather, and who
        # gathered it first.
        out["items"] = listed
    return out


def message_counts(events: dict, tracks: dict | None = None) -> dict:
    """Sends per scientist and in total, by kind and by receipt status, from
    the receipts; cross-checked with the metrics log's charged count."""
    total = len(events["sends"])
    by_kind: Counter = Counter()
    by_status: Counter = Counter()
    per_agent: dict = {}
    charged = 0
    cost = 0
    for s in events["sends"]:
        receipt = s["receipt"]
        kind = message_kind(receipt.get("kind"))
        status = receipt.get("status") or "unknown"
        by_kind[kind] += 1
        by_status[status] += 1
        pa = per_agent.setdefault(str(s["agent"]), {
            "sent": 0, "charged": 0, "cost": 0,
            "by_kind": Counter(), "by_status": Counter(),
        })
        pa["sent"] += 1
        pa["by_kind"][kind] += 1
        pa["by_status"][status] += 1
        c = int(receipt.get("cost") or 0)
        pa["cost"] += c
        cost += c
        if status in CHARGED_STATUSES:
            pa["charged"] += 1
            charged += 1
    for pa in per_agent.values():
        pa["by_kind"] = dict(pa["by_kind"])
        pa["by_status"] = dict(pa["by_status"])
    metrics_charged = None
    crosscheck = None
    if tracks:
        metrics_charged = sum(r["sent"] for rows in tracks.values() for r in rows)
        if total:
            crosscheck = metrics_charged == charged
    return {
        "attempted": total,
        "charged": charged,
        "cost": cost,
        "by_kind": dict(by_kind),
        "by_status": dict(by_status),
        "per_agent": per_agent,
        "metrics_charged": metrics_charged,
        "crosscheck_ok": crosscheck,
    }


def bandwidth_utilization(fmap: dict, tracks: dict) -> dict:
    """Units charged over units available (max plus the refills over the
    episode), and the share of ticks at zero budget, per scientist and team.

    The metrics log carries bandwidth_used = max - remaining after the tick.
    Each tick the sim refills (on ticks divisible by refill_every_ticks, capped
    at max) and then charges, so the units charged on a tick are
    min(max, remaining_before + refill) - remaining_after, with the budget
    full before the first record.
    """
    bw = fmap["bandwidth"]
    cap, per, every = bw["max"], bw["refill_per_tick"], bw["refill_every_ticks"]
    per_agent = {}
    team_charged = team_available = team_zero = team_ticks = 0
    for agent in sorted(tracks):
        rows = tracks[agent]
        remaining = cap
        charged = 0
        refills = 0
        zero = 0
        for row in rows:
            refill = per if row["tick"] % every == 0 else 0
            refills += refill
            after = cap - row["used"]
            charged += max(0, min(cap, remaining + refill) - after)
            remaining = after
            if after <= 0:
                zero += 1
        available = cap + refills
        per_agent[str(agent)] = {
            "charged": charged,
            "available": available,
            "utilization": charged / available if available else None,
            "zero_budget_share": zero / len(rows) if rows else None,
        }
        team_charged += charged
        team_available += available
        team_zero += zero
        team_ticks += len(rows)
    return {
        "charged": team_charged,
        "available": team_available,
        "utilization": team_charged / team_available if team_available else None,
        "zero_budget_share": team_zero / team_ticks if team_ticks else None,
        "per_agent": per_agent,
    }


def _message_index(events: dict) -> dict:
    """(from, tick, seq) -> {kind, zone, resource_type} from the sender's rows."""
    index = {}
    for s in events["sends"]:
        receipt = s["receipt"]
        args = s["args"]
        tick = receipt.get("tick", s["tick"])
        kind = message_kind(receipt.get("kind") or args.get("kind"))
        index[(s["agent"], tick, s["seq"])] = {
            "kind": kind,
            "zone": args.get("zone", args.get("zone_id")),
            "resource_type": wire_resource_type(args.get("resource_type")),
        }
    return index


def _rendered_messages(events: dict) -> list[dict]:
    """Each delivered sighting or claim at its first rendering to each
    recipient: {recipient, rendered_tick, kind, zone, resource_type}."""
    index = _message_index(events)
    seen = set()
    out = []
    for r in sorted(events["renders"], key=lambda r: (r["tick"], r["agent"])):
        for key in r["keys"]:
            ident = (key.get("from"), key.get("tick"), key.get("seq", 0))
            if (r["agent"],) + ident in seen:
                continue
            seen.add((r["agent"],) + ident)
            content = dict(index.get(ident) or {})
            for field in ("kind", "zone", "resource_type"):
                if key.get(field) is not None:
                    content[field] = key[field]
            kind = message_kind(content.get("kind"))
            zone = content.get("zone")
            if kind not in UPTAKE_KINDS or not isinstance(zone, int):
                continue
            out.append({
                "recipient": r["agent"], "rendered_tick": r["tick"],
                "kind": kind, "zone": zone,
                "resource_type": wire_resource_type(content.get("resource_type")),
                "key": list(ident),
            })
    return out


def _moves_in_window(events, agent, start, window):
    return [
        d for d in events["decisions"]
        if d["agent"] == agent and d["action"] == "move_to"
        and start <= d["tick"] <= start + window
    ]


def _taken_up(events, msg, zone, window) -> bool:
    moves = _moves_in_window(events, msg["recipient"], msg["rendered_tick"], window)
    if msg["kind"] == "sighting":
        return bool(moves) and moves[0]["target_zone"] == zone
    # A claim of (zone, type) is taken up when the recipient issues no move
    # toward that zone for that type in the window. A move whose type is
    # unknown counts as a move for the claimed type.
    for d in moves:
        if d["target_zone"] != zone:
            continue
        if msg["resource_type"] is None or d["gather_type"] in (None, msg["resource_type"]):
            return False
    return True


def message_uptake(fmap: dict, events: dict, window: int = UPTAKE_WINDOW_TICKS,
                   items: bool = False) -> dict:
    """Share of delivered sightings and claims that change the recipient's next
    move within window ticks of being rendered.

    A sighting of zone z is taken up when the recipient's first move in the
    window targets z. A claim of (z, type) is taken up when the recipient
    issues no move toward z for that type in the window.

    The placebo rate is the same indicator with message zones shuffled among
    the rendered messages of the same kind: the exact expectation over a
    reassignment in which each message takes the zone of another message of
    its kind, chosen uniformly. It is None for a kind with fewer than two
    messages.
    """
    msgs = _rendered_messages(events)
    out = {"window_ticks": window}
    listed = []
    for m in msgs if items else ():
        moves = _moves_in_window(events, m["recipient"], m["rendered_tick"], window)
        listed.append({
            "agent": m["recipient"], "msg": m["key"], "kind": m["kind"],
            "zone": m["zone"], "resource_type": m["resource_type"],
            "tick": m["rendered_tick"],
            "taken_up": _taken_up(events, m, m["zone"], window),
            "move_tick": moves[0]["tick"] if moves else None,
        })
    all_taken = all_n = 0
    placebo_sum = 0.0
    placebo_n = 0
    for kind in UPTAKE_KINDS:
        group = [m for m in msgs if m["kind"] == kind]
        taken = sum(1 for m in group if _taken_up(events, m, m["zone"], window))
        placebo = None
        if len(group) >= 2:
            vals = []
            for i, m in enumerate(group):
                others = [g["zone"] for j, g in enumerate(group) if j != i]
                vals.append(sum(_taken_up(events, m, z, window) for z in others) / len(others))
            placebo = sum(vals) / len(vals)
            placebo_sum += sum(vals)
            placebo_n += len(vals)
        out[kind] = {
            "rendered": len(group),
            "taken_up": taken,
            "uptake": taken / len(group) if group else None,
            "placebo_uptake": placebo,
        }
        all_taken += taken
        all_n += len(group)
    out["rendered"] = all_n
    out["uptake"] = all_taken / all_n if all_n else None
    out["placebo_uptake"] = placebo_sum / placebo_n if placebo_n else None
    if items:
        # One per rendered sighting or claim, at its first rendering to its
        # recipient: the message key (from, tick, seq), the flag and the
        # recipient's first move in the window.
        out["items"] = listed
    return out


def _signature(d):
    return (d["action"], d["target_zone"], d["resource_node"], d["resource_type"])


def wake_events(events: dict) -> dict:
    """Wakes by message per scientist, the waiting ticks they cut short, and the
    share followed by a changed command (the scientist's next dispatch differs
    from its last dispatch before the wake in action or target)."""
    per_agent = {}
    total = changed_total = decided_total = 0
    cut_total = 0
    for w in events["wakes"]:
        agent = w["agent"]
        before = [d for d in events["decisions"] if d["agent"] == agent and d["tick"] < w["tick"]]
        after = [d for d in events["decisions"] if d["agent"] == agent and d["tick"] >= w["tick"]]
        pa = per_agent.setdefault(str(agent), {"wakes": 0, "ticks_cut": 0,
                                               "followed_by_command": 0, "changed": 0})
        pa["wakes"] += 1
        total += 1
        cut = w["ticks_cut"] if isinstance(w["ticks_cut"], (int, float)) else 0
        pa["ticks_cut"] += cut
        cut_total += cut
        if after:
            pa["followed_by_command"] += 1
            decided_total += 1
            if not before or _signature(after[0]) != _signature(before[-1]):
                pa["changed"] += 1
                changed_total += 1
    for pa in per_agent.values():
        pa["changed_share"] = (
            pa["changed"] / pa["followed_by_command"] if pa["followed_by_command"] else None
        )
    return {
        "wakes": total,
        "ticks_cut": cut_total,
        "changed": changed_total,
        "changed_share": changed_total / decided_total if decided_total else None,
        "per_agent": per_agent,
    }


def duplicate_trips(fmap: dict, tracks: dict, events: dict, items: bool = False) -> dict:
    """Pairs of trips by different scientists to the same zone for the same
    type whose travel intervals overlap, over all trips to non-outpost zones.
    A trip whose type is not known pairs with nothing."""
    trips = _trips(fmap, tracks, events)
    pairs = 0
    in_pair = set()
    listed = []
    for i, j in itertools.combinations(range(len(trips)), 2):
        a, b = trips[i], trips[j]
        if a["agent"] == b["agent"] or a["zone"] != b["zone"]:
            continue
        if a["wanted"] in (None, "any") or a["wanted"] != b["wanted"]:
            continue
        if a["start"] <= b["end"] and b["start"] <= a["end"]:
            pairs += 1
            in_pair.update((i, j))
            first, second = sorted((a, b), key=lambda t: (t["start"], t["agent"]))
            overlap = [max(a["start"], b["start"]), min(a["end"], b["end"])]
            listed.append({
                "zone": a["zone"], "type": a["wanted"], "tick": overlap[0],
                "span": overlap,
                "agents": [first["agent"], second["agent"]],
                "trips": [[t["agent"], t["start"], t["end"]] for t in (first, second)],
            })
    out = {
        "trips": len(trips),
        "duplicate_pairs": pairs,
        "duplicate_rate": pairs / len(trips) if trips else None,
        "trips_in_a_pair": len(in_pair),
    }
    if items:
        # One per pair: the overlap of the two travel intervals.
        out["items"] = sorted(listed, key=lambda it: (it["tick"], it["agents"]))
    return out


def episode_fog_readout(fmap: dict, records=None, events: dict | None = None,
                        items: bool = False) -> dict:
    """Every per-episode readout. records is the decoded metrics log (or None),
    events is events_from_rows' result (or None). A readout whose inputs are
    missing is None. items adds the per-item lists."""
    tracks = agent_tracks(records) if records else {}
    if events is not None:
        _resolve_moves(fmap, tracks, events)
    have_events = events is not None
    power = (events.get("power") or []) if have_events else []
    out = {
        "perception_range": fmap["perception_range"],
        "map_extent": fmap["extent"],
        "fogged": is_fogged(fmap),
        "map_coverage": map_coverage(fmap, tracks, power=power) if tracks else None,
        "revisit_efficiency": revisit_efficiency(fmap, tracks) if tracks else None,
        "dry_arrivals": (
            dry_arrivals(fmap, tracks, events, items=items) if tracks and have_events else None
        ),
        "sighting_to_gather": (
            sighting_to_gather_latency(fmap, tracks, events, power=power, items=items)
            if tracks and have_events else None
        ),
        "messages": message_counts(events, tracks) if have_events else None,
        "bandwidth": bandwidth_utilization(fmap, tracks) if tracks else None,
        "uptake": message_uptake(fmap, events, items=items) if have_events else None,
        "wakes": wake_events(events) if have_events else None,
        "duplicate_trips": (
            duplicate_trips(fmap, tracks, events, items=items) if tracks and have_events else None
        ),
        # Power-down is modeled wherever the rows carry buffer_snapshot, so
        # a trace leaves nothing unmodeled (False). An action log without
        # snapshots carries no power status: None, as before UI-R.
        "power_down_unmodeled": (
            False if have_events and (power or events.get("power_down_rows") is not None)
            else None
        ),
    }
    return out


# --------------------------------------------------------------------------- #
# Oracle gap and D8-v3 tolerance (from summary.jsonl)
# --------------------------------------------------------------------------- #
def bootstrap_mean_ci(values, resamples=BOOTSTRAP_RESAMPLES, seed=BOOTSTRAP_SEED,
                      alpha=BOOTSTRAP_ALPHA):
    """Mean and percentile bootstrap interval over the values."""
    values = list(values)
    if not values:
        return None, None, None
    mean = sum(values) / len(values)
    if len(values) == 1:
        return mean, None, None
    rng = random.Random(seed)
    n = len(values)
    means = sorted(
        sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples)
    )

    def q(p):
        return means[min(len(means) - 1, max(0, round(p * (len(means) - 1))))]

    return mean, q(alpha / 2), q(1 - alpha / 2)


def d8v3_tolerance(points) -> dict:
    """The D8-v3 walk (docs/experiments/scripted_tolerance_reference.md, the
    rule's points 1 to 5) over (requested_k, command_gap, median_survival)
    points: requested gap 1 is struck; the crossing is the last point at or
    above 0.9, after the curve reached 0.9, followed by the first point below
    it; the tolerance is the linear interpolation in command gap at 0.9. No
    tolerance when the curve never reaches 0.9, never falls below it, returns
    to 0.9 after the crossing, or has two or more consecutive points under
    0.9 below the crossing."""
    pts = sorted((p for p in points if p[0] != D8_STRUCK_K), key=lambda p: p[0])
    if not pts:
        return {"tolerance": None, "reason": "no points"}
    first = next((i for i, p in enumerate(pts) if p[2] >= D8_THRESHOLD), None)
    if first is None:
        return {"tolerance": None, "reason": "never reaches 0.9"}
    hi = next((i for i in range(first, len(pts)) if pts[i][2] < D8_THRESHOLD), None)
    if hi is None:
        return {"tolerance": None, "reason": "above grid"}
    lo = hi - 1
    if any(p[2] >= D8_THRESHOLD for p in pts[hi + 1:]):
        return {"tolerance": None, "reason": "returns above 0.9 after the crossing"}
    if first >= D8_SUBTHRESHOLD_REGION_POINTS:
        return {"tolerance": None, "reason": "sub-threshold region below the crossing"}
    (k_lo, g_lo, m_lo), (k_hi, g_hi, m_hi) = pts[lo], pts[hi]
    tol = g_lo + (D8_THRESHOLD - m_lo) * (g_hi - g_lo) / (m_hi - m_lo)
    return {"tolerance": tol, "reason": None, "bracket_lo_k": k_lo, "bracket_hi_k": k_hi}


def _arm_k(arm):
    """(scope, K) from a scripted cadence arm: k16 -> (global, 16),
    per_agent_k32 -> (per_agent, 32). None for other arms."""
    if not isinstance(arm, str):
        return None
    if arm.startswith("per_agent_k") and arm[len("per_agent_k"):].isdigit():
        return "per_agent", int(arm[len("per_agent_k"):])
    if arm.startswith("k") and arm[1:].isdigit():
        return "global", int(arm[1:])
    return None


def load_summary(run_dir: Path) -> list[dict]:
    path = Path(run_dir) / "summary.jsonl"
    rows = []
    if not path.is_file():
        return rows
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows


def latest_rows(rows) -> list[dict]:
    """Latest attempt per (condition_id, seed), infrastructure failures out."""
    best = {}
    for row in rows:
        key = (row.get("condition_id"), row.get("seed"))
        if key[0] is None or key[1] is None:
            continue
        if key not in best or (row.get("attempt") or 0) >= (best[key].get("attempt") or 0):
            best[key] = row
    return [
        r for r in best.values()
        if r.get("termination_class") != "infrastructure_failure"
        and isinstance(r.get("survival_fraction"), (int, float))
    ]


def oracle_gaps(rows, fogged_by_config: dict) -> list[dict]:
    """Seed-paired oracle minus twin survival fraction, per controller and
    cadence arm, for every fogged level with exactly one full-vision level of
    the same controller and arm in the rows; plus each pair's D8-v3 tolerance
    shift (oracle minus twin) over the scripted K grid of that gate scope."""
    rows = latest_rows(rows)
    cells = defaultdict(dict)  # (controller, level, arm) -> seed -> row
    level_config = {}
    for r in rows:
        cells[(r.get("controller"), r.get("level"), r.get("cadence_arm"))][r["seed"]] = r
        level_config[(r.get("controller"), r.get("level"))] = r.get("config")

    def curve(controller, level, scope):
        pts = []
        for (c, lv, arm), seeds in cells.items():
            if c != controller or lv != level:
                continue
            parsed = _arm_k(arm)
            if parsed is None or parsed[0] != scope:
                continue
            surv = [s["survival_fraction"] for s in seeds.values()]
            gaps = [s.get("realized_mean_gap") for s in seeds.values()
                    if isinstance(s.get("realized_mean_gap"), (int, float))]
            gap = statistics.median(gaps) if gaps else float(parsed[1])
            pts.append((parsed[1], gap, statistics.median(surv)))
        return pts

    out = []
    for (controller, level, arm), twin in sorted(cells.items(), key=lambda kv: tuple(map(str, kv[0]))):
        if fogged_by_config.get(level_config.get((controller, level))) is not True:
            continue
        oracles = [
            (lv, seeds) for (c, lv, a), seeds in cells.items()
            if c == controller and a == arm
            and fogged_by_config.get(level_config.get((c, lv))) is False
        ]
        if len(oracles) != 1:
            continue
        oracle_level, oracle = oracles[0]
        seeds = sorted(set(oracle) & set(twin))
        diffs = [oracle[s]["survival_fraction"] - twin[s]["survival_fraction"] for s in seeds]
        mean, lo, hi = bootstrap_mean_ci(diffs)
        entry = {
            "controller": controller, "arm": arm,
            "oracle_level": oracle_level, "twin_level": level,
            "n_pairs": len(seeds), "gap_mean": mean, "gap_ci": [lo, hi],
            "tolerance_shift": None,
        }
        parsed = _arm_k(arm)
        if parsed is not None:
            t_or = d8v3_tolerance(curve(controller, oracle_level, parsed[0]))
            t_tw = d8v3_tolerance(curve(controller, level, parsed[0]))
            entry["oracle_tolerance"] = t_or
            entry["twin_tolerance"] = t_tw
            if t_or["tolerance"] is not None and t_tw["tolerance"] is not None:
                entry["tolerance_shift"] = t_or["tolerance"] - t_tw["tolerance"]
        out.append(entry)
    return out


# --------------------------------------------------------------------------- #
# Run directory
# --------------------------------------------------------------------------- #
def _slug_seed_attempt(stem):
    try:
        seed = int(stem.rsplit("_s", 1)[1].split("_a")[0])
        attempt = int(stem.rsplit("_a", 1)[1])
    except (IndexError, ValueError):
        return None
    return seed, attempt


def _strip(name):
    for suffix in (".jsonl.gz", ".jsonl", ".bin"):
        if name.endswith(suffix):
            return name[: -len(suffix)]
    return name


def episode_files(condition_dir: Path) -> dict[int, dict]:
    """seed -> {slug, trace, metrics, action_log} for the latest attempt,
    over traces/ and metrics/."""
    best: dict[int, tuple[int, str]] = {}
    for sub, pattern in (("traces", "*.jsonl*"), ("metrics", "*.bin")):
        d = condition_dir / sub
        if not d.is_dir():
            continue
        for path in d.glob(pattern):
            slug = _strip(path.name)
            parsed = _slug_seed_attempt(slug)
            if parsed is None:
                continue
            seed, attempt = parsed
            if seed not in best or attempt > best[seed][0]:
                best[seed] = (attempt, slug)
    out = {}
    for seed, (_, slug) in best.items():
        trace = resolve_trace(condition_dir / "traces" / f"{slug}.jsonl")
        metrics = condition_dir / "metrics" / f"{slug}.bin"
        action = condition_dir / "actions" / f"{slug}.jsonl"
        out[seed] = {
            "slug": slug,
            "trace": trace if trace.is_file() else None,
            "metrics": metrics if metrics.is_file() else None,
            "action_log": action if action.is_file() else None,
        }
    return out


def _read_jsonl(path) -> list[dict]:
    rows = []
    with open_text(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                rows.append(row)
    return rows


def _condition_config(run_dir: Path, cond: str, summary_rows, files) -> tuple:
    """(config name, header perception_range) for a condition."""
    name = next(
        (r.get("config") for r in summary_rows if r.get("condition_id") == cond and r.get("config")),
        None,
    )
    header_r = None
    for info in files.values():
        if info["trace"] is None:
            continue
        with open_text(info["trace"]) as handle:
            for i, line in enumerate(handle):
                if i > 50:
                    break
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(row, dict):
                    continue
                if row.get("record_type") == "episode_header":
                    if isinstance(row.get("perception_range"), (int, float)):
                        header_r = float(row["perception_range"])
                    name = name or row.get("config")
                elif name is None and row.get("config"):
                    name = row.get("config")
        break
    return name, header_r


def _median(values):
    vals = [v for v in values if isinstance(v, (int, float))]
    return statistics.median(vals) if vals else None


def _get(d, *path):
    for key in path:
        if not isinstance(d, dict):
            return None
        d = d.get(key)
    return d


AGGREGATE_FIELDS = {
    "coverage_1000": ("map_coverage", "team", "1000"),
    "coverage_2000": ("map_coverage", "team", "2000"),
    "coverage_4000": ("map_coverage", "team", "4000"),
    "coverage_end": ("map_coverage", "team", "end"),
    "discovery_tick": ("map_coverage", "discovery_tick"),
    "revisit_efficiency": ("revisit_efficiency", "efficiency"),
    "dry_fraction": ("dry_arrivals", "dry_fraction"),
    "sighting_to_gather": ("sighting_to_gather", "median_latency"),
    "messages": ("messages", "attempted"),
    "bandwidth_utilization": ("bandwidth", "utilization"),
    "zero_budget_share": ("bandwidth", "zero_budget_share"),
    "uptake": ("uptake", "uptake"),
    "placebo_uptake": ("uptake", "placebo_uptake"),
    "wakes": ("wakes", "wakes"),
    "duplicate_rate": ("duplicate_trips", "duplicate_rate"),
}


def aggregate(episodes: list[dict]) -> dict:
    out = {"n": len(episodes)}
    for name, path in AGGREGATE_FIELDS.items():
        out[name] = _median([_get(e, *path) for e in episodes])
    return out


def fog_report(run_dir, conditions=None, episodes_dir=None) -> dict | None:
    """Fog readouts for every fogged condition in a run directory, or None
    when no condition is fogged (a full-vision run directory)."""
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        return None
    summary = load_summary(run_dir)
    candidates = [
        c.name for c in sorted(run_dir.iterdir())
        if c.is_dir() and ((c / "traces").is_dir() or (c / "metrics").is_dir())
    ]
    if conditions:
        candidates = [c for c in candidates if c in set(conditions)]
    fogged_by_config: dict = {}
    per_condition = {}
    for cond in candidates:
        cdir = run_dir / cond
        files = episode_files(cdir)
        try:
            name, header_r = _condition_config(run_dir, cond, summary, files)
            config = load_config(name, episodes_dir)
            fmap = fog_map(config, header_r) if config is not None else None
        except (OSError, ValueError, KeyError, TypeError, tomllib.TOMLDecodeError):
            # A config the readouts cannot read is not a fogged condition.
            continue
        if fmap is None:
            continue
        fogged_by_config[name] = is_fogged(fmap)
        if not is_fogged(fmap):
            continue
        episodes = []
        excluded = 0
        for seed, info in sorted(files.items()):
            events = None
            if info["trace"] is not None:
                rows = _read_jsonl(info["trace"])
                if not any(r.get("terminal") for r in rows):
                    excluded += 1
                    continue
                events = events_from_rows(rows, source="trace")
            elif info["action_log"] is not None:
                events = events_from_rows(_read_jsonl(info["action_log"]), source="action_log")
            records = read_metrics(info["metrics"])
            if records is None and events is None:
                excluded += 1
                continue
            episodes.append({"seed": seed, **episode_fog_readout(fmap, records, events)})
        per_condition[cond] = {
            "config": name,
            "perception_range": fmap["perception_range"],
            "map_extent": fmap["extent"],
            "aggregate": aggregate(episodes),
            "n_excluded": excluded,
            "episodes": episodes,
        }
    if not per_condition:
        return None
    # Full-vision levels named only in the summary (no local files) still
    # serve as oracles.
    for row in summary:
        name = row.get("config")
        if name and name not in fogged_by_config:
            try:
                config = load_config(name, episodes_dir)
                if config is not None:
                    fogged_by_config[name] = is_fogged(fog_map(config))
            except (OSError, ValueError, KeyError, TypeError, tomllib.TOMLDecodeError):
                continue
    return {
        "conditions": per_condition,
        "oracle_gaps": oracle_gaps(summary, fogged_by_config),
    }


def render_fog_markdown(report: dict) -> str:
    def fmt(v, spec=".3f"):
        return format(v, spec) if isinstance(v, (int, float)) and not isinstance(v, bool) else "-"

    lines = [
        "## Fog readouts",
        "",
        "Fogged conditions only (perception range below the map extent); "
        "medians over episodes. Definitions: docs/reboot/p1_design.md section 6.",
        "",
        "| condition | R | n | cov@1000 | cov@4000 | cov end | discovery | "
        "revisit_eff | dry | sight_to_gather | msgs | bw_util | uptake | placebo | "
        "wakes | dup_rate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cond, data in report["conditions"].items():
        a = data["aggregate"]
        lines.append(
            f"| {cond} | {fmt(data['perception_range'], '.0f')} | {a['n']} | "
            f"{fmt(a['coverage_1000'])} | {fmt(a['coverage_4000'])} | "
            f"{fmt(a['coverage_end'])} | {fmt(a['discovery_tick'], '.0f')} | "
            f"{fmt(a['revisit_efficiency'])} | {fmt(a['dry_fraction'])} | "
            f"{fmt(a['sighting_to_gather'], '.0f')} | {fmt(a['messages'], '.0f')} | "
            f"{fmt(a['bandwidth_utilization'])} | {fmt(a['uptake'])} | "
            f"{fmt(a['placebo_uptake'])} | {fmt(a['wakes'], '.0f')} | "
            f"{fmt(a['duplicate_rate'])} |"
        )
    gaps = report.get("oracle_gaps") or []
    if gaps:
        lines += [
            "",
            "| controller | arm | oracle | twin | pairs | oracle gap | 95% CI | "
            "tolerance shift |",
            "|---|---|---|---|---:|---:|---|---:|",
        ]
        for g in gaps:
            lo, hi = g["gap_ci"]
            ci = f"[{fmt(lo)}, {fmt(hi)}]" if lo is not None else "-"
            lines.append(
                f"| {g['controller']} | {g['arm']} | {g['oracle_level']} | "
                f"{g['twin_level']} | {g['n_pairs']} | {fmt(g['gap_mean'])} | {ci} | "
                f"{fmt(g['tolerance_shift'], '.1f')} |"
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
    report = fog_report(args.run_dir, conditions, args.episodes_dir)
    if report is None:
        print("no fogged condition in", args.run_dir)
        return 0
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_fog_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

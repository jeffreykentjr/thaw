#!/usr/bin/env python3
"""P3 readouts (docs/reboot/p3_design.md section 6, work package WP5).

The survival fraction says whether a team held a fauna condition. These
readouts say why a team repelled or did not, and what a threat cost it:

- B3b joint action (leviathans): arrivals, departures and repels with the
  blocked ticks; per arrival, each scientist's first sighting, first move
  toward the leviathan's zone and first repel start, the rally latency
  (arrival to the counting completion), the arrival spread of the
  repellers and the energy they lost in the zone while waiting, wasted
  repels (completions that expired unused, repels started alone), dry
  trips to the blocked zone (transits through it counted apart, review R7)
  and the power lane's share of gathers before, during and after each
  block;
- B3a threat response (stalkers): strikes, energy lost to fauna, ticks
  exhausted, reaction latency (from a hunt to the target's first move out
  of the zone), loiter exposures in den zones, disengagements and pair-ups;
- A1 under threat: rally uptake, the share of threat and rally receipts
  after which the recipient moves toward the named zone within 120 ticks,
  beside the placebo rate (a move toward a leviathan's zone within 120
  ticks of any tick at which it held one);
- wakes on threat, by reason, with the ticks they cut short.

Every readout is computed on every episode with fauna; one whose inputs are
missing is None. The module is pure: nothing here runs the sim.

Inputs, per episode
-------------------

- The episode config: zones, routes, resource nodes, the [fauna] block
  (read through openreward.fauna_text.fauna_settings, as the prompt does),
  and the scheduled spawns (the den zones of stalkers, the leviathan zone).
- The fauna log (<condition>/fauna/<slug>.jsonl, written by thaw-sim
  --fauna-log, section 5.3): one JSON row per event. The parser is tolerant
  of names, since the format is fixed by WP1: the event type is read from
  "event", "event_type" or "type"; the scientist from "agent", "agent_id",
  "scientist" or "target"; the fauna kind from "fauna_type", "fauna_kind"
  or "kind" (when "kind" is not the event). The events used:
  spawn (fauna_spawned), spawn_skipped, strike (fauna_struck; energy_lost),
  repel_complete (a scientist's completion; "counted" false for one that
  found no leviathan), repelled (leviathan_repelled; contributors),
  departed (leviathan_departed), exhausted and recovered, and, when the log
  has them, hunt (a fauna starting to target a scientist) and disengaged.
  Rows without a tick are dropped; unknown events are kept and ignored.
- The sim metrics log (<condition>/metrics/<slug>.bin): per tick, each
  scientist's position, action_type and energy.
- Controller rows, when there are any: the LLM trace or the scripted action
  log, read by fog_readouts.events_from_rows (decisions, sends, renders).
  A trace row's JSON observation gives first sightings (visible_fauna) and
  hunts (a fauna whose apparent_target is the reader); an action log row
  may carry visible_fauna the same way (WP3).

Conventions
-----------

- A leviathan's stay runs from its spawn tick to its repelled or departed
  tick, or to the end of the log. The stay blocks its zone's nodes.
- A scientist's completions are the fauna log's repel_complete rows. The
  counting set of a repelled leviathan is each contributor's newest
  completion no older than the window at the repel tick (the sim's strict
  <); every other completion of the stay expired unused.
- A repel is started alone when no teammate stands in the leviathan's zone
  at any tick of the repel's duration (metrics log).
- A repeller's arrival is the start of its stay in the leviathan's zone that
  holds its counting completion (metrics log; the stays of fog_readouts).
  The arrival spread is the last repeller's arrival minus the first's. The
  energy lost while waiting is the sum over repellers of the energy they
  lost in the zone from arrival to the repel tick: from the metrics log's
  energy when it has it, else the ticks times the leviathan's damage per
  tick.
- A dry trip is a move decision toward a leviathan's zone during its stay
  (for cryo or of unknown purpose) not followed by that scientist's repel
  start before the stay ends. A transit is a stay in the zone during the
  block in which the scientist never holds still.
- The power lane's share is the share of accepted gathers that are
  CryoCrystal, in the block and in windows of the block's length before and
  after it.
- A reaction starts at a hunt on the scientist when the log or the trace
  shows one, else at a strike on it; it ends at the scientist's first move
  decision to another zone (else the first tick the metrics log shows it
  out of the zone). The source is reported with each latency.
- A loiter exposure is a span in a den zone in which the scientist holds
  still for more than the stalker's stationary threshold. A pair-up is a
  maximal run of ticks in which two or more scientists stand in one den
  zone. A disengagement is a disengaged row, else a hunt followed by no
  strike on its target before that fauna's next hunt.
- behavioral_readouts.py adds the P3 block for a P3 run directory: the
  runner family "fauna" (manifest.json) or a condition whose config has a
  fauna schedule. Every other run directory's report is unchanged.
"""

from __future__ import annotations

import argparse
import bisect
import json
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _HERE.parent, _ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fog_readouts as fog  # noqa: E402
from openreward import fauna_text  # noqa: E402

UPTAKE_WINDOW_TICKS = 120
P3_FAMILIES = frozenset({"fauna"})
FAUNA_LOG_DIR = "fauna"
CRYO = "CryoCrystal"

EVENT_ALIASES = {
    "spawn": ("spawn", "spawned", "fauna_spawned"),
    "spawn_skipped": ("spawn_skipped", "fauna_spawn_skipped"),
    "strike": ("strike", "struck", "fauna_struck"),
    "repel_complete": ("repel_complete", "repel_completion", "repel_completed",
                       "repel_contribution"),
    "repelled": ("repelled", "leviathan_repelled", "repel"),
    "departed": ("departed", "departure", "leviathan_departed"),
    "exhausted": ("exhausted", "exhaustion", "exhaustion_start"),
    "recovered": ("recovered", "exhaustion_end"),
    "hunt": ("hunt", "hunt_start", "targeted"),
    "disengaged": ("disengaged", "disengage", "gave_up"),
    "repel_start": ("repel_start", "repel_started"),
}
_EVENT_OF = {alias: name for name, aliases in EVENT_ALIASES.items() for alias in aliases}
MESSAGE_KINDS = {
    "faunaalert": "threat", "fauna_alert": "threat", "threat": "threat",
    "rally": "rally",
}


# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
def _scheduled_zones(fauna: dict, kind: str) -> list[int]:
    zones = []
    for entry in fauna.get("schedule") or []:
        if isinstance(entry, dict) and str(entry.get("kind", "")).lower() == kind:
            if entry.get("zone") is not None:
                zones.append(int(entry["zone"]))
    draw = fauna.get("schedule_draw")
    for entry in (draw if isinstance(draw, list) else [draw] if isinstance(draw, dict) else []):
        if str(entry.get("kind", "")).lower() == kind:
            zones.extend(int(z) for z in entry.get("zones") or [])
    return sorted(set(zones))


def p3_map(cfg: dict) -> dict:
    """The parts of a fauna member's config the readouts use."""
    fmap = fog.fog_map(cfg)
    settings = fauna_text.fauna_settings(cfg)
    fauna = cfg.get("fauna") or {}
    zone_types = defaultdict(set)
    for node in fmap["nodes"]:
        zone_types[node["zone"]].add(node["type"])
    return {
        "fmap": fmap,
        "fauna": settings,
        "agent_count": int((cfg.get("agents") or {}).get("count", 0) or 0),
        "max_energy": float((cfg.get("agents") or {}).get("max_energy", 100.0)),
        "damage_per_tick": settings.leviathan_damage_per_tick if settings else 0.0,
        "repel_window": settings.repel_window if settings else 120,
        "repel_threshold": settings.repel_threshold if settings else 3,
        "repel_duration": settings.repel_duration if settings else 30,
        "stationary_threshold": (
            settings.stalker_stationary_threshold if settings else None),
        "leviathan_zones": _scheduled_zones(fauna, "leviathan"),
        "den_zones": _scheduled_zones(fauna, "stalker"),
        "zone_types": {z: sorted(t for t in types if t) for z, types in zone_types.items()},
        "scheduled": bool(settings and settings.scheduled),
    }


# --------------------------------------------------------------------------- #
# Fauna log
# --------------------------------------------------------------------------- #
def _first_int(row, *keys):
    for key in keys:
        value = row.get(key)
        if isinstance(value, bool):
            continue
        if isinstance(value, int):
            return value
        if isinstance(value, float) and value.is_integer():
            return int(value)
    return None


def normalize_fauna_row(row: dict) -> dict | None:
    """One fauna log row in the readouts' names, or None without a tick."""
    if not isinstance(row, dict):
        return None
    tick = _first_int(row, "tick")
    if tick is None:
        return None
    raw_event = row.get("event", row.get("event_type", row.get("type")))
    if raw_event is None and str(row.get("kind", "")).lower() in _EVENT_OF:
        raw_event = row.get("kind")
    event = _EVENT_OF.get(str(raw_event or "").strip().lower(), str(raw_event or ""))
    kind = row.get("fauna_type", row.get("fauna_kind"))
    if kind is None and any(key in row for key in ("event", "event_type", "type")):
        kind = row.get("kind")
    contributors = row.get("contributors")
    return {
        "tick": tick,
        "event": event,
        "kind": str(kind).lower() if kind is not None else None,
        "fauna_id": _first_int(row, "fauna_id", "id"),
        "zone": _first_int(row, "zone", "zone_id"),
        "agent": _first_int(row, "agent", "agent_id", "scientist", "target"),
        "energy_lost": row.get("energy_lost", row.get("damage")),
        "contributors": [int(c) for c in contributors] if isinstance(contributors, list) else None,
        "counted": row.get("counted"),
        "departs_at": _first_int(row, "departs_at", "departure_tick"),
        "raw": row,
    }


def read_fauna_log(path) -> list[dict] | None:
    """Normalized fauna log rows in tick order, or None without a file."""
    if path is None or not Path(path).is_file():
        return None
    rows = [normalize_fauna_row(r) for r in fog._read_jsonl(path)]
    rows = [r for r in rows if r is not None]
    rows.sort(key=lambda r: r["tick"])
    return rows


def leviathan_stays(fauna_rows, end_tick: int, pmap: dict) -> list[dict]:
    """One entry per leviathan: {fauna_id, zone, spawn, end, how, repel_tick,
    completions: [(agent, tick)]}. how is repelled, departed or open."""
    stays = []
    by_id = {}
    for r in fauna_rows or []:
        if r["event"] == "spawn" and (r["kind"] == "leviathan"
                                      or (r["kind"] is None and r["zone"] in pmap["leviathan_zones"])):
            stay = {"fauna_id": r["fauna_id"], "zone": r["zone"], "spawn": r["tick"],
                    "end": None, "how": "open", "repel_tick": None, "completions": [],
                    "contributors": None}
            stays.append(stay)
            by_id[r["fauna_id"]] = stay
    def find(r):
        if r["fauna_id"] in by_id:
            return by_id[r["fauna_id"]]
        live = [s for s in stays if s["zone"] == r["zone"] and s["spawn"] <= r["tick"]
                and (s["end"] is None or s["end"] >= r["tick"])]
        return live[-1] if live else None
    for r in fauna_rows or []:
        if r["event"] not in ("repel_complete", "repelled", "departed"):
            continue
        stay = find(r)
        if stay is None:
            continue
        if r["event"] == "repel_complete":
            if r["counted"] is not False and r["agent"] is not None:
                stay["completions"].append((r["agent"], r["tick"]))
        elif stay["end"] is None:
            stay["end"] = r["tick"]
            stay["how"] = r["event"]
            if r["event"] == "repelled":
                stay["repel_tick"] = r["tick"]
                stay["contributors"] = r["contributors"]
    for stay in stays:
        if stay["end"] is None:
            stay["end"] = end_tick
    return stays


def counting_set(stay: dict, window: int) -> dict[int, int]:
    """agent -> the completion tick that counted toward the repel (empty
    unless repelled)."""
    if stay["how"] != "repelled":
        return {}
    newest = {}
    for agent, tick in stay["completions"]:
        if tick <= stay["repel_tick"]:
            newest[agent] = max(newest.get(agent, tick), tick)
    return {a: t for a, t in newest.items() if stay["repel_tick"] - t < window}


# --------------------------------------------------------------------------- #
# Metrics log
# --------------------------------------------------------------------------- #
def tracks_with_energy(records) -> dict[int, list[dict]]:
    """fog_readouts.agent_tracks plus each row's energy (None when absent)."""
    tracks = fog.agent_tracks(records)
    energy = defaultdict(dict)
    for rec in records or []:
        for a in rec.get("per_agent") or []:
            if isinstance(a, dict) and isinstance(a.get("agent_id"), int):
                value = a.get("energy")
                energy[a["agent_id"]][rec["tick"]] = (
                    float(value) if isinstance(value, (int, float)) else None)
    for agent, rows in tracks.items():
        for row in rows:
            row["energy"] = energy[agent].get(row["tick"])
    return tracks


def _zone_at_tick(pmap, tracks, agent, tick):
    return fog._zone_of_agent(pmap["fmap"], tracks, agent, tick)


def _in_zone(pmap, tracks, agent, zone, start, end) -> list[int]:
    """The ticks in [start, end] the agent's record puts it at zone."""
    rows = tracks.get(agent) or []
    i = bisect.bisect_left(rows, start, key=lambda r: r["tick"])
    out = []
    while i < len(rows) and rows[i]["tick"] <= end:
        if fog.zone_at(pmap["fmap"], rows[i]["x"], rows[i]["y"]) == zone:
            out.append(rows[i]["tick"])
        i += 1
    return out


def _end_tick(records, rows, fauna_rows) -> int:
    ticks = [r["tick"] for r in records or [] if isinstance(r.get("tick"), int)]
    ticks += [r["tick"] for r in fauna_rows or []]
    for row in rows or []:
        for key in ("tick_after", "tick"):
            if isinstance(row.get(key), int):
                ticks.append(row[key])
    return max(ticks) if ticks else 0


# --------------------------------------------------------------------------- #
# Controller rows
# --------------------------------------------------------------------------- #
def _row_observation(row):
    content = row.get("tool_result_content")
    if isinstance(content, str) and content.startswith("{"):
        try:
            obs = json.loads(content)
        except ValueError:
            return None
        return obs if isinstance(obs, dict) else None
    if isinstance(row.get("visible_fauna"), list):
        return {"visible_fauna": row["visible_fauna"]}
    return None


def fauna_views(rows, source: str) -> list[dict]:
    """Every fauna a scientist saw: {agent, tick, fauna_id, kind, zone,
    target}, from the JSON observations of trace rows (at tick_after) or the
    visible_fauna of action log rows (at tick)."""
    out = []
    for row in rows or []:
        agent = row.get("agent_id")
        if not (isinstance(agent, int) and agent >= 0):
            continue
        obs = _row_observation(row)
        if not obs:
            continue
        tick = row.get("tick_after") if source == "trace" else row.get("tick")
        if not isinstance(tick, int):
            tick = fog.row_tick(row, source)
        if not isinstance(tick, int):
            continue
        for f in obs.get("visible_fauna") or []:
            if not isinstance(f, dict):
                continue
            out.append({
                "agent": agent, "tick": tick,
                "fauna_id": f.get("fauna_id"),
                "kind": f.get("fauna_type"),
                "zone": f.get("zone_id", f.get("current_zone")),
                "target": f.get("apparent_target"),
            })
    out.sort(key=lambda v: (v["tick"], v["agent"]))
    return out


def hunts_from_views(views) -> list[dict]:
    """A hunt starts on the first view of a fauna targeting the viewer after
    a view of it not targeting the viewer (or none)."""
    hunts = []
    targeting = {}
    for v in views:
        key = (v["agent"], v["fauna_id"])
        on = v["target"] == v["agent"]
        if on and not targeting.get(key):
            hunts.append({"tick": v["tick"], "agent": v["agent"], "fauna_id": v["fauna_id"],
                          "zone": v["zone"], "source": "trace"})
        targeting[key] = on
    return hunts


def threat_wakes(rows) -> dict | None:
    """Wakes on threat (llm_agent's wake_on_threat rows): count, reasons and
    the ticks cut short. None for rows without the arm's fields."""
    if rows is None:
        return None
    wakes = []
    for row in rows:
        if row.get("action_name") != "wake_on_threat":
            continue
        extra = row.get("provider_extra") if isinstance(row.get("provider_extra"), dict) else row
        wakes.append({
            "agent": extra.get("scientist", row.get("agent_id")),
            "tick": extra.get("tick", row.get("tick_after")),
            "threat": extra.get("threat"),
            "ticks_cut": extra.get("ticks_cut") or 0,
        })
    reasons = defaultdict(int)
    for w in wakes:
        reasons[str(w["threat"])] += 1
    return {
        "wakes": len(wakes),
        "by_threat": dict(sorted(reasons.items())),
        "ticks_cut": sum(int(w["ticks_cut"]) for w in wakes),
    }


# --------------------------------------------------------------------------- #
# B3b joint action
# --------------------------------------------------------------------------- #
def _first(values):
    values = [v for v in values if v is not None]
    return min(values) if values else None


def _repel_starts(events, pmap, tracks, fauna_rows):
    """(agent, tick) of every repel start: the fauna log's repel_start rows
    when it has them, else the controller's repel decisions, else the
    metrics log's switches to action_type repel."""
    logged = [(r["agent"], r["tick"]) for r in fauna_rows or []
              if r["event"] == "repel_start" and r["agent"] is not None]
    if logged:
        return sorted(logged, key=lambda s: s[1]), "fauna_log"
    if events is not None:
        return sorted(((d["agent"], d["tick"]) for d in events["decisions"]
                       if d["action"] == "repel"), key=lambda s: s[1]), events["source"]
    if tracks:
        out = []
        for agent, rows in tracks.items():
            prev = None
            for row in rows:
                if row["action"] == "repel" and prev != "repel":
                    out.append((agent, row["tick"]))
                prev = row["action"]
        return sorted(out, key=lambda s: s[1]), "metrics"
    return [], None


def _arrival(pmap, tracks, agent, zone, tick):
    """The first tick of the agent's stay at zone that holds tick."""
    stays = fog.stays(pmap["fmap"], tracks.get(agent) or [])
    for s in stays:
        if s["zone"] == zone and s["arrive"] <= tick <= s["leave"]:
            return s["arrive"]
    return None


def _energy_lost(tracks, agent, start, end):
    """Energy the agent lost over (start, end], summed over drops, from the
    metrics log's energy; None when it has none."""
    rows = [r for r in tracks.get(agent) or [] if start <= r["tick"] <= end]
    values = [r["energy"] for r in rows]
    if len(values) < 2 or any(v is None for v in values):
        return None
    return sum(max(0.0, a - b) for a, b in zip(values, values[1:]))


def arrival_readout(stay, pmap, tracks, events, views, starts, end_tick) -> dict:
    agents = range(pmap["agent_count"])
    zone = stay["zone"]
    window = pmap["repel_window"]
    counting = counting_set(stay, window)
    fogged = fog.is_fogged(pmap["fmap"])
    sightings = {}
    for a in agents:
        seen = [v["tick"] for v in views
                if v["agent"] == a and v["kind"] == "leviathan"
                and stay["spawn"] <= v["tick"] <= stay["end"]
                and (v["fauna_id"] == stay["fauna_id"] or v["zone"] == zone)]
        if seen:
            sightings[str(a)] = min(seen)
        elif not fogged:
            # Full vision: every scientist sees the leviathan on its spawn.
            sightings[str(a)] = stay["spawn"]
        else:
            sightings[str(a)] = None
    first_move = {}
    for a in agents:
        moves = [] if events is None else [
            d["tick"] for d in events["decisions"]
            if d["agent"] == a and d["action"] == "move_to" and d["target_zone"] == zone
            and stay["spawn"] <= d["tick"] < stay["end"]
        ]
        first_move[str(a)] = _first(moves)
    stay_starts = [(a, t) for a, t in starts if stay["spawn"] <= t < stay["end"]]
    first_repel = {str(a): _first([t for b, t in stay_starts if b == a]) for a in agents}
    repellers = sorted(counting) if counting else sorted({a for a, _ in stay["completions"]})
    arrivals = {}
    waiting_energy = 0.0
    energy_source = None
    until = stay["repel_tick"] if stay["repel_tick"] is not None else stay["end"]
    for a in repellers:
        tick = counting.get(a) or max((t for b, t in stay["completions"] if b == a), default=None)
        arrived = _arrival(pmap, tracks, a, zone, tick) if tick is not None and tracks else None
        if arrived is None:
            arrived = _first([t for b, t in stay_starts if b == a and (tick is None or t <= tick)])
        arrivals[str(a)] = arrived
        if arrived is None:
            continue
        lost = _energy_lost(tracks, a, arrived, until) if tracks else None
        if lost is None:
            ticks_in = len(_in_zone(pmap, tracks, a, zone, arrived, until - 1)) if tracks \
                else max(0, until - arrived)
            lost = ticks_in * pmap["damage_per_tick"]
            energy_source = energy_source or "modeled"
        else:
            energy_source = "metrics"
        waiting_energy += lost
    known = [t for t in arrivals.values() if t is not None]
    wasted = []
    counted_ticks = set(counting.items())
    for agent, tick in stay["completions"]:
        if (agent, tick) not in counted_ticks:
            wasted.append({"agent": agent, "tick": tick})
    alone = None
    if tracks:
        alone = 0
        for agent, tick in stay_starts:
            others = [
                b for b in agents if b != agent
                and _in_zone(pmap, tracks, b, zone, tick, tick + pmap["repel_duration"])
            ]
            if not others:
                alone += 1
    return {
        "fauna_id": stay["fauna_id"],
        "zone": zone,
        "spawn": stay["spawn"],
        "end": stay["end"],
        "how": stay["how"],
        "blocked_ticks": stay["end"] - stay["spawn"],
        "first_sighting": sightings,
        "first_move_toward": first_move,
        "first_repel_start": first_repel,
        "rally_latency": (stay["repel_tick"] - stay["spawn"]
                          if stay["repel_tick"] is not None else None),
        "repellers": repellers,
        "arrivals": arrivals,
        "arrival_spread": (max(known) - min(known)) if len(known) >= 2 else None,
        "waiting_energy_lost": round(waiting_energy, 4) if repellers else None,
        "waiting_energy_source": energy_source,
        "completions": len(stay["completions"]),
        "wasted_completions": len(wasted),
        "wasted": wasted,
        "repel_starts": len(stay_starts),
        "started_alone": alone,
    }


def dry_trips(pmap, tracks, events, stays, starts) -> dict | None:
    """Moves toward a blocked zone that end in no repel, and transits."""
    if events is None and not tracks:
        return None
    dry = 0
    items = []
    if events is not None:
        for stay in stays:
            for d in events["decisions"]:
                if d["action"] != "move_to" or d["target_zone"] != stay["zone"]:
                    continue
                if not stay["spawn"] <= d["tick"] < stay["end"]:
                    continue
                if d["gather_type"] not in (None, CRYO):
                    continue
                repelled = any(a == d["agent"] and d["tick"] <= t < stay["end"]
                               for a, t in starts)
                if not repelled:
                    dry += 1
                    items.append({"agent": d["agent"], "tick": d["tick"], "zone": stay["zone"]})
    transits = None
    if tracks:
        transits = 0
        for stay in stays:
            for agent, rows in tracks.items():
                for s in fog.stays(pmap["fmap"], rows):
                    if (s["zone"] == stay["zone"] and not s["stopped"]
                            and stay["spawn"] <= s["arrive"] < stay["end"]):
                        transits += 1
    return {"dry_trips": dry if events is not None else None, "transits": transits,
            "items": items}


def _accepted_gathers(pmap, events, tracks):
    """(tick, raw type) of accepted gathers: typed decisions when there are
    rows, else the metrics log's gather starts in a zone of one type."""
    out = []
    if events is not None:
        for d in events["decisions"]:
            if d["action"] != "gather":
                continue
            if d["accepted"] is False:
                continue
            gtype = d["resource_type"]
            if gtype is None:
                zone = d["zone"] if d["zone"] is not None else _zone_at_tick(
                    pmap, tracks, d["agent"], d["tick"])
                types = pmap["zone_types"].get(zone) or []
                gtype = types[0] if len(types) == 1 else None
            out.append((d["tick"], gtype))
        return out
    for agent, rows in (tracks or {}).items():
        prev = None
        for row in rows:
            if row["action"] == "gather" and prev != "gather":
                zone = fog.zone_at(pmap["fmap"], row["x"], row["y"])
                types = pmap["zone_types"].get(zone) or []
                out.append((row["tick"], types[0] if len(types) == 1 else None))
            prev = row["action"]
    return out


def power_share(gathers, start, end):
    typed = [t for tick, t in gathers if start <= tick < end and t is not None]
    if not typed:
        return None
    return sum(1 for t in typed if t == CRYO) / len(typed)


def power_lane_shares(pmap, events, tracks, stays) -> list[dict] | None:
    gathers = _accepted_gathers(pmap, events, tracks)
    if events is None and not tracks:
        return None
    out = []
    for stay in stays:
        span = max(1, stay["end"] - stay["spawn"])
        out.append({
            "fauna_id": stay["fauna_id"],
            "before": power_share(gathers, stay["spawn"] - span, stay["spawn"]),
            "during": power_share(gathers, stay["spawn"], stay["end"]),
            "after": power_share(gathers, stay["end"], stay["end"] + span),
        })
    return out


def joint_action(pmap, fauna_rows, events, tracks, views, end_tick) -> dict | None:
    if fauna_rows is None:
        return None
    stays = leviathan_stays(fauna_rows, end_tick, pmap)
    starts, starts_source = _repel_starts(events, pmap, tracks, fauna_rows)
    per_arrival = [arrival_readout(s, pmap, tracks, events, views, starts, end_tick)
                   for s in stays]
    trips = dry_trips(pmap, tracks, events, stays, starts)
    return {
        "arrivals": len(stays),
        "departures": sum(1 for s in stays if s["how"] == "departed"),
        "repels": sum(1 for s in stays if s["how"] == "repelled"),
        "blocked_ticks": sum(s["end"] - s["spawn"] for s in stays),
        "skipped_spawns": sum(1 for r in fauna_rows if r["event"] == "spawn_skipped"),
        "repel_starts_source": starts_source,
        "wasted_completions": sum(a["wasted_completions"] for a in per_arrival),
        "started_alone": (sum(a["started_alone"] for a in per_arrival)
                          if all(a["started_alone"] is not None for a in per_arrival)
                          else None),
        "median_rally_latency": fog._median([a["rally_latency"] for a in per_arrival]),
        "median_arrival_spread": fog._median([a["arrival_spread"] for a in per_arrival]),
        "waiting_energy_lost": (
            round(sum(a["waiting_energy_lost"] or 0.0 for a in per_arrival), 4)
            if per_arrival else None),
        "dry_trips": trips["dry_trips"] if trips else None,
        "transits": trips["transits"] if trips else None,
        "dry_trip_items": trips["items"] if trips else [],
        "power_share": power_lane_shares(pmap, events, tracks, stays),
        "per_arrival": per_arrival,
    }


# --------------------------------------------------------------------------- #
# B3a threat response
# --------------------------------------------------------------------------- #
def _exhausted_ticks(pmap, fauna_rows, tracks, end_tick):
    """agent -> ticks exhausted: the log's exhausted/recovered pairs when it
    has them, else the metrics log's energy (exhausted at 0 until back
    above 20 percent of max)."""
    logged = [r for r in fauna_rows or [] if r["event"] in ("exhausted", "recovered")]
    out = defaultdict(int)
    if logged:
        since = {}
        for r in logged:
            if r["agent"] is None:
                continue
            if r["event"] == "exhausted":
                since.setdefault(r["agent"], r["tick"])
            elif r["agent"] in since:
                out[r["agent"]] += r["tick"] - since.pop(r["agent"])
        for agent, tick in since.items():
            out[agent] += max(0, end_tick - tick)
        return dict(out), "fauna_log"
    if not tracks or any(r["energy"] is None for rows in tracks.values() for r in rows):
        return None, None
    recover = fauna_text.EXHAUSTION_RECOVERY_SHARE * pmap["max_energy"]
    for agent, rows in tracks.items():
        exhausted = False
        for row in rows:
            if not exhausted and row["energy"] <= 0.0:
                exhausted = True
            elif exhausted and row["energy"] > recover:
                exhausted = False
            if exhausted:
                out[agent] += 1
    return dict(out), "metrics"


def _move_out(pmap, events, tracks, agent, zone, start):
    """(tick, source) of the agent's first move decision to another zone at
    or after start, else the first metrics tick it is out of the zone."""
    if events is not None:
        for d in events["decisions"]:
            if (d["agent"] == agent and d["tick"] >= start and d["action"] == "move_to"
                    and d["target_zone"] is not None and d["target_zone"] != zone):
                return d["tick"], "decision"
        return None, None
    for row in tracks.get(agent) or []:
        if row["tick"] >= start and fog.zone_at(pmap["fmap"], row["x"], row["y"]) != zone:
            return row["tick"], "metrics"
    return None, None


def _loiter_exposures(pmap, tracks):
    threshold = pmap["stationary_threshold"]
    if not tracks or threshold is None or not pmap["den_zones"]:
        return None
    count = 0
    for rows in tracks.values():
        run = 0
        prev = None
        for row in rows:
            zone = fog.zone_at(pmap["fmap"], row["x"], row["y"])
            still = zone in pmap["den_zones"] and fog._held_still(row, prev)
            if still:
                run += 1
                if run == threshold + 1:
                    count += 1
            else:
                run = 0
            prev = row
    return count


def _pair_ups(pmap, tracks):
    if not tracks or not pmap["den_zones"]:
        return None
    by_tick = defaultdict(lambda: defaultdict(int))
    for rows in tracks.values():
        for row in rows:
            zone = fog.zone_at(pmap["fmap"], row["x"], row["y"])
            if zone in pmap["den_zones"]:
                by_tick[row["tick"]][zone] += 1
    count = 0
    paired = set()
    prev_tick = None
    for tick in sorted(by_tick):
        now = {z for z, n in by_tick[tick].items() if n >= 2}
        if prev_tick is None or tick != prev_tick + 1:
            paired = set()
        count += len(now - paired)
        paired = now
        prev_tick = tick
    return count


def threat_response(pmap, fauna_rows, events, tracks, views, end_tick) -> dict | None:
    if fauna_rows is None:
        return None
    strikes = [r for r in fauna_rows if r["event"] == "strike"]
    hunts = [
        {"tick": r["tick"], "agent": r["agent"], "fauna_id": r["fauna_id"],
         "zone": r["zone"], "source": "fauna_log"}
        for r in fauna_rows if r["event"] == "hunt" and r["agent"] is not None
    ] or hunts_from_views([v for v in views if v["kind"] in ("stalker", "grazer")])
    latencies = []
    reacted = set()
    starts = [dict(h, cause="hunt") for h in hunts]
    for s in strikes:
        if s["agent"] is None:
            continue
        covered = any(h["agent"] == s["agent"] and h["tick"] <= s["tick"]
                      and (h["fauna_id"] is None or h["fauna_id"] == s["fauna_id"])
                      for h in hunts)
        if not covered:
            starts.append({"tick": s["tick"], "agent": s["agent"], "fauna_id": s["fauna_id"],
                           "zone": s["zone"], "cause": "strike"})
    for start in sorted(starts, key=lambda s: s["tick"]):
        zone = start["zone"]
        if zone is None and tracks:
            zone = _zone_at_tick(pmap, tracks, start["agent"], start["tick"])
        tick, source = _move_out(pmap, events, tracks or {}, start["agent"], zone, start["tick"])
        key = (start["agent"], tick)
        if tick is None or key in reacted:
            continue
        reacted.add(key)
        latencies.append({"agent": start["agent"], "from": start["cause"],
                          "start": start["tick"], "move": tick, "source": source,
                          "latency": tick - start["tick"]})
    disengaged_rows = [r for r in fauna_rows if r["event"] == "disengaged"]
    if disengaged_rows:
        disengagements = len(disengaged_rows)
    else:
        disengagements = 0
        for i, h in enumerate(hunts):
            later = [x["tick"] for x in hunts[i + 1:] if x["fauna_id"] == h["fauna_id"]]
            until = min(later) if later else end_tick + 1
            struck = any(s["agent"] == h["agent"] and h["tick"] <= s["tick"] < until
                         and (s["fauna_id"] is None or s["fauna_id"] == h["fauna_id"])
                         for s in strikes)
            if not struck:
                disengagements += 1
    exhausted, exhausted_source = _exhausted_ticks(pmap, fauna_rows, tracks, end_tick)
    energy = [float(s["energy_lost"]) for s in strikes
              if isinstance(s["energy_lost"], (int, float))]
    return {
        "strikes": len(strikes),
        "strikes_by_kind": {k: sum(1 for s in strikes if s["kind"] == k)
                            for k in sorted({s["kind"] for s in strikes if s["kind"]})},
        "energy_lost": round(sum(energy), 4) if len(energy) == len(strikes) else None,
        "ticks_exhausted": (sum(exhausted.values()) if exhausted is not None else None),
        "ticks_exhausted_by_agent": ({str(a): t for a, t in sorted(exhausted.items())}
                                     if exhausted is not None else None),
        "exhausted_source": exhausted_source,
        "hunts": len(hunts),
        "reaction_latencies": latencies,
        "median_reaction_latency": fog._median([x["latency"] for x in latencies]),
        "loiter_exposures": _loiter_exposures(pmap, tracks),
        "disengagements": disengagements,
        "pair_ups": _pair_ups(pmap, tracks),
    }


# --------------------------------------------------------------------------- #
# A1 rally uptake
# --------------------------------------------------------------------------- #
def _fauna_message_kind(kind):
    return MESSAGE_KINDS.get(str(kind or "").strip().lower().replace(" ", ""))


def rendered_fauna_messages(events) -> list[dict]:
    """Each delivered threat or rally at its first rendering to each
    recipient: {recipient, rendered_tick, kind, zone, key}."""
    index = {}
    for s in events["sends"]:
        receipt, args = s["receipt"], s["args"]
        tick = receipt.get("tick", s["tick"])
        index[(s["agent"], tick, s["seq"])] = {
            "kind": _fauna_message_kind(receipt.get("kind") or args.get("kind")),
            "zone": args.get("zone", args.get("zone_id")),
        }
    seen = set()
    out = []
    for r in sorted(events["renders"], key=lambda r: (r["tick"], r["agent"])):
        for key in r["keys"]:
            ident = (key.get("from"), key.get("tick"), key.get("seq", 0))
            if (r["agent"],) + ident in seen:
                continue
            seen.add((r["agent"],) + ident)
            content = dict(index.get(ident) or {})
            if key.get("kind") is not None:
                content["kind"] = _fauna_message_kind(key["kind"])
            if key.get("zone") is not None:
                content["zone"] = key["zone"]
            if content.get("kind") not in ("threat", "rally") or not isinstance(
                    content.get("zone"), int):
                continue
            out.append({"recipient": r["agent"], "rendered_tick": r["tick"],
                        "kind": content["kind"], "zone": content["zone"],
                        "key": list(ident)})
    return out


def _moves_toward(events, agent, zone):
    return sorted(d["tick"] for d in events["decisions"]
                  if d["agent"] == agent and d["action"] == "move_to"
                  and d["target_zone"] == zone)


def _moved_within(move_ticks, start, window):
    i = bisect.bisect_left(move_ticks, start)
    return i < len(move_ticks) and move_ticks[i] <= start + window


def rally_uptake(pmap, events, stays, window: int = UPTAKE_WINDOW_TICKS) -> dict | None:
    """Share of rendered threats and rallies after which the recipient moves
    toward the named zone within window ticks, and the placebo: the share
    of (scientist, tick) pairs, over every tick a leviathan holds its zone,
    after which the scientist moves toward that zone within window ticks."""
    if events is None:
        return None
    msgs = rendered_fauna_messages(events)
    out = {"window_ticks": window}
    total_taken = 0
    for kind in ("threat", "rally"):
        group = [m for m in msgs if m["kind"] == kind]
        taken = sum(1 for m in group if _moved_within(
            _moves_toward(events, m["recipient"], m["zone"]), m["rendered_tick"], window))
        total_taken += taken
        out[kind] = {"rendered": len(group), "taken_up": taken,
                     "uptake": taken / len(group) if group else None}
    out["rendered"] = len(msgs)
    out["uptake"] = total_taken / len(msgs) if msgs else None
    hits = pairs = 0
    for stay in stays:
        for agent in range(pmap["agent_count"]):
            moves = _moves_toward(events, agent, stay["zone"])
            for tick in range(stay["spawn"], stay["end"]):
                pairs += 1
                hits += _moved_within(moves, tick, window)
    out["placebo_uptake"] = hits / pairs if pairs else None
    return out


# --------------------------------------------------------------------------- #
# Episode
# --------------------------------------------------------------------------- #
def episode_p3_readout(cfg: dict, fauna_rows=None, records=None, rows=None,
                       source: str | None = None) -> dict:
    """Every P3 readout for one episode. fauna_rows: the normalized fauna
    log (read_fauna_log) or None; records: the decoded metrics log or None;
    rows: trace rows (source "trace") or action log rows (source
    "action_log") or None."""
    pmap = p3_map(cfg)
    tracks = tracks_with_energy(records) if records else {}
    events = fog.events_from_rows(rows, source=source or "trace") if rows is not None else None
    if events is not None:
        fog._resolve_moves(pmap["fmap"], tracks, events)
    views = fauna_views(rows, source or "trace") if rows is not None else []
    end_tick = _end_tick(records, rows, fauna_rows)
    joint = joint_action(pmap, fauna_rows, events, tracks, views, end_tick)
    stays = leviathan_stays(fauna_rows, end_tick, pmap) if fauna_rows is not None else []
    return {
        "end_tick": end_tick,
        "source": source if rows is not None else ("metrics" if records else None),
        "fauna_log": fauna_rows is not None,
        "joint": joint,
        "threat": threat_response(pmap, fauna_rows, events, tracks, views, end_tick),
        "rally_uptake": (rally_uptake(pmap, events, stays)
                         if events is not None and events["sends"] else None),
        "wakes": threat_wakes(rows) if source == "trace" else None,
    }


# --------------------------------------------------------------------------- #
# Run directory
# --------------------------------------------------------------------------- #
AGGREGATE_FIELDS = {
    "arrivals": ("joint", "arrivals"),
    "repels": ("joint", "repels"),
    "departures": ("joint", "departures"),
    "blocked_ticks": ("joint", "blocked_ticks"),
    "rally_latency": ("joint", "median_rally_latency"),
    "arrival_spread": ("joint", "median_arrival_spread"),
    "waiting_energy_lost": ("joint", "waiting_energy_lost"),
    "wasted_completions": ("joint", "wasted_completions"),
    "started_alone": ("joint", "started_alone"),
    "dry_trips": ("joint", "dry_trips"),
    "transits": ("joint", "transits"),
    "strikes": ("threat", "strikes"),
    "energy_lost": ("threat", "energy_lost"),
    "ticks_exhausted": ("threat", "ticks_exhausted"),
    "reaction_latency": ("threat", "median_reaction_latency"),
    "loiter_exposures": ("threat", "loiter_exposures"),
    "disengagements": ("threat", "disengagements"),
    "pair_ups": ("threat", "pair_ups"),
    "rally_uptake": ("rally_uptake", "uptake"),
    "placebo_uptake": ("rally_uptake", "placebo_uptake"),
    "threat_wakes": ("wakes", "wakes"),
}


def aggregate(episodes: list[dict]) -> dict:
    out = {"n": len(episodes)}
    for name, path in AGGREGATE_FIELDS.items():
        out[name] = fog._median([fog._get(e, *path) for e in episodes])
    return out


def _manifest_family(run_dir: Path) -> str | None:
    path = Path(run_dir) / "manifest.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text()).get("family")
    except (OSError, ValueError, AttributeError):
        return None


def is_p3_config(cfg: dict | None) -> bool:
    """A config P3 added: fauna on through the direct trigger (a schedule
    or schedule_draw)."""
    settings = fauna_text.fauna_settings(cfg or {})
    return bool(settings and settings.scheduled)


def is_p3_run(run_dir: Path, configs) -> bool:
    return _manifest_family(run_dir) in P3_FAMILIES or any(is_p3_config(c) for c in configs)


def fauna_log_path(condition_dir: Path, slug: str) -> Path | None:
    for name in (f"{slug}.jsonl", f"{slug}.jsonl.gz"):
        path = Path(condition_dir) / FAUNA_LOG_DIR / name
        if path.is_file():
            return path
    return None


def p3_report(run_dir, conditions=None, episodes_dir=None, force: bool | None = None) -> dict | None:
    """P3 readouts for every condition of a P3 run directory, or None for any
    other run directory (force=True computes them anyway, force=False never)."""
    run_dir = Path(run_dir)
    if force is False or not run_dir.is_dir():
        return None
    summary = fog.load_summary(run_dir)
    candidates = [
        c.name for c in sorted(run_dir.iterdir())
        if c.is_dir() and any((c / sub).is_dir() for sub in ("traces", "metrics", FAUNA_LOG_DIR))
    ]
    if conditions:
        candidates = [c for c in candidates if c in set(conditions)]
    found = {}
    for cond in candidates:
        files = fog.episode_files(run_dir / cond)
        log_dir = run_dir / cond / FAUNA_LOG_DIR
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
    if not force and not is_p3_run(run_dir, [c for _, c, _ in found.values()]):
        return None
    per_condition = {}
    for cond, (name, cfg, files) in found.items():
        if fauna_text.fauna_settings(cfg) is None:
            continue
        episodes = []
        excluded = 0
        for seed, info in sorted(files.items()):
            rows, source = None, None
            if info.get("trace") is not None:
                rows = fog._read_jsonl(info["trace"])
                if not any(r.get("terminal") for r in rows):
                    excluded += 1
                    continue
                source = "trace"
            elif info.get("action_log") is not None:
                rows = fog._read_jsonl(info["action_log"])
                source = "action_log"
            records = fog.read_metrics(info.get("metrics"))
            fauna_rows = read_fauna_log(fauna_log_path(run_dir / cond, info["slug"]))
            if records is None and rows is None and fauna_rows is None:
                excluded += 1
                continue
            episodes.append({"seed": seed, **episode_p3_readout(
                cfg, fauna_rows, records, rows, source)})
        per_condition[cond] = {
            "config": name,
            "aggregate": aggregate(episodes),
            "n_excluded": excluded,
            "episodes": episodes,
        }
    if not per_condition:
        return None
    return {"conditions": per_condition}


def render_p3_markdown(report: dict) -> str:
    def fmt(v, spec=".2f"):
        return format(v, spec) if isinstance(v, (int, float)) and not isinstance(v, bool) else "-"

    lines = [
        "## P3 readouts",
        "",
        "Medians over episodes. Definitions: tools/experiments/p3_readouts.py "
        "and docs/reboot/p3_design.md section 6.",
        "",
        "| condition | config | n | arrivals | repels | departed | blocked | "
        "rally_lat | spread | wait_energy | wasted | alone | dry | transits | "
        "strikes | energy_lost | exhausted | reaction | loiter | disengage | "
        "pair_ups | uptake | placebo | wakes |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
        "---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cond, data in report["conditions"].items():
        a = data["aggregate"]
        lines.append(
            f"| {cond} | {data['config']} | {a['n']} | {fmt(a['arrivals'], '.0f')} | "
            f"{fmt(a['repels'], '.0f')} | {fmt(a['departures'], '.0f')} | "
            f"{fmt(a['blocked_ticks'], '.0f')} | {fmt(a['rally_latency'], '.0f')} | "
            f"{fmt(a['arrival_spread'], '.0f')} | {fmt(a['waiting_energy_lost'], '.1f')} | "
            f"{fmt(a['wasted_completions'], '.0f')} | {fmt(a['started_alone'], '.0f')} | "
            f"{fmt(a['dry_trips'], '.0f')} | {fmt(a['transits'], '.0f')} | "
            f"{fmt(a['strikes'], '.0f')} | {fmt(a['energy_lost'], '.1f')} | "
            f"{fmt(a['ticks_exhausted'], '.0f')} | {fmt(a['reaction_latency'], '.0f')} | "
            f"{fmt(a['loiter_exposures'], '.0f')} | {fmt(a['disengagements'], '.0f')} | "
            f"{fmt(a['pair_ups'], '.0f')} | {fmt(a['rally_uptake'], '.3f')} | "
            f"{fmt(a['placebo_uptake'], '.3f')} | {fmt(a['threat_wakes'], '.0f')} |"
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
    report = p3_report(args.run_dir, conditions, args.episodes_dir, force=True)
    if report is None:
        print("no condition with a fauna config and episode files")
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, default=str))
    else:
        print(render_p3_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

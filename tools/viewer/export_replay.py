#!/usr/bin/env python3
"""Export a recorded Thaw episode to replay.json for thaw-viewer.

Two sources:

1. A spectator recording (`--frames run.thawrec`, written by
   tools/viewer/record_spectator.py from thaw-sim --zmq-spectate). It holds
   the true world state every frame: subsystem buffers, action progress,
   node quantities, zone terrain, events and the outcome. No episode TOML or
   metrics log is needed.

2. The episode TOML plus the metrics log, for runs recorded without the
   spectator stream. Inputs:
    * the episode TOML (map geometry, resource nodes, outpost, subsystems)
    * the sim metrics log written by --metrics-path / THAW_METRICS_PATH
      (one TickMetrics record per tick: base health, agent positions,
      action type, energy)
    * optionally a controller trace that carries subsystem buffers:
        --trace         JSONL records with a base_status or buffer_snapshot
                        (LLM traces, heuristic --normalized-policy action logs)
        --dispatch-log  stdout of a scripted controller (heuristic_agent.py,
                        dp_replay_agent.py), whose dispatch lines carry
                        T=/P=/B= buffer values and whose RESULT_JSON line
                        carries the outcome

The map is read through tools/config_feasibility.load_episode, the same
parser tools/paper/plot_map.py uses, and the metrics log through
tools/decode_metrics.read_records.

Usage:
    python tools/viewer/export_replay.py --frames run.thawrec --stride 2 -o replay.json
    python tools/viewer/export_replay.py episodes/latstress_1x.toml \\
        run.bin --dispatch-log run.log --stride 2 -o replay.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import config_feasibility as cf  # noqa: E402
from decode_metrics import read_records  # noqa: E402

sys.path.insert(0, str(HERE))
from record_spectator import read_recording  # noqa: E402

# Version 2 adds optional per-frame fields (action progress and targets,
# node quantities, zone terrain, events) written from spectator recordings.
# Version 1 readers ignore them.
REPLAY_VERSION = 2
SUBSYSTEMS = ("thermal", "power", "biofilter")
DISPATCH_BUFFER_KEYS = {"T": "thermal", "P": "power", "B": "biofilter"}
DISPATCH_LINE = re.compile(
    r"tick=\s*(?P<tick>\d+).*?"
    r"T=\s*(?P<T>-?[\d.]+)\s+P=\s*(?P<P>-?[\d.]+)\s+B=\s*(?P<B>-?[\d.]+)"
)
RESULT_PREFIX = "RESULT_JSON:"


def _r(value, digits=2):
    return None if value is None else round(float(value), digits)


def build_map(episode: cf.Episode) -> dict:
    """Zones, routes, resource nodes and outpost, in world coordinates."""
    zones = []
    for zone_id, zone in sorted(episode.zones.items()):
        is_outpost = zone_id == episode.outpost_zone_id
        zones.append({
            "id": zone_id,
            "name": "Outpost" if is_outpost else f"Zone {zone_id}",
            "x": zone.position.x,
            "y": zone.position.y,
            "is_outpost": is_outpost,
        })
    routes = []
    for route in episode.routes:
        a = episode.zones[route.zone_a].position
        b = episode.zones[route.zone_b].position
        routes.append({
            "id": route.route_id,
            "zone_a": route.zone_a,
            "zone_b": route.zone_b,
            "a": [a.x, a.y],
            "b": [b.x, b.y],
            "length": _r(route.length),
            "initial_traversable": route.initial_traversable,
        })
    resources = []
    for index, node in enumerate(episode.resources):
        resources.append({
            "id": index,
            "zone_id": node.zone_id,
            "resource_type": node.resource_type,
            "lane": node.lane,
            "quantity_max": node.quantity_max,
            "requires_thaw_level": node.requires_thaw_level,
        })
    return {
        "zones": zones,
        "routes": routes,
        "resources": resources,
        "outpost": {
            "zone_id": episode.outpost_zone_id,
            "x": episode.outpost_position.x,
            "y": episode.outpost_position.y,
        },
    }


def _buffers_from_status(status) -> dict | None:
    if not isinstance(status, dict):
        return None
    out = {}
    for name in SUBSYSTEMS:
        value = status.get(name)
        if isinstance(value, dict):
            value = value.get("buffer")
        if isinstance(value, (int, float)):
            out[name] = float(value)
    return out or None


def read_trace_buffers(path: Path) -> dict[int, dict]:
    """tick -> subsystem buffers from a JSONL trace.

    Accepts the fields the repo's traces use: base_status (raw observation),
    state_before.base_status (heuristic normalized-policy action log) and
    buffer_snapshot (LLM trace schema).
    """
    out: dict[int, dict] = {}
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(rec, dict):
                continue
            tick = rec.get("tick", rec.get("tick_before", rec.get("tick_after")))
            if not isinstance(tick, int):
                continue
            candidates = [
                rec.get("base_status"),
                (rec.get("state_before") or {}).get("base_status"),
                rec.get("buffer_snapshot"),
                (rec.get("observation") or {}).get("base_status"),
            ]
            for status in candidates:
                buffers = _buffers_from_status(status)
                if buffers:
                    out[tick] = buffers
                    break
    return out


def read_dispatch_log(path: Path) -> tuple[dict[int, dict], dict | None]:
    """tick -> buffers from a scripted controller's stdout, plus its result."""
    buffers: dict[int, dict] = {}
    result = None
    with open(path, errors="replace") as fh:
        for line in fh:
            if line.startswith(RESULT_PREFIX):
                try:
                    result = json.loads(line[len(RESULT_PREFIX):])
                except json.JSONDecodeError:
                    pass
                continue
            match = DISPATCH_LINE.search(line)
            if match is None:
                continue
            buffers[int(match["tick"])] = {
                name: float(match[key]) for key, name in DISPATCH_BUFFER_KEYS.items()
            }
    return buffers, result


def build_frames(records, stride: int, buffers: dict[int, dict]) -> list[dict]:
    """Downsample tick records; carry the latest known buffers forward.

    The last record is always kept so the replay ends on the terminal tick.
    """
    if stride < 1:
        raise ValueError("stride must be >= 1")
    buffer_ticks = sorted(buffers)
    frames = []
    cursor = 0
    current = None
    last = len(records) - 1
    for index, rec in enumerate(records):
        tick = int(rec["tick"])
        while cursor < len(buffer_ticks) and buffer_ticks[cursor] <= tick:
            current = buffers[buffer_ticks[cursor]]
            cursor += 1
        if index % stride != 0 and index != last:
            continue
        frame = {
            "tick": tick,
            "base_health": _r(rec.get("base_health")),
            "agents": [
                {
                    "id": int(agent.get("agent_id", i)),
                    "x": _r(agent.get("position_x")),
                    "y": _r(agent.get("position_y")),
                    "action": str(agent.get("action_type") or "noop"),
                    "energy": _r(agent.get("energy"), 1),
                }
                for i, agent in enumerate(rec.get("per_agent") or [])
            ],
        }
        if current is not None:
            frame["buffers"] = {k: _r(v) for k, v in current.items()}
        frames.append(frame)
    return frames


def export_replay(
    config_path: Path,
    metrics_path: Path,
    *,
    trace_path: Path | None = None,
    dispatch_log_path: Path | None = None,
    stride: int = 1,
) -> dict:
    episode = cf.load_episode(Path(config_path))
    records = [r for r in read_records(str(metrics_path)) if "tick" in r]
    records.sort(key=lambda r: r["tick"])
    buffers: dict[int, dict] = {}
    result = None
    if dispatch_log_path is not None:
        log_buffers, result = read_dispatch_log(Path(dispatch_log_path))
        buffers.update(log_buffers)
    if trace_path is not None:
        buffers.update(read_trace_buffers(Path(trace_path)))
    frames = build_frames(records, stride, buffers)
    agent_count = max((len(f["agents"]) for f in frames), default=0)
    info = {
        "config": Path(config_path).stem,
        "mode": episode.mode,
        "max_ticks": episode.max_ticks,
        "agent_count": agent_count,
        "max_energy": episode.max_energy,
        "initial_integrity": episode.initial_integrity,
        "stride": stride,
        "first_tick": frames[0]["tick"] if frames else None,
        "final_tick": frames[-1]["tick"] if frames else None,
    }
    if result:
        info["controller"] = result.get("agent")
        info["seed"] = result.get("seed")
        info["outcome"] = result.get("outcome")
        info["survival_ticks"] = result.get("survival_ticks")
    return {
        "version": REPLAY_VERSION,
        "episode": info,
        "subsystems": {
            name: {
                "buffer_max": sub.buffer_max,
                "initial_buffer": sub.initial_buffer,
                "drain_rate": sub.drain_rate,
            }
            for name, sub in episode.subsystems.items()
        },
        "has_buffers": bool(buffers),
        "map": build_map(episode),
        "frames": frames,
    }


# -- Spectator recordings --

_CAMEL = re.compile(r"(?<!^)(?=[A-Z])")


def snake(name: str | None) -> str | None:
    """GeothermalOre -> geothermal_ore; snake_case passes through."""
    if not name:
        return name
    return _CAMEL.sub("_", name).lower()


def _xy(pos) -> tuple[float, float]:
    return float(pos.get("x", 0.0)), float(pos.get("y", 0.0))


def map_from_header(header: dict) -> dict:
    episode = header["episode"]
    outpost = episode["outpost"]
    zones = []
    for zone in sorted(episode["zones"], key=lambda z: z["zone_id"]):
        x, y = _xy(zone["position"])
        is_outpost = zone["zone_id"] == outpost["zone_id"]
        zones.append({
            "id": zone["zone_id"],
            "name": (zone.get("name") or "").strip()
            or ("Outpost" if is_outpost else f"Zone {zone['zone_id']}"),
            "x": x,
            "y": y,
            "is_outpost": is_outpost,
            "terrain": zone.get("initial_terrain"),
        })
    positions = {z["id"]: (z["x"], z["y"]) for z in zones}
    routes = []
    for route in sorted(episode["routes"], key=lambda r: r["route_id"]):
        a = positions.get(route["zone_a"], (0.0, 0.0))
        b = positions.get(route["zone_b"], (0.0, 0.0))
        routes.append({
            "id": route["route_id"],
            "zone_a": route["zone_a"],
            "zone_b": route["zone_b"],
            "a": list(a),
            "b": list(b),
            "length": _r(route.get("length")),
            "initial_traversable": route.get("initial_traversable", True),
        })
    resources = [
        {
            "id": node["node_id"],
            "zone_id": node["zone_id"],
            "resource_type": snake(node["resource_type"]),
            "quantity_max": _r(node.get("quantity_max")),
            "requires_thaw_level": node.get("requires_thaw_level", 0.0),
        }
        for node in sorted(header.get("nodes", []), key=lambda n: n["node_id"])
    ]
    ox, oy = _xy(outpost["position"])
    return {
        "zones": zones,
        "routes": routes,
        "resources": resources,
        "outpost": {"zone_id": outpost["zone_id"], "x": ox, "y": oy},
    }


def _event_text(event: dict) -> str:
    if "event_type" in event:
        detail = event.get("detail") or ""
        return f"{event['event_type']}: {detail}" if detail else str(event["event_type"])
    if "effect" in event:
        return f"disaster {event.get('disaster_id')}: {event['effect']}"
    return json.dumps(event, sort_keys=True)


def agent_from_spectator(agent: dict) -> dict:
    x, y = _xy(agent["position"])
    out = {
        "id": agent["agent_id"],
        "x": _r(x),
        "y": _r(y),
        "action": agent.get("action") or "noop",
        "energy": _r(agent.get("energy"), 1),
    }
    remaining = agent.get("action_ticks_remaining")
    total = agent.get("action_ticks_total")
    if remaining is not None and total:
        out["progress"] = _r(1.0 - remaining / total, 3)
    if agent.get("action_target"):
        out["target"] = agent["action_target"]
    carrying = [
        f"{snake(slot['item_type'])} x{slot['quantity']}"
        for slot in agent.get("inventory") or []
        if slot.get("item_type")
    ]
    if carrying:
        out["carrying"] = carrying
    if agent.get("last_action"):
        out["last"] = agent["last_action"]
        out["last_result"] = agent.get("last_result")
        out["last_tick"] = agent.get("last_result_tick")
    if agent.get("is_exhausted"):
        out["exhausted"] = True
    if agent.get("corruption_phase") not in (None, "clean"):
        out["corruption"] = agent["corruption_phase"]
    return out


def frame_from_spectator(frame: dict, events: list[str]) -> dict:
    base = frame.get("base") or {}
    nodes = []
    for node in frame.get("nodes", []):
        entry = {"id": node["node_id"], "q": _r(node.get("quantity"), 1)}
        if not node.get("accessible", True):
            entry["acc"] = False
        if node.get("being_gathered_by") is not None:
            entry["by"] = node["being_gathered_by"]
        nodes.append(entry)
    out = {
        "tick": frame["tick"],
        "base_health": _r(base.get("integrity")),
        "buffers": {
            name: _r(base[name].get("buffer"))
            for name in SUBSYSTEMS
            if isinstance(base.get(name), dict)
        },
        "thaw": _r(frame.get("thaw_progress"), 3),
        "agents": [
            agent_from_spectator(a)
            for a in sorted(frame.get("agents", []), key=lambda a: a["agent_id"])
        ],
        "nodes": nodes,
    }
    if events:
        out["events"] = events
    fauna = [
        {
            "id": f["fauna_id"],
            "type": f.get("fauna_type"),
            "x": _r(_xy(f["position"])[0]),
            "y": _r(_xy(f["position"])[1]),
            "state": f.get("behavior_state"),
            "zone": f.get("current_zone"),
        }
        for f in frame.get("fauna") or []
    ]
    if fauna:
        out["fauna"] = fauna
    structures = [
        {
            "id": st["structure_id"],
            "type": snake(st.get("structure_type")),
            "x": _r(_xy(st["position"])[0]),
            "y": _r(_xy(st["position"])[1]),
            "hp": _r(st.get("health_fraction"), 3),
            "op": bool(st.get("operational", True)),
        }
        for st in frame.get("structures") or []
    ]
    if structures:
        out["structures"] = structures
    return out


def export_from_recording(path: Path, *, stride: int = 1,
                          controller: str | None = None) -> dict:
    """replay.json (version 2) from a spectator recording.

    Frames are kept every `stride` recorded frames (the last one always).
    Events from dropped frames move to the next kept frame. Zone state is
    written only on frames where it changed; the viewer carries it forward.
    """
    if stride < 1:
        raise ValueError("stride must be >= 1")
    messages = read_recording(Path(path))
    header = next((m for m in messages if m.get("kind") == "header"), None)
    if header is None:
        raise ValueError(f"{path}: no header in recording")
    end = next((m for m in messages if m.get("kind") == "end"), None)
    frames_in = sorted(
        (m for m in messages if m.get("kind") == "frame"), key=lambda f: f["tick"]
    )
    frames: list[dict] = []
    pending_events: list[str] = []
    last_zones = None
    last_routes = None
    last_msgs: dict[int, tuple] = {}
    last = len(frames_in) - 1
    for index, frame in enumerate(frames_in):
        pending_events.extend(_event_text(e) for e in frame.get("events") or [])
        if index % stride != 0 and index != last:
            continue
        out = frame_from_spectator(frame, pending_events)
        pending_events = []
        zones = []
        for z in sorted(frame.get("zones", []), key=lambda z: z["zone_id"]):
            entry = {"id": z["zone_id"], "terrain": z.get("terrain"),
                     "thaw": _r(z.get("thaw_level"), 3)}
            if z.get("biosphere_activity"):
                entry["bio"] = _r(z["biosphere_activity"], 3)
            zones.append(entry)
        if zones != last_zones:
            out["zones"] = zones
            last_zones = zones
        routes = [
            {"id": r["route_id"], "terrain": r.get("terrain"),
             "ok": bool(r.get("traversable", True))}
            for r in sorted(frame.get("routes", []), key=lambda r: r["route_id"])
        ]
        if routes and routes != last_routes:
            out["routes"] = routes
            last_routes = routes
        # A scientist's last message repeats in every frame; write it only
        # when it changes (the viewer carries it forward).
        agents_in = sorted(frame.get("agents", []), key=lambda a: a["agent_id"])
        for agent_out, agent_in in zip(out["agents"], agents_in):
            message = agent_in.get("last_message")
            if not message:
                continue
            key = (message.get("tick"),
                   json.dumps(message.get("payload"), sort_keys=True))
            if last_msgs.get(agent_in["agent_id"]) != key:
                agent_out["msg"] = {"tick": message.get("tick"),
                                    "payload": message.get("payload")}
                last_msgs[agent_in["agent_id"]] = key
        frames.append(out)

    episode = header["episode"]
    outpost = episode["outpost"]
    info = {
        "config": header.get("config_name"),
        "mode": episode.get("mode"),
        "max_ticks": episode.get("max_ticks"),
        "agent_count": episode.get("agent_count"),
        "max_energy": episode.get("max_energy"),
        "initial_integrity": outpost.get("initial_integrity"),
        "tick_rate": episode.get("tick_rate"),
        "seed": header.get("seed"),
        "stride": stride,
        "source": "spectator",
        "first_tick": frames[0]["tick"] if frames else None,
        "final_tick": frames[-1]["tick"] if frames else None,
    }
    if controller:
        info["controller"] = controller
    if end:
        info["outcome"] = end.get("outcome")
        score = end.get("score") or {}
        if "survival_ticks" in score:
            info["survival_ticks"] = score["survival_ticks"]
    return {
        "version": REPLAY_VERSION,
        "episode": info,
        "subsystems": {
            name: {
                "buffer_max": outpost[name]["buffer_max"],
                "initial_buffer": outpost[name]["initial_buffer"],
                "drain_rate": outpost[name]["drain_rate"],
            }
            for name in SUBSYSTEMS
        },
        "has_buffers": True,
        "map": map_from_header(header),
        "frames": frames,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", type=Path, nargs="?", help="episode TOML")
    parser.add_argument("metrics", type=Path, nargs="?", help="sim metrics log (.bin)")
    parser.add_argument("--frames", type=Path, default=None,
                        help="spectator recording (.thawrec); replaces config and metrics")
    parser.add_argument("--controller", default=None,
                        help="controller name to show (with --frames)")
    parser.add_argument("--trace", type=Path, default=None,
                        help="JSONL trace carrying base_status / buffer_snapshot")
    parser.add_argument("--dispatch-log", type=Path, default=None,
                        help="scripted controller stdout (T=/P=/B= buffers, RESULT_JSON)")
    parser.add_argument("--stride", type=int, default=1,
                        help="keep every Nth tick (last tick always kept)")
    parser.add_argument("-o", "--output", type=Path, default=Path("replay.json"))
    args = parser.parse_args(argv)
    if args.frames is not None:
        replay = export_from_recording(
            args.frames, stride=args.stride, controller=args.controller,
        )
    elif args.config is None or args.metrics is None:
        parser.error("give either --frames REC or both config and metrics")
    else:
        replay = export_replay(
            args.config, args.metrics, trace_path=args.trace,
            dispatch_log_path=args.dispatch_log, stride=args.stride,
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(replay, separators=(",", ":")))
    size_kb = args.output.stat().st_size / 1024
    print(
        f"wrote {args.output} ({len(replay['frames'])} frames, "
        f"{replay['episode']['agent_count']} agents, "
        f"buffers={'yes' if replay['has_buffers'] else 'no'}, {size_kb:.0f} KiB)",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

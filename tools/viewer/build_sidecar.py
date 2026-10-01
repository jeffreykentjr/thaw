#!/usr/bin/env python3
"""Build the viewer's sidecar for a recorded episode.

The sidecar (docs/reboot/ui_design.md section 3.2) is a JSON Lines file next
to a spectator recording, X.sidecar.jsonl for X.thawrec, that carries what
the spectator stream cannot: the controller's decisions, the messages it
sent with their receipts, what each scientist's controller rendered, wakes,
the memory an LLM was shown, and the fog readouts' per-item lists. The
viewer loads it and refuses one whose run_id, seed or config differ from the
recording's.

One parser: every row is read with tools/experiments/fog_readouts.py's own
parsers (events_from_rows, row_args, row_receipts, row_render_keys,
row_tick) and the readouts come from its episode_fog_readout with the item
lists on, so the sidecar and the fog report cannot disagree.

Usage:
    python tools/viewer/build_sidecar.py --recording X.thawrec \\
        (--trace T.jsonl | --action-log A.jsonl) [--metrics M.bin] \\
        [--episode-config fog_r60_1x] [--controller C] [--clock K] [-o OUT]

Rows, header first and then sorted by tick:

    header    schema, run_id, config and seed of the recording, controller,
              source (trace or action_log), clock, messaging,
              perception_range, spectate_every, episode_config, counts
    decision  agent, tick (= land_tick), obs_tick, land_tick, action, args,
              result, valid, latency_ticks (= land_tick - obs_tick), wall_ms,
              tokens, reasoning, reasoning_summary, note
    message   agent (sender), tick (the receipt's tick), seq, target,
              payload, content, cost, status, delivered_to
    inbox     agent, tick, keys: [[from, tick, seq], ...]
    uptake    agent (recipient), tick (rendered), msg, message_kind, zone,
              resource_type, taken_up, move_tick
    wake      agent, tick, cut_ticks, call
    memory    agent, tick, nodes: [{node, zone, type, q, at, source}],
              unseen_zones (LLM traces; written when the rendered memory
              changes)
    readout   name (dry_arrival, sighting_to_gather, duplicate_trip), tick,
              span, and the item's agent or agents, zone, type, node
    bandwidth agent, tick, remaining, max: the budget left after the tick,
              from the metrics log's bandwidth_used, written when it
              changes (the sim's own count, injected messages included;
              never rebuilt from receipts)

Ticks follow the readouts: a trace row's tick is its tick_before, an action
log row's is its tick. On a trace that is the tick the command landed on:
the runner advances the clock by the charged latency (the matched-cadence
charge, or the latency replay's) before it sends the command, so a
decision's obs_tick, the observation it answered, is the row's decided_tick
when present, else tick_before minus the charge. Text fields are cut at 400
characters; the full text stays in the trace.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "tools" / "experiments"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import fog_readouts as fr  # noqa: E402

SCHEMA = 1
TEXT_LIMIT = 400
# Trace rows that record the harness, not a scientist's tool call.
CONTROL_ACTIONS = frozenset({
    "control_event", "provider_request", "provider_response", "compaction",
    "wake_on_message", "terminal_state", "final_state",
})
KIND_ORDER = {
    "decision": 0, "message": 1, "inbox": 2, "uptake": 3, "wake": 4,
    "memory": 5, "readout": 6, "bandwidth": 7,
}


def truncate(value, limit: int = TEXT_LIMIT):
    """Cut every string in value (recursively) at limit characters."""
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit]
    if isinstance(value, dict):
        return {k: truncate(v, limit) for k, v in value.items()}
    if isinstance(value, list):
        return [truncate(v, limit) for v in value]
    return value


def _int_or_none(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _text(value):
    return truncate(value) if isinstance(value, str) and value else None


def charged_latency(row) -> int:
    """Ticks the clock charged a trace row's call before its command was
    sent: assigned_charge_ticks on the matched-cadence clock (the assigned
    latency for a command, 0 for a wait or a refused call), else the
    assigned latency itself on a trace older than that field, else the
    latency replay's latency_advanced_ticks, else 0."""
    for field in ("assigned_charge_ticks", "assigned_latency_ticks", "latency_advanced_ticks"):
        value = _int_or_none(row.get(field))
        if value is not None:
            return value
    return 0


def _tool_args(row) -> dict:
    return {k: v for k, v in fr.row_args(row).items() if k != "agent_id"}


def _agent(row):
    agent = row.get("agent_id")
    return agent if isinstance(agent, int) and agent >= 0 else None


# --------------------------------------------------------------------------- #
# Row kinds
# --------------------------------------------------------------------------- #
def decision_rows(rows, source: str) -> list[dict]:
    """One per scientist tool call (trace) or dispatch (action log)."""
    out = []
    for row in rows:
        if row.get("record_type") not in (None, "step", "action"):
            continue
        agent = _agent(row)
        tick = fr.row_tick(row, source)
        if agent is None or tick is None:
            continue
        action = row.get("action_name")
        if source == "trace":
            if not isinstance(action, str) or action in CONTROL_ACTIONS:
                continue
            # The runner advances the clock by the charged latency before it
            # sends the command, so tick_before is the tick the command
            # landed on and the observation it answered is that much
            # earlier (decided_tick, when the row carries it).
            latency = charged_latency(row)
            decided = _int_or_none(row.get("decided_tick"))
            if decided is not None and 0 <= decided <= tick:
                obs = decided
            else:
                obs = max(0, tick - latency)
            tokens = None
            if isinstance(row.get("tokens_prompt"), int) or isinstance(
                    row.get("tokens_completion"), int):
                tokens = {"prompt": row.get("tokens_prompt"),
                          "completion": row.get("tokens_completion")}
            note = {k: row[k] for k in ("dispatched", "decision_status")
                    if row.get(k) is not None}
            out.append({
                "kind": "decision", "agent": agent, "tick": tick, "obs_tick": obs,
                "land_tick": tick, "action": action,
                "args": truncate(_tool_args(row)),
                "result": _text(row.get("action_result")),
                "valid": row.get("action_valid"),
                "latency_ticks": tick - obs,
                "wall_ms": row.get("inference_wall_ms"),
                "tokens": tokens,
                "reasoning": _text(row.get("llm_reasoning")),
                "reasoning_summary": _text(row.get("reasoning_summary")),
                "note": note or None,
            })
        else:
            # Dispatch records carry a step number; the channel rows
            # (read_inbox, send_message) that fog_memory adds do not.
            if "step" not in row or not isinstance(action, str):
                continue
            note = dict(row["fog"]) if isinstance(row.get("fog"), dict) else {}
            if "mistake" in row:
                note["mistake"] = bool(row["mistake"])
            if row.get("gather_type") is not None:
                note["gather_type"] = row["gather_type"]
            out.append({
                "kind": "decision", "agent": agent, "tick": tick, "obs_tick": tick,
                "land_tick": tick, "action": action,
                "args": truncate(_tool_args(row)),
                "result": _text(row.get("action_result")),
                "valid": row.get("action_valid"),
                "latency_ticks": 0, "wall_ms": None, "tokens": None,
                "reasoning": None, "reasoning_summary": None,
                "note": truncate(note) or None,
            })
    return out


def _render_content(events) -> dict:
    """(from, tick, seq) -> {kind, zone, resource_type} from the recipients'
    inbox_rendered entries that carry content (the scripted action log)."""
    out = {}
    for r in events["renders"]:
        for key in r["keys"]:
            ident = (key.get("from"), key.get("tick"), key.get("seq", 0))
            content = {f: key[f] for f in ("kind", "zone", "resource_type")
                       if key.get(f) is not None}
            if content:
                out.setdefault(ident, content)
    return out


def message_rows(events) -> list[dict]:
    """One per receipt, keyed (sender, receipt tick, seq) as the readouts key
    messages."""
    rendered = _render_content(events)
    out = []
    for s in events["sends"]:
        receipt = s["receipt"]
        tick = receipt.get("tick", s["tick"])
        payload = {k: v for k, v in (s["args"] or {}).items() if k != "agent_id"}
        content = dict(rendered.get((s["agent"], tick, s["seq"])) or {})
        content.setdefault("kind", fr.message_kind(receipt.get("kind") or payload.get("kind")))
        zone = payload.get("zone", payload.get("zone_id"))
        if zone is not None:
            content.setdefault("zone", zone)
        if payload.get("resource_type") is not None:
            content.setdefault("resource_type", fr.wire_resource_type(payload["resource_type"]))
        out.append({
            "kind": "message", "agent": s["agent"], "tick": tick, "seq": s["seq"],
            "target": receipt.get("target"),
            "payload": truncate(payload) or None,
            "content": truncate(content),
            "cost": receipt.get("cost"), "status": receipt.get("status"),
            "delivered_to": receipt.get("delivered_to"),
        })
    return out


def inbox_rows(events) -> list[dict]:
    return [
        {"kind": "inbox", "agent": r["agent"], "tick": r["tick"],
         "keys": [[k.get("from"), k.get("tick"), k.get("seq", 0)] for k in r["keys"]]}
        for r in events["renders"]
    ]


def wake_rows(events) -> list[dict]:
    return [
        {"kind": "wake", "agent": w["agent"], "tick": w["tick"],
         "cut_ticks": w["ticks_cut"], "call": w["call"]}
        for w in events["wakes"]
    ]


def memory_rows(rows, source: str) -> list[dict]:
    """The memory an LLM was shown (known_nodes, unseen_zones on the trace
    row), one row per change per scientist."""
    if source != "trace":
        return []
    last: dict[int, tuple] = {}
    out = []
    for row in rows:
        if not isinstance(row.get("known_nodes"), list):
            continue
        agent = _agent(row)
        tick = fr.row_tick(row, source)
        if agent is None or tick is None:
            continue
        nodes = [
            {"node": n.get("node_id"), "zone": n.get("zone"),
             "type": n.get("resource_type", n.get("type")),
             "q": n.get("quantity"),
             "at": n.get("last_seen_tick", n.get("known_at_tick")),
             "source": n.get("source")}
            for n in row["known_nodes"] if isinstance(n, dict)
        ]
        unseen = row.get("unseen_zones") if isinstance(row.get("unseen_zones"), list) else None
        snapshot = (json.dumps(nodes, sort_keys=True), json.dumps(unseen))
        if last.get(agent) == snapshot:
            continue
        last[agent] = snapshot
        out.append({"kind": "memory", "agent": agent, "tick": tick,
                    "nodes": truncate(nodes), "unseen_zones": unseen})
    return out


def bandwidth_rows(records, fmap: dict | None) -> list[dict]:
    """Each scientist's bandwidth remaining after every tick it changes on,
    from the metrics log (bandwidth_used = max - remaining after the tick's
    refill and charges, injected messages included). The first record of
    each scientist is always written. Needs the budget's max from the
    episode config."""
    if not records or fmap is None or not (fmap.get("bandwidth") or {}).get("max"):
        return []
    cap = int(fmap["bandwidth"]["max"])
    out = []
    for agent, rows in sorted(fr.agent_tracks(records).items()):
        last = None
        for row in rows:
            remaining = cap - row["used"]
            if remaining == last:
                continue
            last = remaining
            out.append({"kind": "bandwidth", "agent": agent, "tick": row["tick"],
                        "remaining": remaining, "max": cap})
    return out


def readout_rows(readout: dict) -> tuple[list[dict], list[dict], dict]:
    """(readout rows, uptake rows, counts) from episode_fog_readout(items=True)."""
    rows, uptake = [], []
    counts = {}
    dry = readout.get("dry_arrivals")
    if dry is not None:
        counts["dry_arrivals"] = dry["dry"]
        for it in dry["items"]:
            rows.append({"kind": "readout", "name": "dry_arrival", "agent": it["agent"],
                         "tick": it["tick"], "span": it["span"], "zone": it["zone"],
                         "type": it["type"]})
    lat = readout.get("sighting_to_gather")
    if lat is not None:
        counts["sighting_to_gather"] = lat["n_gathered"]
        for it in lat["items"]:
            rows.append({"kind": "readout", "name": "sighting_to_gather",
                         "node": it["node"], "zone": it["zone"], "type": it["type"],
                         "tick": it["tick"], "span": it["span"], "agents": it["agents"],
                         "latency": it["latency"]})
    dup = readout.get("duplicate_trips")
    if dup is not None:
        counts["duplicate_trips"] = dup["duplicate_pairs"]
        for it in dup["items"]:
            rows.append({"kind": "readout", "name": "duplicate_trip", "zone": it["zone"],
                         "type": it["type"], "tick": it["tick"], "span": it["span"],
                         "agents": it["agents"]})
    up = readout.get("uptake")
    if up is not None:
        counts["uptake_rendered"] = up["rendered"]
        counts["uptake_taken_up"] = sum(1 for it in up["items"] if it["taken_up"])
        for it in up["items"]:
            uptake.append({"kind": "uptake", "agent": it["agent"], "tick": it["tick"],
                           "msg": it["msg"], "message_kind": it["kind"],
                           "zone": it["zone"], "resource_type": it["resource_type"],
                           "taken_up": it["taken_up"], "move_tick": it["move_tick"]})
    return rows, uptake, counts


# --------------------------------------------------------------------------- #
# Build
# --------------------------------------------------------------------------- #
def build(*, rows, source: str, identity: dict, fmap: dict | None, records=None,
          controller=None, clock=None, messaging=None, episode_config=None) -> list[dict]:
    """The sidecar rows for one episode. rows are the trace or action log
    rows, identity the recording's run_id, config_name, seed and
    spectate_every, fmap fog_readouts.fog_map of the episode config (None
    leaves out the readouts), records the decoded metrics log."""
    if source not in ("trace", "action_log"):
        raise ValueError(f"source must be trace or action_log, not {source!r}")
    rows = [r for r in rows if isinstance(r, dict)]
    events = fr.events_from_rows(rows, source=source)
    header_row = events["header"] or {}
    body = decision_rows(rows, source)
    body += message_rows(events)
    body += inbox_rows(events)
    body += wake_rows(events)
    body += memory_rows(rows, source)
    counts = {}
    readout = None
    if fmap is not None:
        readout = fr.episode_fog_readout(fmap, records, events, items=True)
        readouts, uptake, counts = readout_rows(readout)
        body += readouts + uptake
    bandwidth = bandwidth_rows(records, fmap)
    body += bandwidth
    body.sort(key=lambda r: (r["tick"], KIND_ORDER[r["kind"]], r.get("agent", -1)))
    if messaging is None:
        messaging = header_row.get("messaging") or ("on" if events["sends"] else "off")
    header = {
        "kind": "header", "schema": SCHEMA,
        "run_id": identity.get("run_id") or "",
        "config": identity.get("config_name"),
        "seed": identity.get("seed"),
        "spectate_every": identity.get("spectate_every"),
        "controller": controller or header_row.get("model"),
        "source": source,
        "clock": clock or header_row.get("clock_mode"),
        "messaging": messaging,
        "perception_range": fmap["perception_range"] if fmap is not None else None,
        "episode_config": episode_config,
        "power_modeled": bool(events["power"]),
        "counts": {
            "decisions": sum(1 for r in body if r["kind"] == "decision"),
            "messages": len(events["sends"]),
            "inbox": len(events["renders"]),
            "wakes": len(events["wakes"]),
            "bandwidth": len(bandwidth),
            **counts,
        },
    }
    return [header] + body


def read_jsonl(path) -> list[dict]:
    return fr._read_jsonl(path)


def episode_config_name(rows, source: str, identity: dict | None):
    """The episode config a run used: the trace header's, else a row's,
    else the recording's config_name."""
    for row in rows:
        if source == "trace" and row.get("record_type") == "episode_header":
            if row.get("config"):
                return row["config"]
        elif row.get("config"):
            return row["config"]
    return (identity or {}).get("config_name")


def build_from_files(*, recording=None, identity=None, trace=None, action_log=None,
                     metrics=None, episode_config=None, controller=None, clock=None,
                     messaging=None, episodes_dir=None) -> list[dict]:
    """build() from files: the recording (for the identity, unless identity
    is given), the trace or action log, the metrics log and the episode
    config (a name under episodes/ or a path; default the run's own)."""
    if (trace is None) == (action_log is None):
        raise ValueError("give exactly one of trace or action_log")
    if identity is None:
        if recording is None:
            raise ValueError("give a recording or an identity")
        import record_spectator

        identity = record_spectator.header_identity(Path(recording))
        if identity is None:
            raise ValueError(f"{recording} has no spectator header")
    source = "trace" if trace is not None else "action_log"
    rows = read_jsonl(trace if trace is not None else action_log)
    name = episode_config or episode_config_name(rows, source, identity)
    config = fr.load_config(name, episodes_dir)
    fmap = None
    if config is not None:
        header_r = None
        head = next((r for r in rows if r.get("record_type") == "episode_header"), None)
        if head is not None and isinstance(head.get("perception_range"), (int, float)):
            header_r = float(head["perception_range"])
        fmap = fr.fog_map(config, header_r)
    records = fr.read_metrics(metrics) if metrics is not None else None
    return build(rows=rows, source=source, identity=identity, fmap=fmap, records=records,
                 controller=controller, clock=clock, messaging=messaging,
                 episode_config=name)


def write_sidecar(rows, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    return path


def sidecar_path_for(recording) -> Path:
    """X.sidecar.jsonl for X.thawrec."""
    recording = Path(recording)
    return recording.with_name(recording.stem + ".sidecar.jsonl")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--recording", type=Path, default=None,
                        help="the .thawrec the sidecar belongs to (its identity)")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--trace", type=Path, help="LLM trace (.jsonl or .jsonl.gz)")
    src.add_argument("--action-log", type=Path, help="scripted action log (.jsonl)")
    parser.add_argument("--metrics", type=Path, default=None, help="sim metrics log (.bin)")
    parser.add_argument("--episode-config", default=None,
                        help="episode config name or path (default: the run's)")
    parser.add_argument("--episodes-dir", type=Path, default=None)
    parser.add_argument("--controller", default=None)
    parser.add_argument("--clock", default=None)
    parser.add_argument("--messaging", default=None)
    parser.add_argument("--run-id", default=None, help="identity without a recording")
    parser.add_argument("--seed", type=int, default=None, help="identity without a recording")
    parser.add_argument("--config-name", default=None, help="identity without a recording")
    parser.add_argument("-o", "--output", type=Path, default=None,
                        help="default: X.sidecar.jsonl next to X.thawrec")
    args = parser.parse_args(argv)
    identity = None
    if args.recording is None:
        if args.run_id is None or args.seed is None or args.config_name is None:
            parser.error("without --recording give --run-id, --seed and --config-name")
        identity = {"run_id": args.run_id, "seed": args.seed,
                    "config_name": args.config_name, "spectate_every": None}
    if args.output is None:
        if args.recording is None:
            parser.error("give -o/--output without --recording")
        args.output = sidecar_path_for(args.recording)
    rows = build_from_files(
        recording=args.recording, identity=identity, trace=args.trace,
        action_log=args.action_log, metrics=args.metrics,
        episode_config=args.episode_config, controller=args.controller,
        clock=args.clock, messaging=args.messaging, episodes_dir=args.episodes_dir,
    )
    write_sidecar(rows, args.output)
    counts = rows[0]["counts"]
    print(f"wrote {args.output}: {len(rows) - 1} rows "
          + ", ".join(f"{k} {v}" for k, v in counts.items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

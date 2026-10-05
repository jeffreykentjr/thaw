#!/usr/bin/env python3
"""Ping metrics from spectator recordings (docs/play/pings.md, "Ping density
as a scenario knob").

Reads one or more .thawrec recordings, which carry every send with the sim's
receipt (the frames' `messages`) and every scientist's action, target and zone
each frame, and reports per recording:

  pings_per_scientist_minute  pings sent (charged, any status but a refusal)
                              per scientist per minute of sim time, by kind
  refused                     pings the sim refused, by receipt status
  go_uptake / help_uptake     share of delivered go and help pings after which
                              a recipient starts a move to the pinged zone
                              within --window ticks
  go_conflict_avoided         share of delivered go pings after which no
                              scientist but the sender starts a move to that
                              zone within --window ticks
  danger_response_ticks       for delivered danger pings, the median ticks
                              until every recipient that was in the zone has
                              left it (pings with no recipient there are
                              not counted)

A delayed ping (delivery_delay_ticks above 0) is resolved from the frames'
message_delivery events, and its window starts at its arrival; one the
recording ended before is counted in pings_unresolved. A recording made with
--spectate-every above 1 is read at the latest frame at or before each tick.

The recording is the evidence: nothing here reads the viewer or a model's
text. Usage:

  .venv/bin/python tools/experiments/ping_metrics.py RUN.thawrec [...] \\
      [--window 300] [--json OUT.json]
"""
from __future__ import annotations

import argparse
import bisect
import json
import statistics
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

import msgpack

REFUSED = {"invalid_target", "channel_closed", "no_bandwidth", "too_long",
           "quarantined", "invalid_payload"}


def read_records(path: Path) -> list[dict]:
    """The decoded records of a .thawrec ([len u32 LE][MessagePack])."""
    data = path.read_bytes()
    out, at = [], 0
    while at + 4 <= len(data):
        n = struct.unpack("<I", data[at:at + 4])[0]
        if at + 4 + n > len(data):
            break
        out.append(msgpack.unpackb(data[at + 4:at + 4 + n], raw=False,
                                   strict_map_key=False))
        at += 4 + n
    return out


def _move_zone(agent: dict) -> int | None:
    """The zone a scientist is moving to this frame, if it is moving to one."""
    if agent.get("action") != "move":
        return None
    target = str(agent.get("action_target") or "")
    if target.startswith("zone "):
        try:
            return int(target.split()[1])
        except ValueError:
            return None
    return None


def metrics(records: list[dict], window: int = 300) -> dict:
    """The ping metrics of one recording's decoded records."""
    header = next((r for r in records if r.get("kind") == "header"), {})
    episode = header.get("episode") or {}
    tick_rate = float(episode.get("tick_rate") or 60.0)
    agent_count = int(episode.get("agent_count") or 0)
    frames = [r for r in records if r.get("kind") == "frame"]
    frames.sort(key=lambda f: f["tick"])
    # Per tick: each scientist's move target and zone.
    moves: dict[int, dict[int, int | None]] = {}
    zones: dict[int, dict[int, int | None]] = {}
    for f in frames:
        moves[f["tick"]] = {a["agent_id"]: _move_zone(a) for a in f.get("agents") or []}
        zones[f["tick"]] = {a["agent_id"]: a.get("current_zone")
                            for a in f.get("agents") or []}
    ticks = sorted(moves)
    first = ticks[0] if ticks else 0
    last = ticks[-1] if ticks else 0
    minutes = max((last - first) / tick_rate / 60.0, 1e-9)

    def at(tick: int) -> int | None:
        """The frame tick that shows the world at `tick`: the latest frame at
        or before it. A recording made with --spectate-every above 1 has no
        frame on most ticks; a message is stamped with the tick it was sent."""
        i = bisect.bisect_right(ticks, tick)
        return ticks[i - 1] if i else None

    def starts_move(agent: int, zone: int, after: int) -> bool:
        """Whether `agent`, not already moving to `zone` at tick `after`,
        is moving there at some frame in (after, after + window]."""
        if moves.get(at(after), {}).get(agent) == zone:
            return False
        return any(moves[t].get(agent) == zone
                   for t in ticks if after < t <= after + window)

    # A delayed delivery (delivery_delay_ticks above 0): the frame carrying
    # the send has a "queued" receipt, and the outcome arrives later as a
    # message_delivery event, keyed by sender and send tick, in send order.
    deliveries: dict[tuple[int, int], list[tuple[str, list[int], int]]] = defaultdict(list)
    for f in frames:
        for event in f.get("events") or []:
            data = event.get("data") or {}
            if event.get("event_type") != "message_delivery" or data.get("injected"):
                continue
            deliveries[(int(data["sender"]), int(data["sent_tick"]))].append((
                str(data.get("status")),
                [int(a) for a in data.get("delivered_to") or []],
                int(event.get("tick", f["tick"])),
            ))

    sent: Counter = Counter()
    by_agent: Counter = Counter()
    refused: Counter = Counter()
    unresolved = 0
    go_up, go_free, help_up, danger = [], [], [], []
    for f in frames:
        for m in f.get("messages") or []:
            body = (m.get("payload") or {}).get("Ping")
            receipt = m.get("receipt") or {}
            status = receipt.get("status")
            sender = int(m.get("sender"))
            tick = int(m.get("tick", f["tick"]))
            queued = deliveries.get((sender, tick)) if status == "queued" else None
            if status == "queued":
                # Every queued send of this sender and tick takes the next
                # outcome, in send order, whatever its kind.
                outcome = queued.pop(0) if queued else None
            if not isinstance(body, dict):
                continue
            if status in REFUSED:
                refused[status] += 1
                continue
            kind = str(body.get("kind"))
            sent[kind] += 1
            by_agent[sender] += 1
            reached = [int(a) for a in receipt.get("delivered_to") or []]
            if status == "queued":
                if outcome is None:
                    unresolved += 1
                    continue
                status, reached, tick = outcome
            if status != "delivered":
                continue
            zone = int(body.get("zone_id"))
            if kind == "go":
                go_up.append(any(starts_move(a, zone, tick) for a in reached))
                others = [a for a in range(agent_count) if a != sender]
                go_free.append(not any(starts_move(a, zone, tick) for a in others))
            elif kind == "help" and reached:
                help_up.append(any(starts_move(a, zone, tick) for a in reached))
            elif kind == "danger":
                there = [a for a in reached if zones.get(at(tick), {}).get(a) == zone]
                if not there:
                    continue
                left = next((t for t in ticks if t > tick and all(
                    zones[t].get(a) != zone for a in there)), None)
                if left is not None:
                    danger.append(left - tick)

    def share(values: list[bool]) -> float | None:
        return sum(values) / len(values) if values else None

    scientists = max(agent_count, 1)
    return {
        "ticks": [first, last],
        "pings_sent": dict(sent),
        "pings_by_scientist": {str(k): v for k, v in sorted(by_agent.items())},
        "pings_per_scientist_minute": {
            kind: count / scientists / minutes for kind, count in sorted(sent.items())
        },
        "refused": dict(refused),
        "go_uptake": share(go_up),
        "go_count": len(go_up),
        "go_conflict_avoided": share(go_free),
        "help_uptake": share(help_up),
        "help_count": len(help_up),
        "danger_response_ticks": statistics.median(danger) if danger else None,
        "danger_count": len(danger),
        "window_ticks": window,
        # Delayed pings whose outcome the recording does not hold (it ended
        # first): left out of the uptake and danger metrics.
        "pings_unresolved": unresolved,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("recordings", nargs="+", type=Path)
    parser.add_argument("--window", type=int, default=300,
                        help="ticks after a ping in which a move counts (default 300)")
    parser.add_argument("--json", type=Path, help="write the results here")
    args = parser.parse_args(argv)
    results = {str(p): metrics(read_records(p), args.window) for p in args.recordings}
    text = json.dumps(results, indent=2, sort_keys=True)
    if args.json:
        args.json.write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

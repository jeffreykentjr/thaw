#!/usr/bin/env python3
"""Thin a human-seat session log into the viewer's seat fixture.

The viewer's seat view (HS-4a, `thaw-viewer/src/seat/`) is tested and
screenshotted from a real session the runner sent to a seat. A session is
the runner's `seat_io.jsonl` (every seat message both ways, written by
`tools/baselines/human_seat.py`). This keeps every message the runner sent
(`dir == "out"`) except most views: a view every `--every` ticks, the last
view before each turn, and the last view of the session. Nothing inside a
kept message is changed.

The committed fixture came from a free fake-provider run: the seat played
by the in-process seat bot with the heuristic-comms brain, beside a
heuristic-comms scripted teammate, on fog_r60_1x with messaging, on the
assigned clock at 16 ticks:

    THAW_SIM_BINARY=target/release/thaw-sim .venv/bin/python \\
        tools/baselines/llm_agent.py --provider fake --model openai.gpt-5.6-fake \\
        --config fog_r60_1x --seed 1 --synchronous --no-realtime \\
        --sync-tool-mode nonblocking --architecture per-agent \\
        --fake-policy heuristic-mem --max-steps 300 --per-agent-serial \\
        --messaging on --scripted-seat 1:heuristic-comms --human-seat 0 \\
        --seat-bot heuristic-comms --seat-pace-tps 0 \\
        --assigned-latency-ticks 16 --step-log /tmp/seat/trace.jsonl
    .venv/bin/python tools/viewer/seat_session_fixture.py \\
        /tmp/seat/trace.jsonl.seat_io.jsonl \\
        thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl
"""

import argparse
import json
import sys


def thin(messages, every):
    """The messages to keep, in order."""
    keep = [False] * len(messages)
    last_kept_tick = None
    last_view = None
    for i, m in enumerate(messages):
        kind = m.get("type")
        if kind != "view":
            keep[i] = True
            if kind == "turn" and last_view is not None:
                keep[last_view] = True
            continue
        last_view = i
        tick = int(m.get("tick", 0))
        if last_kept_tick is None or tick - last_kept_tick >= every:
            keep[i] = True
            last_kept_tick = tick
    if last_view is not None:
        keep[last_view] = True
    return [m for m, k in zip(messages, keep) if k]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("seat_io", help="the runner's seat_io.jsonl")
    p.add_argument("out", help="the fixture to write (one server message per line)")
    p.add_argument("--every", type=int, default=50, help="ticks between kept views")
    args = p.parse_args(argv)
    sent = []
    with open(args.seat_io) as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("dir") == "out" and isinstance(row.get("msg"), dict):
                sent.append(row["msg"])
    kept = thin(sent, args.every)
    with open(args.out, "w") as f:
        for m in kept:
            f.write(json.dumps(m, separators=(",", ":")) + "\n")
    views = sum(1 for m in kept if m.get("type") == "view")
    print(f"kept {len(kept)} of {len(sent)} messages ({views} views)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

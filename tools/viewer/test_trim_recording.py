"""Tests for trim_recording.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from trim_recording import trim  # noqa: E402


def frame(tick, events=(), messages=()):
    return {"kind": "frame", "tick": tick, "events": list(events), "messages": list(messages)}


def test_keeps_range_stride_and_last_frame():
    msgs = [{"kind": "header", "spectate_every": 1}]
    msgs += [frame(t) for t in range(0, 20)]
    msgs.append({"kind": "end"})
    out = trim(msgs, 5, 14, 4)
    ticks = [m["tick"] for m in out if m["kind"] == "frame"]
    assert ticks == [5, 9, 13, 14]
    assert out[0]["spectate_every"] == 4
    assert out[-1]["kind"] == "end"


def test_dropped_frames_hand_their_events_to_the_next_kept_frame():
    msgs = [frame(0), frame(1, events=["a"]), frame(2, events=["b"], messages=[{"seq": 1}]),
            frame(3, events=["c"])]
    out = trim(msgs, 0, 3, 3)
    kept = {m["tick"]: m for m in out}
    assert sorted(kept) == [0, 3]
    assert kept[3]["events"] == ["a", "b", "c"]
    assert kept[3]["messages"] == [{"seq": 1}]

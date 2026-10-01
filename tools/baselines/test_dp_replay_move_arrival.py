"""dp_replay recognizes a move's arrival from the sim, not a poll deadline (#245).

#215 added a movement-speed-scaled move poll to both scripted agents. In
dp_replay the scaled value only feeds the diagnostic expected_tick trace field:
the pending loop clears a move on its terminal last_action_outcome, so the
agent's next dispatch comes the tick after it arrives. This pins that down
behaviorally: with the poll interval forced to 10000 ticks, every straight
move on a 6x config is still followed by the next dispatch within one tick of
dispatched + ceil(distance / movement_speed) + 1 (the one-tick tolerance
covers an action landing a tick late on the send-then-advance path). If the
pending loop ever honored expected_tick, the next dispatch would wait out the
10000 ticks and this fails.

Runs the real sim (USD 0); skips when the thaw-sim binary is not built.
"""

from __future__ import annotations

import contextlib
import io
import json
import math
import sys
import tomllib
from pathlib import Path
from unittest import mock

import pytest

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT / "tools"))
sys.path.insert(0, str(_ROOT))

import dp_replay_agent  # noqa: E402

CONFIG = "level0_6x"
SCHEDULE = _ROOT / "episodes" / "schedules" / "schedule_level0_6x_first_feasible.json"
FORCED_POLL = 10_000


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


@pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)
def test_dp_replay_move_arrival_ignores_the_poll_interval(tmp_path):
    trace = tmp_path / "dp.jsonl"
    with mock.patch.object(
        dp_replay_agent, "move_poll_interval_for", lambda speed: FORCED_POLL,
    ), contextlib.redirect_stdout(io.StringIO()):
        dp_replay_agent.run(
            CONFIG, 60, 150, realtime=False, seed=1, synchronous=True,
            schedule_path=SCHEDULE, jsonl_log=str(trace),
            action_interval_ticks=1, divergence_policy="report",
        )
    with open(_ROOT / "episodes" / f"{CONFIG}.toml", "rb") as fh:
        speed = float(tomllib.load(fh)["params"]["movement_speed"])
    rows = [json.loads(line) for line in trace.read_text().splitlines() if line]
    dispatches = [r for r in rows if r.get("event") == "dispatch"]
    polls = [r for r in rows if r.get("pending") and r["pending"]["requested"] == "move"]
    # The forced value did reach the trace field, so the run really used it.
    assert polls and all(
        r["pending"]["expected_tick"] == r["pending"]["dispatched_tick"] + FORCED_POLL
        for r in polls
    )
    checked = 0
    for i, move in enumerate(dispatches):
        payload = move.get("action_payload") or {}
        target = (payload.get("Move") or {}).get("target") if isinstance(payload, dict) else None
        if not target:
            continue
        start = move["self_state"]["position"]
        # Straight legs only (both ends on one axis-aligned line through the
        # outpost), so the route length is the Euclidean distance.
        if not (abs(start["y"]) < 1e-6 and abs(target["y"]) < 1e-6):
            continue
        following = [
            d for d in dispatches[i + 1:] if d["agent_id"] == move["agent_id"]
        ]
        if not following:
            continue
        distance = math.hypot(target["x"] - start["x"], target["y"] - start["y"])
        arrival = move["tick"] + math.ceil(distance / speed - 1e-6) + 1
        assert abs(following[0]["tick"] - arrival) <= 1, (move, following[0]["tick"], arrival)
        checked += 1
    assert checked >= 2, "expected at least an outbound and a return leg"

"""Live checks for the playable specialist supply route."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from tools import role_supply_challenge as challenge


def binary_path() -> Path:
    path = Path(os.environ.get("THAW_SIM_BINARY", challenge.ROOT / "target/debug/thaw-sim"))
    if not path.is_file():
        pytest.skip("build a matching thaw-sim binary first")
    return path


def test_live_roles_controls_and_exact_action_replay():
    binary = binary_path()
    specialist = challenge.run(binary, specialists=True, capture_observations=True)
    ordinary = challenge.run(binary, specialists=False)
    passive = challenge.run(binary, specialists=True, passive=True)

    assert specialist["status"] == "accepted"
    assert specialist["milestones"] == {
        "gather": 8, "store_raw": 12, "take_raw": 13,
        "process": 17, "deposit": 18,
    }
    assert ordinary["status"] == "rejected"
    assert ordinary["milestones"]["process"] is None
    assert ordinary["milestones"]["take_raw"] == 16
    assert passive["status"] == "rejected"
    assert all(tick is None for tick in passive["milestones"].values())
    assert all(result["terminal_outcome"] == "win"
               for result in (specialist, ordinary, passive))

    # The only difference between the two active runs is each scientist's
    # configured work duration. Each filtered seat sees only its own timing.
    first = specialist["observations"][0]
    assert first[0]["own_gather_duration_ticks"] == 3
    assert first[0]["own_process_duration_ticks"] == 6
    assert first[1]["own_gather_duration_ticks"] == 6
    assert first[1]["own_process_duration_ticks"] == 3
    assert all(not any("duration" in key or "speed" in key
                       for agent in view["visible_agents"] for key in agent)
               for frame in specialist["observations"] for view in frame.values())

    replay = challenge.run(binary, specialists=True,
                           actions=specialist["actions"], capture_observations=True)
    assert replay == specialist


def test_replay_rejects_invalid_role_actions():
    with pytest.raises(challenge.HandoffError, match="seat 1 cannot submit Gather"):
        challenge.validate_actions([
            {"tick": 1, "seat": 1, "action": {"Gather": {"resource_node": 7}}},
        ])


def test_cli_marks_a_rejected_schedule(tmp_path, capsys):
    actions = tmp_path / "idle.json"
    actions.write_text('[{"tick":1,"seat":0,"action":"Noop"}]')
    assert challenge.main(["--sim-binary", str(binary_path()),
                           "--actions", str(actions)]) == 1
    assert '"status": "rejected"' in capsys.readouterr().out

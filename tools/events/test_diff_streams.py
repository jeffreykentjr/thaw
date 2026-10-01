"""Small typed-stream fixtures for deterministic ordered episode diffs."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from openreward import sim_manager
from openreward.zmq_bridge import ZmqBridge
from tools.events import diff_streams, event_log

ROOT = Path(__file__).resolve().parents[2]


def _events(tmp_path, name, rows):
    source = tmp_path / f"{name}.actions.jsonl"
    source.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return event_log.normalize(action_log=source)


def _action(step, tick, *, seat=0, target=1, dispatched=True):
    return {"step": step, "tick": tick, "agent_id": seat,
            "action_name": "move_to", "params": {"agent_id": seat,
                                                  "target_zone": target},
            "dispatched": dispatched, "config": "level0_12x", "seed": 7}


def test_identical_streams_and_committed_free_episode_fixture(tmp_path, capsys):
    events = _events(tmp_path, "same", [_action(0, 1)])
    report = diff_streams.compare_all(events, copy.deepcopy(events))
    assert report["replay_aligned"] and report["changes"] == []
    assert report["first_divergent_tick"] is None
    path = tmp_path / "same.events.jsonl"
    event_log.write_events(path, events)
    assert diff_streams.main([str(path), str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "aligned"

    fixture = ROOT / "tools/experiments/fixtures/fog/action_log_r60.jsonl"
    recorded = event_log.normalize(action_log=fixture)
    assert len(recorded) > 2
    assert diff_streams.compare_all(recorded, copy.deepcopy(recorded))["replay_aligned"]


def test_missing_episode_identity_cannot_claim_alignment(tmp_path):
    source = tmp_path / "unknown.actions.jsonl"
    source.write_text(json.dumps({
        "step": 0, "tick": 1, "agent_id": 0, "action_name": "move_to",
        "params": {"agent_id": 0, "target_zone": 1},
    }) + "\n")
    events = event_log.normalize(action_log=source)
    report = diff_streams.compare_all(events, copy.deepcopy(events))
    assert report["replay_aligned"] is False
    assert report["reason"] == "episode_identity_incomplete"


def test_boolean_seed_and_blank_config_cannot_claim_alignment(tmp_path):
    events = _events(tmp_path, "identity", [_action(0, 1)])
    for bad_identity in ({"config": "level0_12x", "seed": True, "run_id": None},
                         {"config": " ", "seed": 7, "run_id": None}):
        changed = copy.deepcopy(events)
        for event in changed:
            event["episode"] = bad_identity
        path = tmp_path / "bad_identity.jsonl"
        event_log.write_events(path, changed)
        with pytest.raises(ValueError, match="invalid episode identity"):
            event_log.read_events(path)
        assert diff_streams.compare_all(events, changed)["reason"] == "episode_identity_incomplete"
        assert not diff_streams.compare_all(events, changed)["replay_aligned"]
        assert event_log.compare(events, changed)["reason"] == "episode_identity_incomplete"


def test_reader_rejects_mixed_typed_identity_within_stream(tmp_path):
    events = _events(tmp_path, "mixed", [_action(0, 1)])
    mixed = copy.deepcopy(events)
    mixed[1]["episode"] = {**mixed[1]["episode"], "seed": True}
    path = tmp_path / "mixed.events.jsonl"
    event_log.write_events(path, mixed)
    with pytest.raises(ValueError, match="invalid episode identity"):
        event_log.read_events(path)


def test_insertion_and_deletion_do_not_turn_shifted_cause_ids_into_changes(tmp_path, capsys):
    original = _events(tmp_path, "original", [_action(0, 2)])
    inserted = _events(tmp_path, "inserted", [
        _action(9, 1, dispatched=False), _action(0, 2),
    ])
    assert original[1]["caused_by"] == "e00000001"
    assert inserted[2]["caused_by"] == "e00000002"
    added = diff_streams.compare_all(original, inserted)
    assert not added["replay_aligned"] and added["first_divergent_tick"] == 1
    assert [change["op"] for change in added["changes"]] == ["insert"]
    assert added["changes"][0]["right"]["event_id"] == "e00000001"
    removed = diff_streams.compare_all(inserted, original)
    assert [change["op"] for change in removed["changes"]] == ["delete"]

    left, right = tmp_path / "left.jsonl", tmp_path / "right.jsonl"
    event_log.write_events(left, original)
    event_log.write_events(right, inserted)
    assert diff_streams.main([str(left), str(right)]) == 1
    cli = json.loads(capsys.readouterr().out)
    assert cli["changes"] == added["changes"]


def test_first_divergent_tick_uses_earliest_changed_envelope(tmp_path):
    left = _events(tmp_path, "later", [_action(0, 2)])
    right = _events(tmp_path, "earlier", [_action(0, 1)])
    left_path, right_path = tmp_path / "later.jsonl", tmp_path / "earlier.jsonl"
    event_log.write_events(left_path, left)
    event_log.write_events(right_path, right)
    report = diff_streams.compare_all(event_log.read_events(left_path),
                                      event_log.read_events(right_path))
    assert [change["op"] for change in report["changes"]] == ["delete", "delete", "insert", "insert"]
    assert report["first_divergent_tick"] == 1


def test_changed_cause_and_payload_are_reported_at_their_tick(tmp_path, capsys):
    events = _events(tmp_path, "causes", [_action(0, 1, seat=0)])
    # Two equivalent decisions with the same source row give the command two
    # valid causal targets. Both streams must pass the JSONL reader's link check.
    events.insert(1, copy.deepcopy(events[0]))
    for index, event in enumerate(events, 1):
        event["event_id"] = f"e{index:08d}"
    changed = copy.deepcopy(events)
    assert changed[2]["caused_by"] == "e00000001"
    changed[2]["caused_by"] = "e00000002"
    difference = diff_streams.compare_all(events, changed)
    assert difference["first_divergent_tick"] == 1
    assert len(difference["changes"]) == 1
    assert difference["changes"][0]["op"] == "cause_change"
    assert difference["changes"][0]["fields"] == ["caused_by"]
    assert difference["changes"][0]["left"]["caused_by"] == "e00000001"
    assert difference["changes"][0]["right"]["caused_by"] == "e00000002"
    left, right = tmp_path / "cause_left.jsonl", tmp_path / "cause_right.jsonl"
    event_log.write_events(left, events)
    event_log.write_events(right, changed)
    assert diff_streams.main([str(left), str(right)]) == 1
    assert json.loads(capsys.readouterr().out)["changes"][0]["op"] == "cause_change"

    changed[2]["payload"] = copy.deepcopy(changed[2]["payload"])
    changed[2]["payload"]["args"]["target_zone"] = 4
    difference = diff_streams.compare_all(events, changed)
    assert [change["op"] for change in difference["changes"]] == ["update"]
    assert difference["changes"][0]["fields"] == ["payload", "caused_by"]


def test_duplicate_shapes_use_exact_payload_anchors(tmp_path):
    original = _events(tmp_path, "twins", [
        _action(0, 1, target=1, dispatched=False),
        _action(1, 1, target=2, dispatched=False),
    ])
    inserted = _events(tmp_path, "extra_twin", [
        _action(9, 1, target=0, dispatched=False),
        _action(0, 1, target=1, dispatched=False),
        _action(1, 1, target=2, dispatched=False),
    ])
    report = diff_streams.compare_all(original, inserted)
    assert [change["op"] for change in report["changes"]] == ["insert"]
    assert report["changes"][0]["right"]["payload"]["args"]["target_zone"] == 0


def _sim_binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


@pytest.mark.skipif(not _sim_binary_available(), reason="thaw-sim binary not built")
def test_two_free_sim_runs_have_the_same_typed_command_diff(tmp_path):
    def run(name):
        manager = sim_manager.SimManager("level0_12x", tick_rate=60,
                                         realtime=False, synchronous=True, seed=7)
        manager.start()
        bridge = ZmqBridge(manager.ports)
        try:
            bridge.register_all(manager.agent_count)
            assert bridge.request_advance_ticks(1)["status"] == "ok"
            bridge.wait_for_requested_tick()
            bridge.send_action(0, "Noop")
            bridge.send_action(1, "Noop")
            assert bridge.request_advance_ticks(1)["status"] == "ok"
            bridge.wait_for_requested_tick()
            outcome = bridge.get_observation_at_tick(0, 2)["last_action_outcome"]
            assert outcome["action_submitted"]["action_type"] == "noop"
        finally:
            bridge.close()
            manager.stop()
        return _events(tmp_path, name, [{
            "step": 0, "tick": 1, "agent_id": 0, "action_name": "noop",
            "params": {"agent_id": 0}, "action_result": outcome["result"],
            "dispatched": True, "config": "level0_12x", "seed": 7,
        }])

    first, second = run("real_a"), run("real_b")
    assert diff_streams.compare_all(first, second)["replay_aligned"]

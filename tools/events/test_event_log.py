"""Free, synthetic replay fixtures for the first R1 event-log slice."""

from __future__ import annotations

import json

import pytest

from tools.events import event_log
from tools.viewer.record_spectator import encode_record


def _write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))


def _write_recording(path, *, run_id="run-a", event_tick=12):
    rows = [
        {"kind": "header", "config_name": "deplete_1x", "seed": 4,
         "run_id": run_id, "restore_seq": 0},
        {"kind": "frame", "tick": 10, "events": []},
        {"kind": "frame", "tick": 15, "events": [
            {"tick": event_tick, "disaster_id": 0,
             "effect": "plague:CryoCrystal", "zones": [1]},
            {"tick": 14, "event_type": "terrain_change", "zone": 1,
             "detail": "thawed", "data": {"agent_id": 1}},
        ]},
    ]
    path.write_bytes(b"".join(encode_record(row) for row in rows))


def _trace_rows(*, run_id="run-a", command_tick=12):
    return [
        {"record_type": "episode_header", "config": "deplete_1x",
         "seed": 4, "run_id": run_id},
        {"record_type": "step", "agent_id": 1, "step": 0,
         "decided_tick": 10, "land_tick": command_tick,
         "tick_before": command_tick, "tick_after": command_tick + 1,
         "action_name": "gather", "tool_args_json": '{"agent_id":1,"node_id":3}',
         "action_result": "success", "action_valid": True, "dispatched": True},
        {"record_type": "step", "agent_id": 0, "step": 0,
         "decided_tick": 10, "land_tick": 11,
         "tick_before": 11, "action_name": "wait_for",
         "tool_args_json": '{"agent_id":0,"ticks":1}',
         "action_result": "decision_not_landed", "action_valid": False,
         "dispatched": False},
    ]


def test_normalizes_decision_command_and_sim_events_at_exact_ticks(tmp_path):
    trace = tmp_path / "trace.jsonl"
    rec = tmp_path / "episode.thawrec"
    _write_jsonl(trace, _trace_rows())
    _write_recording(rec)
    events = event_log.normalize(trace=trace, recording=rec)
    assert [(e["tick"], e["kind"], e["seat"], e["type"]) for e in events] == [
        (10, "decision", 0, "wait_for"),
        (10, "decision", 1, "gather"),
        (12, "command", 1, "gather"),
        (12, "sim_event", None, "disaster:plague:CryoCrystal"),
        (14, "sim_event", 1, "terrain_change"),
    ]
    assert [e["event_id"] for e in events] == [
        "e00000001", "e00000002", "e00000003", "e00000004", "e00000005",
    ]
    assert events[2]["caused_by"] == events[1]["event_id"]
    assert events[3]["caused_by"] is None
    assert events[3]["tick"] != 15  # The event tick, not the carrying frame.
    assert all(e["schema_version"] == 1 for e in events)
    out = tmp_path / "events.jsonl"
    event_log.write_events(out, events)
    assert event_log.read_events(out) == events
    cli_out = tmp_path / "cli.events.jsonl"
    assert event_log.main(["build", "--trace", str(trace), "--recording", str(rec),
                           "-o", str(cli_out)]) == 0
    assert cli_out.read_bytes() == out.read_bytes()


def test_research_commit_links_only_one_exact_deposit(tmp_path):
    action_log = tmp_path / "actions.jsonl"
    recording = tmp_path / "episode.thawrec"
    row = {"step": 0, "tick": 11, "agent_id": 0, "action_name": "deposit",
           "params": {"agent_id": 0, "target": 0, "slot": 1},
           "config": "deplete_1x", "seed": 4}
    event = {"tick": 12, "event_type": "tech_committed", "zone": None,
             "detail": "research committed: thermal_focus",
             "data": {"node": "thermal_focus", "agent": 0,
                      "cause": {"action": "deposit", "target": 0, "slot": 1}}}
    recording.write_bytes(b"".join(encode_record(record) for record in (
        {"kind": "header", "config_name": "deplete_1x", "seed": 4,
         "run_id": "free", "restore_seq": 0},
        {"kind": "frame", "tick": 12, "events": [event]},
    )))

    _write_jsonl(action_log, [row])
    events = event_log.normalize(action_log=action_log, recording=recording)
    decision, command, commitment = events
    assert (commitment["tick"], commitment["seat"], commitment["type"]) == (
        12, 0, "tech_committed")
    assert commitment["payload"]["data"]["node"] == "thermal_focus"
    assert commitment["caused_by"] == command["event_id"]
    assert command["caused_by"] == decision["event_id"]
    output = tmp_path / "events.jsonl"
    event_log.write_events(output, events)
    assert event_log.read_events(output) == events

    _write_jsonl(action_log, [row, {**row, "step": 1}])
    ambiguous = event_log.normalize(action_log=action_log, recording=recording)
    assert ambiguous[-1]["caused_by"] is None
    forged_ambiguous = [dict(entry) for entry in ambiguous]
    forged_ambiguous[-1]["caused_by"] = forged_ambiguous[1]["event_id"]
    event_log.write_events(output, forged_ambiguous)
    with pytest.raises(ValueError, match="simulator causal link"):
        event_log.read_events(output)
    _write_jsonl(action_log, [{**row, "params": {**row["params"], "slot": 0}}])
    unmatched = event_log.normalize(action_log=action_log, recording=recording)
    assert unmatched[-1]["caused_by"] is None

    forged = [dict(entry) for entry in unmatched]
    forged[-1]["caused_by"] = forged[1]["event_id"]
    event_log.write_events(output, forged)
    with pytest.raises(ValueError, match="simulator causal link"):
        event_log.read_events(output)

    legacy = [dict(entry) for entry in events]
    legacy[-1] = {**legacy[-1], "caused_by": None,
                  "payload": {**event, "data": {"node": "thermal_focus", "agent": 0}}}
    event_log.write_events(output, legacy)
    assert event_log.read_events(output)[-1]["caused_by"] is None


def test_episode_diff_ignores_process_identity_but_detects_tick_shift(tmp_path):
    trace_a, trace_b = tmp_path / "a.jsonl", tmp_path / "b.jsonl"
    rec_a, rec_b = tmp_path / "a.thawrec", tmp_path / "b.thawrec"
    _write_jsonl(trace_a, _trace_rows())
    _write_recording(rec_a)
    _write_jsonl(trace_b, _trace_rows(run_id="run-b"))
    _write_recording(rec_b, run_id="run-b")
    a = event_log.normalize(trace=trace_a, recording=rec_a)
    b = event_log.normalize(trace=trace_b, recording=rec_b)
    assert event_log.compare(a, b)["replay_aligned"] is True
    _write_recording(rec_b, run_id="run-b", event_tick=13)
    shifted = event_log.normalize(trace=trace_b, recording=rec_b)
    difference = event_log.compare(a, shifted)
    assert difference["replay_aligned"] is False
    assert difference["common_prefix"] == 3
    assert difference["left"]["tick"] == 12
    assert difference["right"]["tick"] == 13
    out_a, out_b = tmp_path / "a.events.jsonl", tmp_path / "b.events.jsonl"
    event_log.write_events(out_a, a)
    event_log.write_events(out_b, shifted)
    assert event_log.main(["diff", str(out_a), str(out_b)]) == 1
    assert event_log.main(["diff", str(out_a), str(out_a)]) == 0
    other_config = [dict(event, episode={**event["episode"], "config": "other"})
                    for event in b]
    assert event_log.compare(a, other_config)["reason"] == "episode_identity_mismatch"
    assert event_log.compare([], [])["reason"] == "empty_event_log"


def test_action_log_and_identity_validation(tmp_path):
    action_log = tmp_path / "actions.jsonl"
    rec = tmp_path / "episode.thawrec"
    _write_jsonl(action_log, [
        {"step": 0, "tick": 11, "agent_id": 0, "action_name": "move_to",
         "params": {"target_zone": 1, "agent_id": 0},
         "action_result": "pending", "config": "deplete_1x", "seed": 4},
        {"tick": 11, "agent_id": 0, "action_name": "read_inbox"},
    ])
    _write_recording(rec)
    events = event_log.normalize(action_log=action_log, recording=rec)
    assert [(e["kind"], e["tick"]) for e in events[:2]] == [
        ("decision", 11), ("command", 11),
    ]
    assert events[1]["caused_by"] == events[0]["event_id"]
    assert events[1]["payload"]["args"] == {"target_zone": 1, "agent_id": 0}
    assert events[0]["episode"]["config"] == "deplete_1x"
    assert events[0]["episode"]["seed"] == 4
    assert event_log.normalize(action_log=action_log)[0]["episode"]["seed"] == 4
    trace = tmp_path / "trace.jsonl"
    _write_jsonl(trace, _trace_rows(run_id="other"))
    with pytest.raises(ValueError, match="run_id differ"):
        event_log.normalize(trace=trace, recording=rec)
    _write_jsonl(action_log, [
        {"step": 0, "tick": 11, "agent_id": 0, "action_name": "move_to",
         "config": "deplete_1x", "seed": 4},
        {"step": 1, "tick": 12, "agent_id": 1, "action_name": "gather",
         "config": "other", "seed": 4},
    ])
    with pytest.raises(ValueError, match="mixed configs"):
        event_log.normalize(action_log=action_log)


def test_normalize_rejects_boolean_seed_that_equals_integer_one(tmp_path):
    action_log = tmp_path / "mixed_seed.jsonl"
    _write_jsonl(action_log, [
        {"step": 0, "tick": 1, "agent_id": 0, "action_name": "noop",
         "config": "level0_12x", "seed": 1},
        {"step": 1, "tick": 2, "agent_id": 1, "action_name": "noop",
         "config": "level0_12x", "seed": True},
    ])
    with pytest.raises(ValueError, match="seed must be a nonnegative integer"):
        event_log.normalize(action_log=action_log)

    _write_jsonl(action_log, [
        {"step": 0, "tick": 1, "agent_id": 0, "action_name": "noop",
         "config": "level0_12x", "seed": True},
    ])
    with pytest.raises(ValueError, match="seed must be a nonnegative integer"):
        event_log.normalize(action_log=action_log)


def test_central_decision_links_to_target_seat_command(tmp_path):
    trace = tmp_path / "central.jsonl"
    _write_jsonl(trace, [
        {"record_type": "step", "agent_id": -1, "step": 0,
         "decided_tick": 8, "tick_before": 9, "land_tick": 9,
         "action_name": "move_to", "tool_args_json": '{"agent_id":1,"target_zone":2}',
         "action_valid": True, "dispatched": True},
    ])
    events = event_log.normalize(trace=trace)
    assert [(e["kind"], e["seat"]) for e in events] == [
        ("decision", -1), ("command", 1),
    ]
    assert events[1]["caused_by"] == events[0]["event_id"]
    assert event_log.compare(events, events)["reason"] == "episode_identity_incomplete"


def test_rejects_event_without_actual_tick_and_restore_crossing(tmp_path):
    trace = tmp_path / "trace.jsonl"
    rec = tmp_path / "episode.thawrec"
    _write_jsonl(trace, _trace_rows())
    rec.write_bytes(b"".join(encode_record(row) for row in [
        {"kind": "header", "config_name": "deplete_1x", "seed": 4,
         "run_id": "run-a", "restore_seq": 0},
        {"kind": "frame", "tick": 15,
         "events": [{"event_type": "plague:CryoCrystal"}]},
    ]))
    with pytest.raises(ValueError, match="event tick"):
        event_log.normalize(trace=trace, recording=rec)
    rec.write_bytes(rec.read_bytes() + encode_record(
        {"kind": "header", "config_name": "deplete_1x", "seed": 4,
         "run_id": "run-a", "restore_seq": 1},
    ))
    with pytest.raises(ValueError, match="restore timelines"):
        event_log.normalize(trace=trace, recording=rec)


def test_rejects_broken_command_link_and_corrupt_envelope(tmp_path):
    trace = tmp_path / "bad.jsonl"
    rows = _trace_rows(command_tick=9)
    rows[1]["decided_tick"] = 10
    _write_jsonl(trace, rows)
    with pytest.raises(ValueError, match="decision tick follows"):
        event_log.normalize(trace=trace)
    row = {"schema_version": 1, "event_id": "e00000001", "tick": 1,
           "episode": {"config": "deplete_1x", "seed": 4, "run_id": "run-a"},
           "source": "trace", "kind": "command", "type": "move_to", "payload": {},
           "caused_by": "e00000002"}
    broken = tmp_path / "broken.jsonl"
    _write_jsonl(broken, [row])
    with pytest.raises(ValueError, match="causal link"):
        event_log.read_events(broken)
    wrong_kind = [
        dict(row, event_id="e00000001", kind="sim_event", source="spectator",
             caused_by=None),
        dict(row, event_id="e00000002", tick=2, caused_by="e00000001"),
    ]
    _write_jsonl(broken, wrong_kind)
    with pytest.raises(ValueError, match="command causal link"):
        event_log.read_events(broken)
    spoofed_sim = dict(wrong_kind[0], source="trace")
    _write_jsonl(broken, [spoofed_sim])
    with pytest.raises(ValueError, match="spectator source"):
        event_log.read_events(broken)
    bool_version = dict(row, schema_version=True, kind="decision", caused_by=None)
    _write_jsonl(broken, [bool_version])
    with pytest.raises(ValueError, match="unsupported event schema"):
        event_log.read_events(broken)

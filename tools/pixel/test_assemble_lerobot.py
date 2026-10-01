"""Lineage and alignment checks for P6's artifact-to-LeRobot producer."""

import hashlib
import json
from pathlib import Path
from unittest import mock

import msgpack
import numpy as np
from PIL import Image, UnidentifiedImageError
import pytest

from tools.engine.witness import canonical_snapshot
from tools.pixel.assemble_lerobot import (
    AssemblyError, _corruption_can_inject, _events, assemble_rows, main,
)
from tools.pixel.lerobot_schema import sha256_file
from tools.pixel.export_replay_episode import complete_ticks
from tools.pixel.verify_lerobot import ExportError
from tools.seat.replay_session import Command, Session


def test_complete_episode_schedule_requires_a_real_terminal_tick(tmp_path):
    session = Session(
        trace=tmp_path / "trace.jsonl", header={"tick_rate": 2},
        steps=[{"action_name": "terminal_state", "terminal": True,
                "tick_after": 24}],
        result={"scheduler_stop": "finished", "survival_ticks": 24,
                "outcome": "win"})
    assert complete_ticks(session, 2) == list(range(1, 25))
    session.header["tick_rate"] = 60.0
    session.steps[0]["tick_after"] = 241
    session.result["survival_ticks"] = 241
    assert complete_ticks(session, 6) == list(range(1, 242, 10))
    session.header["tick_rate"] = 60.5
    with pytest.raises(ValueError, match="integer value"):
        complete_ticks(session, 6)
    session.header["tick_rate"] = 2
    session.steps[0]["tick_after"] = 24
    session.result["survival_ticks"] = 24
    with pytest.raises(ValueError, match="both tick 1 and the terminal"):
        complete_ticks(session, 1)
    session.steps[0]["action_name"] = "final_state"
    with pytest.raises(ValueError, match="authoritative terminal"):
        complete_ticks(session, 2)


def _json(path, value):
    path.write_text(json.dumps(value, sort_keys=True) + "\n")


def _candidate(tmp_path):
    trace = tmp_path / "trace.jsonl"
    trace.write_text("fixture trace\n")
    trace_hash = sha256_file(trace)
    sim_hash = "a" * 64
    ticks = [1, 31]
    snapshots = tmp_path / "snapshots"
    snapshots.mkdir()
    timeline = []
    for tick in ticks:
        raw = msgpack.packb({"tick": tick, "entities": {}}, use_bin_type=True)
        (snapshots / f"tick_{tick:08d}.msgpack").write_bytes(raw)
        timeline.append({"tick": tick, "raw_sha256": hashlib.sha256(raw).hexdigest(),
                         "canonical_sha256": hashlib.sha256(
                             canonical_snapshot(raw)).hexdigest()})
    source_path = tmp_path / "source.json"
    source = {"schema_version": 1, "passed": True, "timeline_equal": True,
              "missing_capture_ticks": [], "capture_ticks": ticks, "timeline": timeline,
              "seed": 7, "condition": "fog_r60_1x",
              "source": {"tick_rate": 60,
                         "artifacts": {"trace": {"sha256": trace_hash}},
                         "sim_binary": {"sha256": sim_hash}}}
    _json(source_path, source)
    view_path = tmp_path / "view.json"
    seat_file = tmp_path / "seat_0.jsonl"
    messages = [{"type": "hello", "seat": 0, "session_id": "fixture"}]
    messages += [{"type": "view", "seq": index + 2, "tick": tick,
                  "obs": {"tick": tick}} for index, tick in enumerate(ticks)]
    seat_file.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in messages))
    messages = [json.loads(line) for line in seat_file.read_text().splitlines()]
    _json(view_path, {"schema_version": 1, "passed": True,
                      "source_report_sha256": sha256_file(source_path),
                      "source_trace_sha256": trace_hash, "source_sim_sha256": sim_hash,
                      "capture_ticks": ticks, "seat_ids": [0], "seed": 7,
                      "condition": "fog_r60_1x",
                      "seat_files_sha256": {"seat_0.jsonl": sha256_file(seat_file)}})
    prefix = bytearray()
    frame_reports = []
    for index, (tick, row) in enumerate(zip(ticks, messages[1:])):
        if index == 0:
            prefix.extend(json.dumps(messages[0], separators=(",", ":")).encode() + b"\n")
        prefix.extend(json.dumps(row, separators=(",", ":")).encode() + b"\n")
        png = tmp_path / f"frame_{tick}.png"
        image = Image.fromarray(np.full((64, 64, 3), 25 + index * 50, dtype=np.uint8))
        image.save(png)
        rgba = image.convert("RGBA")
        frame_reports.append({"schema_version": 1, "passed": True, "seat": 0,
                              "tick": tick, "seat_messages_sha256": sha256_file(seat_file),
                              "seat_prefix_sha256": hashlib.sha256(prefix).hexdigest(),
                              "selected_view_sha256": hashlib.sha256(
                                  json.dumps(row, sort_keys=True).encode()).hexdigest(),
                              "truth_overlays": False,
                              "camera": "scientist_follow_snap",
                              "viewer_binary_sha256": "b" * 64,
                              "world": timeline[index],
                              "frame": {"png": str(png), "png_sha256": sha256_file(png),
                                        "pixel_sha256": hashlib.sha256(
                                            rgba.tobytes()).hexdigest(),
                                        "size": [64, 64]}})
    capture_path = tmp_path / "capture.json"
    _json(capture_path, {"schema_version": 1, "passed": True, "seat": 0,
                         "ticks": ticks, "interval_ticks": 30, "frames": frame_reports})
    session = Session(trace=trace, header={"tick_rate": 60, "seed": 7,
                                             "run_id": "fixture-7"}, steps=[],
                      commands=[Command(tick=0, agent_id=0, order=0, name="move_to",
                                        args={"agent_id": 0, "target_zone": 3},
                                        action_result="queued", tick_after=1, step=1),
                                Command(tick=10, agent_id=0, order=1,
                                        name="send_message",
                                        args={"agent_id": 0, "text": "route clear"},
                                        action_result="queued", tick_after=11, step=2)])
    kwargs = {"trace": trace, "source_report_path": source_path,
              "view_report_path": view_path, "view_files": {0: seat_file},
              "capture_reports": {0: capture_path}, "snapshot_dir": snapshots,
              "fps": 2}
    return kwargs, session


def test_trace_receipts_deliveries_and_inbox_reads_align_by_tick_and_seat(tmp_path):
    receipt_0 = {"tick": 19, "target": "Broadcast", "kind": "Intent",
                 "cost": 1, "status": "delivered", "delivered_to": [1]}
    receipt_1 = {"tick": 19, "target": "Broadcast", "kind": "Note",
                 "cost": 2, "status": "delivered", "delivered_to": [1]}
    receipt_2 = {"tick": 19, "target": "Broadcast", "kind": "Intent",
                 "cost": 1, "status": "delivered", "delivered_to": [0]}
    steps = [
        {"action_name": "send_message", "agent_id": 0, "step": 1,
         "message_receipts": [receipt_0, receipt_1],
         "tool_metadata": {"message_receipts": [receipt_0, receipt_1]}},
        {"action_name": "send_message", "agent_id": 1, "step": 1,
         "message_receipts": [receipt_2]},
        {"agent_id": 0, "step": 2, "tick_before": 35,
         "inbox_rendered": [[1, 19, 0]]},
        {"agent_id": 1, "step": 2, "tick_before": 35,
         "inbox_rendered": [[0, 19, 0], [0, 19, 1]]},
    ]
    commands = [
        Command(tick=18, agent_id=0, order=0, name="send_message",
                args={"agent_id": 0, "to": "all", "note": "route clear"},
                action_result="delivered", tick_after=19, step=1),
        Command(tick=18, agent_id=1, order=1, name="send_message",
                args={"agent_id": 1, "to": "all", "zone": 1},
                action_result="delivered", tick_after=19, step=1),
    ]
    session = Session(trace=tmp_path / "trace.jsonl", header={}, steps=steps,
                      commands=commands)
    events, coverage = _events(session, [18, 19, 35], [0, 1])
    assert coverage["event_counts"] == {
        "send": 2, "receipt": 3, "delivery": 3, "observed": 3}
    assert coverage["send_commands_without_receipts"] == 0
    assert [event["kind"] for event in events[18, 0]["messages"]] == ["send"]
    assert [event["seq"] for event in events[19, 1]["messages"]
            if event["kind"] == "delivery"] == [0, 1]
    assert [event["sender"] for event in events[35, 1]["messages"]] == [0, 0]
    assert all(event["event_tick"] <= tick
               for (tick, _), row in events.items() for event in row["messages"])
    steps[0]["message_receipts"][0] = {**receipt_0, "tick": 20}
    with pytest.raises(AssemblyError, match="receipt fields disagree"):
        _events(session, [18, 19, 35], [0, 1])
    steps[0]["message_receipts"][0] = receipt_0
    wrong_tick = {**receipt_0, "tick": 20}
    steps[0]["message_receipts"][0] = wrong_tick
    steps[0]["tool_metadata"]["message_receipts"][0] = wrong_tick
    with pytest.raises(AssemblyError, match="receipt tick or recipients"):
        _events(session, [18, 19, 35], [0, 1])
    steps[0]["message_receipts"][0] = receipt_0
    steps[0]["tool_metadata"]["message_receipts"][0] = receipt_0
    steps[3]["inbox_rendered"] = [[0, 19, 0]]
    steps.append({"agent_id": 1, "step": 3, "tick_before": 36,
                  "inbox_rendered": [[0, 19, 1]]})
    with pytest.raises(AssemblyError, match="ambiguous inbox observation batches"):
        _events(session, [18, 19, 35, 36], [0, 1])
    steps.pop()
    steps[3]["inbox_rendered"] = [[0, 19, 0], [0, 19, 1]]
    steps[3]["inbox_rendered"].append([1, 19, 5])
    with pytest.raises(AssemblyError, match="no verified source delivery"):
        _events(session, [18, 19, 35], [0, 1])


def test_inbox_sequence_is_local_to_each_recipient(tmp_path):
    receipts = [
        {"tick": 19, "target": {"Agent": recipient}, "kind": "Note",
         "cost": 1, "status": "delivered", "delivered_to": [recipient]}
        for recipient in (1, 2)
    ]
    steps = [
        {"action_name": "send_message", "agent_id": 0, "step": index + 1,
         "message_receipts": [receipt]}
        for index, receipt in enumerate(receipts)
    ]
    steps += [
        {"agent_id": recipient, "step": 1, "tick_before": 35,
         "inbox_rendered": [[0, 19, 0]]}
        for recipient in (1, 2)
    ]
    commands = [
        Command(tick=18, agent_id=0, order=index, name="send_message",
                args={"agent_id": 0, "to": recipient, "note": "route clear"},
                action_result="delivered", tick_after=19, step=index + 1)
        for index, recipient in enumerate((1, 2))
    ]
    session = Session(trace=tmp_path / "trace.jsonl", header={}, steps=steps,
                      commands=commands)
    events, coverage = _events(session, [18, 19, 35], [0, 1, 2])
    assert coverage["event_counts"] == {
        "send": 2, "receipt": 2, "delivery": 2, "observed": 2}
    assert [event["seq"] for event in events[19, 0]["messages"]
            if event["kind"] == "receipt"] == [0, 1]
    for recipient, receipt_seq in ((1, 0), (2, 1)):
        delivery = events[19, recipient]["messages"][0]
        observed = events[35, recipient]["messages"][0]
        assert (delivery["seq"], delivery["receipt_seq"]) == (0, receipt_seq)
        assert (observed["seq"], observed["receipt_seq"]) == (0, receipt_seq)
    steps[3]["inbox_rendered"] = [[0, 19, 1]]
    with pytest.raises(AssemblyError, match="no verified source delivery"):
        _events(session, [18, 19, 35], [0, 1, 2])
    steps[3]["inbox_rendered"] = [[0, 19, 0]]
    steps.append({"agent_id": 2, "step": 2, "tick_before": 36,
                  "inbox_rendered": [[0, 19, 0]]})
    with pytest.raises(AssemblyError, match="inbox reference repeats"):
        _events(session, [18, 19, 35, 36], [0, 1, 2])


def test_corruption_collision_cannot_claim_a_real_delivery_was_observed(tmp_path):
    # A fake message is rendered with the same recipient-local reference as
    # the real send, whose own inbox entry was omitted by the observation cap.
    receipt = {"tick": 19, "status": "delivered", "delivered_to": [1]}
    session = Session(
        trace=tmp_path / "trace.jsonl", header={},
        steps=[{"action_name": "send_message", "agent_id": 0, "step": 1,
                "message_receipts": [receipt]},
               {"agent_id": 1, "step": 1, "tick_before": 35,
                "inbox_rendered": [[0, 19, 0]]}],
        commands=[Command(tick=18, agent_id=0, order=0, name="send_message",
                          args={"agent_id": 0, "to": 1, "text": "real"},
                          action_result="delivered", tick_after=19, step=1)])
    events, coverage = _events(session, [18, 19, 35], [0, 1],
                               corruption_can_inject=True)
    assert coverage["event_counts"] == {
        "send": 1, "receipt": 1, "delivery": 1, "observed": 0}
    assert coverage["observed"] == "unavailable_corruption_without_spectator_ids"
    assert coverage["unverified_inbox_references"] == 1
    assert [event["kind"] for event in events[19, 1]["messages"]] == ["delivery"]
    assert events[35, 1]["messages"] == []


def test_only_a_hash_bound_injection_free_config_permits_observed_join(tmp_path):
    root = Path(__file__).resolve().parents[2]

    def candidate(name):
        digest = sha256_file(root / "episodes" / f"{name}.toml")
        return (Session(trace=tmp_path / "trace.jsonl",
                        header={"config": name, "config_sha256": digest}, steps=[]),
                {"config": name, "config_sha256": digest})

    safe, safe_source = candidate("fog_r60_1x")
    assert not _corruption_can_inject(safe, safe_source)
    scheduled, scheduled_source = candidate("corrm3_1x")
    assert _corruption_can_inject(scheduled, scheduled_source)
    null, null_source = candidate("corrm3quietnull_1x")
    assert _corruption_can_inject(null, null_source)
    safe_source["config_sha256"] = "0" * 64
    assert _corruption_can_inject(safe, safe_source)


def test_assembly_preserves_original_command_landing_ticks_and_state(tmp_path):
    kwargs, session = _candidate(tmp_path)
    session.commands.append(Command(tick=1, agent_id=0, order=2, name="gather",
                                    args={"agent_id": 0, "resource_node": 9},
                                    action_result="queued", tick_after=2, step=3))
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session):
        rows, lineage = assemble_rows(**kwargs)
    assert [row.sim_tick for row in rows] == [1, 31]
    assert [event["landing_tick"] for event in rows[0].action_events[0]] == [0, 1]
    assert rows[1].action_events[0][0]["landing_tick"] == 10
    assert rows[1].message_events[0][0]["kind"] == "send"
    assert rows[0].seat_images[0].shape == (64, 64, 3)
    assert hashlib.sha256(rows[1].world_state).hexdigest() == json.loads(
        kwargs["source_report_path"].read_text())["timeline"][1]["canonical_sha256"]
    assert lineage["viewer_binary_sha256"] == "b" * 64
    assert lineage["seat_view_files"]["0"]["sha256"] == sha256_file(
        kwargs["view_files"][0])
    assert lineage["capture_reports"]["0"]["sha256"] == sha256_file(
        kwargs["capture_reports"][0])
    assert lineage["source_pngs"]["0"]["1"]["sha256"] == sha256_file(
        Path(lineage["source_pngs"]["0"]["1"]["path"]))


def test_assembly_rejects_frame_and_lineage_tampering(tmp_path):
    kwargs, session = _candidate(tmp_path)
    capture_path = kwargs["capture_reports"][0]
    report = json.loads(capture_path.read_text())
    Path(report["frames"][0]["frame"]["png"]).write_bytes(b"corrupt")
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session):
        with pytest.raises(AssemblyError, match="PNG differs"):
            assemble_rows(**kwargs)
    report["frames"][0]["frame"]["png_sha256"] = sha256_file(
        Path(report["frames"][0]["frame"]["png"]))
    _json(capture_path, report)
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session):
        with pytest.raises(UnidentifiedImageError):
            assemble_rows(**kwargs)
    view = json.loads(kwargs["view_report_path"].read_text())
    view["source_trace_sha256"] = "0" * 64
    _json(kwargs["view_report_path"], view)
    with pytest.raises(AssemblyError, match="does not descend"):
        assemble_rows(**kwargs)


def test_assembly_rejects_a_different_seat_file_even_if_capture_agrees(tmp_path):
    kwargs, session = _candidate(tmp_path)
    seat_file = kwargs["view_files"][0]
    rows = [json.loads(line) for line in seat_file.read_text().splitlines()]
    rows[1]["obs"]["forged_visible_resource"] = {"resource_node": 9}
    seat_file.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session):
        with pytest.raises(AssemblyError, match="verified seat-view report"):
            assemble_rows(**kwargs)


def test_failed_official_verification_leaves_no_published_dataset(tmp_path):
    kwargs, session = _candidate(tmp_path)
    output = tmp_path / "published"

    def write_stub(path, rows, **_):
        path.mkdir()
        _json(path / "thaw_export_manifest.json", {"schema_version": "fixture"})

    args = ["--trace", str(kwargs["trace"]),
            "--source-report", str(kwargs["source_report_path"]),
            "--view-report", str(kwargs["view_report_path"]),
            "--view-file", f"0={kwargs['view_files'][0]}",
            "--capture-report", f"0={kwargs['capture_reports'][0]}",
            "--snapshot-dir", str(kwargs["snapshot_dir"]),
            "--fps", "2", "--out-dir", str(output)]
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session), \
            mock.patch("tools.pixel.assemble_lerobot.write_episode", side_effect=write_stub), \
            mock.patch("tools.pixel.assemble_lerobot.verify_export",
                       side_effect=ExportError("loader refused")):
        with pytest.raises(SystemExit) as refused:
            main(args)
    assert refused.value.code == 2
    assert not output.exists()
    assert not list(tmp_path.glob(".thaw-p6-export-*"))


@pytest.mark.parametrize("loader_error", [
    ExportError("published loader refused"), IndexError("malformed dataset index")])
def test_published_path_is_verified_and_removed_if_it_fails(tmp_path, loader_error):
    kwargs, session = _candidate(tmp_path)
    output = tmp_path / "published"

    def write_stub(path, rows, **_):
        path.mkdir()
        _json(path / "thaw_export_manifest.json", {"schema_version": "fixture"})

    args = ["--trace", str(kwargs["trace"]),
            "--source-report", str(kwargs["source_report_path"]),
            "--view-report", str(kwargs["view_report_path"]),
            "--view-file", f"0={kwargs['view_files'][0]}",
            "--capture-report", f"0={kwargs['capture_reports'][0]}",
            "--snapshot-dir", str(kwargs["snapshot_dir"]),
            "--fps", "2", "--out-dir", str(output)]
    with mock.patch("tools.pixel.assemble_lerobot.replay_session.load_session",
                    return_value=session), \
            mock.patch("tools.pixel.assemble_lerobot.write_episode", side_effect=write_stub), \
            mock.patch("tools.pixel.assemble_lerobot.verify_export",
                       side_effect=[{"status": "verified"}, loader_error]) \
            as checked:
        with pytest.raises(SystemExit) as refused:
            main(args)
    assert refused.value.code == 2
    assert checked.call_count == 2
    assert checked.call_args_list[1].args[0] == output
    assert not output.exists()

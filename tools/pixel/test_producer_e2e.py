"""Synthetic P6 artifacts through the producer and official published loader."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import msgpack
import numpy as np
from PIL import Image
import pytest

from tools.engine.witness import canonical_snapshot
from tools.pixel.assemble_lerobot import main
from tools.pixel.lerobot_schema import CAMERAS, sha256_file
from tools.pixel.verify_lerobot import verify_export


@pytest.mark.skipif(not (os.environ.get("THAW_SIM_BINARY") and
                         os.environ.get("THAW_VIEWER_BINARY")),
                    reason="set THAW_SIM_BINARY and THAW_VIEWER_BINARY for native P6 gate")
@pytest.mark.parametrize("camera", ("follow", "ego"))
def test_complete_generated_episode_through_native_capture_and_loader(tmp_path, camera):
    """A modern free run reaches its terminal tick in every seat video."""
    from lerobot.datasets import LeRobotDataset

    from tools.pixel.export_replay_episode import export_episode
    from tools.seat import offline_capture, replay_session, replay_timeline

    root = Path(__file__).resolve().parents[2]
    binary = Path(os.environ["THAW_SIM_BINARY"]).resolve()
    viewer = Path(os.environ["THAW_VIEWER_BINARY"]).resolve()
    trace = tmp_path / "trace.jsonl"
    result_path = tmp_path / "result.log"
    command = [sys.executable, "tools/baselines/llm_agent.py", "--provider", "fake",
               "--model", "openai.gpt-5.6-fake", "--config",
               "pixel_generated_full_24", "--seed", "6055849967912820470",
               "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
               "--architecture", "per-agent", "--fake-policy", "heuristic-mem",
               "--max-steps", "0", "--step-log", str(trace),
               "--run-id", "pixel-free/complete-24", "--per-agent-serial",
               "--messaging", "off", "--assigned-latency-ticks", "1",
               "--final-snapshot", "on"]
    run = subprocess.run(command, cwd=root, capture_output=True, text=True,
                         timeout=120, check=True)
    result_path.write_text(run.stdout)
    session = replay_session.load_session(trace, result=result_path)
    assert replay_session.final_row(session)["tick_after"] == 24
    assert session.result["scheduler_stop"] == "finished"
    output = tmp_path / "complete_export"
    runner_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dataset_path = export_episode(
        trace=trace, result=result_path, metrics=None, sim_binary=binary,
        source_sim_sha256=replay_timeline.sha256_file(binary),
        viewer_binary=viewer, fps=2, out_dir=output,
        source_runner_commit=runner_commit, camera=camera)
    verified = verify_export(dataset_path)
    camera_name = offline_capture.camera_record(camera)["camera"]
    assert verified["status"] == "verified" and verified["camera"] == camera_name
    manifest = json.loads((dataset_path / "thaw_export_manifest.json").read_text())
    assert manifest["schema_version"] == "thaw-p6-v2"
    assert (manifest["camera"], manifest["projection"], manifest["world_only"]) == (
        camera_name, CAMERAS[camera_name]["projection"], camera == "ego")
    assert manifest["input_lineage"]["camera"] == camera_name
    for seat in (0, 1):
        series = json.loads((output / "captures" / f"seat_{seat}" /
                             "report.json").read_text())
        assert {frame["camera"] for frame in series["frames"]} == {camera_name}
    source = json.loads((output / "replay" / "report.json").read_text())
    assert source["passed"] and source["capture_ticks"] == list(range(1, 25))
    views = json.loads((output / "views" / "report.json").read_text())
    assert views["passed"] and views["capture_ticks"] == list(range(1, 25))
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=dataset_path,
                             video_backend="pyav")
    assert len(dataset) == 24 and dataset.meta.fps == 2
    assert [dataset.get_raw_item(i)["sim_tick"] for i in range(24)] == \
        list(range(1, 25))
    for seat in (0, 1):
        messages = [json.loads(line) for line in
                    (output / "views" / f"seat_{seat}.jsonl").read_text().splitlines()]
        assert [row["tick"] for row in messages[1:]] == list(range(1, 25))
        assert all(row["obs"]["agent"]["id"] == seat and
                   "routes" not in row["obs"] for row in messages[1:])
        assert dataset[23][f"observation.images.seat_{seat}"].shape[-2:] == (480, 640)


@pytest.mark.skipif(not (os.environ.get("THAW_SIM_BINARY") and
                         os.environ.get("THAW_VIEWER_BINARY")),
                    reason="set current sim and viewer binaries for native pixel capture")
def test_long_free_episode_sampled_actions_through_native_loader(tmp_path):
    """Sample a completed 241-tick run with Gather, Move, and changing terrain."""
    from lerobot.datasets import LeRobotDataset

    from tools.pixel.export_replay_episode import export_episode
    from tools.seat import replay_session, replay_timeline

    root = Path(__file__).resolve().parents[2]
    binary = Path(os.environ["THAW_SIM_BINARY"]).resolve()
    viewer = Path(os.environ["THAW_VIEWER_BINARY"]).resolve()
    trace = tmp_path / "trace.jsonl"
    log = tmp_path / "result.log"
    command = [sys.executable, "tools/baselines/llm_agent.py", "--provider", "fake",
               "--model", "openai.gpt-5.6-fake", "--config",
               "pixel_generated_full_241", "--seed", "6055849967912820470",
               "--tick-rate", "60",
               "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
               "--architecture", "per-agent", "--fake-policy", "heuristic-mem",
               "--max-steps", "0", "--step-log", str(trace),
               "--run-id", "pixel-free/sample-241", "--per-agent-serial",
               "--messaging", "off", "--assigned-latency-ticks", "1",
               "--final-snapshot", "on"]
    run = subprocess.run(command, cwd=root, capture_output=True, text=True,
                         timeout=120, check=True, env={**os.environ,
                                                       "THAW_SIM_BINARY": str(binary)})
    log.write_text(run.stdout)
    session = replay_session.load_session(trace, result=log)
    assert session.result["scheduler_stop"] == "finished"
    assert replay_session.final_row(session)["tick_after"] == 241
    assert sorted((action.tick, action.agent_id, action.name)
                  for action in session.commands) == [
        (tick, seat, name) for tick, name in
        ((2, "gather"), (19, "gather"), (36, "gather"), (53, "gather"),
         (70, "move_to")) for seat in (0, 1)]

    output = tmp_path / "sampled_export"
    runner_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    dataset_path = export_episode(
        trace=trace, result=log, metrics=None, sim_binary=binary,
        source_sim_sha256=replay_timeline.sha256_file(binary),
        viewer_binary=viewer, fps=6, out_dir=output,
        source_runner_commit=runner_commit)
    assert verify_export(dataset_path)["status"] == "verified"
    ticks = list(range(1, 242, 10))
    source = json.loads((output / "replay" / "report.json").read_text())
    views = json.loads((output / "views" / "report.json").read_text())
    assert source["passed"] and source["capture_ticks"] == ticks
    assert views["passed"] and views["capture_ticks"] == ticks
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=dataset_path,
                             video_backend="pyav")
    assert len(dataset) == 25 and dataset.meta.fps == 6
    assert [dataset.get_raw_item(i)["sim_tick"] for i in range(25)] == ticks
    for seat in (0, 1):
        messages = [json.loads(line) for line in
                    (output / "views" / f"seat_{seat}.jsonl").read_text().splitlines()]
        assert [row["tick"] for row in messages[1:]] == ticks
        assert all(row["obs"]["agent"]["id"] == seat and
                   "routes" not in row["obs"] for row in messages[1:])
        assert dataset[24][f"observation.images.seat_{seat}"].shape[-2:] == (480, 640)
        actual = {int(row["sim_tick"]): json.loads(row[f"action_events.seat_{seat}"])
                  for row in (dataset.get_raw_item(i) for i in range(25))}
        assert {tick: [(event["name"], event["landing_tick"]) for event in events]
                for tick, events in actual.items() if events} == {
            11: [("gather", 2)], 21: [("gather", 19)],
            41: [("gather", 36)], 61: [("gather", 53)],
            71: [("move_to", 70)],
        }


def _json(path, value):
    path.write_text(json.dumps(value, sort_keys=True) + "\n")


def _fixture(tmp_path, ticks=None):
    ticks = [1, 31] if ticks is None else ticks
    colors = {
        0: [(30, 60, 90), (180, 30, 30), (40, 90, 180), (210, 140, 50)],
        1: [(20, 170, 40), (120, 100, 190), (180, 90, 160), (60, 180, 170)],
    }
    trace = tmp_path / "trace.jsonl"
    header = {"record_type": "episode_header", "config": "fog_r60_1x",
              "tick_rate": 60, "seed": 7, "run_id": "synthetic-7",
              "architecture": "per-agent"}
    commands = [
        {"record_type": "step", "step": 1, "agent_id": 0,
         "action_name": "move_to", "tool_args_json": json.dumps({"target_zone": 3}),
         "dispatched": True, "tick_before": 0, "tick_after": 1,
         "tool_metadata": {"tick_before": 0, "tick_after": 1},
         "action_result": "queued"},
        {"record_type": "step", "step": 2, "agent_id": 1,
         "action_name": "send_message", "tool_args_json": json.dumps({"text": "route clear"}),
         "dispatched": True, "tick_before": 10, "tick_after": 11,
         "tool_metadata": {"tick_before": 10, "tick_after": 11},
         "action_result": "queued"},
    ]
    trace.write_text("".join(json.dumps(row) + "\n" for row in [header, *commands]))
    trace_hash = sha256_file(trace)
    sim_hash = "a" * 64

    snapshots = tmp_path / "snapshots"
    snapshots.mkdir()
    timeline = []
    states = []
    for tick in ticks:
        raw = msgpack.packb({"tick": tick, "entities": {}}, use_bin_type=True)
        (snapshots / f"tick_{tick:08d}.msgpack").write_bytes(raw)
        state = canonical_snapshot(raw)
        states.append(state)
        timeline.append({"tick": tick, "raw_sha256": hashlib.sha256(raw).hexdigest(),
                         "canonical_sha256": hashlib.sha256(state).hexdigest()})
    source_path = tmp_path / "source.json"
    _json(source_path, {"schema_version": 1, "passed": True, "timeline_equal": True,
                        "missing_capture_ticks": [], "capture_ticks": ticks,
                        "timeline": timeline, "seed": 7, "condition": "fog_r60_1x",
                        "source": {"tick_rate": 60,
                                   "artifacts": {"trace": {"sha256": trace_hash}},
                                   "sim_binary": {"sha256": sim_hash}}})

    seat_files = {}
    capture_reports = {}
    for seat in range(2):
        seat_file = tmp_path / f"seat_{seat}.jsonl"
        messages = [{"type": "hello", "seat": seat, "session_id": "synthetic"}]
        messages += [{"type": "view", "seq": index + 2, "tick": tick,
                      "obs": {"tick": tick, "visible_resources": []}}
                     for index, tick in enumerate(ticks)]
        seat_file.write_text("".join(json.dumps(row) + "\n" for row in messages))
        seat_files[seat] = seat_file
        prefix = bytearray()
        frame_reports = []
        for index, (tick, view) in enumerate(zip(ticks, messages[1:])):
            if index == 0:
                prefix.extend(json.dumps(messages[0], separators=(",", ":")).encode() + b"\n")
            prefix.extend(json.dumps(view, separators=(",", ":")).encode() + b"\n")
            png = tmp_path / f"seat_{seat}_tick_{tick}.png"
            pixels = np.empty((64, 64, 3), dtype=np.uint8)
            pixels[:, :, :] = colors[seat][index]
            image = Image.fromarray(pixels)
            image.save(png)
            frame_reports.append({
                "schema_version": 1, "passed": True, "seat": seat, "tick": tick,
                "seat_messages_sha256": sha256_file(seat_file),
                "seat_prefix_sha256": hashlib.sha256(prefix).hexdigest(),
                "selected_view_sha256": hashlib.sha256(
                    json.dumps(view, sort_keys=True).encode()).hexdigest(),
                "truth_overlays": False, "camera": "scientist_follow_snap",
                "projection": CAMERAS["scientist_follow_snap"]["projection"],
                "world_only": False,
                "viewer_binary_sha256": "b" * 64, "world": timeline[index],
                "frame": {"png": str(png), "png_sha256": sha256_file(png),
                          "pixel_sha256": hashlib.sha256(
                              image.convert("RGBA").tobytes()).hexdigest(),
                          "size": [64, 64]},
            })
        report = tmp_path / f"capture_{seat}.json"
        _json(report, {"schema_version": 1, "passed": True, "seat": seat,
                       "ticks": ticks, "interval_ticks": ticks[1] - ticks[0],
                       "frames": frame_reports})
        capture_reports[seat] = report

    views_path = tmp_path / "views.json"
    _json(views_path, {"schema_version": 1, "passed": True,
                       "source_report_sha256": sha256_file(source_path),
                       "source_trace_sha256": trace_hash, "source_sim_sha256": sim_hash,
                       "capture_ticks": ticks, "seat_ids": [0, 1], "seed": 7,
                       "condition": "fog_r60_1x",
                       "seat_files_sha256": {f"seat_{seat}.jsonl": sha256_file(path)
                                             for seat, path in seat_files.items()}})
    args = ["--trace", str(trace), "--source-report", str(source_path),
            "--view-report", str(views_path), "--snapshot-dir", str(snapshots),
            "--fps", str(60 // (ticks[1] - ticks[0]))]
    for seat in range(2):
        args.extend(["--view-file", f"{seat}={seat_files[seat]}",
                     "--capture-report", f"{seat}={capture_reports[seat]}"])
    return args, states, colors, capture_reports


def test_published_producer_round_trip_and_corruption_refusal(tmp_path):
    from lerobot.datasets import LeRobotDataset

    args, states, colors, capture_reports = _fixture(tmp_path)
    published = tmp_path / "published"
    assert main([*args, "--out-dir", str(published)]) == 0
    assert verify_export(published)["status"] == "verified"
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published,
                             video_backend="pyav")
    assert len(dataset) == 2 and dataset.meta.fps == 2
    manifest = json.loads((published / "thaw_export_manifest.json").read_text())
    assert manifest["input_lineage"]["source_report_sha256"] == sha256_file(
        tmp_path / "source.json")
    assert manifest["team_size"] == 2
    for index, tick in enumerate((1, 31)):
        row = dataset.get_raw_item(index)
        assert row["sim_tick"] == tick
        assert row["source_run_id"] == "synthetic-7"
        assert base64.b64decode(row["world_state_b64"]) == states[index]
        for seat in range(2):
            actions = json.loads(row[f"action_events.seat_{seat}"])
            messages = json.loads(row[f"message_events.seat_{seat}"])
            assert row[f"command_mask.seat_{seat}"] == int(bool(actions))
            if (index, seat) == (0, 0):
                assert [(item["name"], item["landing_tick"]) for item in actions] == [
                    ("move_to", 0)]
            elif (index, seat) == (1, 1):
                assert [(item["name"], item["landing_tick"]) for item in actions] == [
                    ("send_message", 10)]
                assert [item["landing_tick"] for item in messages] == [10]
            else:
                assert actions == [] and messages == []
            decoded = dataset[index][f"observation.images.seat_{seat}"]
            observed = decoded.mean(dim=(1, 2)).numpy() * 255
            assert np.max(np.abs(observed - colors[seat][index])) < 12

    # A changed source PNG must be refused before another publication.
    report = json.loads(capture_reports[0].read_text())
    with open(report["frames"][0]["frame"]["png"], "ab") as damaged:
        damaged.write(b"corrupt")
    refused = tmp_path / "refused"
    with pytest.raises(SystemExit) as blocked:
        main([*args, "--out-dir", str(refused)])
    assert blocked.value.code == 2
    assert not refused.exists()


def test_bounded_nonterminal_window_keeps_only_its_exact_actions(tmp_path):
    from lerobot.datasets import LeRobotDataset

    ticks = [23, 24, 25, 26]
    args, states, _, _ = _fixture(tmp_path, ticks=ticks)
    trace = tmp_path / "trace.jsonl"
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    rows[0]["messaging"] = "off"
    rows[2]["action_name"] = "move_to"
    rows[2]["tool_args_json"] = json.dumps({"target_zone": 2})
    rows.extend([
        {"record_type": "step", "step": 3, "agent_id": 0,
         "action_name": "gather", "tool_args_json": json.dumps({"resource_node": 7}),
         "dispatched": True, "tick_before": 25, "tick_after": 26,
         "tool_metadata": {"tick_before": 25, "tick_after": 26},
         "action_result": "queued"},
        {"record_type": "step", "step": 4, "agent_id": 1,
         "action_name": "move_to", "tool_args_json": json.dumps({"target_zone": 2}),
         "dispatched": True, "tick_before": 100, "tick_after": 101,
         "tool_metadata": {"tick_before": 100, "tick_after": 101},
         "action_result": "queued"},
    ])
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows))
    source_path = tmp_path / "source.json"
    source = json.loads(source_path.read_text())
    source["source"]["artifacts"]["trace"]["sha256"] = sha256_file(trace)
    _json(source_path, source)
    views_path = tmp_path / "views.json"
    views = json.loads(views_path.read_text())
    views["source_report_sha256"] = sha256_file(source_path)
    views["source_trace_sha256"] = sha256_file(trace)
    _json(views_path, views)

    published = tmp_path / "window"
    assert main([*args, "--bounded-window", "--out-dir", str(published)]) == 0
    assert verify_export(published)["status"] == "verified"
    manifest = json.loads((published / "thaw_export_manifest.json").read_text())
    assert manifest["input_lineage"]["capture_scope"] == "bounded_window"
    assert manifest["input_lineage"]["action_tick_range"] == [23, 26]
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published,
                             video_backend="pyav")
    assert len(dataset) == 4
    for index, tick in enumerate(ticks):
        item = dataset.get_raw_item(index)
        assert item["sim_tick"] == tick
        assert base64.b64decode(item["world_state_b64"]) == states[index]
        for seat in (0, 1):
            actions = json.loads(item[f"action_events.seat_{seat}"])
            assert [(action["landing_tick"], action["name"]) for action in actions] == (
                [(25, "gather")] if (tick, seat) == (25, 0) else [])
            assert item[f"command_mask.seat_{seat}"] == int(bool(actions))


def _message_fixture(tmp_path, *, ticks=None, observed_tick=20):
    """Extend the report-chain fixture with source-backed message lineage."""
    args, _, _, _ = _fixture(tmp_path, ticks=ticks)
    trace = tmp_path / "trace.jsonl"
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    config = Path(__file__).resolve().parents[2] / "episodes/fog_r60_1x.toml"
    config_hash = sha256_file(config)
    rows[0]["config_sha256"] = config_hash
    receipt = {"tick": 11, "target": {"Agent": 0}, "kind": "Note",
               "cost": 1, "status": "delivered", "delivered_to": [0]}
    rows[2]["message_receipts"] = [receipt]
    rows[2]["tool_metadata"]["message_receipts"] = [receipt]
    rows.append({"record_type": "step", "step": 3, "agent_id": 0,
                 "tick_before": observed_tick, "inbox_rendered": [[1, 11, 0]],
                 "dispatched": False})
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows))
    source_path = tmp_path / "source.json"
    source = json.loads(source_path.read_text())
    source["source"]["config"] = "fog_r60_1x"
    source["source"]["config_sha256"] = config_hash
    source["source"]["artifacts"]["trace"]["sha256"] = sha256_file(trace)
    _json(source_path, source)
    views_path = tmp_path / "views.json"
    views = json.loads(views_path.read_text())
    views["source_report_sha256"] = sha256_file(source_path)
    views["source_trace_sha256"] = sha256_file(trace)
    _json(views_path, views)
    return args


def _assert_message_rows(dataset, manifest, ticks):
    assert manifest["input_lineage"]["message_coverage"] == {
        "source": "original_trace",
        "event_counts": {"send": 1, "receipt": 1, "delivery": 1, "observed": 1},
        "send_commands_without_receipts": 0,
        "observed": "receipt_joined",
        "unverified_inbox_references": 0,
        "injected": "unavailable_without_spectator_recording",
    }
    events = {seat: [event for index in range(len(ticks))
                     for event in json.loads(dataset.get_raw_item(index)[
                         f"message_events.seat_{seat}"])] for seat in (0, 1)}
    assert [(event["kind"], event["event_tick"]) for event in events[1]] == [
        ("send", 10), ("receipt", 11)]
    assert [(event["kind"], event["event_tick"]) for event in events[0]] == [
        ("delivery", 11), ("observed", 20)]
    delivery, observed = events[0]
    assert (delivery["sender"], delivery["recipient"], delivery["seq"],
            delivery["receipt_seq"]) == (1, 0, 0, 0)
    assert (observed["sender"], observed["recipient"], observed["message_tick"],
            observed["seq"], observed["receipt_seq"]) == (1, 0, 11, 0, 0)


def test_message_lineage_survives_published_official_loader(tmp_path):
    """The pixel CI job runs this source-hashed synthetic report chain."""
    from lerobot.datasets import LeRobotDataset

    args = _message_fixture(tmp_path)
    published = tmp_path / "published"
    assert main([*args, "--out-dir", str(published)]) == 0
    assert verify_export(published)["status"] == "verified"
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published,
                             video_backend="pyav")
    manifest = json.loads((published / "thaw_export_manifest.json").read_text())
    _assert_message_rows(dataset, manifest, [1, 31])
    assert [dataset.get_raw_item(index)["sim_tick"] for index in range(2)] == [1, 31]


def test_bounded_message_window_retains_crossing_send_and_rejects_bad_join(
        tmp_path, capsys):
    """A pre-window send is context for its in-window delivery, not an action."""
    from lerobot.datasets import LeRobotDataset

    ticks = [11, 12, 13]
    args = _message_fixture(tmp_path, ticks=ticks, observed_tick=12)
    args[args.index("--fps") + 1] = "60"
    published = tmp_path / "message_window"
    assert main([*args, "--bounded-window", "--out-dir", str(published)]) == 0
    assert verify_export(published)["status"] == "verified"
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published,
                             video_backend="pyav")
    assert len(dataset) == 3
    first = dataset.get_raw_item(0)
    assert first["sim_tick"] == 11
    assert all(not json.loads(first[f"action_events.seat_{seat}"])
               for seat in (0, 1))
    sender = json.loads(first["message_events.seat_1"])
    recipient = json.loads(first["message_events.seat_0"])
    assert [(item["kind"], item["event_tick"]) for item in sender] == [
        ("send", 10), ("receipt", 11)]
    assert sender[0]["window_context"] is True
    assert "window_context" not in sender[1]
    assert [(item["kind"], item["event_tick"]) for item in recipient] == [
        ("delivery", 11)]
    assert [(item["kind"], item["event_tick"]) for item in json.loads(
        dataset.get_raw_item(1)["message_events.seat_0"])] == [("observed", 12)]

    trace = tmp_path / "trace.jsonl"
    trace_rows = [json.loads(line) for line in trace.read_text().splitlines()]
    trace_rows[-1]["inbox_rendered"] = [[1, 12, 0]]
    trace.write_text("".join(json.dumps(row) + "\n" for row in trace_rows))
    source_path = tmp_path / "source.json"
    source = json.loads(source_path.read_text())
    source["source"]["artifacts"]["trace"]["sha256"] = sha256_file(trace)
    _json(source_path, source)
    views_path = tmp_path / "views.json"
    views = json.loads(views_path.read_text())
    views["source_report_sha256"] = sha256_file(source_path)
    views["source_trace_sha256"] = sha256_file(trace)
    _json(views_path, views)
    with pytest.raises(SystemExit) as blocked:
        main([*args, "--bounded-window", "--out-dir", str(tmp_path / "bad_window")])
    assert blocked.value.code == 2
    assert "inbox reference has no verified source delivery" in capsys.readouterr().err

    trace_rows[2]["tick_before"] = 13
    trace_rows[2]["tick_after"] = 14
    trace_rows[2]["tool_metadata"].update(tick_before=13, tick_after=14)
    trace_rows[2]["message_receipts"][0]["tick"] = 14
    trace_rows[2]["tool_metadata"]["message_receipts"][0]["tick"] = 14
    trace_rows[-1]["inbox_rendered"] = []
    trace.write_text("".join(json.dumps(row) + "\n" for row in trace_rows))
    source["source"]["artifacts"]["trace"]["sha256"] = sha256_file(trace)
    _json(source_path, source)
    views["source_report_sha256"] = sha256_file(source_path)
    views["source_trace_sha256"] = sha256_file(trace)
    _json(views_path, views)
    with pytest.raises(SystemExit) as blocked:
        main([*args, "--bounded-window", "--out-dir", str(tmp_path / "late_window")])
    assert blocked.value.code == 2
    assert "message sent inside window resolves after final capture" in \
        capsys.readouterr().err

    trace_rows[2]["message_receipts"] = []
    trace_rows[2]["tool_metadata"]["message_receipts"] = []
    trace.write_text("".join(json.dumps(row) + "\n" for row in trace_rows))
    source["source"]["artifacts"]["trace"]["sha256"] = sha256_file(trace)
    _json(source_path, source)
    views["source_report_sha256"] = sha256_file(source_path)
    views["source_trace_sha256"] = sha256_file(trace)
    _json(views_path, views)
    with pytest.raises(SystemExit) as blocked:
        main([*args, "--bounded-window", "--out-dir", str(tmp_path / "unknown_window")])
    assert blocked.value.code == 2
    assert "send without trace-backed receipt" in capsys.readouterr().err


@pytest.mark.skipif(not (os.environ.get("THAW_SIM_BINARY") and
                         os.environ.get("THAW_VIEWER_BINARY")),
                    reason="set THAW_SIM_BINARY and THAW_VIEWER_BINARY for native P6 gate")
def test_free_message_episode_through_replay_native_capture_and_loader(tmp_path):
    """Free fake-provider source, exact replay, seat frames, and official loader."""
    from lerobot.datasets import LeRobotDataset

    from tools.seat import offline_capture, replay_timeline, replay_views

    root = Path(__file__).resolve().parents[2]
    binary = Path(os.environ["THAW_SIM_BINARY"]).resolve()
    viewer = Path(os.environ["THAW_VIEWER_BINARY"]).resolve()
    trace = tmp_path / "trace.jsonl"
    log = tmp_path / "log.txt"
    command = [sys.executable, "tools/baselines/llm_agent.py", "--provider", "fake",
               "--model", "openai.gpt-5.6-fake", "--config", "fog_r60_1x",
               "--seed", "7", "--synchronous", "--no-realtime",
               "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
               "--fake-policy", "heuristic-mem", "--max-steps", "4",
               "--step-log", str(trace), "--run-id", "p6-message-free/seed-7",
               "--per-agent-serial", "--messaging", "on",
               "--assigned-latency-ticks", "16", "--scripted-seat",
               "1:heuristic-comms", "--human-seat", "0", "--seat-bot",
               "heuristic-comms", "--seat-auto-wait", "off", "--seat-pace-tps",
               "0", "--final-snapshot", "on"]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True,
                            timeout=120, check=True)
    log.write_text(result.stdout)
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    sends = [row for row in rows if row.get("action_name") == "send_message"
             and row.get("dispatched")]
    assert len(sends) == 2
    send_tick = sends[0]["tick_before"]
    receipt_tick = sends[0]["tick_after"]
    assert all((row["tick_before"], row["tick_after"]) ==
               (send_tick, receipt_tick) for row in sends)
    assert receipt_tick == send_tick + 1
    last_landing = max(row["tick_before"] for row in rows
                       if row.get("dispatched"))
    ticks = list(range(send_tick, max(last_landing, receipt_tick + 1) + 1))
    assert len(ticks) >= 3
    replay_dir = tmp_path / "replay"
    assert replay_timeline.main([str(trace), "--result", str(log),
        "--sim-binary", str(binary), "--source-sim-sha256", sha256_file(binary),
        "--source-runner-commit", "free-message-fixture", "--capture-ticks",
        ",".join(map(str, ticks)), "--out-dir", str(replay_dir)]) == 0
    source = json.loads((replay_dir / "report.json").read_text())
    assert source["passed"] and source["capture_ticks"] == ticks
    canonical_by_tick = {item["tick"]: item["canonical_sha256"]
                         for item in source["timeline"]}
    views_dir = tmp_path / "views"
    assert replay_views.main(["--trace", str(trace), "--result", str(log),
        "--source-report", str(replay_dir / "report.json"), "--sim-binary",
        str(binary), "--seats", "0,1", "--ticks", ",".join(map(str, ticks)),
        "--out-dir", str(views_dir)]) == 0
    view_report = json.loads((views_dir / "report.json").read_text())
    assert view_report["passed"] and view_report["capture_ticks"] == ticks
    captures = {}
    for seat in (0, 1):
        seat_file = views_dir / f"seat_{seat}.jsonl"
        messages = [json.loads(line) for line in seat_file.read_text().splitlines()]
        assert all(row["obs"]["agent"]["id"] == seat for row in messages[1:])
        assert all("routes" not in row["obs"] for row in messages[1:])
        report = offline_capture.capture_series(
            seat_messages=seat_file, snapshot_dir=replay_dir / "snapshots",
            viewer_binary=viewer, seat=seat, ticks=ticks, interval=1,
            size=(640, 480), out_dir=tmp_path / f"capture_{seat}")
        assert report["passed"] and [row["tick"] for row in report["frames"]] == ticks
        captures[seat] = tmp_path / f"capture_{seat}" / "report.json"
    original = (replay_dir / "snapshots" / f"tick_{send_tick:08d}.msgpack").read_bytes()
    altered = msgpack.unpackb(original, raw=False, strict_map_key=False)
    # Use seat zero's own projection for the negative, regardless of seat one.
    zero_view = [json.loads(line) for line in
                 (views_dir / "seat_0.jsonl").read_text().splitlines()][1]
    visible = {row["route_id"] for row in zero_view["obs"]["visible_routes"]}
    hidden = next(route for route in altered["entities"]["routes"]
                  if route["components"]["route_id"] not in visible)
    hidden["components"]["terrain"] = "Flooded"
    hidden["components"]["traversable"] = False
    hidden["components"]["thaw_state"]["level"] = 1.0
    changed = tmp_path / "hidden_changed.msgpack"
    changed.write_bytes(msgpack.packb(altered, use_bin_type=True))
    negative = offline_capture.capture(
        seat_messages=views_dir / "seat_0.jsonl",
        world_snapshot=replay_dir / "snapshots" / f"tick_{send_tick:08d}.msgpack",
        viewer_binary=viewer, seat=0, tick=send_tick, size=(640, 480),
        out_dir=tmp_path / "hidden_negative", alternate_hidden_snapshot=changed)
    control = negative["hidden_route_control"]
    assert negative["passed"] and control["pixels_equal"]
    assert control["changed_hidden_routes"] == [hidden["components"]["route_id"]]
    assert control["seat_prefix_sha256"] == negative["seat_prefix_sha256"]
    assert hidden["components"]["route_id"] not in visible
    assert control["alternate_world"]["canonical_sha256"] != \
        negative["world"]["canonical_sha256"]
    args = ["--trace", str(trace), "--source-report", str(replay_dir / "report.json"),
            "--view-report", str(views_dir / "report.json"),
            "--snapshot-dir", str(replay_dir / "snapshots"), "--fps", "2"]
    for seat in (0, 1):
        args.extend(["--view-file", f"{seat}={views_dir / f'seat_{seat}.jsonl'}",
                     "--capture-report", f"{seat}={captures[seat]}"])
    published = tmp_path / "published"
    assert main([*args, "--out-dir", str(published)]) == 0
    assert verify_export(published)["status"] == "verified"
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published,
                             video_backend="pyav")
    assert [dataset.get_raw_item(index)["sim_tick"] for index in range(len(ticks))] == ticks
    manifest = json.loads((published / "thaw_export_manifest.json").read_text())
    assert manifest["input_lineage"]["message_coverage"]["event_counts"] == {
        "send": 2, "receipt": 2, "delivery": 2, "observed": 2}
    assert manifest["input_lineage"]["message_coverage"]["observed"] == \
        "receipt_joined"
    assert manifest["input_lineage"]["message_coverage"][
        "unverified_inbox_references"] == 0
    assert manifest["input_lineage"]["source_report_sha256"] == sha256_file(
        replay_dir / "report.json")
    for index, tick in enumerate(ticks):
        row = dataset.get_raw_item(index)
        assert row["world_state_sha256"] == canonical_by_tick[tick]
        for seat in (0, 1):
            assert row[f"command_mask.seat_{seat}"] == int(bool(json.loads(
                row[f"action_events.seat_{seat}"])))
            events = json.loads(row[f"message_events.seat_{seat}"])
            assert all(event["event_tick"] <= tick for event in events)
            assert dataset[index][f"observation.images.seat_{seat}"].shape[-2:] == \
                (480, 640)
    assert [len(json.loads(dataset.get_raw_item(index)["message_events.seat_0"]))
            for index in range(len(ticks))] == [1, 3] + [0] * (len(ticks) - 2)
    assert [len(json.loads(dataset.get_raw_item(index)["message_events.seat_1"]))
            for index in range(len(ticks))] == [1, 3] + [0] * (len(ticks) - 2)
    for seat in (0, 1):
        messages = [event for index in range(len(ticks)) for event in json.loads(
            dataset.get_raw_item(index)[f"message_events.seat_{seat}"])]
        assert sorted((event["kind"], event["event_tick"]) for event in messages) == sorted([
            ("send", send_tick), ("receipt", receipt_tick),
            ("delivery", receipt_tick), ("observed", receipt_tick)])
        delivery = next(event for event in messages if event["kind"] == "delivery")
        observed = next(event for event in messages if event["kind"] == "observed")
        assert delivery["recipient"] == observed["recipient"] == seat
        assert observed["message_tick"] == receipt_tick
        assert observed["seq"] == delivery["seq"]

"""Free null-pair source joins through the official LeRobot writer and loader."""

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
from tools.pixel.lerobot_schema import EGO_CAMERA, LEGACY_CAMERA, sha256_file
from tools.pixel.null_pair_export import publish_null_pair, verify_pair
from tools.pixel.export_counterfactual_pair import (
    PairExportError, _check_pair_camera, _first_rgb_difference, _rgb_frames,
    _validated_snapshots, _validated_views, export_pair,
)
from tools.seat import null_frame_gate, offline_capture, replay_views


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True) + "\n")


def _fixture(tmp_path: Path, ticks: tuple[int, ...] = (2,),
             camera: str = "follow") -> tuple[dict, bytes, bytes]:
    """A small report chain; the separate opt-in test uses the native renderer."""
    branch_tick, seat_ids = 1, (0, 1)
    trace = tmp_path / "trace.jsonl"
    header = {"record_type": "episode_header", "config": "fog_r60_1x",
              "seed": 7, "tick_rate": 60, "architecture": "per-agent",
              "run_id": "free-null-source"}
    command = {"record_type": "step", "step": 1, "agent_id": 0,
               "action_name": "move_to", "tool_args_json": json.dumps({"target_zone": 3}),
               "dispatched": True, "tick_before": 0, "tick_after": 1,
               "tool_metadata": {"tick_before": 0, "tick_after": 1}}
    trace.write_text("".join(json.dumps(row) + "\n" for row in (header, command)))
    raw_branch = msgpack.packb({"tick": branch_tick, "entities": {}}, use_bin_type=True)
    raw_source = msgpack.packb({"tick": ticks[0], "entities": {}}, use_bin_type=True)
    raw_pair = msgpack.packb({"entities": {}, "tick": ticks[0]}, use_bin_type=True)
    assert raw_source != raw_pair and canonical_snapshot(raw_source) == canonical_snapshot(raw_pair)

    def state_row(at: int, raw: bytes) -> dict:
        return {"tick": at, "raw_sha256": _sha(raw),
                "canonical_sha256": _sha(canonical_snapshot(raw))}

    source_rows = [state_row(branch_tick, raw_branch)]
    pair_rows = [state_row(branch_tick, raw_branch)]
    for tick in range(branch_tick + 1, ticks[-1] + 1):
        source_rows.append(state_row(
            tick, msgpack.packb({"tick": tick, "entities": {}}, use_bin_type=True)))
        pair_rows.append(state_row(
            tick, msgpack.packb({"entities": {}, "tick": tick}, use_bin_type=True)))
    source = {"schema_version": 1, "passed": True, "timeline_equal": True,
              "raw_snapshot_hashes_equal": True, "missing_capture_ticks": [],
              "capture_ticks": list(ticks), "timeline": source_rows,
              "condition": "fog_r60_1x", "seed": 7,
              "source": {"tick_rate": 60,
                         "artifacts": {"trace": {"sha256": sha256_file(trace)}},
                         "sim_binary": {"sha256": "a" * 64}}}
    source_path = tmp_path / "source.json"
    _json(source_path, source)
    seat_files = {}
    messages = {}
    for seat in seat_ids:
        rows = [{"type": "hello", "seat": seat, "session_id": "free-null"}]
        rows.extend({"type": "view", "seq": tick, "tick": tick,
                     "obs": {"tick": tick, "agent": {"id": seat},
                             "visible_routes": []}} for tick in ticks)
        path = tmp_path / "views" / f"seat_{seat}.jsonl"
        path.parent.mkdir(exist_ok=True)
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        seat_files[seat] = path
        messages[seat] = rows
    views = {"schema_version": 1, "passed": True,
             "condition": "fog_r60_1x", "seed": 7,
             "source_report_sha256": sha256_file(source_path),
             "source_trace_sha256": sha256_file(trace),
             "source_sim_sha256": "a" * 64,
             "projection_sources_sha256": replay_views.projection_source_hashes(),
             "capture_ticks": list(ticks), "seat_ids": list(seat_ids),
             "seat_files_sha256": {path.name: sha256_file(path)
                                   for path in seat_files.values()}}
    view_path = tmp_path / "views" / "report.json"
    _json(view_path, views)
    retained = {"capture_ticks": list(ticks)}
    for branch in ("control", "null_repeat"):
        retained[branch] = {}
        for tick in ticks:
            raw = msgpack.packb({"entities": {}, "tick": tick}, use_bin_type=True)
            snapshot = tmp_path / "snapshots" / branch / f"tick_{tick:08d}.msgpack"
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_bytes(raw)
            retained[branch][str(tick)] = {
                "path": str(snapshot), "raw_sha256": _sha(raw),
                "canonical_sha256": _sha(canonical_snapshot(raw))}
    pair_id = "free-null-pixel"
    pair = {"schema_version": 1, "passed": True, "null_equal_raw_bytes": True,
            "lineage": {"pair_id": pair_id, "source": source["source"],
                        "seed": 7, "branch_tick": branch_tick,
                        "branch_snapshot_sha256": _sha(raw_branch),
                        "schedule_sha256": _sha(json.dumps([], sort_keys=True).encode()),
                        "source_replay": {
                            "kind": "verified_start_snapshot",
                            "report_sha256": sha256_file(source_path),
                            "condition": "fog_r60_1x", "branch_tick": branch_tick,
                            "branch_raw_sha256": _sha(raw_branch),
                            "branch_canonical_sha256": source_rows[0]["canonical_sha256"]}},
            "null": {"control": pair_rows, "repeat": pair_rows},
            "retained_null_snapshots": retained}
    pair_path = tmp_path / "pair.json"
    _json(pair_path, pair)
    gate_reports = {}
    for seat in seat_ids:
        gate_reports[seat] = []
        for tick in ticks:
            prefix, selected = offline_capture.seat_prefix(
                seat_files[seat], seat=seat, tick=tick)
            gate_dir = tmp_path / "gates" / f"seat_{seat}" / f"tick_{tick:08d}"
            captures = {}
            raw = msgpack.packb({"entities": {}, "tick": tick}, use_bin_type=True)
            for branch in ("control", "null_repeat"):
                frame = gate_dir / branch / "frame.png"
                frame.parent.mkdir(parents=True)
                image = Image.fromarray(np.full(
                    (64, 64, 3), (35 + seat * 85 + (tick - 2) * 10, 100, 160),
                    dtype=np.uint8))
                image.save(frame)
                record = {
                    "schema_version": 1, "passed": True, "seat": seat, "tick": tick,
                    "seat_messages_sha256": sha256_file(seat_files[seat]),
                    "seat_prefix_sha256": _sha(prefix),
                    "selected_view_sha256": _sha(json.dumps(selected, sort_keys=True).encode()),
                    "truth_overlays": False, **offline_capture.camera_record(camera),
                    "viewer_binary_sha256": "b" * 64,
                    "world": {"raw_sha256": _sha(raw),
                              "canonical_sha256": _sha(canonical_snapshot(raw))},
                    "frame": {"png": str(frame), "png_sha256": sha256_file(frame),
                              "pixel_sha256": _sha(image.convert("RGBA").tobytes()),
                              "size": [64, 64]},
                }
                capture_path = gate_dir / branch / "report.json"
                _json(capture_path, record)
                captures[branch] = {
                    "report_sha256": sha256_file(capture_path),
                    "world": record["world"], "frame": record["frame"],
                    "seat_prefix_sha256": record["seat_prefix_sha256"],
                    "truth_overlays": False, "camera": record["camera"],
                }
            checked = null_frame_gate.check_inputs(
                pair_report=pair_path, source_report=source_path,
                view_report=view_path, trace=trace,
                seat_messages=seat_files[seat], seat=seat, tick=tick)
            checked.pop("snapshots")
            gate_path = gate_dir / "report.json"
            _json(gate_path, {**checked, "schema_version": 1,
                              "passed": True, "pixels_equal": True,
                              "viewer_binary_sha256": "b" * 64,
                              **offline_capture.camera_record(camera),
                              "captures": captures})
            gate_reports[seat].append(gate_path)
        if len(ticks) == 1:
            gate_reports[seat] = gate_reports[seat][0]
    inputs = {"trace": trace, "source_report": source_path,
              "view_report": view_path, "view_files": seat_files,
              "gate_reports": gate_reports, "pair_report": pair_path,
              "fps": 2 if len(ticks) == 1 else 60,
              "out_dir": tmp_path / "published"}
    return inputs, raw_source, raw_pair


def test_null_pair_through_producer_and_official_loader(tmp_path):
    from lerobot.datasets import LeRobotDataset

    inputs, raw_source, raw_pair = _fixture(tmp_path)
    result = publish_null_pair(**inputs)
    assert result["status"] == "verified_dataset_pair" and result["seats"] == [0, 1]
    assert verify_pair(inputs["out_dir"], pair_id="free-null-pixel",
                       ticks=[2], seats=[0, 1]) == result
    assert _sha(raw_source) != _sha(raw_pair)
    for branch in ("control", "null_repeat"):
        root = inputs["out_dir"] / branch
        dataset = LeRobotDataset(repo_id="thaw/p6-local", root=root, video_backend="pyav")
        row = dataset.get_raw_item(0)
        assert row["sim_tick"] == 2 and row["branch_id"] == f"free-null-pixel:{branch}"
        assert row["source_run_id"] == "free-null-source"
        assert base64.b64decode(row["world_state_b64"]) == canonical_snapshot(raw_pair)
        assert row["command_mask.seat_0"] == 1
        assert row["command_mask.seat_1"] == 0
        assert [(event["name"], event["landing_tick"]) for event in
                json.loads(row["action_events.seat_0"])] == [("move_to", 0)]
        assert json.loads(row["action_events.seat_1"]) == []
        manifest = json.loads((root / "thaw_export_manifest.json").read_text())
        assert manifest["pair_lineage"] == {"pair_id": "free-null-pixel",
                                             "branch": branch, "branch_tick": 1}
        assert manifest["uncompressed_frame_sha256"][0][0] != \
            manifest["uncompressed_frame_sha256"][0][1]
        for seat, expected_red in ((0, 35), (1, 120)):
            image = dataset[0][f"observation.images.seat_{seat}"].numpy()
            assert abs(float(image[0].mean()) * 255 - expected_red) < 5


def test_ego_null_pair_records_its_camera_in_both_manifests(tmp_path):
    inputs, _, _ = _fixture(tmp_path, camera="ego")
    publish_null_pair(**inputs)
    for branch in ("control", "null_repeat"):
        manifest = json.loads((inputs["out_dir"] / branch /
                               "thaw_export_manifest.json").read_text())
        assert manifest["camera"] == manifest["input_lineage"]["camera"] == EGO_CAMERA
        assert manifest["projection"]["type"] == "perspective"
        assert manifest["world_only"] is True


def test_null_pair_refuses_a_capture_from_another_camera(tmp_path):
    inputs, _, _ = _fixture(tmp_path)
    gate_path = inputs["gate_reports"][1]
    capture_path = gate_path.parent / "null_repeat" / "report.json"
    capture = json.loads(capture_path.read_text())
    capture.update(offline_capture.camera_record("ego"))
    _json(capture_path, capture)
    gate = json.loads(gate_path.read_text())
    gate["captures"]["null_repeat"]["report_sha256"] = sha256_file(capture_path)
    _json(gate_path, gate)
    with pytest.raises(ValueError, match="capture differs from gate"):
        publish_null_pair(**inputs)
    gate["captures"]["null_repeat"]["camera"] = EGO_CAMERA
    gate.update(offline_capture.camera_record("ego"))
    _json(gate_path, gate)
    with pytest.raises(ValueError, match="capture differs from gate|one capture camera"):
        publish_null_pair(**inputs)
    assert not inputs["out_dir"].exists()


def test_pair_camera_check_refuses_an_unknown_or_mixed_camera():
    ego = offline_capture.camera_record("ego")
    follow = offline_capture.camera_record("follow")
    good = {"control": {**ego, "frames": [dict(ego), dict(ego)]},
            "intervention": {**ego, "frames": [dict(ego)]}}
    _check_pair_camera(good, "ego")
    with pytest.raises(PairExportError, match="ego camera"):
        _check_pair_camera({**good, "null_repeat": {**ego, "frames": [follow]}}, "ego")
    with pytest.raises(PairExportError, match="follow camera"):
        _check_pair_camera(good, "follow")
    with pytest.raises(ValueError, match="unknown capture camera mode"):
        _check_pair_camera(good, "orbit")
    with pytest.raises(PairExportError, match="unknown capture camera mode"):
        export_pair(pair_report=Path("missing"), source_report=Path("missing"),
                    view_report=Path("missing"), trace=Path("missing"),
                    source_seat_file=Path("missing"), viewer_binary=Path("missing"),
                    out_dir=Path("missing"), camera="orbit")


def test_null_frame_gate_refuses_an_unknown_camera(tmp_path):
    with pytest.raises(null_frame_gate.NullFrameError, match="unknown capture camera"):
        null_frame_gate.render(
            pair_report=tmp_path / "missing", source_report=tmp_path / "missing",
            view_report=tmp_path / "missing", trace=tmp_path / "missing",
            seat_messages=tmp_path / "missing", viewer_binary=tmp_path / "missing",
            seat=0, tick=1, size=(640, 480), out_dir=tmp_path / "out", camera="orbit")


def test_null_pair_refuses_changed_retained_snapshot(tmp_path):
    inputs, _, _ = _fixture(tmp_path)
    pair = json.loads(inputs["pair_report"].read_text())
    snapshot = Path(pair["retained_null_snapshots"]["null_repeat"]["2"]["path"])
    snapshot.write_bytes(b"changed")
    with pytest.raises((ValueError, RuntimeError), match="retained snapshot differs"):
        publish_null_pair(**inputs)
    assert not inputs["out_dir"].exists()


def test_null_pair_refuses_mismatched_gate_link(tmp_path):
    inputs, _, _ = _fixture(tmp_path)
    gate_path = inputs["gate_reports"][1]
    gate = json.loads(gate_path.read_text())
    gate["pair_id"] = "other-pair"
    _json(gate_path, gate)
    with pytest.raises(ValueError, match="rendered gate differs"):
        publish_null_pair(**inputs)
    assert not inputs["out_dir"].exists()


def test_published_pair_refuses_changed_branch_link(tmp_path):
    inputs, _, _ = _fixture(tmp_path)
    publish_null_pair(**inputs)
    manifest_path = inputs["out_dir"] / "null_repeat" / "thaw_export_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["pair_lineage"]["pair_id"] = "other-pair"
    _json(manifest_path, manifest)
    with pytest.raises(ValueError, match="null pair ID, branch or tick differs"):
        verify_pair(inputs["out_dir"], pair_id="free-null-pixel", ticks=[2], seats=[0, 1])
    manifest["pair_lineage"]["pair_id"] = "free-null-pixel"
    manifest["pair_lineage"]["branch_tick"] = 0
    _json(manifest_path, manifest)
    with pytest.raises(ValueError, match="null pair branch tick differs"):
        verify_pair(inputs["out_dir"], pair_id="free-null-pixel", ticks=[2], seats=[0, 1])


def test_three_tick_null_trajectory_through_official_loader(tmp_path):
    from lerobot.datasets import LeRobotDataset

    inputs, _, _ = _fixture(tmp_path, ticks=(2, 3, 4))
    result = publish_null_pair(**inputs)
    assert result["ticks"] == [2, 3, 4]
    assert verify_pair(inputs["out_dir"], pair_id="free-null-pixel",
                       ticks=[2, 3, 4], seats=[0, 1]) == result
    for branch in ("control", "null_repeat"):
        manifest = json.loads((inputs["out_dir"] / branch /
                               "thaw_export_manifest.json").read_text())
        for seat in (0, 1):
            series_path = Path(manifest["input_lineage"]["capture_reports"][str(seat)]["path"])
            assert series_path.is_file()
            assert json.loads(series_path.read_text())["ticks"] == [2, 3, 4]
        dataset = LeRobotDataset(repo_id="thaw/p6-local",
                                 root=inputs["out_dir"] / branch, video_backend="pyav")
        assert len(dataset) == 3
        for index, tick in enumerate((2, 3, 4)):
            row = dataset.get_raw_item(index)
            assert row["sim_tick"] == tick
            assert row["branch_id"] == f"free-null-pixel:{branch}"
            assert [event["landing_tick"] for event in json.loads(
                row["action_events.seat_0"])] == ([0] if index == 0 else [])
            assert json.loads(row["action_events.seat_1"]) == []
            assert base64.b64decode(row["world_state_b64"]) == canonical_snapshot(
                Path(json.loads(inputs["pair_report"].read_text())[
                    "retained_null_snapshots"][branch][str(tick)]["path"]).read_bytes())
            for seat in (0, 1):
                assert row[f"command_mask.seat_{seat}"] == int(index == 0 and seat == 0)
                expected_red = 35 + seat * 85 + index * 10
                image = dataset[index][f"observation.images.seat_{seat}"].numpy()
                assert abs(float(image[0].mean()) * 255 - expected_red) < 5


def test_multi_tick_null_pair_refuses_missing_seat_gate(tmp_path):
    inputs, _, _ = _fixture(tmp_path, ticks=(2, 3, 4))
    inputs["gate_reports"][1].pop()
    with pytest.raises(ValueError, match="one rendered gate per capture tick"):
        publish_null_pair(**inputs)
    assert not inputs["out_dir"].exists()


def test_multi_tick_null_pair_refuses_changed_middle_frame(tmp_path):
    inputs, _, _ = _fixture(tmp_path, ticks=(2, 3, 4))
    gate_path = inputs["gate_reports"][1][1]
    capture = json.loads((gate_path.parent / "control" / "report.json").read_text())
    Image.new("RGB", (64, 64), color=(255, 0, 0)).save(capture["frame"]["png"])
    with pytest.raises(ValueError, match="seat 1 tick 3 PNG differs"):
        publish_null_pair(**inputs)
    assert not inputs["out_dir"].exists()


def test_changed_pair_joins_filtered_seat_and_canonical_snapshot_series(tmp_path):
    ticks = [20, 21, 22, 23]
    branches = ("control", "null_repeat", "intervention")
    retained, timelines, views = {}, {}, {}
    for branch in branches:
        retained[branch], timelines[branch], views[branch] = {}, [], []
        for tick in ticks:
            changed = branch == "intervention" and tick >= 22
            raw = msgpack.packb({"tick": tick, "changed": changed}, use_bin_type=True)
            path = tmp_path / branch / f"tick_{tick:08d}.msgpack"
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(raw)
            row = {"tick": tick, "raw_sha256": _sha(raw),
                   "canonical_sha256": _sha(canonical_snapshot(raw))}
            timelines[branch].append(row)
            retained[branch][str(tick)] = {"path": str(path), **row}
            if tick > ticks[0]:
                views[branch].append({"tick": tick, "obs": {
                    "tick": tick, "agent": {"id": 0}, "visible_routes": [],
                    "changed": changed}})
    _validated_views(views, branches, ticks, seat=0, dispatch_tick=21, first_view=22)
    paths, raw, canonical = _validated_snapshots(retained, timelines, branches, ticks)
    assert paths["intervention"][22].name == "tick_00000022.msgpack"
    assert raw["control"][21] == raw["intervention"][21]
    assert canonical["control"][22] != canonical["intervention"][22]

    wrong_path = tmp_path / "intervention" / "alternate.msgpack"
    wrong_path.write_bytes(raw["intervention"][22])
    retained["intervention"]["22"]["path"] = str(wrong_path)
    with pytest.raises(PairExportError, match="rendered series path"):
        _validated_snapshots(retained, timelines, branches, ticks)
    retained["intervention"]["22"]["path"] = str(paths["intervention"][22])

    views["intervention"][1]["obs"]["agent"]["id"] = 1
    with pytest.raises(PairExportError, match="misattributed"):
        _validated_views(views, branches, ticks, seat=0, dispatch_tick=21,
                         first_view=22)


def test_pair_pixel_difference_uses_exported_rgb_not_rgba(tmp_path):
    captures = []
    for index, alpha in enumerate((255, 40)):
        path = tmp_path / f"alpha_{index}.png"
        Image.new("RGBA", (2, 2), (20, 40, 60, alpha)).save(path)
        captures.append({"frame": {"png": str(path)}})
    left, right = (_rgb_frames([capture])[0] for capture in captures)
    assert _sha(Image.open(captures[0]["frame"]["png"]).tobytes()) != \
        _sha(Image.open(captures[1]["frame"]["png"]).tobytes())
    assert _first_rgb_difference([left], [right], [22]) is None
    assert np.array_equal(left, right)
    assert left.shape == (2, 2, 3)
    right[0, 0, 0] += 1
    assert _first_rgb_difference([left], [right], [22]) == 22


@pytest.mark.skipif(not os.environ.get("THAW_SIM_BINARY") or
                    not os.environ.get("THAW_VIEWER_BINARY"),
                    reason="set free sim and native viewer binaries")
@pytest.mark.parametrize("camera", ("follow", "ego"))
def test_native_rendered_null_pair_publishes_both_branches(tmp_path, camera):
    """The opt-in path uses the actual replay, filtered view and native renderer."""
    from lerobot.datasets import LeRobotDataset

    from tools.seat import counterfactual_pair, replay_session, replay_timeline
    from tools.seat.test_replay_session import COMMS, SEAT, _run

    trace, log, _ = _run(tmp_path, tag="pixel_null", seed=7, max_steps=4,
                         extra_args=(*COMMS, *SEAT, "--final-snapshot", "on"))
    session = replay_session.load_session(trace, result=log)
    branch_tick = max(command.tick for command in session.commands) + 1
    ticks = [branch_tick + offset for offset in (1, 2, 3)]
    assert all(command.tick < branch_tick for command in session.commands)
    sim_binary = Path(os.environ["THAW_SIM_BINARY"])
    sim_sha = sha256_file(sim_binary)
    branch_bundle = tmp_path / "branch_source"
    assert replay_timeline.main([
        str(trace), "--result", str(log), "--sim-binary", str(sim_binary),
        "--source-sim-sha256", sim_sha,
        "--source-runner-commit", "free-null-dataset-fixture",
        "--capture-ticks", str(branch_tick), "--out-dir", str(branch_bundle)]) == 0
    source_bundle = tmp_path / "source"
    assert replay_timeline.main([
        str(trace), "--result", str(log), "--sim-binary", str(sim_binary),
        "--source-sim-sha256", sim_sha,
        "--source-runner-commit", "free-null-dataset-fixture",
        "--capture-ticks", ",".join(map(str, ticks)),
        "--out-dir", str(source_bundle)]) == 0
    source_path = source_bundle / "report.json"
    source = json.loads(source_path.read_text())
    branch_snapshot = (branch_bundle / "snapshots" /
                       f"tick_{branch_tick:08d}.msgpack").read_bytes()
    pair = counterfactual_pair.run_pair(
        config=session.header["config"], seed=session.header["seed"],
        tick_rate=session.header["tick_rate"], snapshot=branch_snapshot,
        schedule=[], end_tick=ticks[-1], sim_binary=sim_binary,
        source=source["source"], controller_version="empty-tail-v1",
        pair_id="free-native-null-dataset", source_replay_report=source_path,
        snapshot_dir=tmp_path / "null_snapshots", capture_ticks=set(ticks))
    assert pair["passed"]
    pair_path = tmp_path / "pair.json"
    _json(pair_path, pair)
    view_dir = tmp_path / "views"
    assert replay_views.main([
        "--trace", str(trace), "--result", str(log),
        "--source-report", str(source_path), "--sim-binary", str(sim_binary),
        "--seats", "0,1", "--ticks", ",".join(map(str, ticks)),
        "--out-dir", str(view_dir)]) == 0
    gate_reports = {}
    view_files = {}
    for seat in (0, 1):
        view_file = view_dir / f"seat_{seat}.jsonl"
        view_files[seat] = view_file
        gate_reports[seat] = []
        for tick in ticks:
            gate_dir = tmp_path / "gates" / f"seat_{seat}" / f"tick_{tick:08d}"
            gate = null_frame_gate.render(
                pair_report=pair_path, source_report=source_path,
                view_report=view_dir / "report.json", trace=trace,
                seat_messages=view_file,
                viewer_binary=Path(os.environ["THAW_VIEWER_BINARY"]),
                seat=seat, tick=tick, size=(640, 480), out_dir=gate_dir,
                camera=camera)
            assert gate["passed"] and gate["pixels_equal"]
            assert gate["camera"] == offline_capture.camera_record(camera)["camera"]
            gate_reports[seat].append(gate_dir / "report.json")
    published = tmp_path / "published"
    result = publish_null_pair(
        trace=trace, source_report=source_path,
        view_report=view_dir / "report.json", view_files=view_files,
        gate_reports=gate_reports, pair_report=pair_path,
        fps=session.header["tick_rate"], out_dir=published)
    assert result["status"] == "verified_dataset_pair" and result["ticks"] == ticks
    rows = {}
    for branch in ("control", "null_repeat"):
        dataset = LeRobotDataset(repo_id="thaw/p6-local", root=published / branch,
                                 video_backend="pyav")
        manifest = json.loads((published / branch /
                               "thaw_export_manifest.json").read_text())
        assert manifest["camera"] == offline_capture.camera_record(camera)["camera"]
        rows[branch] = []
        assert len(dataset) == len(ticks)
        for index, tick in enumerate(ticks):
            row = dataset.get_raw_item(index)
            rows[branch].append(row)
            assert row["sim_tick"] == tick
            assert row["branch_id"] == f"free-native-null-dataset:{branch}"
            assert row["source_run_id"] == session.header["run_id"]
            assert base64.b64decode(row["world_state_b64"]) == canonical_snapshot(
                Path(pair["retained_null_snapshots"][branch][str(tick)]["path"]).read_bytes())
            for seat in (0, 1):
                actions = json.loads(row[f"action_events.seat_{seat}"])
                expected = [command.name for command in session.commands
                            if command.agent_id == seat] if index == 0 else []
                assert [action["name"] for action in actions] == expected
                assert row[f"command_mask.seat_{seat}"] == int(bool(expected))
                assert all(action["landing_tick"] < branch_tick for action in actions)
                assert dataset[index][f"observation.images.seat_{seat}"].shape == (3, 480, 640)
    for field in ("sim_tick", "seed", "condition_id", "source_run_id",
                  "world_state_b64", "world_state_sha256",
                  "action_events.seat_0", "action_events.seat_1"):
        assert [row[field] for row in rows["control"]] == [
            row[field] for row in rows["null_repeat"]]


@pytest.mark.skipif(not os.environ.get("THAW_SIM_BINARY") or
                    not os.environ.get("THAW_VIEWER_BINARY"),
                    reason="set free sim and native viewer binaries")
@pytest.mark.parametrize("camera", ("follow", "ego"))
@pytest.mark.parametrize("action_kind", ("move", "gather"))
def test_modern_counterfactual_pair_publishes_changed_seat_clip(
        tmp_path, action_kind, camera):
    """A complete free run supplies a strict branch and two loader-checked clips."""
    from lerobot.datasets import LeRobotDataset
    from tools.seat import counterfactual_pair, replay_session, replay_timeline

    branch_tick = 1 if action_kind == "gather" else 20
    dispatch_tick = branch_tick + 1
    changed_tick = dispatch_tick + 1
    end_tick = changed_tick + int(os.environ.get("THAW_PROBE_TAIL", "1"))
    capture_ticks = list(range(branch_tick, end_tick + 1))
    root = Path(__file__).resolve().parents[2]
    binary = Path(os.environ["THAW_SIM_BINARY"]).resolve()
    viewer = Path(os.environ["THAW_VIEWER_BINARY"]).resolve()
    trace = tmp_path / "trace.jsonl"
    result_path = tmp_path / "result.log"
    if action_kind == "gather":
        scripted = {"agents": {
            str(seat): [{"output": [{
                "type": "function_call", "id": f"fc-{seat}",
                "call_id": f"c{seat}", "name": "advance_ticks",
                "arguments": json.dumps({"ticks": 24, "agent_id": seat}),
            }]}] for seat in (0, 1)}}
        script_path = tmp_path / "idle_source.json"
        _json(script_path, scripted)
        fake_policy = f"scripted:{script_path}"
    else:
        fake_policy = "heuristic-mem"
    command = [sys.executable, "tools/baselines/llm_agent.py", "--provider", "fake",
               "--model", "openai.gpt-5.6-fake", "--config", "pixel_generated_full_24",
               "--seed", "6055849967912820470", "--synchronous", "--no-realtime",
               "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
               "--fake-policy", fake_policy, "--max-steps", "0",
               "--step-log", str(trace), "--run-id", f"pixel-free/{action_kind}-pair",
               "--per-agent-serial", "--messaging", "off",
               "--assigned-latency-ticks", "1", "--final-snapshot", "on"]
    run = subprocess.run(command, cwd=root, capture_output=True, text=True,
                         timeout=120, check=True)
    result_path.write_text(run.stdout)
    session = replay_session.load_session(trace, result=result_path)
    assert replay_session.final_row(session)["tick_after"] == 24
    runner_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    source_dir = tmp_path / "source"
    assert replay_timeline.main([
        str(trace), "--result", str(result_path), "--sim-binary", str(binary),
        "--source-sim-sha256", sha256_file(binary),
        "--source-runner-commit", runner_commit,
        "--capture-ticks", ",".join(map(str, range(1, 25))),
        "--out-dir", str(source_dir)]) == 0
    source_path = source_dir / "report.json"
    source = json.loads(source_path.read_text())
    assert source["passed"]
    views_dir = tmp_path / "source_views"
    assert replay_views.main([
        "--trace", str(trace), "--result", str(result_path),
        "--source-report", str(source_path), "--source-snapshot-dir",
        str(source_dir / "snapshots"), "--sim-binary", str(binary),
        "--seats", "0", "--ticks", ",".join(map(str, capture_ticks)),
        "--out-dir", str(views_dir)]) == 0
    if action_kind == "gather":
        seat_rows = [json.loads(line) for line in
                     (views_dir / "seat_0.jsonl").read_text().splitlines()]
        branch_view = next(row["obs"] for row in seat_rows
                           if row.get("type") == "view" and
                           row.get("tick") == branch_tick)
        offers = branch_view["available_actions"]["can_gather"]
        assert offers
        payload = {"Gather": {"resource_node": offers[0]["node_id"]}}
        action_name = "gather"
    else:
        payload = {"Move": {"target": {"x": 0.0, "y": -90.0}}}
        action_name = "move_to"
    branch_snapshot = (source_dir / "snapshots" /
                       f"tick_{branch_tick:08d}.msgpack").read_bytes()
    pair = counterfactual_pair.run_pair(
        config="pixel_generated_full_24", seed=6055849967912820470,
        tick_rate=2, snapshot=branch_snapshot, schedule=[], end_tick=end_tick,
        sim_binary=binary, source=source["source"],
        controller_version="fixed-wire-v1",
        pair_id=f"modern-free-{action_kind}-{branch_tick}",
        source_replay_report=source_path,
        intervention=counterfactual_pair.Intervention(
            counterfactual_pair.Dispatch(dispatch_tick, 0, payload),
            action_kind, ("fauna", "corruption", "disasters", "telemetry")),
        snapshot_dir=tmp_path / "branch_snapshots",
        capture_ticks=set(capture_ticks), compare_seat=0)
    assert pair["passed"] and pair["null_equal_raw_bytes"]
    assert pair["seat_comparison"]["first_difference_tick"] == changed_tick
    pair_path = tmp_path / "pair.json"
    _json(pair_path, pair)
    published = tmp_path / "published_pair"
    result = export_pair(
        pair_report=pair_path, source_report=source_path,
        view_report=views_dir / "report.json", trace=trace,
        source_seat_file=views_dir / "seat_0.jsonl",
        viewer_binary=viewer, out_dir=published, camera=camera)
    assert result["status"] == "verified_pair"
    assert result["ticks"] == capture_ticks
    assert result["camera"] == offline_capture.camera_record(camera)["camera"]
    assert result["first_state_difference_tick"] == \
        result["first_view_difference_tick"] == changed_tick
    if camera == "follow":
        # The follow view draws the gather pose at the first view change.
        assert result["first_pixel_difference_tick"] == changed_tick
    else:
        # First person shows the seat's own work (its work beat at the
        # node, the view-model, the look toward the node) once the view
        # holds it, never before.
        assert result["first_pixel_difference_tick"] >= changed_tick
    datasets = {name: LeRobotDataset(
        repo_id="thaw/p6-local", root=published / f"dataset_{name}",
        video_backend="pyav") for name in ("control", "intervention")}
    assert all(len(dataset) == len(capture_ticks) for dataset in datasets.values())
    capture = json.loads((published / "frames" / "control" / "report.json").read_text())
    assert all(Path(row["frame"]["png"]).is_file() for row in capture["frames"])
    for index, tick in enumerate(result["ticks"]):
        left, right = (datasets[name].get_raw_item(index)
                       for name in ("control", "intervention"))
        assert left["sim_tick"] == right["sim_tick"] == tick
        assert (left["world_state_sha256"] == right["world_state_sha256"]) == \
            (tick <= dispatch_tick)
        actions = json.loads(right["action_events.seat_0"])
        assert [(action["name"], action["landing_tick"]) for action in actions] == \
            ([(action_name, dispatch_tick)] if tick == changed_tick else [])
        if actions:
            assert actions[0]["wire_payload"] == payload
    pair["seat_comparison"]["views"]["intervention"][1]["obs"]["agent"]["id"] = 1
    _json(pair_path, pair)
    with pytest.raises(ValueError, match="misattributed"):
        export_pair(
            pair_report=pair_path, source_report=source_path,
            view_report=views_dir / "report.json", trace=trace,
            source_seat_file=views_dir / "seat_0.jsonl",
            viewer_binary=viewer, out_dir=tmp_path / "wrong_seat", camera=camera)


@pytest.mark.skipif(not os.environ.get("THAW_SIM_BINARY") or
                    not os.environ.get("THAW_VIEWER_BINARY"),
                    reason="set free sim and native viewer binaries")
def test_modern_counterfactual_note_reaches_recipient_pixels_and_loader(tmp_path):
    """A withheld Note and a delivered Note fork the same free source state."""
    from datasets import load_from_disk
    from lerobot.datasets import LeRobotDataset

    from tools.pixel.export_hf_trajectory import export_paired_trajectory
    from tools.seat import counterfactual_pair, replay_session, replay_timeline

    root = Path(__file__).resolve().parents[2]
    binary = Path(os.environ["THAW_SIM_BINARY"]).resolve()
    viewer = Path(os.environ["THAW_VIEWER_BINARY"]).resolve()
    trace = tmp_path / "trace.jsonl"
    result_path = tmp_path / "result.log"
    command = [sys.executable, "tools/baselines/llm_agent.py", "--provider", "fake",
               "--model", "openai.gpt-5.6-fake", "--config", "pixel_generated_full_24",
               "--seed", "6055849967912820470", "--synchronous", "--no-realtime",
               "--sync-tool-mode", "nonblocking", "--architecture", "per-agent",
               "--fake-policy", "heuristic-mem", "--max-steps", "0",
               "--step-log", str(trace), "--run-id", "pixel-free/note-pair",
               "--per-agent-serial", "--messaging", "off",
               "--assigned-latency-ticks", "1", "--final-snapshot", "on"]
    run = subprocess.run(command, cwd=root, capture_output=True, text=True,
                         timeout=120, check=True)
    result_path.write_text(run.stdout)
    session = replay_session.load_session(trace, result=result_path)
    assert replay_session.final_row(session)["tick_after"] == 24
    source_dir = tmp_path / "source"
    assert replay_timeline.main([
        str(trace), "--result", str(result_path), "--sim-binary", str(binary),
        "--source-sim-sha256", sha256_file(binary),
        "--source-runner-commit", "free-note-pair-fixture",
        "--capture-ticks", ",".join(map(str, range(1, 25))),
        "--out-dir", str(source_dir)]) == 0
    source_path = source_dir / "report.json"
    source = json.loads(source_path.read_text())
    views_dir = tmp_path / "source_views"
    assert replay_views.main([
        "--trace", str(trace), "--result", str(result_path),
        "--source-report", str(source_path), "--source-snapshot-dir",
        str(source_dir / "snapshots"), "--sim-binary", str(binary),
        "--seats", "1", "--ticks", "20,21,22,23",
        "--out-dir", str(views_dir)]) == 0
    note = "Zone 3 is safe"
    payload = {"SendMessage": {"message": {
        "sender": 0, "tick": 21, "payload": {"Note": {"text": note}}},
        "target": {"Agent": 1}}}
    pair = counterfactual_pair.run_pair(
        config="pixel_generated_full_24", seed=6055849967912820470,
        tick_rate=2, snapshot=(source_dir / "snapshots" /
                               "tick_00000020.msgpack").read_bytes(),
        schedule=[], end_tick=23, sim_binary=binary, source=source["source"],
        controller_version="fixed-wire-v1", pair_id="modern-free-note-20",
        source_replay_report=source_path,
        intervention=counterfactual_pair.Intervention(
            counterfactual_pair.Dispatch(21, 0, payload),
            "send_note_to_scientist_1",
            ("fauna", "corruption", "disasters", "telemetry")),
        snapshot_dir=tmp_path / "branch_snapshots",
        capture_ticks={20, 21, 22, 23}, compare_seat=1)
    assert pair["passed"] and pair["null_equal_raw_bytes"]
    assert pair["seat_comparison"]["first_difference_tick"] == 22
    inboxes = pair["seat_comparison"]["inboxes"]
    assert inboxes["control"] == inboxes["null_repeat"]
    assert all(not row["messages"] for row in inboxes["control"])
    assert inboxes["intervention"][1]["messages"] == [{
        "sender": 0, "tick": 22, "payload": {"Note": {"text": note}}}]
    pair_path = tmp_path / "pair.json"
    _json(pair_path, pair)
    published = tmp_path / "published_pair"
    report = export_pair(
        pair_report=pair_path, source_report=source_path,
        view_report=views_dir / "report.json", trace=trace,
        source_seat_file=views_dir / "seat_1.jsonl",
        viewer_binary=viewer, out_dir=published)
    assert report["status"] == "verified_pair"
    assert report["first_state_difference_tick"] == 22
    assert report["first_view_difference_tick"] == 22
    assert report["first_pixel_difference_tick"] == 22
    datasets = {branch: LeRobotDataset(
        repo_id="thaw/p6-local", root=published / f"dataset_{branch}",
        video_backend="pyav") for branch in ("control", "intervention")}
    assert all(len(dataset) == 4 for dataset in datasets.values())
    for index, tick in enumerate(report["ticks"]):
        left, right = (datasets[branch].get_raw_item(index)
                       for branch in ("control", "intervention"))
        assert left["sim_tick"] == right["sim_tick"] == tick
        assert json.loads(left["message_events.seat_0"]) == []
        assert json.loads(right["action_events.seat_0"]) == []
        messages = json.loads(right["message_events.seat_0"])
        assert messages == ([{"kind": "delivery", "event_tick": 22,
                             "sender": 0, "recipient": 1,
                             "payload": {"Note": {"text": note}}}]
                            if tick == 22 else [])
    recipient_capture = (published / "intervention_seat_1.jsonl").read_text()
    assert note in recipient_capture
    assert "world_state" not in recipient_capture
    trajectory = load_from_disk(export_paired_trajectory(
        pair_dir=published, out_dir=tmp_path / "trajectory"))
    assert len(trajectory) == 8
    assert [row["seat"] for row in trajectory] == [1] * 8
    assert [row["branch_id"] for row in trajectory] == [
        "modern-free-note-20:control"] * 4 + ["modern-free-note-20:intervention"] * 4
    assert all(not row["command_mask"] for row in trajectory)
    assert json.loads(trajectory[6]["message_events_json"])[0]["payload"] == {
        "Note": {"text": note}}
    assert not any("world_state" in column for column in trajectory.column_names)
    seat_path = published / "intervention_seat_1.jsonl"
    messages = [json.loads(line) for line in seat_path.read_text().splitlines()]
    result = next(row for row in messages if row["type"] == "result")
    content = json.loads(result["content"])
    content["inbox"][0]["text"] = "forged Note"
    result["content"] = json.dumps(content)
    seat_path.write_text("".join(json.dumps(row) + "\n" for row in messages))
    with pytest.raises(ValueError, match="differs from the recipient delivery"):
        export_paired_trajectory(pair_dir=published,
                                 out_dir=tmp_path / "forged_trajectory")

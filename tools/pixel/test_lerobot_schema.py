"""Official LeRobot writer and loader check for P6's first row schema."""

import base64
from dataclasses import replace
import hashlib
import json

import numpy as np
import pytest

from tools.pixel.lerobot_schema import (
    CAMERAS, EGO_CAMERA, LEGACY_CAMERA, SCHEMA_VERSION, CaptureRow, _check_rows,
    write_episode,
)
from tools.pixel.verify_lerobot import ExportError, verify_export


def _frame(color):
    image = np.zeros((64, 64, 3), dtype=np.uint8)
    image[:, :, :] = color
    return image


def _row(tick, *, actions):
    return CaptureRow(
        sim_tick=tick, condition_id="fog_r60_1x", seed=7,
        branch_id="source", source_run_id="fixture-7",
        world_state=b"\x00\xffsnapshot" + bytes([tick // 30]),
        seat_images=(_frame((20, 40, 60)), _frame((90, 20, 10))),
        action_events=(actions, ()),
        message_events=(({"kind": "send", "payload": {"text": "zone 4"}},),
                        ({"kind": "delivery", "from": 0, "status": "received"},)),
    )


def test_official_writer_and_loader_keep_p6_fields(tmp_path):
    from lerobot.datasets import LeRobotDataset

    actions = (
        {"name": "move_to", "args": {"target_zone": 4}, "dispatch_tick": 0},
        {"name": "send_message", "args": {"text": "zone 4"}, "dispatch_tick": 0},
    )
    rows = [_row(0, actions=actions), replace(
        _row(30, actions=()),
        seat_images=(_frame((180, 20, 20)), _frame((10, 150, 30))),
    )]
    root = write_episode(tmp_path / "export", rows, tick_rate=60, fps=2,
                         camera=LEGACY_CAMERA)
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=root, video_backend="pyav")

    assert len(dataset) == 2
    assert dataset.meta.fps == 2
    assert {int(tick) for tick in dataset.hf_dataset.filter(
        lambda row: row["condition_id"] == "fog_r60_1x" and row["seed"] == 7
    )["sim_tick"]} == {0, 30}
    first, second = dataset.get_raw_item(0), dataset.get_raw_item(1)
    assert [first["sim_tick"], second["sim_tick"]] == [0, 30]
    assert [first["command_mask.seat_0"], second["command_mask.seat_0"]] == [1, 0]
    assert [first["command_mask.seat_1"], second["command_mask.seat_1"]] == [0, 0]
    assert json.loads(first["action_events.seat_0"]) == [
        {**actions[0], "verb_index": 1, "vocab_version": 1},
        {**actions[1], "verb_index": 8, "vocab_version": 1},
    ]
    assert json.loads(second["action_events.seat_0"]) == []
    assert json.loads(first["message_events.seat_0"]) == list(rows[0].message_events[0])
    assert json.loads(first["message_events.seat_1"]) == list(rows[0].message_events[1])
    assert base64.b64decode(first["world_state_b64"]) == rows[0].world_state
    assert first["world_state_sha256"] == hashlib.sha256(rows[0].world_state).hexdigest()
    assert dataset[0]["observation.images.seat_0"].shape == (3, 64, 64)
    assert dataset[1]["observation.images.seat_1"].shape == (3, 64, 64)
    manifest = json.loads((root / "thaw_export_manifest.json").read_text())
    assert manifest["lerobot_version"] == "0.6.1"
    assert manifest["uncompressed_frame_sha256"][0][0] == hashlib.sha256(
        rows[0].seat_images[0].tobytes()).hexdigest()
    assert all(error <= 12 for seat_errors in manifest["decoded_frame_mae"]
               for error in seat_errors)
    assert manifest["decoded_frame_sha256"][0][0] != manifest["decoded_frame_sha256"][1][0]
    report = verify_export(root)
    assert report["status"] == "verified"
    assert report["manifest_sha256"] == hashlib.sha256(
        (root / "thaw_export_manifest.json").read_bytes()).hexdigest()
    assert report["frames"] == 2
    assert report["team_size"] == 2

    manifest_path = root / "thaw_export_manifest.json"
    original_decoded_hash = manifest["decoded_frame_sha256"][0][0]
    manifest["decoded_frame_sha256"][0][0] = "0" * 64
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n")
    with pytest.raises(ExportError, match="decoded video frame differs"):
        verify_export(root)
    manifest["decoded_frame_sha256"][0][0] = original_decoded_hash
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n")

    artifact = next(iter(manifest["artifact_sha256"]))
    with (root / artifact).open("ab") as damaged:
        damaged.write(b"corrupt")
    with pytest.raises(ExportError, match="artifact hash differs"):
        verify_export(root)


def test_repeatable_row_stream_writes_contiguous_64_frame_episode(tmp_path):
    from lerobot.datasets import LeRobotDataset

    def rows():
        for tick in range(64):
            yield replace(
                _row(tick, actions=()),
                seat_images=(_frame((tick, 40, 60)), _frame((90, tick, 10))),
            )

    root = write_episode(tmp_path / "clip", rows, tick_rate=60, fps=60,
                         camera=LEGACY_CAMERA)
    assert verify_export(root)["status"] == "verified"
    dataset = LeRobotDataset(repo_id="thaw/p6-local", root=root,
                             video_backend="pyav")
    assert len(dataset) == 64
    assert [dataset.get_raw_item(index)["sim_tick"] for index in (0, 31, 63)] == [
        0, 31, 63]


def test_capture_rate_and_team_shape_are_explicit():
    rows = [_row(0, actions=()), _row(31, actions=())]
    with pytest.raises(ValueError, match="fixed frame rate"):
        _check_rows(rows, 60, 2)
    with pytest.raises(ValueError, match="divide"):
        _check_rows([rows[0]], 60, 7)
    broken = _row(0, actions=())
    broken = CaptureRow(**{**broken.__dict__, "seat_images": (broken.seat_images[0],)})
    with pytest.raises(ValueError, match="seat counts"):
        _check_rows([broken], 60, 2)


def test_official_verifier_rejects_boolean_numeric_manifest_fields(tmp_path):
    root = write_episode(tmp_path / "export", [_row(0, actions=()),
                                                 _row(30, actions=())],
                         tick_rate=60, fps=2, camera=LEGACY_CAMERA)
    manifest_path = root / "thaw_export_manifest.json"
    original = json.loads(manifest_path.read_text())
    assert verify_export(root)["status"] == "verified"
    for field in ("seed", "tick_rate", "fps", "team_size", "height", "width"):
        modified = {**original, field: True}
        manifest_path.write_text(json.dumps(modified, sort_keys=True) + "\n")
        with pytest.raises(ExportError, match="invalid team or capture rate"):
            verify_export(root)


def test_ego_manifest_records_camera_and_projection_and_v1_stays_readable(tmp_path):
    root = write_episode(tmp_path / "ego", [_row(0, actions=()), _row(30, actions=())],
                         tick_rate=60, fps=2, camera=EGO_CAMERA)
    manifest_path = root / "thaw_export_manifest.json"
    original = json.loads(manifest_path.read_text())
    assert original["schema_version"] == SCHEMA_VERSION == "thaw-p6-v2"
    assert original["camera"] == EGO_CAMERA
    assert original["projection"] == CAMERAS[EGO_CAMERA]["projection"]
    assert original["projection"]["type"] == "perspective"
    assert original["world_only"] is True
    report = verify_export(root)
    assert (report["camera"], report["projection"]) == (
        EGO_CAMERA, CAMERAS[EGO_CAMERA]["projection"])
    for change in ({"camera": "scientist_orbit"},
                   {"camera": LEGACY_CAMERA},
                   {"projection": {**original["projection"], "horizontal_fov_deg": 60.0}},
                   {"input_lineage": {"camera": LEGACY_CAMERA}}):
        manifest_path.write_text(json.dumps({**original, **change}) + "\n")
        with pytest.raises(ExportError, match="camera"):
            verify_export(root)
    legacy = {key: value for key, value in original.items()
              if key not in ("camera", "projection", "world_only")}
    manifest_path.write_text(json.dumps({**legacy, "schema_version": "thaw-p6-v1"}) + "\n")
    report = verify_export(root)
    assert (report["schema_version"], report["camera"]) == ("thaw-p6-v1", LEGACY_CAMERA)


def test_writer_refuses_an_unknown_camera_before_writing(tmp_path):
    with pytest.raises(ValueError, match="unknown capture camera"):
        write_episode(tmp_path / "orbit", [_row(0, actions=())], tick_rate=60, fps=2,
                      camera="scientist_orbit")
    assert not (tmp_path / "orbit").exists()

"""Official TFDS round trip for the seat-safe RLDS trajectory export."""

import json

from datasets import Dataset, Features, Image, Value
import numpy as np
from PIL import Image as PILImage
import pytest
import tensorflow_datasets as tfds

from tools.pixel.export_rlds import RldsExportError, export_rlds


def _source(tmp_path, *, change=None, action_row_tick=22,
            camera="scientist_follow_snap"):
    tmp_path.mkdir(parents=True, exist_ok=True)
    rows = []
    for branch in ("control", "intervention"):
        for tick in (20, 21, 22):
            moved = branch == "intervention" and tick == 22
            row = {
                "source_run_id": "free-7", "condition_id": "generated_choice",
                "branch_id": f"pair:{branch}", "seed": 7, "seat": 2,
                "camera": camera,
                "sim_tick": tick,
                "previous_capture_tick": tick - 1 if tick > 20 else -1,
                "observation_json": json.dumps({
                    "tick": tick, "agent": {"id": 2},
                    "visible_resources": [1 if moved else 0]}),
                "observation_image": PILImage.fromarray(
                    np.full((4, 4, 3), 90 if moved else 30, dtype=np.uint8)),
                "action_events_json": json.dumps(
                    [{"name": "move_to", "landing_tick": 21}]
                    if branch == "intervention" and tick == action_row_tick else []),
                "message_events_json": "[]",
                "command_mask": branch == "intervention" and tick == action_row_tick,
                "is_last_capture": tick == 22,
            }
            if change and branch == "intervention" and tick == 22:
                row.update(change)
            rows.append(row)
    features = {
        "source_run_id": Value("string"), "condition_id": Value("string"),
        "branch_id": Value("string"), "seed": Value("int64"),
        "camera": Value("string"),
        "seat": Value("int32"), "sim_tick": Value("int64"),
        "previous_capture_tick": Value("int64"),
        "observation_json": Value("string"), "observation_image": Image(),
        "action_events_json": Value("string"),
        "message_events_json": Value("string"),
        "command_mask": Value("bool"), "is_last_capture": Value("bool"),
    }
    if camera is None:
        features.pop("camera")
        for row in rows:
            row.pop("camera")
    source = tmp_path / "hf"
    Dataset.from_list(rows, features=Features(features)).save_to_disk(source)
    return source


def _decoded(value):
    return value.numpy().decode() if hasattr(value, "numpy") else value


def test_official_tfds_loader_preserves_pair_and_aligns_actions(tmp_path):
    source = _source(tmp_path)
    target = export_rlds(trajectory_dir=source, out_dir=tmp_path / "rlds")
    episodes = list(tfds.builder_from_directory(str(target)).as_dataset(split="train"))
    assert len(episodes) == 2
    by_branch = {_decoded(episode["branch_id"]): episode for episode in episodes}
    assert set(by_branch) == {"pair:control", "pair:intervention"}
    for episode in episodes:
        assert _decoded(episode["source_run_id"]) == "free-7"
        assert _decoded(episode["condition_id"]) == "generated_choice"
        assert int(episode["seat"]) == 2
        assert int(episode["seed"]) == 7
        assert _decoded(episode["camera"]) == "scientist_follow_snap"
        assert _decoded(episode["prefix_action_events_json"]) == "[]"
        steps = list(episode["steps"])
        assert [int(step["sim_tick"]) for step in steps] == [20, 21, 22]
        assert [bool(step["is_first"]) for step in steps] == [True, False, False]
        assert [bool(step["is_last"]) for step in steps] == [False, False, True]
        assert not any(bool(step["is_terminal"]) for step in steps)
        assert [int(step["next_capture_tick"]) for step in steps] == [21, 22, -1]
        assert all(tuple(step["observation"]["image"].shape) == (4, 4, 3)
                   for step in steps)
        assert all("private world state" not in str(step) for step in steps)
        assert all("world_state" not in step["observation"] for step in steps)
    control = list(by_branch["pair:control"]["steps"])
    intervention = list(by_branch["pair:intervention"]["steps"])
    assert [bool(step["action_has_command"]) for step in control] == [False] * 3
    assert [bool(step["action_has_command"]) for step in intervention] == [False, True, False]
    assert json.loads(_decoded(intervention[1]["action"]))[0]["landing_tick"] == 21
    assert json.loads(_decoded(intervention[2]["action"])) == []
    assert int(control[2]["observation"]["image"][0, 0, 0]) == 30
    assert int(intervention[2]["observation"]["image"][0, 0, 0]) == 90


def test_landing_tick_controls_action_step_when_capture_row_differs(tmp_path):
    source = _source(tmp_path, action_row_tick=21)
    target = export_rlds(trajectory_dir=source, out_dir=tmp_path / "rlds")
    episodes = list(tfds.builder_from_directory(str(target)).as_dataset(split="train"))
    intervention = next(episode for episode in episodes
                        if _decoded(episode["branch_id"]) == "pair:intervention")
    steps = list(intervention["steps"])
    assert [bool(step["action_has_command"]) for step in steps] == [False, True, False]
    assert json.loads(_decoded(steps[1]["action"]))[0]["landing_tick"] == 21


def test_export_rejects_misaligned_or_unsafe_rows(tmp_path):
    source = _source(tmp_path / "case1", change={"previous_capture_tick": 20})
    with pytest.raises(RldsExportError, match="capture interval"):
        export_rlds(trajectory_dir=source, out_dir=tmp_path / "bad1")
    source = _source(tmp_path / "case2", change={
        "observation_json": json.dumps({"tick": 22, "agent": {"id": 2},
                                        "world_state": "private world state"})})
    with pytest.raises(RldsExportError, match="unsafe"):
        export_rlds(trajectory_dir=source, out_dir=tmp_path / "bad2")


def test_ego_camera_is_carried_and_a_legacy_trajectory_reads_as_follow(tmp_path):
    source = _source(tmp_path / "ego", camera="scientist_ego")
    target = export_rlds(trajectory_dir=source, out_dir=tmp_path / "rlds_ego")
    episodes = list(tfds.builder_from_directory(str(target)).as_dataset(split="train"))
    assert {_decoded(episode["camera"]) for episode in episodes} == {"scientist_ego"}
    source = _source(tmp_path / "legacy", camera=None)
    target = export_rlds(trajectory_dir=source, out_dir=tmp_path / "rlds_legacy")
    episodes = list(tfds.builder_from_directory(str(target)).as_dataset(split="train"))
    assert {_decoded(episode["camera"]) for episode in episodes} == {
        "scientist_follow_snap"}


def test_export_rejects_unknown_or_mixed_cameras(tmp_path):
    source = _source(tmp_path / "unknown", camera="scientist_orbit")
    with pytest.raises(RldsExportError, match="one known capture camera"):
        export_rlds(trajectory_dir=source, out_dir=tmp_path / "bad_unknown")
    source = _source(tmp_path / "mixed", change={"camera": "scientist_ego"})
    with pytest.raises(RldsExportError, match="one known capture camera"):
        export_rlds(trajectory_dir=source, out_dir=tmp_path / "bad_mixed")

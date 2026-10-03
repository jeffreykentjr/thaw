"""Local Hugging Face trajectory export from a verified LeRobot episode."""

import json

import numpy as np
import pytest

from tools.pixel.export_hf_trajectory import (
    TrajectoryExportError, export_paired_trajectory, export_trajectory,
)
from tools.pixel.lerobot_schema import (
    EGO_CAMERA, LEGACY_CAMERA, CaptureRow, sha256_file, write_episode,
)


def _fixture(tmp_path, camera=LEGACY_CAMERA):
    rows = []
    for tick in (1, 2):
        images = tuple(np.full((64, 64, 3), (30 + tick * 20, 50 + seat * 30, 90),
                               dtype=np.uint8) for seat in (0, 1))
        rows.append(CaptureRow(
            sim_tick=tick, condition_id="free_generated", seed=7,
            branch_id="branch:control", source_run_id="free-7",
            world_state=b"private world state" + bytes([tick]),
            seat_images=images,
            action_events=((({"name": "move_to", "landing_tick": 1},)
                            if tick == 2 else ()), ()),
            message_events=((), ())))
    dataset_root = write_episode(tmp_path / "lerobot", rows, tick_rate=2, fps=2,
                                 camera=camera)
    views_dir = tmp_path / "views"
    views_dir.mkdir()
    hashes = {}
    for seat in (0, 1):
        messages = [{"type": "hello", "seat": seat}]
        messages.extend({"type": "view", "tick": tick,
                         "obs": {"tick": tick, "agent": {"id": seat},
                                 "visible_resources": [{"id": seat + tick}]}}
                        for tick in (1, 2))
        path = views_dir / f"seat_{seat}.jsonl"
        path.write_text("".join(json.dumps(message) + "\n" for message in messages))
        hashes[path.name] = sha256_file(path)
    report = {"schema_version": 1, "passed": True,
              "capture_ticks": [1, 2], "seat_ids": [0, 1],
              "condition": "free_generated", "seed": 7,
              "seat_files_sha256": hashes}
    (views_dir / "report.json").write_text(json.dumps(report) + "\n")
    manifest_path = dataset_root / "thaw_export_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["input_lineage"] = {
        "view_report_sha256": sha256_file(views_dir / "report.json"),
        "seat_view_files": {str(seat): {"sha256": hashes[f"seat_{seat}.jsonl"]}
                            for seat in (0, 1)},
    }
    manifest_path.write_text(json.dumps(manifest) + "\n")
    return dataset_root, views_dir


def test_hf_loader_keeps_seat_observations_actions_and_branch(tmp_path):
    from datasets import load_from_disk
    from lerobot.datasets import LeRobotDataset

    source, views = _fixture(tmp_path)
    target = export_trajectory(dataset_root=source, views_dir=views,
                               out_dir=tmp_path / "trajectory")
    dataset = load_from_disk(target)
    assert len(dataset) == 4
    assert [(row["sim_tick"], row["seat"]) for row in dataset] == [
        (1, 0), (1, 1), (2, 0), (2, 1)]
    assert [row["previous_capture_tick"] for row in dataset] == [-1, -1, 1, 1]
    assert [row["is_last_capture"] for row in dataset] == [False, False, True, True]
    assert all(row["branch_id"] == "branch:control" for row in dataset)
    assert set(dataset["camera"]) == {LEGACY_CAMERA}
    assert all("private world state" not in str(row) for row in dataset)
    assert not any("world_state" in name for name in dataset.column_names)
    assert json.loads(dataset[2]["observation_json"]) == {
        "tick": 2, "agent": {"id": 0}, "visible_resources": [{"id": 2}]}
    assert dataset[2]["command_mask"]
    assert json.loads(dataset[2]["action_events_json"])[0]["landing_tick"] == 1
    assert not dataset[3]["command_mask"]
    source_dataset = LeRobotDataset(repo_id="thaw/p6-local", root=source,
                                    video_backend="pyav")
    expected = np.rint(source_dataset[1]["observation.images.seat_1"]
                        .permute(1, 2, 0).numpy() * 255).astype(np.uint8)
    np.testing.assert_array_equal(np.asarray(dataset[3]["observation_image"]), expected)


def test_hf_export_refuses_changed_or_unsafe_seat_views(tmp_path):
    source, views = _fixture(tmp_path)
    path = views / "seat_0.jsonl"
    path.write_text(path.read_text().replace("visible_resources", "routes"))
    with pytest.raises(TrajectoryExportError, match="views differ"):
        export_trajectory(dataset_root=source, views_dir=views,
                          out_dir=tmp_path / "rejected")
    report_path = views / "report.json"
    report = json.loads(report_path.read_text())
    report["seat_files_sha256"][path.name] = sha256_file(path)
    report_path.write_text(json.dumps(report) + "\n")
    manifest_path = source / "thaw_export_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["input_lineage"]["view_report_sha256"] = sha256_file(report_path)
    manifest["input_lineage"]["seat_view_files"]["0"]["sha256"] = sha256_file(path)
    manifest_path.write_text(json.dumps(manifest) + "\n")
    with pytest.raises(TrajectoryExportError, match="unsafe observation"):
        export_trajectory(dataset_root=source, views_dir=views,
                          out_dir=tmp_path / "rejected")


@pytest.mark.parametrize("intervention_kind", ["move", "note"])
def test_hf_loader_combines_verified_pixel_pair_without_private_state(
        tmp_path, intervention_kind):
    _pair_round_trip(tmp_path, intervention_kind, LEGACY_CAMERA)


def test_hf_loader_carries_the_ego_camera_and_refuses_a_mixed_pair(tmp_path):
    from datasets import load_from_disk

    _pair_round_trip(tmp_path / "ego", "move", EGO_CAMERA)
    single = tmp_path / "single"
    single.mkdir()
    source, views = _fixture(single, camera=EGO_CAMERA)
    dataset = load_from_disk(export_trajectory(
        dataset_root=source, views_dir=views, out_dir=tmp_path / "single_hf"))
    assert set(dataset["camera"]) == {EGO_CAMERA}


def _pair_round_trip(tmp_path, intervention_kind, camera):
    from datasets import load_from_disk

    from datasets import load_from_disk

    pair_dir = tmp_path / "pair"
    pair_dir.mkdir(parents=True)
    for branch in ("control", "intervention"):
        rows = []
        messages = [{"type": "hello", "seat": 2}]
        for tick in (20, 21):
            changed = branch == "intervention" and tick == 21
            rows.append(CaptureRow(
                sim_tick=tick, condition_id="free_pair", seed=7,
                branch_id=f"free-pair:{branch}", source_run_id="free-7",
                world_state=b"private world state" + bytes([tick, changed]),
                seat_images=(np.full((64, 64, 3), 90 if changed else 30,
                                     dtype=np.uint8),),
                action_events=((({"name": "move_to", "landing_tick": 20},)
                                if changed and intervention_kind == "move" else ()),),
                message_events=((({"kind": "delivery", "event_tick": 21,
                                   "sender": 0, "recipient": 2,
                                   "payload": {"Note": {"text": "route clear"}}},)
                                 if changed and intervention_kind == "note" else ()),)))
            if changed and intervention_kind == "note":
                messages.append({"type": "result", "land_tick": tick,
                                 "tool": "advance_ticks", "source": "auto",
                                 "content": json.dumps({"inbox": [{
                                     "tick": tick, "from": 0, "kind": "note",
                                     "text": "route clear"}], "sent": []})})
            messages.append({"type": "view", "tick": tick,
                             "obs": {"tick": tick, "agent": {"id": 2},
                                     "visible_resources": [1 if changed else 0]}})
        write_episode(pair_dir / f"dataset_{branch}", rows, tick_rate=2, fps=2,
                      camera=camera)
        (pair_dir / f"{branch}_seat_2.jsonl").write_text(
            "".join(json.dumps(message) + "\n" for message in messages))
    report = {"status": "verified_pair", "pair_id": "free-pair", "seat": 2,
              "ticks": [20, 21], "camera": camera,
              "first_state_difference_tick": 21,
              "first_view_difference_tick": 21,
              "first_pixel_difference_tick": 21,
              "datasets": {branch: str(pair_dir / f"dataset_{branch}")
                           for branch in ("control", "intervention")}}
    report_path = pair_dir / "report.json"
    report_path.write_text(json.dumps(report))

    moved_pair = tmp_path / "moved_pair"
    pair_dir.rename(moved_pair)
    pair_dir = moved_pair
    assert report["datasets"]["control"] != str(pair_dir / "dataset_control")

    target = export_paired_trajectory(pair_dir=pair_dir, out_dir=tmp_path / "hf")
    dataset = load_from_disk(target)
    assert [(row["branch_id"], row["sim_tick"], row["seat"]) for row in dataset] == [
        ("free-pair:control", 20, 2), ("free-pair:control", 21, 2),
        ("free-pair:intervention", 20, 2), ("free-pair:intervention", 21, 2)]
    assert [row["previous_capture_tick"] for row in dataset] == [-1, 20, -1, 20]
    assert set(dataset["camera"]) == {camera}
    assert [row["is_last_capture"] for row in dataset] == [False, True, False, True]
    assert dataset[3]["command_mask"] == (intervention_kind == "move")
    if intervention_kind == "move":
        assert json.loads(dataset[3]["action_events_json"])[0]["landing_tick"] == 20
    else:
        assert json.loads(dataset[3]["message_events_json"])[0]["payload"] == {
            "Note": {"text": "route clear"}}
    assert json.loads(dataset[3]["observation_json"])["agent"]["id"] == 2
    assert np.asarray(dataset[1]["observation_image"]).mean() < np.asarray(
        dataset[3]["observation_image"]).mean()
    assert not any("world_state" in name for name in dataset.column_names)
    assert all("private world state" not in str(row) for row in dataset)

    view_path = pair_dir / "intervention_seat_2.jsonl"
    if intervention_kind == "note":
        messages = [json.loads(line) for line in view_path.read_text().splitlines()]
        receipt = next(row for row in messages if row["type"] == "result")
        content = json.loads(receipt["content"])
        content["inbox"][0]["text"] = "wrong note"
        receipt["content"] = json.dumps(content)
        view_path.write_text("".join(json.dumps(row) + "\n" for row in messages))
        with pytest.raises(TrajectoryExportError, match="recipient delivery"):
            export_paired_trajectory(pair_dir=pair_dir, out_dir=tmp_path / "wrong_note")
        content["inbox"][0]["text"] = "route clear"
        receipt["content"] = json.dumps(content)
        view_path.write_text("".join(json.dumps(row) + "\n" for row in messages))
    views = [json.loads(line) for line in view_path.read_text().splitlines()]
    views[1]["obs"]["visible_resources"] = [9]
    view_path.write_text("".join(json.dumps(view) + "\n" for view in views))
    with pytest.raises(TrajectoryExportError, match="filtered views differ"):
        export_paired_trajectory(pair_dir=pair_dir, out_dir=tmp_path / "rejected")
    other = LEGACY_CAMERA if camera == EGO_CAMERA else EGO_CAMERA
    report_path = pair_dir / "report.json"
    report_path.write_text(json.dumps({**json.loads(report_path.read_text()),
                                       "camera": other}))
    with pytest.raises(TrajectoryExportError, match="capture camera"):
        export_paired_trajectory(pair_dir=pair_dir, out_dir=tmp_path / "mixed")

#!/usr/bin/env python3
"""Convert a verified LeRobot episode and its filtered views to a local HF Dataset."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image as PILImage

from tools.pixel.lerobot_schema import LEGACY_CAMERA, sha256_file
from tools.pixel.verify_lerobot import manifest_camera, verify_export


class TrajectoryExportError(ValueError):
    """The source does not support a seat-safe trajectory export."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise TrajectoryExportError(message)


def _views(root: Path, report: dict, manifest: dict, ticks: list[int],
           seats: list[int]) -> dict[int, dict[int, dict]]:
    lineage = manifest.get("input_lineage") or {}
    _require(report.get("schema_version") == 1 and report.get("passed") is True
             and report.get("capture_ticks") == ticks
             and report.get("seat_ids") == seats
             and report.get("condition") == manifest["condition_id"]
             and report.get("seed") == manifest["seed"]
             and lineage.get("view_report_sha256") == sha256_file(root / "report.json"),
             "filtered view report does not match the verified episode")
    result = {}
    for seat in seats:
        path = root / f"seat_{seat}.jsonl"
        digest = sha256_file(path)
        _require(report.get("seat_files_sha256", {}).get(path.name) == digest
                 and lineage.get("seat_view_files", {}).get(str(seat), {}).get("sha256")
                 == digest, f"seat {seat} views differ from the verified episode")
        result[seat] = _seat_messages(path, seat, ticks)
    return result


def _seat_messages(path: Path, seat: int, ticks: list[int],
                   *, allow_results: bool = False) -> dict[int, dict]:
    messages = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    views = [message for message in messages[1:] if message.get("type") == "view"]
    _require(messages and messages[0].get("type") == "hello"
             and messages[0].get("seat") == seat
             and len(views) == len(ticks)
             and all(message.get("type") in
                     (("view", "result") if allow_results else ("view",))
                     for message in messages[1:]),
             f"seat {seat} lacks its exact filtered view series")
    observations = {}
    for tick, message in zip(ticks, views):
        obs = message.get("obs") or {}
        _require(message.get("type") == "view" and message.get("tick") == tick
                 and obs.get("tick") == tick
                 and (obs.get("agent") or {}).get("id") == seat
                 and not any(key in obs for key in
                             ("routes", "world_state", "global_state")),
                 f"seat {seat} tick {tick} has a missing or unsafe observation")
        observations[tick] = obs
    return observations


def _paired_results(path: Path, ticks: list[int], source,
                    video_seat: int, seat: int) -> dict[int, dict]:
    """Check an offline Note read against the recipient's published delivery."""
    messages = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    results = {}
    for message in messages[1:]:
        if message.get("type") != "result":
            continue
        tick = message.get("land_tick")
        _require(tick in ticks and tick not in results
                 and message.get("tool") == "advance_ticks"
                 and message.get("source") == "auto", "invalid paired seat result")
        content = json.loads(message.get("content", ""))
        _require(isinstance(content, dict), "invalid paired seat result content")
        results[tick] = content
    for index, tick in enumerate(ticks):
        events = json.loads(source.get_raw_item(index)[
            f"message_events.seat_{video_seat}"])
        deliveries = [event for event in events if event.get("kind") == "delivery"]
        _require(len(deliveries) <= 1 and len(events) == len(deliveries),
                 "paired seat has unsupported message events")
        expected = None
        if deliveries:
            delivery = deliveries[0]
            note = (delivery.get("payload") or {}).get("Note") or {}
            _require(delivery.get("event_tick") == tick
                     and delivery.get("recipient") == seat
                     and type(delivery.get("sender")) is int
                     and isinstance(note.get("text"), str),
                     "paired delivery is not a filtered Note")
            expected = {"inbox": [{"tick": tick, "from": delivery["sender"],
                                   "kind": "note", "text": note["text"]}],
                        "sent": []}
        _require(results.get(tick) == expected,
                 "paired result differs from the recipient delivery")
    return results


def _source(dataset_root: Path):
    from lerobot.datasets import LeRobotDataset

    verify_export(dataset_root)
    manifest = json.loads((dataset_root / "thaw_export_manifest.json").read_text())
    source = LeRobotDataset(repo_id=manifest["repo_id"], root=dataset_root,
                            video_backend="pyav")
    ticks = [source.get_raw_item(index)["sim_tick"] for index in range(len(source))]
    return manifest, source, ticks


def _write_trajectory(branches: list[tuple], out_dir: Path) -> Path:
    from datasets import Dataset, Features, Image, Value, load_from_disk

    _require(not out_dir.exists(), "output directory already exists")
    features = Features({
        "source_run_id": Value("string"), "condition_id": Value("string"),
        "branch_id": Value("string"), "seed": Value("int64"),
        "camera": Value("string"),
        "seat": Value("int32"), "sim_tick": Value("int64"),
        "previous_capture_tick": Value("int64"),
        "observation_json": Value("string"), "observation_image": Image(),
        "action_events_json": Value("string"), "message_events_json": Value("string"),
        "command_mask": Value("bool"), "is_last_capture": Value("bool"),
    })

    def rows():
        for manifest, source, ticks, seat_sources, observations in branches:
            camera = manifest_camera(manifest)
            for index, tick in enumerate(ticks):
                raw = source.get_raw_item(index)
                for seat, video_seat in seat_sources.items():
                    pixels = source[index][f"observation.images.seat_{video_seat}"]
                    image = np.rint(np.clip(pixels.permute(1, 2, 0).numpy(), 0, 1)
                                     * 255).astype(np.uint8)
                    yield {
                        "source_run_id": raw["source_run_id"],
                        "condition_id": raw["condition_id"],
                        "branch_id": raw["branch_id"], "seed": raw["seed"],
                        "camera": camera, "seat": seat, "sim_tick": tick,
                        "previous_capture_tick": ticks[index - 1] if index else -1,
                        "observation_json": json.dumps(observations[seat][tick],
                                                       sort_keys=True, separators=(",", ":")),
                        "observation_image": PILImage.fromarray(image, mode="RGB"),
                        "action_events_json": raw[f"action_events.seat_{video_seat}"],
                        "message_events_json": raw[f"message_events.seat_{video_seat}"],
                        "command_mask": bool(raw[f"command_mask.seat_{video_seat}"]),
                        "is_last_capture": index == len(ticks) - 1,
                    }

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".thaw-hf-", dir=out_dir.parent) as scratch:
        staged = Path(scratch) / "trajectory"
        Dataset.from_generator(rows, features=features).save_to_disk(staged)
        published = load_from_disk(staged)
        expected = [(manifest, tick, seat, observations)
                    for manifest, _, ticks, seat_sources, observations in branches
                    for tick in ticks for seat in seat_sources]
        _require(len(published) == len(expected),
                 "official HF loader lost trajectory rows")
        for index, row in enumerate(published):
            manifest, tick, seat, observations = expected[index]
            _require(row["sim_tick"] == tick and row["seat"] == seat
                     and row["branch_id"] == manifest["branch_id"]
                     and row["camera"] == manifest_camera(manifest)
                     and row["observation_image"].size ==
                     (manifest["width"], manifest["height"])
                     and json.loads(row["observation_json"]) == observations[seat][tick],
                     f"official HF loader changed seat {seat} tick {tick}")
        staged.rename(out_dir)
    return out_dir


def export_trajectory(*, dataset_root: Path, views_dir: Path, out_dir: Path) -> Path:
    """Write one row per seat and capture tick with only seat-visible observations."""
    dataset_root, views_dir, out_dir = map(Path, (dataset_root, views_dir, out_dir))
    manifest, source, ticks = _source(dataset_root)
    seats = list(range(manifest["team_size"]))
    view_report = json.loads((views_dir / "report.json").read_text())
    observations = _views(views_dir, view_report, manifest, ticks, seats)
    return _write_trajectory([(manifest, source, ticks, {seat: seat for seat in seats},
                               observations)], out_dir)


def export_paired_trajectory(*, pair_dir: Path, out_dir: Path) -> Path:
    """Combine a verified pixel pair into one seat-safe HF Dataset."""
    pair_dir, out_dir = Path(pair_dir), Path(out_dir)
    report = json.loads((pair_dir / "report.json").read_text())
    pair_id, seat, ticks = report.get("pair_id"), report.get("seat"), report.get("ticks")
    _require(report.get("status") == "verified_pair" and isinstance(pair_id, str)
             and pair_id and type(seat) is int and seat >= 0
             and isinstance(ticks, list) and ticks
             and all(type(tick) is int for tick in ticks)
             and ticks == sorted(set(ticks)), "invalid verified pair report")
    first_state = report.get("first_state_difference_tick")
    first_view = report.get("first_view_difference_tick")
    first_pixel = report.get("first_pixel_difference_tick")
    _require(all(type(tick) is int and tick in ticks for tick in
                 (first_state, first_view, first_pixel))
             and first_state <= first_view <= first_pixel,
             "pair difference ticks are invalid")
    branches = []
    branch_results = []
    for branch in ("control", "intervention"):
        dataset_root = pair_dir / f"dataset_{branch}"
        manifest, source, source_ticks = _source(dataset_root)
        _require(manifest["branch_id"] == f"{pair_id}:{branch}"
                 and manifest["team_size"] == 1
                 and source_ticks == ticks,
                 f"{branch} branch, seat, or ticks differ from pair report")
        seat_path = pair_dir / f"{branch}_seat_{seat}.jsonl"
        observations = {seat: _seat_messages(
            seat_path, seat, ticks, allow_results=True)}
        branch_results.append(_paired_results(seat_path, ticks, source, 0, seat))
        branches.append((manifest, source, ticks, {seat: 0}, observations))
    control, intervention = branches
    _require(all(control[0][key] == intervention[0][key] for key in
                 ("source_run_id", "condition_id", "seed", "width", "height")),
             "paired branches differ in source or episode")
    _require(manifest_camera(control[0]) == manifest_camera(intervention[0])
             == report.get("camera", LEGACY_CAMERA),
             "paired branches differ in capture camera")
    control_views, intervention_views = control[4][seat], intervention[4][seat]
    _require(next((tick for tick in ticks if control_views[tick] !=
                   intervention_views[tick] or branch_results[0].get(tick) !=
                   branch_results[1].get(tick)), None) == first_view,
             "filtered views differ from the pair report")
    control_hashes = control[0]["uncompressed_frame_sha256"]
    intervention_hashes = intervention[0]["uncompressed_frame_sha256"]
    _require(next((tick for index, tick in enumerate(ticks)
                   if control_hashes[index][0] !=
                   intervention_hashes[index][0]), None) == first_pixel,
             "native pixels differ from the pair report")
    return _write_trajectory(branches, out_dir)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--dataset", type=Path)
    inputs.add_argument("--pair-dir", type=Path)
    parser.add_argument("--views-dir", type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.dataset and not args.views_dir:
        parser.error("--views-dir is required with --dataset")
    if args.pair_dir and args.views_dir:
        parser.error("--views-dir is only used with --dataset")
    try:
        if args.pair_dir:
            result = export_paired_trajectory(pair_dir=args.pair_dir,
                                              out_dir=args.out_dir)
        else:
            result = export_trajectory(dataset_root=args.dataset,
                                       views_dir=args.views_dir, out_dir=args.out_dir)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        parser.exit(2, f"TRAJECTORY EXPORT BLOCKED: {exc}\n")
    print(f"WROTE local Hugging Face trajectory to {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

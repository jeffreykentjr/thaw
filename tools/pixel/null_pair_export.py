#!/usr/bin/env python3
"""Publish one verified, source-identical rendered null pair as two datasets."""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np

from tools.pixel.assemble_lerobot import assemble_rows, _seat_paths
from tools.pixel.lerobot_schema import LEGACY_CAMERA, sha256_file, write_episode
from tools.pixel.verify_lerobot import verify_export
from tools.seat import null_frame_gate


BRANCHES = ("control", "null_repeat")


class PairExportError(ValueError):
    """The rendered null pair cannot be published as aligned datasets."""


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise PairExportError(reason)


def _read(path: Path) -> dict:
    value = json.loads(path.read_text())
    _require(isinstance(value, dict), f"expected a JSON object: {path}")
    return value


def verify_pair(root: Path, *, pair_id: str, ticks: list[int], seats: list[int]) -> dict:
    """Check the two published datasets, without rechecking external sources."""
    from lerobot.datasets import LeRobotDataset

    _require(ticks and all(type(tick) is int for tick in ticks)
             and ticks == sorted(set(ticks)), "null pair capture ticks differ")
    manifests = {branch: _read(root / branch / "thaw_export_manifest.json")
                 for branch in BRANCHES}
    checks = {branch: verify_export(root / branch) for branch in BRANCHES}
    datasets = {branch: LeRobotDataset(repo_id="thaw/p6-local", root=root / branch,
                                      video_backend="pyav") for branch in BRANCHES}
    _require(all(len(datasets[branch]) == len(ticks)
                 and checks[branch]["frames"] == len(ticks)
                 and manifests[branch]["team_size"] == len(seats) for branch in BRANCHES),
             "null pair dataset shape differs")
    rows = {branch: [datasets[branch].get_raw_item(index)
                     for index in range(len(ticks))] for branch in BRANCHES}
    for branch in BRANCHES:
        lineage = manifests[branch].get("pair_lineage") or {}
        _require(lineage.get("pair_id") == pair_id and lineage.get("branch") == branch
                 and all(row["branch_id"] == f"{pair_id}:{branch}"
                         and row["sim_tick"] == tick
                         for row, tick in zip(rows[branch], ticks)),
                 "null pair ID, branch or tick differs")
    left_lineage = manifests["control"]["pair_lineage"]
    right_lineage = manifests["null_repeat"]["pair_lineage"]
    _require(left_lineage.get("branch_tick") == right_lineage.get("branch_tick"),
             "null pair branch tick differs")
    _require(type(left_lineage.get("branch_tick")) is int
             and left_lineage["branch_tick"] < ticks[0],
             "null pair branch tick differs")
    for index, tick in enumerate(ticks):
        left, right = (rows[branch][index] for branch in BRANCHES)
        for field in ("sim_tick", "condition_id", "seed", "source_run_id",
                      "world_state_b64", "world_state_sha256"):
            _require(left[field] == right[field],
                     f"null pair tick {tick} {field} differs")
        for seat in seats:
            for field in ("command_mask", "action_events", "message_events"):
                key = f"{field}.seat_{seat}"
                _require(left[key] == right[key],
                         f"null pair tick {tick} {key} differs")
            key = f"observation.images.seat_{seat}"
            images = [datasets[branch][index][key] for branch in BRANCHES]
            _require(np.array_equal(images[0].numpy(), images[1].numpy()),
                     f"null pair decoded pixels differ for seat {seat} tick {tick}")
    _require(manifests["control"]["uncompressed_frame_sha256"] ==
             manifests["null_repeat"]["uncompressed_frame_sha256"],
             "null pair source frame hashes differ")
    return {"status": "verified_dataset_pair", "pair_id": pair_id, "ticks": ticks,
            "seats": seats, "manifests": {
                branch: sha256_file(root / branch / "thaw_export_manifest.json")
                for branch in BRANCHES}}


def publish_null_pair(*, trace: Path, source_report: Path, view_report: Path,
                      view_files: dict[int, Path],
                      gate_reports: dict[int, Path | list[Path]],
                      pair_report: Path, fps: int, out_dir: Path) -> dict:
    """Use the P6 producer and official writer for a short free null trajectory."""
    source, views, pair = (_read(path) for path in
                           (source_report, view_report, pair_report))
    seats = sorted(view_files)
    ticks = views.get("capture_ticks")
    _require(seats and seats == sorted(gate_reports) == views.get("seat_ids")
             and seats == list(range(len(seats)))
             and isinstance(ticks, list) and ticks
             and all(type(tick) is int for tick in ticks)
             and ticks == sorted(set(ticks)) and source.get("capture_ticks") == ticks,
             "null pair needs complete ordered seat capture ticks")
    tick_rate = (source.get("source") or {}).get("tick_rate")
    _require(type(tick_rate) is int and tick_rate > 0
             and type(fps) is int and fps > 0 and tick_rate % fps == 0
             and all(right - left == tick_rate // fps
                     for left, right in zip(ticks, ticks[1:])),
             "null pair capture ticks do not match source frame rate")
    lineage = pair.get("lineage") or {}
    pair_id = lineage.get("pair_id")
    _require(isinstance(pair_id, str) and bool(pair_id)
             and pair.get("passed") is True and pair.get("null_equal_raw_bytes") is True,
             "null pair report did not pass")
    capture_values: dict[str, dict[int, list[dict]]] = {
        branch: {seat: [] for seat in seats} for branch in BRANCHES}
    snapshots: dict[str, dict[int, Path]] = {branch: {} for branch in BRANCHES}
    viewer_hash = None
    for seat in seats:
        paths = gate_reports[seat]
        paths = [paths] if isinstance(paths, Path) else paths
        _require(isinstance(paths, list) and len(paths) == len(ticks),
                 f"seat {seat} needs one rendered gate per capture tick")
        gates = {}
        for gate_path in paths:
            gate_path = Path(gate_path)
            gate = _read(gate_path)
            gate_tick = gate.get("tick")
            _require(type(gate_tick) is int and gate_tick in ticks
                     and gate_tick not in gates,
                     f"seat {seat} rendered gates repeat or omit a tick")
            gates[gate_tick] = (gate_path, gate)
        _require(sorted(gates) == ticks,
                 f"seat {seat} rendered gates differ from capture ticks")
        for tick in ticks:
            gate_path, gate = gates[tick]
            checked = null_frame_gate.check_inputs(
                pair_report=pair_report, source_report=source_report,
                view_report=view_report, trace=trace,
                seat_messages=view_files[seat], seat=seat, tick=tick)
            _require(gate.get("passed") is True and gate.get("pixels_equal") is True
                     and gate.get("pair_id") == pair_id
                     and all(gate.get(key) == checked[key] for key in (
                         "pair_report_sha256", "source_report_sha256",
                         "view_report_sha256", "source_trace_sha256",
                         "seat_messages_sha256", "branch_tick", "tick", "seat")),
                     f"seat {seat} tick {tick} rendered gate differs from its source")
            current_viewer = gate.get("viewer_binary_sha256")
            _require(isinstance(current_viewer, str) and len(current_viewer) == 64
                     and (viewer_hash is None or viewer_hash == current_viewer),
                     "null pair renderer builds differ")
            viewer_hash = current_viewer
            for branch in BRANCHES:
                capture_path = gate_path.parent / branch / "report.json"
                capture = _read(capture_path)
                claim = (gate.get("captures") or {}).get(branch) or {}
                _require(claim.get("report_sha256") == sha256_file(capture_path)
                         and claim.get("world") == capture.get("world")
                         and claim.get("frame") == capture.get("frame")
                         and claim.get("seat_prefix_sha256") ==
                         capture.get("seat_prefix_sha256")
                         and claim.get("truth_overlays") is False
                         and claim.get("camera", gate.get("camera", LEGACY_CAMERA))
                         == gate.get("camera", LEGACY_CAMERA) == capture.get("camera")
                         and capture.get("viewer_binary_sha256") == viewer_hash,
                         f"seat {seat} tick {tick} {branch} capture differs from gate")
                capture_values[branch][seat].append(capture)
                snapshot = checked["snapshots"][branch]
                _require(tick not in snapshots[branch]
                         or snapshots[branch][tick] == snapshot,
                         "null pair seats use different branch snapshots")
                snapshots[branch][tick] = snapshot
            _require(capture_values["control"][seat][-1]["frame"]["pixel_sha256"] ==
                     capture_values["null_repeat"][seat][-1]["frame"]["pixel_sha256"],
                     f"null pair seat {seat} tick {tick} rendered pixels differ")
    _require(not out_dir.exists(), "output directory already exists")
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".thaw-null-pair-", dir=out_dir.parent) as scratch:
        stage = Path(scratch) / "pair"
        stage.mkdir()
        branch_rows = {}
        for branch in BRANCHES:
            source_rows = pair["null"]["control" if branch == "control" else "repeat"]
            branch_rows[branch] = {row.get("tick"): row for row in source_rows
                                   if isinstance(row, dict)}
            _require(all(tick in branch_rows[branch] for tick in ticks),
                     f"{branch} capture tick missing from pair")
        for branch in BRANCHES:
            capture_reports = {}
            snapshot_dir = snapshots[branch][ticks[0]].parent
            for tick in ticks:
                _require(snapshots[branch][tick] ==
                         snapshot_dir / f"tick_{tick:08d}.msgpack",
                         f"{branch} retained snapshots do not form one series")
            for seat in seats:
                series_path = stage / "captures" / branch / f"seat_{seat}.json"
                series_path.parent.mkdir(parents=True, exist_ok=True)
                series_path.write_text(json.dumps({
                    "schema_version": 1, "passed": True, "seat": seat,
                    "ticks": ticks, "interval_ticks": tick_rate // fps,
                    "frames": capture_values[branch][seat],
                }, sort_keys=True) + "\n")
                capture_reports[seat] = series_path
            rows, input_lineage = assemble_rows(
                trace=trace, source_report_path=source_report,
                view_report_path=view_report, view_files=view_files,
                capture_reports=capture_reports, snapshot_dir=snapshot_dir,
                fps=fps, branch_id=f"{pair_id}:{branch}",
                branch_timeline={tick: branch_rows[branch][tick] for tick in ticks})
            for seat in seats:
                input_lineage["capture_reports"][str(seat)]["path"] = str(
                    (out_dir / "captures" / branch / f"seat_{seat}.json").resolve())
            destination = stage / branch
            write_episode(destination, rows, tick_rate=input_lineage["tick_rate"], fps=fps,
                          camera=input_lineage["camera"])
            manifest_path = destination / "thaw_export_manifest.json"
            manifest = _read(manifest_path)
            manifest["input_lineage"] = input_lineage
            manifest["pair_lineage"] = {
                "pair_id": pair_id, "branch": branch,
                "branch_tick": lineage["branch_tick"],
            }
            manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n")
        verify_pair(stage, pair_id=pair_id, ticks=ticks, seats=seats)
        stage.rename(out_dir)
        try:
            return verify_pair(out_dir, pair_id=pair_id, ticks=ticks, seats=seats)
        except Exception:
            shutil.rmtree(out_dir)
            raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("trace", "source-report", "view-report", "pair-report", "out-dir"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--view-file", action="append", required=True, metavar="SEAT=PATH")
    parser.add_argument("--gate-report", action="append", required=True, metavar="SEAT=PATH")
    parser.add_argument("--fps", required=True, type=int)
    args = parser.parse_args(argv)
    try:
        gate_reports: dict[int, list[Path]] = {}
        for value in args.gate_report:
            seat_text, separator, path = value.partition("=")
            _require(bool(separator and path), "gate report must be SEAT=PATH")
            seat = int(seat_text)
            _require(seat >= 0, "gate report seat must be nonnegative")
            gate_reports.setdefault(seat, []).append(Path(path))
        result = publish_null_pair(
            trace=args.trace, source_report=args.source_report,
            view_report=args.view_report, pair_report=args.pair_report,
            view_files=_seat_paths(args.view_file),
            gate_reports=gate_reports, fps=args.fps,
            out_dir=args.out_dir)
    except (OSError, ValueError, TypeError, KeyError, IndexError, RuntimeError) as exc:
        parser.exit(2, f"P6 NULL EXPORT BLOCKED: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

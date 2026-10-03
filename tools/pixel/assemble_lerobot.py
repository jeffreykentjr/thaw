#!/usr/bin/env python3
"""Assemble one P6 LeRobot episode from verified replay and seat captures.

This consumes reports made by the replay, filtered-view and offline-capture
steps. It does not replay, render, or contact a model. Every image and state
is checked against the report that produced it before the dataset is written.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Iterator
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import tomllib

import numpy as np
from PIL import Image

from tools.engine.witness import canonical_snapshot
from tools.pixel.lerobot_schema import (
    CAMERAS, CaptureRow, integer_tick_rate, sha256_file, write_episode,
)
from tools.pixel.verify_lerobot import ExportError, verify_export
from tools.seat import replay_session

MAX_BOUNDED_WINDOW_FRAMES = 128


class AssemblyError(ValueError):
    """The candidate artifacts cannot form an aligned P6 episode."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AssemblyError(message)


def _read_json(path: Path) -> dict:
    value = json.loads(path.read_text())
    _require(isinstance(value, dict), f"{path} must contain an object")
    return value


def _corruption_can_inject(session: replay_session.Session, source: dict) -> bool:
    """Only a verified, injection-free episode config permits inbox joins."""
    name = session.header.get("config")
    digest = session.header.get("config_sha256")
    if (not isinstance(name, str) or not name or "/" in name or ".." in name
            or name != source.get("config") or not isinstance(digest, str)
            or digest != source.get("config_sha256")):
        return True
    path = Path(__file__).resolve().parents[2] / "episodes" / f"{name}.toml"
    try:
        contents = path.read_bytes()
        if hashlib.sha256(contents).hexdigest() != digest:
            return True
        corruption = tomllib.loads(contents.decode())["corruption"]
    except (OSError, UnicodeError, ValueError, KeyError, TypeError):
        return True
    if not isinstance(corruption, dict):
        return True
    base_rate = corruption.get("base_rate")
    schedule = corruption.get("schedule", [])
    schedule_draw = corruption.get("schedule_draw")
    return (isinstance(base_rate, bool) or not isinstance(base_rate, (int, float))
            or base_rate != 0 or not isinstance(schedule, list) or bool(schedule)
            or schedule_draw is not None)


def _seat_file(path: Path, seat: int) -> tuple[list[dict], dict[int, tuple[str, dict]]]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    _require(rows and rows[0].get("type") == "hello", f"seat {seat} lacks hello")
    _require(rows[0].get("seat") == seat, f"seat {seat} hello differs")
    _require(all(row.get("type") in ("hello", "view") for row in rows),
             f"seat {seat} contains unsupported message types")
    views = {}
    prefix_hash = hashlib.sha256()
    previous = -1
    for row in rows:
        prefix_hash.update(json.dumps(row, separators=(",", ":")).encode() + b"\n")
        if row["type"] != "view":
            continue
        tick = row.get("tick")
        _require(isinstance(tick, int) and tick > previous
                 and row.get("obs", {}).get("tick") == tick,
                 f"seat {seat} views repeat, reverse, or disagree on tick")
        previous = tick
        views[tick] = (prefix_hash.hexdigest(), row)
    return rows, views


def _record_camera(record: dict, label: str) -> str:
    """Return an allowlisted capture camera whose recorded projection matches.

    A follow report written before the camera fields has no projection and no
    HUD flag; any other report must carry the allowlisted values.
    """
    camera = record.get("camera")
    _require(isinstance(camera, str) and camera in CAMERAS,
             f"{label} has an unknown capture camera: {camera!r}")
    legacy = (camera == "scientist_follow_snap"
              and "projection" not in record and "world_only" not in record)
    _require(legacy or (record.get("projection") == CAMERAS[camera]["projection"]
                        and record.get("world_only") is CAMERAS[camera]["world_only"]),
             f"{label} camera {camera} projection differs from the allowlist")
    return camera


def _dataset_camera(reports: dict[int, dict]) -> str:
    """Require one allowlisted camera across every seat and frame."""
    cameras = set()
    for seat, report in reports.items():
        if "camera" in report:
            cameras.add(_record_camera(report, f"seat {seat} capture series"))
        for frame in report.get("frames") or []:
            _require(isinstance(frame, dict), f"seat {seat} capture frame is malformed")
            cameras.add(_record_camera(frame, f"seat {seat} tick {frame.get('tick')}"))
    _require(len(cameras) == 1,
             f"one dataset needs one capture camera, got {sorted(cameras)}")
    return cameras.pop()


def _captured_frame(record: dict, *, seat: int, tick: int, expected: dict,
                    seat_file_hash: str, prefix_sha256: str, view: dict,
                    snapshot: bytes, viewer_hash: str | None,
                    camera: str) -> tuple[np.ndarray, str]:
    _require(record.get("schema_version") == 1 and record.get("passed")
             and record.get("seat") == seat and record.get("tick") == tick,
             f"seat {seat} tick {tick} capture report failed or differs")
    _require(record.get("seat_messages_sha256") == seat_file_hash,
             f"seat {seat} message file differs from capture")
    _require(record.get("seat_prefix_sha256") == prefix_sha256,
             f"seat {seat} tick {tick} message prefix differs")
    _require(record.get("selected_view_sha256") == hashlib.sha256(
        json.dumps(view, sort_keys=True).encode()).hexdigest(),
        f"seat {seat} tick {tick} selected view differs")
    _require(record.get("truth_overlays") is False
             and _record_camera(record, f"seat {seat} tick {tick}") == camera,
             f"seat {seat} tick {tick} is not a seat-only {camera} capture")
    world = record.get("world") or {}
    _require(world.get("raw_sha256") == expected["raw_sha256"]
             == hashlib.sha256(snapshot).hexdigest()
             and world.get("canonical_sha256") == expected["canonical_sha256"]
             == hashlib.sha256(canonical_snapshot(snapshot)).hexdigest(),
             f"seat {seat} tick {tick} snapshot differs from replay timeline")
    current_viewer = record.get("viewer_binary_sha256")
    _require(isinstance(current_viewer, str) and len(current_viewer) == 64
             and (viewer_hash is None or viewer_hash == current_viewer),
             f"seat {seat} tick {tick} renderer build differs")
    frame = record.get("frame") or {}
    path = Path(frame.get("png", ""))
    _require(path.is_file() and sha256_file(path) == frame.get("png_sha256"),
             f"seat {seat} tick {tick} PNG differs")
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        _require(list(rgba.size) == frame.get("size"),
                 f"seat {seat} tick {tick} frame size differs")
        _require(hashlib.sha256(rgba.tobytes()).hexdigest() == frame.get("pixel_sha256"),
                 f"seat {seat} tick {tick} pixels differ")
        rgb = np.array(rgba.convert("RGB"), dtype=np.uint8)
    return rgb, current_viewer


def _events(session: replay_session.Session, ticks: list[int], seats: list[int],
            *, corruption_can_inject: bool = False,
            window_start_tick: int | None = None) -> tuple[dict, dict]:
    """Keep original command and trace-backed message fields on capture rows.

    A row stores commands with landing ticks after the preceding capture and
    through its own capture tick. A command landing at tick T affects a later
    snapshot, beginning at T+1; its placement in row T is a storage
    convention. A full-source first row also stores earlier commands. A
    bounded window includes only actions from its first frame interval. Message
    joins may retain earlier trace-backed sends when their delivery or first
    observation falls inside the window.
    """
    events = {(tick, seat): {"actions": [], "messages": []}
              for tick in ticks for seat in seats}
    counts = {kind: 0 for kind in ("send", "receipt", "delivery", "observed")}
    unreceipted_sends = set()
    next_receipt_seq = {}
    next_delivery_seq = {}
    deliveries = {}
    message_candidates = []

    def queue(seat: int, event_tick: int, event: dict, send_order: int) -> None:
        message_candidates.append((seat, event_tick, event, send_order))

    for command in session.commands:
        if window_start_tick is not None and command.tick > ticks[-1]:
            continue
        _require(command.agent_id in seats,
                 f"command for seat {command.agent_id} has no image channel")
        if window_start_tick is None or command.tick >= window_start_tick:
            target = next((tick for tick in ticks if command.tick <= tick), None)
            _require(target is not None,
                     f"command at tick {command.tick} lies after the final capture")
            event = {"name": command.name, "args": command.args,
                     "landing_tick": command.tick, "agent_id": command.agent_id,
                     "step": command.step, "trace_order": command.order}
            events[target, command.agent_id]["actions"].append(event)
        if command.name == "send_message":
            queue(command.agent_id, command.tick, {
                "kind": "send", "event_tick": command.tick,
                "landing_tick": command.tick,
                "agent_id": command.agent_id, "args": command.args,
                "step": command.step, "trace_order": command.order,
            }, command.order)
            step = session.steps[command.order] if command.order < len(session.steps) else {}
            _require(not step or (step.get("action_name") == command.name
                     and step.get("step") == command.step),
                     "send command and original trace row differ")
            receipts = step.get("message_receipts")
            metadata_receipts = (step.get("tool_metadata") or {}).get("message_receipts")
            _require(receipts is None or metadata_receipts is None
                     or receipts == metadata_receipts,
                     "send receipt fields disagree within the trace")
            receipts = receipts if receipts is not None else metadata_receipts
            if receipts is None or receipts == []:
                unreceipted_sends.add(command.order)
                continue
            _require(isinstance(receipts, list), "send receipts are not a list")
            for receipt in receipts:
                _require(isinstance(receipt, dict)
                         and isinstance(receipt.get("tick"), int)
                         and receipt["tick"] == command.tick_after
                         and isinstance(receipt.get("delivered_to"), list)
                         and all(isinstance(seat, int) and seat in seats
                                 for seat in receipt["delivered_to"]),
                         "send receipt tick or recipients differ from source")
                sequence_key = (command.agent_id, receipt["tick"])
                receipt_seq = next_receipt_seq.get(sequence_key, 0)
                next_receipt_seq[sequence_key] = receipt_seq + 1
                queue(command.agent_id, receipt["tick"], {
                    "kind": "receipt", "event_tick": receipt["tick"],
                    "sender": command.agent_id, "seq": receipt_seq,
                    "landing_tick": command.tick, "step": command.step,
                    "trace_order": command.order,
                    "receipt": receipt,
                }, command.order)
                for recipient in receipt["delivered_to"]:
                    _require(receipt.get("status") == "delivered",
                             "non-delivered receipt names a recipient")
                    # FogTracker numbers messages within each recipient's
                    # observation, so a delivery to a different seat does not
                    # consume this seat's inbox sequence number.
                    delivery_key = (recipient, command.agent_id, receipt["tick"])
                    delivery_seq = next_delivery_seq.get(delivery_key, 0)
                    next_delivery_seq[delivery_key] = delivery_seq + 1
                    deliveries[(*delivery_key, delivery_seq)] = (
                        receipt_seq, command.order)
                    queue(recipient, receipt["tick"], {
                        "kind": "delivery", "event_tick": receipt["tick"],
                        "sender": command.agent_id, "recipient": recipient,
                        "seq": delivery_seq, "receipt_seq": receipt_seq,
                        "landing_tick": command.tick,
                        "step": command.step, "trace_order": command.order,
                        "args": command.args,
                        "receipt": receipt,
                    }, command.order)
    observed_keys = set()
    observation_batches = {}
    unverified_inbox_references = 0
    for row_order, row in enumerate(session.steps):
        observed_tick = row.get("tick_before")
        if (window_start_tick is not None
                and (not isinstance(observed_tick, int)
                     or not window_start_tick <= observed_tick <= ticks[-1])):
            continue
        for reference in row.get("inbox_rendered") or ():
            if corruption_can_inject:
                # The runner's recipient-local sequence omits message IDs.
                # An injected message can collide with a real delivery when
                # the real inbox entry was omitted by the observation cap.
                unverified_inbox_references += 1
                continue
            _require(isinstance(reference, (list, tuple)) and len(reference) == 3,
                     "inbox reference is not sender/tick/seq")
            sender, sent_tick, seq = reference
            recipient = row.get("agent_id")
            key = (recipient, sender, sent_tick, seq)
            _require(key not in observed_keys, "inbox reference repeats")
            observed_keys.add(key)
            batch_key = (recipient, sender, sent_tick)
            _require(observation_batches.setdefault(batch_key, row_order) == row_order,
                     "ambiguous inbox observation batches")
            delivery = deliveries.get(key)
            _require(delivery is not None,
                     "inbox reference has no verified source delivery")
            receipt_seq, send_order = delivery
            _require(isinstance(observed_tick, int) and observed_tick >= sent_tick,
                     "inbox observation tick precedes delivery")
            queue(recipient, observed_tick, {
                "kind": "observed", "event_tick": observed_tick,
                "sender": sender, "recipient": recipient,
                "message_tick": sent_tick, "seq": seq,
                "receipt_seq": receipt_seq,
                "step": row.get("step"), "trace_order": row_order,
            }, send_order)
    active_sends = {send_order for _, event_tick, _, send_order in message_candidates
                    if window_start_tick is None
                    or window_start_tick <= event_tick <= ticks[-1]}
    if window_start_tick is not None:
        _require(not unreceipted_sends & active_sends,
                 "message window contains send without trace-backed receipt")
        _require(not any(event["kind"] in ("receipt", "delivery")
                         and event_tick > ticks[-1] and send_order in active_sends
                         for _, event_tick, event, send_order in message_candidates),
                 "message sent inside window resolves after final capture")
    for seat, event_tick, event, send_order in message_candidates:
        if window_start_tick is not None and not (
            window_start_tick <= event_tick <= ticks[-1]
            or (event_tick < window_start_tick and send_order in active_sends
                and event["kind"] in ("send", "receipt", "delivery"))
        ):
            continue
        target = next((tick for tick in ticks if event_tick <= tick), None)
        _require(target is not None,
                 f"message at tick {event_tick} lies after the final capture")
        if window_start_tick is not None and event_tick < window_start_tick:
            event = {**event, "window_context": True}
        events[target, seat]["messages"].append(event)
        counts[event["kind"]] += 1
    send_without_receipts = len(unreceipted_sends & active_sends)
    kind_order = {"send": 0, "receipt": 1, "delivery": 2, "observed": 3}
    for seat_events in events.values():
        seat_events["messages"].sort(key=lambda event: (
            event["event_tick"], event.get("sender", event.get("agent_id")),
            event.get("seq", -1), kind_order[event["kind"]],
            event.get("trace_order", -1)))
    return events, {"source": "original_trace", "event_counts": counts,
                    "send_commands_without_receipts": send_without_receipts,
                    "observed": ("unavailable_corruption_without_spectator_ids"
                                 if corruption_can_inject else "receipt_joined"),
                    "unverified_inbox_references": unverified_inbox_references,
                    "injected": "unavailable_without_spectator_recording"}


def assemble_rows(*, trace: Path, source_report_path: Path,
                  view_report_path: Path, view_files: dict[int, Path],
                  capture_reports: dict[int, Path], snapshot_dir: Path,
                  fps: int, branch_id: str = "source",
                  branch_timeline: dict[int, dict] | None = None,
                  bounded_window: bool = False,
                  stream: bool = False) -> tuple[list[CaptureRow] | Callable[[], Iterator[CaptureRow]], dict]:
    """Check source joins and return rows or a repeatable row stream."""
    source = _read_json(source_report_path)
    views = _read_json(view_report_path)
    _require(source.get("schema_version") == 1 and source.get("passed")
             and source.get("timeline_equal") and not source.get("missing_capture_ticks"),
             "P6.1 source replay did not pass")
    source_meta = source.get("source") or {}
    trace_sha = ((source_meta.get("artifacts") or {}).get("trace") or {}).get("sha256")
    sim_sha = (source_meta.get("sim_binary") or {}).get("sha256")
    _require(trace_sha == sha256_file(trace) and isinstance(sim_sha, str),
             "source trace or sim binary identity differs")
    _require(views.get("schema_version") == 1 and views.get("passed")
             and views.get("source_report_sha256") == sha256_file(source_report_path)
             and views.get("source_trace_sha256") == trace_sha
             and views.get("source_sim_sha256") == sim_sha,
             "filtered seat-view report does not descend from this replay")
    ticks = source.get("capture_ticks")
    if bounded_window:
        _require(isinstance(ticks, list)
                 and 3 <= len(ticks) <= MAX_BOUNDED_WINDOW_FRAMES,
                 f"bounded window needs 3 to {MAX_BOUNDED_WINDOW_FRAMES} frames")
    seats = sorted(view_files)
    _require(isinstance(ticks, list) and ticks and ticks == sorted(set(ticks))
             and ticks == views.get("capture_ticks") and seats == views.get("seat_ids")
             and seats == sorted(capture_reports) and seats == list(range(len(seats))),
             "capture ticks or seat IDs differ across reports")
    session = replay_session.load_session(trace)
    _require(session.header.get("seed") == source.get("seed") == views.get("seed"),
             "source seed differs")
    try:
        tick_rate = integer_tick_rate(session.header.get("tick_rate"))
        source_tick_rate = integer_tick_rate(source_meta.get("tick_rate"))
    except ValueError as exc:
        raise AssemblyError("capture FPS must divide the recorded tick rate") from exc
    _require(fps > 0 and tick_rate % fps == 0 and source_tick_rate == tick_rate,
             "capture FPS must divide the recorded tick rate")
    interval = tick_rate // fps
    _require(all(right - left == interval for left, right in zip(ticks, ticks[1:])),
             "capture ticks do not match the requested FPS")
    timeline = {row["tick"]: row for row in source.get("timeline", [])}
    _require(all(tick in timeline for tick in ticks), "capture tick missing from replay timeline")
    _require(isinstance(branch_id, str) and bool(branch_id), "branch ID is required")
    if branch_timeline is not None:
        _require(branch_id != "source" and set(branch_timeline) == set(ticks)
                 and all(isinstance(branch_timeline[tick], dict)
                         and branch_timeline[tick].get("tick") == tick
                         and branch_timeline[tick].get("canonical_sha256")
                         == timeline[tick].get("canonical_sha256") for tick in ticks),
                 "branch capture timeline differs from source canonical state")
    files = {}
    reports = {}
    for seat in seats:
        _, files[seat] = _seat_file(view_files[seat], seat)
        _require(sorted(files[seat]) == ticks,
                 f"seat {seat} filtered views differ from capture schedule")
        _require((views.get("seat_files_sha256") or {}).get(f"seat_{seat}.jsonl")
                 == sha256_file(view_files[seat]),
                 f"seat {seat} file differs from the verified seat-view report")
        report = _read_json(capture_reports[seat])
        if branch_timeline is not None and len(ticks) == 1 and "frame" in report:
            report = {"schema_version": report.get("schema_version"),
                      "passed": report.get("passed"), "seat": report.get("seat"),
                      "ticks": ticks, "interval_ticks": interval,
                      "frames": [report]}
        _require(report.get("schema_version") == 1 and report.get("passed")
                 and report.get("seat") == seat and report.get("ticks") == ticks
                 and report.get("interval_ticks") == interval
                 and len(report.get("frames", [])) == len(ticks),
                 f"seat {seat} capture series differs")
        reports[seat] = report
    camera = _dataset_camera(reports)
    window_start_tick = max(0, ticks[0] - interval + 1) if bounded_window else None
    events, message_coverage = _events(
        session, ticks, seats,
        corruption_can_inject=_corruption_can_inject(session, source_meta),
        window_start_tick=window_start_tick)
    condition = source.get("condition")
    _require(isinstance(condition, str) and condition == views.get("condition"),
             "source condition differs")
    run_id = session.header.get("run_id") or f"trace-sha256:{trace_sha}"
    seat_file_hashes = {seat: sha256_file(view_files[seat]) for seat in seats}

    def row_stream():
        viewer_hash = None
        for index, tick in enumerate(ticks):
            snapshot = (snapshot_dir / f"tick_{tick:08d}.msgpack").read_bytes()
            state = canonical_snapshot(snapshot)
            expected = branch_timeline[tick] if branch_timeline is not None else timeline[tick]
            images = []
            actions = []
            messages = []
            for seat in seats:
                prefix_sha256, view = files[seat][tick]
                frame, viewer_hash = _captured_frame(
                    reports[seat]["frames"][index], seat=seat, tick=tick,
                    expected=expected, seat_file_hash=seat_file_hashes[seat],
                    prefix_sha256=prefix_sha256, view=view, snapshot=snapshot,
                    viewer_hash=viewer_hash, camera=camera)
                images.append(frame)
                actions.append(tuple(events[tick, seat]["actions"]))
                messages.append(tuple(events[tick, seat]["messages"]))
            yield CaptureRow(
                sim_tick=tick, condition_id=condition, seed=source["seed"],
                branch_id=branch_id, source_run_id=run_id, world_state=state,
                seat_images=tuple(images), action_events=tuple(actions),
                message_events=tuple(messages))

    return (row_stream if stream else list(row_stream())), {
        "tick_rate": tick_rate, "fps": fps,
        "capture_scope": "bounded_window" if bounded_window else "full_source",
        "camera": camera,
        "action_tick_range": ([window_start_tick, ticks[-1]]
                              if bounded_window else None),
        "viewer_binary_sha256": reports[seats[0]]["frames"][0].get(
            "viewer_binary_sha256"),
        "source_report_sha256": sha256_file(source_report_path),
        "view_report_sha256": sha256_file(view_report_path),
        "trace_sha256": trace_sha,
        "seat_view_files": {
            str(seat): {"path": str(view_files[seat]), "sha256": sha256_file(view_files[seat])}
            for seat in seats
        },
        "capture_reports": {
            str(seat): {"path": str(capture_reports[seat]),
                        "sha256": sha256_file(capture_reports[seat])}
            for seat in seats
        },
        "source_pngs": {
            str(seat): {str(tick): {
                "path": reports[seat]["frames"][index]["frame"]["png"],
                "sha256": reports[seat]["frames"][index]["frame"]["png_sha256"],
            } for index, tick in enumerate(ticks)} for seat in seats
        },
        "message_coverage": message_coverage,
    }


def _seat_paths(values: list[str]) -> dict[int, Path]:
    paths = {}
    for value in values:
        seat_text, separator, path = value.partition("=")
        if not separator or not path:
            raise AssemblyError("seat input must be SEAT=PATH")
        seat = int(seat_text)
        if seat < 0 or seat in paths:
            raise AssemblyError("seat inputs must have unique nonnegative IDs")
        paths[seat] = Path(path)
    return paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--trace", required=True, type=Path)
    parser.add_argument("--source-report", required=True, type=Path)
    parser.add_argument("--view-report", required=True, type=Path)
    parser.add_argument("--view-file", action="append", required=True, metavar="SEAT=PATH")
    parser.add_argument("--capture-report", action="append", required=True,
                        metavar="SEAT=PATH")
    parser.add_argument("--snapshot-dir", required=True, type=Path)
    parser.add_argument("--fps", required=True, type=int)
    parser.add_argument("--bounded-window", action="store_true",
                        help="include actions in the captured tick window and "
                             "trace-backed message boundary context")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        rows, lineage = assemble_rows(
            trace=args.trace, source_report_path=args.source_report,
            view_report_path=args.view_report,
            view_files=_seat_paths(args.view_file),
            capture_reports=_seat_paths(args.capture_report),
            snapshot_dir=args.snapshot_dir, fps=args.fps,
            bounded_window=args.bounded_window, stream=True)
        if args.out_dir.exists():
            raise FileExistsError(args.out_dir)
        args.out_dir.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".thaw-p6-export-",
                                         dir=args.out_dir.parent) as scratch:
            candidate = Path(scratch) / "dataset"
            write_episode(candidate, rows, tick_rate=lineage["tick_rate"], fps=args.fps,
                          camera=lineage["camera"])
            manifest_path = candidate / "thaw_export_manifest.json"
            manifest = _read_json(manifest_path)
            manifest["input_lineage"] = lineage
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
            verify_export(candidate)
            candidate.rename(args.out_dir)
            verified = False
            try:
                verify_export(args.out_dir)
                verified = True
            finally:
                if not verified:
                    shutil.rmtree(args.out_dir)
    except (AssemblyError, ExportError, OSError, ValueError, KeyError,
            TypeError, RuntimeError, IndexError) as exc:
        parser.exit(2, f"P6 ASSEMBLY BLOCKED: {exc}\n")
    count = len(rows) if isinstance(rows, list) else len(_read_json(
        args.source_report)["capture_ticks"])
    print(f"WROTE {count} aligned capture rows to {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Render one restored control/intervention pair for a single filtered seat.

``--camera`` picks the capture camera (``follow`` or ``ego``). Every branch
renders with it, and the export refuses a pair whose frames name another.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from tools.engine.witness import canonical_snapshot
from tools.pixel.lerobot_schema import CaptureRow, write_episode
from tools.pixel.verify_lerobot import verify_export
from tools.seat import offline_capture, replay_session


class PairExportError(ValueError):
    """A branch or seat input cannot support a paired pixel export."""


def _require(ok: bool, reason: str) -> None:
    if not ok:
        raise PairExportError(reason)


def _read(path: Path) -> dict:
    value = json.loads(path.read_text())
    _require(isinstance(value, dict), f"expected a JSON object: {path}")
    return value


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _validated_views(branch_views: dict, branches: tuple[str, ...], ticks: list[int],
                     seat: int, dispatch_tick: int, first_view: int,
                     inboxes: dict | None = None) -> None:
    expected = list(range(ticks[0] + 1, ticks[-1] + 1))
    for branch in branches:
        rows = branch_views.get(branch)
        _require(isinstance(rows, list)
                 and [row.get("tick") for row in rows] == expected
                 and all(row.get("obs", {}).get("tick") == row["tick"]
                         and row["obs"].get("agent", {}).get("id") == seat
                         and "routes" not in row["obs"] for row in rows),
                 f"{branch} filtered seat views are missing or misattributed")
    inboxes = inboxes or {branch: [] for branch in branches}
    for branch in branches:
        rows = inboxes.get(branch) or []
        _require(not rows or [row.get("tick") for row in rows] == expected,
                 f"{branch} recipient inbox ticks differ from branch views")
    def signal_at(branch: str, index: int) -> tuple[dict, list]:
        return (branch_views[branch][index],
                (inboxes.get(branch) or [])[index].get("messages", [])
                if inboxes.get(branch) else [])
    _require(all(signal_at("control", index) == signal_at("null_repeat", index)
                 for index in range(len(expected)))
             and all(signal_at("control", index) == signal_at("intervention", index)
                     for index, tick in enumerate(expected) if tick <= dispatch_tick)
             and next((tick for index, tick in enumerate(expected)
                       if signal_at("control", index) !=
                       signal_at("intervention", index)), None) == first_view,
             "filtered branch views differ before dispatch or not at the claimed tick")


def _intervention(payload: dict, sender: int, seat: int, dispatch_tick: int) -> str:
    if (sender == seat and set(payload) == {"Move"}
            and isinstance(payload["Move"], dict)
            and isinstance(payload["Move"].get("target"), dict)):
        return "move_to"
    if (sender == seat and set(payload) == {"Gather"}
            and isinstance(payload["Gather"], dict)
            and set(payload["Gather"]) == {"resource_node"}
            and type(payload["Gather"]["resource_node"]) is int
            and payload["Gather"]["resource_node"] >= 0):
        return "gather"
    send = payload.get("SendMessage") if set(payload) == {"SendMessage"} else None
    message = send.get("message") if isinstance(send, dict) else None
    note = message.get("payload", {}).get("Note") if isinstance(message, dict) else None
    _require(sender != seat and isinstance(note, dict)
             and isinstance(note.get("text"), str) and note["text"]
             and send.get("target") == {"Agent": seat}
             and message.get("sender") == sender
             and message.get("tick") == dispatch_tick,
             "paired pixel exporter supports Move or Gather by the observed seat, or a directed Note to it")
    return "send_message"


def _delivered_notes(inboxes: dict, ticks: list[int], sender: int, seat: int,
                     payload: dict, dispatch_tick: int) -> dict[int, dict]:
    expected = payload["SendMessage"]["message"]["payload"]
    _require(all(len(inboxes.get(branch) or []) == ticks[-1] - ticks[0]
                 for branch in ("control", "null_repeat", "intervention")),
             "directed Note pair lacks exact recipient inbox observations")
    _require(all(not row.get("messages") for branch in ("control", "null_repeat")
                 for row in inboxes[branch]),
             "withheld or null branch delivered an unexpected message")
    deliveries = {}
    for row in inboxes["intervention"]:
        for message in row.get("messages") or []:
            tick = row["tick"]
            _require(tick in ticks and tick > dispatch_tick
                     and message == {"sender": sender, "tick": tick,
                                     "payload": expected},
                     "recipient delivery differs from the directed Note")
            _require(tick not in deliveries, "directed Note was delivered twice")
            deliveries[tick] = {"kind": "delivery", "event_tick": tick,
                                "sender": sender, "recipient": seat,
                                "payload": expected}
    _require(len(deliveries) == 1, "directed Note did not reach the recipient")
    return deliveries


def _validated_snapshots(retained: dict, timelines: dict, branches: tuple[str, ...],
                         ticks: list[int]) -> tuple[dict, dict, dict]:
    paths = {branch: {} for branch in branches}
    raw_states = {branch: {} for branch in branches}
    canonical_states = {branch: {} for branch in branches}
    for branch in branches:
        _require(isinstance(timelines[branch], list), f"{branch} timeline missing")
        rows = {row.get("tick"): row for row in timelines[branch]}
        claims = retained.get(branch) or {}
        first_path = Path((claims.get(str(ticks[0])) or {}).get("path", ""))
        folder = first_path.parent
        for tick in ticks:
            claim = claims.get(str(tick)) or {}
            path = Path(claim.get("path", ""))
            _require(path == folder / f"tick_{tick:08d}.msgpack",
                     f"{branch} tick {tick} snapshot path is not the rendered series path")
            _require(path.is_file() and tick in rows,
                     f"{branch} tick {tick} snapshot missing")
            raw = path.read_bytes()
            canonical = canonical_snapshot(raw)
            _require(claim.get("raw_sha256") == rows[tick].get("raw_sha256") == _sha(raw)
                     and claim.get("canonical_sha256") == rows[tick].get(
                         "canonical_sha256") == _sha(canonical),
                     f"{branch} tick {tick} snapshot differs from its branch")
            paths[branch][tick] = path
            raw_states[branch][tick] = raw
            canonical_states[branch][tick] = canonical
    return paths, raw_states, canonical_states


def _check_pair_camera(series: dict[str, dict], camera: str) -> None:
    """Require every branch series and frame to name the one requested camera."""
    expected = offline_capture.camera_record(camera)
    for branch, report in series.items():
        records = [report, *(report.get("frames") or [])]
        _require(all(record.get("camera") == expected["camera"]
                     and record.get("projection") == expected["projection"]
                     and record.get("world_only") is expected["world_only"]
                     for record in records),
                 f"{branch} frames were not all captured with the {camera} camera")


def _rgb_frames(captures: list[dict]) -> list[np.ndarray]:
    frames = []
    for row in captures:
        with Image.open(row["frame"]["png"]) as image:
            frames.append(np.asarray(image.convert("RGB"), dtype=np.uint8).copy())
    return frames


def _first_rgb_difference(left: list[np.ndarray], right: list[np.ndarray],
                          ticks: list[int]) -> int | None:
    return next((tick for tick, a, b in zip(ticks, left, right)
                 if not np.array_equal(a, b)), None)


def export_pair(*, pair_report: Path, source_report: Path, view_report: Path,
                trace: Path, source_seat_file: Path, viewer_binary: Path,
                out_dir: Path, camera: str = "follow") -> dict:
    """Publish the verified branch states and one seat's native RGB views."""
    try:
        camera_name = offline_capture.camera_record(camera)["camera"]
    except ValueError as exc:
        raise PairExportError(str(exc)) from exc
    pair, source, views = (_read(path) for path in
                           (pair_report, source_report, view_report))
    lineage = pair.get("lineage") or {}
    source_binding = lineage.get("source_replay") or {}
    comparison = pair.get("seat_comparison") or {}
    seat = comparison.get("seat")
    branch_tick = lineage.get("branch_tick")
    intervention = (lineage.get("intervention") or {}).get("dispatch") or {}
    dispatch_tick = intervention.get("tick")
    sender = intervention.get("agent_id")
    payload = intervention.get("payload")
    first_state = pair.get("first_intervention_difference_tick")
    first_view = comparison.get("first_difference_tick")
    _require(pair.get("passed") is True and pair.get("null_equal_raw_bytes") is True
             and pair.get("unrelated_streams_equal") is True
             and type(seat) is int and seat >= 0
             and type(branch_tick) is int and type(dispatch_tick) is int
             and type(first_state) is int and type(first_view) is int
             and branch_tick <= dispatch_tick < first_state <= first_view,
             "pair lacks a passed null gate and later filtered intervention")
    _require(type(sender) is int and isinstance(payload, dict),
             "pair intervention has no typed wire action")
    action_name = _intervention(payload, sender, seat, dispatch_tick)
    _require(source.get("passed") is True
             and (source.get("raw_snapshot_hashes_equal") is True or
                  source.get("terminal_transport_difference") is True)
             and source_binding.get("kind") == "verified_start_snapshot"
             and source_binding.get("report_sha256") == _sha(source_report.read_bytes())
             and lineage.get("source") == source.get("source"),
             "pair is not bound to this exact source replay")
    _require(views.get("passed") is True
             and views.get("source_report_sha256") == _sha(source_report.read_bytes())
             and views.get("seat_files_sha256", {}).get(source_seat_file.name)
             == _sha(source_seat_file.read_bytes())
             and seat in views.get("seat_ids", [])
             and branch_tick in views.get("capture_ticks", []),
             "source seat hello is not from this replay")
    session = replay_session.load_session(trace)
    _require(((source.get("source") or {}).get("artifacts") or {}).get(
        "trace", {}).get("sha256") == _sha(trace.read_bytes())
             and session.header.get("config") == lineage.get("config")
             and session.header.get("seed") == lineage.get("seed")
             and isinstance(session.header.get("run_id"), str),
             "source trace differs from branch source")
    _require(session.header.get("messaging") == "off"
             and not any(command.name == "send_message" for command in session.commands),
             "paired clip requires a source without earlier messages")
    source_prefix, selected = offline_capture.seat_prefix(
        source_seat_file, seat=seat, tick=branch_tick)
    _require(selected["obs"]["agent"]["id"] == seat,
             "source prefix belongs to another seat")
    retained = pair.get("retained_null_snapshots") or {}
    ticks = retained.get("capture_ticks")
    rate = lineage.get("tick_rate")
    _require(isinstance(ticks, list) and len(ticks) >= 3
             and ticks == sorted(set(ticks)) and ticks[0] == branch_tick
             and all(type(tick) is int for tick in ticks)
             and type(rate) is int and rate > 0,
             "pair needs an ordered branch-to-postchange frame schedule")
    interval = ticks[1] - ticks[0]
    _require(interval > 0 and rate % interval == 0
             and all(right - left == interval for left, right in zip(ticks, ticks[1:]))
             and first_state in ticks and first_view in ticks,
             "pair capture ticks do not align with the source rate or difference")
    _require(not any(branch_tick <= command.tick < ticks[-1]
                     for command in session.commands),
             "source has a command in the pair's empty-schedule continuation")
    fps = rate // interval
    branches = ("control", "null_repeat", "intervention")
    branch_views = comparison.get("views") or {}
    inboxes = comparison.get("inboxes") or {}
    _validated_views(branch_views, branches, ticks, seat, dispatch_tick,
                     first_view, inboxes)
    deliveries = (_delivered_notes(inboxes, ticks, sender, seat,
                                    payload, dispatch_tick)
                  if action_name == "send_message" else {})
    if action_name in ("move_to", "gather"):
        _require(all(not row.get("messages") for rows in inboxes.values()
                     for row in rows), "own-action pair contains recipient messages")
    timelines = {"control": pair.get("null", {}).get("control"),
                 "null_repeat": pair.get("null", {}).get("repeat"),
                 "intervention": pair.get("intervention")}
    snapshots, raw_states, canonical_states = _validated_snapshots(
        retained, timelines, branches, ticks)
    _require(all(raw_states["control"][tick] == raw_states["null_repeat"][tick]
                 for tick in ticks)
             and all(raw_states["control"][tick] == raw_states["intervention"][tick]
                     for tick in ticks if tick <= dispatch_tick),
             "null or pre-intervention branch snapshots differ")
    actual_first_state = next((tick for tick in ticks
                               if canonical_states["control"][tick] !=
                               canonical_states["intervention"][tick]), None)
    _require(actual_first_state == first_state,
             "intervention branch state differs at another tick")
    source_states = {row["tick"]: row for row in source.get("timeline") or []}
    _require(all(tick in source_states
                 and source_states[tick]["canonical_sha256"] ==
                 _sha(canonical_states["control"][tick])
                 for tick in ticks),
             "control branch does not continue the source episode state")
    _require(not out_dir.exists(), "output directory already exists")
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".thaw-pixel-pair-", dir=out_dir.parent) as scratch:
        stage = Path(scratch) / "pair"
        stage.mkdir()
        captures = {}
        series = {}
        for branch in branches:
            seat_file = stage / f"{branch}_seat_{seat}.jsonl"
            prior = [json.loads(line) for line in source_prefix.splitlines()]
            seq = max(row["seq"] for row in prior)
            messages = list(prior)
            for row in branch_views[branch]:
                tick = row["tick"]
                if branch == "intervention" and tick in deliveries:
                    delivery = deliveries[tick]
                    seq += 1
                    messages.append({
                        "type": "result", "seq": seq, "turn_id": tick,
                        "tool": "advance_ticks", "arguments": {}, "source": "auto",
                        "content": json.dumps({"inbox": [{
                            "tick": tick, "from": sender, "kind": "note",
                            "text": delivery["payload"]["Note"]["text"]}],
                            "sent": []}), "charge_ticks": 0,
                        "decided_tick": tick, "land_tick": tick})
                seq += 1
                messages.append({"type": "view", "seq": seq, **row})
            seat_file.write_text("".join(json.dumps(row) + "\n" for row in messages))
            capture = offline_capture.capture_series(
                seat_messages=seat_file, snapshot_dir=snapshots[branch][ticks[0]].parent,
                viewer_binary=viewer_binary, seat=seat, ticks=ticks,
                interval=interval, size=(640, 480),
                out_dir=stage / "frames" / branch, camera=camera)
            _require(capture["passed"], f"{branch} native capture failed")
            captures[branch] = capture["frames"]
            series[branch] = capture
        _check_pair_camera(series, camera)
        rgb = {branch: _rgb_frames(captures[branch]) for branch in branches}
        _require(all(np.array_equal(left, right) for left, right in zip(
                     rgb["control"], rgb["null_repeat"]))
                 and all(np.array_equal(rgb["control"][index],
                                        rgb["intervention"][index])
                         for index, tick in enumerate(ticks) if tick <= dispatch_tick),
                 "null or pre-intervention seat pixels differ")
        first_pixel = _first_rgb_difference(rgb["control"], rgb["intervention"], ticks)
        _require(first_pixel is not None and first_pixel >= first_view,
                 "intervention did not change the filtered seat pixels")
        condition = source["condition"]
        pair_id = lineage["pair_id"]
        for branch in ("control", "intervention"):
            rows = []
            for index, tick in enumerate(ticks):
                pixels = rgb[branch][index]
                actions = ()
                if (action_name in ("move_to", "gather") and branch == "intervention"
                        and index > 0 and ticks[index - 1] <= dispatch_tick < tick):
                    actions = ({"name": action_name, "landing_tick": dispatch_tick,
                                "agent_id": sender, "wire_payload": payload},)
                messages_for_row = ()
                if branch == "intervention" and tick in deliveries:
                    messages_for_row = (deliveries[tick],)
                rows.append(CaptureRow(
                    sim_tick=tick, condition_id=condition, seed=lineage["seed"],
                    branch_id=f"{pair_id}:{branch}",
                    source_run_id=session.header["run_id"],
                    world_state=canonical_states[branch][tick],
                    seat_images=(pixels,), action_events=(actions,),
                    message_events=(messages_for_row,)))
            write_episode(stage / branch, rows, tick_rate=rate, fps=fps,
                          camera=camera_name)
        for branch in ("control", "intervention"):
            (stage / branch).rename(stage / f"dataset_{branch}")
            verified = verify_export(stage / f"dataset_{branch}")
            _require(verified["status"] == "verified"
                     and verified["camera"] == camera_name,
                     f"{branch} official loader refused the pair")
        for report_path in (stage / "frames").rglob("report.json"):
            report_path.write_text(report_path.read_text().replace(
                str(stage), str(out_dir)))
        result = {"status": "verified_pair", "pair_id": pair_id, "seat": seat,
                  "ticks": ticks, "camera": camera_name,
                  "first_state_difference_tick": first_state,
                  "first_view_difference_tick": first_view,
                  "first_pixel_difference_tick": first_pixel,
                  "datasets": {branch: str(out_dir / f"dataset_{branch}")
                               for branch in ("control", "intervention")}}
        (stage / "report.json").write_text(json.dumps(result, indent=2) + "\n")
        stage.rename(out_dir)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pair-report", "source-report", "view-report", "trace",
                 "source-seat-file", "viewer-binary", "out-dir"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    parser.add_argument("--camera", choices=sorted(offline_capture.CAMERA_MODES),
                        default="follow")
    args = parser.parse_args(argv)
    try:
        result = export_pair(
            pair_report=args.pair_report, source_report=args.source_report,
            view_report=args.view_report, trace=args.trace,
            source_seat_file=args.source_seat_file,
            viewer_binary=args.viewer_binary, out_dir=args.out_dir,
            camera=args.camera)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        parser.exit(2, f"PAIR EXPORT BLOCKED: {exc}\n")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

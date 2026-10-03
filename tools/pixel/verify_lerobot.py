#!/usr/bin/env python3
"""Verify P6 LeRobot artifacts with the pinned official loader.

The H264 video is lossy, so the recorded raw frame hashes are provenance
claims. This verifier checks encoded video bytes and decoded frame dimensions,
but cannot reconstruct an uncompressed source frame from the encoded video.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path

import numpy as np

from tools.pixel.lerobot_schema import (
    ACTION_ALIASES, ACTION_INDEX, ACTION_VERBS, ACTION_VOCAB_VERSION, CAMERAS,
    LEGACY_CAMERA, READABLE_SCHEMA_VERSIONS, SCHEMA_VERSION, sha256_file,
)


class ExportError(ValueError):
    """A local P6 export fails its artifact or row contract."""


def _artifact_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and path != root / "thaw_export_manifest.json"
    }


def manifest_camera(manifest: dict) -> str:
    """Return the one allowlisted capture camera a manifest declares.

    A thaw-p6-v1 manifest has no camera fields and is a follow capture. A v2
    manifest names its camera with the matching projection and HUD flag, and
    its input lineage, when present, names the same camera.
    """
    version = manifest.get("schema_version")
    if version not in READABLE_SCHEMA_VERSIONS:
        raise ExportError("unsupported P6 schema version")
    if version != SCHEMA_VERSION:
        if any(key in manifest for key in ("camera", "projection", "world_only")):
            raise ExportError("a v1 manifest cannot declare a camera")
        return LEGACY_CAMERA
    camera = manifest.get("camera")
    if not isinstance(camera, str) or camera not in CAMERAS:
        raise ExportError(f"unknown capture camera: {camera!r}")
    if manifest.get("projection") != CAMERAS[camera]["projection"] \
            or manifest.get("world_only") is not CAMERAS[camera]["world_only"]:
        raise ExportError(f"camera {camera} projection differs from the allowlist")
    lineage = manifest.get("input_lineage")
    if isinstance(lineage, dict) and "camera" in lineage and lineage["camera"] != camera:
        raise ExportError("input lineage camera differs from the manifest")
    return camera


def verify_export(root: Path) -> dict:
    """Check encoded artifacts and every row through LeRobot 0.6.1."""
    from lerobot import __version__ as lerobot_version
    from lerobot.datasets import LeRobotDataset

    root = Path(root)
    manifest = json.loads((root / "thaw_export_manifest.json").read_text())
    camera = manifest_camera(manifest)
    if manifest.get("lerobot_version") != "0.6.1" or lerobot_version != "0.6.1":
        raise ExportError("LeRobot 0.6.1 is required")
    if manifest.get("action_vocab_version") != ACTION_VOCAB_VERSION:
        raise ExportError("unsupported action vocabulary version")
    if manifest.get("action_verbs") != list(ACTION_VERBS):
        raise ExportError("action vocabulary differs")
    expected_artifacts = manifest.get("artifact_sha256")
    actual_artifacts = _artifact_hashes(root)
    if not isinstance(expected_artifacts, dict) or not expected_artifacts:
        raise ExportError("missing artifact hashes")
    if actual_artifacts != expected_artifacts:
        raise ExportError("encoded data or video artifact hash differs")
    if not any(name.startswith("data/") for name in actual_artifacts) or not any(
        name.startswith("videos/") for name in actual_artifacts
    ):
        raise ExportError("data or video artifacts are missing")

    team_size = manifest["team_size"]
    height, width = manifest["height"], manifest["width"]
    rate, fps = manifest["tick_rate"], manifest["fps"]
    if (type(manifest.get("seed")) is not int or manifest["seed"] < 0
            or any(type(value) is not int or value < 1
                   for value in (team_size, height, width, rate, fps))
            or height < 2 or width < 2 or rate % fps):
        raise ExportError("invalid team or capture rate")
    interval = rate // fps
    if interval < 1:
        raise ExportError("invalid team or capture rate")
    dataset = LeRobotDataset(repo_id=manifest["repo_id"], root=root, video_backend="pyav")
    frame_hashes = manifest.get("uncompressed_frame_sha256")
    decoded_hashes = manifest.get("decoded_frame_sha256")
    if not isinstance(frame_hashes, list) or not frame_hashes or \
            not isinstance(decoded_hashes, list) or len(decoded_hashes) != len(frame_hashes) or \
            len(dataset) != len(frame_hashes) or dataset.meta.fps != manifest["fps"]:
        raise ExportError("row count or frame rate differs")
    first_tick = None
    message_coverage = (manifest.get("input_lineage") or {}).get("message_coverage")
    message_counts = {kind: 0 for kind in ("send", "receipt", "delivery", "observed")}
    for index in range(len(dataset)):
        row = dataset.get_raw_item(index)
        tick = row["sim_tick"]
        if first_tick is None:
            first_tick = tick
        if tick != first_tick + index * interval:
            raise ExportError(f"capture tick differs at row {index}")
        for key in ("condition_id", "seed", "branch_id", "source_run_id"):
            if row[key] != manifest[key]:
                raise ExportError(f"{key} differs at row {index}")
        try:
            state = base64.b64decode(row["world_state_b64"], validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ExportError(f"invalid state encoding at row {index}") from exc
        if hashlib.sha256(state).hexdigest() != row["world_state_sha256"]:
            raise ExportError(f"state hash differs at row {index}")
        if len(frame_hashes[index]) != team_size or len(decoded_hashes[index]) != team_size:
            raise ExportError(f"frame hash count differs at row {index}")
        for seat in range(team_size):
            try:
                actions = json.loads(row[f"action_events.seat_{seat}"])
                messages = json.loads(row[f"message_events.seat_{seat}"])
            except (TypeError, json.JSONDecodeError) as exc:
                raise ExportError(f"invalid action or message JSON at row {index}") from exc
            if not isinstance(actions, list) or not isinstance(messages, list):
                raise ExportError(f"event lists differ at row {index}")
            if isinstance(message_coverage, dict) and message_coverage.get("source") == \
                    "original_trace":
                previous_event_tick = -1
                for event in messages:
                    if not isinstance(event, dict) or event.get("kind") not in message_counts:
                        raise ExportError(f"message kind differs at row {index}, seat {seat}")
                    event_tick = event.get("event_tick")
                    if not isinstance(event_tick, int) or event_tick < previous_event_tick \
                            or event_tick > tick or (index and event_tick <= tick - interval):
                        raise ExportError(f"message tick differs at row {index}, seat {seat}")
                    previous_event_tick = event_tick
                    expected_seat = (event.get("agent_id") if event["kind"] == "send"
                                     else event.get("sender") if event["kind"] == "receipt"
                                     else event.get("recipient"))
                    if expected_seat != seat:
                        raise ExportError(f"message seat differs at row {index}, seat {seat}")
                    message_counts[event["kind"]] += 1
            if row[f"command_mask.seat_{seat}"] != int(bool(actions)):
                raise ExportError(f"command mask differs at row {index}")
            for action in actions:
                if not isinstance(action, dict):
                    raise ExportError(f"invalid action at row {index}")
                name = action.get("name", action.get("action_name", ""))
                verb = ACTION_ALIASES.get(str(name).lower(), str(name).lower())
                if action.get("verb_index") != ACTION_INDEX.get(verb) \
                        or action.get("vocab_version") != ACTION_VOCAB_VERSION:
                    raise ExportError(f"action vocabulary differs at row {index}")
            image = dataset[index][f"observation.images.seat_{seat}"]
            if tuple(image.shape) != (3, height, width):
                raise ExportError(f"decoded video shape differs at row {index}")
            pixels = np.rint(np.clip(image.permute(1, 2, 0).numpy(), 0, 1) * 255).astype(np.uint8)
            if hashlib.sha256(pixels.tobytes()).hexdigest() != decoded_hashes[index][seat]:
                raise ExportError(f"decoded video frame differs at row {index}, seat {seat}")
    if isinstance(message_coverage, dict) and message_coverage.get("source") == \
            "original_trace" and message_counts != message_coverage.get("event_counts"):
        raise ExportError("message event counts differ from source lineage")
    return {
        "status": "verified", "schema_version": manifest["schema_version"],
        "camera": camera, "projection": CAMERAS[camera]["projection"],
        "manifest_sha256": sha256_file(root / "thaw_export_manifest.json"),
        "frames": len(dataset), "team_size": team_size,
        "artifact_sha256": actual_artifacts,
        "raw_frame_hashes": "recorded_only_h264_is_lossy",
        "message_event_counts": message_counts if isinstance(message_coverage, dict) else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args(argv)
    try:
        report = verify_export(args.root)
    except (ExportError, OSError, KeyError, TypeError, ZeroDivisionError,
            json.JSONDecodeError, RuntimeError) as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

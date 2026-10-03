"""P6's fixed-team LeRobot row contract and official writer adapter.

This module has no LeRobot import at module load time. The optional dataset
environment is needed only when an export is written or read.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
import hashlib
from itertools import chain
import json
import math
from pathlib import Path
from typing import Any, Callable, Iterable

import numpy as np


SCHEMA_VERSION = "thaw-p6-v2"
# v1 manifests predate the camera fields; every v1 export is a follow capture.
READABLE_SCHEMA_VERSIONS = ("thaw-p6-v1", SCHEMA_VERSION)
LEGACY_CAMERA = "scientist_follow_snap"
EGO_CAMERA = "scientist_ego"
# The capture cameras a dataset may hold, each with the projection the viewer
# renders it with. The Ego values mirror the constants in
# thaw-viewer/src/ego.rs, which a test reads back. A dataset holds one camera
# for every seat and frame, so ``observation.images.seat_{k}`` keeps its key.
CAMERAS = {
    LEGACY_CAMERA: {
        "projection": {"type": "orthographic", "view": "isometric_follow"},
        "world_only": False,
    },
    EGO_CAMERA: {
        "projection": {"type": "perspective", "horizontal_fov_deg": 75.0,
                       "near": 0.5, "far": 12000.0, "eye_height": 16.5,
                       "pitch_down_deg": 8.0},
        "world_only": True,
    },
}
ACTION_VOCAB_VERSION = 1
ACTION_VERBS = (
    "noop", "move", "gather", "process", "deposit", "build", "repair",
    "repel", "send_message", "quarantine",
)
ACTION_INDEX = {verb: index for index, verb in enumerate(ACTION_VERBS)}
ACTION_ALIASES = {"move_to": "move"}
REPO_ID = "thaw/p6-local"
# H.264 CRF 18 is lossy. This generous byte-scale mean-error gate catches a
# wrong seat or frame order without pretending that decoded RGB is identical.
MAX_DECODED_FRAME_MAE = 12.0


def integer_tick_rate(value: int | float) -> int:
    """Accept the runner's integral float clock as an integer capture rate."""
    if type(value) is int and value > 0:
        return value
    if type(value) is float and math.isfinite(value) and value > 0 and value.is_integer():
        return int(value)
    raise ValueError("source tick rate must be a positive integer value")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class CaptureRow:
    """One post-tick state and its per-seat records at a capture tick."""

    sim_tick: int
    condition_id: str
    seed: int
    branch_id: str
    source_run_id: str
    world_state: bytes
    seat_images: tuple[np.ndarray, ...]
    action_events: tuple[tuple[dict[str, Any], ...], ...]
    message_events: tuple[tuple[dict[str, Any], ...], ...]


def camera_projection(camera: Any) -> dict[str, Any]:
    """Return the allowlisted projection for a capture camera name."""
    if not isinstance(camera, str) or camera not in CAMERAS:
        raise ValueError(f"unknown capture camera: {camera!r}")
    return dict(CAMERAS[camera]["projection"])


def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _encoded_actions(events: tuple[dict[str, Any], ...]) -> str:
    encoded = []
    for event in events:
        name = event.get("name", event.get("action_name"))
        if not isinstance(name, str):
            raise ValueError("action event needs a name or action_name")
        verb = ACTION_ALIASES.get(name.lower(), name.lower())
        if verb not in ACTION_INDEX:
            raise ValueError(f"unknown action verb: {name}")
        if "verb_index" in event or "vocab_version" in event:
            raise ValueError("action event already has a vocabulary index")
        encoded.append({**event, "verb_index": ACTION_INDEX[verb],
                        "vocab_version": ACTION_VOCAB_VERSION})
    return _json(encoded)


def feature_spec(team_size: int, height: int, width: int) -> dict[str, dict]:
    """Return the fixed LeRobot feature schema for one team size."""
    if team_size < 1 or height < 2 or width < 2 or height % 2 or width % 2:
        raise ValueError("team size must be positive and video dimensions even")
    fields = {
        "sim_tick": ("int64", "tick"),
        "seed": ("int64", "seed"),
        "condition_id": ("string", "condition"),
        "branch_id": ("string", "branch"),
        "source_run_id": ("string", "source"),
        "world_state_b64": ("string", "state"),
        "world_state_sha256": ("string", "hash"),
    }
    features = {key: {"dtype": dtype, "shape": [1], "names": [name]}
                for key, (dtype, name) in fields.items()}
    for seat in range(team_size):
        features[f"observation.images.seat_{seat}"] = {
            "dtype": "video", "shape": [height, width, 3],
            "names": ["height", "width", "channel"],
        }
        for prefix in ("command_mask", "action_events", "message_events"):
            dtype = "int64" if prefix == "command_mask" else "string"
            features[f"{prefix}.seat_{seat}"] = {
                "dtype": dtype, "shape": [1], "names": [prefix],
            }
    return features


def _check_rows(rows: Iterable[CaptureRow], tick_rate: int, fps: int) -> tuple[int, int, int]:
    iterator = iter(rows)
    first = next(iterator, None)
    if first is None:
        raise ValueError("capture needs at least one row")
    if tick_rate < 1 or fps < 1 or tick_rate % fps:
        raise ValueError("capture rate must divide the integer sim tick rate")
    interval = tick_rate // fps
    team_size = len(first.seat_images)
    if team_size < 1:
        raise ValueError("capture needs a seat image")
    height, width, channels = first.seat_images[0].shape
    if channels != 3:
        raise ValueError("seat images must be RGB")
    feature_spec(team_size, height, width)
    for index, row in enumerate(chain((first,), iterator)):
        if row.sim_tick != first.sim_tick + index * interval:
            raise ValueError("capture ticks must match LeRobot's fixed frame rate")
        if (row.condition_id, row.seed, row.branch_id, row.source_run_id) != (
            first.condition_id, first.seed, first.branch_id, first.source_run_id
        ):
            raise ValueError("one LeRobot episode must have one source and condition")
        if len(row.seat_images) != team_size or len(row.action_events) != team_size \
                or len(row.message_events) != team_size:
            raise ValueError("seat counts differ within a capture episode")
        if not isinstance(row.world_state, bytes):
            raise ValueError("world_state must be canonical snapshot bytes")
        for frame in row.seat_images:
            if frame.shape != (height, width, 3) or frame.dtype != np.uint8:
                raise ValueError("all seat frames must have one RGB uint8 shape")
    return team_size, height, width


def write_episode(
    root: str | Path,
    rows: list[CaptureRow] | Callable[[], Iterable[CaptureRow]],
    *, tick_rate: int, fps: int, camera: str,
) -> Path:
    """Write one local episode using LeRobot's official v0.6.1 writer.

    ``root`` must not exist. A full P6 exporter will add multiple episodes,
    source checksums and video checksums; this bounded adapter proves the row
    schema and prevents silent rate or field conversion. ``camera`` names the
    one capture camera of every image in the episode.
    """
    projection = camera_projection(camera)
    from lerobot import __version__ as lerobot_version
    from lerobot.configs.video import RGBEncoderConfig
    from lerobot.datasets import LeRobotDataset

    if lerobot_version != "0.6.1":
        raise RuntimeError(f"LeRobot 0.6.1 required, got {lerobot_version}")
    row_factory = rows if callable(rows) else lambda: iter(rows)
    team_size, height, width = _check_rows(row_factory(), tick_rate, fps)
    row_iterator = iter(row_factory())
    first = next(row_iterator)
    root = Path(root)
    if root.exists():
        raise FileExistsError(root)
    dataset = LeRobotDataset.create(
        repo_id=REPO_ID, root=root, fps=fps,
        features=feature_spec(team_size, height, width), use_videos=True,
        video_backend="pyav",
        rgb_encoder=RGBEncoderConfig(vcodec="h264", pix_fmt="yuv420p",
                                     crf=18, preset="fast"),
    )
    frame_hashes = []
    for row in chain((first,), row_iterator):
        state_hash = hashlib.sha256(row.world_state).hexdigest()
        frame = {
            "task": row.condition_id,
            "sim_tick": np.array([row.sim_tick], dtype=np.int64),
            "seed": np.array([row.seed], dtype=np.int64),
            "condition_id": row.condition_id,
            "branch_id": row.branch_id,
            "source_run_id": row.source_run_id,
            "world_state_b64": base64.b64encode(row.world_state).decode("ascii"),
            "world_state_sha256": state_hash,
        }
        seat_hashes = []
        for seat in range(team_size):
            image = row.seat_images[seat]
            frame[f"observation.images.seat_{seat}"] = image
            frame[f"command_mask.seat_{seat}"] = np.array(
                [int(bool(row.action_events[seat]))], dtype=np.int64)
            frame[f"action_events.seat_{seat}"] = _encoded_actions(row.action_events[seat])
            frame[f"message_events.seat_{seat}"] = _json(row.message_events[seat])
            seat_hashes.append(hashlib.sha256(image.tobytes()).hexdigest())
        frame_hashes.append(seat_hashes)
        dataset.add_frame(frame)
    dataset.save_episode(parallel_encoding=False)
    dataset.finalize()
    decoded_hashes = []
    decoded_mae = []
    for index, row in enumerate(row_factory()):
        if index >= len(frame_hashes):
            raise RuntimeError("source frame count changed while writing")
        hashes, errors = [], []
        for seat in range(team_size):
            if hashlib.sha256(row.seat_images[seat].tobytes()).hexdigest() != \
                    frame_hashes[index][seat]:
                raise RuntimeError(f"source frame changed at row {index}, seat {seat}")
            decoded = dataset[index][f"observation.images.seat_{seat}"]
            if tuple(decoded.shape) != (3, height, width):
                raise RuntimeError(f"decoded video shape differs at row {index}, seat {seat}")
            pixels = np.rint(np.clip(decoded.permute(1, 2, 0).numpy(), 0, 1) * 255).astype(np.uint8)
            error = float(np.abs(pixels.astype(np.int16)
                                 - row.seat_images[seat].astype(np.int16)).mean())
            if error > MAX_DECODED_FRAME_MAE:
                raise RuntimeError(
                    f"decoded video differs from source at row {index}, seat {seat}: "
                    f"mean absolute error {error:.3f} > {MAX_DECODED_FRAME_MAE}")
            hashes.append(hashlib.sha256(pixels.tobytes()).hexdigest())
            errors.append(round(error, 6))
        decoded_hashes.append(hashes)
        decoded_mae.append(errors)
    if len(decoded_hashes) != len(frame_hashes):
        raise RuntimeError("source frame count changed while writing")
    artifact_hashes = {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }
    if not any(name.startswith("data/") for name in artifact_hashes) or not any(
        name.startswith("videos/") for name in artifact_hashes
    ):
        raise RuntimeError("LeRobot did not write data and video artifacts")
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "action_vocab_version": ACTION_VOCAB_VERSION,
        "action_verbs": ACTION_VERBS,
        "lerobot_version": lerobot_version,
        "repo_id": REPO_ID,
        "condition_id": first.condition_id,
        "seed": first.seed,
        "branch_id": first.branch_id,
        "source_run_id": first.source_run_id,
        "tick_rate": tick_rate,
        "fps": fps,
        "camera": camera,
        "projection": projection,
        "world_only": CAMERAS[camera]["world_only"],
        "team_size": team_size,
        "height": height,
        "width": width,
        "codec": "h264",
        "pixel_format": "yuv420p",
        "uncompressed_frame_sha256": frame_hashes,
        "decoded_frame_sha256": decoded_hashes,
        "decoded_frame_mae": decoded_mae,
        "max_decoded_frame_mae": MAX_DECODED_FRAME_MAE,
        "artifact_sha256": artifact_hashes,
    }
    (root / "thaw_export_manifest.json").write_text(_json(manifest) + "\n")
    return root

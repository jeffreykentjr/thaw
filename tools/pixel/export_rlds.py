#!/usr/bin/env python3
"""Export a seat-safe Hugging Face trajectory as RLDS episodes in TFDS."""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import os
from collections import OrderedDict
from pathlib import Path
import tempfile

import numpy as np

from tools.pixel.lerobot_schema import CAMERAS, LEGACY_CAMERA


class RldsExportError(ValueError):
    """The trajectory cannot be represented as an aligned RLDS episode."""


SOURCE_COLUMNS = {
    "source_run_id", "condition_id", "branch_id", "seed", "camera", "seat",
    "sim_tick", "previous_capture_tick", "observation_json",
    "observation_image", "action_events_json", "message_events_json",
    "command_mask", "is_last_capture",
}
# Trajectories written before the camera column are follow captures.
LEGACY_COLUMNS = SOURCE_COLUMNS - {"camera"}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RldsExportError(message)


def _events(value: str, label: str) -> list:
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError) as exc:
        raise RldsExportError(f"invalid {label} JSON") from exc
    _require(isinstance(parsed, list), f"{label} must be a list")
    return parsed


def _episodes(source):
    columns = set(source.column_names)
    _require(columns in (SOURCE_COLUMNS, LEGACY_COLUMNS),
             "input must have exactly the seat-safe trajectory columns")
    _require(len(source) > 0, "input trajectory is empty")
    cameras = (set(source["camera"]) if "camera" in columns else {LEGACY_CAMERA})
    _require(len(cameras) == 1 and cameras <= set(CAMERAS),
             f"one RLDS dataset needs one known capture camera, got {sorted(cameras)}")
    camera = cameras.pop()
    groups = OrderedDict()
    actions_by_group = {}
    for index in range(len(source)):
        row = source[index]
        key = tuple(row[field] for field in
                    ("source_run_id", "condition_id", "branch_id", "seed", "seat"))
        _require(all(isinstance(value, str) and value for value in key[:3])
                 and type(key[3]) is int and type(key[4]) is int and key[4] >= 0,
                 f"invalid episode identity at row {index}")
        tick = row["sim_tick"]
        _require(type(tick) is int and tick >= 0,
                 f"invalid capture tick at row {index}")
        try:
            observation = json.loads(row["observation_json"])
        except (TypeError, json.JSONDecodeError) as exc:
            raise RldsExportError(f"invalid observation at row {index}") from exc
        _require(isinstance(observation, dict)
                 and observation.get("tick") == tick
                 and (observation.get("agent") or {}).get("id") == key[4]
                 and not any(field in observation for field in
                             ("routes", "world_state", "global_state")),
                 f"unsafe or misaligned observation at row {index}")
        actions = _events(row["action_events_json"], "action events")
        for event in actions:
            _require(isinstance(event, dict) and type(event.get("landing_tick")) is int
                     and 0 <= event["landing_tick"] <= tick,
                     f"action event has an invalid landing tick at row {index}")
        _events(row["message_events_json"], "message events")
        _require(row["command_mask"] == bool(actions),
                 f"command mask differs at row {index}")
        image = row["observation_image"]
        _require(image.mode == "RGB" and image.width > 0 and image.height > 0,
                 f"invalid RGB image at row {index}")
        groups.setdefault(key, []).append(index)
        actions_by_group.setdefault(key, []).extend(actions)
    sizes = set()
    for key, indices in groups.items():
        previous = None
        for position, index in enumerate(indices):
            row = source[index]
            tick = row["sim_tick"]
            _require(previous is None or tick > previous,
                     f"capture ticks are not increasing for {key}")
            _require(row["previous_capture_tick"] == (-1 if previous is None else previous),
                     f"capture interval differs at tick {tick} for {key}")
            _require(row["is_last_capture"] == (position == len(indices) - 1),
                     f"last capture marker differs at tick {tick} for {key}")
            sizes.add(row["observation_image"].size)
            previous = tick
    _require(len(sizes) == 1, "RLDS episodes need one image shape")
    return groups, actions_by_group, sizes.pop(), camera


def export_rlds(*, trajectory_dir: Path, out_dir: Path) -> Path:
    """Write local TFDS episodes, then reopen every step with the official loader."""
    os.environ.setdefault("NO_GCE_CHECK", "true")
    import tensorflow_datasets as tfds
    from datasets import load_from_disk

    trajectory_dir, out_dir = Path(trajectory_dir), Path(out_dir)
    _require(not out_dir.exists(), "output directory already exists")
    source = load_from_disk(trajectory_dir)
    groups, actions_by_group, (width, height), camera = _episodes(source)

    class ThawRlds(tfds.core.GeneratorBasedBuilder, skip_registration=True):
        VERSION = tfds.core.Version("1.0.0")

        def _info(self):
            return self.dataset_info_from_configs(features=tfds.features.FeaturesDict({
                "episode_id": tfds.features.Text(),
                "source_run_id": tfds.features.Text(),
                "condition_id": tfds.features.Text(),
                "branch_id": tfds.features.Text(),
                "seed": tfds.features.Scalar(dtype=np.int64),
                "camera": tfds.features.Text(),
                "seat": tfds.features.Scalar(dtype=np.int32),
                "prefix_action_events_json": tfds.features.Text(),
                "suffix_action_events_json": tfds.features.Text(),
                "steps": tfds.features.Dataset({
                    "observation": tfds.features.FeaturesDict({
                        "image": tfds.features.Image(shape=(height, width, 3),
                                                       dtype=np.uint8,
                                                       encoding_format="png"),
                        "seat_json": tfds.features.Text(),
                    }),
                    "sim_tick": tfds.features.Scalar(dtype=np.int64),
                    "next_capture_tick": tfds.features.Scalar(dtype=np.int64),
                    "action": tfds.features.Text(),
                    "action_has_command": tfds.features.Scalar(dtype=np.bool_),
                    "captured_message_events_json": tfds.features.Text(),
                    "is_first": tfds.features.Scalar(dtype=np.bool_),
                    "is_last": tfds.features.Scalar(dtype=np.bool_),
                    "is_terminal": tfds.features.Scalar(dtype=np.bool_),
                }),
            }))

        def _split_generators(self, _):
            return {"train": self._generate_examples()}

        def _generate_examples(self):
            for number, (key, indices) in enumerate(groups.items()):
                ticks = [source[index]["sim_tick"] for index in indices]
                buckets = [[] for _ in ticks]
                prefix = []
                for event in actions_by_group[key]:
                    position = bisect_right(ticks, event["landing_tick"]) - 1
                    if position < 0:
                        prefix.append(event)
                    else:
                        buckets[position].append(event)
                suffix = buckets[-1]
                steps = []
                for position, index in enumerate(indices):
                    row = source[index]
                    following = source[indices[position + 1]] if position + 1 < len(indices) else None
                    interval_actions = buckets[position] if following else []
                    steps.append({
                        "observation": {
                            "image": np.asarray(row["observation_image"], dtype=np.uint8),
                            "seat_json": row["observation_json"],
                        },
                        "sim_tick": row["sim_tick"],
                        "next_capture_tick": following["sim_tick"] if following else -1,
                        "action": json.dumps(interval_actions, sort_keys=True,
                                             separators=(",", ":")),
                        "action_has_command": bool(interval_actions),
                        "captured_message_events_json": row["message_events_json"],
                        "is_first": position == 0,
                        "is_last": following is None,
                        "is_terminal": False,
                    })
                yield str(number), {
                    "episode_id": f"{key[0]}:{key[1]}:{key[2]}:seed_{key[3]}:seat_{key[4]}",
                    "source_run_id": key[0], "condition_id": key[1],
                    "branch_id": key[2], "seed": key[3], "camera": camera,
                    "seat": key[4],
                    "prefix_action_events_json": json.dumps(prefix, sort_keys=True,
                                                              separators=(",", ":")),
                    "suffix_action_events_json": json.dumps(suffix, sort_keys=True,
                                                              separators=(",", ":")),
                    "steps": steps,
                }

    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".thaw-rlds-", dir=out_dir.parent) as scratch:
        builder = ThawRlds(data_dir=scratch)
        builder.download_and_prepare()
        prepared = tfds.builder_from_directory(str(builder.data_path))
        loaded = prepared.as_dataset(split="train")
        _require(sum(1 for _ in loaded) == len(groups),
                 "official TFDS loader lost episodes")
        for episode in loaded:
            steps = list(episode["steps"])
            _require(steps and bool(steps[0]["is_first"])
                     and bool(steps[-1]["is_last"]),
                     "official TFDS loader lost RLDS step boundaries")
            _require(episode["camera"].numpy().decode() == camera,
                     "official TFDS loader changed the capture camera")
        Path(builder.data_path).rename(out_dir)
    return out_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trajectory", required=True, type=Path,
                        help="local seat-safe Hugging Face trajectory directory")
    parser.add_argument("--out-dir", required=True, type=Path,
                        help="new TFDS dataset directory")
    args = parser.parse_args(argv)
    try:
        result = export_rlds(trajectory_dir=args.trajectory, out_dir=args.out_dir)
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        parser.exit(2, f"RLDS EXPORT BLOCKED: {exc}\n")
    print(f"WROTE local RLDS dataset to {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

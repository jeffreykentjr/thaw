#!/usr/bin/env python3
"""Generate and verify the authoritative, uncompressed phase-3 axis configs.

Each config starts from ``level0_1x`` and changes exactly one benchmark axis:

* specialization: the certified three-lane geography/economy recipe;
* non-stationarity: one nearby power node becomes finite and depleting;
* scale: scientist count increases from two to four.

The historical ``*_6x_fast`` configs remain untouched reproduction artifacts.
For specialization only, their purpose-built resource/map recipe is the source
of truth; per-tick resource regeneration and subsystem drains are divided by
six to express that same economy in canonical base ticks.  No fast-movement
transform is carried forward.
"""

from __future__ import annotations

import argparse
import copy
import tomllib
from pathlib import Path
from typing import Any, Callable

import toml

ROOT = Path(__file__).resolve().parents[2]
EPISODES = ROOT / "episodes"
PRIMARY_SOURCE = EPISODES / "level0_1x.toml"
LEGACY_SPEC_SOURCE = EPISODES / "spec_6x_fast.toml"
LEGACY_COMPRESSION = 6.0
LANES = ("thermal", "power", "biofilter")


class VerificationError(ValueError):
    """A committed axis config differs from its declared construction."""


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def build_specialization(
    primary: dict[str, Any], legacy_spec: dict[str, Any]
) -> dict[str, Any]:
    result = copy.deepcopy(primary)
    result["resources"] = copy.deepcopy(legacy_spec["resources"])
    for node in result["resources"]:
        node["regen_rate"] /= LEGACY_COMPRESSION
    result["map"] = copy.deepcopy(legacy_spec["map"])
    for lane in LANES:
        result["outpost"][lane]["drain_rate"] = (
            legacy_spec["outpost"][lane]["drain_rate"] / LEGACY_COMPRESSION
        )
    return result


def build_nonstationarity(
    primary: dict[str, Any], _legacy_spec: dict[str, Any]
) -> dict[str, Any]:
    result = copy.deepcopy(primary)
    matches = [
        node
        for node in result["resources"]
        if node["zone_id"] == 3 and node["resource_type"] == "cryo_crystal"
    ]
    if len(matches) != 1:
        raise VerificationError(
            "level0_1x must contain exactly one zone-3 cryo_crystal node"
        )
    matches[0]["quantity_max"] = 100.0
    matches[0]["regen_rate"] = 0.0
    return result


def build_scale(
    primary: dict[str, Any], _legacy_spec: dict[str, Any]
) -> dict[str, Any]:
    result = copy.deepcopy(primary)
    result["agents"]["count"] = 4
    return result


BUILDERS: dict[str, Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]] = {
    "spec_1x": build_specialization,
    "nonstat_1x": build_nonstationarity,
    "scale4_1x": build_scale,
}

HEADERS = {
    "spec_1x": (
        "# Authoritative specialization axis: canonical base-tick timing, "
        "purpose-built three-lane geography.\n"
    ),
    "nonstat_1x": (
        "# Authoritative non-stationarity axis: canonical base-tick timing, "
        "finite near power node.\n"
    ),
    "scale4_1x": (
        "# Authoritative scale axis: canonical base-tick timing, four "
        "scientists.\n"
    ),
}


def structural_differences(
    expected: Any, actual: Any, path: str = "$"
) -> list[str]:
    if type(expected) is not type(actual):
        return [
            f"{path}: expected {type(expected).__name__}, "
            f"found {type(actual).__name__}"
        ]
    if isinstance(expected, dict):
        differences: list[str] = []
        for key in sorted(set(expected) - set(actual)):
            differences.append(f"{path}.{key}: missing")
        for key in sorted(set(actual) - set(expected)):
            differences.append(f"{path}.{key}: unexpected")
        for key in sorted(set(expected) & set(actual)):
            differences.extend(
                structural_differences(expected[key], actual[key], f"{path}.{key}")
            )
        return differences
    if isinstance(expected, list):
        differences = []
        if len(expected) != len(actual):
            differences.append(
                f"{path}: expected {len(expected)} items, found {len(actual)}"
            )
        for index, (expected_item, actual_item) in enumerate(
            zip(expected, actual)
        ):
            differences.extend(
                structural_differences(
                    expected_item, actual_item, f"{path}[{index}]"
                )
            )
        return differences
    return [] if expected == actual else [f"{path}: expected {expected!r}, found {actual!r}"]


def expected_config(name: str) -> dict[str, Any]:
    try:
        builder = BUILDERS[name]
    except KeyError as exc:
        raise VerificationError(f"unknown phase-3 axis config: {name}") from exc
    return builder(load_config(PRIMARY_SOURCE), load_config(LEGACY_SPEC_SOURCE))


def generate(output_dir: Path = EPISODES) -> tuple[Path, ...]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in BUILDERS:
        path = output_dir / f"{name}.toml"
        header = (
            "# Generated by tools/levels/phase3_axis_configs.py. Do not hand-edit.\n"
            + HEADERS[name]
            + "# Design: docs/experiments/phase3_design.md\n\n"
        )
        path.write_text(header + toml.dumps(expected_config(name)), encoding="utf-8")
        written.append(path)
    return tuple(written)


def verify(output_dir: Path = EPISODES) -> tuple[Path, ...]:
    paths = tuple(output_dir / f"{name}.toml" for name in BUILDERS)
    for name, path in zip(BUILDERS, paths):
        if not path.is_file():
            raise VerificationError(f"missing generated config: {path}")
        differences = structural_differences(
            expected_config(name), load_config(path)
        )
        if differences:
            preview = "\n".join(f"- {item}" for item in differences[:20])
            raise VerificationError(f"{path.name} differs from its recipe:\n{preview}")
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate or verify canonical phase-3 axis configs."
    )
    parser.add_argument("command", choices=("generate", "verify"))
    parser.add_argument("--output-dir", type=Path, default=EPISODES)
    args = parser.parse_args()
    paths = (
        generate(args.output_dir)
        if args.command == "generate"
        else verify(args.output_dir)
    )
    verify(args.output_dir)
    for path in paths:
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

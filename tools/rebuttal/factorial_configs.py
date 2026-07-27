#!/usr/bin/env python3
"""Generate and structurally verify the preregistered 2x2x2 factorial."""

from __future__ import annotations

import argparse
import copy
import itertools
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import toml

ROOT = Path(__file__).resolve().parents[2]
BASE_CONFIG = ROOT / "episodes" / "route_phased.toml"
OUTPUT_DIR = ROOT / "episodes"
FILE_PREFIX = "route_phased_factorial_"
SYMMETRIC_DRAIN_RATE = 0.0051667
LANES = ("thermal", "power", "biofilter")
RICHER_ROUTES = (
    {
        "route_id": 7,
        "zone_a": 1,
        "zone_b": 3,
        "initial_traversable": True,
        "base_traversal_cost": 1.0,
        "initial_terrain": "frozen",
    },
    {
        "route_id": 8,
        "zone_a": 2,
        "zone_b": 5,
        "initial_traversable": True,
        "base_traversal_cost": 1.0,
        "initial_terrain": "frozen",
    },
    {
        "route_id": 9,
        "zone_a": 3,
        "zone_b": 5,
        "initial_traversable": True,
        "base_traversal_cost": 1.0,
        "initial_terrain": "frozen",
    },
)


class VerificationError(ValueError):
    """A generated factorial config does not match its declared factors."""


@dataclass(frozen=True, order=True)
class FactorialSpec:
    scientists: int
    drains: str
    graph: str

    @property
    def stem(self) -> str:
        return f"{FILE_PREFIX}s{self.scientists}_{self.drains}_{self.graph}"

    @property
    def filename(self) -> str:
        return f"{self.stem}.toml"


SPECS = tuple(
    FactorialSpec(scientists, drains, graph)
    for scientists, drains, graph in itertools.product(
        (2, 4),
        ("asymmetric", "symmetric"),
        ("base", "richer"),
    )
)
SPEC_BY_FILENAME = {spec.filename: spec for spec in SPECS}


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def validate_base(base: dict[str, Any]) -> None:
    errors = []
    if base.get("agents", {}).get("count") != 2:
        errors.append("$.agents.count must be the low factor level 2")

    drain_rates = []
    for lane in LANES:
        rate = base.get("outpost", {}).get(lane, {}).get("drain_rate")
        if not isinstance(rate, float):
            errors.append(f"$.outpost.{lane}.drain_rate must be a float")
        drain_rates.append(rate)
    if len(set(drain_rates)) != len(LANES):
        errors.append("base drain rates must be asymmetric")

    routes = base.get("map", {}).get("routes")
    if not isinstance(routes, list):
        errors.append("$.map.routes must be a list")
    else:
        route_ids = [route.get("route_id") for route in routes]
        if len(route_ids) != len(set(route_ids)):
            errors.append("base route IDs must be unique")
        conflicts = sorted(set(route_ids) & {7, 8, 9})
        if conflicts:
            errors.append(f"base route IDs conflict with richer graph: {conflicts}")

    if errors:
        raise VerificationError("; ".join(errors))


def build_config(
    base: dict[str, Any],
    spec: FactorialSpec,
) -> dict[str, Any]:
    if spec not in SPECS:
        raise VerificationError(f"undeclared factorial specification: {spec}")
    validate_base(base)
    config = copy.deepcopy(base)

    config["agents"]["count"] = spec.scientists
    if spec.drains == "symmetric":
        for lane in LANES:
            config["outpost"][lane]["drain_rate"] = SYMMETRIC_DRAIN_RATE
    if spec.graph == "richer":
        config["map"]["routes"].extend(copy.deepcopy(RICHER_ROUTES))
    return config


def _structural_differences(
    expected: Any,
    actual: Any,
    path: str = "$",
) -> list[str]:
    if type(expected) is not type(actual):
        return [
            f"{path}: expected {type(expected).__name__}, "
            f"found {type(actual).__name__}"
        ]

    if isinstance(expected, dict):
        differences = []
        expected_keys = set(expected)
        actual_keys = set(actual)
        for key in sorted(expected_keys - actual_keys):
            differences.append(f"{path}.{key}: missing")
        for key in sorted(actual_keys - expected_keys):
            differences.append(f"{path}.{key}: unexpected")
        for key in sorted(expected_keys & actual_keys):
            differences.extend(
                _structural_differences(
                    expected[key],
                    actual[key],
                    f"{path}.{key}",
                )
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
                _structural_differences(
                    expected_item,
                    actual_item,
                    f"{path}[{index}]",
                )
            )
        return differences

    if expected != actual:
        return [f"{path}: expected {expected!r}, found {actual!r}"]
    return []


def verify_config(
    base: dict[str, Any],
    candidate: dict[str, Any],
    spec: FactorialSpec,
) -> None:
    expected = build_config(base, spec)
    differences = _structural_differences(expected, candidate)
    if differences:
        preview = "\n".join(f"- {difference}" for difference in differences[:20])
        remainder = len(differences) - 20
        if remainder > 0:
            preview += f"\n- ... and {remainder} more difference(s)"
        raise VerificationError(
            f"{spec.filename} contains changes outside its declared levels:\n"
            f"{preview}"
        )


def expected_paths(output_dir: Path = OUTPUT_DIR) -> tuple[Path, ...]:
    return tuple(output_dir / spec.filename for spec in SPECS)


def generate_configs(
    base_path: Path = BASE_CONFIG,
    output_dir: Path = OUTPUT_DIR,
) -> tuple[Path, ...]:
    base = load_config(base_path)
    validate_base(base)
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for spec in SPECS:
        config = build_config(base, spec)
        header = (
            "# Generated by tools/rebuttal/factorial_configs.py.\n"
            f"# Factors: scientists={spec.scientists}, drains={spec.drains}, "
            f"graph={spec.graph}.\n\n"
        )
        path = output_dir / spec.filename
        path.write_text(header + toml.dumps(config), encoding="utf-8")
        written.append(path)
    return tuple(written)


def verify_matrix(
    base_path: Path = BASE_CONFIG,
    output_dir: Path = OUTPUT_DIR,
) -> tuple[Path, ...]:
    base = load_config(base_path)
    validate_base(base)
    expected = set(expected_paths(output_dir))
    found = set(output_dir.glob(f"{FILE_PREFIX}*.toml"))
    missing = sorted(path.name for path in expected - found)
    unexpected = sorted(path.name for path in found - expected)
    if missing or unexpected:
        details = []
        if missing:
            details.append(f"missing: {', '.join(missing)}")
        if unexpected:
            details.append(f"unexpected: {', '.join(unexpected)}")
        raise VerificationError("factorial matrix inventory mismatch; " + "; ".join(details))

    for path in sorted(expected):
        verify_config(base, load_config(path), SPEC_BY_FILENAME[path.name])
    return tuple(sorted(expected))


def _print_paths(label: str, paths: Iterable[Path]) -> None:
    paths = tuple(paths)
    print(f"{label} {len(paths)} factorial configurations:")
    for path in paths:
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate or verify the preregistered 2x2x2 config matrix."
    )
    parser.add_argument("command", choices=("generate", "verify"))
    parser.add_argument("--base", type=Path, default=BASE_CONFIG)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()

    if args.command == "generate":
        paths = generate_configs(args.base, args.output_dir)
        verify_matrix(args.base, args.output_dir)
        _print_paths("Generated and verified", paths)
    else:
        paths = verify_matrix(args.base, args.output_dir)
        _print_paths("Verified", paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

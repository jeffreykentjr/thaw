#!/usr/bin/env python3
"""Generate and structurally verify the phase-1 level configs.

Design source: docs/experiments/phase1_design.md (workstream S1). Levels are
derived from episodes/route_phased.toml by three declared transforms:

1. temporal family: 1x keeps the canonical base-tick physics exactly. Legacy
   6x/12x families use the historical compress(N) recipe. Horizon and tick fields
   divide by N (nearest int, minimum 1); every per-tick rate multiplies by N;
   thaw.acceleration (per-tick^2) multiplies by N^2; movement_speed
   multiplies by N; tick_compression multiplies by N so the sim-side
   hardcoded X/60 rates scale too. Buffers, energy pools, action energy
   costs, quantities, and qualities are absolute and stay unscaled.
   compress(6) applied alone must reproduce episodes/route_phased_6x.toml
   (regression-locked in test_level_configs.py).
2. zero_thaw(): thaw_rate = 0, acceleration = 0. Level 0 is constant,
   non-escalating drain; zeroing thaw removes the drain-multiplier ramp,
   comm interference, terrain transitions, and leaves the thaw-gated zone
   5/6 resource nodes permanently inert (5 of 8 nodes remain; certification
   in S2 runs against that reduced set).
3. scale_power_drain(lambda): Level 1 multiplies the power-lane drain_rate
   by LAMBDA_1 and changes nothing else (asymmetric, power-binding).

LAMBDA_1 is a preregistered constant fixed by pilot P2 (DP certificate at
K = 1 exists AND the static analyzer reports marginal or min_slack < 0.10).
The CANDIDATE_LAMBDAS sweep exists for P2 exploration via --candidates and
is written to a scratch directory, never committed.
"""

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
FILE_PREFIX = "level"

PRIMARY_COMPRESSION = 1
COMPRESSIONS = (PRIMARY_COMPRESSION, 6, 12)
# Legacy Level-0 drain relaxation (fixed by pilot re-tune 2026-08-27). The naive _Nx
# compression multiplies drain by N but leaves the route geometry unchanged,
# so a servicing cycle (move-gather-move-deposit) costs the same ticks while
# the drain runs N times faster -- the compressed level is far tighter than
# the base for a per-tick-serial controller. The greedy heuristic, our
# competent-player proxy, then dies at ~0.73 of the horizon at every
# compression (a steady-state deficit, not a startup one), so the level is
# NOT "comfortably holdable" (design 6.2). Relaxing all three drains by this
# factor after compression restores holdability: the heuristic wins L0 at
# K=1 with dp_min ~15 of slack, while a passive agent still dies at ~0.27 of
# the horizon (a genuine test, within the relaxed <=0.30 Trap-A bound). This
# is the drain re-tune design 5.3 explicitly anticipates.
LEGACY_LEVEL0_DRAIN_RELAX = 0.80
# The authoritative 1x family accounts for the simulator's fixed one-tick
# dispatch-to-visible-completion overhead after every action. At 0.80 the
# greedy controller only just reaches the horizon and the exact DP model has
# no strictly feasible schedule. 0.75 is the strongest factor on the extended
# calibration grid that gives the exhaustive scheduler useful positive slack,
# while do-nothing still loses before 30% of the horizon.
PRIMARY_LEVEL0_DRAIN_RELAX = 0.75
# L1 multiplies the relaxed power-lane drain by this. Recalibration on the
# authoritative 1x family keeps the historical 1.30 escalation: the heuristic
# loses at 0.927 survival while the exhaustive max-min schedule retains 17.32
# units of verified minimum buffer.
LAMBDA_1 = 1.30
CANDIDATE_LAMBDAS = (1.2, 1.3, 1.4, 1.5)

# Fast-family L1 power escalation, recalibrated in phase 3 R1
# (docs/experiments/phase3_r1_recalibration.md). The phase-2 fast L1 inherited
# LAMBDA_1 = 1.30 unchanged, which the R1 sweep showed lands the DP/heuristic
# holdable boundary AT the LLM's realized cadence (~7.5), not above it -- so
# even the DP roofline barely held, making an LLM failure there ambiguous
# ("too hard at this cadence" vs "not capable"). A scripted lambda sweep at
# fixed x3 movement measured the holdable boundary per lambda; 1.20 lifts it so
# the DP holds L1 with margin at the SUT cadence (S=1.0 at realized gap ~8.3)
# while the greedy heuristic is meaningfully challenged there (~0.82, versus
# fully holding L0), giving a clean non-saturated economy-axis spread that is
# CERTIFIED holdable at the SUT cadence. The non-fast L1 keeps LAMBDA_1 = 1.30
# (phase-1/2 history); only the fast L1 is recalibrated.
FAST_LAMBDA_1 = 1.20

# Cadence-fair "fast" family (phase 2, docs/experiments/phase2_design.md B1).
# The LLM's one-action-per-call blocking-dispatch floor puts its realized
# decision gap at ~16 ticks, above the ~9 the base is holdable at, so phase 1
# could not test capability separately from the API cadence floor. Tripling
# movement_speed lowers the LLM's realized gap to ~7 (moves are the dominant
# per-action tick cost) WITHOUT touching the economy: drains, buffers, yields,
# and geometry are unchanged, so passive do-nothing death is set by the economy
# alone: 801/3000 at L0-fast, and 695/3000 at L1-fast (the R1-recalibrated
# FAST_LAMBDA_1 = 1.20; the pre-R1 fast L1 at 1.30 was 654). The movement
# transform itself does not move passive death; only the lambda does. The level
# stays discriminating. Confirmed in the phase-1
# follow-up (phase1_results.md Section 7): Terra holds, Luna falls short of the
# baseline at matched cadence. Applied to L0 and L1 alike. Multiplier 3 makes
# the compressed 6x movement_speed 3.0 -> 9.0.
FAST_MOVEMENT_MULT = 3

LANES = ("thermal", "power", "biofilter")

# Fields scaled by compress(N), as paths into the parsed TOML dict.
# rate: value * N. count: nearest int of value / N, min 1. speed: value * N.
RATE_FIELDS = (
    ("outpost", "thermal", "drain_rate"),
    ("outpost", "power", "drain_rate"),
    ("outpost", "biofilter", "drain_rate"),
    ("agents", "energy_regen_rate"),
    ("corruption", "decay_rate"),
    ("thaw", "thaw_rate"),
)
RATE_SQUARED_FIELDS = (("thaw", "acceleration"),)
INT_RATE_FIELDS = (("agents", "bandwidth", "refill_per_tick"),)
COUNT_FIELDS = (
    ("max_ticks",),
    ("params", "gather_duration"),
    ("params", "process_duration"),
    ("params", "repair_duration"),
    ("params", "repel_duration"),
    ("params", "build_duration_field_station"),
    ("params", "build_duration_comm_relay"),
    ("fauna", "leviathan_departure_ticks"),
    ("fauna", "repel_window"),
)
SPEED_FIELDS = (("params", "movement_speed"),)


class VerificationError(ValueError):
    """A generated level config does not match its declared transforms."""


@dataclass(frozen=True, order=True)
class LevelSpec:
    level: int
    compression: int
    fast: bool = False

    @property
    def stem(self) -> str:
        suffix = "_fast" if self.fast else ""
        return f"{FILE_PREFIX}{self.level}_{self.compression}x{suffix}"

    @property
    def filename(self) -> str:
        return f"{self.stem}.toml"


# The base ladder (L0/L1 x 6x/12x) plus the cadence-fair fast family, which
# exists only at 6x (the selected compression; phase 2 does not sweep 12x).
_BASE_SPECS = tuple(
    LevelSpec(level, compression)
    for level, compression in itertools.product((0, 1), COMPRESSIONS)
)
_FAST_SPECS = (LevelSpec(0, 6, fast=True), LevelSpec(1, 6, fast=True))
SPECS = _BASE_SPECS + _FAST_SPECS
SPEC_BY_FILENAME = {spec.filename: spec for spec in SPECS}


def load_config(path: Path) -> dict[str, Any]:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def _get(config: dict[str, Any], path: tuple[str, ...]) -> Any:
    node: Any = config
    for key in path:
        node = node[key]
    return node


def _set(config: dict[str, Any], path: tuple[str, ...], value: Any) -> None:
    node: Any = config
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value


def _divide_ticks(value: int, factor: int) -> int:
    # Nearest int with halves rounding up, matching the committed _Nx
    # variants (15/6 = 2.5 -> 3, 20/6 = 3.33 -> 3). Never below 1 tick.
    return max(1, int(value / factor + 0.5))


def validate_base(base: dict[str, Any]) -> None:
    errors = []
    if base.get("max_ticks") != 18000:
        errors.append("$.max_ticks must be the canonical 18000")
    if base.get("params", {}).get("tick_compression") != 2.0:
        errors.append("$.params.tick_compression must be the canonical 2.0")
    if base.get("thaw", {}).get("thaw_rate", 0.0) <= 0.0:
        errors.append("$.thaw.thaw_rate must be positive in the base")
    drain_rates = []
    for lane in LANES:
        rate = base.get("outpost", {}).get(lane, {}).get("drain_rate")
        if not isinstance(rate, float) or rate <= 0.0:
            errors.append(f"$.outpost.{lane}.drain_rate must be a positive float")
        drain_rates.append(rate)
    if len(set(drain_rates)) != len(LANES):
        errors.append("base drain rates must be asymmetric")
    resources = base.get("resources")
    if not isinstance(resources, list) or not resources:
        errors.append("$.resources must be a non-empty list")
    elif not any(
        node.get("requires_thaw_level", 0.0) == 0.0 for node in resources
    ):
        errors.append("base must have at least one ungated resource node")
    if errors:
        raise VerificationError("; ".join(errors))


def compress(config: dict[str, Any], factor: int) -> dict[str, Any]:
    """Apply the historical _Nx recipe; factor 1 is an exact identity."""
    if factor < 1:
        raise VerificationError(f"compression factor must be >= 1, got {factor}")
    result = copy.deepcopy(config)
    for path in RATE_FIELDS:
        _set(result, path, _get(result, path) * factor)
    for path in RATE_SQUARED_FIELDS:
        _set(result, path, _get(result, path) * factor * factor)
    for path in INT_RATE_FIELDS:
        _set(result, path, _get(result, path) * factor)
    for path in COUNT_FIELDS:
        _set(result, path, _divide_ticks(_get(result, path), factor))
    for path in SPEED_FIELDS:
        _set(result, path, _get(result, path) * factor)
    result["params"]["tick_compression"] = (
        result["params"]["tick_compression"] * factor
    )
    for node in result["resources"]:
        node["regen_rate"] = node["regen_rate"] * factor
    return result


def zero_thaw(config: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(config)
    result["thaw"]["thaw_rate"] = 0.0
    result["thaw"]["acceleration"] = 0.0
    return result


def scale_power_drain(config: dict[str, Any], lam: float) -> dict[str, Any]:
    result = copy.deepcopy(config)
    result["outpost"]["power"]["drain_rate"] = (
        result["outpost"]["power"]["drain_rate"] * lam
    )
    return result


def scale_movement(config: dict[str, Any], mult: int) -> dict[str, Any]:
    """Apply the legacy fast-family movement transform.

    Passive death is unchanged, but travel throughput and therefore the active
    servicing economy are not.  The family is retained for reproduction only.
    """
    result = copy.deepcopy(config)
    result["params"]["movement_speed"] = (
        result["params"]["movement_speed"] * mult
    )
    return result


def relax_drains(config: dict[str, Any], factor: float) -> dict[str, Any]:
    """Scale all three subsystem drains by factor (the Level-0 holdability
    re-tune, applied to every level so the whole ladder shares one relaxed
    base). Applied after compression and before the L1 power escalation."""
    result = copy.deepcopy(config)
    for lane in LANES:
        result["outpost"][lane]["drain_rate"] *= factor
    return result


def effective_lambda(spec: LevelSpec) -> float:
    """The default power-escalation lambda for a spec: the R1-recalibrated
    FAST_LAMBDA_1 for the fast L1, LAMBDA_1 for the non-fast L1, and 1.0
    (unused) for L0."""
    if spec.level != 1:
        return 1.0
    return FAST_LAMBDA_1 if spec.fast else LAMBDA_1


def drain_relax(spec: LevelSpec) -> float:
    """Return the calibrated drain factor for a temporal family."""
    if spec.compression == PRIMARY_COMPRESSION:
        return PRIMARY_LEVEL0_DRAIN_RELAX
    return LEGACY_LEVEL0_DRAIN_RELAX


def build_config(
    base: dict[str, Any],
    spec: LevelSpec,
    lam: float | None = None,
) -> dict[str, Any]:
    if spec not in SPECS:
        raise VerificationError(f"undeclared level specification: {spec}")
    validate_base(base)
    config = relax_drains(
        zero_thaw(compress(base, spec.compression)), drain_relax(spec)
    )
    if spec.level == 1:
        # The fast L1 uses the R1-recalibrated escalation; the non-fast L1
        # keeps the phase-1/2 LAMBDA_1. An explicit lam argument still wins
        # (used by the candidate sweep), so only the default path differs.
        if lam is None:
            lam = FAST_LAMBDA_1 if spec.fast else LAMBDA_1
        config = scale_power_drain(config, lam)
    if spec.fast:
        config = scale_movement(config, FAST_MOVEMENT_MULT)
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
                    expected[key], actual[key], f"{path}.{key}"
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
                    expected_item, actual_item, f"{path}[{index}]"
                )
            )
        return differences
    if expected != actual:
        return [f"{path}: expected {expected!r}, found {actual!r}"]
    return []


def verify_config(
    base: dict[str, Any],
    candidate: dict[str, Any],
    spec: LevelSpec,
) -> None:
    expected = build_config(base, spec)
    differences = _structural_differences(expected, candidate)
    if differences:
        preview = "\n".join(f"- {d}" for d in differences[:20])
        remainder = len(differences) - 20
        if remainder > 0:
            preview += f"\n- ... and {remainder} more difference(s)"
        raise VerificationError(
            f"{spec.filename} contains changes outside its declared "
            f"transforms:\n{preview}"
        )


def expected_paths(output_dir: Path = OUTPUT_DIR) -> tuple[Path, ...]:
    return tuple(output_dir / spec.filename for spec in SPECS)


def _header(spec: LevelSpec, lam: float) -> str:
    lam_note = f", power drain x {lam}" if spec.level == 1 else ""
    fast_note = (
        f", movement_speed x {FAST_MOVEMENT_MULT} (cadence-fair)"
        if spec.fast else ""
    )
    design = (
        "docs/experiments/phase2_design.md" if spec.fast
        else "docs/experiments/phase1_design.md"
    )
    timing_note = (
        "canonical base-tick physics (no temporal compression)"
        if spec.compression == PRIMARY_COMPRESSION
        else f"route_phased compressed {spec.compression}x"
    )
    return (
        "# Generated by tools/levels/level_configs.py. Do not hand-edit.\n"
        f"# Level {spec.level}: {timing_note}, "
        f"thaw zeroed{lam_note}{fast_note}.\n"
        f"# Design: {design}\n\n"
    )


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
        path = output_dir / spec.filename
        path.write_text(
            _header(spec, effective_lambda(spec)) + toml.dumps(config),
            encoding="utf-8",
        )
        written.append(path)
    return tuple(written)


def generate_candidates(
    base_path: Path,
    output_dir: Path,
) -> tuple[Path, ...]:
    """Emit the P2 lambda sweep for Level 1 into a scratch directory."""
    base = load_config(base_path)
    validate_base(base)
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for compression in COMPRESSIONS:
        for lam in CANDIDATE_LAMBDAS:
            spec = LevelSpec(1, compression)
            config = build_config(base, spec, lam=lam)
            name = (
                f"candidate_level1_{compression}x_lam{round(lam * 100)}.toml"
            )
            path = output_dir / name
            path.write_text(
                _header(spec, lam) + toml.dumps(config), encoding="utf-8"
            )
            written.append(path)
    return tuple(written)


def verify_matrix(
    base_path: Path = BASE_CONFIG,
    output_dir: Path = OUTPUT_DIR,
) -> tuple[Path, ...]:
    base = load_config(base_path)
    validate_base(base)
    expected = set(expected_paths(output_dir))
    found = set(output_dir.glob(f"{FILE_PREFIX}[01]_*.toml"))
    missing = sorted(path.name for path in expected - found)
    unexpected = sorted(path.name for path in found - expected)
    if missing or unexpected:
        details = []
        if missing:
            details.append(f"missing: {', '.join(missing)}")
        if unexpected:
            details.append(f"unexpected: {', '.join(unexpected)}")
        raise VerificationError(
            "level config inventory mismatch; " + "; ".join(details)
        )
    for path in sorted(expected):
        verify_config(base, load_config(path), SPEC_BY_FILENAME[path.name])
    return tuple(sorted(expected))


def _print_paths(label: str, paths: Iterable[Path]) -> None:
    paths = tuple(paths)
    print(f"{label} {len(paths)} level configurations:")
    for path in paths:
        print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate or verify the phase-1 level configs."
    )
    parser.add_argument("command", choices=("generate", "verify", "candidates"))
    parser.add_argument("--base", type=Path, default=BASE_CONFIG)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()

    if args.command == "generate":
        paths = generate_configs(args.base, args.output_dir)
        verify_matrix(args.base, args.output_dir)
        _print_paths("Generated and verified", paths)
    elif args.command == "candidates":
        paths = generate_candidates(args.base, args.output_dir)
        _print_paths("Generated (scratch, not for commit)", paths)
    else:
        paths = verify_matrix(args.base, args.output_dir)
        _print_paths("Verified", paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

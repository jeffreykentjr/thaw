#!/usr/bin/env python3
"""Validate PR33 timing semantics and config migration."""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import toml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "tools"))

from verify_synchronous_parity import normalize_actions, run_heuristic  # noqa: E402


RATE_DIVISOR = 60.0
ACCEL_DIVISOR = 3600.0
EPISODES_DIR = PROJECT_ROOT / "episodes"
DEFAULT_BASE_REF = "8b7919b^1"
DEFAULT_SNIPPETS = {
    "thaw-sim/src/config/mod.rs": [
        "base_repel_cost: 5.0 / 60.0",
        "movement_speed: 2.0 / 60.0",
    ],
    "thaw-sim/src/ecs/components.rs": [
        "decay_rate: 0.01 / 60.0",
    ],
}


def _load_git_toml(ref: str, path: Path) -> dict:
    rel = path.relative_to(PROJECT_ROOT).as_posix()
    result = subprocess.run(
        ["git", "show", f"{ref}:{rel}"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"failed to read {rel} from {ref}: {result.stderr.strip()}")
    return toml.loads(result.stdout)


def _exists_in_git_ref(ref: str, path: Path) -> bool:
    rel = path.relative_to(PROJECT_ROOT).as_posix()
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{ref}:{rel}"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode == 0


def _approx_equal(left: float, right: float, *, rel_tol: float = 1e-9, abs_tol: float = 1e-12) -> bool:
    return math.isclose(left, right, rel_tol=rel_tol, abs_tol=abs_tol)


def _compare_field(errors: list[str], file_name: str, label: str, before: float | None, after: float | None, divisor: float) -> None:
    if before is None and after is None:
        return
    if before is None or after is None:
        errors.append(f"{file_name}: {label} missing on one side of migration")
        return
    expected = before / divisor if before != 0.0 else 0.0
    if not _approx_equal(after, expected):
        errors.append(f"{file_name}: {label} expected {expected!r}, found {after!r}")


def audit_episode_configs(base_ref: str) -> list[str]:
    errors: list[str] = []
    for path in sorted(EPISODES_DIR.glob("*.toml")):
        if not _exists_in_git_ref(base_ref, path):
            continue
        old_cfg = _load_git_toml(base_ref, path)
        new_cfg = toml.loads(path.read_text())
        file_name = path.name

        _compare_field(errors, file_name, "thaw.thaw_rate", old_cfg.get("thaw", {}).get("thaw_rate"), new_cfg.get("thaw", {}).get("thaw_rate"), RATE_DIVISOR)
        _compare_field(errors, file_name, "thaw.acceleration", old_cfg.get("thaw", {}).get("acceleration"), new_cfg.get("thaw", {}).get("acceleration"), ACCEL_DIVISOR)

        for subsystem in ("thermal", "power", "biofilter"):
            _compare_field(
                errors,
                file_name,
                f"outpost.{subsystem}.drain_rate",
                old_cfg.get("outpost", {}).get(subsystem, {}).get("drain_rate"),
                new_cfg.get("outpost", {}).get(subsystem, {}).get("drain_rate"),
                RATE_DIVISOR,
            )

        _compare_field(
            errors,
            file_name,
            "agents.energy_regen_rate",
            old_cfg.get("agents", {}).get("energy_regen_rate"),
            new_cfg.get("agents", {}).get("energy_regen_rate"),
            RATE_DIVISOR,
        )

        old_resources = old_cfg.get("resources", [])
        new_resources = new_cfg.get("resources", [])
        if len(old_resources) != len(new_resources):
            errors.append(f"{file_name}: resource table length changed ({len(old_resources)} -> {len(new_resources)})")
        for idx, (old_res, new_res) in enumerate(zip(old_resources, new_resources)):
            if old_res.get("zone_id") != new_res.get("zone_id") or old_res.get("resource_type") != new_res.get("resource_type"):
                errors.append(f"{file_name}: resource row {idx} identity changed")
                continue
            _compare_field(
                errors,
                file_name,
                f"resources[{idx}].regen_rate",
                old_res.get("regen_rate"),
                new_res.get("regen_rate"),
                RATE_DIVISOR,
            )

        for field in ("base_rate", "assimilation_rate", "decay_rate"):
            _compare_field(
                errors,
                file_name,
                f"corruption.{field}",
                old_cfg.get("corruption", {}).get(field),
                new_cfg.get("corruption", {}).get(field),
                RATE_DIVISOR,
            )
    return errors


def audit_source_defaults() -> list[str]:
    errors: list[str] = []
    for rel_path, snippets in DEFAULT_SNIPPETS.items():
        text = (PROJECT_ROOT / rel_path).read_text()
        for snippet in snippets:
            if snippet not in text:
                errors.append(f"{rel_path}: missing snippet {snippet!r}")
    return errors


def _strip_nonsalient_state(value):
    if isinstance(value, dict):
        return {
            k: _strip_nonsalient_state(v)
            for k, v in value.items()
            if k not in {"last_action_result", "messages", "message", "last_error", "wall_clock_ms"}
        }
    if isinstance(value, list):
        return [_strip_nonsalient_state(v) for v in value]
    return value


def _normalize_semantic_actions(actions: list[dict]) -> list[dict]:
    normalized = []
    for action in normalize_actions(actions):
        entry = dict(action)
        if "state_before" in entry:
            entry["state_before"] = _strip_nonsalient_state(entry["state_before"])
        if "state_after" in entry:
            entry["state_after"] = _strip_nonsalient_state(entry["state_after"])
        normalized.append(entry)
    return normalized


def _compare_results(native_result: dict, other_result: dict, native_actions: list[dict], other_actions: list[dict], label: str) -> list[str]:
    errors: list[str] = []
    comparable_keys = ["outcome", "survival_ticks", "steps", "total_messages_sent"]
    for key in comparable_keys:
        if native_result.get(key) != other_result.get(key):
            errors.append(f"{label}: result mismatch for {key}: {native_result.get(key)!r} != {other_result.get(key)!r}")

    native_throughput = native_result.get("mean_throughput")
    other_throughput = other_result.get("mean_throughput")
    if native_throughput is not None and other_throughput is not None and native_throughput != other_throughput:
        errors.append(f"{label}: result mismatch for mean_throughput: {native_throughput!r} != {other_throughput!r}")

    normalized_native = _normalize_semantic_actions(native_actions)
    normalized_other = _normalize_semantic_actions(other_actions)
    if normalized_native != normalized_other:
        mismatch_at = None
        for idx, (lhs, rhs) in enumerate(zip(normalized_native, normalized_other), start=1):
            if lhs != rhs:
                mismatch_at = {"step": idx, "native": lhs, "other": rhs}
                break
        if mismatch_at is None and len(normalized_native) != len(normalized_other):
            mismatch_at = {"native_len": len(normalized_native), "other_len": len(normalized_other)}
        errors.append(f"{label}: action log mismatch {json.dumps(mismatch_at, sort_keys=True)}")
    return errors


def run_cross_rate_parity(config: str, seed: int, max_steps: int, timeout: int, start_tick: int, step_ticks: int) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix=f"thaw_cross_rate_{config}_") as tmp:
        tmp_root = Path(tmp)
        baseline_log = tmp_root / "baseline_60.jsonl"
        baseline_result, baseline_actions = run_heuristic(
            config,
            60,
            seed,
            True,
            baseline_log,
            max_steps,
            timeout,
            realtime=False,
            normalized_policy=True,
            normalized_start_tick=start_tick,
            normalized_step_ticks=step_ticks,
            comms=False,
        )
        for rate in (2, 10, 30):
            rate_log = tmp_root / f"rate_{rate}.jsonl"
            result, actions = run_heuristic(
                config,
                rate,
                seed,
                True,
                rate_log,
                max_steps,
                timeout,
                realtime=False,
                normalized_policy=True,
                normalized_start_tick=start_tick,
                normalized_step_ticks=step_ticks,
                comms=False,
            )
            errors.extend(_compare_results(baseline_result, result, baseline_actions, actions, f"{config} 60Hz vs {rate}Hz"))
    return errors


def run_sync_parity(config: str, seed: int, max_steps: int, timeout: int, start_tick: int, step_ticks: int) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix=f"thaw_sync_parity_{config}_") as tmp:
        tmp_root = Path(tmp)
        continuous_log = tmp_root / "continuous.jsonl"
        synchronous_log = tmp_root / "synchronous.jsonl"
        continuous_result, continuous_actions = run_heuristic(
            config,
            60,
            seed,
            False,
            continuous_log,
            max_steps,
            timeout,
            realtime=True,
            normalized_policy=True,
            normalized_start_tick=start_tick,
            normalized_step_ticks=step_ticks,
            comms=False,
        )
        synchronous_result, synchronous_actions = run_heuristic(
            config,
            60,
            seed,
            True,
            synchronous_log,
            max_steps,
            timeout,
            realtime=False,
            normalized_policy=True,
            normalized_start_tick=start_tick,
            normalized_step_ticks=step_ticks,
            comms=False,
        )
        errors.extend(_compare_results(continuous_result, synchronous_result, continuous_actions, synchronous_actions, f"{config} continuous vs synchronous"))
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate PR33 tick semantics and config migration")
    parser.add_argument("--base-ref", default=DEFAULT_BASE_REF, help="Pre-PR33 git ref for config audit")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-steps", type=int, default=40000)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--normalized-start-tick", type=int, default=60)
    parser.add_argument("--normalized-step-ticks", type=int, default=6)
    args = parser.parse_args()

    errors = []
    errors.extend(audit_episode_configs(args.base_ref))
    errors.extend(audit_source_defaults())
    errors.extend(run_cross_rate_parity("or_standard", args.seed, args.max_steps, args.timeout, args.normalized_start_tick, args.normalized_step_ticks))
    errors.extend(run_cross_rate_parity("validation", args.seed, args.max_steps, args.timeout, args.normalized_start_tick, args.normalized_step_ticks))
    errors.extend(run_sync_parity("or_standard", args.seed, args.max_steps, args.timeout, args.normalized_start_tick, args.normalized_step_ticks))

    if errors:
        print(json.dumps({"status": "mismatch", "errors": errors}, indent=2))
        raise SystemExit(1)

    print(json.dumps(
        {
            "status": "ok",
            "base_ref": args.base_ref,
            "configs": ["or_standard", "validation"],
            "cross_rate_tick_rates": [2, 10, 30, 60],
            "synchronous_config": "or_standard",
            "seed": args.seed,
        },
        indent=2,
    ))


if __name__ == "__main__":
    main()

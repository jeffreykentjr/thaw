#!/usr/bin/env python3
"""Run and analyze the preregistered local 2x2x2 factorial.

Three crossed factors: scientists (2 vs 4) x drains (asymmetric vs
symmetric) x action-interval K (0 vs 10), 30 seeds per cell = 240
observations across 8 cells. The action-interval-jitter CV is positive
so the latency-gate RNG makes seeds carry a genuine within-cell error
term (active whenever K > 0). A fourth `graph` factor (base vs a richer
route set) was dropped from the v1 4-factor design after it was shown to
be inert: base and richer were bit-identical on every metric in all
paired cells because the scripted controllers never traverse the added
routes. See rebuttal/runs/factorial_v1 for the inert-factor evidence.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import fcntl
import hashlib
import itertools
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from . import factorial_configs
    from .common import ROOT, find_thaw_sim, require_clean_pushed, sha256_file, write_json
except ImportError:
    import factorial_configs
    from common import ROOT, find_thaw_sim, require_clean_pushed, sha256_file, write_json


BATCH_ID = "factorial-v2"
CANONICAL_OUT_DIR = (
    ROOT / "rebuttal" / "runs" / "factorial_v2"
).resolve()
def _resolve_simulator() -> Path:
    """Locate thaw-sim via the shared helper (THAW_SIM_BINARY override,
    release build, else the debug build, then PATH; see common.find_thaw_sim)."""
    return find_thaw_sim()



# sys.executable verbatim: resolving it would dereference a venv symlink to
# the base interpreter and drop the venv's site-packages in children.
PYTHON = Path(sys.executable)
AGENT = (ROOT / "tools" / "baselines" / "heuristic_agent.py").resolve()
SIMULATOR = _resolve_simulator()
RUNNER = Path(__file__).resolve()
TICK_RATE = 60
MAX_STEPS = 40_000
SEEDS = tuple(range(30))
K_LEVELS = (0, 10)
# Positive jitter CV so the latency-gate RNG (seeded from --seed) makes
# seeds carry a genuine within-cell error term. The gate only draws jitter
# when K > 0, so the jitter-driven error term lives in the K>0 cells; K=0
# cells get no jitter and are near-deterministic (any residual within-cell
# variance there comes from the sim itself, not the gate). Pooled contrast
# standard errors are estimated from whichever cells carry variance.
JITTER_CV = 0.5
CONFIG_COUNT = 4
CELL_COUNT = len(K_LEVELS) * CONFIG_COUNT
OBSERVATION_COUNT = CELL_COUNT * len(SEEDS)
MAX_PARALLEL_LIMIT = 32
DEFAULT_TIMEOUT_SECONDS = 300.0
# Two-sided 95% normal quantile for contrast confidence intervals.
Z95 = 1.959963984540054
VALID_OUTCOMES = {"win", "loss"}
# The heuristic agent tags every result with the per-dispatch shaping plus
# terminal survival reward. Pre-migration runs (e.g. factorial-v1) used the
# plain "dispatch_time_v1" tag that omitted the terminal term; the current
# binary always emits the "+terminal" tag, so the validator pins that.
REWARD_ATTRIBUTION = "dispatch_time_v1+terminal"
FACTOR_NAMES = ("scientists", "drains", "k")
METRIC_NAMES = ("outcome", "survival", "reward", "deposits")
RESULT_PREFIX = "RESULT_JSON:"
IMPLEMENTATION_FILES = (
    RUNNER,
    AGENT,
    (ROOT / "tools" / "baselines" / "_latency_gate.py").resolve(),
    (ROOT / "tools" / "baselines" / "_dispatch_reward.py").resolve(),
    (ROOT / "openreward" / "server.py").resolve(),
    (ROOT / "openreward" / "reward.py").resolve(),
)


class DuplicateJsonKeyError(ValueError):
    """Raised when JSON contains an ambiguous duplicate object key."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number: {value}")


def strict_json_loads(payload: str) -> Any:
    return json.loads(
        payload,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
    )


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def condition_id(spec: dict[str, Any]) -> str:
    return (
        f"s{spec['scientists']}_{spec['drains']}"
        f"_K{spec['k']}"
    )


def run_id(spec: dict[str, Any]) -> str:
    return f"{BATCH_ID}/{condition_id(spec)}/seed-{spec['seed']}"


def observation_key(record: dict[str, Any]) -> tuple[str, int]:
    return record["condition_id"], record["seed"]


def attempt_key(record: dict[str, Any]) -> tuple[str, int, int]:
    return record["condition_id"], record["seed"], record["attempt"]


def matrix() -> list[dict[str, Any]]:
    rows = []
    for config_spec in factorial_configs.SPECS:
        for k in K_LEVELS:
            for seed in SEEDS:
                spec = {
                    "scientists": config_spec.scientists,
                    "drains": config_spec.drains,
                    "k": k,
                    "seed": seed,
                    "config": config_spec.stem,
                    "tick_rate": TICK_RATE,
                    "max_steps": MAX_STEPS,
                    "synchronous": True,
                    "no_realtime": True,
                    "action_interval_jitter_cv": JITTER_CV,
                }
                spec["condition_id"] = condition_id(spec)
                spec["run_id"] = run_id(spec)
                rows.append(spec)
    return rows


def canonical_inventory() -> list[dict[str, Any]]:
    return [dict(spec) for spec in matrix()]


def config_paths() -> tuple[Path, ...]:
    return factorial_configs.expected_paths()


def provenance() -> dict[str, Any]:
    return {
        "runner_sha256": sha256_file(RUNNER),
        "simulator_path": str(SIMULATOR),
        "simulator_sha256": sha256_file(SIMULATOR),
        "config_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in config_paths()
        },
        "implementation_sha256": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in IMPLEMENTATION_FILES
        },
        "python_executable": str(PYTHON),
        "python_version": subprocess.check_output(
            [str(PYTHON), "-c", "import sys; print(sys.version)"],
            text=True,
        ).strip(),
    }


def output_paths(
    out_dir: Path, spec: dict[str, Any], attempt: int
) -> dict[str, Path]:
    slug = (
        f"{spec['condition_id']}_seed-{spec['seed']}_attempt-{attempt}"
    )
    return {
        "log": out_dir / "logs" / f"{slug}.log",
        "actions": out_dir / "actions" / f"{slug}.jsonl",
    }


def journal_path(
    out_dir: Path, spec: dict[str, Any], attempt: int
) -> Path:
    slug = (
        f"{spec['condition_id']}_seed-{spec['seed']}_attempt-{attempt}"
    )
    return out_dir / "attempts" / f"{slug}.json"


def command(
    spec: dict[str, Any], paths: dict[str, Path]
) -> list[str]:
    cmd = [
        str(PYTHON),
        str(AGENT),
        "--config",
        spec["config"],
        "--tick-rate",
        str(spec["tick_rate"]),
        "--max-steps",
        str(spec["max_steps"]),
        "--no-realtime",
        "--synchronous",
        "--action-log",
        str(paths["actions"]),
        "--seed",
        str(spec["seed"]),
        "--action-interval-jitter-cv",
        str(JITTER_CV),
    ]
    if spec["k"] > 0:
        cmd.extend(["--action-interval-ticks", str(spec["k"])])
    return cmd


def parse_result(output: str) -> tuple[dict[str, Any] | None, str | None]:
    payloads = [
        line[len(RESULT_PREFIX) :].strip()
        for line in output.splitlines()
        if line.startswith(RESULT_PREFIX)
    ]
    if len(payloads) != 1:
        return None, (
            f"expected exactly one RESULT_JSON, found {len(payloads)}"
        )
    try:
        result = strict_json_loads(payloads[0])
    except (json.JSONDecodeError, DuplicateJsonKeyError, ValueError) as exc:
        return None, f"malformed RESULT_JSON: {exc}"
    if not isinstance(result, dict):
        return None, "RESULT_JSON is not an object"
    return result, None


def _finite_number(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def result_validation_error(
    result: object, spec: dict[str, Any]
) -> str | None:
    if not isinstance(result, dict):
        return "RESULT_JSON is not an object"
    expected = {
        "agent": "heuristic",
        "config": spec["config"],
        "seed": spec["seed"],
        "synchronous": True,
        "action_interval_ticks": spec["k"] if spec["k"] else None,
        "action_interval_jitter_cv": JITTER_CV,
        "reward_attribution": REWARD_ATTRIBUTION,
        "mode": "endurance",
        "prompt_variant": "default",
    }
    for field, expected_value in expected.items():
        value = result.get(field)
        if type(value) is not type(expected_value) or value != expected_value:
            return f"invalid RESULT_JSON {field}: {value!r}"
    if type(result.get("steps")) is not int or result["steps"] < 0:
        return f"invalid RESULT_JSON steps: {result.get('steps')!r}"
    if not _finite_number(result.get("total_reward")):
        return (
            "invalid RESULT_JSON total_reward: "
            f"{result.get('total_reward')!r}"
        )
    if result.get("outcome") not in VALID_OUTCOMES:
        return f"invalid RESULT_JSON outcome: {result.get('outcome')!r}"
    ticks = result.get("survival_ticks")
    if type(ticks) is not int or not 0 <= ticks <= 18_000:
        return f"invalid RESULT_JSON survival_ticks: {ticks!r}"
    tick_rate = result.get("tick_rate")
    if not _finite_number(tick_rate) or float(tick_rate) != TICK_RATE:
        return f"invalid RESULT_JSON tick_rate: {tick_rate!r}"
    return None


def validate_action_log(
    path: Path, result: dict[str, Any], spec: dict[str, Any]
) -> tuple[int | None, str | None]:
    if not path.is_file():
        return None, f"missing action log: {path}"
    rows: list[dict[str, Any]] = []
    try:
        with path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = strict_json_loads(line)
                if not isinstance(row, dict):
                    return None, (
                        f"action log line {line_number} is not an object"
                    )
                expected = {
                    "step": len(rows) + 1,
                    "config": spec["config"],
                    "seed": spec["seed"],
                    "synchronous": True,
                    "action_interval_ticks": (
                        spec["k"] if spec["k"] else None
                    ),
                    "action_interval_jitter_cv": JITTER_CV,
                }
                for field, expected_value in expected.items():
                    value = row.get(field)
                    if (
                        type(value) is not type(expected_value)
                        or value != expected_value
                    ):
                        return None, (
                            f"action log line {line_number} invalid "
                            f"{field}: {value!r}"
                        )
                if (
                    type(row.get("agent_id")) is not int
                    or row["agent_id"] < 0
                    or type(row.get("tick")) is not int
                    or row["tick"] < 0
                    or type(row.get("action_name")) is not str
                    or not row["action_name"]
                    or not _finite_number(row.get("reward"))
                ):
                    return None, (
                        f"action log line {line_number} has invalid types"
                    )
                rows.append(row)
    except (
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        DuplicateJsonKeyError,
        ValueError,
    ) as exc:
        return None, f"malformed action log: {exc}"
    if len(rows) != result["steps"]:
        return None, (
            f"action/result step mismatch: {len(rows)} != "
            f"{result['steps']}"
        )
    deposits = sum(
        row["action_name"] == "deposit" and row["reward"] > 0
        for row in rows
    )
    return deposits, None


def running_record(
    spec: dict[str, Any],
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
) -> dict[str, Any]:
    return {
        "batch_id": BATCH_ID,
        **spec,
        "attempt": attempt,
        "status": "running",
        "started_at": utc_now(),
        "ended_at": None,
        "elapsed_seconds": None,
        "command": cmd,
        "environment": {"THAW_SIM_BINARY": str(SIMULATOR)},
        "paths": {name: str(path.resolve()) for name, path in paths.items()},
        "returncode": None,
        "timed_out": False,
        "result": None,
        "result_validation_error": None,
        "credited_deposits": None,
    }


def persist_journal(
    out_dir: Path, spec: dict[str, Any], attempt: int, record: dict[str, Any]
) -> None:
    path = journal_path(out_dir, spec, attempt)
    write_json(path, record)
    directory_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def terminate_process(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
        process.wait(timeout=5)
    except (ProcessLookupError, subprocess.TimeoutExpired):
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()


def finalize_attempt(
    *,
    out_dir: Path,
    spec: dict[str, Any],
    attempt: int,
    running: dict[str, Any],
    output: str,
    returncode: int,
    timed_out: bool,
) -> dict[str, Any]:
    paths = {name: Path(path) for name, path in running["paths"].items()}
    paths["log"].write_text(output, encoding="utf-8")
    result, parse_error = parse_result(output)
    validation_error = parse_error
    if validation_error is None:
        validation_error = result_validation_error(result, spec)
    deposits = None
    if validation_error is None:
        assert result is not None
        deposits, action_error = validate_action_log(
            paths["actions"], result, spec
        )
        validation_error = action_error
    infrastructure = (
        timed_out
        or returncode != 0
        or validation_error is not None
    )
    record = {
        **running,
        "status": (
            "infrastructure_failure" if infrastructure else "complete"
        ),
        "ended_at": utc_now(),
        "elapsed_seconds": round(
            time.monotonic() - running["_monotonic_started"], 3
        ),
        "returncode": returncode,
        "timed_out": timed_out,
        "result": result,
        "result_validation_error": validation_error,
        "credited_deposits": deposits,
        "artifact_sha256": {
            name: sha256_file(path)
            for name, path in paths.items()
            if path.is_file()
        },
    }
    record.pop("_monotonic_started", None)
    persist_journal(out_dir, spec, attempt, record)
    return record


def run_attempt(
    out_dir: Path,
    spec: dict[str, Any],
    attempt: int,
    timeout_seconds: float,
) -> dict[str, Any]:
    paths = output_paths(out_dir, spec, attempt)
    cmd = command(spec, paths)
    record = running_record(spec, attempt, paths, cmd)
    record["_monotonic_started"] = time.monotonic()
    persisted = dict(record)
    persisted.pop("_monotonic_started")
    persist_journal(out_dir, spec, attempt, persisted)
    process: subprocess.Popen[str] | None = None
    try:
        env = os.environ.copy()
        env["THAW_SIM_BINARY"] = str(SIMULATOR)
        process = subprocess.Popen(
            cmd,
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
        )
        output, _ = process.communicate(timeout=timeout_seconds)
        return finalize_attempt(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            running=record,
            output=output or "",
            returncode=(
                process.returncode if process.returncode is not None else -1
            ),
            timed_out=False,
        )
    except subprocess.TimeoutExpired:
        assert process is not None
        terminate_process(process)
        output, _ = process.communicate()
        return finalize_attempt(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            running=record,
            output=output or "",
            returncode=(
                process.returncode if process.returncode is not None else -1
            ),
            timed_out=True,
        )
    except BaseException as exc:
        if process is not None:
            terminate_process(process)
            try:
                output, _ = process.communicate()
            except (OSError, ValueError):
                output = ""
        else:
            output = ""
        detail = (
            f"{output or ''}\nrunner exception: "
            f"{type(exc).__name__}: {exc}\n"
        )
        return finalize_attempt(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            running=record,
            output=detail,
            returncode=-1,
            timed_out=False,
        )


def load_json_file(path: Path) -> dict[str, Any]:
    value = strict_json_loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"{path} is not a JSON object")
    return value


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        value = strict_json_loads(line)
        if not isinstance(value, dict):
            raise RuntimeError(
                f"{path}:{line_number} is not a JSON object"
            )
        records.append(value)
    return records


def recover_records(
    out_dir: Path, summary_records: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    by_key: dict[tuple[str, int, int], dict[str, Any]] = {}
    for record in summary_records:
        key = attempt_key(record)
        if key in by_key:
            raise RuntimeError(f"duplicate summary attempt: {key}")
        by_key[key] = record
    for path in sorted((out_dir / "attempts").glob("*.json")):
        record = load_json_file(path)
        key = attempt_key(record)
        prior = by_key.get(key)
        if prior is not None and prior != record:
            raise RuntimeError(f"conflicting attempt journal: {key}")
        by_key[key] = record
    return sorted(
        by_key.values(),
        key=lambda row: (
            row["condition_id"],
            row["seed"],
            row["attempt"],
        ),
    )


def finalize_running_records(
    out_dir: Path,
    records: list[dict[str, Any]],
    specs_by_key: dict[tuple[str, int], dict[str, Any]],
) -> list[dict[str, Any]]:
    finalized = []
    for record in records:
        if record.get("status") != "running":
            finalized.append(record)
            continue
        spec = specs_by_key[observation_key(record)]
        repaired = {
            **record,
            "status": "infrastructure_failure",
            "ended_at": utc_now(),
            "returncode": -1,
            "result_validation_error": (
                "runner stopped before attempt finalization"
            ),
            "artifact_sha256": {
                name: sha256_file(Path(path))
                for name, path in (record.get("paths") or {}).items()
                if Path(path).is_file()
            },
        }
        persist_journal(
            out_dir, spec, repaired["attempt"], repaired
        )
        finalized.append(repaired)
    return finalized


def validate_records(
    out_dir: Path,
    records: list[dict[str, Any]],
    specs: list[dict[str, Any]],
) -> None:
    expected = {observation_key(spec): spec for spec in specs}
    grouped: dict[tuple[str, int], list[dict[str, Any]]] = {}
    seen_attempts: set[tuple[str, int, int]] = set()
    for record in records:
        obs_key = observation_key(record)
        spec = expected.get(obs_key)
        if spec is None:
            raise RuntimeError(f"unexpected factorial observation: {obs_key}")
        for field, value in spec.items():
            if type(record.get(field)) is not type(value) or record.get(
                field
            ) != value:
                raise RuntimeError(
                    f"recovered {obs_key} changed {field}"
                )
        key = attempt_key(record)
        if key in seen_attempts:
            raise RuntimeError(f"duplicate factorial attempt: {key}")
        seen_attempts.add(key)
        if type(record.get("attempt")) is not int or record["attempt"] not in (
            0,
            1,
        ):
            raise RuntimeError(f"invalid attempt number: {key}")
        if record.get("status") not in {
            "complete",
            "infrastructure_failure",
        }:
            raise RuntimeError(f"invalid recovered status: {key}")
        paths = output_paths(out_dir, spec, record["attempt"])
        expected_command = command(spec, paths)
        if record.get("batch_id") != BATCH_ID:
            raise RuntimeError(f"recovered batch identity changed: {key}")
        if record.get("command") != expected_command:
            raise RuntimeError(f"recovered command changed: {key}")
        if record.get("environment") != {
            "THAW_SIM_BINARY": str(SIMULATOR)
        }:
            raise RuntimeError(f"recovered environment changed: {key}")
        for name, path in paths.items():
            if (record.get("paths") or {}).get(name) != str(path.resolve()):
                raise RuntimeError(f"recovered path changed: {key}/{name}")
        grouped.setdefault(obs_key, []).append(record)
        if record["status"] != "complete":
            continue
        if (
            record.get("returncode") != 0
            or record.get("timed_out") is not False
            or record.get("result_validation_error") is not None
        ):
            raise RuntimeError(
                f"recovered complete execution state changed: {key}"
            )
        log_result, log_error = parse_result(
            paths["log"].read_text(encoding="utf-8")
        )
        if log_error or log_result != record.get("result"):
            raise RuntimeError(
                f"recovered RESULT_JSON/log mismatch: {key}"
            )
        result_error = result_validation_error(record.get("result"), spec)
        deposits, action_error = validate_action_log(
            paths["actions"], record["result"], spec
        )
        if result_error or action_error:
            raise RuntimeError(
                f"recovered complete record failed validation: "
                f"{result_error or action_error}"
            )
        if deposits != record.get("credited_deposits"):
            raise RuntimeError(f"recovered deposit count changed: {key}")
        for name, path in paths.items():
            if (
                (record.get("artifact_sha256") or {}).get(name)
                != sha256_file(path)
            ):
                raise RuntimeError(f"recovered artifact changed: {key}/{name}")
    for obs_key, attempts in grouped.items():
        attempts.sort(key=lambda row: row["attempt"])
        if [row["attempt"] for row in attempts] != list(
            range(len(attempts))
        ):
            raise RuntimeError(f"non-contiguous attempts: {obs_key}")
        completes = [
            index
            for index, row in enumerate(attempts)
            if row["status"] == "complete"
        ]
        if len(completes) > 1 or (
            completes and completes[0] != len(attempts) - 1
        ):
            raise RuntimeError(
                f"attempt exists after valid observation: {obs_key}"
            )


def complete_observations(
    records: list[dict[str, Any]]
) -> dict[tuple[str, int], dict[str, Any]]:
    return {
        observation_key(record): record
        for record in records
        if record["status"] == "complete"
    }


def append_summary_records(
    path: Path,
    known: set[tuple[str, int, int]],
    records: list[dict[str, Any]],
) -> None:
    with path.open("a", encoding="utf-8") as handle:
        for record in records:
            key = attempt_key(record)
            if key in known:
                continue
            handle.write(json.dumps(record, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
            known.add(key)


def contrast_subsets() -> list[tuple[str, ...]]:
    return [
        subset
        for size in range(1, len(FACTOR_NAMES) + 1)
        for subset in itertools.combinations(FACTOR_NAMES, size)
    ]


def _metric_values(record: dict[str, Any]) -> dict[str, float]:
    result = record["result"]
    return {
        "outcome": float(result["outcome"] == "win"),
        "survival": float(result["survival_ticks"]),
        "reward": float(result["total_reward"]),
        "deposits": float(record["credited_deposits"]),
    }


def _sample_moments(samples: list[float]) -> tuple[float, float, float]:
    """Return (mean, sample_std, standard_error_of_the_mean).

    Uses the unbiased (n-1) variance estimator. A cell with no within-cell
    variance (every seed identical) yields std == sem == 0.0; this is the
    usual state of the K=0 cells, where the latency gate draws no jitter.
    """
    n = len(samples)
    mean = math.fsum(samples) / n
    if n < 2:
        return mean, 0.0, 0.0
    variance = math.fsum((x - mean) ** 2 for x in samples) / (n - 1)
    std = math.sqrt(variance)
    return mean, std, std / math.sqrt(n)


def compute_analysis(
    records: list[dict[str, Any]],
    specs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    specs = specs or matrix()
    expected_keys = {observation_key(spec) for spec in specs}
    complete = complete_observations(records)
    if set(complete) != expected_keys or len(complete) != OBSERVATION_COUNT:
        missing = sorted(expected_keys - set(complete))
        raise RuntimeError(
            f"factorial analysis requires all {OBSERVATION_COUNT} valid "
            f"observations; missing={len(missing)}"
        )
    grouped: dict[
        tuple[int, str, int], list[dict[str, Any]]
    ] = {}
    for record in complete.values():
        cell_key = (
            record["scientists"],
            record["drains"],
            record["k"],
        )
        grouped.setdefault(cell_key, []).append(record)
    if len(grouped) != CELL_COUNT or any(
        len(rows) != len(SEEDS) for rows in grouped.values()
    ):
        raise RuntimeError(
            f"factorial cells are not exactly balanced "
            f"{CELL_COUNT} x {len(SEEDS)}"
        )

    cells = []
    means: dict[tuple[int, str, int], dict[str, float]] = {}
    # Var of each cell mean per metric: s_i^2 / n_i, used for contrast SEs.
    mean_variance: dict[tuple[int, str, int], dict[str, float]] = {}
    for cell_key in sorted(grouped):
        rows = sorted(grouped[cell_key], key=lambda row: row["seed"])
        if [row["seed"] for row in rows] != list(SEEDS):
            raise RuntimeError(f"factorial cell has wrong seeds: {cell_key}")
        values = [_metric_values(row) for row in rows]
        metric_summary = {}
        cell_means = {}
        cell_mean_var = {}
        for metric in METRIC_NAMES:
            samples = [row[metric] for row in values]
            mean, std, sem = _sample_moments(samples)
            cell_means[metric] = mean
            cell_mean_var[metric] = sem * sem
            metric_summary[metric] = {
                "mean": mean,
                "std": std,
                "sem": sem,
                "range": [min(samples), max(samples)],
            }
        means[cell_key] = cell_means
        mean_variance[cell_key] = cell_mean_var
        scientists, drains, k = cell_key
        cells.append(
            {
                "scientists": scientists,
                "drains": drains,
                "k": k,
                "codes": {
                    "scientists": -1 if scientists == 2 else 1,
                    "drains": -1 if drains == "asymmetric" else 1,
                    "k": -1 if k == 0 else 1,
                },
                "n": len(SEEDS),
                "metrics": metric_summary,
            }
        )

    cells_with_variance = sum(
        1
        for cell in cells
        if any(
            cell["metrics"][metric]["std"] > 0.0 for metric in METRIC_NAMES
        )
    )

    scale = 2.0 / CELL_COUNT
    contrasts = []
    for subset in contrast_subsets():
        metric_contrasts = {}
        for metric in METRIC_NAMES:
            signed_sum = 0.0
            variance_sum = 0.0
            for cell in cells:
                sign = math.prod(cell["codes"][factor] for factor in subset)
                cell_key = (cell["scientists"], cell["drains"], cell["k"])
                signed_sum += means[cell_key][metric] * sign
                variance_sum += mean_variance[cell_key][metric]
            estimate = scale * signed_sum
            # SE of a signed combination of independent cell means; the
            # sign only flips the coefficient, so sign^2 == 1 and the pooled
            # variance is scale^2 * sum_i Var(mean_i).
            standard_error = scale * math.sqrt(variance_sum)
            half_width = Z95 * standard_error
            metric_contrasts[metric] = {
                "estimate": estimate,
                "standard_error": standard_error,
                "ci95": [estimate - half_width, estimate + half_width],
            }
        contrasts.append(
            {"factors": list(subset), "metrics": metric_contrasts}
        )
    return {
        "batch_id": BATCH_ID,
        "observation_count": OBSERVATION_COUNT,
        "cell_count": CELL_COUNT,
        "replicates_per_cell": len(SEEDS),
        "jitter_cv": JITTER_CV,
        "cells_with_within_cell_variance": cells_with_variance,
        "replicate_interpretation": (
            "Seeds carry latency-gate jitter (cv>0), so within a cell they "
            "are independent stochastic replicates wherever K>0. K=0 cells "
            "get no gate jitter and are near-deterministic; most carry zero "
            "within-cell variance, though the sim can still surface minor "
            "seed sensitivity there. See cells_with_within_cell_variance."
        ),
        "contrast_formula": (
            f"(2/{CELL_COUNT}) * sum_i(y_i * product_{{j in S}} x_ij)"
        ),
        "inference": (
            "Contrast standard errors pool the within-cell mean variances "
            "s_i^2/n_i; ci95 uses a normal approximation "
            "(z=1.959964). No p-values are computed."
        ),
        "cells": cells,
        "contrasts": contrasts,
    }


def make_manifest(
    git: dict[str, str],
    runtime_provenance: dict[str, Any],
    timeout_seconds: float,
) -> dict[str, Any]:
    return {
        **git,
        "batch_id": BATCH_ID,
        "inventory_kind": "observations",
        "expected_observation_count": OBSERVATION_COUNT,
        "observation_inventory": canonical_inventory(),
        "attempt_policy": (
            "At most two attempts per observation; attempts are retries and "
            "are not additional observations."
        ),
        "attempt_count": 0,
        "valid_observation_count": 0,
        "primary_attempt_by_run_id": {},
        "run_timeout_seconds": timeout_seconds,
        "max_parallel_limit": MAX_PARALLEL_LIMIT,
        "provenance": runtime_provenance,
        "started_at": utc_now(),
        "status": "running",
    }


def update_manifest_counts(
    manifest: dict[str, Any], records: list[dict[str, Any]]
) -> None:
    complete = complete_observations(records)
    manifest["attempt_count"] = len(records)
    manifest["valid_observation_count"] = len(complete)
    manifest["primary_attempt_by_run_id"] = {
        record["run_id"]: record["attempt"]
        for record in sorted(
            complete.values(), key=lambda row: row["run_id"]
        )
    }
    manifest["updated_at"] = utc_now()


def require_clean_local() -> dict[str, str]:
    """Preflight for locally-committed (unpushed) rescue runs.

    Requires that every tracked file match HEAD (nothing staged or dirty),
    so the commit the manifest records is the code that actually ran, but
    does not demand that HEAD be pushed upstream and tolerates untracked
    scratch files left by other workstreams. Use only with
    --allow-unpushed; the default path still calls require_clean_pushed.
    """
    tracked_diff = subprocess.check_output(
        ["git", "diff", "HEAD", "--name-only"], cwd=ROOT, text=True
    ).strip()
    if tracked_diff:
        raise RuntimeError(
            "tracked files differ from HEAD; commit them so the "
            f"manifest commit matches the code that ran:\n{tracked_diff}"
        )
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    try:
        upstream = subprocess.check_output(
            ["git", "rev-parse", "@{u}"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except subprocess.CalledProcessError:
        upstream = ""
    return {
        "commit": head,
        "upstream_commit": upstream,
        "clean_status": "local commit, unpushed (--allow-unpushed)",
    }


def require_resume_preflight(
    manifest: dict[str, Any],
    out_dir: Path,
    allow_unpushed: bool = False,
) -> dict[str, str]:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    try:
        upstream = subprocess.check_output(
            ["git", "rev-parse", "@{u}"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except subprocess.CalledProcessError:
        upstream = ""
    if head != manifest.get("commit"):
        raise RuntimeError(
            "resume requires the original experiment commit"
        )
    if not allow_unpushed and head != upstream:
        raise RuntimeError(
            "resume requires the original pushed experiment commit"
        )
    if provenance() != manifest.get("provenance"):
        raise RuntimeError("resume provenance changed")
    changed: set[str] = set()
    for git_args in (
        ("diff", "--name-only", "HEAD"),
        ("ls-files", "--others", "--exclude-standard"),
    ):
        output = subprocess.check_output(
            ["git", *git_args], cwd=ROOT, text=True
        )
        changed.update(output.splitlines())
    outside = [
        path
        for path in sorted(changed)
        if path
        and not (ROOT / path).resolve().is_relative_to(out_dir.resolve())
    ]
    if outside:
        raise RuntimeError(
            "resume worktree has changes outside the factorial output:\n"
            + "\n".join(outside)
        )
    return {
        "commit": head,
        "upstream_commit": upstream,
        "clean_status": "resume artifacts only",
    }


@contextmanager
def batch_lock(out_dir: Path):
    digest = hashlib.sha256(str(out_dir.resolve()).encode()).hexdigest()[:20]
    lock_path = Path("/tmp") / f"thaw-factorial-{digest}.lock"
    handle = lock_path.open("a+")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(
                f"another runner holds the {BATCH_ID} batch lock"
            ) from exc
        yield
    finally:
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        handle.close()


def run_observation(
    out_dir: Path,
    spec: dict[str, Any],
    prior: list[dict[str, Any]],
    timeout_seconds: float,
) -> list[dict[str, Any]]:
    if any(record["status"] == "complete" for record in prior):
        return []
    new_records = []
    for attempt in range(len(prior), 2):
        record = run_attempt(
            out_dir, spec, attempt, timeout_seconds
        )
        new_records.append(record)
        if record["status"] == "complete":
            break
    return new_records


def execute(args: argparse.Namespace) -> int:
    out_dir = args.out_dir.resolve()
    if out_dir != CANONICAL_OUT_DIR:
        raise RuntimeError(
            f"factorial output must be {CANONICAL_OUT_DIR}, got {out_dir}"
        )
    if not 1 <= args.max_parallel <= MAX_PARALLEL_LIMIT:
        raise RuntimeError(
            f"--max-parallel must be between 1 and {MAX_PARALLEL_LIMIT}"
        )
    if args.run_timeout_seconds <= 0:
        raise RuntimeError("--run-timeout-seconds must be positive")
    factorial_configs.verify_matrix()
    if not SIMULATOR.is_file() or not os.access(SIMULATOR, os.X_OK):
        raise RuntimeError(
            f"thaw-sim binary not found or not executable: {SIMULATOR}"
        )

    with batch_lock(out_dir):
        manifest_path = out_dir / "manifest.json"
        summary_path = out_dir / "summary.jsonl"
        if args.resume:
            if not manifest_path.is_file():
                raise RuntimeError("--resume requires an existing manifest")
            manifest = load_json_file(manifest_path)
            require_resume_preflight(
                manifest, out_dir, allow_unpushed=args.allow_unpushed
            )
            if manifest.get("batch_id") != BATCH_ID:
                raise RuntimeError("foreign factorial manifest")
            if manifest.get("observation_inventory") != canonical_inventory():
                raise RuntimeError("factorial inventory changed")
            if (
                manifest.get("run_timeout_seconds")
                != args.run_timeout_seconds
            ):
                raise RuntimeError("resume timeout changed")
        else:
            if out_dir.exists() and any(out_dir.iterdir()):
                raise RuntimeError(
                    "factorial output is nonempty; pass --resume"
                )
            git = (
                require_clean_local()
                if args.allow_unpushed
                else require_clean_pushed()
            )
            manifest = make_manifest(
                git, provenance(), args.run_timeout_seconds
            )
            write_json(manifest_path, manifest)

        for child in ("logs", "actions", "attempts"):
            (out_dir / child).mkdir(parents=True, exist_ok=True)
        summary_records = load_jsonl(summary_path)
        specs = matrix()
        specs_by_key = {
            observation_key(spec): spec for spec in specs
        }
        records = recover_records(out_dir, summary_records)
        records = finalize_running_records(
            out_dir, records, specs_by_key
        )
        validate_records(out_dir, records, specs)
        known_summary = {attempt_key(row) for row in summary_records}
        append_summary_records(
            summary_path, known_summary, records
        )
        update_manifest_counts(manifest, records)
        write_json(manifest_path, manifest)

        grouped: dict[
            tuple[str, int], list[dict[str, Any]]
        ] = {}
        for record in records:
            grouped.setdefault(observation_key(record), []).append(record)
        pending = [
            spec
            for spec in specs
            if not any(
                row["status"] == "complete"
                for row in grouped.get(observation_key(spec), [])
            )
            and len(grouped.get(observation_key(spec), [])) < 2
        ]

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=args.max_parallel
        ) as pool:
            futures = {
                pool.submit(
                    run_observation,
                    out_dir,
                    spec,
                    grouped.get(observation_key(spec), []),
                    args.run_timeout_seconds,
                ): spec
                for spec in pending
            }
            for future in concurrent.futures.as_completed(futures):
                new_records = future.result()
                records.extend(new_records)
                append_summary_records(
                    summary_path, known_summary, new_records
                )
                update_manifest_counts(manifest, records)
                write_json(manifest_path, manifest)
                if new_records:
                    final = new_records[-1]
                    print(
                        f"{final['run_id']} attempts={len(new_records)} "
                        f"status={final['status']}",
                        flush=True,
                    )

        records.sort(key=attempt_key)
        validate_records(out_dir, records, specs)
        complete = complete_observations(records)
        if len(complete) != OBSERVATION_COUNT:
            manifest["status"] = "incomplete"
            manifest["ended_at"] = utc_now()
            update_manifest_counts(manifest, records)
            write_json(manifest_path, manifest)
            return 2

        analysis = compute_analysis(records, specs)
        analysis_path = out_dir / "analysis.json"
        write_json(analysis_path, analysis)
        manifest["status"] = "complete"
        manifest["analysis_path"] = str(analysis_path.resolve())
        manifest["analysis_sha256"] = sha256_file(analysis_path)
        manifest["ended_at"] = utc_now()
        update_manifest_counts(manifest, records)
        write_json(manifest_path, manifest)
        return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out-dir", type=Path, default=CANONICAL_OUT_DIR
    )
    parser.add_argument("--max-parallel", type=int, default=8)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument(
        "--allow-unpushed",
        action="store_true",
        help=(
            "Permit a locally-committed but unpushed HEAD (rescue reruns). "
            "Still requires a clean worktree; records the unpushed commit "
            "honestly in the manifest."
        ),
    )
    parser.add_argument(
        "--run-timeout-seconds",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    return execute(parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())

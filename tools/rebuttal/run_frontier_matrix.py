#!/usr/bin/env python3
"""Run the preregistered fresh n=10 frontier/control matrix."""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    from .common import (
        ROOT,
        find_thaw_sim,
        require_clean_pushed,
        sha256_file,
        write_json,
    )
except ImportError:
    from common import (
        ROOT,
        find_thaw_sim,
        require_clean_pushed,
        sha256_file,
        write_json,
    )

def _resolve_simulator() -> Path:
    """Locate thaw-sim via the shared helper (THAW_SIM_BINARY override,
    release build, else the debug build, then PATH; see common.find_thaw_sim)."""
    return find_thaw_sim()



# sys.executable verbatim: resolving it would dereference a venv symlink to
# the base interpreter and drop the venv's site-packages in children.
PYTHON = Path(sys.executable)
AGENT = (ROOT / "tools" / "baselines" / "llm_agent.py").resolve()
SIMULATOR = _resolve_simulator()
RUNNER = Path(__file__).resolve()
CHILD_SUPERVISOR = (
    ROOT / "tools" / "rebuttal" / "child_supervisor.py"
).resolve()
BATCH_ID = "frontier-n10-v1"
EPISODE = "route_phased"
TICK_RATE = 60
MAX_STEPS = 300
WALL_TIMEOUT = 3600
CONTEXT_LIMIT = 8192
AWS_PROFILE = "bedrock"
AWS_REGION = "us-east-2"
LM_STUDIO_BASE_URL = "http://localhost:1235/v1"
QWEN_MODEL = "qwen/qwen3.5-4b"
QWEN_API_MODEL = "qwen/qwen3.5-4b"
CANONICAL_OUT_DIR = (
    ROOT / "rebuttal" / "runs" / "frontier_n10_v1"
).resolve()
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)
VALID_OUTCOMES = {
    "win",
    "loss",
    "provider_error",
    "max_steps_reached",
    "wall_budget_exhausted",
    "infrastructure_error",
}
MODEL_RESPONSE_RESULTS = {
    "extra_tool_call",
    "no_tool_call",
    "invalid_json",
    "tool_error",
    "unknown_tool",
    "served_model_mismatch",
    "response_after_wall_budget",
}
IMPLEMENTATION_FILES = [
    RUNNER,
    CHILD_SUPERVISOR,
    (ROOT / "tools" / "rebuttal" / "common.py").resolve(),
    AGENT,
    (ROOT / "tools" / "baselines" / "llm_providers.py").resolve(),
    (ROOT / "tools" / "trace_schema.py").resolve(),
    (ROOT / "episodes" / "route_phased.toml").resolve(),
    (ROOT / "openreward" / "rulebook_route_phased.txt").resolve(),
    *sorted((ROOT / "openreward").glob("*.py")),
]
CONDITIONS = (
    {
        "condition_id": "terra_60hz_complete",
        "provider": "mantle",
        "model": "openai.gpt-5.6-terra",
        "api_model": "openai.gpt-5.6-terra",
        "synchronous": False,
        "prompt_variant": "default",
    },
    {
        "condition_id": "luna_60hz_complete",
        "provider": "mantle",
        "model": "openai.gpt-5.6-luna",
        "api_model": "openai.gpt-5.6-luna",
        "synchronous": False,
        "prompt_variant": "default",
    },
    {
        "condition_id": "qwen4b_60hz_complete",
        "provider": "lm-studio",
        "model": QWEN_MODEL,
        "api_model": QWEN_API_MODEL,
        "synchronous": False,
        "prompt_variant": "default",
    },
    {
        "condition_id": "terra_60hz_synchronous_complete",
        "provider": "mantle",
        "model": "openai.gpt-5.6-terra",
        "api_model": "openai.gpt-5.6-terra",
        "synchronous": True,
        "prompt_variant": "default",
    },
    {
        "condition_id": "terra_sop_60hz_complete",
        "provider": "mantle",
        "model": "openai.gpt-5.6-terra",
        "api_model": "openai.gpt-5.6-terra",
        "synchronous": False,
        "prompt_variant": "sop",
    },
    {
        "condition_id": "terra_sop_60hz_synchronous_complete",
        "provider": "mantle",
        "model": "openai.gpt-5.6-terra",
        "api_model": "openai.gpt-5.6-terra",
        "synchronous": True,
        "prompt_variant": "sop",
    },
)
_FIRST_TERMINATION_SIGNAL: int | None = None


class DuplicateResultKeyError(ValueError):
    pass


class RunnerSignal(BaseException):
    def __init__(self, signum: int):
        super().__init__(signum)
        self.signum = signum


def _unique_json_object(pairs):
    result = {}
    for field, value in pairs:
        if field in result:
            raise DuplicateResultKeyError(f"duplicate JSON key: {field}")
        result[field] = value
    return result


def _reject_json_constant(value: str):
    raise ValueError(f"non-finite JSON number: {value}")


def strict_json_loads(payload: str):
    return json.loads(
        payload,
        object_pairs_hook=_unique_json_object,
        parse_constant=_reject_json_constant,
    )


@contextmanager
def deferred_termination_signals():
    blocked = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
    previous = signal.pthread_sigmask(signal.SIG_BLOCK, blocked)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, previous)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def canonical_condition_ids() -> tuple[str, ...]:
    return tuple(spec["condition_id"] for spec in CONDITIONS)


def condition_template(condition_id: str) -> dict:
    for condition in CONDITIONS:
        if condition["condition_id"] == condition_id:
            return dict(condition)
    raise ValueError(f"unknown condition: {condition_id}")


def matrix() -> list[dict]:
    return [
        {
            **condition,
            "config": EPISODE,
            "tick_rate": TICK_RATE,
            "max_steps": MAX_STEPS,
            "wall_timeout": WALL_TIMEOUT,
            "context_limit": CONTEXT_LIMIT,
            "seed": seed,
        }
        for condition in CONDITIONS
        for seed in range(10)
    ]


def condition_specs(condition_id: str) -> list[dict]:
    return [
        spec for spec in matrix() if spec["condition_id"] == condition_id
    ]


def key(record: dict) -> tuple[str, int]:
    return record["condition_id"], record["seed"]


def implementation_provenance() -> dict[str, str]:
    return {
        str(path.relative_to(ROOT)): sha256_file(path)
        for path in IMPLEMENTATION_FILES
    }


def child_runtime_provenance() -> dict:
    script = """
import importlib.metadata
import json
import platform
import sys
packages = dict(sorted(
    (dist.metadata["Name"], dist.version)
    for dist in importlib.metadata.distributions()
    if dist.metadata.get("Name")
))
print(json.dumps({
    "python": sys.version,
    "python_executable": sys.executable,
    "platform": platform.platform(),
    "packages": packages,
}, sort_keys=True))
"""
    output = subprocess.check_output(
        [str(PYTHON), "-c", script],
        cwd=ROOT,
        text=True,
    )
    provenance = strict_json_loads(output)
    provenance.update(
        {
            "simulator_path": str(SIMULATOR),
            "simulator_sha256": sha256_file(SIMULATOR),
        }
    )
    return provenance


def output_paths(condition_dir: Path, spec: dict, attempt: int) -> dict[str, Path]:
    slug = f"{spec['condition_id']}_s{spec['seed']}_a{attempt}"
    condition_dir = condition_dir.resolve()
    return {
        "log": condition_dir / "logs" / f"{slug}.log",
        "trace": condition_dir / "traces" / f"{slug}.jsonl",
        "child_identity": condition_dir / "attempts" / f"{slug}.child.json",
    }


def attempt_record_path(
    condition_dir: Path, spec: dict, attempt: int
) -> Path:
    slug = f"{spec['condition_id']}_s{spec['seed']}_a{attempt}"
    return condition_dir.resolve() / "attempts" / f"{slug}.json"


def command(spec: dict, paths: dict[str, Path]) -> list[str]:
    cmd = [
        str(PYTHON),
        str(AGENT),
        "--provider",
        spec["provider"],
        "--model",
        spec["model"],
        "--api-model",
        spec["api_model"],
        "--config",
        spec["config"],
        "--tick-rate",
        str(spec["tick_rate"]),
        "--max-steps",
        str(spec["max_steps"]),
        "--wall-timeout",
        str(spec["wall_timeout"]),
        "--context-limit",
        str(spec["context_limit"]),
        "--seed",
        str(spec["seed"]),
        "--step-log",
        str(paths["trace"]),
        "--condition-id",
        spec["condition_id"],
        "--run-id",
        f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}",
        "--prompt-variant",
        spec["prompt_variant"],
    ]
    if spec["synchronous"]:
        cmd.append("--synchronous")
    if spec["provider"] == "mantle":
        cmd.extend(
            [
                "--aws-profile",
                AWS_PROFILE,
                "--aws-region",
                AWS_REGION,
                "--reasoning-effort",
                "low",
                "--max-output-tokens",
                "256",
                "--mantle-reset-interval",
                "8",
                "--request-timeout",
                "180",
                "--request-retries",
                "0",
            ]
        )
    else:
        cmd.extend(["--base-url", LM_STUDIO_BASE_URL])
    return cmd


def result_validation_error(result: object, spec: dict) -> str | None:
    if not isinstance(result, dict):
        return "RESULT_JSON is not an object"
    expected = {
        "agent": "llm",
        "provider": spec["provider"],
        "model": spec["model"],
        "api_model": spec["api_model"],
        "config": spec["config"],
        "seed": spec["seed"],
        "prompt_variant": spec["prompt_variant"],
        "synchronous": spec["synchronous"],
        "condition_id": spec["condition_id"],
        "run_id": (
            f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
        ),
        "context_limit": spec["context_limit"],
    }
    for field, value in expected.items():
        actual = result.get(field)
        if type(actual) is not type(value) or actual != value:
            return f"invalid RESULT_JSON {field}: {actual!r}"
    if type(result.get("steps")) is not int or result["steps"] < 0:
        return f"invalid RESULT_JSON steps: {result.get('steps')!r}"
    reward = result.get("total_reward")
    if (
        isinstance(reward, bool)
        or not isinstance(reward, (int, float))
        or not math.isfinite(reward)
    ):
        return f"invalid RESULT_JSON total_reward: {reward!r}"
    outcome = result.get("outcome")
    if type(outcome) is not str or outcome not in VALID_OUTCOMES:
        return f"invalid frontier outcome: {outcome!r}"
    provider_error = result.get("provider_error")
    if outcome == "provider_error":
        if type(provider_error) is not str or not provider_error.strip():
            return "provider_error outcome lacks provider_error detail"
    elif provider_error is not None:
        return "provider_error detail present for non-provider outcome"
    superseded = result.get("superseded_provider_error")
    if superseded is not None and (
        outcome not in {"win", "loss"}
        or type(superseded) is not str
        or not superseded.strip()
    ):
        return "invalid superseded_provider_error"
    infrastructure_error = result.get("infrastructure_error")
    if outcome == "infrastructure_error":
        if (
            type(infrastructure_error) is not str
            or not infrastructure_error.strip()
        ):
            return (
                "infrastructure_error outcome lacks infrastructure_error "
                "detail"
            )
    elif infrastructure_error is not None:
        return "infrastructure_error detail present for non-infrastructure outcome"
    if outcome in {"win", "loss"}:
        ticks = result.get("survival_ticks")
        if type(ticks) is not int or ticks < 0:
            return f"invalid RESULT_JSON survival_ticks: {ticks!r}"
    return None


def trace_validation_error(
    path: Path, result: dict | None, spec: dict
) -> str | None:
    if not path.is_file():
        return f"missing trace: {path}"
    rows = []
    try:
        with path.open() as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = strict_json_loads(line)
                if not isinstance(row, dict):
                    return f"trace line {line_number} is not an object"
                expected = {
                    "source": (
                        "mantle_llm"
                        if spec["provider"] == "mantle"
                        else "local_llm"
                    ),
                    "run_id": (
                        f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
                    ),
                    "model": spec["model"],
                    "api_model": spec["api_model"],
                    "config": spec["config"],
                    "seed": spec["seed"],
                    "condition_id": spec["condition_id"],
                    "prompt_variant": spec["prompt_variant"],
                    "synchronous": spec["synchronous"],
                }
                for field, value in expected.items():
                    actual = row.get(field)
                    if type(actual) is not type(value) or actual != value:
                        return (
                            f"trace line {line_number} invalid {field}: "
                            f"{actual!r}"
                        )
                expected_step = len(rows)
                if (
                    type(row.get("step")) is not int
                    or row["step"] != expected_step
                ):
                    return (
                        f"trace line {line_number} invalid step: "
                        f"{row.get('step')!r}, expected {expected_step}"
                    )
                for field in ("tick_before", "tick_after"):
                    value = row.get(field)
                    if type(value) is not int or value < 0:
                        return (
                            f"trace line {line_number} invalid {field}: "
                            f"{value!r}"
                        )
                if (
                    type(row.get("action_name")) is not str
                    or not row["action_name"]
                ):
                    return (
                        f"trace line {line_number} invalid action_name: "
                        f"{row.get('action_name')!r}"
                    )
                if type(row.get("action_valid")) is not bool:
                    return (
                        f"trace line {line_number} invalid action_valid: "
                        f"{row.get('action_valid')!r}"
                    )
                if type(row.get("dispatched")) is not bool:
                    return (
                        f"trace line {line_number} invalid dispatched: "
                        f"{row.get('dispatched')!r}"
                    )
                if type(row.get("model_response")) is not bool:
                    return (
                        f"trace line {line_number} invalid model_response: "
                        f"{row.get('model_response')!r}"
                    )
                expected_model_response = (
                    row["dispatched"]
                    or row.get("action_result") in MODEL_RESPONSE_RESULTS
                )
                if row["model_response"] is not expected_model_response:
                    return (
                        f"trace line {line_number} model_response does not "
                        "match event semantics"
                    )
                if type(row.get("agent_id")) is not int:
                    return (
                        f"trace line {line_number} invalid agent_id: "
                        f"{row.get('agent_id')!r}"
                    )
                if (
                    type(row.get("action_result")) is not str
                    or not row["action_result"]
                ):
                    return (
                        f"trace line {line_number} invalid action_result: "
                        f"{row.get('action_result')!r}"
                    )
                if type(row.get("terminal")) is not bool:
                    return (
                        f"trace line {line_number} invalid terminal: "
                        f"{row.get('terminal')!r}"
                    )
                for field in ("wall_clock_ms", "reward"):
                    value = row.get(field)
                    if (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                        or (field == "wall_clock_ms" and value < 0)
                    ):
                        return (
                            f"trace line {line_number} invalid {field}: "
                            f"{value!r}"
                        )
                if row.get("provider") != spec["provider"]:
                    return (
                        f"trace line {line_number} invalid provider: "
                        f"{row.get('provider')!r}"
                    )
                for field in (
                    "tool_args_json",
                    "provider_response_id",
                    "served_model",
                    "inference_wall_ms",
                    "tokens_prompt",
                    "tokens_completion",
                    "request_retries",
                    "tool_metadata",
                ):
                    if field not in row:
                        return (
                            f"trace line {line_number} missing {field}"
                        )
                for field in (
                    "tokens_prompt",
                    "tokens_completion",
                    "request_retries",
                ):
                    value = row[field]
                    if type(value) is not int or value < 0:
                        return (
                            f"trace line {line_number} invalid {field}: "
                            f"{value!r}"
                        )
                inference_ms = row["inference_wall_ms"]
                if (
                    inference_ms is not None
                    and (
                        isinstance(inference_ms, bool)
                        or not isinstance(inference_ms, (int, float))
                        or not math.isfinite(inference_ms)
                        or inference_ms < 0
                    )
                ):
                    return (
                        f"trace line {line_number} invalid "
                        f"inference_wall_ms: {inference_ms!r}"
                    )
                if row["model_response"]:
                    if (
                        type(row["provider_response_id"]) is not str
                        or not row["provider_response_id"]
                        or row["served_model"] != spec["api_model"]
                        or row["inference_wall_ms"] is None
                    ):
                        return (
                            f"trace line {line_number} incomplete "
                            "model-response metadata"
                        )
                if row["dispatched"]:
                    metadata = row["tool_metadata"]
                    if (
                        not row["model_response"]
                        or type(row["tool_args_json"]) is not str
                        or not row["tool_args_json"]
                        or not isinstance(metadata, dict)
                        or not {
                            "tick_before",
                            "tick_after",
                            "action_result",
                            "action_type",
                            "acting_agent_id",
                        }.issubset(row["tool_metadata"])
                        or not row["provider_response_id"]
                        or row["inference_wall_ms"] is None
                    ):
                        return (
                            f"trace line {line_number} incomplete dispatched "
                            "tool metadata"
                        )
                    expected_metadata = {
                        "tick_before": row["tick_before"],
                        "tick_after": row["tick_after"],
                        "action_result": row["action_result"],
                        "action_type": row["action_name"],
                        "acting_agent_id": row["agent_id"],
                    }
                    for field, value in expected_metadata.items():
                        actual = metadata.get(field)
                        if type(actual) is not type(value) or actual != value:
                            return (
                                f"trace line {line_number} invalid "
                                f"tool_metadata.{field}: {actual!r}"
                            )
                    try:
                        tool_args = strict_json_loads(row["tool_args_json"])
                    except (
                        json.JSONDecodeError,
                        DuplicateResultKeyError,
                        ValueError,
                    ) as exc:
                        return (
                            f"trace line {line_number} malformed tool args: "
                            f"{exc}"
                        )
                    if not isinstance(tool_args, dict):
                        return (
                            f"trace line {line_number} tool args are not "
                            "an object"
                        )
                rows.append(row)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        return f"malformed trace: {exc}"
    if result is None:
        return "trace has no validated RESULT_JSON"
    if not rows:
        return "validated RESULT_JSON has no explicit trace events"
    if len(rows) != result["steps"]:
        return (
            f"trace/result step mismatch: {len(rows)} != "
            f"{result['steps']}"
        )
    terminal_indices = [
        index for index, row in enumerate(rows) if row["terminal"]
    ]
    if result.get("outcome") in {"win", "loss"}:
        if terminal_indices != [len(rows) - 1]:
            return (
                "terminal outcome has inconsistent terminal trace rows: "
                f"{terminal_indices!r}"
            )
        if rows[-1]["tick_after"] != result["survival_ticks"]:
            return (
                "terminal trace tick differs from RESULT_JSON survival_ticks: "
                f"{rows[-1]['tick_after']} != {result['survival_ticks']}"
            )
        if rows[-1]["action_result"] != (
            f"terminal_{result['outcome']}"
        ):
            return (
                "terminal final-state outcome mismatch: "
                f"{rows[-1]['action_result']!r}"
            )
    elif terminal_indices:
        return (
            "non-terminal outcome contains terminal trace rows: "
            f"{terminal_indices!r}"
        )
    else:
        expected_final = {
            "provider_error": "provider_failure",
            "infrastructure_error": "infrastructure_error",
            "wall_budget_exhausted": "wall_budget_exhausted",
            "max_steps_reached": "action_budget_exhausted",
        }[result["outcome"]]
        if (
            rows[-1]["action_name"] != "final_state"
            or rows[-1]["action_result"] != expected_final
            or rows[-1]["dispatched"]
        ):
            return (
                "non-terminal outcome lacks matching final-state event: "
                f"{rows[-1].get('action_result')!r}"
            )
    return None


def normalized_outcome(result: dict | None) -> str:
    if not result:
        return "infrastructure_failure"
    return {
        "provider_error": "provider_failure",
        "max_steps_reached": "action_budget_exhausted",
        "wall_budget_exhausted": "wall_budget_exhausted",
    }.get(result.get("outcome"), str(result.get("outcome")))


def build_attempt_record(
    *,
    condition_dir: Path,
    spec: dict,
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
    started_at: str,
    started: float,
    output: str,
    returncode: int,
    timed_out: bool,
    interrupted_signal: int | None,
) -> dict:
    paths["log"].write_text(output)
    matches = RESULT_RE.findall(output)
    result = None
    parse_error = None
    if len(matches) != 1:
        parse_error = f"expected exactly one RESULT_JSON, found {len(matches)}"
    else:
        try:
            result = strict_json_loads(matches[0])
        except (
            json.JSONDecodeError,
            DuplicateResultKeyError,
            ValueError,
        ) as exc:
            parse_error = f"malformed RESULT_JSON: {exc}"
    validation_error = parse_error or result_validation_error(result, spec)
    trace_error = None
    if validation_error is None:
        trace_error = trace_validation_error(paths["trace"], result, spec)
    validation_error = validation_error or trace_error
    infrastructure = (
        timed_out
        or interrupted_signal is not None
        or returncode != 0
        or result is None
        or validation_error is not None
        or (
            isinstance(result, dict)
            and result.get("outcome") == "infrastructure_error"
        )
    )
    status = "infrastructure_failure" if infrastructure else "complete"
    artifact_sha256 = {
        name: sha256_file(path)
        for name, path in paths.items()
        if path.is_file()
    }
    return {
        "batch_id": BATCH_ID,
        "run_id": (
            f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
        ),
        **spec,
        "attempt": attempt,
        "started_at": started_at,
        "ended_at": utc_now(),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "command": cmd,
        "environment": {"THAW_SIM_BINARY": str(SIMULATOR)},
        "paths": {name: str(path.resolve()) for name, path in paths.items()},
        "artifact_sha256": artifact_sha256,
        "returncode": returncode,
        "timed_out": timed_out,
        "interrupted_signal": interrupted_signal,
        "result": result,
        "primary_outcome": (
            "infrastructure_failure"
            if infrastructure
            else normalized_outcome(result)
        ),
        "result_validation_error": validation_error,
        "status": status,
    }


def started_attempt_record(
    *,
    spec: dict,
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
    started_at: str,
) -> dict:
    return {
        "batch_id": BATCH_ID,
        "run_id": (
            f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
        ),
        **spec,
        "attempt": attempt,
        "started_at": started_at,
        "ended_at": None,
        "elapsed_seconds": None,
        "command": cmd,
        "environment": {"THAW_SIM_BINARY": str(SIMULATOR)},
        "paths": {name: str(path.resolve()) for name, path in paths.items()},
        "returncode": None,
        "timed_out": False,
        "interrupted_signal": None,
        "result": None,
        "primary_outcome": None,
        "result_validation_error": None,
        "status": "running",
    }


def persist_attempt_record(
    condition_dir: Path, spec: dict, attempt: int, record: dict
) -> dict:
    with deferred_termination_signals():
        path = attempt_record_path(condition_dir, spec, attempt)
        write_json(path, record)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    return record


def terminate_process_group(
    process: subprocess.Popen, grace_seconds: float = 10
) -> None:
    with deferred_termination_signals():
        pgid = process.pid
        members = process_group_members(pgid)
        if not members:
            return
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            return
        deadline = time.monotonic() + grace_seconds
        while process_group_members(pgid) and time.monotonic() < deadline:
            if process.poll() is None:
                try:
                    process.wait(timeout=0.05)
                except subprocess.TimeoutExpired:
                    pass
            time.sleep(0.05)
        if process_group_members(pgid):
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        if process.poll() is None:
            process.wait()
        deadline = time.monotonic() + grace_seconds
        while process_group_members(pgid) and time.monotonic() < deadline:
            time.sleep(0.05)
        if process_group_members(pgid):
            raise RuntimeError(
                f"process group {pgid} survived SIGKILL"
            )


def child_process_identity(process: subprocess.Popen) -> dict:
    stat = Path(f"/proc/{process.pid}/stat").read_text().split()
    return {
        "pid": process.pid,
        "pgid": os.getpgid(process.pid),
        "proc_start_ticks": int(stat[21]),
    }


def load_child_identity(path: Path, record: dict) -> dict:
    identity = strict_json_loads(path.read_text())
    if not isinstance(identity, dict):
        raise RuntimeError("child identity is not an object")
    for field in ("pid", "pgid", "proc_start_ticks"):
        if type(identity.get(field)) is not int:
            raise RuntimeError(f"invalid child identity {field}")
    if (
        identity.get("run_id") != record["run_id"]
        or identity.get("command") != record["command"]
    ):
        raise RuntimeError("child identity command/run ID mismatch")
    return identity


def wait_for_child_identity(
    path: Path, record: dict, process: subprocess.Popen, timeout: float = 10
) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if path.is_file():
            identity = load_child_identity(path, record)
            if identity["pid"] != process.pid:
                raise RuntimeError("child identity PID mismatch")
            return identity
        if process.poll() is not None:
            raise RuntimeError(
                "child supervisor exited before journaling identity"
            )
        time.sleep(0.01)
    raise RuntimeError("timed out waiting for child identity journal")


def process_group_members(pgid: int) -> list[int]:
    members = []
    for proc_dir in Path("/proc").iterdir():
        if not proc_dir.name.isdigit():
            continue
        pid = int(proc_dir.name)
        try:
            if os.getpgid(pid) == pgid:
                members.append(pid)
        except ProcessLookupError:
            continue
    return sorted(members)


def process_environment(pid: int) -> dict[bytes, bytes]:
    payload = Path(f"/proc/{pid}/environ").read_bytes()
    entries = {}
    for item in payload.split(b"\0"):
        if b"=" in item:
            key, value = item.split(b"=", 1)
            entries[key] = value
    return entries


def terminate_recovered_child(
    record: dict, grace_seconds: float = 10
) -> bool:
    identity = record.get("child_process")
    if not isinstance(identity, dict):
        identity_path = Path((record.get("paths") or {}).get(
            "child_identity", ""
        ))
        deadline = time.monotonic() + grace_seconds
        while (
            not identity_path.is_file()
            and time.monotonic() < deadline
        ):
            time.sleep(0.01)
        if not identity_path.is_file():
            return False
        identity = load_child_identity(identity_path, record)
    pid = identity.get("pid")
    pgid = identity.get("pgid")
    start_ticks = identity.get("proc_start_ticks")
    if not all(type(value) is int for value in (pid, pgid, start_ticks)):
        raise RuntimeError("invalid recovered child identity")
    members = process_group_members(pgid)
    if not members:
        return False
    stat_path = Path(f"/proc/{pid}/stat")
    try:
        stat = stat_path.read_text().split()
        current_start = int(stat[21])
        current_pgid = os.getpgid(pid)
        cmdline = Path(f"/proc/{pid}/cmdline").read_bytes()
    except (FileNotFoundError, ProcessLookupError):
        current_start = None
    if current_start is not None:
        if (
            current_start != start_ticks
            or current_pgid != pgid
            or str(record["run_id"]).encode() not in cmdline
            or (
                str(AGENT).encode() not in cmdline
                and str(CHILD_SUPERVISOR).encode() not in cmdline
            )
        ):
            raise RuntimeError("recovered child identity no longer matches")
    expected_run_id = str(record["run_id"]).encode()
    for member in members:
        try:
            environment = process_environment(member)
        except (FileNotFoundError, ProcessLookupError):
            continue
        if environment.get(b"THAW_FRONTIER_RUN_ID") != expected_run_id:
            raise RuntimeError(
                f"process-group member {member} has foreign run identity"
            )
    try:
        os.killpg(pgid, signal.SIGTERM)
    except ProcessLookupError:
        return False
    deadline = time.monotonic() + grace_seconds
    while process_group_members(pgid) and time.monotonic() < deadline:
        time.sleep(0.05)
    if process_group_members(pgid):
        try:
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    deadline = time.monotonic() + grace_seconds
    while process_group_members(pgid) and time.monotonic() < deadline:
        time.sleep(0.05)
    if process_group_members(pgid):
        raise RuntimeError(
            f"recovered process group {pgid} survived SIGKILL"
        )
    return True


def finalize_stopped_attempt(
    *,
    process,
    condition_dir: Path,
    spec: dict,
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
    started_at: str,
    started: float,
    timed_out: bool,
    interrupted_signal: int | None,
    prefix: str = "",
    child_identity: dict | None = None,
) -> dict:
    with deferred_termination_signals():
        child_identity = child_identity or child_process_identity(process)
        terminate_process_group(process)
        try:
            output, _ = process.communicate()
        except (AttributeError, ValueError):
            output = ""
        record = build_attempt_record(
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            output=prefix + (output or ""),
            returncode=process.returncode if process.returncode is not None else -1,
            timed_out=timed_out,
            interrupted_signal=interrupted_signal,
        )
        record["child_process"] = child_identity
        return persist_attempt_record(condition_dir, spec, attempt, record)


def run_attempt(condition_dir: Path, spec: dict, attempt: int) -> dict:
    paths = output_paths(condition_dir, spec, attempt)
    cmd = command(spec, paths)
    run_id = f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
    started_at = utc_now()
    started = time.monotonic()
    env = os.environ.copy()
    env["THAW_SIM_BINARY"] = str(SIMULATOR)
    env["THAW_FRONTIER_RUN_ID"] = run_id
    persist_attempt_record(
        condition_dir,
        spec,
        attempt,
        started_attempt_record(
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
        ),
    )
    if spec["provider"] == "lm-studio":
        try:
            provider_preflight = lm_studio_preflight()
        except (KeyboardInterrupt, RunnerSignal) as exc:
            interrupted = (
                signal.SIGINT
                if isinstance(exc, KeyboardInterrupt)
                else exc.signum
            )
            record = build_attempt_record(
                condition_dir=condition_dir,
                spec=spec,
                attempt=attempt,
                paths=paths,
                cmd=cmd,
                started_at=started_at,
                started=started,
                output="runner interrupted during provider preflight\n",
                returncode=-1,
                timed_out=False,
                interrupted_signal=interrupted,
            )
            return persist_attempt_record(
                condition_dir, spec, attempt, record
            )
        except Exception as exc:
            record = build_attempt_record(
                condition_dir=condition_dir,
                spec=spec,
                attempt=attempt,
                paths=paths,
                cmd=cmd,
                started_at=started_at,
                started=started,
                output=(
                    "runner provider preflight failed: "
                    f"{type(exc).__name__}: {exc}\n"
                ),
                returncode=-1,
                timed_out=False,
                interrupted_signal=None,
            )
            record["provider_preflight_error"] = (
                f"{type(exc).__name__}: {exc}"
            )
            return persist_attempt_record(
                condition_dir, spec, attempt, record
            )
        spec = {**spec, "provider_preflight": provider_preflight}
        persist_attempt_record(
            condition_dir,
            spec,
            attempt,
            started_attempt_record(
                spec=spec,
                attempt=attempt,
                paths=paths,
                cmd=cmd,
                started_at=started_at,
            ),
        )
    process = None
    child_identity = None
    barrier_read = None
    barrier_write = None
    try:
        with deferred_termination_signals():
            if paths["child_identity"].exists():
                raise RuntimeError(
                    f"stale child identity: {paths['child_identity']}"
                )
            barrier_read, barrier_write = os.pipe()
            supervisor_cmd = [
                str(PYTHON),
                str(CHILD_SUPERVISOR),
                "--identity-path",
                str(paths["child_identity"]),
                "--run-id",
                run_id,
                "--barrier-fd",
                str(barrier_read),
                "--",
                *cmd,
            ]
            process = subprocess.Popen(
                supervisor_cmd,
                cwd=ROOT,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                start_new_session=True,
                pass_fds=(barrier_read,),
            )
            os.close(barrier_read)
            barrier_read = None
            running = started_attempt_record(
                spec=spec,
                attempt=attempt,
                paths=paths,
                cmd=cmd,
                started_at=started_at,
            )
            child_identity = wait_for_child_identity(
                paths["child_identity"], running, process
            )
            running["child_process"] = child_identity
            persist_attempt_record(
                condition_dir, spec, attempt, running
            )
            os.write(barrier_write, b"1")
            os.close(barrier_write)
            barrier_write = None
    except (KeyboardInterrupt, RunnerSignal) as exc:
        interrupted = (
            signal.SIGINT if isinstance(exc, KeyboardInterrupt) else exc.signum
        )
        if process is None:
            raise
        return finalize_stopped_attempt(
            process=process,
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=interrupted,
            prefix="runner interrupted during child startup\n",
            child_identity=child_identity,
        )
    except Exception as exc:
        if barrier_write is not None:
            os.close(barrier_write)
            barrier_write = None
        if process is not None:
            terminate_process_group(process)
        record = build_attempt_record(
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            output=f"runner child startup failed: {type(exc).__name__}: {exc}\n",
            returncode=-1,
            timed_out=False,
            interrupted_signal=None,
        )
        return persist_attempt_record(condition_dir, spec, attempt, record)
    finally:
        if barrier_read is not None:
            os.close(barrier_read)
        if barrier_write is not None:
            os.close(barrier_write)
    try:
        output, _ = process.communicate(timeout=WALL_TIMEOUT + 100)
    except subprocess.TimeoutExpired:
        return finalize_stopped_attempt(
            process=process,
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=True,
            interrupted_signal=None,
            child_identity=child_identity,
        )
    except KeyboardInterrupt:
        return finalize_stopped_attempt(
            process=process,
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=signal.SIGINT,
            child_identity=child_identity,
        )
    except RunnerSignal as exc:
        return finalize_stopped_attempt(
            process=process,
            condition_dir=condition_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=exc.signum,
            child_identity=child_identity,
        )
    record = build_attempt_record(
        condition_dir=condition_dir,
        spec=spec,
        attempt=attempt,
        paths=paths,
        cmd=cmd,
        started_at=started_at,
        started=started,
        output=output,
        returncode=process.returncode if process.returncode is not None else -1,
        timed_out=False,
        interrupted_signal=None,
    )
    record["child_process"] = child_identity
    return persist_attempt_record(condition_dir, spec, attempt, record)


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        strict_json_loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]


def recover_attempt_records(
    condition_dir: Path, records: list[dict]
) -> list[dict]:
    recovered = list(records)
    seen = {}
    for row in recovered:
        record_key = (row["condition_id"], row["seed"], row["attempt"])
        if record_key in seen:
            raise RuntimeError(f"duplicate summary attempt: {record_key}")
        seen[record_key] = row
    attempts_dir = condition_dir.resolve() / "attempts"
    if attempts_dir.exists():
        for path in sorted(attempts_dir.glob("*.json")):
            record = strict_json_loads(path.read_text())
            record_key = (
                record["condition_id"],
                record["seed"],
                record["attempt"],
            )
            if record_key in seen:
                if record != seen[record_key]:
                    raise RuntimeError(
                        f"conflicting attempt journal: {record_key}"
                    )
            else:
                recovered.append(record)
                seen[record_key] = record
    return sorted(
        recovered,
        key=lambda row: (
            row.get("started_at", ""),
            row["condition_id"],
            row["seed"],
            row["attempt"],
        ),
    )


def validate_recovered_records(
    condition_dir: Path, records: list[dict], specs: list[dict]
) -> None:
    specs_by_key = {key(spec): spec for spec in specs}
    for record in records:
        record_key = key(record)
        spec = specs_by_key.get(record_key)
        if spec is None:
            raise RuntimeError(f"unexpected recovered run: {record_key}")
        for field, value in spec.items():
            if record.get(field) != value:
                raise RuntimeError(
                    f"recovered {record_key} changed {field}"
                )
        expected_run_id = (
            f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
        )
        if (
            record.get("batch_id") != BATCH_ID
            or record.get("run_id") != expected_run_id
        ):
            raise RuntimeError(f"recovered identity mismatch: {record_key}")
        attempt = record.get("attempt")
        if type(attempt) is not int or attempt not in (0, 1):
            raise RuntimeError(
                f"recovered invalid attempt number: {record_key}"
            )
        if record.get("status") not in {
            "complete",
            "infrastructure_failure",
        }:
            raise RuntimeError(
                f"recovered invalid status: {record.get('status')!r}"
            )
        if record.get("status") != "complete":
            continue
        expected_paths = output_paths(condition_dir, spec, attempt)
        actual_paths = record.get("paths") or {}
        for name, path in expected_paths.items():
            if actual_paths.get(name) != str(path.resolve()):
                raise RuntimeError(
                    f"recovered {record_key} changed {name} path"
                )
            expected_hash = (record.get("artifact_sha256") or {}).get(name)
            if expected_hash != sha256_file(path):
                raise RuntimeError(
                    f"recovered {record_key} changed {name} content"
                )
        result_error = result_validation_error(record.get("result"), spec)
        trace_error = trace_validation_error(
            expected_paths["trace"], record.get("result"), spec
        )
        if result_error or trace_error:
            raise RuntimeError(
                f"recovered {record_key} failed validation: "
                f"{result_error or trace_error}"
            )
        if record.get("primary_outcome") != normalized_outcome(
            record["result"]
        ):
            raise RuntimeError(
                f"recovered {record_key} outcome mismatch"
            )


def finalize_recovered_running(
    condition_dir: Path, records: list[dict]
) -> list[dict]:
    finalized = []
    for record in records:
        if record.get("status") != "running":
            finalized.append(record)
            continue
        child_reaped = terminate_recovered_child(record)
        repaired = {
            **record,
            "ended_at": utc_now(),
            "returncode": -1,
            "result": None,
            "primary_outcome": "infrastructure_failure",
            "result_validation_error": (
                "runner terminated before attempt finalization"
            ),
            "status": "infrastructure_failure",
            "recovered_child_reaped": child_reaped,
            "artifact_sha256": {
                name: sha256_file(Path(path))
                for name, path in (record.get("paths") or {}).items()
                if Path(path).is_file()
            },
        }
        spec = {
            field: repaired[field]
            for field in (
                "condition_id",
                "provider",
                "model",
                "api_model",
                "synchronous",
                "prompt_variant",
                "config",
                "tick_rate",
                "max_steps",
                "wall_timeout",
                "context_limit",
                "seed",
            )
        }
        persist_attempt_record(
            condition_dir, spec, repaired["attempt"], repaired
        )
        finalized.append(repaired)
    return finalized


def final_complete_records(records: list[dict]) -> dict[tuple[str, int], dict]:
    final = {}
    for record in records:
        if record.get("status") == "complete":
            final[key(record)] = record
    return final


def require_resume_preflight(manifest: dict, condition_dir: Path) -> dict:
    head = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
    ).strip()
    upstream = subprocess.check_output(
        ["git", "rev-parse", "@{u}"], cwd=ROOT, text=True
    ).strip()
    if head != upstream:
        raise RuntimeError(f"HEAD {head} is not pushed upstream ({upstream})")
    if head != manifest.get("commit"):
        raise RuntimeError(
            "resume must use the original experiment commit: "
            f"{head} != {manifest.get('commit')}"
        )
    current_runtime = child_runtime_provenance()
    for field in (
        "python",
        "python_executable",
        "platform",
        "packages",
        "simulator_path",
        "simulator_sha256",
    ):
        if current_runtime[field] != manifest.get(field):
            raise RuntimeError(f"resume runtime provenance changed for {field}")
    if implementation_provenance() != manifest.get("implementation"):
        raise RuntimeError("resume implementation provenance changed")
    if manifest.get("condition_id") == "qwen4b_60hz_complete":
        current_lm_studio = lm_studio_preflight()
        if current_lm_studio != manifest.get("lm_studio_preflight"):
            raise RuntimeError("resume LM Studio instance provenance changed")
    changed = set()
    for git_command in (
        ["git", "diff", "--name-only", "HEAD"],
        ["git", "ls-files", "--others", "--exclude-standard"],
    ):
        output = subprocess.check_output(git_command, cwd=ROOT, text=True)
        changed.update(line for line in output.splitlines() if line)
    outside = []
    condition_dir = condition_dir.resolve()
    for relative in sorted(changed):
        if not (ROOT / relative).resolve().is_relative_to(condition_dir):
            outside.append(relative)
    if outside:
        raise RuntimeError(
            "resume worktree has changes outside its artifact directory:\n"
            + "\n".join(outside)
        )
    return {
        "commit": head,
        "upstream_commit": upstream,
        "clean_status": "resume artifacts only",
    }


def compatible_prior_manifests(out_dir: Path, current: dict) -> None:
    root_manifest = out_dir.resolve() / "manifest.json"
    if root_manifest.exists():
        raise RuntimeError(
            f"unexpected root-level manifest could mix evidence: {root_manifest}"
        )
    if out_dir.exists():
        for child in sorted(path for path in out_dir.iterdir() if path.is_dir()):
            if any(child.iterdir()) and not (child / "manifest.json").exists():
                raise RuntimeError(
                    f"stale unmanifested condition directory: {child}"
                )
    for path in sorted(out_dir.resolve().glob("*/manifest.json")):
        prior = strict_json_loads(path.read_text())
        if prior.get("batch_id") != BATCH_ID:
            raise RuntimeError(f"foreign batch manifest: {path}")
        for field in (
            "python",
            "python_executable",
            "platform",
            "packages",
            "simulator_path",
            "simulator_sha256",
            "implementation",
            "canonical_matrix",
        ):
            if prior.get(field) != current.get(field):
                raise RuntimeError(
                    f"batch provenance changed for {field}: {path}"
                )


def lm_studio_preflight() -> dict:
    url = LM_STUDIO_BASE_URL.removesuffix("/v1") + "/api/v1/models"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            payload = strict_json_loads(response.read().decode("utf-8"))
    except (
        urllib.error.URLError,
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        ValueError,
    ) as exc:
        raise RuntimeError(f"LM Studio preflight failed: {exc}") from exc
    requested = re.sub(r"[^a-z0-9]", "", QWEN_MODEL.lower())
    matches = []
    for model in payload.get("models", []):
        key = str(model.get("key") or "")
        normalized = re.sub(r"[^a-z0-9]", "", key.lower())
        if normalized != requested:
            continue
        for instance in model.get("loaded_instances", []):
            context = int(
                ((instance.get("config") or {}).get("context_length")) or 0
            )
            if context >= CONTEXT_LIMIT:
                matches.append(
                    {
                        "key": key,
                        "instance_id": instance.get("id"),
                        "context_length": context,
                    }
                )
    if (
        len(matches) != 1
        or matches[0]["key"] != QWEN_MODEL
        or matches[0]["instance_id"] != QWEN_API_MODEL
    ):
        raise RuntimeError(
            f"LM Studio requires exactly one pinned {QWEN_MODEL} instance "
            f"with id={QWEN_API_MODEL!r} and context >= {CONTEXT_LIMIT}; "
            f"matches={matches!r}"
        )
    return {"url": url, "loaded_instance": matches[0]}


def canonical_matrix_manifest() -> list[dict]:
    return [
        {
            "run_id": (
                f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
            ),
            **spec,
        }
        for spec in matrix()
    ]


def make_manifest(git: dict, args, specs: list[dict], records: list[dict]) -> dict:
    manifest = {
        **git,
        **child_runtime_provenance(),
        "implementation": implementation_provenance(),
        "batch_id": BATCH_ID,
        "condition_id": args.condition,
        "episode": EPISODE,
        "aws_profile": AWS_PROFILE,
        "aws_region": AWS_REGION,
        "lm_studio_base_url": LM_STUDIO_BASE_URL,
        "runner_command": list(sys.argv),
        "canonical_matrix": canonical_matrix_manifest(),
        "specs": [
            {
                "run_id": (
                    f"{BATCH_ID}/{spec['condition_id']}/seed-{spec['seed']}"
                ),
                **spec,
            }
            for spec in specs
        ],
        "attempt_history": records,
        "started_at": utc_now(),
    }
    if specs[0]["provider"] == "lm-studio":
        manifest["lm_studio_preflight"] = lm_studio_preflight()
    return manifest


def append_record(
    summary, manifest: dict, manifest_path: Path, records: list[dict], record
) -> None:
    with deferred_termination_signals():
        records.append(record)
        summary.write(json.dumps(record, sort_keys=True) + "\n")
        summary.flush()
        os.fsync(summary.fileno())
        manifest["attempt_history"] = records
        manifest["updated_at"] = utc_now()
        write_json(manifest_path, manifest)


@contextmanager
def condition_execution_lock(out_dir: Path, condition_id: str):
    identity = str(out_dir.resolve()).encode()
    digest = hashlib.sha256(identity).hexdigest()[:20]
    lock_path = Path("/tmp") / f"thaw-frontier-{digest}.lock"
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
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def require_canonical_out_dir(out_dir: Path) -> Path:
    resolved = out_dir.resolve()
    if resolved != CANONICAL_OUT_DIR:
        raise RuntimeError(
            f"frontier output must be the canonical fresh root "
            f"{CANONICAL_OUT_DIR}, got {resolved}"
        )
    return resolved


def execute_condition(args) -> int:
    require_canonical_out_dir(args.out_dir)
    with condition_execution_lock(args.out_dir, args.condition):
        return _execute_condition_locked(args)


def _execute_condition_locked(args) -> int:
    out_dir = args.out_dir.resolve()
    condition_dir = out_dir / args.condition
    manifest_path = condition_dir / "manifest.json"
    existing_manifest = (
        strict_json_loads(manifest_path.read_text())
        if manifest_path.exists()
        else None
    )
    if args.resume:
        if existing_manifest is None:
            raise RuntimeError("--resume requires an existing manifest")
        git = require_resume_preflight(existing_manifest, condition_dir)
    else:
        if existing_manifest is not None:
            raise RuntimeError(
                f"{manifest_path} already exists; pass --resume"
            )
        if condition_dir.exists() and any(condition_dir.iterdir()):
            raise RuntimeError(
                "refusing nonempty condition directory without a manifest: "
                f"{condition_dir}"
            )
        git = require_clean_pushed()
    if not SIMULATOR.is_file() or not os.access(SIMULATOR, os.X_OK):
        raise RuntimeError(
            f"thaw-sim binary not found or not executable: {SIMULATOR}"
        )
    specs = condition_specs(args.condition)
    new_manifest = None
    if existing_manifest is None:
        new_manifest = make_manifest(git, args, specs, [])
        compatible_prior_manifests(out_dir, new_manifest)
        write_json(manifest_path, new_manifest)
    for child in ("logs", "traces", "attempts"):
        (condition_dir / child).mkdir(parents=True, exist_ok=True)
    summary_path = condition_dir / "summary.jsonl"
    summary_records = load_jsonl(summary_path) if args.resume else []
    records = recover_attempt_records(condition_dir, summary_records)
    if args.resume:
        records = finalize_recovered_running(condition_dir, records)
        with deferred_termination_signals():
            repair_path = summary_path.with_suffix(".repair.jsonl")
            with repair_path.open("w") as repair:
                repair.write("".join(
                    json.dumps(row, sort_keys=True) + "\n"
                    for row in records
                ))
                repair.flush()
                os.fsync(repair.fileno())
            repair_path.replace(summary_path)
        summary_records = list(records)
    validate_recovered_records(condition_dir, records, specs)
    completed = set(final_complete_records(records))
    pending = [spec for spec in specs if key(spec) not in completed]
    if existing_manifest is None:
        manifest = new_manifest
        assert manifest is not None
    else:
        expected = make_manifest(git, args, specs, records)
        if existing_manifest.get("specs") != expected["specs"]:
            raise RuntimeError("resume condition specification changed")
        manifest = dict(existing_manifest)
        manifest["attempt_history"] = records
        manifest.setdefault("resume_commands", []).append(list(sys.argv))
        manifest["updated_at"] = utc_now()
    write_json(manifest_path, manifest)

    with summary_path.open("a") as summary:
        summarized = {
            (row["condition_id"], row["seed"], row["attempt"])
            for row in summary_records
        }
        with deferred_termination_signals():
            for row in records:
                record_key = (
                    row["condition_id"],
                    row["seed"],
                    row["attempt"],
                )
                if record_key not in summarized:
                    summary.write(json.dumps(row, sort_keys=True) + "\n")
                    summarized.add(record_key)
            summary.flush()
            os.fsync(summary.fileno())
        for spec in pending:
            prior_attempts = [row for row in records if key(row) == key(spec)]
            final = None
            for attempt in range(len(prior_attempts), 2):
                record = run_attempt(condition_dir, spec, attempt)
                append_record(
                    summary, manifest, manifest_path, records, record
                )
                final = record
                print(
                    f"{spec['condition_id']} seed={spec['seed']} "
                    f"attempt={attempt} status={record['status']} "
                    f"outcome={record['primary_outcome']}",
                    flush=True,
                )
                if record["interrupted_signal"] is not None:
                    manifest["status"] = "incomplete"
                    manifest["ended_at"] = utc_now()
                    write_json(manifest_path, manifest)
                    return 128 + int(record["interrupted_signal"])
                if record["status"] != "infrastructure_failure":
                    break
            if final is None or final["status"] == "infrastructure_failure":
                manifest["status"] = "incomplete"
                manifest["ended_at"] = utc_now()
                write_json(manifest_path, manifest)
                return 2

    complete = final_complete_records(records)
    expected_keys = {(spec["condition_id"], spec["seed"]) for spec in specs}
    if set(complete) != expected_keys:
        manifest["status"] = "incomplete"
        manifest["ended_at"] = utc_now()
        write_json(manifest_path, manifest)
        return 2
    manifest["status"] = "complete"
    manifest["primary_outcomes"] = {
        str(seed): complete[(args.condition, seed)]["primary_outcome"]
        for seed in range(10)
    }
    manifest["ended_at"] = utc_now()
    write_json(manifest_path, manifest)
    return 0


def _raise_runner_signal(signum, _frame) -> None:
    global _FIRST_TERMINATION_SIGNAL
    if _FIRST_TERMINATION_SIGNAL is None:
        _FIRST_TERMINATION_SIGNAL = signum
        raise RunnerSignal(signum)


def main() -> int:
    global _FIRST_TERMINATION_SIGNAL
    _FIRST_TERMINATION_SIGNAL = None
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--condition", required=True, choices=canonical_condition_ids()
    )
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    previous_handlers = {}
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        previous_handlers[signum] = signal.signal(signum, _raise_runner_signal)
    try:
        return execute_condition(args)
    finally:
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    raise SystemExit(main())

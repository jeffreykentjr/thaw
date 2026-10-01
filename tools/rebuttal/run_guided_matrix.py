#!/usr/bin/env python3
"""Run preregistered planner-guided Terra experiments."""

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
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    from .common import (
        ROOT,
        find_thaw_sim,
        require_clean_pushed,
        runtime_provenance,
        sha256_file,
        write_json,
    )
except ImportError:
    from common import (
        ROOT,
        find_thaw_sim,
        require_clean_pushed,
        runtime_provenance,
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
AGENT = (ROOT / "tools" / "baselines" / "dp_replay_agent.py").resolve()
SCHEDULE = (
    ROOT
    / "rebuttal/runs/scripted_30seed/schedule_route_phased_exhaustive.json"
).resolve()
SIMULATOR = _resolve_simulator()
SCHEDULE_SHA256 = (
    "31087804ef10f67782c75ada7b1a4701578baa714b583176cdb9ba972423a2d9"
)
RESULT_RE = re.compile(r"^RESULT_JSON:\s*(\{.*\})\s*$", re.MULTILINE)
BATCH_ID = "guided-v1"
MODEL = "openai.gpt-5.6-terra"
PROVIDER = "bedrock-mantle"
AWS_PROFILE = "bedrock"
AWS_REGION = "us-east-2"
EPISODE = "route_phased"
INITIAL_RATES = (16, 24, 32, 40)
HIGH_EXTENSION_RATES = (48, 60)
LOW_EXTENSION_RATES = (12, 8)
# Preregistered confirmation rates (#192). Fixed here, before any
# confirmation data exists, instead of being derived at run time from the
# n=1 seed-0 pilot outcomes (the old design's multiplicity problem). The
# exploratory seed-0 pilot/extension phases remain selection-only
# machinery; seed 0 never enters any estimand denominator, and numbers
# from the superseded guided_v1 design are never reused.
CONFIRMATION_RATES = (32, 40)
VALID_OUTCOMES = {
    "win",
    "loss",
    "provider_failure",
    "planner_adherence_failure",
    "plan_divergence",
    "action_budget_exhausted",
    "wall_budget_exhausted",
    "infrastructure_failure",
}
_FIRST_TERMINATION_SIGNAL: int | None = None


class DuplicateResultKeyError(ValueError):
    pass


def _unique_result_object(pairs):
    result = {}
    for field, value in pairs:
        if field in result:
            raise DuplicateResultKeyError(
                f"duplicate RESULT_JSON key: {field}"
            )
        result[field] = value
    return result


def _reject_result_constant(value: str):
    raise ValueError(f"non-finite RESULT_JSON number: {value}")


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


def condition_id(rate: int, synchronous: bool) -> str:
    # Rate-parameterized for BOTH arms (#192): the paused arm runs the
    # same rate grid as the continuous arm, so its condition ids carry
    # the rate too.
    if synchronous:
        return f"terra_dp_guided_{rate}hz_paused"
    return f"terra_dp_guided_{rate}hz_continuous"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]


def final_complete_records(records: list[dict]) -> dict[tuple[str, int], dict]:
    final = {}
    for record in records:
        if record.get("status") == "complete":
            final[key(record)] = record
    return final


def phase_records(out_dir: Path, phase: str) -> list[dict]:
    return load_jsonl(out_dir.resolve() / phase / "summary.jsonl")


def phase_manifest(out_dir: Path, phase: str) -> dict | None:
    path = out_dir.resolve() / phase / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else None


def require_completed_phase(out_dir: Path, phase: str) -> dict:
    manifest = phase_manifest(out_dir, phase)
    if manifest is None or manifest.get("status") != "complete":
        raise RuntimeError(f"{phase} phase is not complete")
    return manifest


def outcome(record: dict) -> str:
    return str((record.get("result") or {}).get("outcome") or "unknown")


def result_validation_error(result: object, spec) -> str | None:
    rate, seed, synchronous = spec
    del rate
    if not isinstance(result, dict):
        return "RESULT_JSON is not an object"
    if type(result.get("agent")) is not str or result["agent"] != "dp_replay":
        return f"invalid RESULT_JSON agent: {result.get('agent')!r}"
    if type(result.get("config")) is not str or result["config"] != EPISODE:
        return f"invalid RESULT_JSON config: {result.get('config')!r}"
    if type(result.get("seed")) is not int or result["seed"] != seed:
        return f"invalid RESULT_JSON seed: {result.get('seed')!r}"
    if (
        type(result.get("synchronous")) is not bool
        or result["synchronous"] is not synchronous
    ):
        return (
            "invalid RESULT_JSON synchronous flag: "
            f"{result.get('synchronous')!r}"
        )
    if (
        type(result.get("guided_mantle")) is not bool
        or result["guided_mantle"] is not True
    ):
        return (
            "invalid RESULT_JSON guided_mantle flag: "
            f"{result.get('guided_mantle')!r}"
        )
    if result.get("outcome") not in VALID_OUTCOMES:
        return f"invalid guided outcome: {result.get('outcome')!r}"
    if type(result.get("steps")) is not int or result["steps"] < 0:
        return f"invalid guided steps: {result.get('steps')!r}"
    for field in (
        "skipped_unresolved",
        "move_mismatches",
        "rate_limit_skips",
        "overrun_rounds",
        "max_round_overrun_ticks",
    ):
        if type(result.get(field)) is not int or result[field] < 0:
            return f"invalid guided {field}: {result.get(field)!r}"
    for field in ("total_reward", "dp_min", "action_interval_jitter_cv"):
        value = result.get(field)
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            return f"invalid guided {field}: {value!r}"
    if result["action_interval_jitter_cv"] != 0:
        return (
            "guided action_interval_jitter_cv must be zero: "
            f"{result['action_interval_jitter_cv']!r}"
        )
    if result.get("action_interval_ticks") is not None:
        return (
            "guided action_interval_ticks must be null: "
            f"{result.get('action_interval_ticks')!r}"
        )
    if result.get("reward_attribution") != "dispatch_time_v1":
        return (
            "invalid guided reward_attribution: "
            f"{result.get('reward_attribution')!r}"
        )
    return None


def rate_outcomes(out_dir: Path) -> dict[int, str]:
    rows = phase_records(out_dir, "pilot") + phase_records(out_dir, "extension")
    complete = final_complete_records(rows)
    result = {}
    for record in complete.values():
        if record.get("synchronous") or record.get("seed") != 0:
            continue
        result[int(record["tick_rate"])] = outcome(record)
    return result


def selected_transition(outcomes: dict[int, str]) -> tuple[int, int] | None:
    rates = sorted(outcomes)
    eligible = [
        (lower, upper)
        for lower, upper in zip(rates, rates[1:])
        if outcomes[lower] == "win" and outcomes[upper] != "win"
    ]
    return max(eligible, default=None, key=lambda pair: pair[0])


def extension_direction(initial: dict[int, str]) -> str | None:
    if set(initial) != set(INITIAL_RATES):
        raise RuntimeError("pilot does not contain all preregistered rates")
    if selected_transition(initial) is not None:
        return None
    wins = [value == "win" for value in initial.values()]
    if all(wins):
        return "high"
    if not any(wins):
        return "low"
    return None


def extension_plan(out_dir: Path) -> list[tuple[int, int, bool]]:
    require_completed_phase(out_dir, "pilot")
    current = rate_outcomes(out_dir)
    initial = {rate: current[rate] for rate in INITIAL_RATES if rate in current}
    direction = extension_direction(initial)
    if direction == "high":
        return [(rate, 0, False) for rate in HIGH_EXTENSION_RATES]
    if direction == "low":
        return [(rate, 0, False) for rate in LOW_EXTENSION_RATES]
    return []


def next_extension_specs(out_dir: Path) -> list[tuple[int, int, bool]]:
    current = rate_outcomes(out_dir)
    candidates = [rate for rate, _, _ in extension_plan(out_dir)]
    pending = []
    for rate in candidates:
        if selected_transition(current) is not None:
            break
        if rate not in current:
            pending.append((rate, 0, False))
            # Re-evaluate after this run before scheduling a later extension.
            break
    return pending


def validate_phase_preconditions(args, out_dir: Path) -> None:
    if args.phase == "smoke":
        return
    if args.phase == "confirmation" and args.rates:
        raise ValueError(
            "confirmation rates are preregistered constants; "
            "do not pass --rates"
        )
    if args.phase in {"pilot", "paused", "confirmation"}:
        smoke = require_completed_phase(out_dir, "smoke")
        smoke_records = final_complete_records(
            phase_records(out_dir, "smoke")
        )
        if (
            smoke.get("gate_result") != "win"
            or not smoke_records
            or any(outcome(row) != "win" for row in smoke_records.values())
        ):
            raise RuntimeError("paused seed-0 smoke did not win")
        return
    if args.phase == "extension":
        require_completed_phase(out_dir, "pilot")
        if not extension_plan(out_dir):
            raise RuntimeError("no cadence extension is prescribed")
        if not args.resume and not next_extension_specs(out_dir):
            raise RuntimeError("no cadence extension is currently required")
        return
    raise ValueError(args.phase)


def phase_specs(args, out_dir: Path | None = None) -> list[tuple[int, int, bool]]:
    if args.phase == "smoke":
        return [(60, 0, True)]
    if args.phase == "pilot":
        return [(rate, 0, False) for rate in INITIAL_RATES]
    if args.phase == "extension":
        if out_dir is None:
            if not args.rates:
                raise ValueError("extension requires protocol state or --rates")
            return [(rate, 0, False) for rate in args.rates]
        return extension_plan(out_dir)
    if args.phase == "confirmation":
        # Preregistered constants (#192); never derived from run outcomes.
        # Seeds 1..10 are the held-out estimand seeds; seed 0 is
        # selection-only and never appears here.
        return [
            (rate, seed, False)
            for rate in CONFIRMATION_RATES
            for seed in range(1, 11)
        ]
    if args.phase == "paused":
        # Matched to the continuous confirmation arm (#192): the SAME
        # preregistered CONFIRMATION_RATES grid and the SAME held-out
        # seeds, so every paused cell has a matched continuous cell and
        # the paused-vs-continuous contrast is not confounded by rate or
        # seed set. Seed 0 remains the selection-only smoke gate.
        return [
            (rate, seed, True)
            for rate in CONFIRMATION_RATES
            for seed in range(1, 11)
        ]
    raise ValueError(args.phase)


def command(spec, paths: dict[str, Path]) -> list[str]:
    rate, seed, synchronous = spec
    # Mode invariant copied from run_frontier_band.band_command
    # (:218-219): the only supported clocks are continuous
    # realtime-async and paused synchronous; a paused-realtime or
    # continuous-non-realtime hybrid is a spec bug.
    realtime = not synchronous
    assert (synchronous, realtime) in {(False, True), (True, False)}, (
        f"unsupported mode (synchronous={synchronous}, realtime={realtime})"
    )
    cmd = [
        str(PYTHON),
        str(AGENT),
        "--guided-mantle",
        "--config",
        EPISODE,
        "--schedule",
        str(SCHEDULE),
        "--tick-rate",
        str(rate),
        "--max-steps",
        "40000",
        "--wall-timeout",
        "3600",
        "--seed",
        str(seed),
        "--aws-profile",
        AWS_PROFILE,
        "--aws-region",
        AWS_REGION,
        "--action-log",
        str(paths["actions"]),
        "--jsonl-log",
        str(paths["trace"]),
        "--guidance-log",
        str(paths["guidance"]),
    ]
    if synchronous:
        cmd.append("--synchronous")
    if not realtime:
        cmd.append("--no-realtime")
    return cmd


def output_paths(out_dir: Path, spec, attempt: int) -> dict[str, Path]:
    out_dir = out_dir.resolve()
    rate, seed, synchronous = spec
    slug = f"{condition_id(rate, synchronous)}_s{seed}_a{attempt}"
    return {
        "log": out_dir / "logs" / f"{slug}.log",
        "actions": out_dir / "actions" / f"{slug}.jsonl",
        "trace": out_dir / "traces" / f"{slug}.jsonl",
        "guidance": out_dir / "guidance" / f"{slug}.jsonl",
    }


def attempt_record_path(out_dir: Path, spec, attempt: int) -> Path:
    rate, seed, synchronous = spec
    slug = f"{condition_id(rate, synchronous)}_s{seed}_a{attempt}"
    return out_dir.resolve() / "attempts" / f"{slug}.json"


def persist_attempt_record(out_dir: Path, spec, attempt: int, record: dict) -> dict:
    with deferred_termination_signals():
        write_json(attempt_record_path(out_dir, spec, attempt), record)
    return record


def recover_attempt_records(out_dir: Path, records: list[dict]) -> list[dict]:
    recovered = list(records)
    seen = {
        (record["condition_id"], record["seed"], record["attempt"])
        for record in recovered
    }
    attempts_dir = out_dir.resolve() / "attempts"
    if not attempts_dir.exists():
        return recovered
    for path in sorted(attempts_dir.glob("*.json")):
        record = json.loads(path.read_text())
        record_key = (
            record["condition_id"],
            record["seed"],
            record["attempt"],
        )
        if record_key not in seen:
            recovered.append(record)
            seen.add(record_key)
    return sorted(
        recovered,
        key=lambda record: (
            record.get("started_at", ""),
            record["condition_id"],
            record["seed"],
            record["attempt"],
        ),
    )


def require_resume_preflight(manifest: dict, phase_dir: Path) -> dict[str, str]:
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
    current_runtime = runtime_provenance(SIMULATOR)
    for field in (
        "python",
        "platform",
        "packages",
        "simulator_path",
        "simulator_sha256",
    ):
        if current_runtime[field] != manifest.get(field):
            raise RuntimeError(
                f"resume runtime provenance changed for {field}"
            )
    changed = set()
    for command in (
        ["git", "diff", "--name-only", "HEAD"],
        ["git", "ls-files", "--others", "--exclude-standard"],
    ):
        output = subprocess.check_output(command, cwd=ROOT, text=True)
        changed.update(line for line in output.splitlines() if line)
    phase_dir = phase_dir.resolve()
    outside = []
    for relative in sorted(changed):
        candidate = (ROOT / relative).resolve()
        if not candidate.is_relative_to(phase_dir):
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


def terminate_process_group(process: subprocess.Popen) -> None:
    with deferred_termination_signals():
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=10)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                if process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()


def finalize_stopped_attempt(
    *,
    process,
    out_dir: Path,
    spec,
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
    started_at: str,
    started: float,
    timed_out: bool,
    interrupted_signal: int | None,
    prefix: str = "",
) -> dict:
    """Terminate, drain, and journal an attempt without signal interruption."""
    with deferred_termination_signals():
        terminate_process_group(process)
        try:
            output, _ = process.communicate()
        except (AttributeError, ValueError):
            output = ""
        record = build_attempt_record(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            output=prefix + (output or ""),
            returncode=(
                process.returncode
                if process.returncode is not None
                else -1
            ),
            timed_out=timed_out,
            interrupted_signal=interrupted_signal,
        )
        return persist_attempt_record(out_dir, spec, attempt, record)


def build_attempt_record(
    *,
    out_dir: Path,
    spec,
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
    if len(matches) > 1:
        parse_error = f"expected exactly one RESULT_JSON, found {len(matches)}"
    elif matches:
        try:
            result = json.loads(
                matches[0],
                object_pairs_hook=_unique_result_object,
                parse_constant=_reject_result_constant,
            )
        except (json.JSONDecodeError, DuplicateResultKeyError, ValueError) as exc:
            parse_error = f"malformed RESULT_JSON: {exc}"
    result_error = parse_error or result_validation_error(result, spec)
    # plan_divergence is the dp_replay hard gate (#197): the agent exits
    # non-zero on purpose while emitting a valid RESULT_JSON. That is a
    # complete (non-win) observation, not an infrastructure failure to
    # retry.
    divergence = (
        result is not None
        and result_error is None
        and result.get("outcome") == "plan_divergence"
    )
    infrastructure = (
        timed_out
        or interrupted_signal is not None
        or (returncode != 0 and not divergence)
        or result is None
        or result_error is not None
        or result.get("outcome") == "infrastructure_failure"
    )
    rate, seed, synchronous = spec
    return {
        "batch_id": BATCH_ID,
        "run_id": (
            f"{BATCH_ID}/{condition_id(rate, synchronous)}/seed-{seed}"
        ),
        "phase": out_dir.name,
        "condition_id": condition_id(rate, synchronous),
        "episode": EPISODE,
        "provider": PROVIDER,
        "model": MODEL,
        "tick_rate": rate,
        "seed": seed,
        "synchronous": synchronous,
        "attempt": attempt,
        "started_at": started_at,
        "ended_at": utc_now(),
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "command": cmd,
        "environment": {"THAW_SIM_BINARY": str(SIMULATOR)},
        "paths": {key: str(value.resolve()) for key, value in paths.items()},
        "returncode": returncode,
        "timed_out": timed_out,
        "interrupted_signal": interrupted_signal,
        "result": result,
        "result_validation_error": result_error,
        "status": "infrastructure_failure" if infrastructure else "complete",
    }


def started_attempt_record(
    *,
    out_dir: Path,
    spec,
    attempt: int,
    paths: dict[str, Path],
    cmd: list[str],
    started_at: str,
) -> dict:
    rate, seed, synchronous = spec
    return {
        "batch_id": BATCH_ID,
        "run_id": (
            f"{BATCH_ID}/{condition_id(rate, synchronous)}/seed-{seed}"
        ),
        "phase": out_dir.name,
        "condition_id": condition_id(rate, synchronous),
        "episode": EPISODE,
        "provider": PROVIDER,
        "model": MODEL,
        "tick_rate": rate,
        "seed": seed,
        "synchronous": synchronous,
        "attempt": attempt,
        "started_at": started_at,
        "ended_at": None,
        "elapsed_seconds": None,
        "command": cmd,
        "environment": {"THAW_SIM_BINARY": str(SIMULATOR)},
        "paths": {key: str(value.resolve()) for key, value in paths.items()},
        "returncode": None,
        "timed_out": False,
        "interrupted_signal": None,
        "result": None,
        "result_validation_error": None,
        "status": "running",
    }


def run_attempt(out_dir: Path, spec, attempt: int) -> dict:
    paths = output_paths(out_dir, spec, attempt)
    cmd = command(spec, paths)
    started_at = utc_now()
    started = time.monotonic()
    timed_out = False
    interrupted_signal = None
    env = os.environ.copy()
    env["THAW_SIM_BINARY"] = str(SIMULATOR)
    persist_attempt_record(
        out_dir,
        spec,
        attempt,
        started_attempt_record(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
        ),
    )
    process = None
    try:
        with deferred_termination_signals():
            process = subprocess.Popen(
                cmd,
                cwd=ROOT,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                start_new_session=True,
            )
    except (KeyboardInterrupt, RunnerSignal) as exc:
        interrupted_signal = (
            signal.SIGINT if isinstance(exc, KeyboardInterrupt) else exc.signum
        )
        if process is None:
            raise
        return finalize_stopped_attempt(
            process=process,
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=interrupted_signal,
            prefix="runner interrupted during child startup\n",
        )
    except Exception as exc:
        record = build_attempt_record(
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            output=(
                "runner child startup failed: "
                f"{type(exc).__name__}: {exc}\n"
            ),
            returncode=-1,
            timed_out=False,
            interrupted_signal=None,
        )
        return persist_attempt_record(out_dir, spec, attempt, record)
    output = ""
    try:
        output, _ = process.communicate(timeout=3700)
    except subprocess.TimeoutExpired:
        timed_out = True
        return finalize_stopped_attempt(
            process=process,
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=True,
            interrupted_signal=None,
        )
    except KeyboardInterrupt:
        interrupted_signal = signal.SIGINT
        return finalize_stopped_attempt(
            process=process,
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=interrupted_signal,
        )
    except RunnerSignal as exc:
        interrupted_signal = exc.signum
        return finalize_stopped_attempt(
            process=process,
            out_dir=out_dir,
            spec=spec,
            attempt=attempt,
            paths=paths,
            cmd=cmd,
            started_at=started_at,
            started=started,
            timed_out=False,
            interrupted_signal=interrupted_signal,
        )
    record = build_attempt_record(
        out_dir=out_dir,
        spec=spec,
        attempt=attempt,
        paths=paths,
        cmd=cmd,
        started_at=started_at,
        started=started,
        output=output,
        returncode=process.returncode if process.returncode is not None else -1,
        timed_out=timed_out,
        interrupted_signal=interrupted_signal,
    )
    return persist_attempt_record(out_dir, spec, attempt, record)


def key(record: dict) -> tuple[str, int]:
    return record["condition_id"], record["seed"]


class RunnerSignal(BaseException):
    def __init__(self, signum: int):
        super().__init__(signum)
        self.signum = signum


def _raise_runner_signal(signum, _frame) -> None:
    global _FIRST_TERMINATION_SIGNAL
    if _FIRST_TERMINATION_SIGNAL is None:
        _FIRST_TERMINATION_SIGNAL = signum
        raise RunnerSignal(signum)


def make_manifest(git: dict, args, specs, records: list[dict]) -> dict:
    return {
        **git,
        **runtime_provenance(SIMULATOR),
        "batch_id": BATCH_ID,
        "phase": args.phase,
        "episode": EPISODE,
        "provider": PROVIDER,
        "model": MODEL,
        "aws_profile": AWS_PROFILE,
        "aws_region": AWS_REGION,
        "runner_command": list(sys.argv),
        "schedule": str(SCHEDULE),
        "schedule_sha256": SCHEDULE_SHA256,
        "specs": [
            {
                "tick_rate": rate,
                "seed": seed,
                "synchronous": synchronous,
                "condition_id": condition_id(rate, synchronous),
                "run_id": (
                    f"{BATCH_ID}/{condition_id(rate, synchronous)}/seed-{seed}"
                ),
            }
            for rate, seed, synchronous in specs
        ],
        "attempt_history": records,
        "started_at": utc_now(),
    }


def append_record(summary, manifest: dict, manifest_path: Path, records, record):
    with deferred_termination_signals():
        records.append(record)
        summary.write(json.dumps(record, sort_keys=True) + "\n")
        summary.flush()
        os.fsync(summary.fileno())
        manifest["attempt_history"] = records
        manifest["updated_at"] = utc_now()
        write_json(manifest_path, manifest)


@contextmanager
def phase_execution_lock(out_dir: Path, phase: str):
    identity = f"{out_dir.resolve()}:{phase}".encode()
    digest = hashlib.sha256(identity).hexdigest()[:20]
    lock_path = Path("/tmp") / f"thaw-guided-{digest}.lock"
    handle = lock_path.open("a+")
    try:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(
                f"another runner holds the {phase} phase lock"
            ) from exc
        yield
    finally:
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        finally:
            handle.close()


def execute_phase(args) -> int:
    with phase_execution_lock(args.out_dir, args.phase):
        return _execute_phase_locked(args)


def _execute_phase_locked(args) -> int:
    out_dir = args.out_dir.resolve()
    phase_dir = out_dir / args.phase
    existing_manifest = phase_manifest(out_dir, args.phase)
    if args.resume:
        if existing_manifest is None:
            raise RuntimeError("--resume requires an existing phase manifest")
        git = require_resume_preflight(existing_manifest, phase_dir)
    else:
        git = require_clean_pushed()
    if sha256_file(SCHEDULE) != SCHEDULE_SHA256:
        raise RuntimeError("frozen schedule SHA-256 mismatch")
    if not SIMULATOR.is_file() or not os.access(SIMULATOR, os.X_OK):
        raise RuntimeError(
            f"thaw-sim binary not found or not executable: {SIMULATOR}"
        )
    validate_phase_preconditions(args, out_dir)
    specs = phase_specs(args, out_dir)
    for child in ("logs", "actions", "traces", "guidance", "attempts"):
        (phase_dir / child).mkdir(parents=True, exist_ok=True)
    summary_path = phase_dir / "summary.jsonl"
    summary_records = load_jsonl(summary_path) if args.resume else []
    records = list(summary_records)
    if args.resume:
        records = recover_attempt_records(phase_dir, records)
    if not args.resume and summary_path.exists():
        raise RuntimeError(
            f"{summary_path} already exists; pass --resume to retain attempts"
        )
    completed_keys = set(final_complete_records(records))
    candidate_specs = (
        next_extension_specs(out_dir)
        if args.phase == "extension"
        else specs
    )
    pending = [
        spec
        for spec in candidate_specs
        if (condition_id(spec[0], spec[2]), spec[1]) not in completed_keys
    ]
    if existing_manifest is not None:
        expected_specs = make_manifest(git, args, specs, records)["specs"]
        if existing_manifest.get("specs") != expected_specs:
            raise RuntimeError("resume phase specification changed")
        manifest = dict(existing_manifest)
        manifest["attempt_history"] = records
        manifest.setdefault("resume_commands", []).append(list(sys.argv))
        manifest["updated_at"] = utc_now()
    else:
        manifest = make_manifest(git, args, specs, records)
    manifest_path = phase_dir / "manifest.json"
    write_json(manifest_path, manifest)

    with summary_path.open("a") as summary:
        summarized = {
            (record["condition_id"], record["seed"], record["attempt"])
            for record in summary_records
        }
        with deferred_termination_signals():
            for record in records:
                record_key = (
                    record["condition_id"],
                    record["seed"],
                    record["attempt"],
                )
                if record_key not in summarized:
                    summary.write(json.dumps(record, sort_keys=True) + "\n")
                    summarized.add(record_key)
            summary.flush()
            os.fsync(summary.fileno())
        while pending:
            spec = pending.pop(0)
            final = None
            prior_attempts = [
                record
                for record in records
                if key(record)
                == (condition_id(spec[0], spec[2]), spec[1])
            ]
            for attempt in range(len(prior_attempts), 2):
                record = run_attempt(phase_dir, spec, attempt)
                append_record(summary, manifest, manifest_path, records, record)
                final = record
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
            if args.phase == "smoke" and outcome(final) != "win":
                manifest["status"] = "blocked"
                manifest["gate_result"] = outcome(final)
                manifest["ended_at"] = utc_now()
                write_json(manifest_path, manifest)
                return 3
            if args.phase == "extension":
                more = next_extension_specs(out_dir)
                pending = [
                    candidate
                    for candidate in more
                    if (
                        condition_id(candidate[0], candidate[2]),
                        candidate[1],
                    )
                    not in set(final_complete_records(records))
                ]

    manifest["status"] = "complete"
    if args.phase == "smoke":
        smoke_records = final_complete_records(records)
        expected_key = (condition_id(60, True), 0)
        smoke_record = smoke_records.get(expected_key)
        smoke_outcome = outcome(smoke_record) if smoke_record else "missing"
        if smoke_outcome != "win":
            manifest["status"] = "blocked"
            manifest["gate_result"] = smoke_outcome
            manifest["ended_at"] = utc_now()
            write_json(manifest_path, manifest)
            return 3
        manifest["gate_result"] = "win"
    if args.phase in {"pilot", "extension"}:
        current = rate_outcomes(out_dir)
        transition = selected_transition(current)
        manifest["selected_transition"] = list(transition) if transition else None
        manifest["rate_outcomes"] = {
            str(rate): value for rate, value in sorted(current.items())
        }
    manifest["ended_at"] = utc_now()
    write_json(manifest_path, manifest)
    return 0


def main() -> int:
    global _FIRST_TERMINATION_SIGNAL
    _FIRST_TERMINATION_SIGNAL = None
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--phase",
        required=True,
        choices=["smoke", "pilot", "extension", "confirmation", "paused"],
    )
    parser.add_argument(
        "--rates",
        type=int,
        nargs="*",
        help="Test-only fallback for the extension phase; pilot/paused "
             "rates are preregistered constants and confirmation uses "
             "CONFIRMATION_RATES (never pass --rates there).",
    )
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    previous_handlers = {}
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        previous_handlers[signum] = signal.signal(signum, _raise_runner_signal)
    try:
        return execute_phase(args)
    finally:
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)


if __name__ == "__main__":
    raise SystemExit(main())

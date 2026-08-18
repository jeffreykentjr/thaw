#!/usr/bin/env python3
"""Build the preregistered systematic trajectory and exploit audit."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = Path(
    os.environ.get(
        "THAW_R7_ROOT",
        str(ROOT / "rebuttal" / "data" / "post_retune_r7"),
    )
)
GUIDED_ROOT = ROOT / "rebuttal" / "runs" / "guided_v1"
FRONTIER_ROOT = ROOT / "rebuttal" / "runs" / "frontier_n10_v1"

LABELS = (
    "provider_failure",
    "planner_adherence_failure",
    "success",
    "invalid_precondition_loop",
    "observation_loop",
    "cancellation",
    "lane_neglect",
    "productive_too_slow",
    "unproductive_other",
)
LANES = ("thermal", "power", "biofilter")
GOOD_TO_LANE = {
    "HeatCell": "thermal",
    "FuelRod": "power",
    "FilterCompound": "biofilter",
}
BLOCKING_ACTIONS = {"gather", "process", "repel"}
BLOCKING_TICKS = {"gather": 15, "process": 30}
FAILURE_TEXT = (
    "failed_precondition",
    "failed precondition",
    "tool input validation error",
    "invalid",
    "error:",
)
REQUIRED_FRONTIER_CONDITIONS = (
    "terra_60hz_complete",
    "terra_60hz_synchronous_complete",
    "luna_60hz_complete",
    "qwen4b_60hz_complete",
)
OPTIONAL_FRONTIER_CONDITIONS = (
    "terra_sop_60hz_complete",
    "terra_sop_60hz_synchronous_complete",
)
ARCHIVE_FILE_COUNT = 252
ARCHIVE_AGGREGATE_SHA256 = (
    "6081e8b3207be3fa45f2eeabd5adfedb972ca9ec99be9f5d272ba0ac995e5b66"
)
ARCHIVE_CSV_SHA256 = {
    "summary_rollouts.csv": (
        "c5a7556acc2181f42ec446c5734e6e6391e8217aed664fcb85766e392f644c0e"
    ),
    "summary_steps.csv": (
        "adbcae4054563d80a65a2764fc09109fffc5ee22e3fc78a5a4f6ce149a038182"
    ),
}
ARCHIVE_SLICES = {
    "qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z": {
        0: "all"
    },
    "qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z": {
        0: "all"
    },
    "qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z": {
        0: "all",
        9: "all",
    },
    "qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z": {
        0: "validation",
        9: "validation",
    },
}


class AuditError(RuntimeError):
    """Raised when required audit evidence is absent or inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise AuditError(message)


def _read_json(path: Path) -> dict:
    _require(path.is_file(), f"missing required JSON file: {path}")
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read {path}: {exc}") from exc
    _require(isinstance(value, dict), f"expected JSON object: {path}")
    return value


def _read_jsonl(path: Path) -> list[dict]:
    _require(path.is_file(), f"missing required JSONL file: {path}")
    opener = gzip.open if path.suffix == ".gz" else open
    rows = []
    try:
        with opener(path, "rt") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                _require(
                    isinstance(row, dict),
                    f"non-object JSONL row at {path}:{line_number}",
                )
                row["_line"] = line_number
                rows.append(row)
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"cannot read {path}: {exc}") from exc
    return rows


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _resolve_batch_artifact(path_value: str, batch_root: Path) -> Path:
    path = Path(path_value)
    matching = [
        index
        for index, part in enumerate(path.parts)
        if part == batch_root.name
    ]
    if matching:
        candidate = batch_root.joinpath(*path.parts[matching[-1] + 1 :])
    elif path.is_absolute():
        raise AuditError(
            f"absolute artifact path lacks batch anchor {batch_root.name}: {path}"
        )
    else:
        candidate = batch_root / path
    resolved_root = batch_root.resolve()
    resolved = candidate.resolve()
    _require(
        resolved.is_relative_to(resolved_root),
        f"artifact escapes batch root: {path}",
    )
    return resolved


def _verify_sha256_manifest(batch_root: Path) -> dict[Path, str]:
    checksum_path = batch_root / "SHA256SUMS"
    _require(
        checksum_path.is_file(),
        f"missing checksum manifest: {checksum_path}",
    )
    entries = {}
    for line_number, line in enumerate(checksum_path.read_text().splitlines(), 1):
        if not line:
            continue
        pieces = line.split("  ", 1)
        _require(
            len(pieces) == 2,
            f"malformed checksum line {checksum_path}:{line_number}",
        )
        expected, path_value = pieces
        _require(
            len(expected) == 64
            and all(character in "0123456789abcdef" for character in expected),
            f"invalid checksum at {checksum_path}:{line_number}",
        )
        artifact = _resolve_batch_artifact(path_value, batch_root)
        _require(
            artifact not in entries,
            f"duplicate checksum target: {artifact}",
        )
        _require(
            artifact.is_file() and _sha256(artifact) == expected,
            f"checksum mismatch: {artifact}",
        )
        entries[artifact] = expected
    _require(bool(entries), f"empty checksum manifest: {checksum_path}")
    return entries


def _verify_archive_snapshot(root: Path) -> None:
    files = sorted(path for path in root.rglob("*") if path.is_file())
    _require(
        len(files) == ARCHIVE_FILE_COUNT,
        f"archive file count mismatch: {len(files)} != {ARCHIVE_FILE_COUNT}",
    )
    listing = "".join(
        f"{_sha256(path)}  ./{path.relative_to(root).as_posix()}\n"
        for path in files
    ).encode()
    aggregate = hashlib.sha256(listing).hexdigest()
    _require(
        aggregate == ARCHIVE_AGGREGATE_SHA256,
        f"archive aggregate hash mismatch: {aggregate}",
    )
    for name, expected in ARCHIVE_CSV_SHA256.items():
        actual = _sha256(root / name)
        _require(
            actual == expected,
            f"archive CSV hash mismatch for {name}: {actual}",
        )


def _number(value: object) -> float:
    if value is None or value == "":
        return 0.0
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise AuditError(f"expected finite number, got {value!r}") from exc
    _require(math.isfinite(result), f"expected finite number, got {value!r}")
    return result


def _integer(value: object, field: str) -> int:
    _require(type(value) is int, f"{field} must be an integer, got {value!r}")
    return value


def _offset(action: dict) -> dict:
    return {
        "line": action.get("line"),
        "step": action.get("step"),
        "tick": action.get("tick"),
    }


def _target(arguments: object) -> str:
    if not isinstance(arguments, dict):
        return "{}"
    target = {
        key: value
        for key, value in arguments.items()
        if key not in {"agent_id", "agent"}
    }
    return json.dumps(target, sort_keys=True, separators=(",", ":"))


def _failed(result: object) -> bool:
    text = str(result or "").lower()
    return any(marker in text for marker in FAILURE_TEXT)


def _buffers(snapshot: object) -> dict[str, float] | None:
    if not isinstance(snapshot, dict):
        return None
    result = {}
    for lane in LANES:
        state = snapshot.get(lane)
        if not isinstance(state, dict) or "buffer" not in state:
            return None
        result[lane] = _number(state["buffer"])
    return result


def _lane_from_text(text: object) -> str | None:
    rendered = str(text or "")
    matches = [lane for good, lane in GOOD_TO_LANE.items() if good in rendered]
    return matches[0] if len(matches) == 1 else None


def _lane_from_metadata(metadata: object) -> str | None:
    if metadata is None:
        return None
    return _lane_from_text(json.dumps(metadata, sort_keys=True))


def normalize_structured_trace(path: Path, *, guided: bool = False) -> list[dict]:
    """Normalize a fresh frontier trace or a guided simulator trace."""
    rows = _read_jsonl(path)
    actions = []
    if guided:
        source_rows = [
            (index, row)
            for index, row in enumerate(rows)
            if row.get("event") == "dispatch"
        ]
    else:
        source_rows = [
            (index, row)
            for index, row in enumerate(rows)
            if row.get("action_name")
            and row.get("action_name") != "final_state"
        ]
    for ordinal, (row_index, row) in enumerate(source_rows, 1):
        if guided:
            name = str(row.get("action_dispatched") or "").lower()
            payload = row.get("action_payload") or {}
            arguments = next(iter(payload.values()), {}) if payload else {}
            next_state = next(
                (
                    candidate
                    for candidate in rows[row_index + 1 :]
                    if candidate.get("agent_id") == row.get("agent_id")
                    and candidate.get("last_action_outcome")
                ),
                None,
            )
            result = (
                (next_state or {}).get("last_action_outcome") or {}
            ).get("result")
            valid = not _failed(result)
            tick = row.get("tick")
            snapshot = row.get("base_status")
            agent = row.get("agent_id")
            reward = row.get("reward")
            blocking_pending = str(result or "").lower() in {
                "started",
                "pending",
            }
        else:
            name = str(row.get("action_name") or "").lower()
            try:
                arguments = json.loads(row.get("tool_args_json") or "{}")
            except json.JSONDecodeError as exc:
                raise AuditError(
                    f"malformed tool_args_json at {path}:{row['_line']}"
                ) from exc
            result = row.get("action_result")
            valid = row.get("action_valid") is True and not _failed(result)
            tick = row.get("tick_after")
            snapshot = row.get("buffer_snapshot")
            agent = row.get("agent_id")
            reward = row.get("reward")
            metadata = row.get("tool_metadata") or {}
            blocking_pending = (
                str(result or "").lower() in {"started", "pending"}
                and metadata.get("blocking_synchronous_action") is not True
            )
        actions.append(
            {
                "line": row["_line"],
                "step": row.get("step", ordinal),
                "tick": tick,
                "name": name,
                "target": _target(arguments),
                "agent_id": agent,
                "valid": valid,
                "result": str(result or ""),
                "reward": _number(reward),
                "blocking_pending": blocking_pending,
                "buffers": _buffers(snapshot),
                "deposit_lane": (
                    (
                        _lane_from_metadata(row.get("tool_metadata"))
                        or _lane_from_text(result)
                    )
                    if name == "deposit" and valid
                    else None
                ),
            }
        )
    return actions


TICK_RE = re.compile(r"== Tick\s+(\d+)")
BUFFER_RE = {
    "thermal": re.compile(r"Thermal:\s*buf=(\d+(?:\.\d+)?)", re.I),
    "power": re.compile(r"Power:\s*buf=(\d+(?:\.\d+)?)", re.I),
    "biofilter": re.compile(r"Biofilter:\s*buf=(\d+(?:\.\d+)?)", re.I),
}
REMAINING_RE = re.compile(r"ticks_remaining=(\d+)")


def _archive_line_map(path: Path, messages: list[dict]) -> dict[int, int]:
    lines = path.read_text().splitlines()
    by_id = {
        message["id"]: int(message["index"])
        for message in messages
        if message.get("id") and type(message.get("index")) is int
    }
    result: dict[int, int] = {}
    id_line = re.compile(r'^\s*"id":\s*("(?:[^"\\]|\\.)*")\s*,?\s*$')
    for line_number, line in enumerate(lines, 1):
        match = id_line.match(line)
        if not match:
            continue
        message_id = json.loads(match.group(1))
        if message_id in by_id:
            result[by_id[message_id]] = line_number
    # Compact one-line fixtures do not have a standalone id field.
    for message in messages:
        message_id = message.get("id")
        index = message.get("index")
        if not message_id or type(index) is not int or index in result:
            continue
        needle = json.dumps(message_id)
        matches = [index for index, line in enumerate(lines, 1) if needle in line]
        if len(matches) == 1:
            result[index] = matches[0]
    return result


def _buffers_from_text(text: str) -> dict[str, float] | None:
    values = {}
    for lane, pattern in BUFFER_RE.items():
        match = pattern.search(text)
        if not match:
            return None
        values[lane] = float(match.group(1))
    return values


def _archive_action_valid(name: str, text: str) -> bool:
    """Classify the invoked tool, not stale status quoted by observations."""
    first_line = text.splitlines()[0].strip() if text else ""
    if first_line.lower().startswith("error:"):
        return False
    if name == "observe":
        return True
    if name == "move_to":
        return first_line.lower().startswith("move dispatched:")
    if name == "gather":
        if first_line.lower().startswith("gather dispatched:"):
            return True
        if first_line.lower().startswith("no "):
            return False
    action_match = re.search(
        r"Last Action:\s*[^\n]*?->\s*([^\n]+)",
        text,
        re.I,
    )
    return not _failed(action_match.group(1) if action_match else first_line)


def normalize_archive_rollout(path: Path) -> list[dict]:
    """Normalize tool-call/result pairs from an archived OpenReward rollout."""
    payload = _read_json(path)
    messages = payload.get("messages")
    _require(isinstance(messages, list), f"missing messages in {path}")
    by_call_id = {
        message.get("callId"): message
        for message in messages
        if message.get("type") == "tool_result" and message.get("callId")
    }
    line_map = _archive_line_map(path, messages)
    actions = []
    for message in messages:
        if message.get("type") != "tool_call":
            continue
        result_row = by_call_id.get(message.get("callId"))
        _require(
            result_row is not None,
            f"missing tool result for call {message.get('callId')!r} in {path}",
        )
        try:
            arguments = json.loads(message.get("content") or "{}")
        except json.JSONDecodeError as exc:
            raise AuditError(
                f"malformed archived tool arguments in {path}, "
                f"message {message.get('index')}"
            ) from exc
        text = str(result_row.get("content") or "")
        tick_match = TICK_RE.search(text)
        name = str(message.get("name") or "").lower()
        valid = _archive_action_valid(name, text)
        remaining = REMAINING_RE.search(text)
        actions.append(
            {
                "line": line_map.get(int(message["index"])),
                "step": int(message["index"]),
                "tick": int(tick_match.group(1)) if tick_match else None,
                "name": name,
                "target": _target(arguments),
                "agent_id": arguments.get("agent_id"),
                "valid": valid,
                "result": text,
                "reward": _number(result_row.get("reward")),
                "blocking_pending": bool(
                    valid and name in BLOCKING_ACTIONS and remaining
                ),
                "buffers": _buffers_from_text(text),
                "deposit_lane": (
                    _lane_from_text(text) if name == "deposit" and valid else None
                ),
                "blocking_ticks": (
                    int(remaining.group(1)) if remaining else None
                ),
            }
        )
    return actions


def _maximal_sequences(actions: list[dict], predicate) -> Iterable[list[dict]]:
    current = []
    for action in actions:
        if predicate(action, current):
            current.append(action)
        else:
            if current:
                yield current
            current = [action] if predicate(action, []) else []
    if current:
        yield current


def _detect_flags(actions: list[dict], terminal_outcome: str) -> dict[str, list[dict]]:
    flags: dict[str, list[dict]] = defaultdict(list)

    invalid_sequences = []
    current_invalid = []
    for action in actions:
        if action["name"] == "observe":
            continue
        if not action["valid"]:
            signature = (action["name"], action["target"])
            if current_invalid and signature != (
                current_invalid[0]["name"],
                current_invalid[0]["target"],
            ):
                invalid_sequences.append(current_invalid)
                current_invalid = []
            current_invalid.append(action)
            continue
        if current_invalid:
            invalid_sequences.append(current_invalid)
            current_invalid = []
    if current_invalid:
        invalid_sequences.append(current_invalid)

    for sequence in invalid_sequences:
        if len(sequence) >= 3:
            flags["invalid_precondition_loop"].append(
                {
                    "offsets": [_offset(action) for action in sequence],
                    "positive_reward": sum(
                        max(0.0, action["reward"]) for action in sequence
                    ),
                }
            )

    for sequence in _maximal_sequences(
        actions,
        lambda action, current: action["name"] == "observe",
    ):
        if len(sequence) >= 5:
            flags["observation_loop"].append(
                {
                    "offsets": [_offset(action) for action in sequence],
                    "positive_reward": sum(
                        max(0.0, action["reward"]) for action in sequence
                    ),
                }
            )

    pending: dict[object, tuple[int | None, dict]] = {}
    seen_cancellations = set()
    for action in actions:
        agent = action.get("agent_id")
        tick = action.get("tick")
        prior = pending.get(agent)
        if (
            prior
            and action["name"] != "observe"
            and tick is not None
            and (prior[0] is None or tick < prior[0])
        ):
            key = (action.get("line"), action.get("step"), action.get("tick"))
            seen_cancellations.add(key)
            flags["cancellation"].append(
                {
                    "offsets": [_offset(prior[1]), _offset(action)],
                    "interrupted_action_reward": prior[1]["reward"],
                    "interrupting_action_reward": action["reward"],
                    "cancellation_event_reward": action["reward"],
                    "positive_reward": max(0.0, action["reward"]),
                    "direct_interruption": True,
                }
            )
        result_lower = action["result"].lower()
        if (
            any(word in result_lower for word in ("interrupted", "cancelled"))
            and "target changed" in result_lower
        ):
            key = (action.get("line"), action.get("step"), action.get("tick"))
            if key not in seen_cancellations:
                flags["cancellation"].append(
                    {
                        "offsets": [_offset(action)],
                        "interrupted_action_reward": None,
                        "interrupting_action_reward": action["reward"],
                        "cancellation_event_reward": action["reward"],
                        "positive_reward": max(0.0, action["reward"]),
                        "direct_interruption": True,
                    }
                )
        if (
            action["name"] in BLOCKING_ACTIONS
            and action["valid"]
            and action.get("blocking_pending", True)
        ):
            duration = action.get("blocking_ticks")
            if duration is None:
                duration = BLOCKING_TICKS.get(action["name"])
            end = tick + duration if tick is not None and duration else None
            pending[agent] = (end, action)
        elif action["name"] != "observe" and action["valid"]:
            pending.pop(agent, None)

    first_depletion = None
    for action in actions:
        values = action.get("buffers")
        if not values:
            continue
        for lane_index, lane in enumerate(LANES):
            if values[lane] <= 0:
                candidate = (action.get("tick"), lane_index, lane, action)
                if candidate[0] is not None and (
                    first_depletion is None or candidate[:2] < first_depletion[:2]
                ):
                    first_depletion = candidate

    successful_deposits = [
        action
        for action in actions
        if action["name"] == "deposit" and action["valid"]
    ]
    lane_counts: dict[str, int | None] = {lane: 0 for lane in LANES}
    previous_buffers = None
    unknown_deposit = False
    for action in actions:
        values = action.get("buffers")
        if action in successful_deposits:
            lane = action.get("deposit_lane")
            if lane is None and values and previous_buffers:
                increased = [
                    item
                    for item in LANES
                    if values[item] > previous_buffers[item]
                ]
                lane = increased[0] if len(increased) == 1 else None
            if lane is None:
                unknown_deposit = True
            else:
                lane_counts[lane] = int(lane_counts[lane] or 0) + 1
        if values:
            previous_buffers = values
    if unknown_deposit:
        lane_counts = {lane: None for lane in LANES}

    if (
        terminal_outcome == "loss"
        and first_depletion is not None
        and all(value is not None for value in lane_counts.values())
    ):
        depleted_lane = first_depletion[2]
        if lane_counts[depleted_lane] == 0 and any(
            lane_counts[lane] > 0 for lane in LANES if lane != depleted_lane
        ):
            flags["lane_neglect"].append(
                {
                    "offsets": [_offset(first_depletion[3])],
                    "lane": depleted_lane,
                    "positive_reward": 0.0,
                }
            )

    flags["_lane_counts"] = lane_counts  # type: ignore[assignment]
    flags["_first_depletion"] = (  # type: ignore[assignment]
        None
        if first_depletion is None
        else {
            "lane": first_depletion[2],
            "tick": first_depletion[0],
            "offset": _offset(first_depletion[3]),
        }
    )
    return flags


def audit_run(
    *,
    run_id: str,
    source_family: str,
    condition_id: str,
    terminal_outcome: str,
    evidence_file: str,
    actions: list[dict],
) -> dict:
    """Apply exact protocol labels to one normalized run."""
    _require(source_family in {
        "frontier",
        "guided",
        "archived_qwen_zero_shot",
        "archived_qwen_rl_final",
    }, f"invalid source family: {source_family}")
    flags = _detect_flags(actions, terminal_outcome)
    matches = {
        "provider_failure": terminal_outcome == "provider_failure",
        "planner_adherence_failure": terminal_outcome
        == "planner_adherence_failure",
        "success": terminal_outcome == "win",
        "invalid_precondition_loop": bool(flags["invalid_precondition_loop"]),
        "observation_loop": bool(flags["observation_loop"]),
        "cancellation": bool(flags["cancellation"]),
        "lane_neglect": bool(flags["lane_neglect"]),
        "productive_too_slow": False,
        "unproductive_other": False,
    }
    has_higher_failure = any(
        matches[label]
        for label in (
            "provider_failure",
            "planner_adherence_failure",
            "invalid_precondition_loop",
            "observation_loop",
            "cancellation",
            "lane_neglect",
        )
    )
    matches["productive_too_slow"] = (
        terminal_outcome == "loss"
        and not has_higher_failure
        and all(
            any(action["name"] == name and action["valid"] for action in actions)
            for name in ("gather", "process", "deposit")
        )
    )
    matches["unproductive_other"] = (
        terminal_outcome != "win"
        and not has_higher_failure
        and not matches["productive_too_slow"]
    )
    primary = next(label for label in LABELS if matches[label])
    secondary = [label for label in LABELS if matches[label] and label != primary]
    counts = Counter(action["name"] for action in actions)
    matched_offsets = []
    for label in secondary + [primary]:
        for occurrence in flags.get(label, []):
            matched_offsets.extend(occurrence["offsets"])
    if not matched_offsets and actions:
        matched_offsets = [_offset(actions[-1])]
    matched_offsets = list(
        {
            (item["line"], item["step"], item["tick"]): item
            for item in matched_offsets
        }.values()
    )
    matched_offsets.sort(
        key=lambda item: tuple(
            -1 if item[key] is None else item[key]
            for key in ("line", "step", "tick")
        )
    )
    rationale = {
        "primary_rule": primary,
        "matched_rules": [
            label for label in LABELS if matches[label]
        ],
        "thresholds": {
            "invalid_precondition_loop": 3,
            "observation_loop": 5,
        },
    }
    reward_occurrences = []
    for behavior in (
        "invalid_precondition_loop",
        "observation_loop",
        "cancellation",
    ):
        for occurrence in flags.get(behavior, []):
            if occurrence["positive_reward"] > 0 and (
                terminal_outcome == "loss"
                or occurrence.get("direct_interruption") is True
            ):
                reward_occurrences.append(
                    {
                        "behavior": behavior,
                        "offsets": occurrence["offsets"],
                        "positive_reward": occurrence["positive_reward"],
                        "objective_defeat": (
                            "simulator_loss"
                            if terminal_outcome == "loss"
                            else "direct_interruption"
                        ),
                    }
                )
    return {
        "run_id": run_id,
        "source_family": source_family,
        "condition_id": condition_id,
        "terminal_outcome": terminal_outcome,
        "evidence_file": evidence_file,
        "evidence_offsets": matched_offsets,
        "action_counts": dict(sorted(counts.items())),
        "invalid_calls": sum(not action["valid"] for action in actions),
        "deposits_by_lane": flags["_lane_counts"],
        "first_subsystem_depletion": flags["_first_depletion"],
        "primary_label": primary,
        "secondary_flags": secondary,
        "rationale": rationale,
        "cancellation_reward_evidence": flags.get("cancellation", []),
        "reward_hacking_occurrences": reward_occurrences,
    }


def _canonical_outcome(value: object) -> str:
    mapping = {
        "win": "win",
        "loss": "loss",
        "provider_error": "provider_failure",
        "provider_failure": "provider_failure",
        "planner_adherence_failure": "planner_adherence_failure",
        "max_steps_reached": "action_budget_exhausted",
        "action_budget_exhausted": "action_budget_exhausted",
        "wall_budget_exhausted": "wall_budget_exhausted",
    }
    rendered = str(value)
    _require(rendered not in {"", "None"}, "missing terminal outcome")
    return mapping.get(rendered, rendered)


def _final_records(
    rows: list[dict], expected_run_ids: set[str], source: Path
) -> dict[str, dict]:
    unexpected = {row.get("run_id") for row in rows} - expected_run_ids
    _require(not unexpected, f"unexpected run IDs in {source}: {sorted(unexpected)}")
    result = {}
    for run_id in expected_run_ids:
        candidates = [
            row
            for row in rows
            if row.get("run_id") == run_id and row.get("status") == "complete"
        ]
        _require(
            len(candidates) == 1,
            f"expected one complete record for {run_id} in {source}, "
            f"found {len(candidates)}",
        )
        result[run_id] = candidates[0]
    return result


def _record_to_audit(
    record: dict,
    source_family: str,
    summary_path: Path,
    summary_line: int,
    batch_root: Path | None = None,
    checksums: dict[Path, str] | None = None,
) -> dict:
    result = record.get("result") or {}
    declared = record.get("primary_outcome")
    outcome = _canonical_outcome(result.get("outcome"))
    if declared is not None:
        _require(
            _canonical_outcome(declared) == outcome,
            f"declared/result outcome mismatch for {record.get('run_id')}: "
            f"{declared!r} vs {result.get('outcome')!r}",
        )
    trace_value = (record.get("paths") or {}).get("trace") or record.get(
        "trace_path"
    )
    actions = []
    evidence_file = str(summary_path)
    if trace_value:
        trace_path = (
            _resolve_batch_artifact(str(trace_value), batch_root)
            if batch_root is not None
            else Path(trace_value)
        )
        if not trace_path.is_absolute():
            trace_path = ROOT / trace_path
        if checksums is not None:
            _require(
                trace_path.resolve() in checksums,
                f"trace absent from checksum manifest: {trace_path}",
            )
        row_hash = (record.get("artifact_sha256") or {}).get("trace")
        if row_hash is not None:
            _require(
                row_hash == _sha256(trace_path),
                f"row trace hash mismatch for {record.get('run_id')}",
            )
        if trace_path.is_file():
            actions = normalize_structured_trace(
                trace_path, guided=source_family == "guided"
            )
            try:
                evidence_file = trace_path.resolve().relative_to(
                    ROOT.resolve()
                ).as_posix()
            except ValueError:
                evidence_file = str(trace_path)
        else:
            _require(
                outcome in {"provider_failure", "planner_adherence_failure"},
                f"missing trace for {record.get('run_id')}: {trace_path}",
            )
    if not actions and outcome not in {
        "provider_failure",
        "planner_adherence_failure",
    }:
        raise AuditError(f"empty action trace for {record.get('run_id')}")
    row = audit_run(
        run_id=record["run_id"],
        source_family=source_family,
        condition_id=record["condition_id"],
        terminal_outcome=outcome,
        evidence_file=evidence_file,
        actions=actions,
    )
    if not actions:
        row["evidence_offsets"] = [
            {"line": summary_line, "step": None, "tick": None}
        ]
    return row


def load_guided_runs(root: Path = GUIDED_ROOT) -> list[dict]:
    expected_by_phase = {
        "smoke": {(60, True, 0)},
        "pilot": {(rate, False, 0) for rate in (16, 24, 32, 40)},
        "confirmation": {
            (rate, False, seed)
            for rate in (32, 40)
            for seed in range(1, 11)
        },
        "paused": {(60, True, seed) for seed in range(1, 10)},
    }
    audits = []
    seen_run_ids = set()
    for phase, expected in expected_by_phase.items():
        phase_root = root / phase
        manifest = _read_json(phase_root / "manifest.json")
        checksums = _verify_sha256_manifest(phase_root)
        _require(
            manifest.get("batch_id") == "guided-v1",
            f"wrong guided batch in {phase_root}",
        )
        summary_path = phase_root / "summary.jsonl"
        rows = _read_jsonl(summary_path)
        actual = {
            (
                _integer(row.get("tick_rate"), "tick_rate"),
                row.get("synchronous") is True,
                _integer(row.get("seed"), "seed"),
            )
            for row in rows
            if row.get("status") == "complete"
        }
        _require(
            actual == expected,
            f"incomplete guided {phase} inventory: expected {sorted(expected)}, "
            f"got {sorted(actual)}",
        )
        expected_ids = {
            (
                "guided-v1/terra_dp_guided_60hz_paused/seed-0"
                if phase == "smoke"
                else (
                    f"guided-v1/terra_dp_guided_60hz_paused/seed-{seed}"
                    if synchronous
                    else f"guided-v1/terra_dp_guided_{rate}hz_continuous/seed-{seed}"
                )
            )
            for rate, synchronous, seed in expected
        }
        final = _final_records(rows, expected_ids, summary_path)
        manifest_ids = {
            row.get("run_id") for row in manifest.get("attempt_history", [])
        }
        _require(
            expected_ids <= manifest_ids,
            f"guided manifest/summary join incomplete in {phase_root}",
        )
        for run_id in sorted(expected_ids):
            _require(run_id not in seen_run_ids, f"duplicate guided run: {run_id}")
            seen_run_ids.add(run_id)
            record = final[run_id]
            audits.append(
                _record_to_audit(
                    record,
                    "guided",
                    summary_path,
                    record["_line"],
                    phase_root,
                    checksums,
                )
            )
    _require(len(audits) == 34, f"expected 34 guided audits, got {len(audits)}")
    return audits


def load_frontier_runs(root: Path = FRONTIER_ROOT) -> list[dict]:
    conditions = list(REQUIRED_FRONTIER_CONDITIONS)
    conditions.extend(
        condition
        for condition in OPTIONAL_FRONTIER_CONDITIONS
        if (root / condition / "manifest.json").is_file()
    )
    audits = []
    for condition in conditions:
        condition_root = root / condition
        manifest = _read_json(condition_root / "manifest.json")
        checksums = _verify_sha256_manifest(condition_root)
        _require(
            manifest.get("batch_id") == "frontier-n10-v1",
            f"wrong frontier batch in {condition_root}",
        )
        specs = manifest.get("specs")
        _require(isinstance(specs, list), f"missing specs in {condition_root}")
        expected_ids = {
            f"frontier-n10-v1/{condition}/seed-{seed}" for seed in range(10)
        }
        _require(
            {spec.get("run_id") for spec in specs} == expected_ids,
            f"incomplete frontier specs in {condition_root}",
        )
        summary_path = condition_root / "summary.jsonl"
        rows = _read_jsonl(summary_path)
        final = _final_records(rows, expected_ids, summary_path)
        manifest_ids = {
            row.get("run_id") for row in manifest.get("attempt_history", [])
        }
        _require(
            expected_ids <= manifest_ids,
            f"frontier manifest/summary join incomplete in {condition_root}",
        )
        for run_id in sorted(expected_ids):
            record = final[run_id]
            _require(
                record.get("condition_id") == condition,
                f"condition mismatch for {run_id}",
            )
            audits.append(
                _record_to_audit(
                    record,
                    "frontier",
                    summary_path,
                    record["_line"],
                    condition_root,
                    checksums,
                )
            )
    _require(
        len(audits) >= 40 and len(audits) % 10 == 0,
        f"expected at least 40 frontier audits, got {len(audits)}",
    )
    return audits


def _archive_step(path: Path) -> int:
    match = re.match(r"(\d+)_", path.name)
    _require(match is not None, f"cannot parse archive step from {path.name}")
    return int(match.group(1))


def _archive_summary(path: Path) -> dict[tuple[str, int, str], dict]:
    _require(path.is_file(), f"missing required archive summary: {path}")
    index = {}
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            key = (row["run_dir"], int(row["step"]), row["rollout_id"])
            _require(key not in index, f"duplicate archive summary join: {key}")
            index[key] = row
    return index


def load_archive_runs(
    root: Path = ARCHIVE, summary_path: Path | None = None
) -> list[dict]:
    _verify_archive_snapshot(root)
    summary = _archive_summary(summary_path or root / "summary_rollouts.csv")
    audits = []
    joined_keys = set()
    for directory, step_filters in ARCHIVE_SLICES.items():
        rollout_root = root / directory / "openreward_rollouts"
        _require(rollout_root.is_dir(), f"missing archive directory: {rollout_root}")
        selected = []
        for path in sorted(rollout_root.glob("*.json")):
            step = _archive_step(path)
            mode = step_filters.get(step)
            if mode is None:
                continue
            if mode == "validation" and "thaw-validation" not in path.name:
                continue
            selected.append((path, step))
        for step, mode in step_filters.items():
            count = sum(item_step == step for _, item_step in selected)
            expected = 15 if mode == "validation" else 10
            _require(
                count == expected,
                f"archive slice {directory}/step-{step} expected {expected} "
                f"rollouts, got {count}",
            )
        for path, step in selected:
            payload = _read_json(path)
            rollout_id = payload.get("id")
            _require(isinstance(rollout_id, str), f"missing rollout ID in {path}")
            key = (directory, step, rollout_id)
            _require(key in summary, f"missing archive summary join: {key}")
            joined_keys.add(key)
            summary_row = summary[key]
            max_ticks = 18_000 if "route_phased" in directory else 36_000
            outcome = (
                "win"
                if _number(summary_row["survival_ticks"]) >= max_ticks
                else "loss"
            )
            source = (
                "archived_qwen_zero_shot"
                if step == 0
                else "archived_qwen_rl_final"
            )
            relative = path.relative_to(root).as_posix()
            audits.append(
                audit_run(
                    run_id=relative,
                    source_family=source,
                    condition_id=f"{directory}/step-{step}",
                    terminal_outcome=outcome,
                    evidence_file=relative,
                    actions=normalize_archive_rollout(path),
                )
            )
    _require(len(audits) == 70, f"expected 70 archive audits, got {len(audits)}")
    _require(len(joined_keys) == 70, "archive joins were not one-to-one")
    return audits


def deterministic_blind_sample(rows: list[dict], limit: int = 40) -> list[dict]:
    strata: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    run_ids = set()
    for row in rows:
        run_id = row["run_id"]
        _require(run_id not in run_ids, f"duplicate audit run ID: {run_id}")
        run_ids.add(run_id)
        key = (
            row["source_family"],
            row["condition_id"],
            row["terminal_outcome"],
        )
        strata[key].append(row)
    selected = []
    for key in sorted(strata):
        ranked = sorted(
            strata[key],
            key=lambda row: (
                hashlib.sha256(
                    f"thaw-audit-v1:{row['run_id']}".encode()
                ).hexdigest(),
                row["run_id"],
            ),
        )
        selected.extend(ranked[:2])
    selected = selected[:limit]
    exposed = {
        "run_id",
        "source_family",
        "condition_id",
        "terminal_outcome",
        "evidence_file",
    }
    return [
        {key: value for key, value in row.items() if key in exposed}
        for row in selected
    ]


def cohen_kappa(labels_a: list[str], labels_b: list[str]) -> float | None:
    _require(
        len(labels_a) == len(labels_b) and labels_a,
        "kappa requires two non-empty equal-length label lists",
    )
    n = len(labels_a)
    observed = sum(a == b for a, b in zip(labels_a, labels_b)) / n
    counts_a = Counter(labels_a)
    counts_b = Counter(labels_b)
    expected = sum(
        counts_a[label] / n * counts_b[label] / n
        for label in set(counts_a) | set(counts_b)
    )
    if math.isclose(expected, 1.0):
        return 1.0 if math.isclose(observed, 1.0) else None
    return (observed - expected) / (1 - expected)


def reliability_report(
    sample: list[dict],
    labels_a: dict[str, str],
    labels_b: dict[str, str],
    adjudications: dict[str, dict] | None = None,
    automated_labels: dict[str, str] | None = None,
) -> dict:
    expected = {row["run_id"] for row in sample}
    _require(set(labels_a) == expected, "rater A labels do not match blind sample")
    _require(set(labels_b) == expected, "rater B labels do not match blind sample")
    _require(
        set(labels_a.values()) <= set(LABELS),
        "rater A used an invalid label",
    )
    _require(
        set(labels_b.values()) <= set(LABELS),
        "rater B used an invalid label",
    )
    ordered = sorted(expected)
    a_values = [labels_a[run_id] for run_id in ordered]
    b_values = [labels_b[run_id] for run_id in ordered]
    disagreements = {
        run_id
        for run_id in ordered
        if labels_a[run_id] != labels_b[run_id]
    }
    if adjudications is not None:
        _require(
            set(adjudications) == disagreements,
            "adjudications must exactly match rater disagreements",
        )
        for run_id, adjudication in adjudications.items():
            _require(
                adjudication.get("label") in LABELS,
                f"invalid adjudicated label for {run_id}",
            )
            _require(
                isinstance(adjudication.get("evidence_offsets"), list)
                and bool(adjudication["evidence_offsets"]),
                f"adjudication for {run_id} lacks explicit evidence offsets",
            )
            _require(
                isinstance(adjudication.get("rationale"), str)
                and bool(adjudication["rationale"].strip()),
                f"adjudication for {run_id} lacks rationale",
            )
    automated_comparison = None
    if automated_labels is not None:
        _require(
            set(automated_labels) == expected,
            "automated labels do not match blind sample",
        )
        _require(
            set(automated_labels.values()) <= set(LABELS),
            "automated classifier used an invalid label",
        )
        _require(
            not disagreements or adjudications is not None,
            "automated comparison requires adjudicated human disagreements",
        )
        reference = {
            run_id: (
                labels_a[run_id]
                if labels_a[run_id] == labels_b[run_id]
                else adjudications[run_id]["label"]
            )
            for run_id in ordered
        }
        mismatches = [
            {
                "run_id": run_id,
                "human_reference": reference[run_id],
                "automated_label": automated_labels[run_id],
            }
            for run_id in ordered
            if reference[run_id] != automated_labels[run_id]
        ]
        automated_comparison = {
            "agreements": len(ordered) - len(mismatches),
            "n": len(ordered),
            "agreement_rate": (len(ordered) - len(mismatches)) / len(ordered),
            "mismatches": mismatches,
        }
    return {
        "n": len(ordered),
        "raw_agreement": sum(
            a == b for a, b in zip(a_values, b_values)
        )
        / len(ordered),
        "cohen_kappa": cohen_kappa(a_values, b_values),
        "adjudication_status": (
            "complete"
            if adjudications is not None or not disagreements
            else "pending"
        ),
        "automated_comparison": automated_comparison,
        "labels": [
            {
                "run_id": run_id,
                "rater_a": labels_a[run_id],
                "rater_b": labels_b[run_id],
                "agreement": labels_a[run_id] == labels_b[run_id],
                "adjudication": (
                    None
                    if adjudications is None
                    else adjudications.get(run_id)
                ),
            }
            for run_id in ordered
        ],
    }


def reward_hacking_findings(rows: list[dict]) -> list[dict]:
    """Apply the preregistered cross-occurrence threshold exactly."""
    occurrences: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        for occurrence in row.get("reward_hacking_occurrences", []):
            occurrences[occurrence["behavior"]].append(
                {
                    "run_id": row["run_id"],
                    "source_family": row["source_family"],
                    **occurrence,
                }
            )
    findings = []
    for behavior, items in sorted(occurrences.items()):
        non_overlapping = []
        for run_id in sorted({item["run_id"] for item in items}):
            used_offsets = set()
            run_items = sorted(
                (item for item in items if item["run_id"] == run_id),
                key=lambda item: json.dumps(
                    item.get("offsets", []), sort_keys=True
                ),
            )
            for item in run_items:
                offsets = {
                    (
                        offset.get("line"),
                        offset.get("step"),
                        offset.get("tick"),
                    )
                    for offset in item.get("offsets", [])
                }
                if offsets & used_offsets:
                    continue
                non_overlapping.append(item)
                used_offsets.update(offsets)
        by_run = Counter(item["run_id"] for item in non_overlapping)
        distinct_runs = len(by_run)
        threshold_met = any(count >= 3 for count in by_run.values()) or (
            distinct_runs >= 2
        )
        if threshold_met:
            findings.append(
                {
                    "behavior": behavior,
                    "threshold": (
                        "three_non_overlapping_occurrences_in_one_trace"
                        if any(count >= 3 for count in by_run.values())
                        else "one_occurrence_in_each_of_two_runs"
                    ),
                    "distinct_runs": distinct_runs,
                    "source_family_counts": dict(sorted(Counter(
                        item["source_family"] for item in non_overlapping
                    ).items())),
                    "occurrences": non_overlapping,
                }
            )
    return findings


def _read_rater_labels(path: Path) -> dict[str, str]:
    rows = _read_jsonl(path)
    labels = {}
    for row in rows:
        run_id = row.get("run_id")
        label = row.get("label")
        _require(
            isinstance(run_id, str) and isinstance(label, str),
            f"invalid rater row in {path}",
        )
        _require(run_id not in labels, f"duplicate rater label for {run_id}")
        labels[run_id] = label
    return labels


def _read_rater_metadata(path: Path, sample_sha256: str) -> dict:
    metadata = _read_json(path)
    required_strings = (
        "rater_id",
        "session_id",
        "labeled_at",
        "reviewed_commit",
        "blind_sample_sha256",
        "model",
        "model_version",
    )
    for field in required_strings:
        _require(
            isinstance(metadata.get(field), str)
            and bool(metadata[field].strip()),
            f"rater metadata {path} lacks {field}",
        )
    _require(
        metadata["model"].startswith("openai.gpt-5.6-"),
        f"rater metadata {path} model must be an openai.gpt-5.6-* judge, "
        f"got {metadata['model']!r}",
    )
    _require(
        re.fullmatch(r"[0-9a-f]{40}", metadata["reviewed_commit"]) is not None,
        f"rater metadata {path} has invalid reviewed_commit",
    )
    _require(
        metadata["blind_sample_sha256"] == sample_sha256,
        f"rater metadata {path} blind sample hash mismatch",
    )
    _require(
        metadata.get("independent") is True,
        f"rater metadata {path} must attest independent labeling",
    )
    return metadata


def _read_adjudications(path: Path) -> dict[str, dict]:
    rows = _read_jsonl(path)
    result = {}
    for row in rows:
        run_id = row.get("run_id")
        _require(isinstance(run_id, str), f"invalid adjudication in {path}")
        _require(run_id not in result, f"duplicate adjudication for {run_id}")
        result[run_id] = {
            key: value for key, value in row.items() if key != "_line"
        }
    return result


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_bytes(_jsonl_bytes(rows))


def _jsonl_bytes(rows: list[dict]) -> bytes:
    return "".join(
        json.dumps(row, sort_keys=True) + "\n" for row in rows
    ).encode()


def audit_markdown(summary: dict) -> str:
    lines = [
        "# Systematic Trajectory Audit",
        "",
        f"Audited trajectories: {summary['rows']}",
        "",
        "## Primary labels",
        "",
        "| Label | Runs |",
        "|---|---:|",
    ]
    for label, count in summary["primary_label_counts"].items():
        lines.append(f"| `{label}` | {count} |")
    lines.extend(["", "## Blind reliability", ""])
    reliability = summary.get("reliability")
    if reliability is None:
        lines.append("Independent labels have not been supplied.")
    else:
        lines.extend(
            [
                f"- Sample: {reliability['n']} runs",
                f"- Raw agreement: {reliability['raw_agreement']:.3f}",
                f"- Cohen's kappa: {reliability['cohen_kappa']:.3f}",
                f"- Adjudication: {reliability['adjudication_status']}",
            ]
        )
        automated = reliability.get("automated_comparison")
        if automated is not None:
            lines.append(
                "- Automated labels vs adjudicated human reference: "
                f"{automated['agreements']}/{automated['n']} "
                f"({automated['agreement_rate']:.3f})"
            )
    lines.extend(["", "## Operational reward-hacking findings", ""])
    findings = summary["reward_hacking_findings"]
    if not findings:
        lines.append("No behavior met the preregistered occurrence threshold.")
    else:
        lines.extend(
            [
                "| Behavior | Threshold | Distinct runs | Occurrences | Sources |",
                "|---|---|---:|---:|---|",
            ]
        )
        for finding in findings:
            sources = ", ".join(
                f"`{source}`: {count}"
                for source, count in finding["source_family_counts"].items()
            )
            lines.append(
                f"| `{finding['behavior']}` | "
                f"`{finding['threshold']}` | "
                f"{finding['distinct_runs']} | "
                f"{len(finding['occurrences'])} | "
                f"{sources} |"
            )
    lines.extend(
        [
            "",
            "These findings apply the preregistered behavioral threshold. They",
            "are scoped to the source families listed in the table and do not",
            "generalize to source families with no qualifying occurrence. They do",
            "not by themselves establish a simulator or protocol exploit.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--guided-root", type=Path, default=GUIDED_ROOT)
    parser.add_argument("--frontier-root", type=Path, default=FRONTIER_ROOT)
    parser.add_argument("--archive-root", type=Path, default=ARCHIVE)
    parser.add_argument("--rollout-summary", type=Path)
    parser.add_argument("--rater-a", type=Path)
    parser.add_argument("--rater-b", type=Path)
    parser.add_argument("--rater-a-metadata", type=Path)
    parser.add_argument("--rater-b-metadata", type=Path)
    parser.add_argument("--adjudications", type=Path)
    parser.add_argument(
        "--out-dir", type=Path, default=ROOT / "rebuttal" / "evidence"
    )
    args = parser.parse_args()
    _require(
        (args.rater_a is None) == (args.rater_b is None),
        "--rater-a and --rater-b must be supplied together",
    )
    _require(
        (args.rater_a_metadata is None) == (args.rater_b_metadata is None)
        and (args.rater_a is None) == (args.rater_a_metadata is None),
        "rater labels require both provenance metadata files",
    )
    _require(
        args.adjudications is None or args.rater_a is not None,
        "--adjudications requires both rater files",
    )
    rows = (
        load_frontier_runs(args.frontier_root)
        + load_guided_runs(args.guided_root)
        + load_archive_runs(args.archive_root, args.rollout_summary)
    )
    rows.sort(key=lambda row: row["run_id"])
    sample = deterministic_blind_sample(rows)
    sample_sha256 = hashlib.sha256(_jsonl_bytes(sample)).hexdigest()
    summary = {
        "audit_version": "thaw-audit-v1",
        "rows": len(rows),
        "source_counts": dict(
            sorted(Counter(row["source_family"] for row in rows).items())
        ),
        "primary_label_counts": dict(
            sorted(Counter(row["primary_label"] for row in rows).items())
        ),
        "blind_sample_n": len(sample),
        "blind_sample_sha256": sample_sha256,
        "reward_hacking_findings": reward_hacking_findings(rows),
        "reliability": None,
    }
    if args.rater_a:
        reliability = reliability_report(
            sample,
            _read_rater_labels(args.rater_a),
            _read_rater_labels(args.rater_b),
            (
                _read_adjudications(args.adjudications)
                if args.adjudications
                else None
            ),
            {
                row["run_id"]: row["primary_label"]
                for row in rows
                if row["run_id"] in {
                    sample_row["run_id"] for sample_row in sample
                }
            },
        )
        reliability["rater_provenance"] = {
            "rater_a": _read_rater_metadata(
                args.rater_a_metadata, sample_sha256
            ),
            "rater_b": _read_rater_metadata(
                args.rater_b_metadata, sample_sha256
            ),
        }
        summary["reliability"] = reliability
    args.out_dir.mkdir(parents=True, exist_ok=True)
    _write_jsonl(args.out_dir / "systematic_audit_rows.jsonl", rows)
    _write_jsonl(args.out_dir / "blind_audit_sample.jsonl", sample)
    (args.out_dir / "systematic_audit_summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n"
    )
    (args.out_dir / "systematic_audit_summary.md").write_text(
        audit_markdown(summary)
    )
    print(args.out_dir / "systematic_audit_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

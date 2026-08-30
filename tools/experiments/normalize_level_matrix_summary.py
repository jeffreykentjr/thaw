#!/usr/bin/env python3
"""Backfill achieved survival for non-terminal level-matrix outcomes.

The campaign summary is an immutable attempt log. Older ``llm_agent``
RESULT_JSON records omitted ``survival_ticks`` when an otherwise valid run hit
its action budget, even though the final trace event retained the exact tick.
This tool writes a separate normalized summary plus a provenance report; it
never rewrites the raw input.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path


RECOVERABLE_OUTCOMES = {"action_budget_exhausted", "wall_budget_exhausted"}


def read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text().splitlines()
        if line.strip()
    ]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def trace_path_for(trace_root: Path, row: dict) -> Path:
    condition = str(row["condition_id"])
    slug = f"{condition}_s{int(row['seed'])}_a{int(row['attempt'])}.jsonl"
    return trace_root / condition / "traces" / slug


def achieved_tick_from_trace(path: Path, expected_outcome: str) -> int:
    rows = read_jsonl(path)
    if not rows:
        raise ValueError(f"empty trace: {path}")
    final = rows[-1]
    if final.get("action_name") != "final_state":
        raise ValueError(f"trace lacks final_state event: {path}")
    if final.get("action_result") != expected_outcome:
        raise ValueError(
            f"trace outcome mismatch for {path}: "
            f"{final.get('action_result')!r} != {expected_outcome!r}"
        )
    tick = final.get("tick_after")
    if type(tick) is not int or tick < 0:
        raise ValueError(f"invalid final tick in {path}: {tick!r}")
    return tick


def normalize_rows(rows: list[dict], trace_root: Path) -> tuple[list[dict], list[dict]]:
    normalized: list[dict] = []
    repairs: list[dict] = []
    for original in rows:
        row = dict(original)
        should_recover = (
            row.get("infra_excluded") is False
            and row.get("outcome") in RECOVERABLE_OUTCOMES
            and row.get("survival_ticks") is None
        )
        if should_recover:
            trace = trace_path_for(trace_root, row)
            tick = achieved_tick_from_trace(trace, str(row["outcome"]))
            max_ticks = row.get("max_ticks")
            if type(max_ticks) is not int or max_ticks <= 0 or tick > max_ticks:
                raise ValueError(
                    f"invalid tick horizon for {trace}: {tick!r}/{max_ticks!r}"
                )
            row["survival_ticks"] = tick
            row["survival_fraction"] = tick / max_ticks
            repairs.append({
                "condition_id": row["condition_id"],
                "seed": row["seed"],
                "attempt": row["attempt"],
                "outcome": row["outcome"],
                "survival_ticks": tick,
                "max_ticks": max_ticks,
                "trace": str(trace.relative_to(trace_root)),
                "trace_sha256": sha256(trace),
            })
        normalized.append(row)
    return normalized, repairs


def atomic_write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=path.parent, prefix=f".{path.name}.", delete=False
    ) as handle:
        temporary = Path(handle.name)
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--trace-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    if args.output.resolve() == args.summary.resolve():
        parser.error("--output must differ from the immutable --summary")
    rows = read_jsonl(args.summary)
    normalized, repairs = normalize_rows(rows, args.trace_root)
    unresolved = [
        row for row in normalized
        if row.get("infra_excluded") is False
        and row.get("outcome") in RECOVERABLE_OUTCOMES
        and row.get("survival_ticks") is None
    ]
    if unresolved:
        raise ValueError(f"{len(unresolved)} recoverable rows remain unresolved")

    atomic_write(
        args.output,
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in normalized),
    )
    report = {
        "schema_version": 1,
        "raw_summary": str(args.summary),
        "raw_summary_sha256": sha256(args.summary),
        "normalized_summary": str(args.output),
        "normalized_summary_sha256": sha256(args.output),
        "row_count": len(rows),
        "repair_count": len(repairs),
        "repairs": repairs,
    }
    atomic_write(args.report, json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"normalized {len(rows)} rows; repaired {len(repairs)}")


if __name__ == "__main__":
    main()

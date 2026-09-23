#!/usr/bin/env python3
"""Audit preserved Jev traces and derive a small machine-readable summary.

This deliberately reads trace rows rather than a hand-maintained results table.
It fails closed when the adapter reports an invalid response, a fallback, a
model-version change, a dropped action, or an incomplete probability vector.
It separately reports when the service's typed choice is not the argmax of its
published probability map. That is an upstream semantic contract anomaly, not
an adapter mapping failure: the adapter executes the explicit typed choice.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path


TRACE_NAME_RE = re.compile(
    r"^(?P<condition>.+)_s(?P<seed>\d+)_a(?P<attempt>\d+)\.jsonl(?:\.gz)?$"
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    opener = gzip.open if path.suffix == ".gz" else Path.open
    with opener(path, "rt") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: row is not an object")
            rows.append(row)
    return rows


def audit_trace(path: Path, *, expected_route_mode: str) -> tuple[dict, list[str]]:
    errors: list[str] = []
    semantic_anomalies: list[str] = []
    rows = read_jsonl(path)
    steps = [row for row in rows if row.get("record_type") == "step"]
    judgments = [
        row for row in steps
        if row.get("jev_response_valid") is not None
        or row.get("jev_probabilities") is not None
    ]
    if not judgments:
        errors.append("no Jev judgment rows")

    served_models: set[str] = set()
    retargets = 0
    for index, row in enumerate(judgments, 1):
        prefix = f"judgment {index}"
        if row.get("jev_response_valid") is not True:
            errors.append(f"{prefix}: jev_response_valid is not true")
        for forbidden in ("jev_fallback", "jev_unmappable_choice"):
            if row.get(forbidden):
                errors.append(f"{prefix}: forbidden {forbidden}={row.get(forbidden)!r}")
        if "stallguard" in str(row.get("jev_choice") or ""):
            errors.append(f"{prefix}: stallguard changed the model choice")
        served = row.get("jev_served_model") or row.get("served_model")
        if not isinstance(served, str) or not served:
            errors.append(f"{prefix}: missing exact served model")
        elif served.endswith("-latest"):
            errors.append(f"{prefix}: served model is still a floating alias: {served!r}")
        else:
            served_models.add(served)
        choice = row.get("jev_choice")
        probabilities = row.get("jev_probabilities")
        if not isinstance(probabilities, dict) or choice not in probabilities:
            errors.append(f"{prefix}: choice is absent from probabilities")
        elif probabilities:
            delta = max(probabilities.values()) - probabilities[choice]
            if delta > 1e-6:
                semantic_anomalies.append(
                    f"{prefix}: choice is not a probability argmax (delta={delta})"
                )
            if row.get("jev_choice_argmax_delta") != delta:
                errors.append(f"{prefix}: logged argmax delta is inconsistent")
            expected_match = delta <= 1e-6
            if row.get("jev_choice_matches_argmax") is not expected_match:
                errors.append(f"{prefix}: logged argmax match flag is inconsistent")
        n_options = row.get("n_options")
        n_total = row.get("n_options_total")
        if not isinstance(n_options, int) or n_options < 1:
            errors.append(f"{prefix}: invalid n_options")
        if n_total != n_options:
            errors.append(f"{prefix}: legal action count differs from offered count")
        if isinstance(probabilities, dict) and len(probabilities) != n_options:
            errors.append(f"{prefix}: probability count differs from offered count")
        if row.get("jev_move_retarget") is True:
            retargets += 1
        if row.get("jev_route_retarget_mode") != expected_route_mode:
            errors.append(
                f"{prefix}: route mode {row.get('jev_route_retarget_mode')!r} "
                f"!= expected {expected_route_mode!r}"
            )
        if expected_route_mode == "never" and row.get("jev_move_retarget") is True:
            errors.append(f"{prefix}: route retarget occurred in never mode")

    if len(served_models) > 1:
        errors.append(f"served model changed within trace: {sorted(served_models)}")
    failures = [
        row for row in steps
        if row.get("action_result") in {
            "provider_error", "provider_failure", "infrastructure_error",
            "wall_budget_exhausted",
        }
    ]
    if failures:
        errors.append(f"{len(failures)} provider/infrastructure failure row(s)")

    header = next((row for row in rows if row.get("record_type") == "episode_header"), {})
    max_tick = max((int(row.get("tick_after") or 0) for row in steps), default=0)
    terminal = next((row for row in reversed(steps) if row.get("terminal")), None)
    summary = {
        "trace": str(path),
        "sha256": sha256_file(path),
        "run_id": header.get("run_id") or (steps[0].get("run_id") if steps else None),
        "served_model": next(iter(served_models), None) if len(served_models) == 1 else None,
        "judgments": len(judgments),
        "valid_judgments": sum(row.get("jev_response_valid") is True for row in judgments),
        "move_retargets": retargets,
        "choice_argmax_anomalies": len(semantic_anomalies),
        "choice_argmax_anomaly_details": semantic_anomalies,
        "max_tick": max_tick,
        "terminal_result": terminal.get("action_result") if terminal else None,
        "audit_pass": not errors,
    }
    return summary, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path, help="campaign directory containing traces")
    parser.add_argument("--output", type=Path, default=None,
                        help="audit JSON path (default RUN_DIR/jev_audit.json)")
    parser.add_argument("--csv", type=Path, default=None,
                        help="derived CSV path (default RUN_DIR/jev_trace_summary.csv)")
    parser.add_argument(
        "--expected-route-mode", choices=("never", "legacy-running"),
        default="never",
    )
    args = parser.parse_args()
    run_dir = args.run_dir.resolve()
    run_rows = read_jsonl(run_dir / "summary.jsonl")
    row_by_attempt = {
        (str(row.get("condition_id")), int(row.get("seed")), int(row.get("attempt"))): row
        for row in run_rows
    }
    settled_pairs = {
        (str(row.get("condition_id")), int(row.get("seed")))
        for row in run_rows if not row.get("infra_excluded")
    }
    traces = sorted([*run_dir.rglob("*.jsonl"), *run_dir.rglob("*.jsonl.gz")])
    traces = [path for path in traces if "trace" in path.parts or "traces" in path.parts]
    if not traces:
        print(f"ERROR: no trace JSONL files under {run_dir}")
        return 2

    summaries = []
    all_errors: dict[str, list[str]] = {}
    excluded_attempt_errors: dict[str, list[str]] = {}
    for trace in traces:
        trace_label = str(trace.relative_to(run_dir))
        try:
            summary, errors = audit_trace(
                trace, expected_route_mode=args.expected_route_mode
            )
        except ValueError as exc:
            summary, errors = {"trace": trace_label, "audit_pass": False}, [str(exc)]
        summary["trace"] = trace_label
        match = TRACE_NAME_RE.match(trace.name)
        attempt_key = None
        if match:
            attempt_key = (
                match.group("condition"), int(match.group("seed")),
                int(match.group("attempt")),
            )
        run_row = row_by_attempt.get(attempt_key) if attempt_key else None
        replaced_infra_attempt = bool(
            run_row
            and run_row.get("infra_excluded")
            and (attempt_key[0], attempt_key[1]) in settled_pairs
        )
        summary["accepted_attempt"] = not replaced_infra_attempt
        summaries.append(summary)
        if errors and replaced_infra_attempt:
            excluded_attempt_errors[trace_label] = errors
        elif errors:
            all_errors[trace_label] = errors

    campaign_models = sorted({
        summary["served_model"] for summary in summaries
        if summary.get("served_model") and summary.get("accepted_attempt")
    })
    if len(campaign_models) > 1:
        all_errors["campaign"] = [
            f"served model changed across traces: {campaign_models}"
        ]

    output = (args.output or run_dir / "jev_audit.json").resolve()
    csv_path = (args.csv or run_dir / "jev_trace_summary.csv").resolve()
    report = {
        "schema_version": 1,
        "run_dir": str(run_dir),
        "trace_count": len(traces),
        "accepted_trace_count": sum(
            summary.get("accepted_attempt") is True for summary in summaries
        ),
        "served_models": campaign_models,
        "audit_pass": not all_errors,
        "errors": all_errors,
        "excluded_infra_attempt_errors": excluded_attempt_errors,
        "choice_argmax_anomalies": sum(
            summary.get("choice_argmax_anomalies", 0) for summary in summaries
            if summary.get("accepted_attempt")
        ),
        "traces": summaries,
    }
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    fieldnames = [
        "trace", "sha256", "run_id", "served_model", "judgments",
        "valid_judgments", "move_retargets", "max_tick", "terminal_result",
        "choice_argmax_anomalies", "accepted_attempt", "audit_pass",
    ]
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for summary in summaries:
            writer.writerow({name: summary.get(name) for name in fieldnames})
    print(f"wrote {output}")
    print(f"wrote {csv_path}")
    if all_errors:
        print(f"FAIL: {sum(len(errors) for errors in all_errors.values())} audit error(s)")
        return 1
    anomaly_count = report["choice_argmax_anomalies"]
    print(
        f"PASS: {report['accepted_trace_count']} accepted trace(s), adapter mapping preserved; "
        f"{anomaly_count} Jev choice/argmax semantic anomaly(ies)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

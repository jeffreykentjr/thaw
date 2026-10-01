#!/usr/bin/env python3
"""Read-only P1-P4 source catalog. Indexed paths are not replayed episodes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.seat import replay_session, replay_timeline

PHASE = re.compile(r"^reboot_p([1-4])(?:_|$)")
SUM = re.compile(r"^([0-9a-fA-F]{64})  (.+)$")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _within(path: Path, parent: Path) -> bool:
    return path.is_relative_to(parent)


def _load_identity(path: Path | None) -> dict:
    if path is None:
        return {}
    records = json.loads(path.read_text())
    if not isinstance(records, dict):
        raise ValueError("binary identities must be keyed by batch path")
    return records


def _binary_identity(batch: Path, root: Path, records: dict,
                     manifest_batch_id: str | None) -> tuple[Path | None, str | None, str | None]:
    record = records.get(str(batch.relative_to(root)))
    if record is None:
        return None, None, "original_sim_binary_unidentified"
    try:
        if not isinstance(record, dict):
            return None, None, "binary_identity_invalid"
        binary = Path(record["binary_path"]).resolve()
        evidence = Path(record["evidence_path"]).resolve()
        if not isinstance(record["sha256"], str):
            return None, None, "binary_identity_invalid"
        expected = record["sha256"].lower()
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            return None, None, "binary_identity_invalid"
        if not evidence.is_file() or evidence == binary:
            return None, None, "binary_identity_evidence_missing"
        evidence_json = json.loads(evidence.read_text())
        if (not isinstance(evidence_json, dict)
                or evidence_json.get("batch_id") != (manifest_batch_id or batch.name)
                or evidence_json.get("sim_binary_sha256") != expected):
            return None, None, "binary_identity_evidence_mismatch"
        if not binary.is_file() or sha256(binary) != expected:
            return None, None, "original_sim_binary_missing_or_mismatched"
        return binary, expected, None
    except (KeyError, OSError, ValueError, TypeError, json.JSONDecodeError):
        return None, None, "binary_identity_invalid"


def _checksums(batch: Path) -> tuple[dict[str, dict], list[str]]:
    artifacts: dict[str, dict] = {}
    errors = []
    for number, line in enumerate((batch / "SHA256SUMS").read_text().splitlines(), 1):
        match = SUM.fullmatch(line)
        if not match:
            errors.append(f"checksum_line_invalid:{number}")
            continue
        expected, relative = match.groups()
        path = (batch / relative).resolve()
        if not _within(path, batch.resolve()) or path == batch.resolve():
            errors.append(f"checksum_path_unsafe:{number}")
            continue
        if relative in artifacts:
            errors.append(f"checksum_path_duplicate:{relative}")
            continue
        actual = sha256(path) if path.is_file() else None
        artifacts[relative] = {"path": str(path), "expected_sha256": expected.lower(),
                               "actual_sha256": actual,
                               "status": "missing" if actual is None else
                               ("verified" if actual == expected.lower() else "mismatch")}
    return artifacts, errors


def _is_trace(relative: str) -> bool:
    return "/traces/" in relative and relative.endswith((".jsonl", ".jsonl.gz"))


def _companions(relative: str) -> tuple[str, str]:
    prefix, name = relative.rsplit("/traces/", 1)
    stem = name.removesuffix(".gz").removesuffix(".jsonl")
    return (f"{prefix}/logs/{stem}.log", f"{prefix}/metrics/{stem}.bin")


def _trace_source_reasons(session: replay_session.Session) -> list[str]:
    reasons = []
    header = session.header
    try:
        replay_session.check_replayable(header)
    except replay_session.NotReplayable as error:
        reasons.append(f"replay_source_invalid:{error}")
    if not header.get("config_sha256"):
        reasons.append("config_hash_missing")
    if header.get("seed") is None:
        reasons.append("seed_missing")
    if header.get("trace_schema_version") != 2:
        reasons.append("trace_schema_unsupported")
    if session.landing_mismatches:
        reasons.append("landing_tick_mismatch")
    last = replay_session.final_row(session)
    terminal_score = bool(last and last.get("action_name") == "terminal_state"
                          and session.result and "mode" in session.result)
    if not terminal_score and replay_session.recorded_snapshot(session) is None \
            and session.metrics_path is None:
        reasons.append("terminal_reference_missing")
    return reasons


def catalog(root: Path, *, binary_records: Path | None = None) -> dict:
    root = root.resolve()
    identities = _load_identity(binary_records)
    episodes = []
    batches = []
    coverage = defaultdict(Counter)
    count_fields = ("indexed_trace_paths", "local_trace_files", "verified_trace_files",
                    "replay_source_eligible", "blocked_candidates")
    for checksum_file in sorted(root.glob("reboot_p*/**/SHA256SUMS")):
        batch = checksum_file.parent
        phase_match = PHASE.match(batch.relative_to(root).parts[0])
        if not phase_match:
            continue
        phase = f"P{phase_match.group(1)}"
        manifest_path = batch / "manifest.json"
        manifest = None
        manifest_error = None
        try:
            manifest = replay_timeline.read_source_manifest(manifest_path)
        except (OSError, ValueError, replay_session.NotReplayable):
            manifest_error = "manifest_missing_or_invalid"
        artifacts, checksum_errors = _checksums(batch)
        if "manifest.json" not in artifacts:
            manifest_error = "manifest_unindexed"
        elif artifacts["manifest.json"]["status"] == "mismatch":
            manifest_error = "manifest_hash_mismatch"
        elif artifacts["manifest.json"]["status"] == "missing":
            manifest_error = "manifest_missing_or_invalid"
        binary, binary_sha, binary_error = _binary_identity(
            batch, root, identities, manifest.get("batch_id") if manifest else None)
        runner_commit = ((manifest.get("git") or {}).get("commit")
                         if manifest and manifest_error is None else None)
        manifest_binary_sha = ((manifest.get("runtime") or {}).get("simulator_sha256")
                               if manifest else None)
        manifest_batch_id = manifest.get("batch_id") if manifest else None
        batch_id = str(batch.relative_to(root))
        batches.append({"batch": batch_id, "phase": phase,
                        "manifest": str(manifest_path) if manifest is not None else None,
                        "manifest_batch_id": (manifest_batch_id
                                              if manifest_error is None else None),
                        "manifest_sim_binary_sha256": (manifest_binary_sha
                                                         if manifest_error is None else None),
                        "checksum_index_sha256": sha256(checksum_file),
                        "runner_commit": runner_commit,
                        "artifacts": artifacts, "checksum_errors": checksum_errors,
                        "binary_identity": {"sha256": binary_sha, "error": binary_error}})
        conditions = (set(manifest.get("conditions") or [])
                      if manifest and manifest_error is None else set())
        for condition in conditions:
            coverage[f"{phase}:{condition}"]
        for relative, artifact in artifacts.items():
            if not _is_trace(relative):
                continue
            condition_hint = Path(relative).parts[0]
            condition = condition_hint if condition_hint in conditions else None
            reasons = []
            if manifest_error:
                reasons.append(manifest_error)
            elif not runner_commit:
                reasons.append("runner_commit_missing")
            if not manifest_batch_id or not isinstance(manifest_batch_id, str):
                reasons.append("manifest_batch_id_missing")
            if not manifest_binary_sha:
                reasons.append("manifest_sim_binary_digest_missing")
            elif binary_sha is not None and binary_sha != manifest_binary_sha.lower():
                reasons.append("binary_digest_differs_from_manifest")
            if checksum_errors:
                reasons.append("checksum_index_invalid")
            if artifact["status"] != "verified":
                reasons.append("trace_missing_local" if artifact["status"] == "missing" else "trace_hash_mismatch")
            for companion in _companions(relative):
                if companion in artifacts and artifacts[companion]["status"] != "verified":
                    reasons.append("companion_missing_or_mismatched")
            if binary_error:
                reasons.append(binary_error)
            if condition is None:
                reasons.append("condition_not_in_manifest")
            elif relative != f"{condition}/traces/{Path(relative).name}":
                reasons.append("trace_path_nonstandard")
            seed = None
            if artifact["status"] == "verified":
                try:
                    session = replay_session.load_session(Path(artifact["path"]))
                    seed = session.header.get("seed")
                    for companion_path in (session.result_path, session.metrics_path):
                        if companion_path is not None:
                            companion_rel = str(companion_path.resolve().relative_to(batch.resolve()))
                            if companion_rel not in artifacts:
                                reasons.append("companion_unindexed")
                    if condition and session.header.get("condition_id") != condition:
                        reasons.append("trace_condition_mismatch")
                    run_id = session.header.get("run_id")
                    if (not isinstance(run_id, str) or not manifest_batch_id
                            or not condition or not run_id.startswith(
                                f"{manifest_batch_id}/{condition}/")
                            or run_id == f"{manifest_batch_id}/{condition}/"):
                        reasons.append("trace_run_id_mismatch")
                    source_reasons = _trace_source_reasons(session)
                    reasons.extend(source_reasons)
                    if binary is not None and not source_reasons:
                        replay_timeline.check_eligible(session, binary, binary_sha)
                except (replay_session.NotReplayable, OSError, ValueError, KeyError,
                        TypeError, json.JSONDecodeError) as error:
                    reasons.append(f"replay_source_invalid:{error}")
            status = "replay_source_eligible" if not reasons else "blocked"
            key = f"{phase}:{condition or 'unknown'}"
            coverage[key]["indexed_trace_paths"] += 1
            if artifact["status"] != "missing":
                coverage[key]["local_trace_files"] += 1
            if artifact["status"] == "verified":
                coverage[key]["verified_trace_files"] += 1
            if status == "replay_source_eligible":
                coverage[key]["replay_source_eligible"] += 1
            else:
                coverage[key]["blocked_candidates"] += 1
            episodes.append({"batch": batch_id, "phase": phase, "condition": condition,
                             "condition_hint": condition_hint, "seed": seed,
                             "trace": relative, "trace_status": artifact["status"],
                             "status": status, "reasons": reasons})
    totals = Counter()
    for counts in coverage.values():
        totals.update(counts)
    return {"schema_version": 1, "root": str(root), "batches": batches,
            "episodes": episodes,
            "coverage": {k: {field: v[field] for field in count_fields}
                         for k, v in sorted(coverage.items())},
            "totals": {field: totals[field] for field in count_fields}}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing reboot_p1 through reboot_p4 batches")
    parser.add_argument("--source-binary-records", type=Path,
                        help="JSON map of batch paths to independently recorded binary evidence and local binary")
    parser.add_argument("--out", type=Path, help="JSON report path; stdout if omitted")
    args = parser.parse_args(argv)
    if args.out and _within(args.out.resolve(), args.root.resolve()):
        parser.error("--out must be outside the scanned run directory")
    report = catalog(args.root, binary_records=args.source_binary_records)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

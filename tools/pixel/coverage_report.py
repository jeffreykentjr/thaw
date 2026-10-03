#!/usr/bin/env python3
"""Join P6 source, replay, and verified export reports without guessing identity."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.pixel.lerobot_schema import READABLE_SCHEMA_VERSIONS
from tools.seat.source_catalog import _companions

SHA = re.compile(r"[0-9a-f]{64}")


class CoverageError(ValueError):
    """An input report cannot support a coverage claim."""


def _json_sha(path: Path) -> tuple[dict, str]:
    """Parse and hash one immutable read of a report file."""
    try:
        raw = path.read_bytes()
        value = json.loads(raw)
    except (OSError, ValueError) as exc:
        raise CoverageError(f"cannot read JSON report: {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise CoverageError(f"report must be a JSON object: {path}")
    return value, hashlib.sha256(raw).hexdigest()


def _hex(value: object) -> bool:
    return isinstance(value, str) and SHA.fullmatch(value) is not None


def _replay_match(report: dict, rows: dict, batches: dict) -> tuple[tuple | None, str]:
    source = report.get("source") or {}
    if not isinstance(source, dict):
        return None, "replay_source_identity_mismatch"
    archive = source.get("archive_index") or {}
    if not isinstance(archive, dict):
        return None, "replay_source_identity_mismatch"
    artifacts = archive.get("artifacts") or {}
    if not isinstance(artifacts, dict):
        return None, "replay_source_identity_mismatch"
    trace = artifacts.get("trace") or {}
    if not isinstance(trace, dict):
        return None, "replay_source_identity_mismatch"
    batch_id = archive.get("batch_id")
    relative = trace.get("relative_path")
    if (not isinstance(batch_id, str) or not isinstance(relative, str)
            or "/traces/" not in relative):
        return None, "replay_source_identity_mismatch"
    key = (batch_id, relative)
    row = rows.get(key)
    if row is None:
        return None, "archive_source_not_in_catalog"
    batch = batches[row["batch"]]
    expected = batch["artifacts"].get(relative) or {}
    source_artifacts = source.get("artifacts") or {}
    source_binary = source.get("sim_binary") or {}
    manifest_claim = archive.get("manifest") or {}
    checksums_claim = archive.get("checksums") or {}
    if (not isinstance(source_artifacts, dict) or not isinstance(source_binary, dict)
            or not isinstance(manifest_claim, dict) or not isinstance(checksums_claim, dict)
            or not isinstance(batch.get("runner_commit"), str)
            or not batch["runner_commit"] or not _hex(batch.get("manifest_sim_binary_sha256"))
            or not _hex(batch.get("checksum_index_sha256"))
            or not _hex(row["provenance"]["manifest_sha256"])
            or not _hex(expected.get("expected_sha256"))
            or not _hex(source.get("config_sha256"))
            or type(source.get("tick_rate")) is not int or source["tick_rate"] <= 0
            or (row["provenance"]["config_sha256"] is not None
                and row["provenance"]["config_sha256"] != source.get("config_sha256"))
            or type(report.get("schema_version")) is not int
            or report.get("schema_version") != 1
            or source.get("runner_commit") != batch.get("runner_commit")
            or source_binary.get("sha256") != batch.get("manifest_sim_binary_sha256")
            or manifest_claim.get("sha256") != row["provenance"]["manifest_sha256"]
            or checksums_claim.get("sha256") != batch.get("checksum_index_sha256")
            or trace.get("sha256") != expected.get("expected_sha256")
            or not isinstance(source_artifacts.get("trace"), dict)
            or source_artifacts["trace"].get("sha256") != trace.get("sha256")
            or not isinstance(source_artifacts.get("manifest"), dict)
            or source_artifacts["manifest"].get("sha256") != manifest_claim.get("sha256")
            or report.get("condition") != row["condition"]
            or not isinstance(report.get("seed"), int) or isinstance(report.get("seed"), bool)
            or (row["seed"] is not None and report.get("seed") != row["seed"])):
        return None, "replay_source_identity_mismatch"
    for kind, companion_path in zip(("result", "metrics"), _companions(relative)):
        claimed = artifacts.get(kind)
        if companion_path in batch["artifacts"] and claimed is None:
            return None, "replay_companion_identity_mismatch"
        if claimed is None:
            continue
        if not isinstance(claimed, dict):
            return None, "replay_companion_identity_mismatch"
        indexed = batch["artifacts"].get(claimed.get("relative_path")) or {}
        original = source_artifacts.get(kind) or {}
        if (not isinstance(indexed, dict) or not isinstance(original, dict)
                or (companion_path in batch["artifacts"]
                    and claimed.get("relative_path") != companion_path)
                or not _hex(claimed.get("sha256"))
                or claimed.get("sha256") != indexed.get("expected_sha256")
                or original.get("sha256") != claimed.get("sha256")):
            return None, "replay_companion_identity_mismatch"
    return key, ""


def _reproduced(report: dict) -> bool:
    replays = report.get("replays")
    timeline = report.get("timeline")
    if not isinstance(timeline, list) or not timeline or any(
        not isinstance(row, dict) or not isinstance(row.get("tick"), int)
        or isinstance(row.get("tick"), bool)
        for row in timeline
    ):
        return False
    ticks = [row["tick"] for row in timeline]
    captures = report.get("capture_ticks")
    tick_set = set(ticks)
    if (ticks != list(range(ticks[0], ticks[-1] + 1))
            or not isinstance(captures, list)
            or any(not isinstance(tick, int) or isinstance(tick, bool) for tick in captures)
            or captures != sorted(set(captures))
            or any(tick not in tick_set for tick in captures)):
        return False
    return (report.get("status") == "reproduced" and report.get("passed") is True
            and report.get("timeline_equal") is True
            and report.get("missing_capture_ticks") == []
            and isinstance(replays, list) and len(replays) == 2
            and all(isinstance(item, dict) and item.get("passed") is True for item in replays))


def _export_status(manifest: dict, verification: dict, row: dict,
                   replay: dict, manifest_sha256: str) -> tuple[bool, str, bool, int]:
    lineage = manifest.get("input_lineage") or {}
    frames = manifest.get("uncompressed_frame_sha256")
    artifacts = manifest.get("artifact_sha256")
    if (not isinstance(lineage, dict)
            or manifest.get("schema_version") not in READABLE_SCHEMA_VERSIONS
            or manifest.get("condition_id") != row["condition"]
            or type(manifest.get("seed")) is not int or manifest["seed"] < 0
            or manifest.get("seed") != row["seed"]
            or manifest.get("branch_id") != "source"
            or lineage.get("trace_sha256") != row["provenance"]["trace_sha256"]
            or not _hex(lineage.get("view_report_sha256"))
            or not _hex(lineage.get("viewer_binary_sha256"))
            or not isinstance(frames, list) or not frames
            or not isinstance(artifacts, dict) or not artifacts
            or any(not _hex(value) for value in artifacts.values())):
        return False, "export_manifest_identity_mismatch", False, 0
    run_id = manifest.get("source_run_id")
    prefix = f"{row['manifest_batch_id']}/{row['condition']}/"
    source_run_id = (replay.get("source") or {}).get("run_id")
    if (not isinstance(run_id, str) or not run_id.startswith(prefix)
            or run_id == prefix or not isinstance(source_run_id, str)
            or not source_run_id or run_id != source_run_id):
        return False, "export_run_id_mismatch", False, 0
    if (verification.get("status") != "verified"
            or verification.get("manifest_sha256") != manifest_sha256
            or verification.get("schema_version") != manifest["schema_version"]
            or verification.get("artifact_sha256") != artifacts
            or type(verification.get("frames")) is not int
            or verification.get("frames") != len(frames)
            or type(verification.get("team_size")) is not int
            or verification.get("team_size") != manifest.get("team_size")):
        return False, "export_verification_failed", False, 0
    if not _reproduced(replay):
        return False, "export_source_replay_not_passed", False, 0
    ticks = replay.get("capture_ticks")
    timeline = replay.get("timeline")
    if (not isinstance(ticks, list) or len(ticks) != len(frames)
            or not all(isinstance(tick, int) for tick in ticks)):
        return False, "export_capture_count_mismatch", False, 0
    rate, fps = manifest.get("tick_rate"), manifest.get("fps")
    source_rate = (replay.get("source") or {}).get("tick_rate")
    if (type(rate) is not int or rate <= 0 or type(fps) is not int or fps <= 0
            or type(source_rate) is not int or source_rate <= 0
            or rate != source_rate
            or type(lineage.get("tick_rate")) is not int
            or lineage["tick_rate"] != rate
            or type(lineage.get("fps")) is not int or lineage["fps"] != fps
            or type(manifest.get("team_size")) is not int
            or manifest["team_size"] <= 0
            or rate % fps or ticks != list(range(ticks[0], ticks[-1] + 1, rate // fps))):
        return False, "export_capture_schedule_mismatch", False, 0
    full = ticks[0] == timeline[0].get("tick") and ticks[-1] == timeline[-1].get("tick")
    return True, "", full, len(frames)


def build_coverage(catalog_path: Path, replay_paths: list[Path],
                   export_pairs: list[tuple[Path, Path]]) -> dict:
    """Produce source counts; unmatched evidence stays visible but uncounted."""
    catalog_path = Path(catalog_path)
    catalog, catalog_hash = _json_sha(catalog_path)
    if (type(catalog.get("schema_version")) is not int
            or catalog.get("schema_version") != 1
            or not isinstance(catalog.get("batches"), list)
            or not isinstance(catalog.get("episodes"), list)):
        raise CoverageError("unsupported source catalog schema")
    source_root = catalog.get("root")
    if not isinstance(source_root, str) or not Path(source_root).is_absolute():
        raise CoverageError("source catalog root must be absolute")
    batches = {}
    for batch in catalog.get("batches", []):
        if (not isinstance(batch, dict) or not isinstance(batch.get("batch"), str)
                or not isinstance(batch.get("artifacts"), dict)
                or batch.get("batch") in batches):
            raise CoverageError("duplicate or invalid catalog batch")
        batches[batch["batch"]] = batch
    rows = {}
    for episode in catalog.get("episodes", []):
        if not isinstance(episode, dict) or episode.get("batch") not in batches:
            raise CoverageError("episode has no catalog batch")
        batch = batches[episode["batch"]]
        relative = episode.get("trace")
        if not isinstance(relative, str):
            raise CoverageError("catalog episode trace must be a path")
        if batch.get("manifest_batch_id") is not None and not isinstance(
            batch.get("manifest_batch_id"), str
        ):
            raise CoverageError("catalog manifest batch ID must be a string")
        artifact = batch.get("artifacts", {}).get(relative) or {}
        if not isinstance(artifact, dict):
            raise CoverageError("catalog trace artifact must be an object")
        key = (batch.get("manifest_batch_id"), relative)
        if key in rows:
            raise CoverageError("duplicate catalog source identity")
        row = {
            "batch": episode["batch"], "manifest_batch_id": batch.get("manifest_batch_id"),
            "phase": episode.get("phase"), "condition": episode.get("condition"),
            "seed": episode.get("seed"),
            "seed_source": "catalog" if episode.get("seed") is not None else "unknown",
            "trace": relative, "catalog_status": episode.get("status"),
            "catalog_reasons": episode.get("reasons", []),
            "attempted": False, "reproduced": False, "exported": False,
            "blocked": False, "full_episode_exported": False,
            "replay_reports": [], "exports": [], "blocked_reasons": [], "gaps": [],
            "provenance": {
                "catalog_report_sha256": catalog_hash,
                "checksum_index_sha256": batch.get("checksum_index_sha256"),
                "manifest_sha256": (batch.get("artifacts", {}).get("manifest.json") or {}).get("expected_sha256"),
                "trace_sha256": artifact.get("expected_sha256"),
                "runner_commit": batch.get("runner_commit"),
                "sim_binary_sha256": batch.get("manifest_sim_binary_sha256"),
                "config_sha256": None,
            },
        }
        rows[key] = row
    replay_by_hash = {}
    replay_row_by_hash = {}
    unmatched_replays = []
    for path in replay_paths:
        path = Path(path)
        report, digest = _json_sha(path)
        if digest in replay_by_hash:
            raise CoverageError("duplicate replay report")
        key, reason = _replay_match(report, rows, batches)
        if key is None:
            unmatched_replays.append({"path": str(path), "sha256": digest,
                                      "condition": report.get("condition"),
                                      "seed": report.get("seed"), "reason": reason})
            continue
        row = rows[key]
        if row["seed"] is None:
            row["seed"] = report["seed"]
            row["seed_source"] = "replay_report"
        row["provenance"]["config_sha256"] = report["source"]["config_sha256"]
        passed = _reproduced(report)
        row["attempted"] = True
        row["reproduced"] |= passed
        row["replay_reports"].append({"path": str(path), "sha256": digest,
                                      "status": report.get("status"), "passed": passed,
                                      "snapshotable_ticks": len(report.get("timeline") or [])})
        if not passed:
            row["blocked_reasons"].append("replay_not_reproduced")
        replay_by_hash[digest] = report
        replay_row_by_hash[digest] = key
    unmatched_exports = []
    for manifest_path, verification_path in export_pairs:
        manifest_path, verification_path = Path(manifest_path), Path(verification_path)
        manifest, manifest_hash = _json_sha(manifest_path)
        verification, verification_hash = _json_sha(verification_path)
        lineage = manifest.get("input_lineage") or {}
        source_hash = lineage.get("source_report_sha256") if isinstance(lineage, dict) else None
        if not _hex(source_hash):
            source_hash = None
        key = replay_row_by_hash.get(source_hash)
        if key is None:
            unmatched_exports.append({"manifest": str(manifest_path), "sha256": manifest_hash,
                                      "verification": str(verification_path),
                                      "verification_sha256": verification_hash,
                                      "reason": "export_source_replay_not_matched"})
            continue
        row = rows[key]
        passed, reason, full, frames = _export_status(
            manifest, verification, row, replay_by_hash[source_hash], manifest_hash)
        row["exported"] |= passed
        row["full_episode_exported"] |= passed and full
        row["exports"].append({"manifest": str(manifest_path), "sha256": manifest_hash,
                               "verification": str(verification_path),
                               "verification_sha256": verification_hash,
                               "source_report_sha256": source_hash,
                               "view_report_sha256": lineage.get("view_report_sha256"),
                               "viewer_binary_sha256": lineage.get("viewer_binary_sha256"),
                               "status": "verified" if passed else "blocked",
                               "reason": reason or None, "frames": frames,
                               "temporal_coverage": ("full" if full else "sampled") if passed else None})
        if not passed:
            row["blocked_reasons"].append(reason)
    for row in rows.values():
        if not row["reproduced"] and row["catalog_status"] == "blocked":
            row["blocked_reasons"].extend(row["catalog_reasons"])
        row["blocked_reasons"] = sorted(set(row["blocked_reasons"]))
        row["blocked"] = bool(row["blocked_reasons"])
        if not row["attempted"]:
            row["gaps"].append("replay_not_attempted")
        if row["reproduced"] and not row["exported"]:
            row["gaps"].append("no_verified_export")
        if row["exported"] and not row["full_episode_exported"]:
            row["gaps"].append("full_episode_export_missing")
    ordered = sorted(rows.values(), key=lambda row: (
        row["phase"] or "", row["condition"] or "", -1 if row["seed"] is None else row["seed"],
        row["batch"], row["trace"]))
    counts = defaultdict(lambda: {name: 0 for name in (
        "indexed", "attempted", "reproduced", "exported", "blocked", "full_episode_exported")})
    for row in ordered:
        key = (row["condition"], row["seed"])
        counts[key]["indexed"] += 1
        for name in ("attempted", "reproduced", "exported", "blocked", "full_episode_exported"):
            counts[key][name] += int(row[name])
    by_condition_seed = [{"condition": condition, "seed": seed, **values}
                         for (condition, seed), values in sorted(counts.items(), key=lambda item: (
                             item[0][0] or "", -1 if item[0][1] is None else item[0][1]))]
    totals = {name: sum(group[name] for group in by_condition_seed) for name in (
        "indexed", "attempted", "reproduced", "exported", "blocked", "full_episode_exported")}
    return {"schema_version": 1, "source_root": source_root,
            "catalog_report": {"path": str(catalog_path), "sha256": catalog_hash},
            "episodes": ordered, "by_condition_seed": by_condition_seed,
            "totals": totals, "unmatched_replay_reports": unmatched_replays,
            "unmatched_exports": unmatched_exports}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", required=True, type=Path)
    parser.add_argument("--replay-report", action="append", type=Path, default=[])
    parser.add_argument("--export", action="append", default=[], metavar="MANIFEST=VERIFICATION")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    pairs = []
    for item in args.export:
        left, separator, right = item.partition("=")
        if not separator or not left or not right:
            parser.error("--export must be MANIFEST=VERIFICATION")
        pairs.append((Path(left), Path(right)))
    inputs = [args.catalog, *args.replay_report, *(path for pair in pairs for path in pair)]
    try:
        report = build_coverage(args.catalog, args.replay_report, pairs)
    except CoverageError as exc:
        parser.error(str(exc))
    if args.out and (args.out.resolve() in {path.resolve() for path in inputs}
                     or args.out.resolve().is_relative_to(Path(report["source_root"]).resolve())):
        parser.error("--out must not overwrite an input or write inside the source archive")
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(output)
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

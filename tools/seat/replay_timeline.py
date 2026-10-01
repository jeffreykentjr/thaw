#!/usr/bin/env python3
"""P6.1: verify a recorded session twice and save its snapshot timeline.

The input trace is never modified. The caller asserts a source binary digest
because an archived trace does not identify the exact sim executable by itself.
Matching that assertion to the local executable does not establish that it
was the binary used by the original run.
The output is an intermediate replay bundle, not a seat observation or dataset.
"""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import hashlib
import json
import re
import sys
from tempfile import TemporaryDirectory
from pathlib import Path, PurePosixPath

import msgpack

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.engine.witness import canonical_snapshot
from tools.seat import replay_session as replay


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_manifest(trace: Path) -> Path | None:
    for directory in trace.parents:
        candidate = directory / "manifest.json"
        if candidate.is_file():
            return candidate
        if directory == replay.ROOT:
            break
    return None


def read_source_manifest(manifest: Path | None) -> dict:
    if manifest is None:
        return {}
    data = json.loads(manifest.read_text())
    if not isinstance(data, dict):
        raise replay.NotReplayable("source manifest must be a JSON object")
    for name in ("git", "runtime"):
        if name in data and not isinstance(data[name], dict):
            raise replay.NotReplayable(f"source manifest {name} must be an object")
    commit = (data.get("git") or {}).get("commit")
    if commit is not None and (not isinstance(commit, str) or not commit.strip()):
        raise replay.NotReplayable("source manifest git.commit must be a nonempty string")
    digest = (data.get("runtime") or {}).get("simulator_sha256")
    if digest is not None and (not isinstance(digest, str)
                               or re.fullmatch(r"[0-9a-fA-F]{64}", digest) is None):
        raise replay.NotReplayable("source manifest simulator_sha256 must be SHA-256 hex")
    if "conditions" in data and (not isinstance(data["conditions"], list)
                                 or any(not isinstance(value, str) or not value.strip()
                                        for value in data["conditions"])):
        raise replay.NotReplayable("source manifest conditions must be a list of names")
    return data


def source_provenance(session: replay.Session, binary: Path, manifest: Path | None,
                      runner_commit: str | None, archive_index: dict | None = None) -> dict:
    header = session.header
    artifacts = {"trace": session.trace, "result": session.result_path,
                 "metrics": session.metrics_path, "manifest": manifest}
    manifest_data = read_source_manifest(manifest)
    provenance = {
        "artifacts": {name: {"path": str(path), "sha256": sha256_file(path)}
                      for name, path in artifacts.items() if path is not None},
        "runner_commit": runner_commit or (manifest_data.get("git") or {}).get("commit"),
        "config": header["config"],
        "config_sha256": replay._config_sha256(header["config"]),
        "run_id": header.get("run_id"),
        "seed": header["seed"],
        "clock_mode": header.get("clock_mode"),
        "tick_rate": header.get("tick_rate"),
        "sim_binary": {"path": str(binary), "sha256": sha256_file(binary)},
        "controller_by_seat": {
            "model": header.get("api_model") or header.get("model"),
            "scripted_seats": header.get("scripted_seats") or {},
            "human_seats": header.get("human_seats") or {},
        },
        "trace_schema_version": header.get("trace_schema_version"),
    }
    if archive_index is not None:
        provenance["archive_index"] = archive_index
    return provenance


def verify_archive_index(session: replay.Session, *, manifest: Path,
                         checksums: Path, artifact_prefix: str,
                         source_sim_sha256: str, runner_commit: str) -> dict:
    """Bind flat fetched files to an indexed, hashed source-run manifest."""
    prefix = PurePosixPath(artifact_prefix)
    if (prefix.is_absolute() or not artifact_prefix or
            any(part in (".", "..") for part in prefix.parts)):
        raise replay.NotReplayable("archive artifact prefix is unsafe")
    manifest_data = read_source_manifest(manifest)
    commit = (manifest_data.get("git") or {}).get("commit")
    if not isinstance(commit, str) or not commit.strip() or commit != runner_commit:
        raise replay.NotReplayable("archive manifest runner commit differs")
    digest = (manifest_data.get("runtime") or {}).get("simulator_sha256")
    if (not isinstance(digest, str) or re.fullmatch(r"[0-9a-fA-F]{64}", digest) is None
            or not isinstance(source_sim_sha256, str)
            or digest.lower() != source_sim_sha256.lower()):
        raise replay.NotReplayable("archive manifest sim binary digest differs")
    condition = session.header.get("condition_id")
    batch_id = manifest_data.get("batch_id")
    conditions = manifest_data.get("conditions")
    if (not isinstance(condition, str) or not condition.strip()
            or not isinstance(conditions, list) or condition not in conditions
            or not isinstance(batch_id, str) or not batch_id.strip()
            or not str(session.header.get("run_id", "")).startswith(
                batch_id + "/" + condition + "/")):
        raise replay.NotReplayable("archive manifest batch or condition differs")
    if str(prefix) != condition:
        raise replay.NotReplayable("archive artifact prefix differs from source condition")
    expected = {}
    for number, line in enumerate(checksums.read_text().splitlines(), 1):
        match = re.fullmatch(r"([0-9a-fA-F]{64})  (.+)", line)
        if match is None:
            raise replay.NotReplayable(f"archive checksum line {number} is invalid")
        digest, relative = match.groups()
        path = PurePosixPath(relative)
        if path.is_absolute() or any(part in (".", "..") for part in path.parts):
            raise replay.NotReplayable("archive checksum path is unsafe")
        if relative in expected:
            raise replay.NotReplayable(f"archive checksum path repeats: {relative}")
        expected[relative] = digest.lower()
    manifest_digest = sha256_file(manifest)
    if expected.get("manifest.json") != manifest_digest:
        raise replay.NotReplayable("archive manifest hash differs from checksum index")
    artifacts = {}
    for kind, path in (("trace", session.trace), ("result", session.result_path),
                       ("metrics", session.metrics_path)):
        if path is None:
            continue
        folder = {"trace": "traces", "result": "logs", "metrics": "metrics"}[kind]
        relative = str(prefix / folder / path.name)
        digest = sha256_file(path)
        if expected.get(relative) != digest:
            raise replay.NotReplayable(f"archive {kind} hash differs from checksum index")
        artifacts[kind] = {"relative_path": relative, "sha256": digest}
    return {"manifest": {"path": str(manifest), "sha256": manifest_digest},
            "checksums": {"path": str(checksums), "sha256": sha256_file(checksums)},
            "artifacts": artifacts, "batch_id": batch_id}


def check_eligible(session: replay.Session, binary: Path, expected_binary_sha256: str) -> None:
    replay.check_replayable(session.header)
    if not session.header.get("config_sha256"):
        raise replay.NotReplayable("the source header lacks a config hash")
    if replay._config_sha256(session.header["config"]) is None:
        raise replay.NotReplayable("the source config file is missing")
    if session.header.get("seed") is None:
        raise replay.NotReplayable("the source header lacks a seed")
    if session.header.get("trace_schema_version") != 2:
        raise replay.NotReplayable("the source trace schema is not version 2")
    if session.landing_mismatches:
        raise replay.NotReplayable("the source command rows disagree on landing ticks")
    if not binary.is_file() or not binary.stat().st_mode & 0o111:
        raise replay.NotReplayable(f"the sim binary is missing or not executable: {binary}")
    actual = sha256_file(binary)
    if actual != expected_binary_sha256:
        raise replay.NotReplayable(f"sim binary sha256 {actual} != source {expected_binary_sha256}")
    last = replay.final_row(session)
    terminal_score = bool(last and last.get("action_name") == "terminal_state"
                          and session.result and "mode" in session.result)
    if not terminal_score and replay.recorded_snapshot(session) is None \
            and session.metrics_path is None:
        raise replay.NotReplayable("no terminal score, final snapshot or metrics reference")


def _timeline_run(session: replay.Session, binary: Path, *, capture_ticks: set[int],
                  snapshot_dir: Path | None) -> tuple[dict, list[dict], set[int], list[dict]]:
    timeline = []
    captured = set()
    prior_tick = None
    named_streams = []

    def on_tick(tick: int, snapshot: bytes) -> None:
        nonlocal prior_tick
        if prior_tick is not None and tick != prior_tick + 1:
            raise replay.NotReplayable(f"replay timeline skipped tick {prior_tick + 1}")
        prior_tick = tick
        if not timeline:
            world = msgpack.unpackb(snapshot, raw=False, strict_map_key=False)
            rngs = (world.get("resources") or {}).get("rngs") or {}
            named_streams.extend({"name": stream["name"], "stream_id": stream["stream_id"]}
                                 for stream in rngs.get("streams") or [])
        state = canonical_snapshot(snapshot)
        row = {"tick": tick, "canonical_sha256": hashlib.sha256(state).hexdigest(),
               "raw_sha256": hashlib.sha256(snapshot).hexdigest()}
        timeline.append(row)
        if tick in capture_ticks:
            if snapshot_dir is not None:
                snapshot_dir.mkdir(parents=True, exist_ok=True)
                (snapshot_dir / f"tick_{tick:08d}.msgpack").write_bytes(snapshot)
                (snapshot_dir / f"tick_{tick:08d}.canonical.msgpack").write_bytes(state)
            captured.add(tick)

    report = replay.replay_session(session, sim_binary=str(binary), on_tick=on_tick,
                                   log=lambda *args: None)
    return report, timeline, captured, named_streams


def terminal_republish_only(source: bytes, repeated: bytes, tick: int) -> bool:
    """Compare complete raw worlds after removing only a terminal resend count."""
    first = msgpack.unpackb(source, raw=False, strict_map_key=False)
    second = msgpack.unpackb(repeated, raw=False, strict_map_key=False)
    if not isinstance(first, dict) or not isinstance(second, dict):
        return False
    if first.get("tick") != tick or second.get("tick") != tick:
        return False
    outcomes = [(world.get("resources") or {}).get("episode_outcome")
                for world in (first, second)]
    if any(not isinstance(outcome, dict) for outcome in outcomes):
        return False
    counts = [outcome.pop("republishes", None) for outcome in outcomes]
    return (all(type(count) is int for count in counts)
            and set(counts) == {0, 1} and first == second)


def reproduce(session: replay.Session, *, sim_binary: Path, source_sim_sha256: str,
              source_runner_commit: str | None = None,
              capture_ticks: set[int] | None = None, snapshot_dir: Path | None = None,
              allow_terminal_republish: bool = False,
              source_manifest_path: Path | None = None,
              source_checksums_path: Path | None = None,
              source_artifact_prefix: str | None = None) -> dict:
    """Return a report with two complete, independently replayed state timelines."""
    binary = sim_binary.resolve()
    check_eligible(session, binary, source_sim_sha256)
    requested = set(capture_ticks or ())
    if any(tick < 0 for tick in requested):
        raise ValueError("capture ticks must be nonnegative")
    archive_inputs = (source_manifest_path, source_checksums_path,
                      source_artifact_prefix)
    if any(value is not None for value in archive_inputs) and not all(
            value is not None for value in archive_inputs):
        raise replay.NotReplayable("archive manifest, checksums and artifact prefix must be paired")
    manifest = source_manifest_path or source_manifest(session.trace)
    manifest_data = read_source_manifest(manifest)
    manifest_commit = (manifest_data.get("git") or {}).get("commit")
    if source_runner_commit and manifest_commit and source_runner_commit != manifest_commit:
        raise replay.NotReplayable(
            f"runner commit {source_runner_commit} disagrees with manifest {manifest_commit}")
    runner_commit = manifest_commit or source_runner_commit
    if not runner_commit:
        raise replay.NotReplayable("the source runner commit is unknown")
    archive_index = None
    if source_manifest_path is not None:
        archive_index = verify_archive_index(
            session, manifest=source_manifest_path, checksums=source_checksums_path,
            artifact_prefix=source_artifact_prefix,
            source_sim_sha256=source_sim_sha256, runner_commit=runner_commit)
    provenance = source_provenance(session, binary, manifest, runner_commit,
                                   archive_index)
    first, timeline, captured, named_streams = _timeline_run(
        session, binary, capture_ticks=requested, snapshot_dir=snapshot_dir)
    terminal_tick = timeline[-1]["tick"] if timeline else None
    with TemporaryDirectory() if allow_terminal_republish else nullcontext() as second_dir:
        second, repeated, _, repeated_streams = _timeline_run(
            session, binary,
            capture_ticks={terminal_tick} if allow_terminal_republish and terminal_tick else set(),
            snapshot_dir=Path(second_dir) if second_dir else None)
        mismatched = [left["tick"] for left, right in zip(timeline, repeated)
                      if left != right]
        terminal_transport_difference = bool(
            allow_terminal_republish and mismatched == [terminal_tick]
            and snapshot_dir is not None and terminal_tick in requested
            and first["end"] == second["end"] == {"kind": "terminal", "tick": terminal_tick}
            and terminal_republish_only(
                (snapshot_dir / f"tick_{terminal_tick:08d}.msgpack").read_bytes(),
                (Path(second_dir) / f"tick_{terminal_tick:08d}.msgpack").read_bytes(),
                terminal_tick))
    missing = sorted(requested - captured)
    equal = ([(row["tick"], row["canonical_sha256"]) for row in timeline]
             == [(row["tick"], row["canonical_sha256"]) for row in repeated]
             and named_streams == repeated_streams) or (
                 terminal_transport_difference and len(timeline) == len(repeated)
                 and named_streams == repeated_streams)
    provenance["named_streams"] = named_streams
    return {
        "schema_version": 1,
        "source": provenance,
        "condition": session.header.get("condition_id") or session.header["config"],
        "seed": session.header["seed"],
        "timeline": timeline,
        "capture_ticks": sorted(captured),
        "missing_capture_ticks": missing,
        "replays": [first, second],
        "timeline_equal": equal,
        "raw_snapshot_hashes_equal": timeline == repeated,
        "terminal_transport_difference": terminal_transport_difference,
        "passed": bool(first["passed"] and second["passed"] and equal and not missing),
        "end_tick_snapshot_available": bool(
            timeline and timeline[-1]["tick"] == first["end"]["tick"]),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("trace", type=Path)
    parser.add_argument("--result", type=Path)
    parser.add_argument("--metrics", type=Path)
    parser.add_argument("--sim-binary", required=True, type=Path)
    parser.add_argument("--source-sim-sha256", required=True,
                        help="caller assertion from an independent source-run record; matching "
                             "the local binary alone does not establish source identity")
    parser.add_argument("--source-runner-commit",
                        help="runner commit when the run has no manifest.json")
    parser.add_argument("--source-manifest", type=Path,
                        help="committed manifest for flat archived source files")
    parser.add_argument("--source-checksums", type=Path,
                        help="SHA256SUMS indexing that manifest and source artifacts")
    parser.add_argument("--source-artifact-prefix",
                        help="artifact directory relative to SHA256SUMS, normally the condition")
    parser.add_argument("--capture-ticks", default="", help="comma-separated snapshot ticks")
    parser.add_argument("--allow-terminal-republish", action="store_true",
                        help="allow only an exact terminal resend-counter difference")
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.out_dir.exists():
        parser.error(f"output directory already exists: {args.out_dir}")
    session = None
    try:
        ticks = {int(value) for value in args.capture_ticks.split(",") if value}
        session = replay.load_session(args.trace, result=args.result, metrics=args.metrics)
        check_eligible(session, args.sim_binary.resolve(), args.source_sim_sha256)
        report = reproduce(session, sim_binary=args.sim_binary,
                           source_sim_sha256=args.source_sim_sha256,
                           source_runner_commit=args.source_runner_commit,
                           capture_ticks=ticks, snapshot_dir=args.out_dir / "snapshots",
                           allow_terminal_republish=args.allow_terminal_republish,
                           source_manifest_path=args.source_manifest,
                           source_checksums_path=args.source_checksums,
                           source_artifact_prefix=args.source_artifact_prefix)
    except (replay.NotReplayable, OSError, ValueError, TypeError, KeyError) as exc:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        blocked = {
            "schema_version": 1, "status": "blocked", "trace": str(args.trace),
            "condition": session.header.get("condition_id") if session else None,
            "seed": session.header.get("seed") if session else None,
            "reason": str(exc),
        }
        (args.out_dir / "report.json").write_text(
            json.dumps(blocked, indent=2, sort_keys=True) + "\n")
        print(f"NOT REPLAYABLE {args.trace}: {exc}", file=sys.stderr)
        return 2
    args.out_dir.mkdir(parents=True, exist_ok=True)
    report["status"] = "reproduced" if report["passed"] else "failed"
    (args.out_dir / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    with (args.out_dir / "timeline.jsonl").open("w") as destination:
        for row in report["timeline"]:
            destination.write(json.dumps(row, sort_keys=True) + "\n")
    print(f"{'PASS' if report['passed'] else 'FAIL'}: {len(report['timeline'])} "
          f"snapshotable ticks; {len(report['capture_ticks'])} captured")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Determinism witness: replay every exhaustive schedule and hash the sim state.

Each file episodes/schedules/schedule_<condition>_exhaustive.json names one
condition. The witness replays it with dp_replay at K=1, jitter 0, seed 1 and
the gate divergence policy, the same command as the K=1 certification cell of
tools/experiments/behavior_scripted_ref.py, with its own metrics log per run.
The metrics log is hashed with that script's metrics_hash_nowall: wall-clock
fields dropped, truncated at the survival tick, sha256 over sorted-key JSON
lines. The per-tick metrics record carries base health, thaw progress, fauna
count, accessible nodes, traversable routes, deliveries, active disasters and
each agent's action, position, energy, exposure and corruption state. It does
not carry observations, so perception noise is outside the hash.

That hash misses node quantities, inventories, subsystem buffers, structures,
fauna positions and the final score (econ_m120_1x and econ_m120_b50_1x hash
the same), so each record also carries:

  episode_score_sha256   sha256 of the sim's final EpisodeScore, read from
                         RESULT_JSON (where dp_replay merges it), without the
                         fields in SCORE_EXCLUDED_FIELDS (see there)
  snapshot_mid_*         the tick and canonical hash of a world snapshot
                         (ControlRequest::Snapshot) at max_ticks // 2
  snapshot_final_*       the same at max_ticks - 1, the last tick before the
                         terminal one; after it the manual-step sim publishes
                         its score and exits, so no later snapshot exists. An
                         episode that ends before it records None.

The snapshot hash is sha256 over canonical_snapshot(): the snapshot with
entity ids renumbered as WorldSnapshot::canonical_bytes does in the sim (that
method is not on the wire), the header fields in SNAPSHOT_EXCLUDED_FIELDS
dropped, and maps re-encoded with sorted keys. The raw bytes were identical
across two replays of latshort_1x, and the canonical form keeps the hash about
world state if entity numbering or map order ever differ between processes.

--check compares these fields only when both the baseline and the replay
have them, so baseline_bevy018.json (recorded before Snapshot existed) stays
comparable on the metrics hash alone. Taking the snapshots does not change the
metrics hash.

dp_replay sends an action on the PUSH socket and then asks for a tick on the
control socket. The two travel on separate connections, and before issue #292
was fixed an action still in flight under CPU load could land one tick late.
The bridge now puts the number of actions it has sent on every advance_ticks
request, and the sim reads that many before it runs the tick, so replays of
one binary agree. A sim older than that fix ignores the count and can still
race. So:

  --record OUT.json     replays everything twice in parallel and keeps a
                        condition's result only when the two replays agree;
                        with --retries N it re-runs a disagreeing condition
                        alone up to N times until two replays agree
  --check BASELINE.json replays in parallel; exit 1 listing every condition
                        that differs from the baseline. With --retries N it
                        first re-runs each differing condition alone up to N
                        times

--retries defaults to 0: a disagreement is a finding, not noise to retry away.
Pass --retries only for a sim binary older than the fix. Every retry is
reported on stderr as a WARNING, whether or not it then matched.

A P3 fauna member has no schedule of its own: the DP has no fauna model and
certifies the member's economy through its fauna-free twin
(docs/reboot/p3_design.md section 13, decision 9). --replay-schedule-of
member=twin[,member=twin...] replays the twin's exhaustive schedule, with the
twin's overrun tolerance, on the member's config. The member must differ from
the twin only in the fauna block's schedule fields and the perception fields
(REPLAY_ALLOWED_DIFFERENCES); any other difference is refused, so the option
cannot pass off another economy's certificate. The replay runs with the
divergence policy "report": a schedule planned without the leviathan may lose
on the member, and the record is about determinism, not a win. Each such
record carries replay_schedule_of, and --check reads it from the baseline.

Usage:
  .venv/bin/python tools/engine/witness.py --record docs/reboot/witness/x.json
  .venv/bin/python tools/engine/witness.py \\
      --check docs/reboot/witness/baseline_bevy018.json \\
      --conditions latstress_1x,latshort_1x --sim-binary target/debug/thaw-sim
  .venv/bin/python tools/engine/witness.py \\
      --check docs/reboot/witness/bevy019_full.json \\
      --conditions latstress_1x,latshort_1x --sim-binary target/debug/thaw-sim
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import msgpack

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tools.experiments.run_level_matrix as rlm  # noqa: E402
from tools.experiments.behavior_scripted_ref import (  # noqa: E402
    build_command,
    metrics_hash_nowall,
)

SCHEDULE_DIR = ROOT / "episodes" / "schedules"
SCHEDULE_RE = re.compile(r"^schedule_(?P<condition>.+)_exhaustive\.json$")
DEFAULT_SIM_BINARY = ROOT / "target" / "release" / "thaw-sim"
SEED = 1
# 2 adds the score and snapshot fields; a version 1 file has none of them.
FORMAT_VERSION = 2
# The fields a check compares. Everything else in a record is provenance.
COMPARED_FIELDS = ("outcome", "survival_ticks", "metrics_sha256_nowall",
                   "metrics_records_hashed")
# Compared only when both records have them (a format 1 file has none).
OPTIONAL_COMPARED_FIELDS = (
    "episode_score_sha256",
    "snapshot_mid_tick", "snapshot_mid_sha256",
    "snapshot_final_tick", "snapshot_final_sha256",
)
# The fields of the sim's EpisodeScore (thaw-sim/src/scoring/mod.rs).
EPISODE_SCORE_FIELDS = (
    "outcome", "mode", "survival_ticks", "extraction_completion",
    "peak_throughput", "mean_throughput", "throughput_stability",
    "total_messages_sent", "total_energy_spent", "communication_efficiency",
    "energy_efficiency", "action_staleness_mean", "decision_latency_p50",
    "decision_latency_p95", "decision_latency_p99", "adaptation_events",
    "corruption_events", "scenario_results",
)
# Left out of episode_score_sha256: the timing-derived fields, which
# behavior_scripted_ref.result_hash also drops. They measure how many ticks
# old each agent's action was (staleness, and latency as staleness times the
# tick length), a timing proxy rather than world state. The harness fields
# RESULT_JSON adds around the score (steps, rewards, the gate block with its
# host-dependent missed_boundary_redraws, tick_rate and the like) are not in
# EPISODE_SCORE_FIELDS, so they are out as well.
SCORE_EXCLUDED_FIELDS = (
    "action_staleness_mean", "decision_latency_p50", "decision_latency_p95",
    "decision_latency_p99",
)
# Snapshot header fields left out of the canonical form: they describe the
# build that wrote it, not the world. protocol_version changes with every
# thaw-protocol release, format_version with the snapshot layout, and
# config_fingerprint hashes the canonical JSON form of the resolved config,
# which changes when a config field is added even though the world does not.
SNAPSHOT_EXCLUDED_FIELDS = ("format_version", "protocol_version",
                            "config_fingerprint")
# Shape order of WorldSnapshot::canonical_bytes (Shape::ALL), by list name.
SNAPSHOT_SHAPE_LISTS = (
    "zones", "routes", "agents", "acting_agents", "resource_nodes",
    "outposts", "outposts_with_depot", "fauna", "repellable_fauna",
    "structures", "field_stations",
)


# The only paths in which a --replay-schedule-of member may differ from its
# twin: the P3 direct trigger and stalker fields, the fog fields, and the P4
# corruption blocks (docs/reboot/p4_design.md section 5.2).
REPLAY_ALLOWED_DIFFERENCES = (
    "$.fauna.natural_spawns", "$.fauna.schedule", "$.fauna.schedule_draw",
    "$.fauna.stalker_stationary_threshold", "$.fauna.stalker_strike_damage",
    "$.agents.perception_range", "$.agents.perception_noise_range",
    "$.corruption.schedule", "$.corruption.schedule_draw", "$.corruption.program",
    "$.corruption.quarantine",
)


def parse_replay_schedule_of(spec: str | None) -> dict[str, str]:
    """member=twin pairs, comma or space separated."""
    mapping: dict[str, str] = {}
    if not spec:
        return mapping
    for token in re.split(r"[,\s]+", spec):
        if not token:
            continue
        member, sep, twin = token.partition("=")
        if not sep or not member or not twin:
            raise ValueError(f"--replay-schedule-of wants member=twin, got {token!r}")
        if member in mapping and mapping[member] != twin:
            raise ValueError(f"{member} is given two twins")
        mapping[member] = twin
    return mapping


def replay_twin_differences(member: str, twin: str) -> list[str]:
    """How member's config differs from twin's outside the allowed paths;
    empty when the member may replay the twin's schedule."""
    import tomllib

    from tools.levels.phase3_axis_configs import structural_differences

    def load(name):
        with (ROOT / "episodes" / f"{name}.toml").open("rb") as handle:
            return tomllib.load(handle)

    differences = structural_differences(load(twin), load(member))
    return [
        d for d in differences
        if not any(d.startswith(allowed + ":") or d.startswith(allowed + ".")
                   or d.startswith(allowed + "[")
                   for allowed in REPLAY_ALLOWED_DIFFERENCES)
    ]


def discover_conditions(schedule_dir: Path = SCHEDULE_DIR) -> list[str]:
    """Condition names of every exhaustive schedule, sorted."""
    names = []
    for path in schedule_dir.iterdir():
        match = SCHEDULE_RE.match(path.name)
        if match:
            names.append(match.group("condition"))
    return sorted(names)


def witness_cell(condition: str) -> dict:
    """The K=1 dp_replay cell behavior_scripted_ref uses for certification."""
    expected = SCHEDULE_DIR / f"schedule_{condition}_exhaustive.json"
    if rlm.schedule_path(condition) != expected.resolve():
        raise ValueError(
            f"{condition}: the runner resolves its schedule to "
            f"{rlm.schedule_path(condition)}, not {expected}"
        )
    return {
        "controller": "dp_replay",
        "config": condition,
        "interval_k": 1,
        "jitter_cv": 0.0,
    }


def score_hash(result) -> str | None:
    """sha256 of the EpisodeScore fields of a RESULT_JSON, without
    SCORE_EXCLUDED_FIELDS, as sorted-key JSON. None when the result carries
    no score (the episode never reached its terminal tick)."""
    if not isinstance(result, dict) or "mode" not in result:
        return None
    score = {
        field: result.get(field)
        for field in EPISODE_SCORE_FIELDS
        if field not in SCORE_EXCLUDED_FIELDS
    }
    return hashlib.sha256(json.dumps(score, sort_keys=True).encode()).hexdigest()


def _sorted_maps(value):
    """value with every map's keys in a fixed order, recursively."""
    if isinstance(value, dict):
        return {
            key: _sorted_maps(value[key])
            for key in sorted(value, key=lambda k: (type(k).__name__, repr(k)))
        }
    if isinstance(value, list):
        return [_sorted_maps(item) for item in value]
    return value


def canonical_snapshot(snapshot: bytes) -> bytes:
    """A world snapshot in a form that depends on the world state only.

    Mirrors WorldSnapshot::canonical_bytes: every saved entity id becomes its
    position in the snapshot (shape order, then row order), and the entity
    references (an acting agent's OngoingAction target, a fauna target) are
    mapped the same way, references to entities outside the snapshot being
    numbered after the saved ones in the order they appear. Then the
    SNAPSHOT_EXCLUDED_FIELDS are dropped and the result is msgpack with
    sorted map keys."""
    world = msgpack.unpackb(snapshot, raw=False, strict_map_key=False)
    entities = world.get("entities") or {}
    ordinal: dict[int, int] = {}
    for name in SNAPSHOT_SHAPE_LISTS:
        for saved in entities.get(name) or []:
            saved["entity"] = ordinal.setdefault(saved["entity"], len(ordinal))

    def renumber(target):
        if target is None:
            return None
        return ordinal.setdefault(target, len(ordinal))

    for saved in entities.get("acting_agents") or []:
        action = saved["components"][1]
        action["target_entity"] = renumber(action.get("target_entity"))
    for saved in entities.get("fauna") or []:
        saved["components"]["target"] = renumber(saved["components"].get("target"))
    for saved in entities.get("repellable_fauna") or []:
        fauna = saved["components"][0]
        fauna["target"] = renumber(fauna.get("target"))
    kept = {k: v for k, v in world.items() if k not in SNAPSHOT_EXCLUDED_FIELDS}
    return msgpack.packb(_sorted_maps(kept), use_bin_type=True)


def snapshot_record(path: Path) -> tuple[int | None, str | None]:
    """(tick, sha256 of the canonical form) of a snapshot file, or
    (None, None) when the run never wrote it."""
    if not path.is_file():
        return None, None
    snapshot = path.read_bytes()
    tick = msgpack.unpackb(snapshot, raw=False, strict_map_key=False)["tick"]
    return int(tick), hashlib.sha256(canonical_snapshot(snapshot)).hexdigest()


def snapshot_ticks(condition: str) -> tuple[int, int]:
    """(mid-episode tick, last tick before the terminal one) of a condition."""
    max_ticks = rlm.read_config_meta(condition)["max_ticks"]
    return max_ticks // 2, max_ticks - 1


def display_command(cmd: list[str]) -> str:
    """The command as recorded: interpreter as `python`, paths repo-relative."""
    return " ".join(["python", *cmd[1:]]).replace(str(ROOT) + "/", "")


def replay_command(member: str, twin: str) -> list[str]:
    """The twin's K=1 witness command on the member's config, with the
    twin's schedule and overrun tolerance and the report divergence
    policy."""
    problems = replay_twin_differences(member, twin)
    if problems:
        raise ValueError(
            f"{member} may not replay {twin}'s schedule: its economy differs "
            f"({'; '.join(problems[:5])})"
        )
    cmd = build_command(witness_cell(twin), SEED)
    cmd[cmd.index("--config") + 1] = member
    cmd[cmd.index("--divergence-policy") + 1] = "report"
    return cmd


def run_condition(condition: str, simulator: Path, scratch: Path,
                  timeout: float, replay_of: str | None = None) -> dict:
    """Replay one condition and return its witness record. With replay_of,
    the condition is a fauna member replaying that twin's schedule."""
    if replay_of is None:
        cmd = build_command(witness_cell(condition), SEED)
    else:
        cmd = replay_command(condition, replay_of)
    mid_tick, final_tick = snapshot_ticks(condition)
    mid_path = scratch / f"{condition}.mid.snapshot"
    final_path = scratch / f"{condition}.final.snapshot"
    for path in (mid_path, final_path):
        path.unlink(missing_ok=True)
    cmd += ["--snapshot-at-tick", str(mid_tick), "--snapshot-out", str(mid_path),
            "--snapshot-at-tick", str(final_tick), "--snapshot-out", str(final_path)]
    metrics_path = scratch / f"{condition}.bin"
    output, returncode, timed_out, wall = rlm.run_controller(
        cmd, simulator, f"witness_{condition}", timeout,
        metrics_path=metrics_path,
    )
    (scratch / f"{condition}.log").write_text(output)
    result, parse_error = rlm.parse_result(output)
    survival = rlm.survival_ticks_of(result)
    digest, hashed, total = metrics_hash_nowall(metrics_path, up_to_tick=survival)
    snapshot_mid_tick, snapshot_mid_sha256 = snapshot_record(mid_path)
    snapshot_final_tick, snapshot_final_sha256 = snapshot_record(final_path)
    outcome = result.get("outcome") if isinstance(result, dict) else None
    if timed_out:
        outcome = "timeout"
    elif outcome is None:
        outcome = f"no_result (exit {returncode}: {parse_error})"
    record = {
        "condition": condition,
        "command": display_command(cmd),
        "outcome": outcome,
        "survival_ticks": survival,
        "metrics_sha256_nowall": digest,
        "metrics_records_hashed": hashed,
        "metrics_records_total": total,
        "episode_score_sha256": score_hash(result),
        "snapshot_mid_tick": snapshot_mid_tick,
        "snapshot_mid_sha256": snapshot_mid_sha256,
        "snapshot_final_tick": snapshot_final_tick,
        "snapshot_final_sha256": snapshot_final_sha256,
        "returncode": returncode,
        "wall_seconds": round(wall, 1),
    }
    if replay_of is not None:
        record["replay_schedule_of"] = replay_of
    return record


def run_all(conditions: list[str], simulator: Path, workers: int,
            timeout: float, scratch: Path,
            replay_of: dict[str, str] | None = None) -> dict[str, dict]:
    """Replay the conditions in parallel, logs and metrics under scratch."""
    started = time.monotonic()
    scratch.mkdir(parents=True, exist_ok=True)
    replay_of = replay_of or {}

    def work(condition):
        record = run_condition(condition, simulator, scratch, timeout,
                               replay_of.get(condition))
        print(f"  {condition:28s} outcome={record['outcome']} "
              f"survival={record['survival_ticks']} "
              f"hash={str(record['metrics_sha256_nowall'])[:16]} "
              f"wall={record['wall_seconds']}s", flush=True)
        return record

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        records = list(pool.map(work, conditions))
    print(f"replayed {len(records)} conditions in "
          f"{time.monotonic() - started:.0f}s", flush=True)
    return {record["condition"]: record for record in records}


def compared_fields(a: dict, b: dict) -> tuple:
    """COMPARED_FIELDS, plus each optional field both records have."""
    return COMPARED_FIELDS + tuple(
        field for field in OPTIONAL_COMPARED_FIELDS if field in a and field in b
    )


def result_key(record: dict) -> tuple:
    fields = COMPARED_FIELDS + tuple(
        f for f in OPTIONAL_COMPARED_FIELDS if f in record
    )
    return tuple((field, record.get(field)) for field in fields)


def agreed(attempts: list[dict]) -> dict | None:
    """The first attempt whose compared fields another attempt repeats, or
    None when no two attempts agree."""
    for i, record in enumerate(attempts):
        if any(result_key(record) == result_key(other)
               for other in attempts[i + 1:]):
            return record
    return None


def compare(baseline: dict[str, dict], observed: dict[str, dict]) -> list[str]:
    """One line per condition whose compared fields differ, or that is
    present on one side only. Empty when everything matches."""
    problems = []
    for condition in sorted(set(baseline) | set(observed)):
        if condition not in observed:
            problems.append(f"{condition}: in the baseline, not replayed")
            continue
        if condition not in baseline:
            problems.append(f"{condition}: replayed, not in the baseline")
            continue
        diffs = [
            f"{field} {baseline[condition].get(field)!r} -> "
            f"{observed[condition].get(field)!r}"
            for field in compared_fields(baseline[condition], observed[condition])
            if baseline[condition].get(field) != observed[condition].get(field)
        ]
        if diffs:
            problems.append(f"{condition}: " + "; ".join(diffs))
    return problems


def source_info() -> dict:
    def out(*args):
        try:
            return subprocess.check_output(
                ["git", "-C", str(ROOT), *args], text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    return {
        "commit": out("rev-parse", "HEAD"),
        "sim_source_commit": out(
            "log", "-1", "--format=%H", "HEAD", "--",
            "thaw-sim", "thaw-protocol", "Cargo.toml", "Cargo.lock",
        ),
        "sim_source_dirty": bool(out("status", "--porcelain", "--", "thaw-sim",
                                     "thaw-protocol", "Cargo.toml",
                                     "Cargo.lock")),
    }


def rerun_alone(condition: str, simulator: Path, timeout: float,
                scratch: Path, attempt: int,
                replay_of: dict[str, str] | None = None) -> dict:
    """One more replay of one condition with nothing else running."""
    print(f"WARNING: re-running {condition} alone (replay {attempt})",
          file=sys.stderr, flush=True)
    return run_all([condition], simulator, 1, timeout,
                   scratch / f"attempt{attempt}", replay_of)[condition]


def record_mode(args, selected, simulator, scratch) -> int:
    """Replay everything twice; keep a result only when two replays agree."""
    attempts = {c: [] for c in selected}
    for attempt in (1, 2):
        replayed = run_all(selected, simulator, args.workers,
                           args.timeout_seconds, scratch / f"attempt{attempt}",
                           args.replay_of)
        for condition, record in replayed.items():
            attempts[condition].append(record)
    settled = {}
    for condition in selected:
        record = agreed(attempts[condition])
        while record is None and len(attempts[condition]) < 2 + args.retries:
            attempts[condition].append(rerun_alone(
                condition, simulator, args.timeout_seconds, scratch,
                len(attempts[condition]) + 1, args.replay_of))
            record = agreed(attempts[condition])
        if record is None:
            print(f"error: {condition}: no two of "
                  f"{len(attempts[condition])} replays agree", file=sys.stderr)
            return 1
        record = {k: v for k, v in record.items() if k != "wall_seconds"}
        record["replays"] = len(attempts[condition])
        record["replays_agreeing"] = sum(
            result_key(r) == result_key(record) for r in attempts[condition])
        settled[condition] = record
    payload = {
        "format_version": FORMAT_VERSION,
        "created_utc": rlm.utc_now(),
        "sim_binary": str(simulator.relative_to(ROOT))
        if simulator.is_relative_to(ROOT) else str(simulator),
        "sim_binary_sha256": rlm.sha256_file(simulator),
        "source": source_info(),
        "platform": {
            "system": platform.system(),
            "machine": platform.machine(),
            "python": sys.version.split()[0],
        },
        "seed": SEED,
        "score_excluded_fields": list(SCORE_EXCLUDED_FIELDS),
        "snapshot_excluded_fields": list(SNAPSHOT_EXCLUDED_FIELDS),
        "conditions": dict(sorted(settled.items())),
    }
    args.record.parent.mkdir(parents=True, exist_ok=True)
    args.record.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"recorded {args.record}")
    unsettled = [c for c, r in settled.items() if r["replays_agreeing"] < r["replays"]]
    if unsettled:
        print(f"WARNING: replays disagreed before settling for {unsettled}. "
              "With a sim that has the issue #292 fix this is "
              "nondeterminism, not the dispatch race.", file=sys.stderr)
    failed = [c for c, r in settled.items()
              if r["metrics_sha256_nowall"] is None or r["returncode"] != 0
              or r["episode_score_sha256"] is None]
    if failed:
        print(f"warning: no clean result for {failed}", file=sys.stderr)
        return 1
    return 0


def check_mode(args, baseline, selected, simulator, scratch) -> int:
    """Replay in parallel; re-run each mismatch alone up to --retries times."""
    observed = run_all(selected, simulator, args.workers, args.timeout_seconds,
                       scratch / "attempt1", args.replay_of)
    replays = {}
    for condition in selected:
        count = 1
        while (compare({condition: baseline[condition]},
                       {condition: observed[condition]})
               and count < 1 + args.retries):
            count += 1
            observed[condition] = rerun_alone(
                condition, simulator, args.timeout_seconds, scratch, count,
                args.replay_of)
        if count > 1:
            replays[condition] = count
    problems = compare(baseline, observed)
    failed = {p.split(":", 1)[0] for p in problems}
    for condition, count in sorted(replays.items()):
        verdict = "never matched" if condition in failed else "matched"
        print(f"WARNING: {condition} {verdict} in {count} replays: the "
              "parallel replay differed from the baseline. With a sim that "
              "has the issue #292 fix this is nondeterminism, not the "
              "dispatch race.", file=sys.stderr)
    if problems:
        print(f"witness check FAILED against {args.check}:", file=sys.stderr)
        for line in problems:
            print(f"  {line}", file=sys.stderr)
        return 1
    print(f"witness check passed: {len(observed)} conditions match {args.check}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--record", type=Path, metavar="OUT.json")
    mode.add_argument("--check", type=Path, metavar="BASELINE.json")
    parser.add_argument("--sim-binary", type=Path, default=DEFAULT_SIM_BINARY)
    parser.add_argument("--conditions", default=None,
                        help="Comma or space list of conditions (default: all "
                        "exhaustive schedules for --record, every baseline "
                        "condition for --check).")
    parser.add_argument("--workers", type=int,
                        default=max(1, (os.cpu_count() or 2) // 2))
    parser.add_argument("--retries", type=int, default=0,
                        help="Replays of one condition alone when the parallel "
                        "replay differs from the baseline (check) or the two "
                        "parallel replays disagree (record). Default 0: since "
                        "issue #292 was fixed replays agree, so a difference "
                        "fails at once. Use it only for an older sim binary; "
                        "every retry is logged as a WARNING.")
    parser.add_argument("--timeout-seconds", type=float, default=1800.0)
    parser.add_argument("--keep-scratch", type=Path, default=None,
                        help="Keep the metrics logs and agent logs here.")
    parser.add_argument("--replay-schedule-of", default=None,
                        metavar="MEMBER=TWIN[,MEMBER=TWIN...]",
                        help="Replay each fauna member on its twin's exhaustive "
                        "schedule (P3 decision 9). The member's economy must "
                        "equal the twin's. --check reads the pairs from the "
                        "baseline's replay_schedule_of fields.")
    return parser


def parse_conditions(spec: str | None) -> list[str] | None:
    if spec is None:
        return None
    return [c for c in re.split(r"[,\s]+", spec) if c]


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    simulator = args.sim_binary.resolve()
    if not simulator.is_file() or not os.access(simulator, os.X_OK):
        parser.error(f"simulator not executable: {simulator}")
    if args.retries < 0:
        parser.error("--retries must be >= 0")
    known = discover_conditions()
    selected = parse_conditions(args.conditions)
    try:
        args.replay_of = parse_replay_schedule_of(args.replay_schedule_of)
    except ValueError as exc:
        parser.error(str(exc))
    baseline = None
    if args.check:
        baseline = json.loads(args.check.read_text())["conditions"]
        if selected is None:
            selected = sorted(baseline)
        missing = [c for c in selected if c not in baseline]
        if missing:
            parser.error(f"not in the baseline: {missing}")
        baseline = {c: baseline[c] for c in selected}
        for condition, record in baseline.items():
            twin = record.get("replay_schedule_of")
            if twin is not None:
                if args.replay_of.get(condition, twin) != twin:
                    parser.error(f"{condition} replays {twin} in the baseline")
                args.replay_of[condition] = twin
    elif selected is None:
        selected = known
    unknown_twins = [t for t in args.replay_of.values() if t not in known]
    if unknown_twins:
        parser.error(f"no exhaustive schedule for twins {unknown_twins}")
    for member, twin in args.replay_of.items():
        if not (ROOT / "episodes" / f"{member}.toml").is_file():
            parser.error(f"no episode config for {member}")
        problems = replay_twin_differences(member, twin)
        if problems:
            parser.error(f"{member} may not replay {twin}'s schedule: its economy "
                         f"differs ({'; '.join(problems[:5])})")
    unknown = [c for c in selected if c not in known and c not in args.replay_of]
    if unknown:
        parser.error(f"no exhaustive schedule for {unknown}; known {known}")

    print(f"witness: {len(selected)} conditions, binary {simulator}, "
          f"workers {args.workers}", flush=True)
    with tempfile.TemporaryDirectory(prefix="thaw-witness-") as tmp:
        scratch = args.keep_scratch.resolve() if args.keep_scratch else Path(tmp)
        if args.record:
            return record_mode(args, selected, simulator, scratch)
        return check_mode(args, baseline, selected, simulator, scratch)


if __name__ == "__main__":
    sys.exit(main())

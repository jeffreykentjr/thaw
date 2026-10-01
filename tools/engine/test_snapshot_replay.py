"""Snapshot and restore against the real sim binary, in a fresh process.

The live tests replay a condition's exhaustive schedule with dp_replay at
K=1 (the witness command), take a world snapshot mid-episode and log every
dispatch. Then a fresh sim process restores the snapshot and receives the
logged dispatches from the snapshot tick on. The metrics records after the
snapshot tick must hash the same in both runs, and the snapshotted run must
still match the witness baseline over the whole episode.

    python -m pytest tools/engine/test_snapshot_replay.py -q

The 18000-tick condition takes about two minutes in release and runs only
with THAW_SLOW_TESTS=1. The binary is THAW_SIM_BINARY, else
target/release/thaw-sim, else target/debug/thaw-sim.
"""

from __future__ import annotations

import json
import os
import struct
import sys
import time
from pathlib import Path

import msgpack
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tools.experiments.run_level_matrix as rlm  # noqa: E402
from tools.engine import snapshot, witness  # noqa: E402
from tools.experiments.behavior_scripted_ref import metrics_hash_nowall  # noqa: E402

BASELINE = ROOT / "docs" / "reboot" / "witness" / "baseline_bevy018.json"


def sim_binary() -> Path | None:
    explicit = os.environ.get("THAW_SIM_BINARY")
    candidates = [Path(explicit)] if explicit else [
        ROOT / "target" / "release" / "thaw-sim",
        ROOT / "target" / "debug" / "thaw-sim",
    ]
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return path.resolve()
    return None


# -- Pure helpers --


def write_metrics(path: Path, records: list[dict]) -> None:
    with path.open("wb") as handle:
        for record in records:
            payload = msgpack.packb(record)
            handle.write(struct.pack("<I", len(payload)))
            handle.write(payload)


def test_metrics_hash_between_matches_the_witness_hash(tmp_path):
    path = tmp_path / "m.bin"
    records = [
        {"tick": t, "wall_time_ms": 7 * t, "decision_latency_us": 3,
         "base_health": 1.0 - t / 100}
        for t in range(1, 11)
    ]
    write_metrics(path, records)
    whole, count, _ = metrics_hash_nowall(path, up_to_tick=8)
    assert snapshot.metrics_hash_between(path, 0, 8) == (whole, count)
    tail = tmp_path / "tail.bin"
    write_metrics(tail, [dict(r, wall_time_ms=0) for r in records[4:]])
    assert snapshot.metrics_hash_between(path, 4, 8) == \
        snapshot.metrics_hash_between(tail, 0, 8)
    assert snapshot.metrics_hash_between(path, 4, 8)[1] == 4


def test_load_dispatches_reads_payload_and_tick(tmp_path):
    log = tmp_path / "actions.jsonl"
    rows = [
        {"step": 1, "agent_id": 0, "tick": 1, "dispatch_tick": 1,
         "payload": {"Move": {"target": {"x": 1.0, "y": 2.0}}}},
        {"step": 2, "agent_id": 1, "tick": 2, "dispatch_tick": 2,
         "payload": {"Gather": {"resource_node": 9}}},
    ]
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    assert snapshot.load_dispatches(log) == [
        (1, 0, {"Move": {"target": {"x": 1.0, "y": 2.0}}}),
        (2, 1, {"Gather": {"resource_node": 9}}),
    ]
    log.write_text(json.dumps({"step": 1, "agent_id": 0, "tick": 1}) + "\n")
    with pytest.raises(ValueError):
        snapshot.load_dispatches(log)


def test_snapshot_header_reads_the_sim_layout():
    world = {
        "format_version": 1, "protocol_version": "0.5.0",
        "config_fingerprint": 0xABCDEF, "seed": 1, "tick": 1500,
        "archetype_order": ["Zone", "Route", "Agent"],
        "resources": {},
        "entities": {"zones": [{}, {}], "agents": [{}]},
    }
    header = snapshot.snapshot_header(msgpack.packb(world))
    assert header["tick"] == 1500
    assert header["config_fingerprint"] == "0x0000000000abcdef"
    assert header["entities"] == {"zones": 2, "agents": 1}


def test_dp_replay_snapshot_flags_go_together():
    sys.path.insert(0, str(ROOT / "tools" / "baselines"))
    import dp_replay_agent

    with pytest.raises(ValueError, match="go together"):
        dp_replay_agent.run("latstress_1x", 60, 10, snapshot_at_tick=5)
    with pytest.raises(ValueError, match="--synchronous"):
        dp_replay_agent.run("latstress_1x", 60, 10, snapshot_at_tick=5,
                            snapshot_out="x.bin")
    with pytest.raises(ValueError, match="go together"):
        dp_replay_agent.run("latstress_1x", 60, 10, snapshot_at_tick=[5, 9],
                            snapshot_out=["x.bin"], synchronous=True)


def test_dp_replay_snapshot_requests_pair_ticks_with_paths():
    sys.path.insert(0, str(ROOT / "tools" / "baselines"))
    import dp_replay_agent

    assert dp_replay_agent.snapshot_requests(None, None) == []
    assert dp_replay_agent.snapshot_requests(5, "a.bin") == [(5, "a.bin")]
    # The CLI appends; pairs are kept in order and sorted by tick.
    assert dp_replay_agent.snapshot_requests([900, 10], ["late", "early"]) == [
        (10, "early"), (900, "late"),
    ]


# -- Against the sim --


def snapshot_run(condition: str, at_tick: int, binary: Path, scratch: Path) -> dict:
    """dp_replay at K=1 with a snapshot at `at_tick` and an action log."""
    cmd = witness.build_command(witness.witness_cell(condition), witness.SEED)
    snap = scratch / "world.snapshot"
    actions = scratch / "actions.jsonl"
    cmd += ["--snapshot-at-tick", str(at_tick), "--snapshot-out", str(snap),
            "--action-log", str(actions)]
    metrics = scratch / "original.bin"
    output, returncode, timed_out, wall = rlm.run_controller(
        cmd, binary, f"snapshot_{condition}", 1800, metrics_path=metrics)
    (scratch / "original.log").write_text(output)
    assert not timed_out and returncode == 0, output[-3000:]
    result, _ = rlm.parse_result(output)
    return {
        "snapshot": snap, "actions": actions, "metrics": metrics,
        "survival": rlm.survival_ticks_of(result),
        "outcome": result.get("outcome"), "wall": wall,
    }


def check_fresh_process_restore(condition: str, at_tick: int, tmp_path: Path) -> dict:
    binary = sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    baseline = json.loads(BASELINE.read_text())["conditions"][condition]
    attempts = []
    for attempt in (1, 2):
        scratch = tmp_path / f"attempt{attempt}"
        scratch.mkdir()
        original = snapshot_run(condition, at_tick, binary, scratch)
        world = snapshot.load_snapshot(original["snapshot"])
        header = snapshot.snapshot_header(world)
        restored_metrics = scratch / "restored.bin"
        resumed = snapshot.resume(
            condition, witness.SEED, world,
            snapshot.load_dispatches(original["actions"]), restored_metrics,
        )
        survival = original["survival"]
        whole, _, _ = metrics_hash_nowall(original["metrics"], up_to_tick=survival)
        after_original = snapshot.metrics_hash_between(
            original["metrics"], header["tick"], survival)
        after_restored = snapshot.metrics_hash_between(
            restored_metrics, header["tick"], survival)
        report = {
            "attempt": attempt,
            "snapshot_tick": header["tick"],
            "snapshot_bytes": header["bytes"],
            "entities": header["entities"],
            "survival": survival,
            "outcome": original["outcome"],
            "whole_matches_baseline": whole == baseline["metrics_sha256_nowall"],
            "after_original": after_original,
            "after_restored": after_restored,
            "restored_final": (resumed["final_score"] or {}).get("survival_ticks"),
            "restore_seconds": resumed["restore_seconds"],
            "original_wall": round(original["wall"], 1),
            "resume_wall": resumed["wall_seconds"],
        }
        attempts.append(report)
        print(json.dumps(report, sort_keys=True))
        # The dispatch race (tools/engine/witness.py) can land one action a
        # tick late in either run; one clean retry separates it from a real
        # difference, which repeats.
        if report["whole_matches_baseline"] and after_original == after_restored:
            break
    last = attempts[-1]
    assert last["outcome"] == baseline["outcome"]
    assert last["whole_matches_baseline"], attempts
    assert last["snapshot_tick"] >= at_tick
    assert last["after_original"][1] == last["survival"] - last["snapshot_tick"]
    assert last["after_original"] == last["after_restored"], attempts
    assert last["restored_final"] == last["survival"]
    return last


def test_latstress_restores_into_a_fresh_process(tmp_path):
    check_fresh_process_restore("latstress_1x", 1500, tmp_path)


@pytest.mark.skipif(os.environ.get("THAW_SLOW_TESTS") != "1",
                    reason="18000-tick condition; set THAW_SLOW_TESTS=1")
def test_long_episode_restores_into_a_fresh_process(tmp_path):
    check_fresh_process_restore("econ_m133_b50_1x", 9000, tmp_path)


def test_restore_refuses_a_snapshot_of_another_config(tmp_path):
    """A snapshot of latstress_1x cannot be restored into latshort_1x."""
    binary = sim_binary()
    if binary is None:
        pytest.skip("no thaw-sim binary; run cargo build")
    os.environ["THAW_SIM_BINARY"] = str(binary)
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge

    def boot(config):
        manager = SimManager(config, tick_rate=60, realtime=False, seed=1,
                             metrics_path=str(tmp_path / f"{config}.bin"),
                             synchronous=True)
        manager.start()
        bridge = ZmqBridge(manager.ports)
        bridge.register_all(manager.agent_count)
        return manager, bridge

    manager, bridge = boot("latstress_1x")
    try:
        assert bridge.request_advance_ticks(3)["status"] == "ok"
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and min(
            (o.get("tick", 0) for o in bridge.get_all_latest().values()),
            default=0,
        ) < 3:
            time.sleep(0.01)
        tick, world = snapshot.take_snapshot(bridge)
        assert tick == 3
        assert snapshot.restore_snapshot(bridge, world) == 3
    finally:
        bridge.close()
        manager.stop()

    manager, bridge = boot("latshort_1x")
    try:
        with pytest.raises(snapshot.SnapshotError, match="another episode config"):
            snapshot.restore_snapshot(bridge, world)
    finally:
        bridge.close()
        manager.stop()

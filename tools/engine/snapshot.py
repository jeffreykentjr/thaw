#!/usr/bin/env python3
"""World snapshots over the control socket, and resuming an episode from one.

The sim answers two control requests in manual-step mode (--synchronous in
the Python harness):

  {"type": "snapshot"}                  -> {"status": "ok", "tick": T,
                                            "format_version": V,
                                            "snapshot": <bytes>}
  {"type": "restore", "snapshot": ...}  -> {"status": "ok", "tick": T}

On the JSON control socket the snapshot travels as base64; ZmqBridge decodes
it. The bytes are the sim's own msgpack and only the binary that wrote them
can restore them, into a sim running the same episode config (the sim checks
a fingerprint of the config). A snapshot file is those bytes, unchanged.

After a restore the sim's next tick is T + 1. Its metrics log keeps the
records it already wrote and appends from T + 1 on, so a fresh process's log
starts at T + 1.

`resume` restores a snapshot into a fresh sim process and drives it with the
dispatches of an action log written by dp_replay_agent.py --action-log (each
record carries the wire payload and the tick it was sent after). The
dispatches at or after the snapshot tick are the remainder of the episode.

Usage:
  python tools/engine/snapshot.py info SNAPSHOT
  python tools/engine/snapshot.py resume --config latstress_1x --seed 1 \\
      --snapshot SNAPSHOT --action-log ACTIONS.jsonl --metrics-path OUT.bin
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import msgpack

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.decode_metrics import read_records  # noqa: E402
from tools.experiments.behavior_scripted_ref import WALL_FIELDS  # noqa: E402

# dp_replay's default --tick-rate, which SimManager writes into the config the
# sim runs. A restore needs the same config, so the resumed sim uses it too.
DEFAULT_TICK_RATE = 60


class SnapshotError(RuntimeError):
    """The sim refused a snapshot or restore request."""


def take_snapshot(bridge) -> tuple[int, bytes]:
    """Snapshot the world of the sim behind `bridge`: (tick, bytes)."""
    reply = bridge.request_snapshot()
    if reply.get("status") != "ok":
        raise SnapshotError(f"snapshot refused: {reply.get('error', reply)}")
    return int(reply["tick"]), reply["snapshot"]


def restore_snapshot(bridge, snapshot: bytes) -> int:
    """Restore `snapshot` into the sim behind `bridge`; returns its tick."""
    # The final `ready` reply is sent by the pre-app handshake loop. On a
    # busy runner, the fresh Bevy app may not exist until a few milliseconds
    # later. Retry only that transient response; all real restore errors must
    # still reach the caller unchanged.
    deadline = time.monotonic() + 10.0
    while True:
        reply = bridge.request_restore(snapshot)
        if (reply.get("error") !=
                "snapshot and restore are unavailable before the episode starts"
                or time.monotonic() >= deadline):
            break
        time.sleep(0.01)
    if reply.get("status") != "ok":
        raise SnapshotError(f"restore refused: {reply.get('error', reply)}")
    return int(reply["tick"])


def save_snapshot(path: Path, snapshot: bytes) -> None:
    Path(path).write_bytes(snapshot)


def load_snapshot(path: Path) -> bytes:
    return Path(path).read_bytes()


def snapshot_header(snapshot: bytes) -> dict:
    """The fields of a snapshot a client can use without the sim: format
    version, protocol version, config fingerprint, seed, tick, archetype
    order and the number of entities of each shape."""
    world = msgpack.unpackb(snapshot, raw=False, strict_map_key=False)
    return {
        "format_version": world["format_version"],
        "protocol_version": world["protocol_version"],
        "config_fingerprint": f"{world['config_fingerprint']:#018x}",
        "seed": world["seed"],
        "tick": world["tick"],
        "archetype_order": world["archetype_order"],
        "entities": {kind: len(items) for kind, items in world["entities"].items()},
        "bytes": len(snapshot),
    }


def load_dispatches(action_log: Path) -> list[tuple[int, int, object]]:
    """(tick sent after, agent id, wire payload) for every dispatch of a
    dp_replay action log, in the order they were sent."""
    dispatches = []
    for line in Path(action_log).read_text().splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if "payload" not in record or "dispatch_tick" not in record:
            raise ValueError(
                f"{action_log}: records lack payload/dispatch_tick; "
                "write the log with the current dp_replay_agent.py"
            )
        dispatches.append(
            (int(record["dispatch_tick"]), int(record["agent_id"]), record["payload"])
        )
    return dispatches


def metrics_hash_between(path: Path, after_tick: int, up_to_tick: int | None):
    """metrics_hash_nowall restricted to after_tick < tick <= up_to_tick:
    sha256 over the sorted-key JSON of each record without the wall-clock
    fields. Returns (hash, records hashed)."""
    digest = hashlib.sha256()
    count = 0
    for record in read_records(str(path)):
        if not isinstance(record, dict) or not isinstance(record.get("tick"), int):
            continue
        tick = record["tick"]
        if tick <= after_tick or (up_to_tick is not None and tick > up_to_tick):
            continue
        clean = {k: v for k, v in record.items() if k not in WALL_FIELDS}
        digest.update(json.dumps(clean, sort_keys=True).encode())
        digest.update(b"\n")
        count += 1
    return digest.hexdigest(), count


def _wait_for_tick(bridge, agent_count: int, tick: int, timeout_s: float) -> bool:
    """Wait until every agent's latest observation is at `tick` or later.
    False when the episode ended first or the wait timed out."""
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        latest = bridge.get_all_latest()
        if len(latest) == agent_count and min(
            obs.get("tick", 0) for obs in latest.values()
        ) >= tick:
            return True
        if bridge.episode_finished:
            return False
        time.sleep(0.0005)
    return False


def resume(
    config: str,
    seed: int,
    snapshot: bytes,
    dispatches: list[tuple[int, int, object]],
    metrics_path: Path,
    *,
    tick_rate: float = DEFAULT_TICK_RATE,
    max_ticks: int | None = None,
    timeout_s: float = 30.0,
) -> dict:
    """Restore `snapshot` into a fresh manual-step sim and play the
    dispatches sent at or after its tick until the episode ends.

    Returns {"restored_tick", "last_tick", "dispatches_sent", "final_score",
    "wall_seconds"}. The sim binary comes from THAW_SIM_BINARY or the usual
    search in openreward/sim_manager.py."""
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge

    started = time.monotonic()
    manager = SimManager(
        config, tick_rate=tick_rate, realtime=False, seed=seed,
        metrics_path=str(metrics_path), synchronous=True,
    )
    manager.start()
    bridge = ZmqBridge(manager.ports)
    try:
        agent_count = manager.agent_count
        bridge.register_all(agent_count)
        restored = restore_snapshot(bridge, snapshot)
        restore_seconds = time.monotonic() - started
        by_tick: dict[int, list[tuple[int, object]]] = {}
        for tick, agent, payload in dispatches:
            if tick >= restored:
                by_tick.setdefault(tick, []).append((agent, payload))
        if max_ticks is None:
            max_ticks = int(bridge.request_info()["episode"]["max_ticks"])
        current = restored
        sent = 0
        for tick in sorted(by_tick):
            if tick > current:
                reply = bridge.request_advance_ticks(tick - current)
                if reply.get("status") != "ok":
                    raise SnapshotError(f"advance_ticks: {reply}")
                if not _wait_for_tick(bridge, agent_count, tick, timeout_s):
                    break
                current = tick
            for agent, payload in by_tick[tick]:
                bridge.send_action(agent, payload)
                sent += 1
        # Run out the episode: the sim ends it at max_ticks or earlier.
        while not bridge.episode_finished and current < max_ticks:
            step = min(500, max_ticks - current)
            reply = bridge.request_advance_ticks(step)
            if reply.get("status") != "ok":
                break
            if not _wait_for_tick(bridge, agent_count, current + step, timeout_s):
                break
            current += step
        final = None
        deadline = time.monotonic() + 5.0
        while final is None and time.monotonic() < deadline:
            final = bridge.request_final_score()
            if final is None:
                time.sleep(0.05)
        return {
            "restored_tick": restored,
            "restore_seconds": round(restore_seconds, 3),
            "last_tick": current,
            "dispatches_sent": sent,
            "final_score": final,
            "wall_seconds": round(time.monotonic() - started, 3),
        }
    finally:
        bridge.close()
        manager.stop()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    info = sub.add_parser("info", help="Print a snapshot file's header.")
    info.add_argument("snapshot", type=Path)
    run = sub.add_parser(
        "resume",
        help="Restore a snapshot into a fresh sim and replay the rest of an "
        "action log.",
    )
    run.add_argument("--config", required=True)
    run.add_argument("--seed", type=int, required=True)
    run.add_argument("--snapshot", type=Path, required=True)
    run.add_argument("--action-log", type=Path, required=True)
    run.add_argument("--metrics-path", type=Path, required=True)
    run.add_argument("--tick-rate", type=float, default=DEFAULT_TICK_RATE)
    args = parser.parse_args(argv)
    if args.command == "info":
        print(json.dumps(snapshot_header(load_snapshot(args.snapshot)), indent=2))
        return 0
    result = resume(
        args.config, args.seed, load_snapshot(args.snapshot),
        load_dispatches(args.action_log), args.metrics_path,
        tick_rate=args.tick_rate,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

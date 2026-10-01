#!/usr/bin/env python3
"""Inspect and repair a level-matrix spend ledger.

The runner (tools/experiments/run_level_matrix.py) appends a "reserved" row
before every paid attempt and a "settled" row after it. A runner killed in
between leaves the reservation open; it keeps counting against the cap and
the runner refuses to reuse its key. Reservations written by this runner
version carry their owner (pid, host), and a runner resuming the same
out-dir recovers a dead owner's reservation on its own. This tool covers
the rest:

    python tools/experiments/spend_ledger.py LEDGER open
        List open reservations with their owner and whether it is alive.

    python tools/experiments/spend_ledger.py LEDGER release KEY [KEY ...]
        Mark reservations orphaned after you have checked no runner is using
        them. The reserved amount still counts against the cap until a
        runner resuming that out-dir settles the attempt from its trace.

    python tools/experiments/spend_ledger.py LEDGER release --dead
        Mark every open reservation whose owner is on this host and dead.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from tools.experiments import run_level_matrix as rlm
except ImportError:  # pragma: no cover - direct script invocation
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tools.experiments import run_level_matrix as rlm  # type: ignore


def open_reservations(ledger: Path) -> list[tuple[str, dict, str]]:
    """(key, latest row, owner state) for every key whose latest row is not
    settled, in ledger order."""
    rows = rlm.read_ledger_rows(ledger)
    return [
        (key, row, rlm.reservation_owner_state(row))
        for key, row in rlm._ledger_state(rows).items()
        if row.get("status") != "settled"
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ledger", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("open", help="list open reservations")
    release = sub.add_parser("release", help="mark reservations orphaned")
    release.add_argument("keys", nargs="*")
    release.add_argument(
        "--dead", action="store_true",
        help="release every open reservation whose owner is dead on this host",
    )
    args = parser.parse_args(argv)
    if not args.ledger.is_file():
        parser.error(f"no such ledger: {args.ledger}")

    entries = open_reservations(args.ledger)
    if args.command == "open":
        total = 0.0
        for key, row, state in entries:
            owner = row.get("owner") or {}
            reserved = float(row.get("reserved_usd") or 0.0)
            total += reserved
            print(
                f"{row.get('status'):9} ${reserved:9.4f}  owner="
                f"{owner.get('pid', '?')}@{owner.get('host', '?')} ({state})  {key}"
            )
        print(f"{len(entries)} open, ${total:.4f} reserved")
        return 0

    if not args.keys and not args.dead:
        parser.error("release needs KEY arguments or --dead")
    by_key = {key: (row, state) for key, row, state in entries}
    targets = list(args.keys)
    if args.dead:
        targets += [
            key for key, (row, state) in by_key.items()
            if state == "dead" and row.get("status") == "reserved"
            and key not in targets
        ]
    rc = 0
    for key in targets:
        entry = by_key.get(key)
        if entry is None:
            print(f"skip {key}: not an open reservation", file=sys.stderr)
            rc = 1
            continue
        if entry[1] == "alive":
            print(
                f"skip {key}: its runner (pid {entry[0]['owner']['pid']}) is alive",
                file=sys.stderr,
            )
            rc = 1
            continue
        rlm.mark_reservation_orphaned(
            args.ledger, key=key, note="released with tools/experiments/spend_ledger.py",
        )
        print(f"released {key}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())

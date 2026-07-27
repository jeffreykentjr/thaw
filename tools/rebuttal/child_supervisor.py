#!/usr/bin/env python3
"""Journal child identity, then wait for an explicit execution release."""

from __future__ import annotations

import argparse
import json
import os
import signal
import tempfile
from pathlib import Path


def proc_start_ticks(pid: int) -> int:
    return int(Path(f"/proc/{pid}/stat").read_text().split()[21])


def write_identity(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    with tempfile.NamedTemporaryFile(
        "w", dir=path.parent, prefix=f".{path.name}.", delete=False
    ) as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
        temporary = Path(handle.name)
    temporary.replace(path)
    directory_fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--identity-path", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--barrier-fd", type=int, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command[:1] == ["--"]:
        args.command = args.command[1:]
    if not args.command:
        parser.error("missing supervised command")
    return args


def main() -> int:
    args = parse_args()
    signal.pthread_sigmask(
        signal.SIG_UNBLOCK, {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
    )
    identity = {
        "pid": os.getpid(),
        "pgid": os.getpgrp(),
        "proc_start_ticks": proc_start_ticks(os.getpid()),
        "run_id": args.run_id,
        "command": args.command,
    }
    write_identity(args.identity_path, identity)
    release = os.read(args.barrier_fd, 1)
    os.close(args.barrier_fd)
    if release != b"1":
        while True:
            signal.pause()
    os.execv(args.command[0], args.command)


if __name__ == "__main__":
    raise SystemExit(main())

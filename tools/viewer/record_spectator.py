#!/usr/bin/env python3
"""Record a thaw-sim spectator stream to a .thawrec file.

Subscribes to the PUB endpoint given to thaw-sim's --zmq-spectate and writes
every SpectatorMessage as a `[len u32 LE][msgpack]` record until the `end`
message arrives or the stream goes quiet for --idle-timeout seconds.

The sim sends named-field MessagePack, or JSON under --json-mode; either way
the file holds MessagePack. Repeated identical headers (the sim republishes
the header for late joiners) are written once.

The recorder keeps the identity of the run it recorded: the header's
`run_id` (one per sim process), `config_name` and `seed`. It prints them when
it stops, and `header_identity` reads them back from a file, so a sidecar
built for the recording (tools/viewer/build_sidecar.py) can carry them and
the viewer can refuse a sidecar that belongs to another run.

Usage:
    python tools/viewer/record_spectator.py tcp://127.0.0.1:9110 -o run.thawrec

Start the recorder before the episode's first tick: a ZMQ subscriber only
sees messages published after it connects. Connecting before the sim binds
is fine; ZMQ retries.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
import time
from pathlib import Path
from typing import Iterator

import msgpack

RECORD_HEADER = struct.Struct("<I")


def decode_message(payload: bytes) -> dict:
    """Decode one SpectatorMessage payload, JSON or MessagePack."""
    stripped = payload.lstrip()
    if stripped[:1] == b"{":
        return json.loads(payload)
    return msgpack.unpackb(payload, raw=False, strict_map_key=False)


def encode_record(message: dict) -> bytes:
    payload = msgpack.packb(message, use_bin_type=True)
    return RECORD_HEADER.pack(len(payload)) + payload


def iter_records(path: Path) -> Iterator[dict]:
    """Yield the messages of a .thawrec file; a truncated tail is ignored."""
    data = Path(path).read_bytes()
    at = 0
    while at + RECORD_HEADER.size <= len(data):
        (length,) = RECORD_HEADER.unpack_from(data, at)
        start = at + RECORD_HEADER.size
        end = start + length
        if end > len(data):
            break
        yield decode_message(data[start:end])
        at = end


def read_recording(path: Path) -> list[dict]:
    return list(iter_records(path))


IDENTITY_FIELDS = ("run_id", "config_name", "seed", "spectate_every")


def identity_of(header: dict) -> dict:
    """The fields that name a recording's run: run_id (empty from a sim
    older than the field), config_name, seed and spectate_every."""
    return {key: header.get(key) for key in IDENTITY_FIELDS}


def header_identity(path: Path) -> dict | None:
    """identity_of the first header in a .thawrec, or None without one."""
    for message in iter_records(path):
        if message.get("kind") == "header":
            return identity_of(message)
    return None


class Recorder:
    """Writes messages to a .thawrec stream, dropping repeated headers."""

    def __init__(self, fh):
        self._fh = fh
        self._last_header: bytes | None = None
        self.frames = 0
        self.headers = 0
        self.ended = False
        self.last_tick: int | None = None
        # identity_of the first header: which run this file holds.
        self.identity: dict | None = None

    def add(self, message: dict) -> None:
        kind = message.get("kind")
        record = encode_record(message)
        if kind == "header":
            if record == self._last_header:
                return
            self._last_header = record
            self.headers += 1
            if self.identity is None:
                self.identity = identity_of(message)
        elif kind == "frame":
            self.frames += 1
            self.last_tick = message.get("tick", self.last_tick)
        elif kind == "end":
            self.ended = True
        self._fh.write(record)
        self._fh.flush()


def record(endpoint: str, output: Path, *, idle_timeout: float,
           max_seconds: float | None, quiet: bool = False,
           stop=None) -> Recorder:
    """Record until the end message, the idle timeout, max_seconds, or (when
    given) the threading.Event stop is set and the stream has gone quiet
    for a second."""
    import zmq

    ctx = zmq.Context.instance()
    sub = ctx.socket(zmq.SUB)
    sub.setsockopt(zmq.SUBSCRIBE, b"")
    sub.setsockopt(zmq.RCVHWM, 0)
    sub.connect(endpoint)
    poller = zmq.Poller()
    poller.register(sub, zmq.POLLIN)
    output.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    last_message = None
    with open(output, "wb") as fh:
        rec = Recorder(fh)
        if not quiet:
            print(f"recording {endpoint} -> {output}", file=sys.stderr, flush=True)
        while not rec.ended:
            now = time.monotonic()
            if max_seconds is not None and now - started > max_seconds:
                break
            # The idle clock starts at the first message so a recorder can
            # wait for a sim that has not started ticking yet.
            if last_message is not None and now - last_message > idle_timeout:
                break
            if stop is not None and stop.is_set() and (
                last_message is None or now - last_message > 1.0
            ):
                break
            if not poller.poll(200):
                continue
            while True:
                try:
                    payload = sub.recv(zmq.NOBLOCK)
                except zmq.Again:
                    break
                last_message = time.monotonic()
                try:
                    rec.add(decode_message(payload))
                except (ValueError, msgpack.ExtraData, msgpack.FormatError) as exc:
                    print(f"skipping undecodable message: {exc}", file=sys.stderr)
                if rec.ended:
                    break
    sub.close(linger=0)
    if not quiet:
        print(
            f"wrote {output}: {rec.frames} frames, last tick {rec.last_tick}, "
            f"end={'yes' if rec.ended else 'no'}",
            file=sys.stderr,
        )
        if rec.identity is not None:
            print(f"run_id {rec.identity['run_id']!r} config "
                  f"{rec.identity['config_name']!r} seed {rec.identity['seed']}",
                  file=sys.stderr)
    return rec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("endpoint", help="spectate PUB endpoint, e.g. tcp://127.0.0.1:9110")
    parser.add_argument("-o", "--output", type=Path, default=Path("episode.thawrec"))
    parser.add_argument("--idle-timeout", type=float, default=10.0,
                        help="stop after this many seconds without a message")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="stop after this many seconds in total")
    args = parser.parse_args(argv)
    rec = record(args.endpoint, args.output, idle_timeout=args.idle_timeout,
                 max_seconds=args.max_seconds)
    return 0 if rec.frames else 1


if __name__ == "__main__":
    raise SystemExit(main())

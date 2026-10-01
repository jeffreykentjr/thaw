#!/usr/bin/env python3
"""Trim a .thawrec spectator recording to a tick range and a coarser stride.

The art fixtures (thaw-viewer/tests/art_fixtures/) are excerpts of scripted
runs, small enough to commit. This keeps the header, the frames whose tick
lies in [--from, --to] (every --every-th one of them, plus the last) and the
end message. Events and message sends of a dropped frame are carried into
the next kept frame, so a kept frame still holds everything that happened
since the previous kept one, as a frame of a sim publishing at the coarser
stride would. The header's spectate_every is multiplied by --every.

Usage:
    python tools/viewer/trim_recording.py IN.thawrec OUT.thawrec \\
        --from 6000 --to 12000 --every 4
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from record_spectator import encode_record, iter_records  # noqa: E402

CARRIED = ("events", "messages")


def trim(messages, start: int, stop: int, every: int) -> list[dict]:
    """The trimmed message list (pure; see the module docstring)."""
    if every < 1:
        raise ValueError("--every must be at least 1")
    out: list[dict] = []
    frames = [m for m in messages if m.get("kind") == "frame"]
    in_range = [f for f in frames if start <= f.get("tick", 0) <= stop]
    keep_ids = {id(f) for i, f in enumerate(in_range) if i % every == 0}
    if in_range:
        keep_ids.add(id(in_range[-1]))
    pending: dict[str, list] = {key: [] for key in CARRIED}
    for m in messages:
        kind = m.get("kind")
        if kind == "header":
            h = dict(m)
            if h.get("spectate_every"):
                h["spectate_every"] = h["spectate_every"] * every
            out.append(h)
        elif kind == "frame":
            tick = m.get("tick", 0)
            if tick < start:
                continue
            if tick > stop:
                continue
            if id(m) not in keep_ids:
                for key in CARRIED:
                    pending[key].extend(m.get(key) or [])
                continue
            f = dict(m)
            for key in CARRIED:
                if pending[key]:
                    f[key] = pending[key] + list(m.get(key) or [])
                    pending[key] = []
            out.append(f)
        else:
            out.append(m)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--from", dest="start", type=int, default=0)
    parser.add_argument("--to", dest="stop", type=int, default=10**12)
    parser.add_argument("--every", type=int, default=1)
    args = parser.parse_args(argv)
    kept = trim(list(iter_records(args.input)), args.start, args.stop, args.every)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "wb") as fh:
        for m in kept:
            fh.write(encode_record(m))
    frames = [m for m in kept if m.get("kind") == "frame"]
    span = f"ticks {frames[0]['tick']}..{frames[-1]['tick']}" if frames else "no frames"
    print(f"wrote {args.output}: {len(frames)} frames, {span}, "
          f"{args.output.stat().st_size / 1e6:.2f} MB", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

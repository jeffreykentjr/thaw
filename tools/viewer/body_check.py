#!/usr/bin/env python3
"""The body check: no body passes through another, measured on the drawn frame.

    tools/viewer/body_check.py BIN [--play FILE.jsonl] [--ticks FROM TO] [--out DIR]

Records a shift with BIN, films it with THAW_BODIES set, and fails on every
pair of bodies that overlap: people, animals, loads and equipment against each
other, against buildings, crystals, rocks and plants, and against the ground.
The viewer measures each frame's own triangles, posed by that frame's own
bones (thaw-viewer/src/devtools_bodies.rs), so there is no radius to be wrong
about. For each stretch of overlap it prints the pair, the ticks, how long it
lasts, how deep it goes in world units (ten to a meter) and how much of the
picture the join spans.

By default it records MISSION and films from BEFORE ticks ahead of the first
moment an animal hunts to AFTER ticks past it, which takes in a standing herd,
its turn, the run and the strike. --play films a recording of your own, and
--ticks a stretch of it; --whole films all of it. --camera ego films first
person, which also reports the player's eyes inside a body.

BIN is a built thaw-viewer (release recommended). Needs a GPU, like every
capture. Exits 1 on an overlap deeper than --deep, 0 on none.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Iterable, Sequence

MISSION = ('blight_527', 'expert', 'crew', 1)
BEFORE, AFTER = 70, 60
# Half a hand's breadth: less than this reads as touching.
DEEP = 0.5
# Looks in a second of play. A run covers about two units between looks.
LOOKS = 20
TICKS = 60


@dataclass(frozen=True)
class Overlap:
    """One unbroken stretch of one body being in another."""
    a: str
    b: str
    first: float
    last: float
    looks: int
    depth: float
    deepest_at: float
    span: float

    def line(self) -> str:
        seconds = self.looks / LOOKS
        return (f'{self.a} in {self.b}: ticks {self.first:.0f}-{self.last:.0f}, {seconds:.2f} s, '
                f'{self.depth:.1f} deep at tick {self.deepest_at:.0f}, '
                f'{self.span:.0%} of the picture')


def overlaps(frames: Sequence[dict], deep: float = DEEP) -> list[Overlap]:
    """Every stretch where a pair goes deeper than `deep`, deepest first."""
    pairs: dict[tuple[str, str], dict[int, tuple[float, float]]] = defaultdict(dict)
    for index, frame in enumerate(frames):
        for hit in frame['hits']:
            depth, span = pairs[hit['a'], hit['b']].get(index, (0.0, 0.0))
            pairs[hit['a'], hit['b']][index] = (max(depth, hit['depth']), max(span, hit['span']))
    found = []
    for (a, b), looks in pairs.items():
        run: list[int] = []
        for index in [*sorted(looks), None]:
            if run and (index is None or index > run[-1] + 1):
                worst = max(run, key=lambda i: looks[i][0])
                if looks[worst][0] > deep:
                    found.append(Overlap(
                        a, b, frames[run[0]]['tick'], frames[run[-1]]['tick'], len(run),
                        looks[worst][0], frames[worst]['tick'], max(looks[i][1] for i in run)))
                run = []
            if index is not None:
                run.append(index)
    return sorted(found, key=lambda o: -o.depth)


def problems(frames: Sequence[dict]) -> list[str]:
    """Why a recording can't be trusted to have looked at everything."""
    if not frames:
        return ['no frames were measured']
    out = [f'could not read the mesh of {name}' for name in sorted({
        n for f in frames for n in f['unread']})]
    if not any(f['bodies'] for f in frames):
        out.append('no bodies were on the map')
    if not all(f['ground'] for f in frames):
        out.append('the ground was not measured')
    return out


def views(lines: Iterable[str]) -> list[dict]:
    return [m for m in map(json.loads, lines) if m.get('type') == 'view']


def first_hunt(recorded: Sequence[dict]) -> int | None:
    """The tick the first animal turns on somebody."""
    for view in recorded:
        if any(f['behavior_state'] == 'hunting' for f in view['obs']['visible_fauna']):
            return view['tick']
    return None


def film(binary: Path, play: Path, ticks: tuple[int, int], camera: str, out: Path) -> list[dict]:
    log = out / f'{play.stem}.{camera}.bodies.jsonl'
    log.unlink(missing_ok=True)
    env = dict(os.environ, THAW_BODIES=str(log), THAW_HEADLESS_CAPTURE='1')
    subprocess.run([
        str(binary), '--seat-capture', str(play), '--at-tick', str(ticks[0]), '--camera', camera,
        '--clip', '/dev/null', '--clip-fps', str(LOOKS), '--clip-speed', str(TICKS),
        '--clip-seconds', str((ticks[1] - ticks[0]) / TICKS), '--screenshot-size', '640x480',
        '--world-only', '--mute'], env=env, check=True, stdout=subprocess.DEVNULL)
    return [json.loads(line) for line in log.read_text().splitlines()]


def record(binary: Path, out: Path) -> Path:
    mission, player, crew, seed = MISSION
    subprocess.run([
        str(binary), '--playtest-expedition', '--mission', mission, '--players', player,
        '--crew', crew, '--seeds', str(seed), '--out', str(out / 'playtest.json'),
        '--record', str(out)], check=True, stdout=subprocess.DEVNULL)
    return next(out.glob(f'{mission}-*-{seed}.jsonl'))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('--play', type=Path, help='a recorded shift (default: record one)')
    where = parser.add_mutually_exclusive_group()
    where.add_argument('--ticks', type=int, nargs=2, metavar=('FROM', 'TO'))
    where.add_argument('--whole', action='store_true', help='film the whole shift')
    parser.add_argument('--camera', choices=['scene', 'ego'], default='scene')
    parser.add_argument('--deep', type=float, default=DEEP, help='deepest overlap allowed')
    parser.add_argument('--out', type=Path, help='where the logs go (default: a new folder)')
    args = parser.parse_args(argv)
    out = (args.out or Path(tempfile.mkdtemp(prefix='body-check-'))).resolve()
    out.mkdir(parents=True, exist_ok=True)
    binary = args.binary.resolve()
    play = (args.play or record(binary, out)).resolve()
    with play.open() as lines:
        recorded = views(lines)
    if args.ticks:
        ticks = tuple(args.ticks)
    elif args.whole:
        ticks = (recorded[0]['tick'], recorded[-1]['tick'])
    else:
        hunt = first_hunt(recorded)
        if hunt is None:
            print(f'BODY_FAIL no animal hunts anybody in {play}; give --ticks or --whole')
            return 1
        ticks = (max(1, hunt - BEFORE), hunt + AFTER)
    frames = film(binary, play, ticks, args.camera, out)
    found, wrong = overlaps(frames, args.deep), problems(frames)
    for line in [*wrong, *(o.line() for o in found)]:
        print(line)
    print(f'{"BODY_FAIL" if found or wrong else "BODY_OK"} {len(frames)} frames of {play.name}, '
          f'ticks {ticks[0]}-{ticks[1]}, {len(found)} overlaps deeper than {args.deep}')
    return 1 if found or wrong else 0


if __name__ == '__main__':
    sys.exit(main())

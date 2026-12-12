#!/usr/bin/env python3
"""The motion check: record fixed clips and gate their motion numbers.

    tools/viewer/motion_check.py BIN [OUTDIR]

Records fixed clips from the test fixtures with the motion log, measures them
with tools/viewer/motion_metrics.py, and fails if any gated number is worse
than the committed baseline (tools/viewer/motion_baseline.json) by more than
its allowance. The baseline holds main's numbers, frame counts and tick spans
when it was recorded; the allowances and the targets the motion work aims for
are in GATES in motion_metrics.py, and the targets are reported, not enforced.
A viewer that fails, a clip that ends short, or a number that stops being
measured fails the check. Camera modes, drawn actor and bone sample counts, and
measured action identities must also retain the baseline's coverage.

BIN is a built thaw-viewer (release recommended). Needs a display, like every
capture. Each clip is recorded once (the motion log is a function of the
replay ticks, so a second run gives the same numbers); the RGBA frames go to
/dev/null. OUTDIR defaults to a new temporary directory.

Environment: UPDATE=1 rewrites the baseline from this run (do that only when a
change is meant to move the numbers, and say so in the commit); JOBS sets the
clips recorded at once (default 1); PYTHON the repository Python that runs
motion_metrics.py (default .venv/bin/python).
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Sequence

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))
from shot_list import VIEWER_DIR, capture  # noqa: E402

CLIPS = [
    ('iso_follow', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 1870 --camera follow '
                   '--follow 0 --zoom 2.3 --clip-seconds 15'),
    ('iso_work', '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera follow '
                 '--follow 0 --zoom 2.3 --clip-seconds 10'),
    ('ego_walk', '--frames tests/art_fixtures/art_thaw.thawrec --at-tick 6180 --camera ego '
                 '--follow 1 --clip-seconds 10'),
    ('ego_work', '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera ego '
                 '--follow 0 --clip-seconds 10'),
    ('ego_fauna', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2700 --camera ego '
                  '--follow 1 --clip-seconds 10'),
]
RECORD = ['--screenshot-size', '1280x720', '--wait-frames', '20', '--clip-fps', '30',
          '--clip', '/dev/null']


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, nargs='?', metavar='OUTDIR')
    args = parser.parse_args(argv)
    binary = str(args.binary.resolve())
    out = (args.out or Path(tempfile.mkdtemp())).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for stale in out.glob('*.failed'):
        stale.unlink()
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    if not os.access(python, os.X_OK):
        print(f'Missing repository Python: {python}', file=sys.stderr)
        return 1

    def record(clip: tuple[str, str]) -> bool:
        name, view = clip
        return capture(binary, [*view.split(), *RECORD], log=out / f'{name}.log') == 0

    with ThreadPoolExecutor(max_workers=max(1, int(os.environ.get('JOBS') or 1))) as pool:
        recorded = list(pool.map(record, CLIPS))
    failed = [name for (name, _), ok in zip(CLIPS, recorded) if not ok]
    for name in failed:
        print(f'clip failed: {name} (see {out}/{name}.log)')
    if failed:
        print('MOTION_FAIL')
        return 1
    update = ['--update'] if os.environ.get('UPDATE') == '1' else []
    sys.stdout.flush()
    return subprocess.run([
        python, str(TOOLS / 'motion_metrics.py'), '--check', str(TOOLS / 'motion_baseline.json'),
        *update, '--json', str(out / 'motion.json'), *(str(out / f'{name}.log') for name, _ in CLIPS)],
        cwd=VIEWER_DIR).returncode


if __name__ == '__main__':
    sys.exit(main())

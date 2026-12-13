#!/usr/bin/env python3
"""Play one scientist's seat in the browser beside a scripted teammate.

The human seat's first playable: fog_r60_1x, assigned16, messaging on, one
heuristic-comms teammate. This launcher runs tools/seat/play.py with the
repository Python (PYTHON, default .venv/bin/python) from the checkout root
and hands it every argument unchanged, so --help shows tools/seat/play.py's
options. A bare PYTHON such as python3 is looked up on PATH, as the shell's
exec did. The session record lands in target/sessions/<session>/.

    scripts/play.py
    scripts/play.py --viewer native
    scripts/play.py --arm paused --teammate heuristic-mem

It needs only the standard library, so any python3 can start it. It takes no
options of its own (no argparse), because --help and every other flag
belong to tools/seat/play.py.
"""
from __future__ import annotations

import os
from pathlib import Path
import sys

ROOT = Path(os.path.abspath(__file__)).parent.parent


def main(argv: list[str]) -> int:
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    os.chdir(ROOT)
    command = [python, 'tools/seat/play.py', *argv]
    try:
        os.execvp(python, command)
    except OSError as error:
        print(f'{sys.argv[0]}: {python}: {error.strerror}', file=sys.stderr)
        return 127
    return 0  # not reached


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

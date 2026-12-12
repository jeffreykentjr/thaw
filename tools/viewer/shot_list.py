"""Shared helpers for the viewer shot-list tools.

Each tool runs a thaw-viewer binary once per shot from thaw-viewer/ (the
fixtures are given relative to it) and writes the screenshot it asks for.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
from typing import Sequence

ROOT = Path(__file__).resolve().parents[2]
VIEWER_DIR = ROOT / 'thaw-viewer'
SESSION = VIEWER_DIR / 'tests/seat_fixtures/session_fog_r60.jsonl'
ART_FIXTURES = VIEWER_DIR / 'tests/art_fixtures'


def need_image_stack() -> None:
    """Re-run under the repository Python when this one lacks numpy or Pillow.

    The image checks were shell scripts that ran their analysis with $PYTHON
    (default .venv/bin/python); invoked through the shebang, this keeps that.
    """
    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
        return
    except ImportError:
        pass
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    if os.access(python, os.X_OK) and Path(python).resolve() != Path(sys.executable).resolve():
        os.execv(python, [python, *sys.argv])
    raise SystemExit('numpy and Pillow are needed; run with the repository .venv/bin/python')


def capture(binary: str, args: Sequence[str], log: Path | None = None) -> int:
    """Run the viewer from thaw-viewer/; its output goes to log or nowhere."""
    try:
        if log is None:
            return subprocess.run([binary, *args], cwd=VIEWER_DIR, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL).returncode
        with open(log, 'w') as stream:
            return subprocess.run([binary, *args], cwd=VIEWER_DIR, stdout=stream,
                                  stderr=subprocess.STDOUT).returncode
    except OSError:
        return 127


def shoot_all(binary: str, shots: Sequence[tuple[str, Sequence[str]]], out: Path) -> None:
    """Take each named shot into out/NAME.png, print FAILED: NAME for failures, then list out."""
    for name, args in shots:
        if capture(binary, [*args, '--screenshot', str(out / f'{name}.png')]) != 0:
            print(f'FAILED: {name}', flush=True)
    list_dir(out)


def list_dir(out: Path) -> None:
    for path in sorted(out.iterdir()):
        print(path.name)

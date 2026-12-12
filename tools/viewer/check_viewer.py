#!/usr/bin/env python3
"""The viewer gate used for every visual change.

    tools/viewer/check_viewer.py

Runs rustfmt, native and wasm32 clippy with warnings as errors, and the tests,
in thaw-viewer/. It is stricter than CI on purpose (CI only runs `cargo check`
for wasm32), because a native-only import or a cfg slip otherwise breaks the
web build silently. With THAW_EGO_VOID_CHECK=BIN it also runs
tools/viewer/ego_void_check.py with that binary, and with THAW_MOTION_CHECK=BIN
tools/viewer/motion_check.py; both need a display and a built viewer.

Needs the wasm32 target (rustup target add wasm32-unknown-unknown). Honors
CARGO_TARGET_DIR (give each agent its own) and PKG_CONFIG_PATH. Prints GATE_OK
last when everything passed; do not pipe it through tail, which hides the exit
status. A failing lint exits with cargo's status; a failing test or render
check prints its whole log and exits 1.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Sequence

TOOLS = Path(__file__).resolve().parent
VIEWER = TOOLS.parents[1] / 'thaw-viewer'
LINTS = [['fmt', '--check'], ['clippy', '-q', '--', '-D', 'warnings'],
         ['clippy', '-q', '--target', 'wasm32-unknown-unknown', '--', '-D', 'warnings']]
# (environment variable, script, the lines of its log to show on success)
RENDER_CHECKS = [('THAW_EGO_VOID_CHECK', 'ego_void_check.py', r'checked|EGO_VOID'),
                 ('THAW_MOTION_CHECK', 'motion_check.py', r'frames, ticks|MOTION')]


def captured(command: list[str]) -> tuple[int, str]:
    proc = subprocess.run(command, cwd=VIEWER, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, errors='replace')
    return proc.returncode, proc.stdout


def show(log: str, pattern: str) -> None:
    for line in log.splitlines():
        if re.search(pattern, line):
            print(line)


def main(argv: Sequence[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__.split('\n\n')[0]).parse_args(argv)
    for lint in LINTS:
        rc = subprocess.run(['cargo', *lint], cwd=VIEWER).returncode
        if rc != 0:
            return rc
    rc, log = captured(['cargo', 'test', '-q'])
    if rc != 0:
        print(log, end='')
        return 1
    show(log, r'test result')
    for variable, script, pattern in RENDER_CHECKS:
        binary = os.environ.get(variable)
        if not binary:
            continue
        rc, log = captured([str(TOOLS / script), binary])
        if rc != 0:
            print(log, end='')
            return 1
        show(log, pattern)
    print('GATE_OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())

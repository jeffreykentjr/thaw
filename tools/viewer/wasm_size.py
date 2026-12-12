#!/usr/bin/env python3
"""Check the gzipped web viewer wasm against the art budget.

    tools/viewer/wasm_size.py            # build, measure, check
    BUDGET_MB=6.1 tools/viewer/wasm_size.py
    NO_BUILD=1 tools/viewer/wasm_size.py # measure the existing dist/

The budget (docs/reboot/art_design.md section 3.5) is 6.1 MB, the pre-art
5.1 MB plus 1.0 MB for all art. The build is `trunk build --release` in
thaw-viewer/, which uses the viewer's wasm-release profile and wasm-opt -Oz as
index.html asks. Prints the raw and gzipped sizes and exits 1 past the budget.
"""
from __future__ import annotations

import argparse
import gzip
import os
from pathlib import Path
import subprocess
import sys
from typing import Sequence

VIEWER = Path(__file__).resolve().parents[2] / 'thaw-viewer'


def main(argv: Sequence[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__.split('\n\n')[0]).parse_args(argv)
    budget = float(os.environ.get('BUDGET_MB') or '6.1')
    if not os.environ.get('NO_BUILD'):
        subprocess.run(['trunk', 'build', '--release'], cwd=VIEWER, check=True,
                       stdout=subprocess.DEVNULL)
    wasm = sorted((VIEWER / 'dist').glob('*.wasm'))
    if not wasm:
        print('no dist/*.wasm; build the web viewer first', file=sys.stderr)
        return 1
    data = wasm[0].read_bytes()
    raw, gz = len(data) / 1e6, len(gzip.compress(data, 9)) / 1e6
    print(f'dist/{wasm[0].name}: {raw:.2f} MB raw, {gz:.2f} MB gzipped (budget {budget:.1f} MB)')
    return 1 if gz > budget else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)

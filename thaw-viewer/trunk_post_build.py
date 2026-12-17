#!/usr/bin/env python3
"""Trunk post-build hook (Trunk.toml).

Trunk injects a script that starts the viewer; index.html's loader starts the
right build itself, so that script comes out: every run of lines from one
starting `import init from ` through the next line containing
`TrunkApplicationStarted` is removed from $TRUNK_STAGING_DIR/index.html.

index.html copies all of assets/ into the bundle. The files the browser never
fetches come back out of $TRUNK_STAGING_DIR/assets: the Blender sources beside
the meshes, and the expedition art, which only the native expedition build
compiles in.

A release build then builds the WebGPU viewer into webgpu/ with a nested
`trunk build` (which runs this hook too, marked by THAW_WEBGPU_BUILD so it does
not recurse). Trunk runs the hook from thaw-viewer/.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import sys
from typing import Sequence


def strip_trunk_start(html: str) -> str:
    """Drop each `import init from ` ... `TrunkApplicationStarted` line range."""
    kept, skipping = [], False
    for line in html.splitlines(keepends=True):
        if not skipping and line.startswith('import init from '):
            skipping = True
        if skipping:
            if 'TrunkApplicationStarted' in line:
                skipping = False
            continue
        kept.append(line)
    return ''.join(kept)


# Under assets/: compiled into the native expedition only (src/ui/assets.rs,
# src/expedition/menu.rs). The expedition does not exist on the web.
EXPEDITION_ONLY = ('ui/nansen.png', 'ui/rime.png', 'ui/thaw.png')
SOURCE_SUFFIXES = ('.blend', '.blend1')


def prune_assets(assets: Path) -> list[str]:
    """Delete the files the web build never fetches; return their paths."""
    if not assets.is_dir():
        return []
    removed = [path for path in sorted(assets.rglob('*'))
               if path.is_file() and (path.suffix in SOURCE_SUFFIXES
                                      or path.relative_to(assets).as_posix() in EXPEDITION_ONLY)]
    for path in removed:
        path.unlink()
    return [path.relative_to(assets).as_posix() for path in removed]


def main(argv: Sequence[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__.split('\n\n')[0]).parse_args(argv)
    staging = os.environ['TRUNK_STAGING_DIR']
    index = Path(staging, 'index.html')
    index.write_text(strip_trunk_start(index.read_text()))
    prune_assets(Path(staging, 'assets'))
    if os.environ.get('TRUNK_PROFILE') == 'release' and not os.environ.get('THAW_WEBGPU_BUILD'):
        return subprocess.run(['trunk', 'build', 'webgpu.html', '--release',
                               '--dist', f'{staging}/webgpu'],
                              env=dict(os.environ, THAW_WEBGPU_BUILD='1')).returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())

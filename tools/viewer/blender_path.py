"""Where the headless Blender for the viewer's asset tools lives.

`find_blender()` returns the first of these that exists as a file:

1. `$THAW_BLENDER`
2. `blender` on `PATH`
3. `~/.local/opt/blender-5.2.1-linux-x64/blender`
4. `/tmp/blender-5.2.1-linux-x64/blender` (the old default, which a /tmp
   cleanup can remove)

When none exists it returns `$THAW_BLENDER` if set, else `blender`, so the
tool's own run fails with a plain "not found" naming what it tried.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

VERSION_DIR = "blender-5.2.1-linux-x64"


def candidates() -> list[str]:
    found = []
    env = os.environ.get("THAW_BLENDER")
    if env:
        found.append(env)
    on_path = shutil.which("blender")
    if on_path:
        found.append(on_path)
    found.append(str(Path.home() / ".local" / "opt" / VERSION_DIR / "blender"))
    found.append(f"/tmp/{VERSION_DIR}/blender")
    return found


def find_blender() -> str:
    for path in candidates():
        if Path(path).is_file():
            return path
    return os.environ.get("THAW_BLENDER") or "blender"

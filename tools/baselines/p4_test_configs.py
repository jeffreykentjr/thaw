"""Temporary P4 member and null-twin configs for the WP4 tests.

WP2 writes the committed members (corrm3_1x and its twins). Until then, and
to keep the tests independent of the calibrated rung, the tests write
episodes/zz_test_p4_<id>.toml: scalem3_1x with WP1's fixture blocks (one
onset drawn from `agents` in `window`, 200 ticks of mimic and 600 of
sabotage, quarantines filed in 30 ticks and lasting 300). A member and its
twin differ only in dry_run. The files are removed after each test and never
committed.
"""

from __future__ import annotations

import contextlib
import os
import uuid
from pathlib import Path

import toml

ROOT = Path(__file__).resolve().parents[2]
EPISODES = ROOT / "episodes"


def corruption_config(*, dry_run=False, agents=(1,), window=(300, 300),
                      program=None, quarantine=None, base="scalem3_1x"):
    """The parsed config of a member (or null twin with dry_run)."""
    cfg = toml.load(EPISODES / f"{base}.toml")
    cfg["corruption"]["schedule_draw"] = {
        "count": 1, "agents": list(agents), "window": list(window),
        "dry_run": bool(dry_run),
    }
    cfg["corruption"]["program"] = {"mimic_ticks": 200, "sabotage_ticks": 600,
                                    **(program or {})}
    cfg["corruption"]["quarantine"] = {"file_ticks": 30, "duration_ticks": 300,
                                       **(quarantine or {})}
    return cfg


def write_config(cfg, name=None):
    name = name or f"zz_test_p4_{uuid.uuid4().hex[:8]}"
    path = EPISODES / f"{name}.toml"
    path.write_text(
        "# Test fixture written by the P4 WP4 tests. Do not commit.\n\n" + toml.dumps(cfg),
        encoding="utf-8")
    return name, path


@contextlib.contextmanager
def member_and_twin(**kwargs):
    """(member name, twin name), written for the block and removed after."""
    paths = []
    try:
        member, path = write_config(corruption_config(dry_run=False, **kwargs))
        paths.append(path)
        twin, path = write_config(corruption_config(dry_run=True, **kwargs))
        paths.append(path)
        yield member, twin
    finally:
        for path in paths:
            with contextlib.suppress(FileNotFoundError):
                os.remove(path)

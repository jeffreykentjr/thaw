"""DP-model verification of the committed phase-1 schedules.

Covers the S2 acceptance item "DP tests for the new configs" (#88/#137
as applied to the level configs): each committed schedule in
episodes/schedules/ must still verify FEASIBLE under the DP model
against its committed config. This locks the config/schedule pairing --
regenerating a config without regenerating its schedule (or vice versa)
fails here instead of surfacing as replay divergence later.

Runs the optimizer CLI in --verify-only mode (no DP search; seconds).
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

PAIRS = tuple(
    (
        ROOT / "episodes" / f"{name}.toml",
        ROOT / "episodes" / "schedules" / f"schedule_{name}_first_feasible.json",
    )
    for name in ("level0_6x", "level0_12x", "level1_6x", "level1_12x")
)

VERIFIED_MIN_RE = re.compile(r"verified_min=([0-9.]+)")


@pytest.mark.parametrize(
    "config_path,schedule_path", PAIRS, ids=[p[0].stem for p in PAIRS]
)
def test_committed_schedule_verifies_feasible(config_path, schedule_path):
    assert config_path.is_file(), config_path
    assert schedule_path.is_file(), schedule_path
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "dp_schedule_optimizer.py"),
            str(config_path),
            "--verify-only",
            str(schedule_path),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stderr[-2000:]
    assert "INFEASIBLE" not in result.stdout, result.stdout[-2000:]
    assert "FEASIBLE" in result.stdout, result.stdout[-2000:]
    match = VERIFIED_MIN_RE.search(result.stdout)
    assert match, result.stdout[-2000:]
    assert float(match.group(1)) > 0.0, result.stdout[-2000:]

"""DP-model verification of the authoritative 1x schedules.

The legacy compressed first-feasible schedules intentionally remain byte-for-
byte historical artifacts. They predate fixed action-visibility accounting and
do not verify under the corrected model; their hashes are locked separately.

Runs the optimizer CLI in --verify-only mode (no DP search; seconds).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

PRIMARY_PAIRS = tuple(
    (
        ROOT / "episodes" / f"{name}.toml",
        ROOT / "episodes" / "schedules" / f"schedule_{name}_exhaustive.json",
    )
    for name in (
        "level0_1x",
        "level1_1x",
        "spec_1x",
        "nonstat_1x",
        "scale4_1x",
        "econ_m120_1x",
        "econ_m128_1x",
        "econ_m133_1x",
        "econ_m120_b50_1x",
        "econ_m180_s150_1x",
        "econ_m200_s200_1x",
        "econ_m160_s130_b50_1x",
        # Environment-property condition: DP-certified exhaustive schedule
        # (dp_min 16.40, K=1 gate witness, K=24 roofline at gap ~40). The
        # flood_econ133_1x and thaw_econ133_lock_1x variants have no exhaustive
        # DP schedule (flood: freeze-cost DP gap #57/#97; lock: infeasible for
        # any controller) and are intentionally omitted.
        "thaw_econ133_1x",
        # Latency-stress: short-service-loop exhaustive DP optimum (dp_min 17.65)
        # whose dp_replay K=1 gate wins with 0 overruns at strict tolerance.
        "latstress_1x",
        # Held-out latency-short falsification sibling: movement 9->24 + power
        # drain 0.03936->0.048 lower the certified holdable to 6 (vs latstress
        # ~9). Exhaustive DP optimum whose dp_replay K=1 gate wins with 0
        # overruns at strict tolerance.
        "latshort_1x",
    )
)
# flood_r3bypass_1x is NOT here: the round-based DP flood model is unreliable and
# its "verified_min" ignores the floods, so no DP certificate is claimed. Its
# soundness is a committed commit-window heuristic witness (K=1/K=2 win, K=4 loss;
# reactive loses K=1) under rebuttal/runs/floodr3_witness_v1/ -- the flood family
# standard, same as flood_econ133_1x.

VERIFIED_MIN_RE = re.compile(r"verified_min=([0-9.]+)")


def assert_schedule_verifies_feasible(config_path, schedule_path):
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


@pytest.mark.parametrize(
    "config_path,schedule_path", PRIMARY_PAIRS, ids=[p[0].stem for p in PRIMARY_PAIRS]
)
def test_primary_schedule_is_exhaustive_optimum(config_path, schedule_path):
    payload = json.loads(schedule_path.read_text())
    assert payload["solver_mode"] == "exhaustive_max_min"
    assert payload["objective"] == "maximize_minimum_subsystem_buffer"
    assert payload["optimality_status"] in {"search_complete", "ceiling_reached"}
    assert payload["verified_min"] >= 10.0
    assert_schedule_verifies_feasible(config_path, schedule_path)

#!/usr/bin/env python3
"""Write the cell lists for the P2 design probes (docs/reboot/p2_design.md,
appendix). Each list is [config, controller, scope, K, seed] rows for
run_grid.py. K = 1 runs one seed: without jitter to vary, every seed of a
K = 1 cell replays the same trajectory (p1_design.md appendix)."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def grid(configs, controllers, scope, ks, seeds):
    rows = []
    for config in configs:
        for controller in controllers:
            for k in ks:
                for seed in ([1] if k == 1 else seeds):
                    rows.append([config, controller, scope, k, seed])
    return rows


SEEDS = list(range(1, 6))
SPEC_SEEDS = list(range(1, 7))

# Design probe sizes: 5 seeds (6 for the specialization sweep). Phase A
# reruns every cell it relies on at 30 seeds (p1_phaseA.md: a 10-seed
# scripted difference reversed at 30).
PROBES = {
    # Specialization: the phase 3 crossover question on 1x physics.
    "spec": grid(["spec_1x"], ["v1", "v2"], "global",
                 [1, 8, 16, 24, 32, 48, 64], SPEC_SEEDS),
    # Depletion and its stationary twin (level0_1x differs in one node).
    "nonstat": grid(["nonstat_1x", "level0_1x"], ["v1", "v2"], "global",
                    [1, 16, 32, 48], SEEDS),
    # Scale: the four-scientist config under a global gate (the serial
    # budget of phase 3) and a per-scientist gate (the per-agent runner).
    "scale_global": grid(["scale4_1x"], ["v1", "v2"], "global",
                         [1, 16, 32, 48], SEEDS),
    "scale_pa": grid(["scale4_1x", "level0_1x"], ["v1", "v2"], "per_agent",
                     [32, 64, 96], SEEDS),
    # Specialization under the per-scientist gate, the scripted match for
    # per-agent model teams.
    "spec_pa": grid(["spec_1x"], ["v1", "v2"], "per_agent",
                    [32, 48, 64, 96], SEEDS),
    # The thaw ramp and its stationary base.
    "thaw": grid(["thaw_econ133_1x", "econ_m133_b50_1x"], ["v1", "v2"],
                 "global", [1, 8, 16, 24, 32], SEEDS),
    # Probe configs (episodes/zz_probe_*, written by depletion_probe_config.py
    # and scale_probe_config.py, never committed): depletion on the Tight
    # economy, and the matched-load scale ladder on the Tight economy.
    "dep_e133b50": grid(["zz_probe_dep_e133b50_q100"], ["v1", "v2"], "global",
                        [1, 8, 16, 24, 32], SEEDS),
    # The depletion ladder's looser rungs (Q = 125 and 150).
    "dep_ladder": grid(["zz_probe_dep_e133b50_q125", "zz_probe_dep_e133b50_q150"],
                       ["v2"], "global", [16, 24, 32], SEEDS)
    + grid(["zz_probe_dep_e133b50_q125", "zz_probe_dep_e133b50_q150"],
           ["v1"], "global", [24], SEEDS),
    # A leaner far node after depletion (zone-4 cryo regen halved).
    "dep_far50": grid(["zz_probe_dep_e133b50_q100_far50"], ["v1", "v2"], "global",
                      [16, 24], SEEDS),
    # A far power node with quality 0.4 (one power unit per gather, not two).
    "dep_farq40": grid(["zz_probe_dep_e133b50_q100_farq40"], ["v1", "v2"], "global",
                       [8, 16, 24], SEEDS),
    # A far power node with a smaller stock (quantity_max 60 instead of 120).
    "dep_farm60": grid(["zz_probe_dep_e133b50_q100_farm60"], ["v1", "v2"], "global",
                       [8, 16, 24], SEEDS),
    # The same lean far source on the loose L0 economy (nonstat_1x's base).
    "dep_l0_lean": grid(["zz_probe_dep_l0_q100_farq40", "zz_probe_dep_l0_q100_farm40"],
                        ["v1", "v2"], "global", [16, 32], SEEDS),
    # The plague member (coordinator decision 1): an at_tick plague on the
    # zone-3 cryo node at tick T, written by plague_probe_config.py.
    "plague": grid([f"zz_probe_plague_t{t}" for t in (3000, 6000, 9000, 12000, 15000)],
                   ["v1", "v2"], "global", [16, 24], SEEDS)
    + grid([f"zz_probe_plague_t{t}" for t in (3000, 6000, 9000, 12000, 15000)],
           ["v1", "v2"], "per_agent", [32], SEEDS),
    # The ladder with buffers and processing slots scaled too ("full").
    "scale_full": grid(["zz_probe_scale4f_e133b50", "zz_probe_scale3f_e133b50"],
                       ["v1", "v2"], "per_agent", [16, 32], SEEDS),
    "scale_matched": grid(
        ["zz_probe_scale4_e133b50", "zz_probe_scale3_e133b50", "econ_m133_b50_1x"],
        ["v1", "v2"], "per_agent", [16, 32, 48, 64], SEEDS),
}


def main() -> int:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    every = []
    for name, rows in PROBES.items():
        (out_dir / f"cells_{name}.json").write_text(json.dumps(rows))
        every.extend(rows)
        print(name, len(rows))
    (out_dir / "cells_all.json").write_text(json.dumps(every))
    print("all", len(every))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the P2 phase A scripted cells (docs/reboot/p2_design.md section 6, A2
and A3) through tools/experiments/run_level_matrix.py, as chunks of
conditions into rebuttal/runs/reboot_p2_phaseA_<name>_v1.

Usage, from the repository root:

  .venv/bin/python docs/reboot/p2_probes/phaseA/run_phaseA.py main [WORKERS] [reverse]
  .venv/bin/python docs/reboot/p2_probes/phaseA/run_phaseA.py wp1 [WORKERS]

"main" is every cell on a committed config: B2a (SPEC), B1b (E133B50 and
THAW), the B1a loose pair (L0 and NONSTAT) and the B2b loose reference
(SCALE4), pass-rule cadences first. "wp1" is the cells on WP1's members
(SM3, SM4, FRONTFOG), which need those configs committed. "reverse" walks the
chunks backwards, so a second runner can share the work: run_level_matrix
resumes by condition and seed, and its per-condition lock keeps two runners
off one condition. DEP (deplete_1x) is not listed: WP1 runs the plague-tick
rule itself, and the member exists only for an accepted tick.

Seeds 1 to 30, jitter CV 0.5, release binary. After each chunk the metrics
logs older than ten minutes are deleted except seed 1's (a metrics log is
about 3 MB, and the summary rows already hold what the pass rules use).
"""
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RUNS = REPO / "rebuttal" / "runs"
PRUNE_AGE_SECONDS = 600

V12 = ("heuristic", "heuristic_v2")
MIS = ("heuristic_mis03_tick", "heuristic_v2_mis03_tick")
ALL4 = V12 + MIS
FOGT = ("heuristic_mem", "heuristic_comms")

DIRS = {
    "spec_global": ("spec", "global"),
    "spec_pa": ("spec", "per_agent"),
    "thaw_global": ("thawfront", "global"),
    "thaw_pa": ("thawfront", "per_agent"),
    "deplete_global": ("deplete", "global"),
    "deplete_pa": ("deplete", "per_agent"),
    "scale_global": ("scalem", "global"),
    "scale_pa": ("scalem", "per_agent"),
    "frontfog_global": ("thawfront", "global"),
    "frontfog_pa": ("thawfront", "per_agent"),
}


def chunk(name, levels, controllers, ks):
    family, scope = DIRS[name]
    arm = "k{}" if scope == "global" else "per_agent_k{}"
    conds = [f"{c}_{lv}_{arm.format(k)}" for lv in levels for c in controllers for k in ks]
    return name, family, scope, ks, conds


MAIN = [
    # pass-rule cells first
    chunk("spec_global", ["SPEC"], V12, [8, 16, 24, 32]),
    chunk("thaw_global", ["E133B50", "THAW"], ALL4, [16]),
    chunk("thaw_pa", ["E133B50", "THAW"], ALL4, [32]),
    chunk("spec_global", ["SPEC"], MIS, [16, 32]),
    chunk("spec_pa", ["SPEC"], ALL4, [32]),
    chunk("scale_pa", ["SCALE4"], ALL4, [16]),
    chunk("scale_pa", ["SCALE4"], V12, [32]),
    chunk("deplete_pa", ["L0", "NONSTAT"], V12, [16, 32]),
    chunk("deplete_pa", ["L0", "NONSTAT"], MIS, [32]),
    chunk("deplete_global", ["L0", "NONSTAT"], ALL4, [16]),
    chunk("thaw_pa", ["E133B50"], V12, [16]),
    # the rest of the grids of p2_design.md section 4
    chunk("spec_global", ["SPEC"], V12, [1, 12, 20, 48, 64]),
    chunk("spec_pa", ["SPEC"], V12, [16, 24, 48, 64, 96]),
    chunk("thaw_global", ["E133B50", "THAW"], V12, [8, 12, 20, 24, 32, 48]),
    chunk("thaw_pa", ["THAW"], V12, [16]),
    chunk("thaw_pa", ["E133B50", "THAW"], V12, [24, 48, 64]),
    chunk("deplete_global", ["L0", "NONSTAT"], V12, [8, 12, 20, 24, 32, 48]),
    chunk("deplete_pa", ["L0", "NONSTAT"], V12, [24, 48, 64]),
    chunk("scale_global", ["SCALE4"], V12, [8, 16, 24, 32]),
    chunk("scale_global", ["SCALE4"], MIS, [16]),
    chunk("scale_pa", ["SCALE4"], MIS, [32]),
    chunk("scale_pa", ["SCALE4"], V12, [24, 48, 64]),
]

WP1 = [
    chunk("scale_pa", ["SM3", "SM4"], ALL4, [16]),
    chunk("scale_pa", ["SM3", "SM4"], ALL4, [32]),
    chunk("frontfog_global", ["FRONTFOG"], FOGT, [16]),
    chunk("frontfog_pa", ["FRONTFOG"], FOGT, [32]),
    chunk("scale_pa", ["SM3", "SM4"], V12, [24, 48, 64]),
    chunk("scale_global", ["SM3", "SM4"], V12, [8, 16, 24, 32]),
    chunk("scale_global", ["SM3", "SM4"], MIS, [16]),
]


def prune(out_dir: Path) -> None:
    cutoff = time.time() - PRUNE_AGE_SECONDS
    for path in out_dir.glob("*/metrics/*.bin"):
        try:
            if not path.name.endswith("_s1_a1.bin") and path.stat().st_mtime < cutoff:
                path.unlink()
        except FileNotFoundError:
            pass


def main() -> None:
    which = sys.argv[1] if len(sys.argv) > 1 else "main"
    workers = sys.argv[2] if len(sys.argv) > 2 else "6"
    chunks = {"main": MAIN, "wp1": WP1}[which]
    if "reverse" in sys.argv[3:]:
        chunks = list(reversed(chunks))
    for name, family, scope, ks, conds in chunks:
        out = RUNS / f"reboot_p2_phaseA_{name}_v1"
        cmd = [
            str(REPO / ".venv" / "bin" / "python"),
            str(REPO / "tools" / "experiments" / "run_level_matrix.py"),
            "--out-dir", str(out), "--batch-id", out.name,
            "--family", family, "--scripted-gate-scope", scope,
            "--scripted-k-grid", ",".join(str(k) for k in ks),
            "--conditions", ",".join(conds), "--seeds", "1-30",
            "--scripted-workers", workers,
            "--sim-binary", str(REPO / "target" / "release" / "thaw-sim"),
            "--registration", "none",
        ]
        start = time.time()
        print(f"=== {name} {family} {scope} {ks} {len(conds)} conditions", flush=True)
        result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
        tail = (result.stdout + result.stderr).strip().splitlines()[-2:]
        print(f"    rc={result.returncode} {time.time() - start:.0f}s {tail}", flush=True)
        prune(out)
    print("ALL CHUNKS DONE", flush=True)


if __name__ == "__main__":
    main()

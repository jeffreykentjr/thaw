"""Summarize the P1 phase A v2 runs (docs/reboot/p1_phaseA.md).

Usage, from the repository root:

  .venv/bin/python docs/reboot/p1_probes/phaseA_v2/summarize_phaseA.py \\
      rebuttal/runs/reboot_p1_phaseA_*_v2

Reads summary.jsonl from each run directory (latest attempt per condition and
seed, infrastructure failures out, as tools/experiments/fog_readouts.py does)
and prints:

- every cell's mean and median survival fraction, with a 95 percent bootstrap
  interval of the mean;
- the seed-paired differences the phase A checks name, with 95 percent
  percentile bootstrap intervals over seeds (10,000 resamples, RNG seed 0, as
  docs/reboot/p1_probes/calib/summarize_calib.py), and for A4 the 90 percent
  interval against the [-0.02, 0.02] margin;
- the D8-v3 tolerance of every curve with at least three grid points, from
  tools/paper/compute_tolerance.py on the nominal K axis (command gap = K) with
  its seed bootstrap, as the WP2 calibration did;
- when the action logs are present, scientist 1's decision turns and mistakes
  per episode for the mistake cells.

Cells are keyed by (controller, level, scope, K); cells with the same key in
two run directories must agree seed for seed, and the script says so if not.
"""
import collections
import glob
import json
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools" / "experiments"))
from tools.paper import compute_tolerance as ct  # noqa: E402
import fog_readouts as fr  # noqa: E402

GRID_GLOBAL = (8, 12, 16, 20, 24, 32)
GRID_PER_AGENT = (16, 24, 32, 48)
GATES = (("global", 16), ("per_agent", 32))
MARGIN = 0.02


def boot(diffs, lo_q=0.025, hi_q=0.975, n=10000):
    rng = random.Random(0)
    m = []
    for _ in range(n):
        s = [rng.choice(diffs) for _ in diffs]
        m.append(sum(s) / len(s))
    m.sort()
    return m[int(lo_q * n)], m[int(hi_q * n) - 1]


def load(run_dirs):
    cells = collections.defaultdict(dict)
    conflicts = []
    for run_dir in run_dirs:
        for r in fr.latest_rows(fr.load_summary(Path(run_dir))):
            parsed = fr._arm_k(r.get("cadence_arm"))
            if parsed is None:
                continue
            key = (r["controller"], r["level"], parsed[0], parsed[1])
            old = cells[key].get(r["seed"])
            if old is not None and abs(old - r["survival_fraction"]) > 1e-12:
                conflicts.append((key, r["seed"], old, r["survival_fraction"]))
            cells[key][r["seed"]] = r["survival_fraction"]
    return cells, conflicts


def fmt_ci(lo, hi):
    return f"[{lo:+.3f}, {hi:+.3f}]"


def paired(cells, a, b, lo_q=0.025, hi_q=0.975):
    if a not in cells or b not in cells:
        return None
    seeds = sorted(set(cells[a]) & set(cells[b]))
    if len(seeds) < 3:
        return None
    d = [cells[a][s] - cells[b][s] for s in seeds]
    lo, hi = boot(d, lo_q, hi_q)
    return st.mean(d), lo, hi, len(seeds), sum(x == 0 for x in d)


def print_cells(cells):
    print("## Cells: survival fraction")
    print("controller level scope K n mean [95% CI] median wins")
    for key in sorted(cells, key=lambda k: (k[0], k[1], k[2], k[3])):
        v = [cells[key][s] for s in sorted(cells[key])]
        lo, hi = boot(v) if len(v) > 2 else (float("nan"), float("nan"))
        print(*key, len(v), f"{st.mean(v):.3f} [{lo:.3f}, {hi:.3f}]",
              f"{st.median(v):.3f}", sum(x == 1 for x in v))
    print()


def print_pairs(cells):
    print("## Seed-paired differences, mean [95% CI] n (zero-difference seeds)")
    rows = []
    for scope, grid in (("global", GRID_GLOBAL), ("per_agent", GRID_PER_AGENT)):
        for k in grid:
            rows += [
                ("oracle - blind", ("heuristic_mem", "FOGOPEN", scope, k),
                 ("heuristic_mem", "FOGR60", scope, k)),
                ("shared - blind", ("heuristic_shared", "FOGR60", scope, k),
                 ("heuristic_mem", "FOGR60", scope, k)),
                ("oracle - shared", ("heuristic_mem", "FOGOPEN", scope, k),
                 ("heuristic_shared", "FOGR60", scope, k)),
            ]
    for scope, k in GATES:
        for level in ("FOGR60", "FOGOPEN"):
            rows += [
                (f"comms - mem {level}", ("heuristic_comms", level, scope, k),
                 ("heuristic_mem", level, scope, k)),
                (f"shared - comms {level}", ("heuristic_shared", level, scope, k),
                 ("heuristic_comms", level, scope, k)),
            ]
        rows.append(("comms oracle gap (FOGOPEN - FOGR60)",
                     ("heuristic_comms", "FOGOPEN", scope, k),
                     ("heuristic_comms", "FOGR60", scope, k)))
    for name, a, b in rows:
        res = paired(cells, a, b)
        if res is None:
            continue
        mean, lo, hi, n, zeros = res
        print(f"{name:40s} {a[2]:9s} K={a[3]:<3d} {mean:+.3f} {fmt_ci(lo, hi)} "
              f"n={n} ({zeros})")
    print()
    print("## A4: comms - mem on FOGOPEN, 90% interval against "
          f"[-{MARGIN}, {MARGIN}] (TOST at 5%)")
    for scope, k in GATES:
        res = paired(cells, ("heuristic_comms", "FOGOPEN", scope, k),
                     ("heuristic_mem", "FOGOPEN", scope, k), 0.05, 0.95)
        if res is None:
            continue
        mean, lo, hi, n, zeros = res
        verdict = "PASS" if -MARGIN < lo and hi < MARGIN else "FAIL"
        print(f"{scope} K={k}: {mean:+.4f} 90% {fmt_ci(lo, hi)} n={n} "
              f"zero-diff seeds {zeros}: {verdict}")
    print()


MIS_VARIANTS = ("mis03", "mis03_tick", "mis", "mis_tick")


def print_error_survival(cells):
    print("## Error survival: mistaken teammate (scientist 1)")
    print("variant: mis = rate 0.1, mis03 = rate 0.03; _tick = per-tick schedule")
    for scope, k in GATES:
        for level in ("FOGR60", "FOGOPEN"):
            for v in MIS_VARIANTS:
                mem = (f"heuristic_mem_{v}", level, scope, k)
                com = (f"heuristic_comms_{v}", level, scope, k)
                if mem not in cells or com not in cells:
                    continue
                m = st.mean(cells[mem].values())
                c = st.mean(cells[com].values())
                res = paired(cells, com, mem)
                if res is None:
                    continue
                d = f"{res[0]:+.3f} {fmt_ci(res[1], res[2])} n={res[3]} ({res[4]})"
                lose_m = paired(cells, ("heuristic_mem", level, scope, k), mem)
                lose_c = paired(cells, ("heuristic_comms", level, scope, k), com)
                extra = ""
                if lose_m and lose_c:
                    extra = (f" | cost of the mistakes: mem {lose_m[0]:+.3f} "
                             f"{fmt_ci(lose_m[1], lose_m[2])}, comms {lose_c[0]:+.3f} "
                             f"{fmt_ci(lose_c[1], lose_c[2])}")
                print(f"{scope:9s} K={k:<3d} {level:7s} {v:10s} mem {m:.3f} "
                      f"comms {c:.3f} comms-mem {d}{extra}")
    print()


def print_tolerances(cells):
    print("## D8-v3 tolerance on the nominal K axis, [95% seed bootstrap]")
    curves = collections.defaultdict(list)
    for (controller, level, scope, k), by_seed in cells.items():
        curves[(controller, level, scope)].append((k, by_seed))
    for key in sorted(curves):
        rows = []
        for k, by_seed in sorted(curves[key]):
            v = list(by_seed.values())
            rows.append(ct.ScriptedRow(
                controller=key[0], condition_id=key[1], condition_code=key[1],
                jitter_cv=0.5, requested_gap=k, n_seeds=len(v),
                median_survival=round(st.median(v), 6), mean_survival=st.mean(v),
                command_gap_median=float(k), command_gap_mean_runner=None,
                command_gap_mean_merged=None, command_gap_median_per_scientist=None,
                episodes_measured=len(v), simulator_sha12="", batch="phaseA_v2",
                samples=tuple(ct.SeedSample(s, x, float(k)) for s, x in by_seed.items()),
            ))
        if len(rows) < 3:
            continue
        res = ct.compute_tolerance(rows, collect_notes=False)
        bi = ct.bootstrap_tolerance(rows)
        medians = " ".join(f"{r.requested_gap}:{r.median_survival:.3f}" for r in rows)
        val = f"{res.value:.2f}" if isinstance(res.value, (int, float)) else res.value
        ci = (f"[{bi.ci_lo:.2f}, {bi.ci_hi:.2f}]"
              if bi.ci_lo is not None and bi.ci_hi is not None else "[-]")
        print(*key, "status", res.status, "value", val, ci,
              "defined", bi.defined_fraction, "| medians", medians)
    print()


def print_mistake_counts(run_dirs):
    print("## Mistake cells: scientist 1 decision turns and mistakes per episode "
          "(action logs)")
    agg = collections.defaultdict(list)
    for run_dir in run_dirs:
        for f in sorted(glob.glob(f"{run_dir}/*_mis*/actions/*.jsonl")):
            turns = mistakes = 0
            end = 0
            with open(f) as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    r = json.loads(line)
                    if r.get("step") is None:
                        continue
                    end = max(end, r.get("tick") or 0)
                    if r.get("agent_id") == 1:
                        turns += 1
                        mistakes += bool(r.get("mistake"))
            cond = Path(f).parts[-3]
            agg[cond].append((turns, mistakes, end))
    if not agg:
        print("(no action logs)")
    for cond, v in sorted(agg.items()):
        turns = st.mean(t for t, _, _ in v)
        mis = st.mean(m for _, m, _ in v)
        per_turn = sum(m for _, m, _ in v) / max(1, sum(t for t, _, _ in v))
        per_kt = 1000 * sum(m for _, m, _ in v) / max(1, sum(e for _, _, e in v))
        print(f"{cond:48s} n={len(v)} turns {turns:.0f} mistakes {mis:.1f} "
              f"per turn {per_turn:.3f} per 1000 ticks {per_kt:.2f}")
    print()


def main():
    run_dirs = sys.argv[1:]
    cells, conflicts = load(run_dirs)
    for c in conflicts:
        print("CONFLICT", c)
    print_cells(cells)
    print_pairs(cells)
    print_error_survival(cells)
    print_tolerances(cells)
    print_mistake_counts(run_dirs)


if __name__ == "__main__":
    main()

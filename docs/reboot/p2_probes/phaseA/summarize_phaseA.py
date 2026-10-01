"""Summarize the P2 phase A scripted runs (docs/reboot/p2_design.md section 6).

Usage, from the repository root:

  .venv/bin/python docs/reboot/p2_probes/phaseA/summarize_phaseA.py \\
      rebuttal/runs/reboot_p2_phaseA_*_v1 [rebuttal/runs/reboot_p1_phaseA_*_v2]

Reads summary.jsonl from each run directory (latest attempt per condition and
seed, infrastructure failures out, as tools/experiments/fog_readouts.py does)
and prints:

- every cell's mean and median survival fraction, with a 95 percent bootstrap
  interval of the mean;
- the A2 pass rules of section 6 that the present cells decide: the B2a
  crossover test (section 4.3), the B1b twin check and front cost, the B1a
  plague cost (and the loose pair), and the B2b ladder check and scale cost;
- the A3 error-survival costs (competent minus mistaken, seed-paired), and for
  B1a and B1b the interaction (axis cost with the mistake minus without);
- the D8-v3 tolerance of every curve with at least three grid points, from
  tools/paper/compute_tolerance.py on the nominal K axis, as P1 phase A did.

Differences are seed-paired, since the seed sets the gate's jitter draws and
the mistake times. Intervals are percentile bootstraps over seeds, 10,000
resamples, RNG seed 0. Cells are keyed by (controller, level, scope, K); cells
with the same key in two run directories must agree seed for seed, and the
script says so if not. "Holds" is median survival at least 0.9.
"""
import collections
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

V1, V2 = "heuristic", "heuristic_v2"
MIS = {V1: "heuristic_mis03_tick", V2: "heuristic_v2_mis03_tick"}
GATES = (("global", 16), ("per_agent", 32))
MARGIN = 0.02
HOLD = 0.9
B = 10000


def boot(diffs, lo_q=0.025, hi_q=0.975, n=B):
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


def combo(cells, terms, lo_q=0.025, hi_q=0.975):
    """Seed-paired linear combination sum(coef * cell) over the seeds every
    cell has: (mean, lo, hi, n, zero-difference seeds), or None."""
    if any(key not in cells for _coef, key in terms):
        return None
    seeds = sorted(set.intersection(*(set(cells[key]) for _c, key in terms)))
    if len(seeds) < 3:
        return None
    d = [sum(coef * cells[key][s] for coef, key in terms) for s in seeds]
    lo, hi = boot(d, lo_q, hi_q)
    return st.mean(d), lo, hi, len(seeds), sum(abs(x) < 1e-12 for x in d)


def paired(cells, a, b, lo_q=0.025, hi_q=0.975):
    return combo(cells, [(1, a), (-1, b)], lo_q, hi_q)


def fmt_res(res):
    if res is None:
        return "pending"
    mean, lo, hi, n, zeros = res
    if zeros == n:
        return f"{mean:+.3f} (0 on every seed, n={n})"
    return f"{mean:+.3f} {fmt_ci(lo, hi)} n={n} ({zeros} zero)"


def median(cells, key):
    return st.median(cells[key].values()) if key in cells else None


def holds(cells, key):
    m = median(cells, key)
    return None if m is None else m >= HOLD


def keys_for(cells, level, scope):
    return sorted({k for (c, lv, sc, k) in cells if lv == level and sc == scope})


def print_cells(cells):
    print("## Cells: survival fraction")
    print("controller level scope K n mean [95% CI] median horizon-wins")
    for key in sorted(cells, key=lambda k: (k[1], k[0], k[2], k[3])):
        v = [cells[key][s] for s in sorted(cells[key])]
        lo, hi = boot(v) if len(v) > 2 else (float("nan"), float("nan"))
        print(*key, len(v), f"{st.mean(v):.3f} [{lo:.3f}, {hi:.3f}]",
              f"{st.median(v):.3f}", sum(x == 1 for x in v))
    print()


def verdict(flag):
    return {True: "PASS", False: "FAIL", None: "pending"}[flag]


def print_b2a(cells):
    print("## B2a: the specialization crossover on spec_1x (section 4.3)")
    for scope in ("global", "per_agent"):
        for k in keys_for(cells, "SPEC", scope):
            res = paired(cells, (V2, "SPEC", scope, k), (V1, "SPEC", scope, k))
            if res is not None:
                print(f"v2 - v1 {scope:9s} K={k:<3d} {fmt_res(res)}")
    dense = []
    for k in (8, 16):
        res = paired(cells, (V2, "SPEC", "global", k), (V1, "SPEC", "global", k), 0.05, 0.95)
        ok = None if res is None else res[1] >= -MARGIN
        dense.append(ok)
        if res is not None:
            print(f"dense half, global K={k}: 90% interval {fmt_ci(res[1], res[2])} "
                  f"(inside [-{MARGIN}, +{MARGIN}] or above): {verdict(ok)}")
    sparse = []
    for k in (24, 32):
        res = paired(cells, (V2, "SPEC", "global", k), (V1, "SPEC", "global", k))
        ok = None if res is None else res[1] > 0
        sparse.append(ok)
        if res is not None:
            print(f"sparse half, global K={k}: 95% interval {fmt_ci(res[1], res[2])} "
                  f"above zero: {verdict(ok)}")
    first = None if None in dense else all(dense)
    second = True if True in sparse else (None if None in sparse else False)
    if first is None or second is None:
        text = "pending"
    elif first and second:
        text = ("division advantage at sparse commands; the crossover's dense "
                "half is absent or at the ceiling")
    elif second:
        text = ("division advantage at sparse commands, and dividing costs "
                "something at frequent commands")
    else:
        text = "no division advantage on 1x physics"
    print(f"verdict: {text}")
    print()


def print_axis_cost(cells, name, twin, member):
    print(f"## {name}: cost = {twin} minus {member}, seed-paired")
    for scope in ("global", "per_agent"):
        for k in keys_for(cells, member, scope):
            for ctrl in (V1, V2):
                res = paired(cells, (ctrl, twin, scope, k), (ctrl, member, scope, k))
                if res is not None:
                    print(f"{ctrl:13s} {scope:9s} K={k:<3d} {fmt_res(res)}")
    return


def print_b1b(cells):
    print_axis_cost(cells, "B1b thaw front", "E133B50", "THAW")
    for scope, k in GATES:
        key = (V2, "E133B50", scope, k)
        print(f"rule: twin E133B50 holds under v2 at {scope} K={k}: "
              f"median {median(cells, key)}: {verdict(holds(cells, key))}")
    print()


def print_frontfog(cells):
    print("## B1b composite: FOGR60 minus FRONTFOG, heuristic_mem and heuristic_comms")
    if not any(lv == "FRONTFOG" for (_c, lv, _s, _k) in cells):
        print("frontfog_1x not committed (WP1); pending")
    for scope, k in GATES:
        for ctrl in ("heuristic_mem", "heuristic_comms"):
            res = paired(cells, (ctrl, "FOGR60", scope, k), (ctrl, "FRONTFOG", scope, k))
            if res is not None:
                print(f"{ctrl:15s} {scope:9s} K={k:<3d} {fmt_res(res)}")
    print()


def print_b1a(cells):
    if any(lv == "DEP" for (_c, lv, _s, _k) in cells):
        print_axis_cost(cells, "B1a plague cost", "E133B50", "DEP")
        res = paired(cells, (V1, "E133B50", "per_agent", 32), (V1, "DEP", "per_agent", 32))
        twin = holds(cells, (V1, "E133B50", "per_agent", 32))
        ok = None if res is None or twin is None else (res[1] > 0 and twin)
        print(f"rule: v1 plague cost at per-scientist K=32 {fmt_res(res)}, above zero, "
              f"and the twin holds under v1 (median "
              f"{median(cells, (V1, 'E133B50', 'per_agent', 32))}): {verdict(ok)}")
    else:
        print("## B1a: deplete_1x not committed (WP1's plague-tick rule); "
              "plague cost pending or fallback (b)")
    print()
    print_axis_cost(cells, "B1a loose pair", "L0", "NONSTAT")
    print()


LADDER = (("E133B50", 2), ("SM3", 3), ("SM4", 4))


def print_b2b(cells):
    print("## B2b: the matched ladder (section 4.4)")
    for level, n in LADDER:
        key = (V1, level, "per_agent", 16)
        print(f"rule: N={n} ({level}) holds under v1 at per-scientist K=16: "
              f"median {median(cells, key)}: {verdict(holds(cells, key))}")
    for scope in ("per_agent", "global"):
        for k in keys_for(cells, "SM4", scope) or keys_for(cells, "SCALE4", scope):
            for ctrl in (V1, V2):
                res = paired(cells, (ctrl, "E133B50", scope, k), (ctrl, "SM4", scope, k))
                loose = paired(cells, (ctrl, "L0", scope, k), (ctrl, "SCALE4", scope, k))
                print(f"scale cost N=2 - N=4 {ctrl:13s} {scope:9s} K={k:<3d} "
                      f"{fmt_res(res)} | loose L0 - SCALE4 {fmt_res(loose)}")
    print()


def print_error_survival(cells):
    print("## A3 error survival: scientist 1 mistaken at 0.03, tick schedule")
    print("mistake cost = competent minus mistaken, seed-paired")
    levels = sorted({lv for (c, lv, _s, _k) in cells if c in MIS.values()})
    for scope, k in GATES:
        for level in levels:
            for ctrl in (V1, V2):
                res = paired(cells, (ctrl, level, scope, k), (MIS[ctrl], level, scope, k))
                if res is None:
                    continue
                print(f"{level:8s} {ctrl:13s} {scope:9s} K={k:<3d} "
                      f"competent {st.mean(cells[(ctrl, level, scope, k)].values()):.3f} "
                      f"mistaken {st.mean(cells[(MIS[ctrl], level, scope, k)].values()):.3f} "
                      f"cost {fmt_res(res)}")
    print("interaction: (twin - member) with the mistake minus without")
    for twin, member in (("E133B50", "THAW"), ("E133B50", "DEP"), ("L0", "NONSTAT"),
                         ("E133B50", "SM4"), ("E133B50", "SM3")):
        for scope, k in GATES:
            for ctrl in (V1, V2):
                terms = [(1, (MIS[ctrl], twin, scope, k)), (-1, (MIS[ctrl], member, scope, k)),
                         (-1, (ctrl, twin, scope, k)), (1, (ctrl, member, scope, k))]
                res = combo(cells, terms)
                if res is not None:
                    print(f"{member:8s} {ctrl:13s} {scope:9s} K={k:<3d} {fmt_res(res)}")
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
                episodes_measured=len(v), simulator_sha12="", batch="p2_phaseA_v1",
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


def main():
    run_dirs = sys.argv[1:]
    cells, conflicts = load(run_dirs)
    print(f"# P2 phase A scripted summary: {len(cells)} cells, "
          f"{sum(len(v) for v in cells.values())} episodes")
    print("runs:", " ".join(sorted(Path(d).name for d in run_dirs)))
    if conflicts:
        print(f"CONFLICTS between run directories: {len(conflicts)}")
        for c in conflicts[:20]:
            print("  ", c)
    print()
    print_b2a(cells)
    print_b1b(cells)
    print_frontfog(cells)
    print_b1a(cells)
    print_b2b(cells)
    print_error_survival(cells)
    print_cells(cells)
    print_tolerances(cells)


if __name__ == "__main__":
    main()

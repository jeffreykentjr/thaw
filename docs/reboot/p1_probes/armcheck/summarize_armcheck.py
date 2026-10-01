"""Summarize the P1 gate arm check (docs/reboot/p1_arm_check.md).

Usage, from the repository root:

  .venv/bin/python docs/reboot/p1_probes/armcheck/summarize_armcheck.py

Reads summary.jsonl from rebuttal/runs/reboot_p1_armcheck_v1/* and from the
phase A v2 per-scientist records, and prints:

- every scripted per-scientist cell on FOGOPEN and FOGR60 (seeds 1 to 20):
  mean and median survival with a 95 percent bootstrap interval of the mean,
  and the realized per-scientist action gap (achieved ticks over half the
  dispatch count);
- the seed-paired oracle gap (heuristic_mem on FOGOPEN minus the fogged cell)
  per K;
- every fake-provider cell (one trajectory each: the fake seats and the
  fogged maps have no seed-dependent randomness) with its realized
  per-scientist action gap and its send count;
- bands: the mean over the nine arms N-4..N+4 around N = 8, 16 and 32 (and
  the five fresh-delay arms 28..36), with a bootstrap interval of the paired
  FOGOPEN minus FOGR60 difference over the arms;
- the scripted survival linearly interpolated at a given realized gap, for
  placing a fake band on the scripted curve.

Intervals: percentile bootstrap, 10,000 resamples, RNG seed 0.

Directory prefixes under reboot_p1_armcheck_v1: fake_* ran at 42d0f641
(before the deadline fix), fix_* and fix8_* after it (8d804c58 and the
commit that added this script); fresh-delay runs are paused-clock runs, which
the fix does not change.
"""
import collections
import glob
import json
import os
import random
import re
import statistics as st
import sys

ROOT = os.path.join("rebuttal", "runs")
ARM = os.path.join(ROOT, "reboot_p1_armcheck_v1")


def rows(pattern):
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, pattern))):
        with open(path) as fh:
            out.extend(json.loads(line) for line in fh if line.strip())
    return out


def boot(xs, n=10000, seed=0):
    rng = random.Random(seed)
    ms = sorted(st.mean(rng.choice(xs) for _ in xs) for _ in range(n))
    return ms[int(0.025 * n)], ms[int(0.975 * n) - 1]


def scripted_cells():
    cells = collections.defaultdict(dict)
    sources = rows("reboot_p1_phaseA_*_v2/summary.jsonl") + rows(
        "reboot_p1_armcheck_v1/scripted/summary.jsonl")
    for r in sources:
        if r.get("gate_scope") != "per_agent" or "mis" in r["condition_id"]:
            continue
        if r["seed"] > 20 or r.get("infra_excluded"):
            continue
        gap = r["achieved_tick"] / (max(1, r["steps"]) / 2)
        cells[r["condition_id"]][r["seed"]] = (r["survival_fraction"], gap)
    return cells


def kval(cid):
    return int(cid.rsplit("_k", 1)[1])


def interp(cells, ctl, level, gap):
    pts = sorted(
        (st.mean(v[1] for v in c.values()), st.mean(v[0] for v in c.values()))
        for cid, c in cells.items()
        if cid.startswith(f"heuristic_{ctl}_{level}_per_agent_k") and kval(cid) >= 16
    )
    for (g0, s0), (g1, s1) in zip(pts, pts[1:]):
        if g0 <= gap <= g1:
            return s0 + (gap - g0) / (g1 - g0) * (s1 - s0)
    return None


def fake_cells():
    out = {}
    for path in sorted(glob.glob(os.path.join(ARM, "f*_*", "summary.jsonl"))):
        sub = os.path.basename(os.path.dirname(path))
        fam = "fix" if sub.startswith("fix") else "pre"
        pol = "comms" if "comms" in sub else "mem"
        fresh = re.search(r"fresh(\d+)", sub)
        with open(path) as fh:
            for line in fh:
                r = json.loads(line)
                if fresh:
                    kind, n = "fresh", int(fresh.group(1))
                elif r["cadence_arm"] == "paused":
                    kind, n = "paused", 0
                else:
                    kind, n = "assigned", int(r["cadence_arm"][len("assigned"):])
                acts = r.get("dispatch_turns") or 1
                sends = (r.get("realized_dispatch_count") or 0) - acts
                out[(fam, pol, kind, n, r["level"])] = (
                    r["survival_fraction"], r["achieved_tick"] / (acts / 2), max(0, sends),
                    r["cost_usd"], r["pricing_basis"],
                )
    return out


def main():
    cells = scripted_cells()
    print("Scripted per-scientist cells, seeds 1-20 (jitter CV 0.5)")
    for cid in sorted(cells, key=lambda c: (c.rsplit("_per_agent_k", 1)[0], kval(c))):
        v = cells[cid]
        s = [x[0] for x in v.values()]
        lo, hi = boot(s)
        gap = st.mean(x[1] for x in v.values())
        print(f"  {cid:42s} n={len(s):2d} mean {st.mean(s):.3f} [{lo:.3f}, {hi:.3f}]"
              f" median {st.median(s):.3f} gap {gap:.1f}")
    print("\nSeed-paired oracle gap: heuristic_mem FOGOPEN minus the FOGR60 cell")
    for k in sorted({kval(c) for c in cells}):
        oracle = cells.get(f"heuristic_mem_FOGOPEN_per_agent_k{k}")
        for ctl in ("mem", "comms"):
            blind = cells.get(f"heuristic_{ctl}_FOGR60_per_agent_k{k}")
            if not oracle or not blind:
                continue
            seeds = sorted(set(oracle) & set(blind))
            d = [oracle[s][0] - blind[s][0] for s in seeds]
            lo, hi = boot(d)
            print(f"  K={k:3d} {ctl:5s} n={len(d)} {st.mean(d):+.3f} [{lo:+.3f}, {hi:+.3f}]")

    fk = fake_cells()
    print("\nFake-provider cells (one trajectory each): survival, per-scientist action gap, sends")
    for fam in ("pre", "fix"):
        for pol in ("comms", "mem"):
            for kind in ("paused", "assigned", "fresh"):
                for n in sorted({k[3] for k in fk if k[:3] == (fam, pol, kind)}):
                    o = fk.get((fam, pol, kind, n, "FOGOPEN"))
                    b = fk.get((fam, pol, kind, n, "FOGR60"))
                    cell = lambda x: f"{x[0]:.3f} gap {x[1]:5.1f} sends {x[2]:3d}" if x else "-"
                    diff = f"{o[0] - b[0]:+.3f}" if o and b else ""
                    print(f"  {fam} {pol:5s} {kind:8s} N={n:2d}  FOGOPEN {cell(o)}  FOGR60 {cell(b)}  open-r60 {diff}")
    costs = {(x[3], x[4]) for x in fk.values()}
    print(f"  cost_usd and pricing_basis over every fake row: {sorted(costs)}")

    print("\nBands (mean over the arms in the range)")
    for fam, pol, kind, lo_n, hi_n in (
        ("fix", "comms", "assigned", 4, 12), ("fix", "mem", "assigned", 4, 12),
        ("pre", "comms", "assigned", 12, 20), ("fix", "comms", "assigned", 12, 20),
        ("pre", "mem", "assigned", 12, 20), ("fix", "mem", "assigned", 12, 20),
        ("pre", "comms", "assigned", 28, 36), ("fix", "comms", "assigned", 28, 36),
        ("pre", "mem", "assigned", 28, 36), ("fix", "mem", "assigned", 28, 36),
        ("pre", "comms", "fresh", 28, 36), ("pre", "mem", "fresh", 28, 36),
    ):
        ns = sorted(k[3] for k in fk if k[:3] == (fam, pol, kind)
                    and lo_n <= k[3] <= hi_n and k[4] == "FOGOPEN"
                    and (fam, pol, kind, k[3], "FOGR60") in fk)
        if not ns:
            continue
        o = [fk[(fam, pol, kind, n, "FOGOPEN")] for n in ns]
        b = [fk[(fam, pol, kind, n, "FOGR60")] for n in ns]
        d = [x[0] - y[0] for x, y in zip(o, b)]
        dlo, dhi = boot(d)
        og, bg = st.mean(x[1] for x in o), st.mean(x[1] for x in b)
        io, ib = interp(cells, "mem", "FOGOPEN", og), interp(cells, pol, "FOGR60", bg)
        fmt = lambda v: f"{v:.3f}" if v is not None else "-"
        print(f"  {fam} {pol:5s} {kind:8s} N {lo_n}-{hi_n} (n={len(ns)}): "
              f"FOGOPEN {st.mean(x[0] for x in o):.3f} [{min(x[0] for x in o):.3f}-{max(x[0] for x in o):.3f}] gap {og:.1f}; "
              f"FOGR60 {st.mean(x[0] for x in b):.3f} [{min(x[0] for x in b):.3f}-{max(x[0] for x in b):.3f}] gap {bg:.1f}; "
              f"open-r60 {st.mean(d):+.3f} [{dlo:+.3f}, {dhi:+.3f}]; "
              f"scripted at the same gap: FOGOPEN mem {fmt(io)}, FOGR60 {pol} {fmt(ib)}")


if __name__ == "__main__":
    sys.exit(main())

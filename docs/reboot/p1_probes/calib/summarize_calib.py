"""Summarize WP2 calibration runs of tools/probes/p1/fog_probe.py.

Cells are keyed by (config, mode, scope, K). Gaps are seed-paired:
oracle (fog_open_1x) minus blind (fog_r60_1x or another R), shared minus blind,
oracle minus shared; 95 percent percentile bootstrap over seeds, 10,000
resamples, RNG seed 0 (as tools/probes/p1/summarize.py). The D8-v3 tolerance
uses tools/paper/compute_tolerance.py on the nominal K axis (command gap = K),
with its seed bootstrap (2000 resamples, same seed draw at every K).
"""
import collections
import json
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path("~/code/thaw/.worktrees/w-aecaebdc19563c8f8")
sys.path.insert(0, str(ROOT))
from tools.paper import compute_tolerance as ct  # noqa: E402

H = 18000
cells = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for line in open(f):
        r = json.loads(line)
        if r["survival"] is None:
            print("MISSING", r["config"], r["mode"], r["k"], r["seed"], file=sys.stderr)
            continue
        scope = "per_agent" if "per_agent" in r["extra"] else "global"
        cells[(r["config"], r["mode"], scope, r["k"])][r["seed"]] = r["survival"] / H


def boot(diffs, n=10000):
    rng = random.Random(0)
    m = []
    for _ in range(n):
        s = [rng.choice(diffs) for _ in diffs]
        m.append(sum(s) / len(s))
    m.sort()
    return m[int(0.025 * n)], m[int(0.975 * n) - 1]


print("config mode scope K n mean median wins")
for key in sorted(cells):
    v = list(cells[key].values())
    print(*key, len(v), f"{st.mean(v):.3f}", f"{st.median(v):.3f}", sum(x == 1 for x in v))

print()
print("paired gaps: a minus b, mean [95% CI], n")
pairs = []
for (cfg, mode, scope, k) in sorted(cells):
    if mode == "blind":
        pairs.append((("fog_open_1x", "oracle", scope, k), (cfg, mode, scope, k)))
        pairs.append((("fog_r60_1x", "shared", scope, k), (cfg, mode, scope, k)))
    if mode == "shared":
        pairs.append((("fog_open_1x", "oracle", scope, k), (cfg, mode, scope, k)))
for a, b in pairs:
    if a not in cells or b not in cells or a[0] == b[0] and a[1] == b[1]:
        continue
    if a[1] == "shared" and b[0] != "fog_r60_1x":
        continue
    seeds = sorted(set(cells[a]) & set(cells[b]))
    if len(seeds) < 3:
        continue
    d = [cells[a][s] - cells[b][s] for s in seeds]
    lo, hi = boot(d)
    print(f"{a[0]}:{a[1]} - {b[0]}:{b[1]} {b[2]} K={b[3]}: "
          f"{st.mean(d):.3f} [{lo:.3f}, {hi:.3f}] n={len(seeds)}")

print()
print("D8-v3 tolerance on the nominal K axis, [95% seed bootstrap]")
curves = collections.defaultdict(list)
for (cfg, mode, scope, k), by_seed in cells.items():
    curves[(cfg, mode, scope)].append((k, by_seed))
for key in sorted(curves):
    rows = []
    for k, by_seed in sorted(curves[key]):
        v = list(by_seed.values())
        rows.append(ct.ScriptedRow(
            controller=key[1], condition_id=key[0], condition_code=key[0],
            jitter_cv=0.5, requested_gap=k, n_seeds=len(v),
            median_survival=round(st.median(v), 6), mean_survival=st.mean(v),
            command_gap_median=float(k), command_gap_mean_runner=None,
            command_gap_mean_merged=None, command_gap_median_per_scientist=None,
            episodes_measured=len(v), simulator_sha12="", batch="wp2",
            samples=tuple(ct.SeedSample(s, x, float(k)) for s, x in by_seed.items()),
        ))
    if len([r for r in rows if r.requested_gap >= 2]) < 3:
        continue
    res = ct.compute_tolerance(rows, collect_notes=False)
    bi = ct.bootstrap_tolerance(rows)
    grid = [r.requested_gap for r in rows]
    print(*key, "grid", grid, "status", res.status, "value", res.value,
          "ci", bi.ci_lo, bi.ci_hi, "defined", bi.defined_fraction)

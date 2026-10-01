# P2 WP1 record: the plague-tick rule and the P2 members

Free runs for `docs/reboot/p2_design.md` section 8, WP1. Release build of
`reboot/manifesto` at `524d570b` (no sim changes), shared 8-core machine,
2026-09-24.

## The plague-tick rule (section 4.1)

Candidates were built with `tools/levels/p2_axis_configs.py candidate <T>`
(`episodes/zz_probe_p2plague_t<T>.toml`, not committed). Scripted costs come from
`tools/probes/p2/run_grid.py` on `plague_cells.json`: v1 and v2, per-scientist
K = 32 and global K = 16, twin and all seven ticks, seeds 1 to 30 (960 rows in
`plague_rows.jsonl`, none failed). DP results are in `plague_dp.json`. The rule
is applied by

```
.venv/bin/python tools/levels/p2_axis_configs.py plague-rule \
    docs/reboot/p2_wp1/plague_rows.jsonl docs/reboot/p2_wp1/plague_dp.json
```

and its output is `plague_rule.txt`. Plague cost is twin minus member,
seed-paired, 95 percent percentile bootstrap (10,000 resamples, RNG seed 0).

| tick | DP (seeded from the twin, 2 h budget) | K = 1 replay | v1 cost, per-scientist K = 32 |
|---|---|---|---|
| 3000 | none in 30.7 million states | | +0.227 [+0.203, +0.252] |
| 4500 | none in 38.4 million states | | +0.211 [+0.183, +0.240] |
| 6000 | best 3.76, below 5 | | +0.076 [+0.051, +0.100] |
| 7500 | unfinished (11.24 at 85 min) | not run | +0.050 [+0.022, +0.077] |
| 9000 | 10.53 (stopped at 78 min) | win | +0.031 [+0.004, +0.058] |
| 12000 | 16.42, search complete | win | +0.069 [+0.038, +0.104] |
| 15000 | unfinished | | +0.007 [+0.001, +0.015] |

The twin holds under v1 at per-scientist K = 32 (median 0.919, mean 0.922).
Among the eligible ticks (9000, 12000), 12000 has the largest cost and its
interval is above zero: **the rule accepts T = 12000** and `deplete_1x` is
built with it. Fallback (b) does not apply.

The pick cannot change with the unfinished searches: 7500 and 15000 cost less
than 12000 at the rule's cadence, and 3000, 4500 and 6000, the only ticks that
cost more, did not certify in their budgets.

Notes:
- The 9000 search was stopped at 78 minutes once its schedule verified at 10.53
  and won its replay, to free memory; seven concurrent searches at 7 to 8 GB each
  had filled swap. 9000 is eligible either way, and it is not the pick.
- A schedule that gathers at the plagued node just before the tick can fail the
  replay gate: the DP assumes synchronized departures, and a serially dispatched
  scientist arrives after the plague. 15000's first 7-minute schedule failed
  this way. The accepted 12000 schedule replays with no skipped action and no
  overrun.
- At global K = 16 the v1 costs are small (12000: +0.007 [+0.001, +0.015]);
  v2 loses less than v1 at every tick, as section 4.1 expected.

## Certification (A1)

| member | schedule | K = 1 replay |
|---|---|---|
| `deplete_1x` | exhaustive, search complete, `verified_min` 16.42 | win, no overrun |
| `scalem3_1x` | exhaustive from the first-feasible seed (1.37), search complete in 536 s, 24.64 | win, no overrun |
| `scalem4_1x` | exhaustive from the first-feasible seed (0.18), search complete in 4502 s (6.7 million states), 32.85 | win, no overrun |
| `frontfog_1x` | byte copy of `thaw_econ133_1x`'s | win; economy hashes equal `thaw_econ133_1x`'s |

The ladder's verified minima scale with its buffers (x 1.5 and x 2). Both ladder
members replay with zero overrun, so they do not need the 12-tick tolerance
`scale4_1x` has. Static load per scientist is 0.535 at N = 2, 3 and 4, and
the do-nothing loss tick is 4011 at every N. The static analyzer calls
`deplete_1x` marginal, as section 4.1 defect 3 expects.

`docs/reboot/witness/p2_axes.json` records the four members (section 10,
decision 10). `bevy019_full.json` (all 16), `fog_p1.json` and the
`baseline_bevy018.json` pair still pass.

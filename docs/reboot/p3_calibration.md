# P3 calibration (WP2): the twin grid and the B3b and B3a ladders

Run 2026-09-24 and 25 on `wip/p3-wp3`, with the release sim built from
`origin/reboot/manifesto` at `15581da2` (no sim change on this branch).
Free scripted episodes only; no model calls. The order is section 17's:
review R11's twin grid first, then the B3b and B3a ladders (sections 1 to
3, controllers at `399023dc`), then the coordinator's B3b redesign round
(section 4) and A1 (section 5). Seeds 1 to 30, jitter CV 0.5. Intervals are
95 percent percentile bootstraps of the mean (10,000 resamples, RNG seed
0); differences are paired by seed. "Holds" is median survival at least
0.9.

**In short.**

- **B3b has a member: leviathans in the station zone.** On the spec's ladder
  (leviathans in zone 3, per-scientist K = 32) no rung had a holding
  witness: every rally halts the whole three-scientist economy (sections 1
  and 2). In the redesign round (section 4) the first configuration to pass
  the rule, with an oracle that chooses per leviathan and a minimum effect
  of +0.03, is two leviathans in zone 0 staying 1800 ticks, declared at
  per-scientist K = 16: twin 1.000 (30 of 30 at the horizon), choosing
  oracle 1.000, wait-out cost +0.339 [+0.266, +0.419], and R minus W
  +0.161 [+0.094, +0.240]. That is `levm3_1x`; `foglev_1x` is it fogged.
- **Candidate (b) was not accepted.** Zone 3 at K = 16 passed the original
  rule's letter at the ceiling (R minus W +0.004), too small for model runs
  to see; the coordinator added the minimum effect.
- **B3a falls back** (section 3). The threat cost is above zero on every
  rung (+0.086 to +0.154), but T, as specified, does far worse than the
  blind team (T minus B -0.23 to -0.40), so no rung is eligible. The
  coordinator certified threshold 45, damage 40 (the largest threat cost,
  +0.154) as `stkm2_1x`, a working mechanic with no gate run.
- **A1:** section 5.
- **`p3_fauna.json`:** section 7.

## 1. The twin grid (review R11)

`scalem3_1x`, v1 (stock heuristic), per-scientist K = 32, seeds 1 to 30:
mean 0.936 [0.918, 0.955], median 0.942, 7 of 30 at the horizon, lowest
0.839. The twin holds, so B3b's declared per-scientist cadence is K = 32, and
A1's per-scientist cadence (section 6.3) follows it. P2's probe had 0.915 on
5 seeds; the design probe's thawed-zone twin (0.786) was the 7 percent drain
rise, which the direct trigger avoids.

Rows: `docs/reboot/p3_wp2/twin_rows.jsonl` (cells `twin_cells.json`).

## 2. B3b ladder (section 6.1)

Members are `scalem3_1x` with `natural_spawns = false` and a
`schedule_draw` of 2 leviathans in zone 3, arrivals in [2000, 14000],
`min_gap` 2000, at the listed departure. The extension rung (departure
7200, count 2, slack 2800) was run because no ladder rung passed.

| rung | W (never repels) | R (rally) | O (rally with the schedule) | wait-out cost (twin - W) | R - W | O - R | O holds |
|---|---|---|---|---|---|---|---|
| D900 | 0.951 [0.929, 0.971], med 0.976, 13 at horizon | 0.836 [0.826, 0.847], med 0.834 | 0.850 [0.837, 0.864], med 0.848 | -0.015 [-0.035, +0.006] | -0.115 [-0.139, -0.089] | +0.014 [-0.003, +0.031] | no |
| D1800 | 0.926 [0.898, 0.952], med 0.943, 10 | 0.834 [0.820, 0.848], med 0.841 | 0.840 [0.827, 0.851], med 0.843 | +0.011 [-0.022, +0.045] | -0.091 [-0.117, -0.065] | +0.005 [-0.012, +0.022] | no |
| D3600 | 0.870 [0.838, 0.901], med 0.868, 5 | 0.825 [0.785, 0.857], med 0.832, 1 | 0.846 [0.828, 0.863], med 0.853 | +0.067 [+0.035, +0.097] | -0.045 [-0.087, -0.006] | +0.021 [-0.016, +0.063] | no |
| D7200 (extension) | 0.763 [0.742, 0.786], med 0.767 | 0.838 [0.823, 0.853], med 0.841 | 0.827 [0.813, 0.843], med 0.814 | +0.173 [+0.141, +0.203] | +0.075 [+0.044, +0.104] | -0.011 [-0.034, +0.013] | no |

Mechanics per episode, from the fauna log (means over 30 seeds):

| rung | team | ticks the zone was blocked | leviathans repelled | repel completions | arrival to repel |
|---|---|---|---|---|---|
| D900 to D7200 | W | 1802, 3574, 6590, 8218 | 0 | 0 | |
| D900 to D7200 | R | about 1360 to 1410 | 1.93 to 2 of 2 | 12.4 to 13.5 | 680 ticks (T_rally is 592) |
| D900 to D7200 | O | about 130 | 2 of 2 | 10.5 to 11.1 | 64 ticks |

**Applying the rule.** The twin holds. No rung is eligible, because on no
rung does O hold (medians 0.814 to 0.853). The wait-out cost is above zero
on D3600 and D7200 only. So the rule selects nothing, the extension rung
does not rescue it, and the fallback clause "if that fails too, B3b is
certified as a working mechanic ... on the eligible rung with the largest
wait-out cost" has no eligible rung to use. The spec's last clause governs:
**"If no rung has a holding witness, P3 stops and records why before any
paid run."**

**Why no witness holds.** The rally works: R repels about 684 ticks after
each arrival (T_rally is 592, plus up to one 32-tick command gap and the
repels), and O repels 64 ticks after it. But O's survival does not depend on
the departure time (0.81 to 0.85 on all four rungs), and it sits about 0.09
under the twin: the two rallies cost it about 0.09 whatever they save.
Each rally takes all three scientists off their loops at once (a trip of up
to 460 ticks each way, two repels at about 0.36 energy per tick, and the
regeneration after), and on the `scalem3_1x` map with per-scientist K = 32
that costs more than W loses by waiting out a short block. W loses little
up to departure 1800 because zone 4's cryo stays reachable through zone 3
(review R7). Only at departure 7200 does the block cost more than the rally
(R minus W +0.075), but by then no team holds.

The first pass of the ladder found two controller defects, fixed in
`399023dc` before the rows above were run: a rallying scientist whose trip
would make it late waited instead of working a nearer zone, and the oracle
waited in the leviathan zone from twice T_rally before the spawn instead of
from its leave tick. Before the fix O was lower still (medians 0.787 to
0.796); W is unaffected by both, so its rows are kept from the first pass.

Rows: `docs/reboot/p3_wp2/lev_rows.jsonl` (cells `lev_cells.json`); the
rule's output: `lev_rule.txt`.

## 3. B3a ladder (section 6.2)

Members are `econ_m133_b50_1x` with `natural_spawns = false` and one
scheduled stalker from tick 1 in zone 3 (near cryo) and in zone 1
(geothermal and xenoflora), at the listed stationary threshold and strike
damage (percent of max energy). B is the fauna-blind v2; T and TO are
v2-based (see `p3_wp3_notes.md`). The twin under v2: mean 0.954 [0.935,
0.971], median 0.982, 3 at the horizon; it holds.

| rung | B (v2) | T | TO | threat cost (twin - B) | T - B | T or TO holds |
|---|---|---|---|---|---|---|
| threshold 45, damage 25 | 0.863 [0.853, 0.873], med 0.869 | 0.461 [0.443, 0.480], med 0.448 | same as T | +0.091 [+0.072, +0.109] | -0.403 [-0.424, -0.382] | no |
| 45, 40 | 0.800 [0.787, 0.813], med 0.810 | 0.433 [0.417, 0.450], med 0.428 | same | +0.154 [+0.129, +0.177] | -0.367 [-0.385, -0.348] | no |
| 60, 25 | 0.868 [0.856, 0.879], med 0.870 | 0.634 [0.614, 0.654], med 0.648 | same | +0.086 [+0.064, +0.107] | -0.233 [-0.255, -0.213] | no |
| 60, 40 | 0.824 [0.809, 0.838], med 0.823 | 0.560 [0.539, 0.582], med 0.540 | same | +0.130 [+0.106, +0.153] | -0.264 [-0.289, -0.237] | no |

| rung | team | strikes | energy lost to strikes | hunts | ticks exhausted |
|---|---|---|---|---|---|
| 45, 25 | B / T | 19.6 / 4.6 | 491 / 116 | 23.0 / 11.2 | 0 / 0 |
| 45, 40 | B / T | 16.8 / 4.8 | 671 / 193 | 19.4 / 10.0 | 1167 / 0 |
| 60, 25 | B / T | 18.8 / 6.5 | 471 / 162 | 20.4 / 14.1 | 0 / 0 |
| 60, 40 | B / T | 16.2 / 6.2 | 646 / 249 | 17.6 / 12.3 | 633 / 0 |

**Applying the rule.** The twin holds and the threat cost is above zero on
every rung, but neither T nor TO holds on any rung, so none is eligible.
Section 6.2's fallback applies: **B3a is certified as a working mechanic
with its measured costs and gets no gate run in P3.**

**Why T loses.** T cuts strikes by a factor of three to four, but its
anticipation rule (no gather that would carry the stationary count past the
threshold while a stalker is in view) allows one gather per visit at K = 32:
a gather is 15 ticks and the next command comes about 32 ticks later, so the
count is past 45 or 60 by the second gather. Every node the Tight economy
relies on for thermal, biofilter and near cryo sits in a den zone, so T
makes about four times the trips. Section 6.2 (review R13) expected T's
value at K = 32 to come from anticipation; on this map anticipation costs
more than the strikes. TO equals T exactly, as section 6.2 predicted under
full vision (the stalkers are always in view).

Rows: `docs/reboot/p3_wp2/stk_rows.jsonl` (cells `stk_cells.json`); the
rule's output: `stk_rule.txt`.

## 4. The B3b redesign round (coordinator, 2026-09-24 and 25)

Sections 2 and 3 went to the coordinator, who kept B3b open for one free
redesign round aimed at the cause found in section 2: with exactly three
scientists and a threshold-3 repel, every rally halts the whole economy.
Scripted only, 30 seeds, detached grids. The changes:

- **The oracle chooses per leviathan.** O may now rally on a leviathan or
  wait it out. It is scored as the best, per seed, of W (wait on every one)
  and every oracle plan run (`--oracle-plan`, R or W per scheduled
  leviathan: RR, RW, WR). This is a hindsight choice among the plans, the
  witness of what an oracle that knows the schedule can reach. "O always"
  (rally on every one) is reported beside it.
- **A minimum effect.** A pass now also needs R minus W of at least +0.03
  (coordinator, 2026-09-25), besides its interval above zero. The reason:
  a card exists so that model runs can show whether a model does the joint
  action, and P3's model batches are 10 seeds a card. Candidate (b) below
  passed the original rule at +0.004, a difference no 10-seed model run
  could tell from zero, so a pass must be large enough for those runs to
  see.
- **A larger team rallies a subset.** On a team larger than the threshold,
  only the threshold's lowest ids answer a rally (common knowledge), so the
  rest stay on the economy.
- **Two controller fixes** found on the way (`p3_wp3_notes.md`): after its
  leave tick a scientist that cannot rally may go home, and a scientist
  that missed a rally does not go alone. The R team was rerun on every
  candidate after the fixes; no R result changed on these full-vision
  grids (the fixes matter under fog).

Candidates, in the coordinator's order, then the tuning of (c):

| candidate | twin (v1) | rung | W | R | O (choosing) | wait-out cost | R - W | verdict |
|---|---|---|---|---|---|---|---|---|
| (a) `scalem4_1x`, zone 3, per-sci K = 32 | 0.941, med 0.951 | D3600 | 0.885 | 0.890 | 0.955, med 0.980 | +0.055 [+0.017, +0.094] | +0.005 [-0.034, +0.043] | R - W not above zero |
| | | D7200 | 0.780 | 0.870 | 0.890, med 0.893 | +0.160 [+0.128, +0.192] | +0.090 [+0.053, +0.127] | O does not hold |
| (b) `scalem3_1x`, zone 3, per-sci K = 16 | 1.000 (30 of 30) | D3600 | 1.000 | 1.000 | 1.000 | +0.000 | +0.000 | no wait-out cost |
| | | D7200 | 0.996 | 1.000 | 1.000 | +0.004 [+0.000, +0.008] | +0.004 [+0.000, +0.008] | passed the original rule's letter at the ceiling; not accepted (coordinator), and below the +0.03 minimum |
| (c) `scalem3_1x`, zone 0 (the station zone), per-sci K = 32 | 0.936, med 0.942 | D900 | 0.730 | 0.764 | 0.906, med 0.898 | +0.206 [+0.182, +0.232] | +0.034 [+0.008, +0.064] | O median 0.898 |
| | | D1800 | 0.530 | 0.567 | 0.882, med 0.870 | +0.406 [+0.363, +0.451] | +0.036 [+0.002, +0.075] | O does not hold |
| | | D3600 | 0.427 | 0.547 | 0.875, med 0.871 | +0.509 [+0.483, +0.535] | +0.120 [+0.064, +0.179] | O does not hold |
| **(c) at per-sci K = 16** | 1.000 (30 of 30) | D900 | 0.960, med 1.000 | 0.950 | 1.000 | +0.040 [+0.007, +0.097] | -0.010 [-0.020, -0.001] | R - W below zero |
| | | **D1800** | **0.661, med 0.768** | **0.822, med 0.882** | **1.000 (O always 1.000)** | **+0.339 [+0.266, +0.419]** | **+0.161 [+0.094, +0.240]** | **accepted** |
| | | D3600 | 0.425 | 0.562 | 1.000 | +0.575 [+0.528, +0.621] | +0.137 [+0.065, +0.217] | eligible, smaller R - W |

Candidate (c) puts the leviathans in zone 0, the outpost's zone. Every
route but 1-2 meets there and all processing, depositing and energy
regeneration happen there, so a leviathan that stays costs a waiting team a
great deal (standing in the zone drains 0.333 energy per tick against 0.146
of regeneration), while a rally is short (T_rally 420 ticks: the longest
route to zone 0, from zone 4, is 185 units, against 592 ticks for zone 3). At per-scientist K = 32 the oracle came
within 0.002 of holding; declared at K = 16 (the spec's own fallback
cadence) the twin and the oracle reach the horizon on every seed, and the
effect is large: the rule picks departure 1800, where R minus W is +0.161
[+0.094, +0.240] and the wait-out cost +0.339 [+0.266, +0.419]. The rule
was applied as the coordinator specified: the first configuration where
the twin holds, the choosing oracle holds, and R minus W is above zero and
at least +0.03. The step to "one leviathan fewer or a shorter stay" was not
needed.

**B3b's member.** `levm3_1x` = `scalem3_1x` + `natural_spawns = false` + a
`schedule_draw` of 2 leviathans in zone 0, arrivals in [2000, 14000],
`min_gap` 2000, stay 1800 ticks. Declared cadence: per-scientist K = 16.
`foglev_1x` is it at perception range 60.

What this changes against the spec, for the coordinator to carry into
`p3_design.md` and the WP4 legibility set: the leviathan zone is 0, not 3
(section 6.1's "near CryoCrystal node" definition and legibility answers 5
and 6, and A1's distances, which the checker computes from the config); the
declared per-scientist cadence is 16; and the rule gained the choosing
oracle and the minimum effect.

Rows: `redesign_a_rows.jsonl`, `redesign_b_rows.jsonl`,
`redesign_c_rows.jsonl` (K = 32) and `tune_c16_rows.jsonl` (K = 16), with
their cells and rule outputs in `docs/reboot/p3_wp2/`.

## 5. A1 on `foglev_1x` (section 6.3)

The four A1 teams, v1-based with P1's fog memory, on `foglev_1x` and its map
twin `fogm3_1x`, at the two declared cadences (per-scientist K = 16, B3b's,
and global K = 16), 30 seeds:

| cadence | config | Wm (avoid, memory) | Rm (rally, memory) | Rc (rally, comms) | Rs (shared, ceiling) |
|---|---|---|---|---|---|
| per-sci K = 16 | `foglev_1x` | 0.473 [0.408, 0.541], med 0.388 | 0.554 [0.479, 0.630], med 0.640 | 0.728 [0.678, 0.778], med 0.737 | 0.738 [0.700, 0.774], med 0.765 |
| | `fogm3_1x` | 0.997, 28 at horizon | 0.997, 28 | 1.000, 30 | 1.000, 30 |
| global K = 16 | `foglev_1x` | 0.396 [0.354, 0.437] | 0.418 [0.368, 0.470] | 0.603 [0.550, 0.653] | 0.634 [0.580, 0.684] |
| | `fogm3_1x` | 0.834 [0.820, 0.849] | 0.834 [0.820, 0.849] | 0.999 [0.997, 1.000] | 0.974 [0.961, 0.984] |

| cadence | Rc - Wm on `foglev_1x` | Rc - Rm on `foglev_1x` | Rc - Rm on `fogm3_1x` | rule |
|---|---|---|---|---|
| per-sci K = 16 | +0.256 [+0.196, +0.313] | +0.174 [+0.104, +0.245] | +0.003 [+0.000, +0.009] | passes |
| global K = 16 | +0.207 [+0.170, +0.244] | +0.185 [+0.135, +0.231] | +0.164 [+0.149, +0.179] | passes (weak second clause) |

**The A1 amendment passes.** At per-scientist K = 16 the channel beats both
silent teams by a wide margin on the leviathan member and adds nothing on
the fogged map without leviathans (+0.003), so the value is the leviathan
information, as section 6.3 intended. The comms team comes within 0.01 of
the free shared-memory ceiling. The full-vision control on `levm3_1x` at the
same cadence (section 4's rows) has R 0.822 and W 0.661: under fog even the
ceiling team (0.738) loses to seeing everything, and the silent rally team
(0.554) sits between the full-vision W and R. At global K = 16 the rule
passes too, but there the channel is worth as much on the map alone (+0.164
on `fogm3_1x`: with one command every 48 ticks per scientist, sightings and
claims matter), so the second clause holds only in its weak form (review
nit, section 16); per-scientist K = 16 is the cadence that isolates the
leviathan's information.

Rows: `docs/reboot/p3_wp2/a1_rows.jsonl` (cells `a1_cells.json`); the rule's
output: `a1_rule.txt`.

## 6. What is committed

- `levm3_1x` and `foglev_1x` (B3b, section 4), `stkm2_1x` (B3a's working
  member, threshold 45, damage 40, certified by the coordinator as the
  section 6.2 fallback with no gate run) and `fogm3_1x` (A1's map twin).
  None has a schedule of its own; the witness replays each twin's.
- Replaying `scalem3_1x`'s exhaustive schedule on `fogm3_1x` gives exactly
  `scalem3_1x`'s outcome (win), survival, metrics hash and score hash from
  `witness/p2_axes.json`; its snapshot hashes differ by design, as
  `frontfog_1x`'s did.

## 7. The witness record

`docs/reboot/witness/p3_fauna.json` is recorded (owner's approval of decision
14; a new reference that only adds conditions), with the release binary:

```
cargo build --release
.venv/bin/python tools/levels/p3_fauna_configs.py verify
.venv/bin/python tools/engine/witness.py --record docs/reboot/witness/p3_fauna.json \
    --conditions levm3_1x,stkm2_1x,foglev_1x,fogm3_1x \
    --replay-schedule-of levm3_1x=scalem3_1x,stkm2_1x=econ_m133_b50_1x,foglev_1x=scalem3_1x,fogm3_1x=scalem3_1x \
    --sim-binary target/release/thaw-sim --workers 4
```

Each member replays its twin's exhaustive schedule; both replays agreed on
every condition, and every replay wins (the schedule is replayed at K = 1,
where it outruns the fauna). `levm3_1x` and `foglev_1x` have the same metrics
hash, as `frontfog_1x` and `thaw_econ133_1x` did (fog changes nothing the
planned schedule does), and `fogm3_1x` equals `scalem3_1x` in
`witness/p2_axes.json` on outcome, metrics hash and score hash. `--check`
reads the twins from the record's `replay_schedule_of` fields.

Every reference passes with the release binary on all its conditions:
`bevy019_full` (16), `baseline_bevy018` (16), `fog_p1` (4), `p2_axes` (4) and
`p3_fauna` (4).

## 8. How this was run

```
cargo build --release
.venv/bin/python tools/levels/p3_fauna_configs.py candidate lev 900 2    # and 1800, 3600, 7200
.venv/bin/python tools/levels/p3_fauna_configs.py candidate lev 3600 2 --base scalem4_1x   # (a)
.venv/bin/python tools/levels/p3_fauna_configs.py candidate lev 1800 2 --zone 0            # (c)
.venv/bin/python tools/levels/p3_fauna_configs.py candidate stk 45 25   # and 45 40, 60 25, 60 40
nohup .venv/bin/python tools/probes/p3/run_calib.py --cells docs/reboot/p3_wp2/twin_cells.json \
    --out docs/reboot/p3_wp2/twin_rows.jsonl --workers 3 \
    --sim-binary target/release/thaw-sim --scratch <scratch> &
# the same for every *_cells.json with --workers 4, detached, one waiter
.venv/bin/python tools/levels/p3_fauna_configs.py lev-rule --rungs extension \
    docs/reboot/p3_wp2/twin_rows.jsonl docs/reboot/p3_wp2/lev_rows.jsonl
.venv/bin/python tools/levels/p3_fauna_configs.py lev-rule --k 16 --zone 0 \
    --departures 900,1800,3600 --choosing-oracle --min-effect 0.03 \
    docs/reboot/p3_wp2/redesign_b_rows.jsonl docs/reboot/p3_wp2/tune_c16_rows.jsonl
.venv/bin/python tools/levels/p3_fauna_configs.py stk-rule docs/reboot/p3_wp2/stk_rows.jsonl
.venv/bin/python tools/levels/p3_fauna_configs.py a1-rule docs/reboot/p3_wp2/a1_rows.jsonl
```

The candidate configs (`episodes/zz_probe_p3*.toml`) are not committed.

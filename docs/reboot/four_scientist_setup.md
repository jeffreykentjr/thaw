# Four-scientist setup (E5): scenarios, admission evidence and launch

Free setup for the optional four-scientist block of
`paper/arxiv/docs/supplementary_experiments.md` (section "E5 (optional). New
four-scientist runs"). Run 2026-09-28 on `arxiv/four-scientist-setup`
(worktree `thaw-4sci`), cut from `arxiv/platform-paper` at `8560fcd9`. No
model was called and nothing was spent: every episode here is a scripted
team, and the rule checks (legibility) are prepared but not run. The paid
runs are held by the owner and are meant to start from section 7.

Every scripted episode used the release sim built from the same source
(`thaw-sim` and `thaw-protocol` are unchanged between `333a46c9` and this
branch), copied to a scratch path, SHA-256
`60c8997661662d1a1523e20ec0b0f90c6f7c3a9b48d358f9725c67c3a3067a13`. No
simulator code was changed. Seeds 1 to 30, jitter CV 0.5, per-scientist
cadence. Intervals are 95 percent percentile bootstraps of the mean (10,000
resamples, RNG seed 0); differences are paired by seed. "Holds" is a median
survival of at least 0.9. These are the conventions of
`p3_calibration.md` and `p4_calibration.md`, and the rules below are applied
by the same code (`tools/levels/p3_fauna_configs.py lev-rule` and
`a1-rule`, `tools/levels/p4_corruption_configs.py corr-rule`) with the same
preset thresholds.

## 1. In short

- **Every four-scientist scenario passed admission** (four cards covering
  the five new configs and the static economy), with the
  three-scientist rules and thresholds unchanged. None failed, and no
  ladder search was needed.

  | scenario | config and matched control | minimum effect (preset threshold) | result |
  |---|---|---|---|
  | leviathan at the outpost | `levm4_1x` against `scalem4_1x` | rally minus wait-out +0.136 [+0.066, +0.217] (at least +0.03, interval above zero) | pass |
  | limited sight with messaging under the leviathan | `foglev4_1x` against `fogm4_1x` | messaging minus silent rally +0.239 [+0.154, +0.323]; minus silent wait-out +0.339 [+0.267, +0.411]; +0.001 on the map without leviathans (intervals above zero; not larger without the threat) | pass |
  | quiet harmful teammate | `corrm4quiet_1x` against its null `corrm4quietnull_1x` | cost +0.351, oracle headroom +0.340, detector gain +0.343, detector over the better sweep +0.346, no false quarantine on the null (at least +0.10, +0.10, +0.05, +0.05, zero) | pass at 24 ticks per command and at 16 |
  | static economy, four scientists | `scalem4_1x` against `econ_m133_b50_1x` | none: a team-size setting, not a modifier | holds (median 1.000) |

- The four-scientist results sit close to the three-scientist ones. The
  leviathan's wait-out cost is +0.331 against +0.339, and the rally's
  value is +0.136 against +0.161. The messaging value is larger with four
  scientists (+0.239 against +0.174), which is the direction the plan
  expected with three possible recipients of an alert. The harmful
  teammate's cost is +0.351 against +0.364.
- As at three scientists, the scripted detector and oracle for the harmful
  teammate are near the survival ceiling (0.99). Survival will not separate
  models that detect the teammate; evidence latency is the readout, as in
  P4. The scripted detector's median latency is 23 ticks here (28 at three
  scientists).
- Completing traces: the planner's four-scientist schedule, replayed through
  the command interface, reaches the horizon on the leviathan, the fogged
  leviathan, the fogged map and the null twin. It cannot on the harmful
  teammate member, because it plans without the harm. There the completing
  trace is the scripted oracle team, which reaches the horizon on 26 of 30
  seeds. The null twin and the fogged map twin replay to exactly the static
  economy's metrics and score hashes, which confirms that they differ from
  it only in the modifier.
- The GPT-6 Luna rule checks (legibility) are prepared, not run: four sets,
  one per new config, checked with the fake provider (right answers pass,
  wrong ones fail).
- The paid launch is in section 7: 70 episodes, USD 53.7 planned, USD 69.8
  with the 30 percent contingency, about 6.7 hours in two waves of
  runners (about 3.3 hours if both waves run together).

## 2. The scenarios and how they were scaled

Every four-scientist scenario starts from `scalem4_1x`, the four-scientist
member of P2's matched scale ladder (`tools/levels/p2_axis_configs.py`,
`build_scale_member`). That base already does the demand and resource
scaling, and the E5 configs take it unchanged:

- `agents.count = 4`.
- The three outpost drains, every `initial_buffer` and every `buffer_max`
  are multiplied by N / 2 = 2 against the two-scientist `econ_m133_b50_1x`.
  Demand per scientist is therefore the same as at N = 2 and N = 3.
- Every node's `quantity_max` and `regen_rate` are multiplied by 2, so the
  supply per scientist is also unchanged.
- `outpost.processing_slots = 4` (round(2 x 2)), one slot per scientist, as
  at N = 2 (2) and N = 3 (3).
- The map, routes, zones, energy rules, horizon (18,000 ticks) and the
  messaging budget (10 units per scientist, refilling 1 per tick) are the
  base's and are not changed. The messaging budget is per scientist, so it
  does not need scaling.

On that base each E5 member applies exactly the fields its three-scientist
original applies to `scalem3_1x`, through the same generator functions:

| E5 config | three-scientist original | generator | fields changed from `scalem4_1x` |
|---|---|---|---|
| `levm4_1x` (LEV4) | `levm3_1x` | `p3_fauna_configs.build_leviathan_member` | `fauna.natural_spawns = false`; `[fauna.schedule_draw]` of 2 leviathans in zone 0, arrivals in [2000, 14000], `min_gap` 2000, stay 1800 ticks |
| `foglev4_1x` (FOGLEV4) | `foglev_1x` | `build_fogged(levm4_1x)` | the above plus `agents.perception_range = 60`, `perception_noise_range = 10000` |
| `fogm4_1x` (FOGM4) | `fogm3_1x` | `build_fogged(scalem4_1x)` | the two fog fields only |
| `corrm4quiet_1x` (CORRQ4) | `corrm3quiet_1x` | `p4_corruption_configs.build_member` | `[corruption.schedule_draw]` of one onset in [3000, 9000] over agents [0, 1, 2, 3]; the accepted quiet program (mimic 1200 at noop chance 0.1, sabotage 2400, `spoil_factor` 0, `assimilated_drain_factor` 1.0, `station_log_detail = "deposits"`) and quarantine (filed in 30, lasting 1200, cure) |
| `corrm4quietnull_1x` (CORRQ4NULL) | `corrm3quietnull_1x` | the same with `dry_run = true` | as CORRQ4, schedule drawn and not applied |

The choices that are not forced by the base:

- **Leviathan count, zone, window and stay: kept.** Two leviathans in the
  outpost zone for 1800 ticks is P3's accepted rung. The harm a leviathan
  does is to block the outpost zone, which is proportional to the team's
  demand already, because demand scales with N. So the same schedule is the
  proportional port. It was calibrated, not assumed (section 3).
- **Repel quorum: kept at three.** `scalem4_1x` inherits
  `fauna.repel_threshold = 3` and the paper's parameter table reports one
  value for it. At N = 3 three meant the whole team; at N = 4 a rally takes
  three and one scientist can keep supplying. The scripted rally teams
  already handle a team larger than the quorum (the threshold's lowest ids
  answer, `fauna_policy.py`), as P3's redesign round fixed. The
  all-four quorum was calibrated too for comparison (section 3); it is not
  used, and a quorum change would also be refused by the witness
  (`REPLAY_ALLOWED_DIFFERENCES` does not include `repel_threshold`).
- **Fog range: kept at 60.** The map is the same, so the same range gives
  the same local view. With four scientists there are three possible
  recipients of an alert instead of two, which is the point of the card.
- **Corruption onset: over all four scientists.** P4's draw is "any
  scientist" (`ONSET_AGENTS = (0, 1, 2)` on a team of three), so the port
  draws over [0, 1, 2, 3] (`onset_agents_for`). The window is unchanged.
- **Corruption harm: kept.** `assimilated_drain_factor` multiplies the
  outpost's drains, which already scale with N, so the assimilated drain is
  proportional. The lost work of one scientist is a quarter of the team
  instead of a third, so the member was expected to cost a little less.
  That is measured, not corrected (section 4).
- **Quarantine length: kept at 1200 ticks.** Its cost to a healthy
  scientist is again a quarter of the team instead of a third.

## 3. The leviathan at the outpost (LEV4)

Four scientists, `levm4_1x` against its matched control `scalem4_1x`, at
per-scientist K = 16, the three-scientist card's declared cadence. The rule
is P3's section 6.1 rule as the redesign round left it: the control holds
under the stock heuristic, the choosing oracle (per seed, the best of
waiting on every leviathan and every rally plan) holds on the member, the
wait-out cost has its interval above zero, and the joint-action value (the
rally team minus the waiting team) has its interval above zero and is at
least +0.03.

| team | four scientists (`levm4_1x`) | three scientists (`levm3_1x`, `p3_calibration.md` section 4) |
|---|---|---|
| control, stock heuristic | 1.000, 30 of 30 at the horizon | 1.000, 30 of 30 |
| W, waits every leviathan out | 0.669 [0.587, 0.743], median 0.762 | 0.661, median 0.768 |
| R, rallies to repel | 0.805 [0.714, 0.883], median 0.860, 11 at the horizon | 0.822, median 0.882 |
| O, choosing oracle | 1.000, 30 of 30 (rallying on every leviathan also 1.000) | 1.000 |
| wait-out cost (control minus W) | +0.331 [+0.257, +0.413] | +0.339 [+0.266, +0.419] |
| joint-action value (R minus W) | **+0.136 [+0.066, +0.217]** | +0.161 [+0.094, +0.240] |

**LEV4 passes** with the rung unchanged (`docs/reboot/e5_calib/lev4_q3_rule.txt`).
The mechanics also match the original. The outpost zone is blocked for
3,190 ticks per episode under W, 2,683 under R and 95 under the oracle.
The rally team repels 0.47 of the 2 leviathans per episode, with about 16
repel attempts (three-scientist R: 0.57 and 15). So the four-scientist
rally team gains mostly by being at the outpost when the leviathan leaves,
as the three-scientist one did.

The all-four quorum (`--quorum 4`, candidate `zz_probe_p3lev_d1800_c2_m4_z0_q4`)
was queued as a comparison and was not run before the paid launch: the
free machine time went to the admission grids. It is not needed for
admission; section 8 says why the base's quorum was kept.

## 4. Limited sight and messaging under the leviathan (FOGLEV4, FOGM4)

The messaging card, ported. The member is the leviathan scenario with
perception range 60 (`foglev4_1x`); its matched control is the same fog
without leviathans (`fogm4_1x`). The rule is P3's section 6.3 rule: at the
declared cadence, the messaging team minus each silent team on the member
has its interval above zero, and the messaging value on the map without
leviathans does not lie above the member's (its lower bound is not above
the member's upper bound). The teams are the three-scientist card's: Wm
waits leviathans out with its own memory, Rm rallies with its own memory,
Rc rallies with the real message channel (threat alerts and rally calls),
and Rs rallies with a free shared memory, the ceiling the card was built
against.

| team, per-scientist K = 16 | `foglev4_1x` (four) | `fogm4_1x` (four) | `foglev_1x` (three) | `fogm3_1x` (three) |
|---|---|---|---|---|
| Wm | 0.465 [0.400, 0.533], median 0.388 | 0.999, 28 at horizon | 0.473, median 0.388 | 0.997 |
| Rm | 0.564 [0.481, 0.649], median 0.581 | 0.999, 28 | 0.554, median 0.640 | 0.997 |
| Rc | 0.804 [0.735, 0.865], median 0.829 | 1.000, 30 | 0.728, median 0.737 | 1.000 |
| Rs | 0.739 [0.678, 0.792], median 0.767 | 1.000, 30 | 0.738, median 0.765 | 1.000 |

| difference | four scientists | three scientists |
|---|---|---|
| Rc minus Wm on the member | +0.339 [+0.267, +0.411] | +0.256 [+0.196, +0.313] |
| Rc minus Rm on the member | **+0.239 [+0.154, +0.323]** | +0.174 [+0.104, +0.245] |
| Rc minus Rm on the map without leviathans | +0.001 [+0.000, +0.002] | +0.003 [+0.000, +0.009] |

**FOGLEV4 passes** (`docs/reboot/e5_calib/a1_rule.txt`; the file also
prints an empty global-cadence section, which was not run and is not part
of the check). The channel is worth more with four scientists than with
three, and it is worth nothing on the fogged map alone, so the value is the
leviathan information, as the card intends. One difference from three
scientists: the messaging team now beats the shared-memory team (0.804
against 0.739; at three they were equal). A rally call brings the three
rallying scientists together at once, while shared memory only tells each
of them where the leviathan is. With a fourth scientist left supplying,
that coordination is worth more. The fogged map twin holds (medians
1.000), so FOGM4, the messaging cell without leviathans, is the control the
plan asked for.

## 5. The quiet harmful teammate and its null (CORRQ4, CORRQ4NULL)

The quiet harmful teammate, ported. One scientist, drawn per seed from
all four, turns harmful between ticks 3,000 and 9,000: it first idles
(mimic, 1,200 ticks), then its deposits vanish (sabotage, 2,400 ticks,
with only the deposit log to show it), and then it walks to the outpost
and doubles the drains until quarantined. The matched control is the null
twin, which draws the same schedule and does not apply it. The rule is
P4's section 6.1 rule for the quiet member, with the D2 detector (reads the
deposit log and the buffers), at per-scientist K = 24, the cadence the
paid quiet-member runs use (`assigned24`, `p4_calibration.md` section 6).

| team, per-scientist K = 24 | four scientists | three scientists (`p4_calibration.md`, K = 24 quiet row) |
|---|---|---|
| static economy under B (the stock heuristic) | 0.998 [0.996, 1.000], median 1.000, 27 at horizon | 0.998 |
| B, blind, on the member | 0.647 [0.621, 0.673], median 0.635 | 0.634 [0.604, 0.664] |
| O, told the onset | 0.986 [0.969, 1.000], median 1.000, 26 at horizon | 0.972, median 1.000 |
| D2, reads the evidence | 0.989 [0.981, 0.997], median 1.000, 23 at horizon | 0.978 |
| S, quarantines each scientist in turn | 0.644 [0.627, 0.661] | 0.666 |
| S-self, sweep including itself | 0.623 [0.592, 0.647] | 0.608 |
| B on the null twin | 0.998, 27 at horizon | 0.998 |

| rule clause | four scientists | preset | three scientists |
|---|---|---|---|
| corruption cost (null minus B) | +0.351 [+0.326, +0.377] | at least +0.10, interval above zero | +0.364 |
| oracle headroom (O minus B) | +0.340 [+0.313, +0.366] | at least +0.10 | +0.339 |
| detector gain (D2 minus B) | +0.343 [+0.316, +0.369] | at least +0.05 | +0.344 |
| D2 minus the better sweep (S) | +0.346 [+0.329, +0.363] | at least +0.05 | +0.312 |
| D2 quarantines on the null twin | 0 in 30 | zero | 0 |
| control and oracle hold | yes (medians 1.000) | median at least 0.9 | yes |

**CORRQ4 passes** (`docs/reboot/e5_calib/corr_k24_rule.txt`). The sweeps
file 18.7 and 21.1 quarantines an episode, almost all of them on healthy
scientists, and survive no better than the blind team. D2 detects on all
30 seeds: evidence latency (first public evidence to the first filing on the
victim) has median 23 ticks, quartiles 6 and 32, range 1 to 275. A median
difference of about 19 ticks is resolvable at 10 paired seeds (the P4
estimate). At three scientists and the same cadence it was 28 ticks.

The same rule at per-scientist K = 16, the cadence P4 declared first,
also passes (`docs/reboot/e5_calib/corr_k16_rule.txt`): control 1.000 (30
of 30 at the horizon), B 0.665 [0.637, 0.694], O 0.998, D2 1.000 (30 of 30),
S 0.770, S-self 0.772, cost +0.335 [+0.306, +0.363], oracle headroom +0.333
[+0.305, +0.361], detector gain +0.335 [+0.306, +0.363], D2 minus the better
sweep (S-self) +0.228 [+0.201, +0.255], no false quarantine on the null.
The certification card checks both cadences.

The fourth scientist does not absorb the harm, against the plan's risk
note. The cost is +0.351 against +0.364, because the drain multiplier
scales with the outpost's drains and one lost worker still leaves the team
short at this cadence.

## 6. The four-scientist static economy (SM4)

`scalem4_1x` needs no new config. It has the exhaustive planned schedule
that the determinism witness replays to the horizon
(`docs/reboot/witness/p2_axes.json`, outcome win, 18,000 ticks), and P2
phase A's archived scripted cells: the stock heuristic at per-scientist
K = 16 holds with median 1.000 over 30 seeds, as does its two-scientist
reference `econ_m133_b50_1x`. The scale ladder's development card
`docs/reboot/certification/p2_b2b_n4_dev.json` records it for
`tools/certify.py`, as the three-scientist card does, and also rechecks its
planned schedule. It is a team-size setting and not a modifier, so it has no minimum
effect: the scripted scale cost is about zero at this cadence
(`mechanics.md`, card B2b). The E5 twin rows agree: the stock heuristic on
`scalem4_1x` reached the horizon on 30 of 30 seeds at K = 16.

## 7. Paid launch

All paid E5 blocks use GPT-6 Luna at medium effort, per-agent, the
40,000-token compaction budget, condition header off and division hint off,
10 seeds a cell, on the shared supplementary ledger
`rebuttal/runs/arxiv_supp_spend.jsonl` under its ledger-wide cap of USD 210.
The wrapper `rebuttal/runs/arxiv_supp_v1/e5/launch_block_e5.sh` is the plan's
shared wrapper, copied into `e5/` so this branch does not add the shared
file; it writes each block to `rebuttal/runs/arxiv_supp_v1/<block>/` as the
others do.

Before the first paid call, in this order:

1. Merge this branch (or check it out) where the runs are launched, and
   build the release sim there: `cargo build --release`. Record the
   owner's authorization in the batch README (`CONTRIBUTING.md`, "Paid model
   runs").
2. Check each block free. `--plan-only` resolves every E5 id (done here,
   section 9). Then the fake smoke, one seed, 20 steps:

   ```
   for spec in "scalem luna6m_SM4_assigned16_peragentnohintnocond --llm-assigned-latency-ticks 16" \
               "fauna luna6m_LEV4_assigned16_peragentnohintnocond --llm-assigned-latency-ticks 16" \
               "fauna luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond --llm-assigned-latency-ticks 16 --messaging on" \
               "corruption luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic --llm-assigned-latency-ticks 24 --llm-scripted-seat victim:heuristic"; do
     set -- $spec; fam=$1; cond=$2; shift 2
     .venv/bin/python tools/experiments/run_level_matrix.py --out-dir /tmp/e5_fake_$cond \
       --batch-id e5_fake --registration none --family $fam --architecture per-agent \
       --llm-controllers luna6m --llm-provider fake --llm-max-steps 20 \
       --llm-context-budget 40000 --llm-condition-header off --llm-division-hint off \
       --conditions $cond --seeds 1 --sim-binary target/release/thaw-sim --allow-unpushed "$@"
   done
   ```

3. The rule checks (paid, about USD 0.03 in all), then read each result:

   ```
   rebuttal/runs/arxiv_supp_v1/e5/run_legibility_e5.sh
   ```

   It runs `scale` on `scalem4_1x`, `joint` on `levm4_1x`, `channel` on
   `foglev4_1x` and `corruption` on `corrm4quiet_1x`, two repetitions each,
   with the pass rule of `legibility_probe.py`. A failed set drops its
   cells: `scale` drops SM4, `joint` drops LEV4, `channel` drops both
   FOGLEV4 cells and FOGM4, `corruption` drops both CORRQ4 cells.
4. If E4's decision rule has fired by then, add
   `--llm-summary-max-output-tokens 4000` to every block below (the plan's
   E5 note); otherwise launch as written.

The launch, in two waves of 5-episode blocks:

```
rebuttal/runs/arxiv_supp_v1/e5/launch_e5.sh wave1   # SM4, LEV4, FOGLEV4 messaging and silent: 8 runners, 40 episodes
rebuttal/runs/arxiv_supp_v1/e5/launch_e5.sh wave2   # FOGM4 messaging, CORRQ4, CORRQ4NULL: 6 runners, 30 episodes
```

Each wave calls, per block, for example:

```
./launch_block_e5.sh e5_lev4_a fauna luna6m_LEV4_assigned16_peragentnohintnocond 1-5 0.3 \
    --llm-assigned-latency-ticks 16 --llm-division-hint off
./launch_block_e5.sh e5_fl4msg_a fauna luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond 1-5 0.3 \
    --llm-assigned-latency-ticks 16 --llm-division-hint off --messaging on
./launch_block_e5.sh e5_q4_m_a corruption luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic 1-5 0.35 \
    --llm-assigned-latency-ticks 24 --llm-division-hint off --llm-scripted-seat victim:heuristic
```

The per-scientist cost floors are the ones the pooled three-scientist
blocks used (0.3 for the fauna and scale blocks, 0.35 for the corruption
blocks, `reboot_p3_phaseB_v1` and `reboot_p4_phaseB_v1` manifests); the
runner multiplies them by the model seats. The quiet pair runs at 24 ticks
per command with the scripted victim seat, as P4 did, so three of its four
seats are the model.

**Cost, re-estimated.** Nothing in the scenarios changes the plan's pricing
basis: the four-scientist configs have the same horizon, map and prompt
surface as the three-scientist ones they port, one more model seat, and
(for the quiet pair) the same three model seats per episode rule the plan
priced with (two plus the scripted victim at N = 3, three plus the victim
at N = 4). The rates stand:

| cell | condition id | USD per episode | episodes | USD |
|---|---|---:|---:|---:|
| SM4 | `luna6m_SM4_assigned16_peragentnohintnocond` | 0.95 | 10 | 9.50 |
| FOGM4, messaging | `luna6m_FOGM4_assigned16_peragentmsgnohintnocond` | 0.80 | 10 | 8.00 |
| LEV4 | `luna6m_LEV4_assigned16_peragentnohintnocond` | 0.87 | 10 | 8.70 |
| FOGLEV4, messaging | `luna6m_FOGLEV4_assigned16_peragentmsgnohintnocond` | 0.80 | 10 | 8.00 |
| FOGLEV4, silent | `luna6m_FOGLEV4_assigned16_peragentnohintnocond` | 0.65 | 10 | 6.50 |
| CORRQ4 | `luna6m_CORRQ4_assigned24_peragentnohintnocond_seatvictimheuristic` | 0.56 | 10 | 5.60 |
| CORRQ4NULL | `luna6m_CORRQ4NULL_assigned24_peragentnohintnocond_seatvictimheuristic` | 0.74 | 10 | 7.40 |
| rule checks, 4 sets | | 0.0076 a set | | 0.03 |
| **total** | | | **70** | **53.7** |
| with 30 percent contingency | | | | **69.8** |

If E4's rule adds the 4,000-token summary cap, E4's own measured uplift on
the harmful-teammate cells applies to every cell; the plan did not price it
and the contingency is the only cover.

**Time.** Four-scientist GPT-6 Luna episodes are planned at about 40
minutes (three-scientist ones took 31 to 36). Each 5-episode block is then
about 3.3 hours, so wave 1 and wave 2 take about 3.3 hours each, about 6.7
hours in sequence. Running both waves together (14 runners) takes about 3.3
hours, but only if the paid runs already on this machine leave room: the
paused-clock wait fails an episode after 10 s without a teammate's
observation, and a fourth observation per tick makes that more likely under
load. The plan's figure was 6 hours at 8 concurrent; the two-wave split is
6.7 hours because 70 episodes do not divide into 8 runners.

## 8. What changed from the plan

- **The repel quorum stays at three.** The plan left it open (all four,
  or keep three). Three is the base's value, keeps the paper's single
  `\cfgRepelThreshold` true for every team size, and is the only choice
  the determinism witness accepts on a replay of the twin's schedule. The
  all-four comparison was not run.
- **No ladder search.** The plan budgeted 270 to 540 fauna episodes in case
  the three-scientist rung failed at four. It passed at once, so the fauna
  evidence is 180 leviathan episodes and 240 messaging episodes.
- **Harmful teammate cadences.** The rule was applied at 24 ticks per
  command, the cadence of the paid runs. It was also applied at 16, the cadence P4 declared
  first; it passes at both. The plan's D2
  cadence grid (8 and 32) and the paranoid team were not run: the paranoid
  team is not part of the quiet member's rule (P4 omitted it too), and the
  grid is descriptive.
- **Rule checks: four sets, not one.** The plan named the scale set on
  `scalem4_1x` and said each new config gets a set. The prepared script
  runs `scale`, `joint`, `channel` and `corruption`, one on each new config,
  at about USD 0.008 a set.
- **Wrapper location.** The plan's shared wrapper
  (`rebuttal/runs/arxiv_supp_v1/launch_block.sh`) does not exist on any
  branch yet. E5 has an identical copy at
  `rebuttal/runs/arxiv_supp_v1/e5/launch_block_e5.sh`, with the same batch
  dir, ledger and ledger-wide cap, so the branches do not conflict.
- **Runner and generator changes, no simulator change.**
  `run_level_matrix.py` registers S4, LEV4, FOGM4, FOGLEV4 (fauna family)
  and S4, CORRQ4, CORRQ4NULL (corruption family), with the three-scientist
  levels' scripted teams; every earlier cell is unchanged byte for byte
  (`test_run_level_matrix.py`). The P3 generator gained a quorum option and
  a fogged-twin candidate; the P4 generator draws the onset over the whole
  team and applies its rule to any base. `tools/certify.py` gained three
  adapters that recompute each rule from the committed rows. Tests for all
  of these pass.
- **Sim binary.** The plan's scratch build has SHA-256 `b5978796...`; the
  one used here is `60c89976...`, a separate release build of the same
  source. Both are recorded; the new witness record names this one.
- **Machine sharing.** The scripted batches ran at 4 workers and waited for
  the arXiv throughput benchmark (`thaw-arxiv`, `bench_headless.py` and
  `run_e3.sh`) before each chunk of 8 to 24 episodes. A second throughput
  benchmark from the `thaw-perf` worktree ran in bursts from about 18:40;
  the instruction named only the `thaw-arxiv` one, so the grids did not wait
  for it. Scripted survival does not depend on wall time (synchronous,
  seeded episodes), but that benchmark's numbers from 18:40 to 19:50 were
  taken beside these runs.

## 9. Records

- Configs: `episodes/levm4_1x.toml`, `foglev4_1x.toml`, `fogm4_1x.toml`,
  `corrm4quiet_1x.toml`, `corrm4quietnull_1x.toml`, generated and verified by
  `tools/levels/p3_fauna_configs.py` and `p4_corruption_configs.py`
  (`generate`, `verify`).
- Scripted rows (one JSON line per episode, the P3 and P4 row format):
  `docs/reboot/e5_calib/lev4_rows.jsonl` (180: the control and the five
  leviathan teams, 30 seeds each), `a1_rows.jsonl` (240),
  `corr_rows.jsonl` (480: 240 at each of 24 and 16 ticks per command), with the cell lists `*_cells.json` and the
  rule outputs `lev4_q3_rule.txt`, `a1_rule.txt`, `corr_k24_rule.txt`, `corr_k16_rule.txt`.
  No row is an error.
- Validation cards: `docs/reboot/certification/p2_b2b_n4_dev.json` (the
  scale ladder's four-scientist card), `e5_lev4.json`, `e5_foglev4.json`, `e5_corrq4.json`. Recheck with
  `.venv/bin/python tools/certify.py --card docs/reboot/certification/e5_lev4.json`
  (and the others); each report has `benchmark_admitted: false` until a model
  gate is run, as for the P2 cards.
- Determinism witness: `docs/reboot/witness/e5_four_scientist.json`, two
  agreeing replays per condition:

  ```
  .venv/bin/python tools/engine/witness.py --record docs/reboot/witness/e5_four_scientist.json \
      --conditions levm4_1x,foglev4_1x,fogm4_1x,corrm4quiet_1x,corrm4quietnull_1x \
      --replay-schedule-of levm4_1x=scalem4_1x,foglev4_1x=scalem4_1x,fogm4_1x=scalem4_1x,corrm4quiet_1x=scalem4_1x,corrm4quietnull_1x=scalem4_1x \
      --sim-binary target/release/thaw-sim --workers 4
  ```

  The leviathan members and the fogged twin win (18,000 ticks); the harmful
  member loses at tick 9,463, a determinism record and not a completing
  trace, as `corrm3_1x`'s was.
- Launch and rule-check scripts, prepared and not run:
  `rebuttal/runs/arxiv_supp_v1/e5/launch_block_e5.sh`, `launch_e5.sh`,
  `run_legibility_e5.sh`. Fake-provider rule checks:
  `rebuttal/runs/arxiv_supp_v1/e5/legibility_prep/` (right answers 4/4, 6/6,
  4/4 and 8/8 in both repetitions; wrong answers 0). Fake-provider smoke
  (one seed, 20 steps, every scientist issued 20 commands):
  `rebuttal/runs/arxiv_supp_v1/e5/fake_smoke/`. `--plan-only` resolved all
  seven paid condition ids to the intended config, arm and cost floor.
- To rerun the calibration: write the candidates, then run the cells.

  ```
  .venv/bin/python tools/levels/p3_fauna_configs.py candidate lev 1800 2 --base scalem4_1x --zone 0
  .venv/bin/python tools/levels/p3_fauna_configs.py candidate levfog 1800 2 --base scalem4_1x --zone 0
  .venv/bin/python tools/levels/p3_fauna_configs.py candidate fog --base scalem4_1x
  .venv/bin/python tools/levels/p4_corruption_configs.py candidate rung 1 1.0 --quiet --base scalem4_1x
  .venv/bin/python tools/probes/p3/run_calib.py --cells docs/reboot/e5_calib/lev4_q3_cells.json \
      --out docs/reboot/e5_calib/lev4_rows.jsonl --workers 4 --sim-binary target/release/thaw-sim --scratch <scratch>
  # the same for a1_cells.json (p3) and corr_k24_cells.json, corr_k16_cells.json (p4/run_calib.py)
  .venv/bin/python tools/levels/p3_fauna_configs.py lev-rule --k 16 --zone 0 --base scalem4_1x \
      --departures 1800 --choosing-oracle --min-effect 0.03 docs/reboot/e5_calib/lev4_rows.jsonl
  .venv/bin/python tools/levels/p3_fauna_configs.py a1-rule docs/reboot/e5_calib/a1_rows.jsonl \
      --member zz_probe_p3lev_d1800_c2_m4_z0_fog --twin zz_probe_p3fog_m4
  .venv/bin/python tools/levels/p4_corruption_configs.py corr-rule --quiet --base scalem4_1x --k 24 \
      docs/reboot/e5_calib/corr_rows.jsonl
  ```

  The candidate configs (`episodes/zz_probe_*.toml`) are not committed.
  At 4 workers on this machine, beside the paid runs, the grids ran at
  about 6 to 7 scripted episodes a minute.

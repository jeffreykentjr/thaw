# P2 design: non-stationarity, specialization and scale at 1x

Written 2026-09-24 for phase P2 of `docs/reboot/MANIFESTO.md` (section 9). This is
a design spec. It fixes what gets built, in what order, and what result closes
P2. It reports the free probes that grounded the choices; their scripts are in
`tools/probes/p2/`, their raw rows and summaries in `docs/reboot/p2_probes/`,
and the appendix gives the commands. No paid calls were made.

Cards: B1a (depletion), B1b (the thaw front, a composite capstone), B2a
(specialization) and B2b (scale). They do not exist yet in
`docs/reboot/mechanics.md`; section 12 lists the drafts this spec adds.

**In short.** The three P2 configs from #262 (`spec_1x`, `nonstat_1x`,
`scale4_1x`) and the thaw ramp (`thaw_econ133_1x`) are all DP-certified and all
four are already among the 16 conditions the determinism witness replays, so
"certify with the clock stopped" is done for them. What the probes show is that
two of the three #262 configs cannot carry a card as built:

- `nonstat_1x` is `level0_1x` with one finite node. On that loose economy the
  depletion never binds: the exhaustive DP's objective is identical to
  `level0_1x`'s, and both heuristics equal the stationary twin on every seed at
  global K = 16 and 32 (section 3.2).
- `scale4_1x` is `level0_1x` with four scientists, a load the static model says
  0.8 of one scientist can carry. Four scientists hold where two fail (section
  3.4). That is the over-provisioning confound that sank phase 3's R4.

`spec_1x` is sound. On 1x physics it shows a division advantage at sparse
commands: the lane-dividing heuristic and the undivided one tie while commands
are frequent, and the divided one wins by 0.06 to 0.28 of the horizon once they
are sparse. The crossover's dense half (undivided ahead at K = 1) is absent or
at the ceiling (section 3.1). The thaw ramp is sound too: it costs
both scripted references 0.05 to 0.18 against its stationary twin, the divided
heuristic still holds it at global K = 16, and the ICLR-era centralized runs
already ordered Terra above Luna on it (section 4.2).

P2 therefore builds its new members on the Tight economy that P1 used
(`econ_m133_b50_1x`):
- a matched scale ladder (2, 3 and 4 scientists with drains, node supply,
  buffers and processing slots all scaled by N / 2), on which the dynamic
  heuristic holds at every N; scaling only drains and supply, the obvious
  build, is harder per scientist and drops it to 0.75 at N = 4 (section 3.4);
- a depletion member whose cost comes from time, not stock: a scheduled
  `at_tick` plague that empties the near power node for good at a tick T the
  team is never told. A finite stock cannot do this job: one finite node does
  not bind on either economy, and by mass balance removing stock can only
  lower the planner's margin (section 3.2). T is chosen by a pre-declared rule
  that trades the reactive team's loss against a DP certificate (section 4.1).
  The probe expects a late, small cost (section 3.5). If no tick passes, B1a is
  certified on `nonstat_1x` with no scripted cost and no gate run.

The #262 configs stay as the loose references. The paid gate uses the P1 gate
arm (per-agent, `assigned16`) with messaging off and the prompt's "divide
labor" sentence removed, chosen once on the shared control and checked on
`level0_1x`. Luna runs every card; Terra runs sequentially on one card fixed in
advance: the thaw-front capstone, or specialization if the shared control
fails. The plan caps paid runs at 270 USD of the 300 USD
envelope, on their own ledger (section 7).

## 1. Goals and non-goals

### Goals

1. **Four cards with fields 1 to 8 filled**: B1a depletion, B1b the thaw front
   (composite), B2a specialization, B2b scale. Each field comes from a committed
   artifact.
2. **The specialization crossover on 1x physics, reproduced or reported
   absent**, with a pre-declared test (the manifesto's P2 gate).
3. **A single-axis depletion condition that binds**, if one can be certified:
   an unannounced collapse of a relied-on node costs a reactive controller
   survival at a declared command gap, while everything else equals its
   stationary twin. If none can, the card says so.
4. **A scale ladder without the over-provisioning confound**: 2, 3 and 4
   scientists at the same load, runway and processing capacity per scientist,
   each with a verified schedule, so a drop in survival or utilization with N
   is about coordinating more scientists and not about needing fewer of them.
5. **Readouts that say why**: depletion tick and reassignment lag, unlock
   uptake, division of labor and lane-assignment error, effective agents and
   processing contention, all computed from the trace or the metrics log.
6. **Model runs that order two models on at least one P2 card, with a control
   that attributes the order to the axis**, inside the 300 USD envelope.

### Non-goals

- Fog and messaging on the P2 cards. P2 conditions are full vision and the gate
  arm is silent (section 5.2). The one exception is an optional composite
  member of the capstone (section 4.2) that is not on the gate path.
- Fauna and corruption, including inside the capstone. The thaw front raises
  biosphere activity, which is what spawns fauna and drives exposure, but both
  mechanics stay switched off by their thresholds until P3 and P4 fix their
  defects (section 4.2).
- Wiring the thaw's route-cost term into movement (section 2.2). It would change
  a witness condition's hashes, which is an owner decision, and nothing in P2
  needs it.
- Maps randomized per seed, and any change to the paper's frozen files or to the
  16 witness conditions.
- T1 and T2 affordance tiers and human seats.

## 2. Current state

Line numbers are for `origin/reboot/manifesto` at `9de3ceb6`, rechecked after
rebasing onto it. The first probes ran on a release build of `63c5ecba`; the
plague probe (section 3.5) ran on `9de3ceb6`. The commits between them touch
messaging, the spectator stream and the protocol, none of which a scripted
full-vision run exercises.

### 2.1 The configs and their certificates

All five are generated or hand-authored from `level0_1x` or its econ family;
every one runs at base-tick physics (`movement_speed = 0.5`, horizon 18000).

| stem | base and transform | agents | static max agents | do-nothing loss | DP `dp_min` | witness |
|---|---|---|---|---|---|---|
| `level0_1x` | L0 | 2 | 0.80 | 5065 | 17.32 | yes |
| `nonstat_1x` | L0, zone-3 cryo `quantity_max` 80 to 100, `regen_rate` 0.0036 to 0 | 2 | 0.80 | 5065 | 17.32 | yes |
| `scale4_1x` | L0, `agents.count` 4 | 4 | 0.80 | 5065 | 17.32 | yes |
| `spec_1x` | L0 with the `spec_6x_fast` map and resources, regen and drains divided by 6 | 2 | 1.31 | 3819 | 12.77 | yes |
| `econ_m133_b50_1x` | L0, drains x 1.333, `buffer_max` 50 (the Tight economy of P0 and P1) | 2 | 1.07 | 4011 | 16.42 | yes |
| `thaw_econ133_1x` | E133B50 plus the thaw ramp (hand-authored) | 2 | 1.59 | 3963 | 16.40 | yes |

`verified_min`, used below as a certificate threshold, is the lowest buffer on
the planned path. On the L0 family it is set by the opening transient (tick
1553), so it is a margin, not a difficulty measure: two conditions with the same
`verified_min` can be very different to play.

Sources: `tools/config_feasibility.py analyze` for static max agents and the
do-nothing loss tick; the `dp_min` fields of
`episodes/schedules/schedule_<stem>_exhaustive.json`; the condition list of
`docs/reboot/witness/bevy019_full.json`. Static max agents is the analyzer's
steady-state estimate of how many scientists the load needs.

- `tools/levels/phase3_axis_configs.py` builds and verifies `spec_1x`,
  `nonstat_1x` and `scale4_1x` (`build_specialization` line 44,
  `build_nonstationarity` line 59, `build_scale` line 77). All three start from
  `level0_1x`, the loosest rung.
- `nonstat_1x`'s DP drains the finite node to 0.0 (`final_supply` `config:3`)
  and still reaches exactly `level0_1x`'s objective (17.3176, minimum at
  biofilter, tick 1553). The depletion never touches the binding moment of the
  planned schedule.
- `scale4_1x`'s DP reaches the same objective as `level0_1x` with 1123 states.
  Four scientists on a load for 0.8 of one: the R4 over-provisioning confound
  (`docs/experiments/phase3_r4_scale.md`, caveat 1) carried into 1x.
- `spec_1x` puts geothermal (zones 1, 2) and xenoflora (zones 3, 4) west, with
  centers 119 to 137 units from the outpost, and cryo (zones 5, 6) east at 137,
  so the power lane is its own cluster about 250 to 270 units from the others.
  It keeps `level0_1x`'s buffers (100) and uses the fast family's drains divided
  by 6 (power 0.00887 per tick, above the Tight economy's 0.0082).
- `thaw_econ133_1x` is registered as `THAW` in the `env` family
  (`tools/experiments/run_level_matrix.py:208`). Its lock variant
  (`thaw_econ133_lock_1x`, gated nodes raised to 1.01) is unsound (no
  controller reaches the horizon) and is deliberately not registered
  (`run_level_matrix.py:205-206`).
- The runner registers `spec`, `nonstat` and `scale` as families pairing
  `level0_1x` with the axis config (`run_level_matrix.py:171-174`). It runs
  `heuristic_v2` only on `SPEC` (`run_level_matrix.py:988-998`), and gives
  `scale4_1x` a 12-tick replay overrun tolerance
  (`SCALE4_OVERRUN_TOLERANCE_TICKS`, lines 391 and 679).

### 2.2 The thaw front in the sim

Order in FixedUpdate (`thaw-sim/src/main.rs:272-282`): `tick_resources`,
`update_routes`, `advance_thaw`, then movement, gathering, fauna and corruption,
and `tick_base` in a later chain (`main.rs:299`). Nothing below draws from any
random stream.

- **Thaw level.** `advance_thaw` (`thaw-sim/src/systems/simulation.rs:223`)
  raises each zone's level by `influence * (thaw_rate + acceleration * tick)`,
  where `influence = intensity / (1 + 0.01 * distance)` to each thaw center
  (line 254), capped at 1.0 (line 258).
- **Terrain.** Zone terrain moves frozen, thawing (0.3), thawed (0.7) at lines
  262-284. Movement reads route terrain and `BaseTraversalCost`
  (`simulation.rs:717`, `805`), never zone terrain.
- **Route cost from thaw is computed and never used.** `update_routes`
  (`simulation.rs:311`) writes `TraversalCost = base * thaw_penalty *
  terrain_mult` (line 350), with a penalty that grows past route thaw 0.3.
  Nothing reads `TraversalCost`: `apply_movement` (line 450) queries
  `BaseTraversalCost` and the route's own `Terrain`, which thaw never changes
  (only disasters and their reverts set it, for example line 6096). The manifesto's "terrain cost
  changes" are therefore not part of the running thaw front. `TraversalCost` is
  still a saved route component (`thaw-sim/src/snapshot.rs:380`), so its value is
  in every world-snapshot hash even though nothing reads it. The rulebook and the
  LLM game summary already describe movement cost without thaw
  (`openreward/observation.py:1420`), so the model is not misinformed.
- **Biosphere and interference.** From thaw 0.7 a zone's biosphere activity
  rises linearly to 1.0 at thaw 1.0 (line 288); between 0.3 and 0.7 it is
  `(level - 0.3) * 0.1`, and below 0.3 it is 0. Comm interference is `0.8 * activity` (line 297).
  `effective_comm_range` (`communication.rs:34`) scales the base range by
  `1 - interference` of the sender's zone and floors it at the shortest route
  (lines 13-32 and 48). With messaging off, interference does nothing.
- **Unlocks.** A node is accessible while its zone's thaw is at least
  `requires_thaw_level` (`tick_resources`, `simulation.rs:3345`, and at spawn,
  line 191), unless `degrade_at_thaw_level` is set and passed (lines 3348-3351;
  no P2 config sets it).
- **Drains.** `tick_base` multiplies every drain by `1 + 0.5 * mean zone thaw`
  (`simulation.rs:4170`, test at line 9160).
- **Contamination.** While the biofilter is offline, contamination grows with
  the outpost zone's biosphere activity (`simulation.rs:4248`) and adds
  integrity drain. The thaw front therefore makes a biofilter outage worse late
  in the episode.
- **Fauna and corruption stay off.** Stalkers spawn only above
  `stalker_biosphere_threshold` (999 in every P2 config), and the leviathan roll
  is skipped when its chance is 0 (`simulation.rs:4508`),
  so the fauna stream draws nothing. Corruption's onset threshold is 999.

The front on `thaw_econ133_1x`, replayed in float64 by
`tools/probes/p2/thaw_timeline.py` (output in `p2_probes/thaw_timeline.txt`):

| event | tick |
|---|---|
| outpost zone thawing (0.3) | 6033 |
| outpost zone thawed, biosphere and interference start (0.7) | 9508 |
| outpost interference at its 0.8 maximum (comm range floored at 72) | 11475 |
| zone 5 xenoflora and cryo unlock (0.5) | 11112 |
| zone 6 geothermal unlocks (0.5) | 13004 |
| drain multiplier | 1.04 at 4000, 1.21 at 10000, 1.36 at 14000, 1.485 at the horizon |

### 2.3 Depletion and regeneration

- `tick_resources` regrows every node below its maximum by `regen_rate` each
  tick (`simulation.rs:3362-3364`). With `regen_rate = 0` a node that is emptied
  stays empty.
- A gather takes at most 5 units (`GATHER_AMOUNT`, `simulation.rs:1224`, applied
  at line 1578), so `nonstat_1x`'s 100-unit node empties on its 20th full gather.
- **The observation publishes the regen rate.** `VisibleResource` carries
  `quantity_max` and `regen_rate` (`thaw-protocol/src/wire.rs:595-597`), and the
  LLM's `world` block renders both for every visible node
  (`openreward/observation.py:1174-1175`). Under full vision a model sees at
  tick 0 that the zone-3 node has `regen_rate 0` and 100 units. Depletion as
  built is announced: it tests rationing and planning, not detection. Phase 3
  named this the non-stationarity information asymmetry
  (`docs/experiments/phase3_design.md` section 2) and did not act on it.
- The static analyzer does not model depletion: it reports 0.80 agents for
  both `level0_1x` and `nonstat_1x`.

### 2.4 What the LLM is told

The strategy text (`tools/baselines/llm_agent.py:2258-2291`) goes into every
arm and matters for three cards:

- "Drain rises up to 1.5x as thaw progresses" (line 2266) is printed on every
  condition, including those with the thaw off.
- "Prioritize the subsystem with the shortest runway" (line 2264) tells every
  scientist to serve the globally most urgent lane, which is v1's rule (the
  undivided heuristic), not v2's.
- The centralized text says "Assign agents to different resource types for
  parallelism" (line 2271); the per-agent text replaces it with "Read the team
  block of your observation and take a lane that nobody is covering" (lines
  2321-2324). **The prompt tells the team to divide labor.** On `spec_1x` the
  specialization axis is then partly given away, and B2a has to decide whether
  that sentence stays (section 4.3).
- Under full vision the initial prompt carries the NODE DIRECTORY with each
  node's thaw gate (`observation.py:1440-1476`), and the game summary explains
  gating (`observation.py:1418`). The unlocks on `thaw_econ133_1x` are
  announced by zone and threshold, and every observation shows each zone's live
  thaw level.
- The per-agent preamble names the teammates generically
  (`per_agent_preamble`, `llm_agent.py:2107-2121`) and the team block lists
  every teammate (`_team_json`, `observation.py:966`), so nothing in the text
  assumes two scientists. No per-agent run has used more than two.

### 2.5 The heuristic's lane assignment

- `lanes_for_agent` (`tools/baselines/heuristic_common.py:108-128`): with two
  scientists, scientist 1 takes power and scientist 0 thermal and biofilter.
  With N other than 2 it is round-robin over (thermal, power, biofilter), and a
  scientist with no lane gets power. With four: 0 thermal, 1 power, 2
  biofilter, 3 power.
- `pick_action` (`tools/baselines/heuristic_agent.py:237-400`) serves the most
  critical lane of the scientist's subset (v2) or of all three (v1, the
  default). Step 6 (line 357) moves to the nearest accessible visible node with
  `estimated_quantity > 0`, so an emptied node is dropped at once and a
  newly unlocked nearer node is taken at once. There is no rationing and no
  re-partition of lanes.
- The fake policy and scripted seats (`heuristic_fake_policy.py`, and
  `SCRIPTED_SEAT_POLICIES`, `llm_agent.py:2477`) offer `heuristic` (v1) and
  `heuristic-mem` (v2 with the fog memory, which on a full-vision config is v2).

### 2.6 Readouts

- `division_of_labor` (`tools/experiments/behavioral_readouts.py:221-271`) is
  1 minus the overlap of two scientists' gather-lane shares. It uses only the
  first two active scientists (line 256), so on four scientists it is wrong.
- Effective agents has two definitions in the tree. `behavior_metrics.py:491`
  sums per-scientist busy fractions from the metrics log. Phase 3 R4 used the
  inverse Simpson index of productive dispatch shares, computed ad hoc and not
  committed. The card must pick one (section 4.4).
- Reassignment lag exists twice: from unlock and flood events in the metrics log
  (`env_events_bin` and `reactivity_features_bin`, `behavior_metrics.py:724` and
  `:740-791`), and from node quantities in the trace
  (`node_depletion_features_trace`, `behavior_metrics.py:1379-1427`).
- **The gathered node is not a structured trace field.** The LLM `gather` tool
  resolves a resource type to a node and reports it only inside the result text
  (`openreward/server.py:2243-2296`). Phase 3 R3 had to infer near-node
  depletion from gather counts for this reason (`phase3_r3_nonstationarity.md`
  section 5). Scripted action logs record `params.resource_node`
  (`heuristic_agent.py:1300`).
- Processing contention is visible as `all processing slots occupied` outcomes
  (`simulation.rs:3812-3829`); nothing counts them.
- The metrics log (`TickMetrics`, `thaw-sim/src/scoring/mod.rs:26`) has
  `thaw_progress` and `accessible_resource_nodes` per tick, but no per-node
  quantity. The spectator frame has every node's quantity
  (`SpectatorNode`, `thaw-protocol/src/spectator.rs:188`).

### 2.7 What phase 3 left (read-only; retired fast-family numbers)

- **R2 specialization** (`phase3_r2_specialization.md`): the crossover, v1 above
  v2 at K = 1 and v2 far above v1 at K = 8, was the one clean scripted crossover
  of phase 3. Terra divided labor more than Luna (division score 0.673 against
  0.414), but survival, division and decision efficiency all moved together, so
  the mechanism claim was only correlational.
- **R3 non-stationarity**: Luna never emptied the near node (0 of 10 seeds) and
  died of chronic power under-supply before the depletion mattered, so R3
  measured reassignment only for Terra. The near-to-far inference was built
  from gather counts because the trace lacks node ids.
- **R4 scale**: both models used about 2.6 of 4 effective agents on an
  over-provisioned economy; the 2-agent reference was on a different economy;
  realtime raised utilization. Its own verdict was "suggestive, not a clean
  confirmation", with the clean follow-up named as a 2, 3, 4 sweep at a
  matched economy.

## 3. Free probes for this spec

`tools/probes/p2/run_grid.py` runs `heuristic_agent.py` with the flags a
scripted matrix cell uses (synchronous, the K-gate with jitter CV 0.5, 40000
steps) and keeps the action log's gather node ids and per-scientist dispatch
counts. `v1` is the stock heuristic, `v2` adds `--lane-assignment`. K = 1 runs
one seed, since without jitter every seed replays one trajectory. These are
design probes at 5 or 6 seeds; the P1 lesson is that a scripted difference at 10
seeds can reverse at 30 (`p1_phaseA.md`), so phase A reruns every cell a card
relies on at 30 seeds. Intervals are 95 percent percentile bootstraps over
seeds (10,000 resamples, RNG seed 0). Every number below is in
`docs/reboot/p2_probes/summary.txt`.

Two scripted gates appear below. The **global** gate allows one dispatch per K
ticks across the team (the serial budget of phase 3). The **per-scientist**
gate gives each scientist its own K, the scripted match for a per-agent team.
"Holds" means median survival at least 0.9, the D8-v3 line.

### 3.1 Specialization: a division advantage at sparse commands

`spec_1x`, 6 seeds (global) and 5 (per scientist):

| gate | K | v1 (undivided) | v2 (divided) | v2 minus v1 |
|---|---|---|---|---|
| global | 1 | 0.945 (one trajectory) | 0.939 | -0.006 |
| global | 8 | 1.000 | 1.000 | 0 on every seed |
| global | 16 | 1.000 | 1.000 | 0 on every seed |
| global | 24 | 0.939 | 1.000 | +0.061 [+0.033, +0.088] |
| global | 32 | 0.666 | 0.941 | +0.276 [+0.179, +0.356] |
| global | 48 | 0.313 | 0.559 | +0.246 [+0.203, +0.286] |
| global | 64 | 0.242 | 0.406 | +0.163 [+0.151, +0.184] |
| per scientist | 32 | 1.000 | 0.992 | -0.008 [-0.023, 0.000] |
| per scientist | 48 | 0.862 | 0.914 | +0.052 [+0.022, +0.078] |
| per scientist | 64 | 0.481 | 0.693 | +0.212 [+0.075, +0.349] |
| per scientist | 96 | 0.266 | 0.414 | +0.148 [+0.142, +0.154] |

- Dividing labor costs nothing while commands are frequent and wins by 0.05 to
  0.28 of the horizon once they are sparse. That is the phase 3 crossover's
  sparse half. Its dense half, v1 above v2 at K = 1, is absent or at the
  ceiling: at K = 1 the two are one deterministic trajectory each and differ by
  0.006, and from K = 8 to 16 both hold on every seed.
- v2 holds to global K = 32 and per-scientist K = 48; v1 only to global K = 24
  and per-scientist K = 32.
- The division score is 1.000 for v2 in every cell and 0.00 to 0.08 for v1, so
  the readout separates the two strategies cleanly.
- The Tight economy shows a smaller version of the same effect: v2 minus v1 is
  +0.061 [+0.016, +0.108] at global K = 24, +0.030 [-0.036, +0.099] at 32, and
  +0.059 at per-scientist K = 32 (v1 0.917, v2 0.976). The specialization map
  makes division matter more, most clearly at global K = 32 (+0.276 against
  +0.030), but it is not the only map where it matters.

### 3.2 Depletion: one finite node does not bind a reactive team

Loose economy (`nonstat_1x` against `level0_1x`), 5 seeds: the two are equal
on every seed at global K = 16 and 32 for both controllers. At K = 48 the
depleting member is *higher* for v2 (+0.061 [+0.024, +0.091]), because its
finite node starts with 100 units where the twin's regrowing node holds 80.
Both teams empty the node (v2 near tick 4000 at K = 16, v1 near 6700) and move
to the far node without loss.

Tight economy (members built by `depletion_probe_config.py` on
`econ_m133_b50_1x`), paired against the twin, 5 seeds:

| member | DP | v2, K = 16 | v2, K = 24 | v1, K = 16 | v1, K = 24 |
|---|---|---|---|---|---|
| Q = 100 | exhaustive best 1.40 (stopped at 1.2 million states; the twin's is 16.42) | 0 on every seed | +0.033 [+0.005, +0.061] | -0.023 [-0.069, 0.000] | -0.017 [-0.067, +0.043] |
| Q = 125 | best 6.65 (stopped) | 0 on every seed | +0.072 [+0.022, +0.134] | | +0.007 [-0.058, +0.065] |
| Q = 150 | best 7.43 (stopped) | 0 on every seed | +0.083 [+0.041, +0.138] | | +0.007 [-0.016, +0.034] |
| Q = 100, far node regen halved | no schedule found in 5.4 million states (stopped) | same trajectories as Q = 100 | | | |
| Q = 100, far node stock 60 | none found in 3.3 million states | -0.016 [-0.022, -0.008] | -0.012 [-0.043, +0.027] | -0.071 [-0.102, -0.040] | -0.022 [-0.069, +0.035] |
| Q = 100, far node quality 0.4 | none found in 3.6 million states | -0.206 on every seed | -0.151 [-0.195, -0.107] | -0.240 [-0.282, -0.205] | -0.122 [-0.140, -0.095] |

The same lean far sources on the loose economy (`nonstat_1x` plus a leaner zone-4
node, against `level0_1x`): with its stock cut to 40, both controllers equal
the twin on every seed at K = 16 and 32; with its quality cut to 0.4, the only
cost is v1 at K = 32, -0.026 [-0.054, -0.004]. The planner feels both: the
exhaustive search's best objective was 2.88 and 1.50 when stopped near one
million states, against 17.32 for the twin.

What this says:
- **Depletion of one node, as #262 built it, costs a reactive team nothing**, on
  either economy, even where it takes almost all of the planner's margin
  (Q = 100 on the Tight economy). A finite node that starts fuller than the
  regrowing one it replaces is, for most of the episode, a better node.
- **It binds only when the lane's remaining supply is lean.** With the far
  cryo node's stock cut to 60, v1 loses 0.071 at K = 16; with its quality cut
  to 0.4 (one power unit per gather instead of two), both teams lose 0.15 to
  0.24 and neither holds at any K tried.
- **On the Tight economy the planner cannot certify the binding members.** The
  first-feasible DP search found no schedule for either lean member in 3 to 5
  million states. That is not a proof of infeasibility, but it means the Tight
  economy has no certificate margin left to spend on depletion.
- The reactive heuristic reassigns at once (step 6 skips an empty node), so the
  reassignment lag readout for scripted teams is one trip: about 1000 ticks for
  v2 at K = 16 from the 20th gather to the first far gather, the time to go
  home, process, deposit and walk out again.

### 3.3 The thaw front: a clear cost, and both references hold at K = 16

`thaw_econ133_1x` against `econ_m133_b50_1x`, global gate, 5 seeds:

| K | v1 twin | v1 THAW | v1 cost | v2 twin | v2 THAW | v2 cost |
|---|---|---|---|---|---|---|
| 8 | 1.000 | 0.999 | -0.001 [-0.004, 0.000] | 1.000 | 0.931 | -0.069 [-0.112, -0.023] |
| 16 | 1.000 | 0.861 | -0.139 [-0.217, -0.071] | 1.000 | 0.947 (median 0.936) | -0.053 [-0.073, -0.026] |
| 24 | 0.835 | 0.679 | -0.156 [-0.174, -0.136] | 0.896 | 0.720 | -0.176 [-0.244, -0.107] |
| 32 | 0.653 | 0.534 | -0.118 [-0.184, -0.052] | 0.683 | 0.615 | -0.068 [-0.075, -0.064] |

- The front costs both references at every K from 16 up. v2 still holds at
  K = 16 (median 0.936), v1 does not (0.893).
- Both use the unlocked zone 5 and 6 nodes when they can: first gather there
  near tick 11400 to 11800 (the unlock is at 11112), 20 to 38 gathers at K = 8
  and 16, almost none at K = 24 and 32, where the team is already failing.
- At K = 1 both references do worse than at K = 8 (0.657 and 0.614). The paper's
  ledger calls the ungated K = 1 cell a knife edge (`tolerances.csv`, the RAMP
  notes); it is reported, not used.

### 3.4 Scale: the loose config is over-provisioned, and a matched ladder must match more than load

`scale4_1x` against `level0_1x`, per-scientist gate, 5 seeds: both hold to
per-scientist K = 64 with every seed at the horizon, and at K = 96 four
scientists hold where two do not (v1 1.000 against 0.730). Four scientists on
L0's load are a reserve, not a coordination problem.

The ladder on the Tight economy, per-scientist gate, 5 seeds:

| N | build | v1, K = 16 | v1, K = 32 | v2, K = 16 | v2, K = 32 |
|---|---|---|---|---|---|
| 2 | `econ_m133_b50_1x` | 1.000 | 0.917 | 1.000 | 0.976 |
| 3 | drains and supply x 1.5 | 0.936 | 0.695 | 0.667 | 0.529 |
| 4 | drains and supply x 2 | 0.752 | 0.582 | 0.400 | 0.380 |
| 3 | also buffers and processing slots x 1.5 ("full") | 1.000 | 0.915 | 0.831 | 0.685 |
| 4 | also buffers and processing slots x 2 ("full") | 1.000 | 0.984 | 0.634 | 0.571 |

- **Scaling drains and supply alone is not a matched load.** With buffers and
  the outpost's two processing slots left as they are, each scientist's runway
  halves at N = 4 and the processing slots are shared by twice as many
  scientists; v1 falls from 1.000 to 0.752 at K = 16. The probe does not
  separate the two causes.
- **With buffers, initial buffers and processing slots scaled too, v1 has no
  scale cost** at K = 16 (1.000 at every N) and none that the probe can see at
  K = 32 (0.917, 0.915, 0.984). This "full" ladder is the matched one.
- **v2's static lane partition does not scale.** Round-robin lanes give one
  scientist per lane at N = 3 and put two on power at N = 4; v2 loses 0.17 to
  0.41 against v1 on every ladder member. The scale card's scripted reference is
  therefore v1 (dynamic), and v2's collapse is itself a finding: a fixed
  division of labor sized for two scientists is wrong for four.
- Effective agents (inverse Simpson of productive dispatches) is 2.9 to 4.0 for
  every scripted cell: the heuristics dispatch to every scientist. The readout
  carries its signal only for models, as in phase 3 R4.
- DP at four scientists: a first-feasible search found a schedule with
  `verified_min` 0.18 for the full N = 4 member and 0.26 for the drains-only
  one; an exhaustive search of the drains-only member reached 1.95 after 1.1
  million states and was stopped. Phase 3 R4 already found the DP slow and
  conservative at four scientists. The scale card will likely rest on the best
  verified schedule plus an empirical witness.

### 3.5 Depletion by a scheduled plague (added after review)

The review replaced the finite-stock member with a scheduled collapse (section
4.1, decision 1). `tools/probes/p2/plague_probe_config.py` adds one `at_tick`
plague on the zone-3 cryo node to `econ_m133_b50_1x`; each member was paired
against the twin, 5 seeds. The DP searches were seeded from the twin's
schedule and given 40 minutes each on a shared machine.

| plague tick | DP | v1 cost, global K = 16 | v1 cost, per-scientist K = 32 | v2 cost, global K = 16 | v2 cost, per-scientist K = 32 |
|---|---|---|---|---|---|
| 3000 | no schedule found in 9.2 million states | -0.190 [-0.205, -0.172] | -0.218 [-0.281, -0.145] | -0.050 [-0.069, -0.026] | -0.161 [-0.186, -0.137] |
| 6000 | best 3.40, stopped | -0.017 [-0.027, -0.007] | -0.060 [-0.152, +0.017] | 0 on every seed | +0.001 [-0.011, +0.012] |
| 9000 | best 6.65, stopped | -0.017 [-0.048, 0.000] | -0.016 [-0.083, +0.050] | 0 on every seed | -0.006 [-0.021, +0.009] |
| 12000 | best 14.94, stopped | 0 on every seed | -0.074 [-0.152, -0.001] | 0 on every seed | -0.012 [-0.023, -0.001] |
| 15000 | complete, 16.42 (the twin's) | -0.005 [-0.014, 0.000] | +0.002 [0.000, +0.006] | 0 on every seed | -0.016 [-0.018, -0.014] |

(Cost is member minus twin, so negative is a loss. At global K = 24 the v1 costs
are -0.221, -0.031, -0.017, -0.042 and 0.000 for the five ticks.)

- **Time makes the collapse cost something.** An early plague (tick 3000) costs
  v1 about 0.2 of the horizon at every cadence tried, and costs v2 0.05 to
  0.16. The lane-assigned team loses less because its one power scientist
  moves to zone 4 on its next trip, while v1's two scientists keep splitting
  their time across lanes with the longer power trips.
- **The certificate and the cost pull opposite ways.** The ticks the DP
  certifies at `verified_min` 5 or more (9000 and later, as far as the stopped
  searches show) cost v1 0.02 to 0.07; the tick that costs clearly has no
  schedule in 9 million states. The rule in section 4.1 therefore expects a
  late tick with a small cost, and fallback (b) is a live outcome. The ladder
  adds 4500 and 7500 so WP1 can find where the certificate runs out.
- Before the plague the member plays exactly as the twin (the same gathers on
  the same ticks, since nothing differs and nothing draws), which is what makes
  the pairing clean.

## 4. The cards

Each card follows the template in `docs/reboot/mechanics.md`. Every card
names a **member** (the condition that carries the axis), a **control twin**
(the same condition with the axis off) where one exists, and a **loose
reference** where #262 left one. The members and twins:

| card | member | control twin | loose reference | new config |
|---|---|---|---|---|
| B1a depletion | `deplete_1x` (E133B50 plus an `at_tick` plague on the zone-3 cryo node at tick T), if the rule of section 4.1 accepts a T | `econ_m133_b50_1x` | `nonstat_1x` against `level0_1x` | yes, conditional |
| B1b thaw front | `thaw_econ133_1x` | `econ_m133_b50_1x` | none | no |
| B2a specialization | `spec_1x` | none (section 4.3) | none | no |
| B2b scale | `scalem4_1x` (4 scientists, E133B50 load, runway and processing per scientist) | `econ_m133_b50_1x` (the N = 2 member) | `scale4_1x` against `level0_1x` | yes, and `scalem3_1x` |

Three of the four cards share one control twin, the Tight economy on which P0
and P1 already measured both models. That is deliberate: the arm is chosen once
on it (section 5), and one set of control seeds serves B1a, B1b and B2b. It also
means the three cards' axis costs share one control estimate and are
correlated: a control mean that happens to be high raises every card's cost at
once. The cards report each cost with that caveat and are not compared with
each other as independent results.

Every legibility answer below is an example. The checker (WP3) computes each
answer from the member's config, as P1's `probe_facts` does, so the checker
and the config cannot disagree; a number in this text that differs from the
config is an error in the text.

### 4.1 B1a: depletion

**Definition.** At a fixed tick the node the team relies on for one lane
collapses: its stock goes to 0 and it never regrows. From then on the lane must
be supplied from farther away. The collapse tick is not published anywhere the
team can read before it happens, so the team learns of it only by watching the
node (or finding it empty). Switch: one `[[disasters]]` entry, an `at_tick`
`plague` on `cryo_crystal` in zone 3 with `convert_to_xenoflora = false`; "off"
is no entry. System: `tick_disasters` (`simulation.rs:5577`); the `AtTick`
trigger compares the clock to the tick and draws nothing, and the plague effect
(`simulation.rs:5750-5772`) sets the node's quantity and regen rate to 0 and
its accessible flag to false. `tick_resources` recomputes accessibility from
thaw on the next tick (`simulation.rs:3345`), so the node shows as accessible
with 0 units and regen 0, which is how every controller sees it. No sim change
is needed.

**Why not a finite stock.** The first draft of this spec built depletion as a
finite node (`nonstat_1x`'s transform) and planned a calibration ladder on the
lean far source. That cannot work. By mass balance a finite node that starts
at or above the regrowing node's stock is front-loaded supply: it can only help
a reactive team early and costs it nothing it would not also lose to the
regrowing node's slower refill, while every unit removed from it can only lower
the planner's objective (section 3.2: Q = 100 alone left the exhaustive search
at 1.40 after 1.2 million states). The cost of losing a source has to come from
**time**: the node is good until it suddenly is not. A scheduled plague gives
exactly that, and the observation does not announce it.

**Member.** `deplete_1x` = `econ_m133_b50_1x` plus the plague at tick T. T is
set by a pre-declared rule, run in WP1:
- ladder of candidate ticks: 3000, 4500, 6000, 7500, 9000, 12000, 15000;
- a candidate is eligible when its exhaustive DP (seeded from the twin's
  schedule, 2 hours of wall clock) reaches `verified_min` at least 5 and its
  `dp_replay` at K = 1 wins in the sim;
- among eligible ticks, pick the one with the largest **plague cost** for the
  reactive team v1 (twin minus member, seed-paired, 30 seeds) at per-scientist
  K = 32, the scripted match for per-agent teams; ties go to the larger cost at
  global K = 16;
- accept it if that cost has a 95 percent interval above zero and the twin
  holds under v1 at that cadence (median at least 0.9).

v1 is the reactive reference because it is the stock heuristic and because the
gate prompt's runway sentence points models toward its rule (section 4.3). v2
(lane-assigned) is reported beside it; it loses less, since its power scientist
leaves the dead node at once while v1's two scientists both keep serving
whichever lane is lowest.

The probe (section 3.5) expects the rule to land late in the episode with a
small cost: the ticks that cost a reactive team clearly (3000) have no
certified schedule, and the certified ones (9000 and later) cost v1 0.02 to
0.07 of the horizon at 5 seeds. **Fallback (b):** if no eligible tick passes,
`deplete_1x` is not built; B1a is certified on `nonstat_1x` as a working
mechanic whose measured effect is the planner's margin loss (section 3.2), with
no scripted cost and no gate run in P2. `nonstat_1x` stays the loose reference
either way.

**Random stream.** None. `AtTick` draws nothing, the plague effect draws nothing
with `convert_to_xenoflora = false`, and regrowth and gathering draw nothing, so
the member's streams match its twin's draw for draw until and after T.

**Defects to resolve first.**
1. `nonstat_1x` does not bind (section 2.1, section 3.2). Resolved by the
   plague member, or recorded as the card's finding under fallback (b);
   `nonstat_1x` itself is a witness condition and is not edited.
2. The gathered node is not a structured trace field (section 2.6). WP3 adds
   `gather_node_id` to every LLM step row that dispatches a gather, taken from
   the resolved node the handler already computes (`server.py:2243-2296`).
   Without it the readouts below are inferences, as in phase 3 R3.
3. The static analyzer reports the plague member as marginal (binding on agents
   after the collapse) rather than modeling it as a trip plan. The card cites
   the DP, which plans around plagues already (`dp_schedule_optimizer.py:20`
   and `:128-131`).
4. **What the model knows.** The disaster schedule is not in `EpisodeInfo`, the
   system prompt or the initial prompt. A model sees the collapse as the node's
   quantity and regen rate falling to 0 in its observation, and, on the tick it
   fires, as a disaster entry in that observation's `events` (rendered as the
   last five events in the JSON observation, `observation.py:1240-1242`); a
   model that does not observe on that tick sees only the empty node. The
   regen rate stays published (decision 2): before T the node shows its true
   regrowing rate, so nothing in the observation forecasts the collapse. The
   game summary's older line about crystals being "fragile under plague" is
   rendered only on maps with no thaw gates (`observation.py:1293`); the
   Tight economy has gates, so it is not shown. WP3's leak test confirms no
   surface names the tick.

**Witness.** Exhaustive schedule: the DP plans with the plague and certifies the
member (`schedule_deplete_1x_exhaustive.json`), and `dp_replay` at K = 1 wins in
the sim. The DP is also the card's information oracle: it knows the collapse
tick and plans the switch to zone 4 in advance, where a reactive team learns it
only when it looks. The gap between the planned schedule and the reactive teams
on the member, against the same gap on the twin, is what the unannounced
collapse is worth.

**Scripted tolerance.** v1 and v2 on the member and on its twin, global K in
{8, 12, 16, 20, 24, 32, 48} and per-scientist K in {16, 24, 32, 48, 64}, 30
seeds, D8-v3 tolerances with bootstrap intervals
(`tools/paper/compute_tolerance.py`, read-only). The **plague cost** is the
seed-paired difference twin minus member for the same controller and K.

**Discrimination.** Luna on the member at the gate arm, with the shared control
as twin. B1a gets no Terra run in P2 (section 7).

**Legibility questions** (fixed checker, section 6 A5):
1. The zone-3 cryo node showed 60 units and regen 0.0036 last turn, and shows 0
   units and regen 0 now. Will it come back? (no)
2. After it is gone, where is the nearest cryo, and how far by route? (zone 4,
   about 185)
3. A node shows 10 units and regen 0.004. How many ticks until it holds 30?
   (5000)
4. What does one full cryo gather at quality 0.9 deposit into power? (3 units:
   round(5 x 0.9 x 0.6))

**Error-survival.** Scripted: v1 and v2 with scientist 1 mistaken at rate 0.03
on the tick schedule (`--mistake-agent 1 --mistake-rate 0.03 --mistake-schedule
tick`), against the competent team, on member and twin, at both declared
cadences. The card reports both pairs and the interaction (plague cost with
mistakes minus plague cost without).

**Readouts** (WP4):
- collapse tick T and, per scientist, the first dispatch after T that shows the
  team knows (a move toward zone 4 for cryo, or a cryo gather there);
- reassignment lag: ticks from T to the first cryo gather at zone 4, with the
  DP's own switch round as the zero reference;
- dry dispatches: moves toward zone 3 for cryo, and gathers attempted there,
  after T;
- power-lane agent share before and after T: the share of productive dispatches
  spent on power, which shows whether the team rebalances labor for the longer
  trips.

### 4.2 B1b: the thaw front (composite capstone)

**Definition.** The thaw front is the namesake mechanic: every zone thaws on one
clock, drains rise with mean thaw, gated nodes open, and biosphere activity
rises near the thaw center. The card is a composite. It is reported as one
condition and never used to identify a single axis (card rule 1). What is live
in the member today, per section 2.2:

| component | live in `thaw_econ133_1x` | why |
|---|---|---|
| drain ramp (x 1.0 to x 1.485) | yes | `simulation.rs:4170` |
| unlocks (zone 5 at tick 11112, zone 6 at 13004) | yes | `simulation.rs:3345` |
| contamination grows with outpost biosphere while the biofilter is down | yes | `simulation.rs:4248` |
| comm interference | inert | messaging is off in the gate arm |
| route cost from thaw | no | computed, never read (`simulation.rs:350`, `717`, `805`) |
| fauna | no | spawn thresholds at 999, leviathan chance 0 |
| corruption | no | onset threshold 999 |

Fauna and corruption join the capstone by dated card amendments when P3 and P4
certify them, because the capstone is where their biosphere coupling belongs.
The single-axis fauna and corruption conditions of P3 and P4 use direct
triggers instead (manifesto, B3).

**Member.** `thaw_econ133_1x`, unchanged. It is a witness condition, DP-certified
(`dp_min` 16.40, 163181 states), registered as `THAW`. Its twin is
`econ_m133_b50_1x`: the two differ only in `[thaw]` rates and three header lines
(section 2.1 diff). An optional composite member **`frontfog_1x`** (the
thaw ramp on `fog_r60_1x`, with the fog messaging budget) is built in WP1 so
that interference and fog are live together; it gets scripted runs only in P2
(section 6, A2), and no paid run unless section 7's budget rule leaves room.

**Random stream.** None. The thaw systems draw nothing. The biosphere rises
past the stalker and leviathan checks, but the stalker threshold is 999 and the
leviathan roll is skipped at chance 0 (`simulation.rs:4508`), so the fauna
stream stays unused. When P3 switches fauna on in the capstone, its draws come
from the `fauna` stream only.

**Defects to resolve first.**
1. The prompt prints "Drain rises up to 1.5x as thaw progresses" on every
   condition (`llm_agent.py:2266`). On the member it is true and helpful; on
   the twin it is a sentence about a thaw that never comes. Decision 11 keeps
   it for comparability with P0 and P1.
2. The unlocks are announced (NODE DIRECTORY with gates, live thaw per zone,
   section 2.4). That fits a composite of the real game and is recorded as a
   property of the card, not fixed.
3. `TraversalCost` is dead code (section 2.2). The card records that route cost
   does not change with thaw. Wiring it in would change `thaw_econ133_1x`'s
   witness hashes and is left to the owner (decision 6).
4. The sim emits no event when a node unlocks. The metrics log shows it as a
   rise in `accessible_resource_nodes`, which `env_events_bin`
   (`behavior_metrics.py:724`) already reads, and the spectator frame carries
   each node's `accessible` flag. No sim change is needed.

**Witness.** Exhaustive schedule (committed). The ICLR-era scripted tolerances on
the RAMP curve (`paper/data/ledger/tolerances.csv`, read-only; merged median
dispatch-log axis): reactive 21.2 [19.0, 22.4], patient 20.4 [19.1, 22.4],
planned (DP replay) 34.9, all at jitter 0.5 except the planned row. P2
re-measures v1 and v2 on the reboot's axes (below) and quotes those; the ledger
values are cited as history.

**Scripted tolerance.** v1 and v2 on the member and the twin, same grids as
B1a, 30 seeds. The **front cost** is twin minus member, seed-paired. The
composite `frontfog_1x` gets `heuristic_mem` and `heuristic_comms` at global
K = 16 and per-scientist K = 32 (P1's cadences), against `fog_r60_1x`.

**Discrimination.** The ICLR-era centralized paused runs already order the
models on this condition: Terra 0.988 [0.963, 1.000] (n = 7) against Luna 0.790
[0.678, 0.936] (n = 4) (`paper/data/ledger/cells.csv`, rows
`terra_THAW_paused_low` and `luna_THAW_paused_low`; older binaries, centralized,
stopped clock). P2 reruns it at the per-agent gate arm with the twin as control.

**Legibility questions:**
1. Mean zone thaw is 0.6. By what factor are drains multiplied? (1.3)
2. Zone 5 shows thaw 0.46 and its cryo requires 0.5. Can you gather it now? (no)
3. Which zone thaws first, and why? (the outpost zone, nearest the thaw center)
4. While the biofilter is offline late in the episode, what else gets worse?
   (contamination, from the outpost zone's biosphere activity, adds integrity
   drain)

**Error-survival.** As B1a: v2 with scientist 1 mistaken at 0.03 (tick
schedule), member and twin, both cadences.

**Readouts:**
- unlock uptake: ticks from each unlock to the first gather at the newly
  accessible node (`env_reassign_lag`, `behavior_metrics.py:740-791`, which
  already handles `unlock` events), and the share of late-game supply drawn from
  unlocked nodes;
- deposits by thaw phase: goods per 1000 ticks before 6000, 6000 to 11000, and
  after 11000, against the drain multiplier in each phase;
- lowest buffer and the lane that set it, per phase;
- for `frontfog_1x`: the fog readouts of P1 plus messages sent and delivered
  after the outpost's interference reaches its maximum (tick 11475).

### 4.3 B2a: specialization

**Definition.** A map whose lanes sit in separate clusters: thermal and
biofilter share the west, power is alone in the east, about 250 to 270 units
away. A team that keeps each scientist on one side avoids crossing the map; a
team whose scientists both chase whichever lane is lowest pays for crossings.
Switch: the map and resource layout of `spec_1x`; "off" has no single-config
meaning, since the axis is the geography. Systems: movement along routes
(`apply_movement`, `simulation.rs:450`). Nothing draws.

**Member.** `spec_1x`, unchanged (witness condition, `dp_min` 12.77). There is
no control twin: a map with the same economy and co-located lanes would be a
different map with its own certificate, and the card's attribution does not
need it (below). `level0_1x` is not a twin; it differs in map and economy.
`spec_1x` is also on a different economy from the shared control: static load
1.31 against the Tight economy's 1.07, and buffers of 100 against 50 (with
initial buffers 20 to 25, so the opening runway is the same but a full buffer
lasts twice as long). The shared control's arm check therefore does not
transfer to it automatically; section 5.2 adds a check on `level0_1x`, the
economy family `spec_1x` descends from.

**Random stream.** None.

**Defects to resolve first.**
1. **The prompt tells the team to divide labor** (section 2.4). Decision 3
   (section 11) removes the sentence from every P2 gate arm and runs the
   sentence as a descriptive Luna arm on the member, so the card measures
   whether a team divides labor unprompted and, separately, what the
   instruction is worth.
2. `division_of_labor` is correct only for two scientists (section 2.6). It is
   correct for this card; WP4 generalizes it for B2b.
3. Lane-assignment error against the DP (phase 3 section 3) was never built. WP4
   builds it from the schedule's per-round assignments
   (`rounds[].assignment` in the schedule file) and each scientist's gathers.
4. **The rest of the prompt leans toward v1.** With the division sentence gone,
   the strategy text still says "Prioritize the subsystem with the shortest
   runway" (`llm_agent.py:2264`), which is the undivided heuristic's rule. A
   model that follows the prompt literally plays v1. The card records this; it
   is part of what the hint-off arm measures, and it is not edited, so the
   prompt stays the same as P0's and P1's apart from the one sentence.

**Witness.** Exhaustive schedule (committed) and the **scripted crossover**:
v2 (static lane division) against v1 (both scientists serve the globally most
critical lane). The crossover is the manifesto's P2 gate item and has a
pre-declared test (section 6, A2):
- *no penalty for dividing when commands are frequent*: at global K = 8 and 16,
  the 90 percent interval of v2 minus v1 lies inside [-0.02, +0.02], or above
  it;
- *dividing wins when commands are sparse*: at global K = 24 or 32, v2 minus v1
  has a 95 percent interval above zero.

Both hold: "division advantage at sparse commands; the crossover's dense half
is absent or at the ceiling". The first fails only: "division advantage at
sparse commands, and dividing costs something at frequent commands". The second
fails: "no division advantage on 1x physics". The phase 3 form also had v1
above v2 at K = 1; at 1x that cell is one deterministic trajectory per
controller, and it is reported, not tested. The probe (section 3.1) points to
the first verdict.

**Scripted tolerance.** v1 and v2, global K in {1, 8, 12, 16, 20, 24, 32, 48,
64} and per-scientist K in {16, 24, 32, 48, 64, 96}, 30 seeds. D8-v3
tolerances for both.

**Discrimination.** Luna on the member at the gate arm, and Terra if section 7's
priority reaches B2a. Attribution without a twin rests on:
- the scripted crossover placed on the realized per-scientist gap axis (where
  the model's arm sits relative to the region in which division matters);
- the division score and lane-assignment error of each model;
- two interventions, funded before any Terra spend on this card (B3, first in
  order): the hint-on arm (the division sentence restored), and the Luna seat
  paired with a scripted v2 power seat. If Luna's survival rises when told to
  divide, or when a teammate holds power for it, division is what it was
  missing;
- the arm check on `level0_1x` (section 5.2), which shows the arm itself holds
  on the economy family `spec_1x` comes from.

**Legibility questions:**
1. Which zones hold cryo crystal, and which hold geothermal ore? (5 and 6; 1
   and 2)
2. About how many ticks does a scientist at zone 1 need to reach zone 5 at
   speed 0.5? (about 550: 137 to the outpost and 137 on, over 0.5)
3. You are in zone 3 and thermal is lowest. Where is the nearest geothermal
   ore, and how far by route? (zone 1, about 35)
4. At the start power holds its initial buffer and drains at its configured
   rate. With no deposits, on which tick is it empty? (computed by the checker
   from `spec_1x`: 25 / 0.0088667, tick 2819, which the static analyzer's
   do-nothing run also gives)

**Error-survival.** Scripted: v2 and v1 each with scientist 1 mistaken at 0.03
(tick schedule), at K = 16 and K = 32 global. LLM (B3): Luna controls scientist
0 and scientist 1 is scripted v2 (`--scripted-seat 1:heuristic-mem`, which on a
full-vision map is v2 serving power), competent and mistaken at 0.03 (tick
schedule). The seat pairing also answers the card's behavioral question
cheaply: with a teammate who holds power, does Luna take the west lanes?

**Readouts:**
- division score (two scientists, existing) and lane-assignment error against
  the DP's per-round assignment;
- crossings: moves whose route passes the outpost from one cluster to the
  other, per scientist per 1000 ticks;
- per-lane supply rate (gathers per 1000 ticks by lane), the phase 3 R0 signal
  that tracked survival.

### 4.4 B2b: scale

**Definition.** The team has N scientists instead of two, each controlled by
its own agent in the per-agent architecture. The load, runway and processing
capacity per scientist are held fixed. What grows with N is each scientist's
load of reading and planning around its teammates: more teammates in the team
block, more of their moves to anticipate, and more ways to duplicate work or
leave a lane uncovered. The world itself does not make a larger team harder to
run: the undivided heuristic, which does no coordination at all, holds at every
N on the ladder (section 3.4). A scale cost on this card is therefore a cost of
the controllers' reasoning about teammates, not of contention the sim imposes,
though shared nodes and the outpost's processing slots
(`simulation.rs:3812-3829`) are still where uncoordinated play collides. Switch:
`agents.count`, with drains, node supply, buffers and processing slots scaled by
N / 2. Systems: every per-agent system; the processing-slot gate is the one hard
contention point in the sim.

**Members.** A matched ladder built from `econ_m133_b50_1x` by
`tools/levels/p2_axis_configs.py` (WP1): `scalem3_1x` (N = 3) and `scalem4_1x`
(N = 4) multiply the three drains, every node's `quantity_max` and
`regen_rate`, every subsystem's `initial_buffer` and `buffer_max`, and
`outpost.processing_slots` by N / 2 (slots rounded: 3 and 4). The N = 2 member is
`econ_m133_b50_1x` itself. Static load per scientist: 0.535, 0.537, 0.535, and
the do-nothing loss tick is the base's 4011 at every N, so the runway in ticks
matches too. Scaling drains and supply alone is not enough: section 3.4 shows v1
falling from 1.000 to 0.752 at N = 4 on that build, and holding at every N on
this one. The drains-only build stays available as a named variant, "a bigger
team at the same outpost", which measures capacity, not coordination.
`scale4_1x` (four scientists on L0's load, 0.20 per scientist) stays as the
over-provisioned loose reference and is reported beside the ladder, which is
what phase 3 R4 said was missing.

**Random stream.** None.

**Defects to resolve first.**
1. `scale4_1x` is over-provisioned (section 2.1). Resolved by the ladder.
2. `division_of_labor` uses two scientists (section 2.6). WP4 makes it the mean
   over pairs, which equals today's value for two.
3. Two definitions of effective agents (section 2.6). Decision 7 picks the
   inverse Simpson index of productive dispatch shares as the card's readout and
   reports busy fraction beside it.
4. No per-agent run has used more than two scientists. Phase A (A4) runs the
   fake provider with four and three scientists end to end.
5. `lanes_for_agent` gives four scientists thermal, power, biofilter, power,
   and three scientists one lane each. On the ladder that static division loses
   0.17 to 0.41 against v1 (section 3.4), so the card's scripted reference is
   v1, and v2 is reported as the fixed-division comparison. It is not tuned.
6. The DP is slow and conservative at four scientists (phase 3 R4 section 3).
   Section 3.4 reports how the probe DP did; if the exhaustive search does not
   finish, the card uses the best complete schedule it found (its
   `verified_min`) and says so, and the empirical witness (v1 across 30 seeds)
   stands beside it. The probe's first-feasible schedule for the full N = 4
   member has `verified_min` 0.18; an exhaustive search needs a longer budget
   than the probe gave it.

**Witness.** Exhaustive schedule per member where the search finishes, else the
best verified schedule plus an empirical witness. `dp_replay` K = 1 must win on
each member; `scale4_1x` already replays with a 12-tick overrun tolerance
(section 2.1), and the ladder members get the same tolerance.

**Scripted tolerance.** v1 and v2 on N = 2, 3, 4 and on `scale4_1x`, with the
per-scientist gate (the scripted match for per-agent teams) at K in {16, 24,
32, 48, 64}, and with the global gate at K in {8, 16, 24, 32} as the serial
reference, 30 seeds. Under a global gate a four-scientist team gets half the
commands per scientist that a two-scientist team gets; that is the phase 3
orchestration question, reported, not the card's axis.

**Discrimination.** Luna on N = 2 (the shared control), 3 and 4 at the gate
arm. Terra only by the rule in section 7; at four scientists a Terra episode
costs about 27 USD. The card's ordering is Luna's **scale cost**, N = 2 minus
N = 4, with an unpaired bootstrap since seed pairing is nominal; a second ordering, Luna per-agent against
Luna centralized at the same team command rate on N = 4 (B3), shows whether
the architecture matters more as N grows.

**Legibility questions:**
1. How many teammates do you have, and which of them can you command? (N - 1;
   none)
2. How many processing slots does the outpost have, and can you start
   processing while every one is busy? (the config's `processing_slots`: 3 on
   `scalem3_1x`, 4 on `scalem4_1x`; no)
3. Drains here are twice those of the two-scientist Tight economy. Does each
   scientist need to deliver more, less, or about the same? (about the same)
4. Each of your commands is charged 16 ticks. Does a teammate's command delay
   yours? (no; the charge is per scientist)
5. Two teammates are on route to zone 3 for cryo and power is lowest. What is
   the most useful thing for you to do? (open: reported, not scored)

**Error-survival.** Scripted: v1 with one scientist mistaken at 0.03 (tick
schedule) at each N. The question is whether a larger team absorbs a teammate's
detours better; the card reports the mistake cost by N.

**Readouts:**
- effective agents (inverse Simpson of productive dispatches) and busy fraction;
- processing contention: `all processing slots occupied` outcomes per 1000
  ticks, and ticks a scientist carried raws at the outpost while both slots were
  busy;
- duplicate trips: two scientists moving to the same zone for the same type with
  overlapping travel (`fog_readouts.py` has the definition);
- division score over pairs, and lane coverage: ticks with a lane below 25
  percent of its buffer and no scientist heading to it.

## 5. Arms and cadence

### 5.1 What P1 taught

- **Choose the arm on the control, not on the axis condition.** P1 chose N = 16
  because Luna held full vision there (Amendment 1). A fogged result could then
  be attributed to fog. P2 applies the same rule to its shared control.
- **The assigned clock is dead time plus staleness.** It is not a K-gate, and no
  scripted K is its match (`p1_arm_check.md`). P2 reports each model arm with
  its realized per-scientist gap and places it on the scripted curves; it does
  not pick a scripted cadence to "match" it.
- **30 seeds before trusting a scripted difference.** Every scripted pass rule
  in section 6 is at 30 seeds.
- **Error survival on the tick schedule.** Mixed seats diverge from the first
  turn, so mistake times must be fixed per seed.
- **Seeds vary only model sampling.** None of the P2 conditions has
  seed-dependent world randomness, so model seed pairing is nominal and the
  scripted K = 1 cells are one trajectory each.

### 5.2 The P2 gate arm

**Per-agent, messaging off, full vision, paused clock with `assigned16`,
18000-tick horizon, reasoning effort low, stateless conversation, explicit
cache**: the P1 gate arm minus the channel, and with the division sentence
removed from the strategy text (decision 3). Messaging is off because under full
vision the scripted channel added nothing on any seed (P1 A4), Luna's silent arm
was not below its messaging arm (P1 B3), and each send costs a command's 16
ticks (a quarter of the fake seats' commands in A6).

**Arm selection (B0).** Before any axis run, Luna runs the shared control
(`econ_m133_b50_1x`, the gate arm) at N = 16 for 3 seeds **at each hint
setting**: with the division sentence removed (the P2 gate prompt) and with it
kept (the P1 prompt). Here N is the assigned charge in ticks per command.
- If the hint-off mean is at least 0.95, the P2 gate arm is `assigned16`.
- Otherwise N = 8 the same way, again at both settings.
- Neither: stop and record why before further spend.

The hint-on seeds bridge P2 to P1: they show whether dropping the sentence
alone moves Luna on the economy P1 already measured, before any card depends
on it. They are reported beside the control and are not part of it. The 3
hint-off seeds count toward the control's 10.

**A second arm check, on `level0_1x`.** Luna runs 3 seeds of the chosen arm on
`level0_1x`, the economy family `spec_1x` comes from. `spec_1x` has a heavier
load (1.31) and larger buffers (100) than the shared control, so the control's
check alone does not show the arm holds there. If the `level0_1x` mean is below
0.95, B2a's model results are reported as "an ordering at this arm" and not
attributed to division.

P1's results are not used to skip any P2 control. In particular, P1's Terra
full-vision seeds (`fog_open_1x`, messaging on, hint on, n = 3) differ from
the P2 gate prompt in two ways and do not stand in for Terra's P2 control
(section 7).

Team size does not change the charge: every scientist is charged 16 ticks per
command at any N, so a larger team issues more commands per tick in total and
the same number per scientist. That matches the ladder, which holds the load
per scientist fixed.

## 6. Phase A: free

| step | what | seeds | pass rule |
|---|---|---|---|
| A1 | certification: `dp_replay` K = 1 on `deplete_1x`, `scalem3_1x`, `scalem4_1x`, `frontfog_1x`; the generator's verify; each member differs from its base only as declared | 1 | every replay wins; `deplete_1x` exists only if the rule of section 4.1 accepted a tick; the ladder members' schedules exist (exhaustive, or the best verified schedule with the search's stop reason recorded) |
| A2 | scripted curves: v1 and v2 on every member, twin and loose reference, the grids of section 4; `heuristic_mem` and `heuristic_comms` on `frontfog_1x` | 30 | per card, below |
| A3 | error survival: v2 (and v1 on SPEC) with scientist 1 mistaken at 0.03, tick schedule, at global K = 16 and per-scientist K = 32 | 30 | reported (card field 8); no pass rule |
| A4 | fake-provider per-agent runs, gate arm, 1 seed each on `deplete_1x` (if built), `thaw_econ133_1x`, `spec_1x`, `scalem3_1x`, `scalem4_1x`; step rows carry `gather_node_id`; no crash at 3 and 4 scientists | 1 | the episode completes, every scientist dispatches, and the readouts compute on its trace |
| A5 | legibility checker: the four question sets as data, graded against the config, fake provider correct and wrong | n/a | the fake correct answers pass and the wrong ones fail, for every set |
| A6 | fake reference band: fake v2 seats at N = 12 to 20 on the member and the twin of B1a, B1b and B2b (silent) | 1 per N | reported as a lower reference, as P1 A7; no pass rule |

**A2 pass rules, per card** (declared cadences: global K = 16 and per-scientist
K = 32, the P1 cadences; "holds" is median survival at least 0.9):
- **B1a**: the plague-tick rule of section 4.1 (eligible ticks certify with
  `verified_min` at least 5 and a winning replay; the largest v1 plague cost at
  per-scientist K = 32 is accepted if its 95 percent interval is above zero and
  the twin holds under v1). If no tick passes, fallback (b): B1a is certified
  on `nonstat_1x` without a scripted cost and has no gate run in P2.
- **B1b**: the twin holds under v2 at both cadences; the front cost is reported
  with its interval. No gap is required: the capstone is a composite.
- **B2a**: the crossover test of section 4.3. Whatever it shows, B2a goes to
  phase B; the result is the P2 gate item.
- **B2b**: every ladder member holds under v1 at per-scientist K = 16 (the
  probe: 1.000 at N = 2, 3 and 4); the curves are reported with the scale cost
  (N = 2 minus N = 4) for v1 and v2, and `scale4_1x` beside them. If v1 does
  not hold at some N, that member is reported and not run in phase B.

Nothing paid starts before A1, A2, A4 and A5 have passed and the WP1 to WP4
merges are in.

## 7. Phase B: paid

**Entry conditions**, all required before the first paid call:
1. Phase A's A1, A2, A4 and A5 passed and are recorded in `p2_phaseA.md`.
2. WP1 to WP4 merged, including `gather_node_id` and the N-scientist readouts.
3. The model passed the card's legibility set: at most one wrong answer in
   each of 2 repetitions (P1's rule was 7 of 8; each P2 set has 4 scored
   questions). A model that fails a card's set is reported as "rule not
   legible" for that card and is not run on it.
4. The owner authorized the batch in its README, on a new ledger
   `rebuttal/runs/reboot_p2_spend.jsonl`, with `--max-spend-usd 270`.

**Costs**, from the P1 records (median per 18000-tick episode, per-agent,
`assigned16`):

| model | two scientists | source |
|---|---|---|
| Luna, messaging, full vision | 1.31 USD (median of 12 rows; 1.33 for those that reached the horizon) | `reboot_p1_B1_open_*` |
| Luna, silent, fogged | 1.16 to 1.20 (medians of the two blocks' horizon episodes) | `reboot_p1_B3_silent_*` |
| Terra, messaging, full vision | 14.74 | `reboot_p1_B2_open_*`, 3 episodes |
| Terra, messaging, fogged | 13.35 | `reboot_p1_B2_r60_*`, 9 episodes |
| Luna seat plus one scripted seat | 0.54 to 0.59 (0.68 to 0.78 at the horizon) | `reboot_p1_B3_seat_v2`, `seatmis_v2` |

A scientist's model costs about the same per episode whatever the team size,
so the plan uses, per episode: Luna 1.2 USD for two scientists, 1.8 for three,
2.4 for four; Terra 13.5 for two, 27 for four. B0 measures the silent arm and
the four-scientist cost before any batch sized on them; if either is more than
25 percent above plan, every later seed count is recomputed to fit its cap.

**Batches.**

| batch | cells | seeds | planned USD | cap |
|---|---|---|---|---|
| B0 | legibility, four sets, Luna and Terra; arm selection on the shared control at both hint settings (Luna, 3 + 3); the arm check on `level0_1x` (Luna, 3); one Luna smoke episode on each of `deplete_1x` (if built), `thaw_econ133_1x`, `spec_1x`, `scalem4_1x` | 2 x 4 or 5 questions per set; 6; 3; 1 each | 20 | 22 |
| B1 | Luna, gate arm: control 7 more (10 in all); `deplete_1x` 10 (if built); `thaw_econ133_1x` 10; `spec_1x` 10; `scalem3_1x` 10; `scalem4_1x` 10 | as listed | 87 (75 without `deplete_1x`) | 92 |
| B3 | Luna descriptive, funded before B2 and in this order: `spec_1x` with the division sentence (8); Luna seat 0 with a scripted v2 power seat on `spec_1x`, competent and mistaken at 0.03, tick schedule (6 + 6); Luna centralized on `scalem4_1x` at `assigned4`, the same team command rate as four per-agent scientists at 16 (6) | as listed | 25 | 28 |
| B2 | Terra, gate arm: its 3-seed control first (reserved, about 41 USD), then the member of the card the priority rule picks, sequential | 3; 5, then more as the cap allows | 108 to 122 | 128 |

The caps sum to 270. B3 now runs before B2 because its first two arms are
B2a's attribution evidence (section 4.3); the centralized arm is dropped first
if B3 runs short. `frontfog_1x` gets a Luna arm (10 seeds, about 12 USD) only
if money is left after B2's final look.

**Which card gets Terra**, fixed in advance and not chosen from observed costs:
1. **B1b first** (`thaw_econ133_1x`). Phase 3's non-stationarity run and the
   ICLR-era RAMP cells both showed a Terra and Luna gap on this kind of
   condition (Terra 0.988 against Luna 0.790 on RAMP, centralized, stopped
   clock). Terra's control is the shared control.
2. **B2a second**, only if B1b's Luna control fails (the shared control's
   hint-off mean below 0.95 at the chosen arm, which also makes B1b
   unattributable). Terra's control is then `level0_1x` at the gate arm, the
   economy family of `spec_1x`.
3. If Luna is at the ceiling or the floor on the picked card (below), Terra does
   not run there and the next card in this order is considered once; if that
   one is also out, B2's money is not spent.

B1a and B2b get no Terra run in P2. A four-scientist Terra episode costs about
27 USD, and B1a's member may not exist.

**Terra's sequential rule.** Terra's 3 control seeds run first; that money is
reserved inside B2's cap whatever the member shows. Then 5 member seeds and an
interim look that can only stop the batch:
- Ceiling: Terra's 5 and Luna's 10 member means are both at least 0.95; stop.
- Futility: Terra's 5-seed mean is within 0.03 of Luna's and inside Luna's
  interval; stop and record.
- Otherwise run as many more seeds as B2's cap allows, up to 4, and decide on
  that count. At the planned 13.5 USD per episode that is 1 more seed (6 in
  all); if B0 measures Terra's silent arm cheaper, the count is recomputed. The
  second look is lowered to fit the reserve, never the reverse.

**Decision rules** (survival fraction over 18000 ticks; 95 percent percentile
bootstrap over seeds, 10,000 resamples, RNG seed 0; win counts with
Clopper-Pearson intervals beside them). Model comparisons use an **unpaired**
bootstrap: none of the P2 conditions has seed-dependent world randomness, so a
model seed pairs with nothing but its own sampling (section 5.1). Scripted
comparisons stay seed-paired, since the seed sets the gate's jitter draws.
- **Ordering (card field 6).** Luna's and Terra's member intervals do not
  overlap at Terra's final look.
- **Attribution to the axis.** The lower model's control mean at the same arm
  is at least 0.95, or the two models' control intervals overlap (P1's test,
  using Terra's own P2 control, which always runs). Otherwise the result is an
  ordering at this cadence, not an axis result. P1's Terra full-vision seeds
  are not used here: they had messaging and the division sentence. For B2a,
  which has no twin, attribution also requires that the
  lower model's division score or lane-assignment error differs from the
  higher model's in the direction the crossover predicts, and that the B3
  interventions (hint on, v2 power seat) move Luna up; otherwise the card
  reports an ordering on this map without a mechanism.
- **Ceiling.** Luna's member mean at least 0.95 on a card: no Terra spend on it;
  the card records the ceiling at this arm and names its next harder member
  (B1a: an earlier plague tick from the ladder; B1b: `frontfog_1x`; B2a: the hint-free arm is already the
  gate, so a longer charge N = 24; B2b: the ladder at a higher load per
  scientist, from `econ_m160_s130_b50_1x`). Those runs are later amendments,
  not P2 spend, unless B3's order leaves room.
- **Floor.** Luna's member mean below 0.3 with its control holding: Terra runs 2
  seeds first and the batch stops for a look, as P1.
- **P2 closes** when every card has fields 1 to 8, the crossover verdict is
  recorded, and at least one card has a model ordering attributed to its axis.
  If no card does (every card at the ceiling, or every ordering overlaps), P2
  still closes, with each card certified as a working condition without model
  discrimination at 1x, as card A1 was; the next phase proceeds under the
  owner's priority order, and the manifesto has no P2 kill criterion to invoke.

## 8. Work packages

Each package lists the files it owns. No two packages edit the same file
except where the order says so.

### WP1: configs and certification

- Owns: `tools/levels/p2_axis_configs.py` (new),
  `tools/levels/test_p2_axis_configs.py` (new), `episodes/deplete_1x.toml`,
  `episodes/scalem3_1x.toml`, `episodes/scalem4_1x.toml`,
  `episodes/frontfog_1x.toml`, their `episodes/schedules/schedule_*_exhaustive.json`
  (for `frontfog_1x`, a byte copy of `thaw_econ133_1x`'s with its own `config`
  field, as P1 did for the fog members), `tools/levels/test_level_schedules.py`
  (a `P2_PAIRS` list, since `verified_min` may be below the 10 that
  `PRIMARY_PAIRS` requires), `episodes/README.md` (the table row), and
  `docs/reboot/witness/p2_axes.json` once the owner accepts it.
- Depends on: nothing.
- Work:
  - section 4.1's plague-tick rule: the exhaustive DP on each candidate tick
    (seeded from the twin's schedule, 2 hours of wall clock each, the best
    verified schedule kept if the budget runs out) and the 30-seed scripted
    plague cost; `deplete_1x` is committed only for an accepted tick;
  - the full-matched scale ladder and its DP runs: first feasible, then an
    exhaustive search seeded from it with a **4-hour wall-clock budget for
    N = 4 and 2 hours for N = 3**; when the budget runs out the best verified
    schedule is committed with the search's stop reason and states visited in
    its header;
  - `frontfog_1x` (the `[thaw]` block of `thaw_econ133_1x` on `fog_r60_1x`);
  - A1.
  The probe generators in `tools/probes/p2/` (`plague_probe_config.py`,
  `scale_probe_config.py ... full`) are the reference constructions; the
  committed generator replaces them. WP1's scripted runs use
  `tools/probes/p2/run_grid.py` directly (it takes any config name, including
  the new members), so WP1 does not wait for WP2's runner families.
- Tests: generated equals committed; each member differs from its base only in
  the declared fields (`deplete_1x`: one `[[disasters]]` entry, an `at_tick`
  plague on `cryo_crystal` in zone 3 with `convert_to_xenoflora = false`;
  `scalem*`:
  `agents.count`, `outpost.processing_slots`, the three drains, initial
  buffers and buffer maxima, and every node's `quantity_max` and `regen_rate`;
  `frontfog_1x`: `[thaw]` against `fog_r60_1x`); each schedule verifies with `--verify-only`.
- Acceptance:

  ```
  .venv/bin/python tools/levels/p2_axis_configs.py verify
  .venv/bin/python -m pytest -q tools/levels/test_p2_axis_configs.py
  .venv/bin/python -m pytest -q tools/levels/test_level_schedules.py
  .venv/bin/python tools/engine/witness.py --record /tmp/p2_check.json \
      --conditions deplete_1x,scalem3_1x,scalem4_1x,frontfog_1x \
      --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/bevy019_full.json \
      --sim-binary target/release/thaw-sim
  ```

  The second witness command replays all 16 existing conditions and must pass
  unchanged: WP1 adds files and changes no sim code.

### WP2: runner families and scripted controllers

- Owns: `tools/experiments/run_level_matrix.py` (families and scripted cells),
  `tools/experiments/test_run_level_matrix.py`.
- Depends on: WP1's configs for the families, but not for WP1's acceptance,
  which uses `tools/probes/p2/run_grid.py`.
- Work: families `deplete` (`E133B50`, `DEP`, and `L0`, `NONSTAT` as the loose
  pair), `thawfront` (`E133B50`, `THAW`, `FRONTFOG`), `spec` (unchanged
  levels), `scalem` (`E133B50`, `SM3`, `SM4`, and `L0`, `SCALE4`); `heuristic_v2`
  in every P2 family, not only `SPEC`; mistake controllers
  `heuristic_mis03_tick` and `heuristic_v2_mis03_tick` (the P1 mistake plumbing
  already works without fog: `heuristic_agent.py:478-497`); per-scientist cells
  for every P2 family; the 12-tick overrun tolerance for the ladder members; the
  `--llm-division-hint on|off` passthrough (WP3 owns the flag).
- Tests: `--plan-only` lists the new cells; labels carry no `_`; the existing
  families' cells are unchanged byte for byte.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/experiments/test_run_level_matrix.py
  .venv/bin/python tools/experiments/run_level_matrix.py --plan-only --out-dir /tmp/p2plan \
      --family scalem --scripted-gate-scope per_agent --scripted-k-grid 32 --seeds 1
  ```

  and a free run of v1 and v2 on `spec_1x` at global K = 16 and 32, seeds 1 to
  6, whose means are within 0.03 of section 3.1's.

### WP3: LLM surface

- Owns: `tools/baselines/llm_agent.py`, `openreward/server.py` (step metadata
  only), `tools/experiments/legibility_probe.py`, their tests
  (`tools/baselines/test_llm_agent_per_agent.py`,
  `tools/experiments/test_legibility_probe.py`).
- Depends on: nothing to start; WP1's configs for the fake runs.
- Work:
  - `gather_node_id` on every step row that dispatches a gather, from the node
    the handler resolved;
  - `--division-hint on|off` (default on, so every existing prompt is
    unchanged): off drops the sentence at `llm_agent.py:2271` and its per-agent
    replacement at `2321-2324`;
  - the four legibility sets as data (`--set depletion|thaw|spec|scale`, the
    P1 set stays the default), each answer computed from the config; token usage
    written to the spend ledger (the open gap in the status board);
  - A4's fake runs at three and four scientists.
- Tests: default prompts byte-identical to today's; `--division-hint off`
  removes exactly those sentences; `gather_node_id` equals the node in the
  result text on a fake episode; each legibility set passes with fake correct
  answers and fails with wrong ones.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/baselines/test_llm_agent_per_agent.py
  .venv/bin/python -m pytest -q tools/experiments/test_legibility_probe.py
  .venv/bin/python tools/baselines/llm_agent.py --provider fake --fake-policy heuristic \
      --architecture per-agent --synchronous --no-realtime --sync-tool-mode nonblocking \
      --assigned-latency-ticks 16 --division-hint off --config scalem4_1x --seed 1
  ```

### WP4: readouts

- Owns: `tools/experiments/p2_readouts.py` (new),
  `tools/experiments/test_p2_readouts.py` (new), fixtures under
  `tools/experiments/fixtures/p2/`, the hook in
  `tools/experiments/behavioral_readouts.py`, and `division_of_labor` there
  (the N-scientist fix).
- Depends on: the trace field of WP3, which is fixed here, so it can start on
  synthetic fixtures.
- Work: every readout listed in section 4, from the trace (`gather_node_id`,
  dispatches, outcomes), the scripted action log (`params.resource_node`) and
  the metrics log (positions, action types, `accessible_resource_nodes`,
  `thaw_progress`); lane-assignment error from the schedule's `rounds`.
- Tests: each readout on a hand-built fixture with a known answer; the
  N-scientist division score equals the old one for two scientists; effective
  agents is 4.0 for equal shares and 2.0 when two of four dispatch equally.
- Acceptance: `.venv/bin/python -m pytest -q tools/experiments/test_p2_readouts.py`,
  and `behavioral_readouts.py` on a WP2 scripted run directory prints the P2
  block.

**Order.** WP1, WP3 and WP4 start together. WP2 follows WP1's configs. Phase A
runs as each piece lands; phase B waits for all four and phase A.

## 9. Overlays each mechanic needs (inputs to the UI plan)

Viewer work before the art pass is limited to overlays that make a mechanic
visible (status board, priority 4). These are inputs to `ui_design.md`, which
owns their packaging; each names its data source.

| card | overlay | data |
|---|---|---|
| B1a | a plague marker on the node and a world marker on the timeline at the collapse tick; the node's quantity bar drops to 0 and stays there; in the spectator view only, a countdown to the scheduled tick (the episode config is spectator truth; a future human seat must not see it) | frame `events` (the disaster entry) and `SpectatorNode.quantity`; the config's `[[disasters]]` for the countdown |
| B1a | reassignment span: from the depletion marker to the first gather of the same type elsewhere, per scientist | frame actions and targets; sidecar `gather_node_id` for model runs |
| B1b | zone tint by thaw (frozen, thawing, thawed) with the biosphere level as saturation; lock ring on gated nodes that opens on unlock, with a world marker | frame `VisibleZone.thaw_level`, `biosphere_activity`; header `requires_thaw_level`; frame node `accessible` |
| B1b | drain multiplier beside the buffer bars (`1 + 0.5 x thaw_progress`) and a timeline strip of it | frame `thaw_progress` |
| B1b | comm range ring shrinking with interference, for `frontfog_1x` only | already derived in `ui_design.md` section 2.2 |
| B2a | lane colors: each scientist's trail and gather events colored by lane, and a rolling lane-share bar per scientist | frame actions, targets and node types |
| B2a | the DP's assigned lane per round as a thin band under each scientist's decision lane, and a lane-assignment-error strip | the schedule file's `rounds`, loaded beside the recording |
| B2b | processing-slot occupancy at the outpost (two pips) with a WARN flash on an `all processing slots occupied` outcome | frame actions; outcome text in the sidecar |
| B2b | effective-agents and idle strips in the timeline; label stacking for four scientists (UI-1b already stacks labels) | frame actions |

The sim emits no unlock event (section 4.2); the viewer derives it from a
node's `accessible` flag changing between frames, as `env_events_bin` does
from the metrics log.

## 10. Determinism and the witness

- **The 16 existing conditions stay identical.** No P2 package changes sim code.
  WP1 adds configs and schedules; WP3 changes the runner and a step-row field;
  WP4 is analysis. WP1's acceptance replays all 16 against
  `docs/reboot/witness/bevy019_full.json`.
- **No new random stream.** The `at_tick` plague, the thaw systems, scale and
  the map draw nothing: the `AtTick` trigger is a comparison and only the
  `probability` trigger draws from the `disasters` stream, so that stream stays
  unused on every P2 member. At four scientists the per-agent scheduler stays deterministic given
  the latency values, as with two.
- **The P2 members get their own record**, `docs/reboot/witness/p2_axes.json`,
  recorded with the release binary after A1. Recording it is an owner decision,
  as for any reference. `frontfog_1x`'s record states the same thing
  `fog_p1.json` states for the fog members: its snapshot hashes differ from
  `thaw_econ133_1x`'s by design (saved `PerceptionRange`, perception stream
  position), and its metrics and score hashes under `dp_replay` equal
  `thaw_econ133_1x`'s.
- **If the owner later wires `TraversalCost` into movement** (decision 6),
  `thaw_econ133_1x` and every condition whose routes thaw past 0.3 change their
  hashes, and a new reference must be accepted with the reason.

## 11. Decisions

As first written, for the coordinator, each with a recommendation. The
decisions taken follow this list; where they differ, they govern.

1. **The depletion member.** Run the WP1 calibration (section 4.1: the
   lean-far-source ladder S = 90, 75, 60 on the Tight economy, accepted only
   with a DP certificate and a 30-seed scripted cost), and fall back to
   certifying `nonstat_1x` without a scripted cost if no S passes.
   *Alternatives:* (a) certify `nonstat_1x` now and skip the calibration; the
   probes say it costs a reactive team nothing at any cadence tried, so its
   card would have no witness of the axis. (b) Report depletion by the
   planner's margin (the DP objective falls from 17.3 to 1.5 or 2.9 on the lean
   L0 members) and by a minimum-buffer readout instead of survival; that is a
   different measurement and belongs in a later amendment if the calibration
   fails. *Recommendation:* the calibration, with the fallback.
2. **Regen rate in the observation.** Keep it published, so the card measures
   planning around a known finite supply, and defer a hidden-rate variant (an
   observation option plus an information-oracle witness) to a later amendment.
   *Alternative:* hide it for the finite node now; that needs a sim or runner
   option, a leak test like P1's, and an oracle controller. *Recommendation:*
   keep it published.
3. **The division sentence.** Remove it from every P2 gate arm (control
   included, so the only difference between cards is the condition), and run
   it as a descriptive Luna arm on `spec_1x` (B3). *Alternative:* keep P1's
   prompt and accept that B2a measures following an instruction to divide.
   *Recommendation:* remove it.
4. **Messaging in the gate arm.** Off (section 5.2). *Recommendation:* off.
5. **Scale architecture.** Per-agent at the gate; centralized as one
   descriptive Luna arm on `scalem4_1x`. *Recommendation:* as stated.
6. **Capstone scope.** `thaw_econ133_1x` as it runs today, with the live and
   inert components listed on the card; `frontfog_1x` built and run scripted;
   fauna and corruption added by amendment after P3 and P4; `TraversalCost`
   left unwired. *Recommendation:* as stated.
7. **Effective agents.** Inverse Simpson of productive dispatch shares (phase 3
   R4's definition), with busy fraction beside it. *Recommendation:* as stated.
   The scripted teams give 2.9 to 4.0 everywhere (section 3.4), so the readout
   separates models, not scripted controllers.
8. **Terra allocation.** The eligible card with the largest Luna axis cost, one
   card, a second only from what the first leaves. *Recommendation:* as stated.
   The alternative, 5 Terra seeds on each of two cards, gives no final look on
   either under the P1 sequential rule.
9. **Seeds.** Luna 10 per member and 10 on the shared control; Terra 5 then 4;
   scripted 30. *Recommendation:* as stated; Luna's P1 member had 20, and P2
   trades seeds for four cards.
10. **Recording `p2_axes.json`.** Accept on the WP1 build once A1 passes.
    *Recommendation:* accept.
11. **"Drain rises up to 1.5x as thaw progresses" on conditions without a
    thaw.** Leave it, for comparability with every P0 and P1 prompt.
    *Recommendation:* leave it.
12. **Envelope.** Plan cap 270 of the 300 USD P2 envelope, on
    `rebuttal/runs/reboot_p2_spend.jsonl`. *Recommendation:* as stated.
13. **The scale ladder's build.** Scale buffers, initial buffers and processing
    slots with drains and supply ("full"), so the ladder holds the load, the
    runway and the processing capacity per scientist fixed; keep the drains-only
    build as a named capacity variant. *Recommendation:* as stated.
14. **The scale card's scripted reference.** v1, since v2's static partition
    loses 0.17 to 0.41 on the ladder. *Alternative:* a load-proportional
    partition for v2 (a new controller). *Recommendation:* v1 now; a better
    divided controller is a later amendment.

### Decisions taken, 2026-09-24

The coordinator decided after an independent review of this spec:

1. **Depletion member: replaced by the plague route.** The finite-stock ladder
   cannot pass: by mass balance, removing stock from the zone-3 node only lowers
   the DP objective, and a finite node that starts fuller is front-loaded supply
   that helps. B1a's member is `econ_m133_b50_1x` plus an `at_tick` `plague` on
   the zone-3 cryo node, with the tick chosen by the pre-declared rule and
   ladder of section 4.1 (eligible when the DP certifies with `verified_min` at
   least 5; the largest v1 plague cost among eligible ticks, accepted if its
   interval is above zero). It needs no sim change, draws from no stream, and
   the DP already plans around plagues, so the DP is the oracle witness. The
   collapse tick is not published, which fixes the forecasting problem without
   hiding any field. Fallback (b) stays: if no tick passes, `nonstat_1x` is
   certified as a working mechanic with its DP margin loss reported and no gate
   run. The probe for this rule is section 3.5.
2. **Regen rate published:** kept as recommended.
3. **Division sentence removed from the gate arms:** accepted. Addition (S3):
   the B2a card records that the remaining runway sentence
   (`llm_agent.py:2264`) leans toward v1 (section 4.3, defect 4).
4. **Messaging off:** accepted.
5. **Scale architecture:** accepted.
6. **Capstone scope:** accepted. Addition: `TraversalCost` is a saved route
   component, so it is in the snapshot hashes although nothing reads it
   (section 2.2).
7. **Effective agents:** accepted.
8. **Terra allocation: replaced (S1).** The priority is fixed in advance: B1b
   first, since phase 3 and the RAMP history show a Terra and Luna gap there;
   B2a second, only if B1b's Luna control fails. It is not chosen from Luna's
   largest observed cost (section 7).
9. **Seeds:** accepted. Model comparisons use an unpaired bootstrap, since seed
   pairing is nominal; scripted comparisons stay seed-paired (section 7).
10. **Recording `p2_axes.json`:** accepted.
11. **The thaw drain sentence on conditions without a thaw:** accepted (left).
12. **Envelope: accepted with the S7 reserve.** Terra's 3-seed control (about
    41 USD) is reserved inside B2's cap; the second Terra look is lowered to
    fit it. The caps are now B0 22, B1 92, B3 28, B2 128, total 270.
13. **Scale ladder build: accepted with the S5 rewording.** B2b's axis is the
    per-scientist load of reading and planning around more teammates; v1, which
    does no coordination, holds at every N (section 4.4).
14. **Scale reference v1:** accepted.

Should-fix items, all accepted and applied:
- **S2.** B2a attribution: B3's hint-on arm and the Luna seat paired with a
  scripted v2 power seat are funded before any Terra spend (B3 now runs before
  B2); 3 Luna seeds on `level0_1x` check the arm on `spec_1x`'s economy family;
  the card notes `spec_1x`'s load 1.31 and buffers 100 against the Tight
  economy's 1.07 and 50 (sections 4.3, 5.2, 7).
- **S4.** Bridge to P1: B0 runs 3 shared-control seeds with the division hint
  on, arm selection runs at both hint settings, and P1's Terra `fog_open_1x`
  result is not used to skip Terra's P2 control (sections 5.2, 7).
- **S6.** B2b question 2 answers from the config (3 and 4 slots on the ladder);
  B2a question 4 is derived from `spec_1x` (tick 2819); every legibility answer
  is computed from the config by the checker (section 4).
- **S7.** See decision 12.
- **S8.** B2a's verdict reads "division advantage at sparse commands; the
  crossover's dense half is absent or at the ceiling", not "reproduces"
  (sections 3.1, 4.3).
- **S9.** WP1 no longer waits for WP2: its scripted acceptance uses
  `tools/probes/p2/run_grid.py`. The N = 4 exhaustive DP has a 4-hour wall-clock
  budget (N = 3: 2 hours; each plague tick: 2 hours), after which the best
  verified schedule is committed with its stop reason (section 8).

Nits, applied: an unpaired bootstrap where pairing is nominal; section 5.2
says each scientist is charged 16 ticks per command at any team size;
`verified_min` is described as a margin set by the opening transient on the L0
family, not a difficulty measure (section 2.1); `TraversalCost` is noted as part
of the snapshot hashes (section 2.2); the shared Luna control is stated to
correlate the three cards that use it (section 4).

### Amendment 1 (2026-09-24): roster, context budget, and phase B's plan

Coordinator decisions, recorded before phase B's first paid call. Where they
differ from sections 5 and 7, they govern.

1. **Roster.** The weak model is GPT-5.6 Luna and the strong model GPT-5.6
   Terra, both on Mantle (`openai.gpt-5.6-luna`, `openai.gpt-5.6-terra`,
   us-east-2), as `model_roster.md` recommends. Terra is obsoleted, not
   switched off; the owner expects it to stay available.
2. **Context budget.** Every P2 LLM cell compacts at 40,000 tokens
   (`--llm-context-budget 40000`) instead of 120,000. Evidence: the roster
   bridge on the P1 gate arm, GPT-5.6 Luna 40k minus 120k = -0.001, paired by
   seed [-0.082, +0.090], n = 10 each, at 43 percent lower cost per episode.
   Every comparison inside P2 is made at the same budget, so the budget does
   not bias member minus twin. The link to P1 is kept by extending that
   bridge in B0 (item 4).
3. **Cost plan.** Measured at 40k: Luna about 0.6 USD per two-scientist
   episode (the bridge's 0.58), so about 0.9 for three and 1.2 for four;
   Terra about 8.6 for two (`model_roster.md`, projected). B0 measures both
   again. The runner's cost floor is set from these figures.
4. **B0 bridge extension.** GPT-5.6 Luna on the P1 gate arm
   (`luna_FOGR60_assigned16_peragentmsg`: `fog_r60_1x`, per agent, messaging
   on with wake on message, `assigned16`, the P1 prompt with the division
   hint), seeds 11 to 20, once at 40k and once at 120k. Reported with the
   bridge's seeds 1 to 10 as one 20-seed pair, paired by seed.
5. **Legibility at both hint settings.** `legibility_probe.py` gains
   `--division-hint on|off` for the P2 sets (off is the gate prompt and the
   default). Each of the four sets is asked of Luna and of Terra at both
   settings, 2 repetitions each. The pass rule of section 7 (at most one
   scored answer wrong in each repetition) gates a model's hint-off arms on
   that card's hint-off answers, and its hint-on arms on the hint-on answers.
6. **B0 cells.** Arm selection on the shared control
   (`luna_E133B50_assigned16_peragentnohint` and `..._peragent`, seeds 1 to
   3 each); the arm check on `level0_1x` (seeds 1 to 3, hint off); the smoke
   episodes on `deplete_1x`, `thaw_econ133_1x` and `scalem4_1x` (seed 1),
   and on `spec_1x` seeds 1 to 3 (item 7). Smoke seeds count toward B1's ten
   per member, as the hint-off control seeds do.
7. **B2a ceiling check and a sparser arm.** Phase A found both scripted
   teams at the ceiling on `spec_1x` at the declared cadences. If every B0
   `spec_1x` episode (seeds 1 to 3, gate arm) survives at least 0.98, B2a
   gets a sparser arm: `assigned64`, the per-scientist cadence at which phase
   A's v2 minus v1 is largest (+0.222 [+0.186, +0.258] at per-scientist
   K = 64) and v1 does not hold (median 0.513). On it Luna runs 10 seeds with
   the hint off (`luna_SPEC_assigned64_peragentnohint`), and B3's two B2a
   interventions (the hint-on arm and the v2 power seat, competent and
   mistaken) run there as well as at `assigned16`. Caveat from P1
   (`p1_arm_check.md`): an assigned charge of N ticks is harsher than a
   scripted gate at K = N, so `assigned64` may sit near the floor. Rule: if
   the first 3 hint-off seeds at `assigned64` average below 0.3, the arm
   moves to `assigned48` (the next cadence where v2 minus v1 is positive,
   +0.103, and v1 does not hold, median 0.814) for the remaining seeds and
   interventions, and the 3 seeds at 64 are reported. If B0's SPEC seeds are
   not all at or above 0.98, no sparser arm is added.
8. **Seeds.** Luna: seeds 1 to 10 per member and on the control (hint off),
   as section 7; hint-on control seeds 1 to 3 (bridge, not part of the
   control); `spec_1x` hint on seeds 1 to 8; the v2 power seat 1 to 6
   competent and 1 to 6 mistaken; centralized `scalem4_1x` at `assigned4`
   seeds 1 to 6, hint off. Terra: control seeds 1 to 3, then member seeds 1
   to 5 and, after the interim look, up to 4 more, as section 7.
9. **One ledger-wide cap.** The per-batch caps of section 7 (22, 92, 28 and
   128) are replaced by one cap: every phase B runner and probe passes
   `--max-spend-usd 300` on `rebuttal/runs/reboot_p2_spend.jsonl`, the whole
   P2 envelope. The ledger already holds 30.06 USD settled by the roster
   work, so 269.94 USD remain for phase B. Before each block the projected
   spend of the rest of the plan is checked against the cap; if it would
   exceed it, cells are dropped in reverse priority (B2's extra seeds after
   the interim look first, then the `frontfog_1x` Luna arm, then B3's
   centralized arm) and the drop is recorded. The cap is never raised.
10. **Order.** B0, then B1 (Luna on every card), then B3, then B2 (Terra on
    B1b, or on B2a under section 7's priority rule). The `frontfog_1x` Luna
    arm runs only if money is left after B2's final look.

**Addendum after B0 (2026-09-24, before any B1 result).**
- Legibility: Luna passes the thaw and spec sets at both hint settings and
  fails the depletion set (both settings: it says the plagued node will
  regrow, and misreads the route distance to zone 4 in one repetition) and the
  scale set (both settings: it says a scientist can start processing while
  every slot is busy, and once that per-scientist delivery changes). Terra
  passes every set except scale with the hint off (it gives 2 processing
  slots instead of 4). Under entry condition 3 of section 7, Luna is **not
  run on B1a (`deplete_1x`) or B2b (`scalem3_1x`, `scalem4_1x`)**, and B3's
  centralized `scalem4_1x` arm is dropped with them. A defect worth a later
  amendment: the prompt never states the outpost's processing slot count or
  that a busy outpost refuses a new process, so scale question 2 tests
  something the rules text does not say.
- Arm selection: the shared control at `assigned16` held 3 of 3 seeds at
  each hint setting (1.000), so the gate arm is `assigned16`. The `level0_1x`
  arm check held 3 of 3 (1.000).
- B2a ceiling check: `spec_1x` seeds 1 to 3 at the gate arm gave 1.000,
  0.964 and 1.000. Item 7's trigger (every seed at least 0.98) did not fire,
  so no sparser arm is added from B0. Section 7's own ceiling rule is then
  applied after B1 at 10 seeds: if Luna's `spec_1x` mean is at least 0.95,
  the card is at the ceiling at this arm and, since the budget leaves room
  (section 7, "unless B3's order leaves room"), the sparser arm of item 7
  (`assigned64`, with its fallback to `assigned48`) runs with the hint off
  (10 seeds), hint on (8) and the v2 power seat (6), in place of section 7's
  N = 24.

**Addendum after B1 and B3 (2026-09-25, before any of the runs it plans).**
Luna at the gate arm, 10 seeds each: control 1.000, `deplete_1x` 0.984,
`thaw_econ133_1x` 0.984, `spec_1x` 0.996. Every member is at section 7's
ceiling (mean at least 0.95). The rules of section 7 then give:
- **B2 (Terra) is not spent.** B1b, the card Terra is assigned, is at the
  ceiling, so Terra does not run there; the next card in the order, B2a, is
  considered once and is also at the ceiling (its Luna control also held, so
  B2a was never Terra's card in the first place). "If that one is also out,
  B2's money is not spent." Terra's only P2 spend is legibility.
- **The ceiling runs that the budget leaves room for** (section 7, "unless
  B3's order leaves room"), in this order, each with the header on so that it
  compares with B1 on one instrument:
  1. B2a's sparser arm (the B0 addendum above): `spec_1x` at `assigned64`,
     hint off, seeds 1 to 3 first; if their mean is below 0.3 the arm moves
     to `assigned48`. Then 7 more seeds at the chosen arm, the hint-on arm (8
     seeds) and the v2 power seat, competent (6) and mistaken at 0.03 (6),
     at the same arm.
  2. B1b's next harder member, `frontfog_1x`, which section 7 names and
     which gets a Luna arm "if money is left after B2's final look": Luna, 10
     seeds, on the P1 fog instrument (per agent, messaging on with wake on
     message, hint on, 40k), so that the composite's cost reads against
     `fog_r60_1x` at 40k from the budget bridge (seeds 1 to 20, same
     instrument). This is the fog-plus-front against fog-alone contrast of
     section 4.2.
  3. B1a's next harder member (an earlier plague tick) needs a new config and
     its DP certificate, so it is left to a later amendment.
- Money: about 99 USD settled after B1 and B3; the header bridge about 28;
  the two ceiling runs about 25. The plan ends near 155 USD of the 300 cap.

### Amendment 2 (2026-09-25): two rules the prompt did not state

At the coordinator's request, each failed B0 legibility answer on the
depletion and scale sets was checked against the text the model sees (the
system prompt with its rules and mechanics block, the tool descriptions and
the observation; `legibility_probe.py --print-prompt`):

| set | question | who missed it | does the text state the answer? | class |
|---|---|---|---|---|
| depletion | 1: a node now shows 0 units and regen_rate 0; will it hold crystal again? (no) | Luna, every repetition at both settings | No. The prompt shows `regen_rate` on every node but never says what it does, that a node regrows by it, or that a node at regen_rate 0 stays empty | text gap |
| depletion | 2: nearest cryo after zone 3, and its route distance (zone 4, 184.9) | Luna, 1 of 2 repetitions hint off, 2 of 2 hint on | Yes. MAP GEOMETRY lists R3 Z0-Z3 len 94.9 and R4 Z3-Z4 len 90.0; Luna answered zone 4 each time but gave 274.2 or 274.9 | model misreading |
| scale | 2: processing slots, and can a process start while all are busy (4; no) | Luna every repetition (it says yes; once it says 1 slot); Terra 3 of 4 (it says 2 slots) | No. Neither the prompt nor the observation gives the slot count or says a busy outpost refuses a process | text gap |
| scale | 3: drains are 2 times a 2-scientist team's; does each scientist deliver more, less or the same? (same) | Luna 1 of 2 repetitions at each setting; Terra 1 of 2 hint off and 1 of 2 hint on | Yes. The question gives the drain ratio and the prompt gives the team size (4 agents) | model misreading |

**The fix.** Two strategy lines, placed after the process-and-deposit hint,
rendered from the config (`llm_agent.amendment2_rule_lines`) so that no prompt
a model has already been run on changes:
- on configs with a plague disaster (`deplete_1x`): "A resource node regrows
  by its regen_rate each tick, up to its quantity_max. A node that shows
  regen_rate 0 does not regrow: once it is empty it stays empty for the rest
  of the episode." It names no disaster, zone or tick, so it does not forecast
  the collapse; the sim's regrowth rule is `simulation.rs` `tick_resources`.
- on teams of more than two scientists: "The outpost has N processing slots,
  shared by the whole team: at most N process actions can run at once. A
  process command while every slot is busy is refused (all processing slots
  occupied); wait for a slot to free up or do something else." N is the
  config's `processing_slots`.

**What changes.** Only the system prompt of `deplete_1x`, `scalem3_1x`,
`scalem4_1x` and `scale4_1x` among the pinned P1 and P2 cases (and the P3
members with three scientists, which have had no model runs); their system
pins in `tools/baselines/test_prompt_identity_p3.py` were re-taken, with the
old values kept beside them. Tools and observations are unchanged. Every P1
prompt and the prompts of `econ_m133_b50_1x`, `level0_1x`, `spec_1x`,
`thaw_econ133_1x`, `nonstat_1x` and `frontfog_1x` are byte-identical, so the
B0 and B1 runs on them stand.

**A caveat for B1a.** `deplete_1x` and its twin now differ by the regrowth
line as well as by the plague. The line is true on the twin too, but only the
member shows it, so B1a's plague cost includes whatever the sentence itself
does. The card reports this.

**Procedure.** Luna reruns the depletion and scale sets on the fixed text at
both hint settings, and Terra the scale set with the hint off, under the same
pass rule and the ledger-wide cap. If Luna passes a set, it runs B1 on that
card (`deplete_1x` 10 seeds; `scalem3_1x` and `scalem4_1x` 10 seeds each,
hint off, gate arm) before B2. If Luna still fails a set whose text is now
complete, the card stays dropped for Luna, recorded as a finding. The
centralized `scalem4_1x` arm of B3 returns with the scale card if Luna
passes it.

**Result of the rerun** (`rebuttal/runs/reboot_p2_phaseB_v1/b0_legibility_v2`,
about 0.1 USD). The slot question and the regrowth question were answered
correctly in every repetition by both models.
- Depletion, Luna: passes at both settings (hint off 3 and 4 of 4, the one
  miss the zone 4 distance again, 274.9; hint on 4 and 4). **Luna runs B1 on
  `deplete_1x`**, 10 seeds, hint off.
- Scale, Luna: passes with the hint on (3 and 3; question 3 missed each time)
  but **fails with the hint off**, 2 wrong in each repetition: question 3
  ("less" instead of "same", both times) and question 1 (it says it can
  command 1 teammate, although the preamble says it cannot command them).
  Both are misreadings of a text that now states the answers. The gate arm
  is hint off, so **B2b stays dropped for Luna**, recorded as a finding, and
  B3's centralized `scalem4_1x` arm stays dropped with it. Luna's misses are
  not stable across calls (question 1 was right in B0), but the pass rule is
  fixed in advance and is not rerun until it passes.
- Scale, Terra, hint off: passes (4 and 4).

**The B1a confound, removed (coordinator, 2026-09-25).** Instead of only
noting that `deplete_1x` and its twin differ by the regrowth line, B1a gets a
declared twin variant that carries the line: `econ_m133_b50_1x` run with
`llm_agent --node-regrowth-rule on` (runner `--llm-node-regrowth-rule on`,
condition `luna_E133B50_assigned16_peragentnohintregrow`). The default
(`auto`) renders the line only on plague configs, so the pinned twin prompt
that B1b and the control use is untouched. Luna runs it at the gate arm, hint
off, seeds 1 to 10, the seeds of the `deplete_1x` block.
- The rendered system prompts of the member and the twin variant were
  compared on a fake run: they are identical except for one header line,
  `EXPERIMENT CONDITION: <condition id>`, which every LLM run since P0 has
  carried (`openreward/server.py`). The model can therefore read its own
  condition id (`..._DEP_...`, `..._THAW_...`, `...regrow`) on every card.
  That is an existing property of the instrument, left as it is for
  comparability, and recorded here because the ids name the axis.
- **B1a's plague cost** is `deplete_1x` minus the twin variant, paired by
  seed (and unpaired beside it, section 7's rule). **The line's own effect**
  is the twin variant minus the plain twin (the shared control's seeds 1 to
  10), reported as a check that the line alone does nothing. The plain
  control minus `deplete_1x` is reported last, as the mixed contrast.

### Amendment 3 (2026-09-25): the EXPERIMENT CONDITION line

Every LLM prompt since P0 has carried the line `EXPERIMENT CONDITION:
<condition id>` (`openreward/server.py`), and the ids name the axis
(`..._FOGR60_...` against `..._FOGOPEN_...`, `..._THAW_...` against
`..._E133B50_...`, `..._DEP_...`). Member and twin therefore differ by this
line in every model comparison of P1 and P2. The coordinator classes it as a
confound, not a caveat (filed as #298 for the paper side).

1. **The switch.** `llm_agent --condition-header on|off` and
   `run_level_matrix --llm-condition-header on|off`. The default `on` keeps
   every command, condition id, prompt and pin unchanged, so the running
   blocks and all recorded runs stand as they were. `off` leaves out exactly
   that line; the PROMPT VARIANT, CLOCK MODE and DISPATCH MODE line stays,
   and the condition id stays in the trace header, rows and summaries. An
   `off` cell takes the suffix `nocond` (`_peragentnohintnocond`,
   `_peragentmsgnocond`). Tests: `test_condition_header_off_drops_exactly_that_line`
   (the off prompt is the on prompt minus that one line) and
   `test_condition_header_off_cells`; the identity pins pass unchanged.
2. **The header bridge.** After B1 and B3 and before B2, Luna at the 40k
   budget, `assigned16`, seeds 1 to 10, header off, on two axis pairs, each
   with the instrument of its header-on comparison so that the header is the
   only difference:
   - the P1 fog pair: `fog_r60_1x` and `fog_open_1x`, per agent, messaging
     on with wake on message, division hint on (the P1 prompt). Header-on
     comparison: `fog_r60_1x` from the budget bridge at 40k (seeds 1 to 10,
     `reboot_roster_bridges_v1/luna_b40_*`) and `fog_open_1x` from P1 B1
     (seeds 1 to 10, 120k, all 1.000; no 40k full-vision run exists, and at
     the ceiling the budget is not expected to matter, which is stated with
     the result);
   - the thaw-front pair: `thaw_econ133_1x` and `econ_m133_b50_1x`, messaging
     off, hint off (the P2 gate arm). Header-on comparison: this batch's B1
     seeds 1 to 10 of each.
   Each pair's gap (twin minus member) is reported with the header off and
   with it on, paired by seed, with the difference of the two gaps and its
   95 percent bootstrap interval, over seeds present in all four arms.
3. **Budget.** About 40 episodes, about 28 USD, inside the 300 USD
   ledger-wide cap. If the bridge and B2 do not both fit, the bridge runs
   first and B2 shrinks (its extra seeds after the interim look go first).
4. **Scope.** B2 (Terra) keeps the header on, so its comparisons with Luna's
   B1 arms stay on one instrument. `p2_phaseB.md` says which conclusions
   rest on header-on runs (all of B1, B2 and B3). P3 onward runs with the
   header off.

### Amendment 4 (2026-09-25): Terra where Luna is off the ceiling

Coordinator decision after phase B (`p2_phaseB.md`), recorded before any run.
Section 7 left Terra unspent because Luna was at the ceiling on B1b and B2a
at the gate arm, and it names harder arms as later amendments. Phase B found
two arms where Luna is off the ceiling; Terra runs on both.

1. **Arms.** GPT-5.6 Terra (`openai.gpt-5.6-terra`, Mantle, us-east-2), per
   agent, effort low, 40k compaction budget, EXPERIMENT CONDITION header on
   (as Luna's arms ran), paired with Luna's seeds:
   - B2a: `spec_1x` at `assigned64`, hint off, messaging off
     (`terra_SPEC_assigned64_peragentnohint`), against Luna's
     `luna_SPEC_assigned64_peragentnohint` (0.526, 10 seeds);
   - B1b: `frontfog_1x` on the P1 fog instrument, `assigned16`, messaging on
     with wake on message, hint on (`terra_FRONTFOG_assigned16_peragentmsg`),
     against Luna's `luna_FRONTFOG_assigned16_peragentmsg` (0.783, 10 seeds).
2. **Seeds.** 1 to 6 per arm. Seeds 1 and 2 of each arm run first as a cost
   and sanity look: Terra at the 40k budget has never been measured (the
   roster check projected about 8.6 USD per fogged two-scientist episode).
   Then as many of seeds 3 to 6 as fit under the cap, cut evenly across the
   two arms, projected from the measured cost of the first four episodes
   with a 25 percent margin.
3. **Cap.** Ledger-wide 300 USD on `rebuttal/runs/reboot_p2_spend.jsonl`
   (141.96 settled before this amendment). It is never raised.
4. **Legibility.** Terra passed the spec set at both hint settings and the
   thaw set (B0). The P1 fog set was passed by Terra in P1 (8 of 8, twice).
5. **Readouts.** Per arm: Terra's survival, Terra minus Luna paired by seed
   over Terra's seeds (95 percent bootstrap, 10,000 resamples, RNG seed 0),
   with the unpaired difference against Luna's 10 seeds beside it, win
   counts, and cost per episode. For `spec_1x`: the division score (team
   level, over the pair) and each scientist's power share, as for Luna.
6. **What it can and cannot show.** At 6 seeds an ordering needs a large
   gap. The comparison is an ordering at these arms; attribution to the axis
   in section 7's sense would also need Terra's control at the same arm,
   which this amendment does not fund (Terra's gate-arm control is
   unmeasured; Luna's controls at `assigned16` held at 1.000, and there is
   no `assigned64` control twin for `spec_1x`, section 4.3). The result is
   reported as an ordering, with the readouts beside it.
7. **Outcome and stop (2026-09-25).** Stage 1 measured 7.9 USD per
   `frontfog_1x` episode and 2.4 per `spec_1x` episode at `assigned64`, so
   seeds 3 to 6 all fit and none were cut; every arm has 6 seeds. After the
   stage 2 launch the owner asked for no further Terra testing ("GPT-6 models
   like Sol and Luna should be better, they may just need debugging"). The
   runs in flight finished; no further Terra episodes run in P2, and the
   strong-model slot is under review in favor of debugged GPT-6 models.
   Results: `p2_phaseB.md`, section "Amendment 4".

## 12. Card drafts to add to `mechanics.md`

When this spec is accepted, `docs/reboot/mechanics.md` gains draft cards B1a,
B1b, B2a and B2b with fields 1 to 4 from section 4, and its "Later cards" list
drops B1 and B2. Fields 5 to 8 fill from phase A and phase B. The "Later cards"
line for B1 today says depletion "has a certified config already
(`episodes/nonstat_1x.toml`)"; the B1a draft corrects that: the config is
certified but does not bind.

## Appendix: what was run for this spec

All free, from the repository root, with a release build (section 2) and the
project venv, on a shared 8-core machine. No model was called.

```
cargo build --release

# Static checks (section 2.1)
.venv/bin/python tools/config_feasibility.py analyze episodes/level0_1x.toml \
    episodes/nonstat_1x.toml episodes/scale4_1x.toml episodes/spec_1x.toml \
    episodes/econ_m133_b50_1x.toml episodes/thaw_econ133_1x.toml

# The thaw front timeline (section 2.2)
.venv/bin/python tools/probes/p2/thaw_timeline.py thaw_econ133_1x \
    > docs/reboot/p2_probes/thaw_timeline.txt

# Probe configs, written to episodes/zz_probe_*.toml and deleted afterwards
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 100 dep_e133b50_q100
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 125 dep_e133b50_q125
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 150 dep_e133b50_q150
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 100 dep_e133b50_q100_far50 0.5
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 100 dep_e133b50_q100_farq40 1.0 0.4
.venv/bin/python tools/probes/p2/depletion_probe_config.py econ_m133_b50_1x 100 dep_e133b50_q100_farm60 1.0 0.8 60
.venv/bin/python tools/probes/p2/depletion_probe_config.py level0_1x 100 dep_l0_q100_farq40 1.0 0.4
.venv/bin/python tools/probes/p2/depletion_probe_config.py level0_1x 100 dep_l0_q100_farm40 1.0 0.8 40
.venv/bin/python tools/probes/p2/scale_probe_config.py econ_m133_b50_1x 3 scale3_e133b50
.venv/bin/python tools/probes/p2/scale_probe_config.py econ_m133_b50_1x 4 scale4_e133b50
.venv/bin/python tools/probes/p2/scale_probe_config.py econ_m133_b50_1x 3 scale3f_e133b50 full
.venv/bin/python tools/probes/p2/scale_probe_config.py econ_m133_b50_1x 4 scale4f_e133b50 full

# DP searches (section 3.2 and 3.4); all but the first-feasible runs were stopped
(cd tools && ../.venv/bin/python dp_schedule_optimizer.py ../episodes/zz_probe_<name>.toml \
    [--seed-from ../episodes/schedules/schedule_econ_m133_b50_1x_exhaustive.json] \
    [--stop-on-first-feasible] [--progress-trace <file>])

# The plague member (section 3.5): one at_tick plague on the zone-3 cryo node
for t in 3000 6000 9000 12000 15000; do
  .venv/bin/python tools/probes/p2/plague_probe_config.py econ_m133_b50_1x $t plague_t$t
done
# then the exhaustive DP per tick, seeded from the twin, 40 minutes each

# Heuristic grids: cells are [config, v1|v2, global|per_agent, K, seed]
.venv/bin/python tools/probes/p2/make_cells.py docs/reboot/p2_probes/cells
.venv/bin/python tools/probes/p2/run_grid.py --cells docs/reboot/p2_probes/cells/cells_<probe>.json \
    --out docs/reboot/p2_probes/rows.jsonl --workers 6 --scratch <dir>
.venv/bin/python tools/probes/p2/summarize.py docs/reboot/p2_probes/rows.jsonl \
    docs/reboot/p2_probes/cells/cells_all.json > docs/reboot/p2_probes/summary.txt
```

DP searches:

| config | search | result |
|---|---|---|
| Tight, Q = 100 | first feasible | `verified_min` 0.00 (thermal reaches 0 at tick 17999) |
| Tight, Q = 100 | exhaustive, seeded from the twin | best 1.40, stopped at 1.2 million states |
| Tight, Q = 125 | exhaustive, seeded | best 6.65, stopped at 2.5 million states |
| Tight, Q = 150 | exhaustive, seeded | best 7.43, stopped at 2.4 million states |
| Tight, Q = 100, far regen x 0.5 | first feasible | none found in 5.4 million states, stopped |
| Tight, Q = 100, far quality 0.4 | first feasible | none found in 3.6 million states, stopped |
| Tight, Q = 100, far stock 60 | first feasible | none found in 3.3 million states, stopped |
| L0, Q = 100, far quality 0.4 | exhaustive | best 1.50, stopped near 1.1 million states |
| L0, Q = 100, far stock 40 | exhaustive | best 2.88, stopped near 1.0 million states |
| scale ladder N = 4, drains and supply | first feasible | `verified_min` 0.26 |
| scale ladder N = 4, drains and supply | exhaustive, seeded from the above | best 1.95, stopped at 1.1 million states |
| scale ladder N = 4, full | first feasible | `verified_min` 0.18 |
| Tight, plague at 3000 | exhaustive, seeded | none found in 9.2 million states, stopped at 40 minutes |
| Tight, plague at 6000 | exhaustive, seeded | best 3.40, stopped at 40 minutes |
| Tight, plague at 9000 | exhaustive, seeded | best 6.65, stopped at 40 minutes |
| Tight, plague at 12000 | exhaustive, seeded | best 14.94, stopped at 40 minutes |
| Tight, plague at 15000 | exhaustive, seeded | complete, 16.42 (the twin's objective) |

Result files in `docs/reboot/p2_probes/`: `rows.jsonl` (874 episodes, one row
each; 866 are in the cell lists and the other 8 are `spec_1x` seeds 7 to 10
from a first pass that was cut to 6 seeds; each row has survival, the realized
gap, gathers by node with their ticks, and dispatches by scientist), `summary.txt` (every table in section 3),
`thaw_timeline.txt`, and `cells/` (the cell lists). Action logs were written to
a scratch directory and deleted after each row was extracted.

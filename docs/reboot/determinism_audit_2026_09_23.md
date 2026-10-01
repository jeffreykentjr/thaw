# Determinism audit, 2026-09-23

This note corrects `docs/experiments/determinism_from_source_2026_09_13.md`,
records what this branch changed about random draws and system order, and gives
the witness results for the move from Bevy 0.18 to 0.19.1.

Line numbers in the tables below are at commit `70833f3b`, the source the older
note read. They move after this branch, so each row also names the function.

## Where the 2026-09-13 note was wrong

The older note listed the draw sites, concluded that "no episode in this paper
reaches a draw site", and so that every episode is a deterministic function of
the command stream. The conclusion about world state holds. The route to it had
four errors.

1. **Observation noise draws in every condition.** `export_observations`
   (`systems/output.rs:502, 553`) was filed under contamination. It is not
   gated by corruption state. It adds noise to the estimated quantity and
   quality of every resource node an agent can see at a nonzero distance, so it
   draws on almost every observation of every episode. The noise reaches only
   the observation, never the world, which is why the world-state conclusion
   survives. It does mean the old single generator advanced every tick in
   every condition.
2. **Two fauna draws were missing.** `tick_fauna` also drew at
   `simulation.rs:4319` (the stalker spawn roll) and `simulation.rs:4360` (the
   leviathan spawn roll).
3. **One disaster draw was missing.** `tick_disasters` drew at
   `simulation.rs:5544` for every disaster with a `Random` trigger, every tick.
4. **Two draws came before the comparison that made them matter.** The
   leviathan roll at `:4360` drew in any zone whose biosphere activity was above
   `leviathan_biosphere_threshold` and that had no leviathan, whatever the spawn
   chance. The paper conditions set the chance to 0.0 and the threshold to
   0.99, so they are protected only if no zone crosses 0.99. The `Random`
   trigger at `:5544` drew even at a probability of 0. The older note read
   "chance = 0.0" as "fauna draws nothing", which the code did not guarantee.
   This audit did not measure whether any paper-condition zone crosses 0.99.
   Under the single generator, a draw there would have shifted the observation
   noise that followed it in the tick and nothing in the world, since no world
   draw is active in those conditions.

The older note also did not say in what order the draw sites ran. It mattered
with one shared generator, and nothing in the schedule fixed it (next section).

## Draw sites, corrected

| site at `70833f3b` | function | mechanic | stream now |
|---|---|---|---|
| `input.rs:294`, and `simulation.rs:5239` via `compute_biosphere_intent` | `consume_actions` / `apply_corruption_blending` | corruption, corrupted agents only | `corruption` |
| `simulation.rs:4269, 4273, 4274` | `tick_fauna`, grazer spawn | fauna | `fauna` |
| `simulation.rs:4319, 4321, 4322` | `tick_fauna`, stalker spawn | fauna | `fauna` |
| `simulation.rs:4360` | `tick_fauna`, leviathan spawn roll | fauna, drew before the chance was checked | `fauna`, fixed |
| `simulation.rs:4436` | `tick_fauna`, grazer wander | fauna | `fauna` |
| `simulation.rs:5544` | `tick_disasters`, `Random` trigger | disasters, drew at probability 0 | `disasters`, fixed |
| `simulation.rs:5728, 5731, 5732` | `tick_disasters`, `PredatorSurge` | disasters | `disasters` |
| `communication.rs:210` to `:290` | `inject_corrupt_messages` | corruption, corrupted agents only | `corruption` |
| `simulation.rs:6884` | `collect_staleness_samples` | telemetry, after 10,000 samples | `telemetry` |
| `output.rs:502, 553` | `export_observations` | observation noise, every observation | `perception` |

## What changed on this branch

### Witness

`tools/engine/witness.py` replays the exhaustive schedule of each condition
that has one (16 today) with `dp_replay` at K=1, jitter 0 and seed 1 under the
gate policy. It hashes each metrics log with
`behavior_scripted_ref.metrics_hash_nowall`. The hash covers world state: base
health, thaw, fauna count, the count of accessible nodes and traversable routes,
deliveries, disasters, and each agent's action, position, energy, exposure and
corruption state. It does not cover observations, node quantities, inventories,
subsystem buffers, or the final score, and the replayed schedule never reads an
observation. Two configs that differ only in something the record does not
carry can hash the same, as `econ_m120_1x` and `econ_m120_b50_1x` do below.

Replays are not identical under CPU load, and the cause is in the harness, not
the sim. `dp_replay` sends an action on the PUSH socket and then asks for a
tick on the control socket. The two travel on separate connections, and
`consume_actions` drains the PULL socket without blocking at the start of the
tick. An action still in flight when the tick starts lands one tick late. With
8 replays running at once on an 8-core machine, this shifted one agent's
first action in 1 of 16 conditions on one run and 2 of 16 on the next
(`econ_m133_b50_1x`, `econ_m160_s130_b50_1x`). At 4 at once, no run
disagreed. So the witness records a condition only when two replays agree, and
on a check it re-runs a differing condition by itself before calling it a
failure. A change to world state reproduces on every replay and still fails.
The race is also present in the campaign runners, which run the same command,
and it deserves its own fix: the sim could hold a tick until it has received
the actions the control request says were sent.

### System order

Bevy's ambiguity check found 55 pairs of FixedUpdate systems with conflicting
data access and no ordering edge. Among them were the draw sites: `tick_fauna`
and `tick_disasters`, `tick_disasters` and `inject_corrupt_messages`, and
`collect_staleness_samples` with both `inject_corrupt_messages` and
`export_observations`. The single-threaded executor ran them in the order the
topological sort's tie-break produced.

Adding `.after` edges for only the draw sites changed that tie-break for
unrelated systems. For example, `apply_repair` moved ahead of `apply_build`.
So `add_sim_systems` in `thaw-sim/src/main.rs` now lists the whole pipeline in
the order the 0.18 executor ran it, read from the built schedule, with its four
command sync points as explicit `ApplyDeferred` entries. Tests in the same file
check that the built schedule equals that order, that it satisfies every
`.after` edge the pipeline used to declare, that the draw order holds, and that
no ambiguous pair is left. The draws run in this order: `consume_actions`,
`tick_fauna`, `tick_disasters`, `inject_corrupt_messages`,
`collect_staleness_samples`, `export_observations`.

### Named streams

`SimRng` is now `SimRngs`, one ChaCha8 generator per stream: `fauna`,
`corruption`, `disasters`, `perception`, `telemetry`. Each stream uses the key
that `ChaCha8Rng::seed_from_u64` derives from the episode seed, the same key as
the old generator. Each then selects its own ChaCha stream by
`set_stream(id)`, where `id` is the 64-bit FNV-1a hash of the stream name
(offset basis `0xcbf29ce484222325`, prime `0x100000001b3`). ChaCha streams
under one key do not overlap, and no id is 0, the stream the old generator
used.

The two draws that came before their comparison now check first. A leviathan
chance of 0 draws nothing, and a `Random` trigger with probability 0 draws
nothing.

Tests: turning fauna on leaves the corruption stream's draws and the injected
messages unchanged. The real schedule, run unattended for up to 6000 ticks on
each of the 16 witness conditions, advances only `perception`, plus
`telemetry` once staleness sampling passes 10,000 samples.

Observation noise values change by design, because perception no longer shares
a sequence with anything else. On the 16 witness conditions the world-state hash
is unchanged under the fixed schedules. Three limits follow from what the
witness measures:

- A controller that reads observations can take a different path on the new
  binary, because the noise on `estimated_quantity` and `estimated_quality` now
  comes from a different sequence. `llm_agent.py` and `heuristic_agent.py` both
  read those fields. Episodes from the paper campaign will not reproduce bit for
  bit on this branch, even with the same commands in the same order.
- Every witness condition has fauna, corruption and disasters switched off. A
  config that turns any of them on now draws from that mechanic's own stream, so
  its world draws differ from the old binary's, by design.
- The witness hash covers only the fields listed above, so a change confined to
  node quantities, inventories or buffers that never feeds back into them would
  not be caught.

### Bevy 0.19.1

`bevy_app`, `bevy_ecs`, `bevy_time` and `bevy_log` are at 0.19.1, and
`bevy_state`, which nothing used, is dropped. The only source change was
`ZmqSockets` deriving `Resource`, since resources are components in 0.19. The
schedule builds to the same order with no ambiguous pairs.

Cost: the unattended 16-condition test takes 2.07 s in release on 0.19.1
against 1.93 s on 0.18, and 25.8 s against 20.6 s in debug. The witness wall
times did not change, because the replays are bound by the harness.

## Witness results

| record | binary | source |
|---|---|---|
| `docs/reboot/witness/baseline_bevy018.json` | release, sha256 `6129bbca...` | `70833f3b`, before any Rust change |
| `docs/reboot/witness/bevy019.json` | release, sha256 `ceb0449d...` | this branch after the Bevy 0.19.1 move |

The full hashes, commits and per-condition results are in the two files. Each
was recorded from two parallel replays per condition, and both replays agreed
on every condition.

Every check against `baseline_bevy018.json` matched all 16 conditions on the
first replay, with no re-runs:

- the 0.18 source built in the debug profile, the profile CI uses;
- the written-down schedule order;
- named streams and the two draw fixes;
- Bevy 0.19.1.

`bevy019.json` has the same outcome, survival tick, record count and world-state
hash as the baseline for every condition. Every condition is a win. Survival is
3500 ticks on `latshort_1x` and `latstress_1x` and 18000 on the other 14.
`econ_m120_1x` and `econ_m120_b50_1x` have the same hash. Their configs differ
only in `buffer_max`, and on this schedule the cap never changes anything the
metrics record carries.

A full check of all 16 conditions takes 272 to 312 s at 4 workers on an 8-core
Apple M3; the 18000-tick conditions take 56 to 75 s each and the
3500-tick ones about 15 s. A record replays everything twice, about 10
minutes. The debug binary takes about 455 s for a full check. CI checks only
`latstress_1x` and `latshort_1x`, about 25 s each in debug.

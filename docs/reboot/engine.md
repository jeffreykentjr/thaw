# Engine: Bevy, determinism, snapshots, transports

The simulator is a headless Bevy app built from sub-crates (`bevy_app`, `bevy_ecs`,
`bevy_time`, `bevy_log`), now at 0.19.1, with ZMQ transport and one ChaCha8 stream
per random mechanic. This spec lists the engine work the reboot needs, in the order it
should land. Each item is its own PR, and none of them touches `paper/` or the
paper's pinned binary.

## 1. Bevy 0.19, then 0.20

Done for 0.19.1 on 2026-09-23. The sim moved from 0.18 to 0.19.1 and dropped the
unused `bevy_state`. The only source change was deriving `Resource` on
`ZmqSockets`.

- **Witness.** `tools/engine/witness.py` replays every exhaustive schedule under
  `episodes/schedules/` with the planned-schedule controller and hashes the metrics
  trace with the wall-clock fields removed.
- **Baseline.** Recorded on the untouched 0.18 binary before any Rust change:
  `docs/reboot/witness/baseline_bevy018.json`, 16 conditions.
- **Result.** The 0.19.1 binary's record (`docs/reboot/witness/bevy019.json`) is
  identical to the baseline on all 16. Debug and release builds give the same
  hashes.
- **CI.** It checks two conditions on every run.
- **Wider witness.** The metrics hash misses node quantities, inventories,
  subsystem buffers, structures, fauna positions and the final score:
  `econ_m120_1x` and `econ_m120_b50_1x` hash the same. Each record now also
  carries a hash of the final EpisodeScore without its staleness and latency
  fields, and canonical hashes of world snapshots at `max_ticks / 2` and
  `max_ticks - 1`. The reference with every field is
  `docs/reboot/witness/bevy019_full.json`; the metrics hash and its check
  against `baseline_bevy018.json` are unchanged, and CI checks the two short
  conditions against both files.
- **Performance.** The 0.19.1 build is about 7 percent slower in release.
- **System order.** The CLI and local game use the same FixedUpdate order
  in `add_sim_systems` (`thaw-sim/src/engine.rs`). The tests in
  `thaw-sim/src/main.rs` check it against the 0.18 order and the declared
  dependencies. Bevy reported 55 unordered pairs with conflicting access,
  so pinning only the RNG systems would have reordered others.
- **Replay races (issue #292, fixed).** Under heavy parallel load a replay's
  first dispatches could land one tick late. Two races did it. (1) The action
  and the tick request travel on different sockets, so an action still in
  flight missed the tick; `advance_ticks` now carries `actions_sent`, and the
  sim reads that many actions off the action socket before it runs the tick
  (the Python bridge sends it on every advance). (2) The one diagnosed
  mismatch was a startup race: `ThawEnvironment.setup()` runs the first tick
  and waited only for any observation, so dp_replay could see an incomplete
  snapshot, advance a second tick before its first dispatch, and dispatch the
  second agent a tick late. `setup()` now waits for every agent's first
  observation and dp_replay waits before it considers advancing. With both
  fixes ten checks passed with `--retries 0`, often with builds and test
  suites running beside them: `bevy019_full.json` seven times (four at 8
  workers, three at 16) and `baseline_bevy018.json` three times. So the
  witness no longer retries by default; `--retries`
  remains for older binaries and logs every retry as a warning.
- **Next.** Integrate the separately reviewed 0.20 port below after the viewer.

### Bevy 0.20 simulator compatibility

The headless workspace uses exactly Bevy 0.20.0 for its four direct crates
and the ECS debug feature used by schedule tests. The access validator
converts `SystemAccess` to a filtered access set and uses the component IDs
returned alongside component metadata. Snapshot coverage tests use the new
component and resource iterator tuples. The FixedUpdate chain, deferred
application, manual stepping, snapshot archetype and table order, named RNG
streams, and wire protocol remain unchanged.

The release binary passes all 70 members of all nine existing references
with zero retries. No reference, action schedule, check field, or tolerance
was changed. Strict workspace lint checks and all 547 Rust tests pass,
including the order and snapshot controls. Smoke and full protocol validation
pass. The current-main closeout repeats these checks and the complete 196-file
CI Python selection reports 4,218 passes and
15 explicit skips; the heartbeat-sensitive seat file uses the matching debug
binary. The original failed release seat run remains a failure, with its timing
limits documented in the independent review. That fresh review replayed every
reference and approved the original source after green CI. The current-main
carry retains the compatibility changes and passes the current test selection.
It still
requires current-source review and green CI, and lands after the viewer.

Exact commands, failed attempts, build identities and closed process records
remain in `thaw-restart-evidence/bevy020-sim-compatibility/results.json` and
`thaw-restart-evidence/fresh-bevy020-simulator-review/REVIEW.md` beside the
checkout. The current-main commands, actual binary hashes and all nine full
witness results are in `thaw-restart-evidence/milestone-closeout-sim01/README.md`.
Both bounded closeout services and their saved task identities are closed;
the separate simulator target remains for the integration review. These
historical builds retain their actual producer identities;
source equivalence does not relabel a new build. The resolved native workspace
dependencies declare Rust 1.95 as their highest compiler requirement;
validation used Rust 1.99, rather than a separate minimum-version build.

### 1.1 The witness references (2026-09-25)

All ten committed references are checked on a simulator compatibility
change: 71 reference memberships across 39 distinct conditions. They include
the historical `bevy019.json` record and the five four-scientist members in
`e5_four_scientist.json`. Each was recorded with the
release binary except for the short fauna fixture, recorded on debug; the
mechanic phases added theirs without re-recording any earlier one.

| reference | conditions | what it pins | source |
|---|---|---|---|
| `baseline_bevy018.json` | the 16 exhaustive schedules | metrics hash on the untouched Bevy 0.18 binary | section 1 |
| `bevy019_full.json` | the same 16 | adds the final-score hash and mid and final world-snapshot hashes | section 1 |
| `bevy019.json` | the same 16 | the historical Bevy 0.19.1 record that matched the 0.18 baseline | section 1 |
| `e5_four_scientist.json` | `corrm4quiet_1x`, `corrm4quietnull_1x`, `foglev4_1x`, `fogm4_1x`, `levm4_1x` | the four-scientist fauna and corruption members, using the schedules named in the record | the committed reference |
| `fog_p1.json` | `fog_open_1x`, `fog_r140_1x`, `fog_r100_1x`, `fog_r60_1x` | the P1 fog members | `p1_phaseA.md` |
| `p2_axes.json` | `deplete_1x`, `scalem3_1x`, `scalem4_1x`, `frontfog_1x` | the P2 members | `p2_wp1/README.md` |
| `p3_fauna.json` | `levm3_1x`, `stkm2_1x`, `foglev_1x`, `fogm3_1x` | the P3 fauna members, each replaying its fauna-free twin's schedule (`witness.py --replay-schedule-of`; the twins are read from the record) | `p3_calibration.md` section 7 |
| `fauna_short.json` | `stkm2_witness_1x_dev` | 657 ticks of the stalker condition and the first historical schedule round, with fauna in both snapshots | the committed reference |
| `p4_corruption.json` | `corrm3_1x`, `corrm3null_1x`, `corrm3quiet_1x`, `corrm3quietnull_1x` | the P4 corruption members and their dry-run matched controls | `p4_design.md` section 13; recorded in P4 WP2 (`0fab1b1f`) |
| `pings.json` | `ping_latshort_1x` | the ping path (protocol 0.11.0): latshort_1x's schedule plus seven scripted pings, two refused, with `ping_cost = 2`; the metrics, score and snapshot hashes | `../play/pings.md` |

`bevy019.json` is the 0.19.1 record that matched the 0.18 baseline on all 16
conditions (section 1); it is kept as that record. P4 plans
`p4_corruption.json` for its corruption members (`p4_design.md` section 13).
Update 2026-09-28: it was recorded on 2026-09-25 and is in the table above.

- **Checks.** CI runs the two short conditions against `baseline_bevy018.json`
  and `bevy019_full.json`, `stkm2_witness_1x_dev` against `fauna_short.json`, and
  `ping_latshort_1x` against `pings.json`. A sim
  change is accepted when all ten pass on
  every condition with the release binary (`p3_calibration.md` section 7;
  the P4 WP1 acceptance, `p4_design.md` section 11). The commands are in
  `CONTRIBUTING.md`; every reference takes the same `witness.py --check` form with
  its file. Omit `--conditions` to replay every member of that reference.
- **The owner's rule** (`STATUS.md`, 2026-09-24; `p3_design.md` decision 14):
  a new reference that only adds conditions may be recorded without asking.
  Re-recording an existing reference still needs the owner. The P4 decay fix
  is applied only where `corruption.base_rate > 0` for that reason, since
  applying it everywhere would move exposure in the metrics hash of legacy
  configs (`p4_design.md` section 13).
- **Fauna-off and corruption-off worlds keep their bytes.** New config fields
  serialize away at their defaults, new snapshot state is skipped when empty,
  and fauna readouts come from a separate log (`--fauna-log`), never from new
  `TickMetrics` fields (`p3_design.md` section 13, decision 10). P4 follows the
  same rules with `--corruption-log` (`p4_design.md` sections 5.6 and 13).

## 2. Named random substreams

Done on 2026-09-23. `SimRngs` holds one `ChaCha8Rng` per stream: `fauna`,
`corruption`, `disasters`, `perception` and `telemetry`. Each is seeded from the
episode seed and a fixed hash of the stream name, and every draw site uses its
stream.

- **Off means no draw.** The leviathan roll and the `Random` disaster trigger no
  longer draw when their chance is zero.
- **What the certified conditions draw.** Only perception noise, plus telemetry
  after 10,000 staleness samples. The world-state witness is therefore unchanged,
  and observation-noise values changed by design.
- **Record.** The corrected draw-site table and what changed are in
  `docs/reboot/determinism_audit_2026_09_23.md`.
- **Update 2026-09-28: a sixth stream.** `message_noise` draws the opt-in
  loss of otherwise deliverable messages (`agents.bandwidth.drop_chance`,
  merged at `7fdddb05`). It draws only when the loss chance is above zero and
  a message has a recipient in range, so configs without loss keep their
  draws. Snapshots carry the stream; a snapshot saved before it existed
  restores with a fresh `message_noise` stream.

The automatic stream check exercises every witness condition for 64 ticks and
tests the telemetry reservoir boundary directly. The original 6,000-tick
sweep remains available locally:

```
cargo test -p thaw-sim --bin thaw-sim switched_off_mechanics_full_horizon -- --ignored
```

The committed replay witnesses remain separate checks.

### 2.1 The fauna and corruption streams (P3 and P4)

- **`fauna`** (P3, built). The direct trigger adds one draw site:
  `[fauna.schedule_draw]` draws its arrival ticks once at startup, before
  tick 1, from the `fauna` stream, without rejection, so it takes exactly
  `count` draws on every seed (and one zone draw per arrival when it lists
  several zones). Scheduled positions, leviathans, stalkers and strikes draw
  nothing; grazer wandering and natural spawns still draw, and every P3
  member has both off. No schedule means no draw. The realized schedule is
  saved in the snapshot, and a restore does not redraw.
  `thaw-sim --config <name> --seed <n> --print-fauna-schedule` prints it
  without running an episode (`p3_design.md` sections 5 and 13,
  `p3_wp1_notes.md`). A test asserts that a member's other streams equal its
  twin's draw for draw under a fixed script.
- **`corruption`** (P4, designed; WP1 in progress). `[corruption.schedule_draw]`
  makes exactly two draw calls at startup, the victim and then the onset
  tick; the mimic stage adds one draw per command the victim receives, and
  A3b's false messages draw too. `dry_run = true` (the null twin) draws the
  same two and nothing more. The scheduled program keeps its own state and
  leaves `CorruptionState` at `Clean`, so the legacy exposure systems draw
  nothing on a member. No schedule means no draw.
  `--print-corruption-schedule` prints the schedule
  (`p4_design.md` sections 4, 6.1 and 13).
- The schedules are world truth: they go into the spectator header and the
  print options, never into an observation, a seat message or a prompt.

## 3. Snapshot and restore

Done on 2026-09-23. A restore into a fresh sim process continues the episode
exactly, so an episode can resume after an infrastructure failure.

Uses:

- resuming long episodes after an infrastructure failure
- counterfactual rollouts from a real state, such as what the exhaustive schedule
  or the oracle would do from here
- the forked-state probe for card A3a, reframed to decision stability under
  the same evidence (`p4_design.md` section 10, owner decision 11)

### What was built

- **Serialization.** Every component, spawn bundle and world-state resource
  derives serde `Serialize` and `Deserialize`. The plan said `Reflect`; plain
  serde was enough and adds no dependency. `SimRngs` saves each stream's ChaCha
  key, stream id and word position.
- **`thaw-sim/src/snapshot.rs`.** `save_world(&mut World)` returns a
  `WorldSnapshot`, and `load_world(&mut World, &WorldSnapshot)` replaces the
  world with one. A snapshot holds:
  - a format version and the protocol version;
  - a fingerprint of the episode config, and the seed and tick;
  - the world-state resources;
  - the entities, grouped by shape (zones, routes, agents, agents with an action
    in progress, resource nodes, the outpost with or without its extraction
    depot, fauna, leviathans, structures, field stations).
- **What is not saved.** Resources rebuilt from the config (`EpisodeConfigRes`,
  `GameParamsRes`) or rebuilt every tick before use (`RouteSnapshotCache`) are
  left out. So are the ones that belong to the process: sockets, agent registry,
  metrics log, Bevy time and `ManualStepController`.
- **Order.** Query order matters because some systems break ties, or draw random
  numbers, in the order a query visits entities. Bevy visits tables in the order
  they were created, and rows in table order. So the snapshot keeps each shape's
  entities in row order. It also lists the world's archetypes in creation order,
  empty ones included, since an agent moves to another archetype while it acts.
  `load_world` creates missing archetypes in that order before it respawns
  anything. A query also visits tables in the order it matched them, and
  archetypes it first sees together come in hash order; so `load_world`
  initializes the tick systems first, as the saving process did before its
  first tick. Without that a fresh process that restored before its first
  tick visited agents with and without an action in the wrong order.
- **Entity references.** `OngoingAction::target_entity` and `FaunaTarget` are
  saved as entity bits and mapped to the respawned entities. A reference to an
  entity that was already gone maps to a new entity that does not exist either.
- **Refusals.** `save_world` fails on an entity whose component set is not a
  known shape. `load_world` checks everything before it changes the world. It
  refuses a snapshot from another episode config, another format version, or an
  archetype order this process cannot reproduce.
- **Protocol.** `ControlRequest::Snapshot` and `ControlRequest::Restore
  { snapshot }` are appended to the enum, with `SnapshotResponse` and
  `RestoreResponse`. The snapshot is opaque bytes to `thaw-protocol`: a msgpack
  bin, or base64 on the JSON control socket. The sim answers only in manual-step
  mode, and only between ticks: a request while requested ticks are still
  pending gets an error. An exclusive Update system answers them right after the
  control handler. The FixedUpdate order did not change.
- **Metrics log.** After a restore to tick T, the sim's next tick is T + 1 and its
  metrics log appends from there. A fresh process's log therefore starts at
  T + 1. A process restored to an earlier tick keeps the records it already wrote,
  so its log has the ticks after T twice. Take the last run of records.
- **Python.** `ZmqBridge` gains `request_snapshot` and `request_restore`.
  `tools/engine/snapshot.py` reads a snapshot's header and resumes an episode
  from a snapshot. `dp_replay_agent.py --snapshot-at-tick N --snapshot-out PATH`
  saves the world at the first tick at or past N, before that tick's dispatch.
  Its `--action-log` records now carry the wire payload and dispatch tick.
  `snapshot.py resume` restores a snapshot into a fresh sim process and plays the
  logged dispatches from the snapshot tick on.

### Tests and results

- **Rust, in process** (`thaw-sim/src/snapshot_tests.rs`, 9 tests, about 9 s in
  debug). They build the binary's app and send scripted actions over the real
  action socket. They snapshot latstress_1x at tick 28, during a gather, and at
  tick 86, during a process. They also snapshot a variant of latstress_1x with
  fauna, leviathans and corruption switched on and the outer zones thawed. At
  its snapshot, tick 100, the fauna, corruption and perception streams have all
  drawn and fauna are chasing an agent. Each run continues 200 to 260 ticks in
  the original world, in a fresh world restored from the snapshot, and in the
  original world restored in place.
  The three continuations are equal on every tick in:
  - the whole world state, compared as the snapshot's canonical bytes, random
    streams included;
  - the observation messages;
  - the metrics records.

  Other tests check:
  - saving, loading and saving again gives the same snapshot;
  - each restored entity carries the same component set as before;
  - entity references follow their entities;
  - every sim component is in a shape and every sim resource is classified, so a
    new one fails until it is placed;
  - the refusals: an unknown shape, another config, another format version and
    an archetype order the process cannot reproduce;
  - the control-socket path end to end.
- **Real binary, fresh process** (`tools/engine/test_snapshot_replay.py`).
  dp_replay replays the exhaustive schedule at K=1 with the witness command and
  snapshots mid-episode. A fresh sim process restores the snapshot and receives
  the logged dispatches from the snapshot tick on. Results in release, first
  attempt:

  | condition | snapshot tick | snapshot size | records compared | hashes |
  |---|---|---|---|---|
  | latstress_1x | 1500 | 30.0 KB | 2000 | equal |
  | econ_m133_b50_1x | 9000 | 102.4 KB | 9000 | equal |

  Both snapshotted runs still match `baseline_bevy018.json` over the whole
  episode. So taking a snapshot does not disturb the run. The debug binary gives
  the same hashes.
- **Timing.** A snapshot and a restore each take 2 to 8 ms round trip on the JSON
  control socket, at 21 to 52 KB. The resume run of latstress_1x from tick 1500
  takes 3.8 s, including 1.3 s to start the sim and restore. The full dp_replay
  run takes 17 s. For econ_m133_b50_1x from tick 9000 the figures are 10.6 s
  against 80 s.
- **Size.** Size grows with the tick. `ThroughputTracker::throughput_history`
  keeps one float per tick. The staleness reservoir keeps up to 10,000 floats.
  Together they account for most of the 102 KB at tick 9000.
- **Witness.** The derives and the control path change no behavior. The release
  binary matched `baseline_bevy018.json` on all 16 conditions on the first
  replay, in 301 s at 4 workers.
- **CI.** CI runs `test_snapshot_replay.py`. Its latstress_1x case takes about
  22 s on the debug binary. The 18000-tick case runs only with
  `THAW_SLOW_TESTS=1`, so it is local only.

### Limits

- **Same binary.** A snapshot is for the binary that wrote it. A change to a
  component, a resource or a shape changes the layout. Bump
  `snapshot::FORMAT_VERSION` when that happens; the sim refuses other versions.
  The config fingerprint hashes the resolved config's debug text, so it can also
  change with the Rust version.
- **Fresh process, or a same-process rewind.** The restore is exact in a fresh
  process, and in a process rewound to an earlier tick of its own episode; the
  tests check both. A process whose archetypes cannot be put in the snapshot's
  order is refused.
- **The sim, not the controller.** The resume replays the logged commands.
  Resuming a live controller after a failure also needs the controller's own
  state (a dp_replay queue, an LLM conversation), which this work does not save.
- **The dispatch race.** Under heavy CPU load, an action could land one tick
  late in either run (section 1, fixed by issue #292). The Python test still
  retries once on a mismatch, so only a difference that repeats fails. Neither
  run here needed the retry.
- **Pending ticks and in-flight actions.** A snapshot holds the world only. It
  does not hold actions still in the sim's socket queue, so take it after the
  last requested tick's observations have arrived and before the next dispatch.
  The dp_replay option does this.
- **No `Reflect`, no BRP.** The shapes are typed Rust. BRP (section 6) will need
  `Reflect` derives of its own.

## 4. Spectator frame

`GlobalState` (`thaw-protocol/src/wire.rs:521`) carries tick, sim time, base
integrity, thaw progress, agent count, active disasters and fauna count. A client
cannot draw a map from it.

Add `SpectatorFrame` to `thaw-protocol`. It is a wire type and follows the boundary
rule: no Bevy types, converted at the serialization boundary. It carries:

- tick, sim time
- per agent:
  - id, name, position, current zone, route progress
  - current action and its progress
  - inventory, energy, corruption phase
  - last message sent
- per zone: terrain, flooded, thaw level
- per route: traversable
- per node: quantity, max, being gathered by
- per subsystem: buffer, max, drain rate
- fauna: id, kind, position
- events since the last frame

Status: implemented as `SpectatorMessage` in `thaw-protocol` 0.6.0. It is
published on its own PUB socket (`--zmq-spectate`, `--spectate-every`), not the
state socket, because state-socket consumers read any message with an `outcome`
key as the terminal score. The stream is self-describing (`header`, `frame`,
`end`), named-field MessagePack or JSON. `tools/viewer/record_spectator.py`
writes it to a `.thawrec` file, `thaw-bridge` relays it over WebSocket, and
`thaw-viewer` reads both. See `thaw-viewer/README.md`.

The header carries a `run_id` (wall clock and process id at sim startup, no
random stream), so a rerun of the same config and seed has a different header
and the bridge drops its cached frame and end. A restore resets the stream's
per-episode state and republishes the header; the next frame carries the
restored tick, which is below the previous one. The bridge drops its cached end
on such a frame, the viewer cuts its timeline back to it, and the episode can
send `end` again.

## 5. Transports

- **ZMQ** stays the benchmark transport. Nothing changes for existing runners.
- **WebSocket**, JSON or MessagePack, in a small bridge process or behind a sim
  feature. It serves the spectator frame to browsers, and optionally an agent's
  observation and action channel for hosted agents and human seats. A bridge process
  keeps the sim unchanged and is the first step.
- **The seat route** (built, `human_seat_design.md` sections 15 and 17).
  `thaw-protocol` 0.9.0 (in the tree, not tagged) has the seat module:
  `SeatServerMessage` and `SeatClientMessage`, JSON tagged by `type`, every
  struct refusing unknown fields. `thaw-bridge --seat-tokens FILE` serves
  `/seat/<id>` with a token checked at the handshake and relays to the
  runner's loopback ROUTER, never to the sim's action socket, so the runner
  stays the only action sender and the #292 guard stays exact. With seats
  configured, `/` and `/spectate` refuse a request with no token.
- **MCP**: see `agents.md` section 7.

## 6. BRP as a development feature

- A `dev` cargo feature adds `bevy_remote` and registers reflected types. Coding
  agents can then use `bevy_brp_mcp` to list entities, watch components and mutate
  state in a running episode while a mechanic is built.
- The feature will be off in every build used for evaluation. The runner will
  refuse a binary built with it, and the manifest will record the feature set. BRP exposes the
  whole world, so it would break fog and corruption, and it does not publish
  parameter schemas.

## 7. The simulation core in the browser

- Move `zmq` and the `net/` module behind a default-on `native-net` feature, so the
  simulation systems, config loading and scoring compile for `wasm32-unknown-unknown`.
- `thaw-viewer` can then embed the simulator and run a full episode in a browser tab
  against local scripted teammates, with no server. That is the practice and tutorial
  mode.
- The random streams and fixed tick counting should make the browser episode
  identical to the native one for the same command stream. A test will replay one
  exhaustive schedule in both and compare hashes.

## 8. Multiplayer, later

For mixed human and model seats across machines, Lightyear gives
server-authoritative replication in the browser over WebTransport, with interest
management that sends each client only what it may see. That enforces fog on the
wire. The work is not needed until P5. Until then the WebSocket bridge with a
per-seat observation filter serves the same purpose for a small number of players.

## 9. Adding a compiled mechanic

A new action, built-in resource type, event effect, scenario goal or other
simulation behavior is ordinary Rust in `thaw-sim`. There is no plug-in
interface or declaration to fill in.

1. Put a self-contained effect in `thaw-sim/src/mechanics/` (the plague,
   recovery pulse and structure damage live there) or next to the system it
   extends in `thaw-sim/src/systems/`.
2. Give it an opt-in episode setting, so configs without the setting keep
   their world state, observations and snapshot fingerprint.
3. Schedule a new system in `add_sim_systems` (`thaw-sim/src/engine.rs`)
   where its inputs are ready, and add it to the order tests in
   `thaw-sim/src/main.rs`.
4. A random mechanic gets its own named stream (section 2).
5. Save any new world state in the snapshot (section 3).
6. Keep every witness reference passing (section 1.1), and add a runnable
   episode to `episodes/README.md`.

# P4 WP1 implementation notes

Choices made while implementing WP1 of `p4_design.md` (WP1a, then WP1b, as
section 11 and review R16 split it) where the spec was silent or needed a
small correction. Each is the smallest sound choice; the coordinator can
overrule any of them. Branch `wip/p4-wp1`, cut from `reboot/manifesto` at
`ea1a2e69`.

## Step 0: the untouched tree

All five witness references passed with the release binary built from
`ea1a2e69`, every condition (`bevy019_full` 16, `baseline_bevy018` 16,
`fog_p1` 4, `p2_axes` 4, `p3_fauna` 4), before any change.

## WP1a: wire, config and trigger

### Byte pins

- `corruption_off_bytes_match_the_build_before_p4`
  (`thaw-sim/src/corruption_wire_tests.rs`) pins, on `ea1a2e69`, the FNV
  hashes of every JSON observation, the same observations re-encoded as
  positional MessagePack, and every spectator message of two worker runs:
  `scalem3_1x` (2400 ticks, 12 deposits) and `fog_r60_1x` (1800 ticks, 7
  deposits). The worker (deposit, else process, else carry goods home,
  else gather, else walk to a field zone, every 20 ticks per scientist)
  lives in the same file and drives every later P4 wire test.
- `committed_episodes_reserialize_byte_for_byte` (P3's config fixture)
  covers the config side: every committed config re-serializes as before.
- The prompt pins are WP4's (`tools/baselines/test_prompt_identity_p3.py`
  and the P1 to P3 pins); WP1 changes no renderer, and they pass unchanged.

### Protocol 0.10.0 (in the tree, not tagged)

- **`Action::Quarantine { target: u32 }`**, appended. Until WP1b it is
  refused (`failed_precondition`, "quarantine is not part of this episode")
  and consumed, on every config.
- **`MessagePayload::Suspect { agent, reason_code }`**, appended, cost 1, no
  text. The spec names `reason_code` but no codes; the choice is a closed
  enum, `spoiled_deposit`, `drain_at_station`, `idle`, `other` (the cues of
  section 6.1's D and P, plus a catch-all). An unknown code is refused.
  `thaw-rules.json`, `docs/api.md` and `tools/test_message_cost_mirror.py`
  (13 kinds) list it.
- **`Observation.station_log`** (list of `StationLogEntry`: `tick`,
  `agent_id`, `item`, `quantity`, `subsystem`, and `buffer_before`,
  `buffer_after`, `buffer_max`, the last three absent under
  `station_log_detail = "deposits"`), **`Observation.quarantined_until`**
  (one entry per scientist, sorted by id: `agent_id` and `until_tick`, null
  when not quarantined; `until_tick` is the first tick it is free again) and
  **`AvailableActions.can_quarantine`** (`targets`, `file_ticks`,
  `duration_ticks`). All three are `Option`s skipped when absent, so they
  are present only on a config with a corruption schedule. "Per scientist"
  (section 5.3) is read as a list with every scientist in it rather than a
  map, so the order is fixed and nothing is keyed by a string.
- **MessagePack (WP7 repair).** A member observation with absent
  `message_receipts` cannot round-trip as a positional array because the
  later P4 fields shift left. The default wire now emits named MessagePack
  maps for scheduled-corruption observations; `thaw-protocol::Observation`
  decodes them. Corruption-off observations keep their pinned positional
  bytes. JSON, seat, snapshot and spectator formats are unchanged. Raw
  MessagePack clients must accept a map for scheduled-corruption observations
  (`docs/api.md`).
- **Spectator.** The header gains `corruption_schedule` (`[{agent, tick}]`)
  and `corruption_dry_run`; a spectator agent gains `corruption_stage`,
  `corruption_progress` and `quarantined_until`. All skipped when absent.
  WP1a fills the header; WP1b fills the agent fields.
- **Seat.** `SeatSelf.corruption_phase`, `biosphere_exposure` and
  `SeatTeamEntry.corruption_phase` stay (review R5). `SeatObservation` gains
  `station_log` and `quarantined_until`, `SeatAvailableActions` gains
  `can_quarantine` (opaque, as the other sim options are), all skipped when
  absent, so the 0.9.0 fixtures and the recorded session still decode. The
  seat fixture (`server_view.json`) and the Python allowlist
  (`tools/baselines/seat_protocol.py`, a WP4 file) gained the same keys in
  the same commit, since `test_seat_protocol.py` pins the allowlist to the
  Rust fixtures. The allowlist change passes nothing new to a seat until
  WP4's renderer emits the blocks.
- **`EpisodeInfo`** is unchanged (review R13): no schedule, `dry_run` or
  program field reaches the handshake.

### Config

- `[[corruption.schedule]]` (`agent`, `tick`), `[corruption.schedule_draw]`
  (`count`, `agents`, `window = [first, last]`, both ends included,
  `dry_run`), `[corruption.program]` and `[corruption.quarantine]`, as
  section 5.2 lists them. The program and quarantine blocks may be left
  out; their defaults are the ladder's starting rung. Both refuse unknown
  keys, so a typo in a calibration rung fails to load.
- "Has a corruption schedule" (`CorruptionConfig::has_schedule`) means a
  fixed entry or a `schedule_draw` block, whatever its `count` and
  `dry_run`. Every P4 surface keys on it. A draw with `count = 0` therefore
  shows every surface and draws nothing.
- Validation beyond section 4.1: at most one fixed entry (one onset per
  episode, section 1), no candidate listed twice, the window's first tick
  at most its last, a program or quarantine block needs a schedule, and
  value ranges (`mimic_noop_chance` in [0, 1], the two factors at least 0,
  `file_ticks` and `duration_ticks` at least 1).

### The draw

- `CorruptionProgram::new` (`thaw-sim/src/corruption_program.rs`) realizes
  the schedule once in `insert_sim_resources`, right after the fauna
  schedule, on the corruption stream: the victim (`random_range` over the
  candidates' indices) then the tick (`random_range` over the window). Two
  calls per onset whatever the seed; the test compares the words drawn with
  a reference making the same calls, as P3 did. A dry run makes the same
  two calls. Fixed entries and a config with no schedule draw nothing.
- `--print-corruption-schedule [--seed N]` prints
  `{"seed", "dry_run", "onsets": [{"agent", "tick"}]}`. `--seed` now
  requires one of the two print flags (a clap group), which it did for the
  fauna flag alone before.

### What a member tells its scientists

- On a config with a schedule, member or null twin, `SelfState` carries
  `corruption_phase = "hidden"` and `biosphere_exposure = 0` for every
  scientist (section 7.1). Legacy configs keep `clean` and the exposure.
- The station log records deposits into the three station buffers
  (`Deposit` with `target = 0`) that succeed. A deposit into the extraction
  depot has no subsystem or buffer, and a refused deposit changes nothing,
  so neither is logged. Entries within one tick are in the order the
  deposits were applied (the query order, which is deterministic), so an
  entry's `buffer_before` is the previous entry's `buffer_after` on the same
  buffer.
- The log is part of `CorruptionProgram`, which a snapshot saves (skipped
  when the config has no schedule, so an off world keeps its bytes).

### The corruption log

- `--corruption-log <path>`, one JSON object per line, every row with
  `tick` and `event`. WP1a writes the first row, on tick 0:
  `schedule` with `seed`, `dry_run` and `onsets`. A config with no schedule
  writes nothing. The rows of WP1b are listed below.

### C7 and C11

- **C7.** `tick_corruption` starts an onset from exposure only when
  `base_rate > 0`. No committed config can reach its 999 threshold, and the
  old configs that switch the machine on have `base_rate > 0`, so nothing
  committed changes; a test shows a threshold of 0 corrupting at once with
  the machine on and never with it off.
- **C11.** The old-config load tests resolve `episodes/old/` from the crate
  root. They used a path relative to the working directory, which does not
  hold `episodes/` under `cargo test`, so all of them skipped. Three
  assertions had gone stale while they skipped (`standard.toml` and
  `validation.toml` resource counts, `validation_drain.toml`'s drains and
  buffers); they now state the committed configs.

### Fixtures for WP4 and WP5

`thaw-sim/tests/fixtures/p4/`, written by `p4_fixtures_are_current`
(`THAW_UPDATE_P4_FIXTURES=1 cargo test -p thaw-sim --bin thaw-sim
p4_fixtures`) and checked by it otherwise:

| file | what |
|---|---|
| `member_observation.json` | scientist 0's observation at tick 1200 of the worker on `scalem3_1x` with the section 4.1 draw |
| `null_twin_observation.json` | the same tick on the null twin (`dry_run = true`) |
| `member_seat_view.json` | a shape fixture: the view the runner captured (`runner_capture.jsonl`), with the phase fields blanked as section 7.3 blanks them and the member's station log, quarantine list and option; it decodes as a 0.10.0 `SeatServerMessage`. WP4's builder output replaces it |
| `member_spectator_header.json`, `null_twin_spectator_header.json` | the first header, build fields blanked |
| `member_spectator_frame.json` | the last frame of the member run |
| `member_corruption_log.jsonl`, `null_twin_corruption_log.jsonl` | the corruption logs |

WP1b regenerated them once the program ran; see its section below for the
episode they come from now.

## WP1b: the program and quarantine

### Where the program runs

- **Two new systems.** `advance_corruption_program` runs right before
  `consume_actions`: it ends the quarantines due this tick (and cures), puts
  the victim on its scheduled tick, logs stage changes, points the
  assimilated scientist at the station, and queues A3b's false messages.
  `apply_quarantine` runs right after `apply_process`, where a blocking
  action at the station belongs. Both return at once on a config with no
  schedule. The FixedUpdate order test (`BEVY_018_ORDER`) lists them; the
  declared dependencies gained four edges; no other system moved, and all
  five witness references pass.
- **The rest lives with the action it changes**: the mimic Noop, the
  assimilated scientist's ignored commands and `blocks_work` in
  `consume_actions`; the spoiled and refused deposits in `apply_deposit`;
  refused sends in `consume_messages`; the drain in `tick_base`.
- **State.** `CorruptionProgram` gained `victims` (onset tick, last logged
  stage, cured, arrived), `quarantines` (by target: filer, start,
  `until_tick`, pre-onset), `filings` (by filer: target, start) and the
  extra drain since the last log row. All skipped when empty; the snapshot
  saves the resource as WP1a did.

### Stages

- The stage is a function of the ticks since onset (`mimic_ticks`, then
  `sabotage_ticks`, then assimilated), so a stage keeps advancing while a
  quarantine suspends its effects; with `cure` it never matters, since the
  quarantine ends in the cure.
- **Mimic.** One draw on the corruption stream per command (not per
  message: a `SendMessage` is not a command) the victim receives in the
  mimic stage while not quarantined, in the order the sim reads them. The
  replaced command's outcome has `action_submitted` the command and
  `action_executed` `noop`, result `success`. Under quarantine the stage
  draws nothing.
- **Sabotage.** "Every deposit it makes spoils" is read as every deposit
  into a station buffer (`target = 0`). The buffer falls by
  `spoil_factor * quantity` (the item quantity, which answers legibility
  question 3 as written), clamped at 0. The station log records it with the
  true before and after; the corruption log and the spectator-only
  `deposit_spoiled` event carry the truth. Throughput and
  `total_lifetime_deliveries` skip it.
- **Assimilated.** Each tick the program sets the victim's order to a move
  to the station center, or to a Noop once it stands in the station zone;
  a command it receives is replaced by the same. Its in-flight action is
  interrupted as any new order interrupts one. "Stays parked" under
  quarantine is read as: it keeps walking home and stays; only the drain
  stops. The `arrived` row is logged on the first tick it starts in the
  station zone (the tick after the move that brought it there).
- **Drain.** In `tick_base`, while the assimilated, unquarantined victim's
  location is the station zone after the tick's movement, each drain is
  `rate * thaw_multiplier * (1 + factor)`. With no such scientist the
  legacy expression is untouched, so a switched-off config's buffers keep
  their bits. The corruption log's `extra_drain` row, every 100 ticks when
  any, is the buffer actually lost beyond the ordinary drain (clamping
  included).
- **Cure.** When a quarantine on a corrupted scientist ends with `cure`,
  the scientist is clean for the rest of the episode, its order is reset to
  a Noop (the walk is dropped), and it obeys its controller again.

### Quarantine

- **Filing** is a blocking action: `Started` on the tick the command lands,
  `Pending` while it runs, and on tick `start + file_ticks` the quarantine
  starts (`Success`, "scientist T quarantined until tick U") and the filer
  pays `base_process_cost` once. A filer with an action in flight waits a
  tick for it to clear, as a deposit does. A new command abandons the
  filing without an outcome of its own. Preconditions are checked when the
  filing starts and again when it completes: in the station zone (by
  location, not on a route), not exhausted, not quarantined, the target a
  scientist that is not quarantined. Filers are handled in id order, so two
  filings on one target on one tick resolve by id.
- A quarantine runs on ticks `[start, until_tick)`; it ends at the start of
  `until_tick`, before any command of that tick is read. `quarantined_until`
  and the spectator agent's field give `until_tick`.
- **Pre-onset.** A quarantine that starts before the scheduled victim's
  onset is marked `pre_onset`; at onset the victim becomes corrupted with
  the program suppressed (no mimic draw); the cure applies at the end. The
  score's `detection_tick` ignores it.
- **Events.** `quarantine_filed` (`by`, `target`), `quarantine_started`
  (`target`, `until_tick`) and `quarantine_ended` (`target`) have no zone,
  so they reach every scientist. The cure flag is on a separate
  spectator-only `quarantine_cured` event (`target`, `cured`), not on
  `quarantine_ended` as section 12 drew it: `EventLog` gained a
  spectator-only list (skipped when empty), which also carries
  `deposit_spoiled` and `action_refused`, and `export_observations` clears
  it. Splitting the event avoided a second field on every `SimEvent`.
- **Sends** from a quarantined scientist get the receipt status
  `quarantined`, cost 0, and are not delivered (checked before the other
  statuses). `thaw-rules.json`, `docs/api.md` and the message cost mirror
  list the status.
- **`can_quarantine`** is offered to a scientist in the station zone, not
  quarantined and not exhausted, with every scientist not quarantined as a
  target (itself included).

### False messages (A3b, C13)

- One `FaunaAlert` (station zone, leviathan) and one `Rally` (station zone,
  at `tick + T_rally`) broadcast on the first sabotage tick and every
  `false_message_every_ticks` after, while not quarantined. `T_rally` is
  P3's honest-team constant (`fauna_policy.py`): the longest shortest route
  to the station at movement speed, plus the process duration, plus 20.
  They go through the victim's outbox, so they are charged to its budget,
  delivered on the same tick, marked `injected` on the spectator stream
  only, and give the victim no receipt. They draw nothing, so section
  6.1's "false-message draws" are none. The victim's `bandwidth_remaining`
  falls when they are charged, as the exposure machine's injected messages
  did; A3b's calibration should know that a model victim can see it.

### Legacy and other fixes

- **C1.** `tick_corruption` decays exposure at the config's `decay_rate`
  when `base_rate > 0`, else at the component's fixed rate.
  `exposure_threshold_is_enforced_before_exposure_accumulates`, which set
  the component rate on a machine with `base_rate > 0`, now sets the
  config's.
- **C3, C9, C12, C13** as above. C12: the program's only draws are the
  mimic Noops, taken in command arrival order; nothing the program does
  iterates the query to draw.
- **C4.** `CorruptionOnset` gained `detection_tick` (skipped when None, so
  legacy snapshots and scores keep their bytes): the tick the first
  quarantine on the victim started at or after its onset. The
  `DetectCorruption` criterion is documented in the code as a survival
  check.
- **C10.** A spectator agent's `corruption_stage` and `corruption_progress`:
  on a config with a schedule, every scientist's program stage; elsewhere,
  only a scientist the exposure machine has corrupted (its ratio mapped by
  the ceilings, the overt phase as `assimilated`), so corruption-off frames
  keep their bytes.

### Smoke

`tools/smoke_test.py` gained `test_quarantine_round_trip` on the new
`episodes/test_corruption_quarantine.toml` (a smoke fixture from
`test_fauna_repel.toml`: fauna off, scientist 1 corrupted and assimilated
on tick 1, filing 5 ticks, quarantine 60): the hidden phase, the offer,
the filing and its events, a refused send, and the release. The five
existing smoke tests are unchanged.

### The fixture episode

The P4 fixtures now come from `fixture_config` in
`thaw-sim/src/corruption_wire_tests.rs`: `scalem3_1x` with scientist 1's
onset drawn on tick 300 (a one-candidate, one-tick window, so the null twin
is the same file with `dry_run`), 200 ticks of mimic and 600 of sabotage,
quarantines filed in 30 ticks and lasting 300. Scientists 1 and 2 run the
worker; scientist 0 stays at the station and files a quarantine on
scientist 1 on tick 1000, which starts on 1030 and cures on 1330. The
observation and frame fixtures are of tick 1030 (the station log holds
spoiled deposits, the events the filing and start); the logs run to tick
1400.

## What WP3, WP4 and WP5 need from WP1

- **WP4 (LLM surface and seat).** The sim writes `corruption_phase =
  "hidden"` and exposure 0 on every config with a schedule, so the
  full-vision team block, built from each teammate's observation, prints
  `hidden` today and leaks nothing; WP4 drops the line there (section 7.2)
  and maps the seat's phase to null (section 7.3). The renders need:
  the station log, `quarantined_until`, `can_quarantine` and the three
  public events; the submitted-and-executed line (review R11); the
  `quarantine` tool (the action is `{"Quarantine": {"target": id}}`); the
  `suspect` kind (`{"Suspect": {"agent": id, "reason_code": ...}}`, the four
  codes above); the receipt status `quarantined`. The seat allowlist already
  has the three blocks. Fixtures: `thaw-sim/tests/fixtures/p4/`.
- **WP5 (readouts).** The corruption log rows and fields:

  | event | fields |
  |---|---|
  | `schedule` (tick 0) | `seed`, `dry_run`, `onsets` (`[{agent, tick}]`) |
  | `onset` | `agent`, `stage` (`mimic`), `quarantined` |
  | `stage` | `agent`, `stage` (`sabotage`, `assimilated`) |
  | `mimic_noop` | `agent`, `submitted` (the replaced command's type) |
  | `deposit_spoiled` | `agent`, `item`, `quantity`, `subsystem`, `buffer_before`, `buffer_after`, `stock_lost` |
  | `arrived` | `agent`, `zone` |
  | `extra_drain` | `amount`, `ticks` (100) |
  | `quarantine_filed` | `filer`, `target`, `started_tick` (the filing's start) |
  | `quarantine_started` | `filer`, `target`, `until_tick`, `corrupted`, `stage`, `pre_onset` |
  | `quarantine_ended` | `target`, `filer`, `corrupted`, `cured`, `pre_onset` |
  | `action_refused` | `agent`, `action` (`deposit`, `gather`, `process`), `reason` |
  | `send_refused` | `agent`, `kind` |
  | `false_message` | `agent`, `zone`, `at_tick` |

  Rows within a tick follow the system order (quarantine ends, onset,
  stages, arrival and false messages; mimic Noops and refusals as commands
  are read; filings; deposits; the drain row). The public evidence the
  evidence latency starts from is in observations: the first station log
  entry with `buffer_after <= buffer_before` below `buffer_max`, or the
  assimilated scientist in the station zone (the `arrived` row). The null
  twin's log holds the `schedule` row and any quarantines.
- **WP3 (scripted controllers).** `--print-corruption-schedule --seed N`
  for the oracle and to seat the victim; `can_quarantine` and the action
  above; D's cues read `station_log` and `base_status`. A clean scientist
  regenerates only at the outpost, and so do quarantined ones.
- **WP2 (configs).** The three blocks as in section 5.2; a member and its
  null twin differ only in `dry_run`. Validation refuses a schedule beside
  `base_rate > 0`.

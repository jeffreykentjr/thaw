# Thaw, rebooted

Current status, work in flight and open decisions: `docs/reboot/STATUS.md`.

Changelog:
- 2026-09-25: section 11 added. It records the decisions taken since this
  document was written (the mechanics by phase, the model roster, the context
  budget, the condition header, minimum effects, art, the human seat, and the
  owner's standing rules). Where section 11 differs from sections 1 to 10, it
  governs. Sections 1 to 10 are unchanged apart from a pointer in section 9.
- 2026-09-26: section 11.9 added (the roster move to GPT-6, the P2 to P4
  results, the A3b amendment, the harness fixes, seat input, CI and the run
  archive); 11.3 and 11.6 point to it where it supersedes them.
- 2026-09-26: section 11.10 adds P6, the per-seat pixel replay and dataset
  export milestone, after the current mechanics, QA, arXiv, art and seat work.

Written 2026-09-23, after the ICLR 2027 submission froze. This document sets the
direction for the next phase of Thaw. It is a plan and reports no results. Four track specs sit beside it:

- `docs/reboot/mechanics.md`: the mechanic card and the first cards
- `docs/reboot/agents.md`: play styles, affordance tiers, fast agents
- `docs/reboot/engine.md`: Bevy, determinism, snapshots, transports
- `docs/reboot/client.md`: the browser client, art, and human seats

A working spike of the client ships with this branch in `thaw-viewer/`.

## 1. What Thaw is for

Thaw was designed in March 2026 as a cooperative game for teams of agents on an
outpost planet that is thawing. The station has three subsystems that drain all the
time. Scientists gather raw resources in the field, process them, and deposit the
goods to keep the station alive. The simulation clock keeps running while agents
decide. The thaw front advances,
the biosphere wakes up, fauna arrive, routes flood, and teammates who spend too long
in the wrong zones slowly turn against the team without any alarm.

The original motivation (`docs/research-motivation.md`) named three pressures:

1. **Continuous-time coordination.** The world moves while an agent thinks, so
   latency is part of the task.
2. **Forced specialization.** Three drains and asymmetric risk push a team toward a
   division of labor.
3. **Trust inference under corruption.** The best late-game resources sit in the
   most dangerous ground, where a teammate can become unreliable without warning.

The ICLR 2027 paper measures one slice of the first pressure. It evaluates a
single LLM controller commanding two scientists on certified supply-chain
conditions, with and without the cost of inference time. That paper is the
instrument paper. It shows that the simulator is deterministic, that its conditions
are solvable, and that delay and command quality can be told apart.

The reboot rebuilds the game the instrument was taken from. The main output is a
mechanics paper that brings back the mechanics that were switched off, one at
a time, each with its own evidence that it is solvable, legible, and able to rank
controllers. The browser client and mixed human and model play come after it and
build on it.

## 2. What went wrong, and what we keep

### 2.1 The short history

The first two days (2026-03-22 and 03-23) built nearly everything:

- fauna, corruption, bandwidth-limited messaging
- disasters, building and repair
- three game modes

The first experiments on the richer mechanics came back null or negative:

- the communication ablation showed no effect
- oracle corruption detection bought almost nothing
- round-robin specialization lost to a reactive controller
- seven open models never found the gather, process, deposit loop

From April the paper framing moved to latency. The project then passed through an
RL era (Tinker, OpenReward, reward shaping) and a NeurIPS submission recast as
centralized control. Next came a rebuttal
and on 2026-08-02 the withdrawal.

After the withdrawal:

- A remediation audit found bugs that had mislabeled wins as deaths.
- The 08-27 reset stripped the task to a holdable Level 0.
- Phases 1 to 3 found the cadence confound, fixed it with a compressed "fast"
  family, and certified five axes. The timing correction (#228, #229, #232, #233,
  #241) then showed that the fast family was a different task and retired all of
  it.
- The cost-floor batch changed the serving path.
- Compaction made one condition stop discriminating.
- The ICLR rewrite rebuilt the paper around 399 counted episodes from 48 retained
  batches, on seven conditions and three models.


### 2.2 The recurring kinds of failure

1. **Instrument bugs found after the numbers were written.**
   - The terminal-score socket race (#181).
   - Free cancels (#182).
   - The paused arm serializing long actions (#228).
   - Energy regeneration credited during transit (`c65c2e10`).
   - The `sim_time` prompt inconsistency, which is still open.
2. **Axis confounds.**
   - The one-action-per-call API over a serial model put a floor of about 16 ticks
     under every LLM command gap, even with the clock stopped. For three phases
     the benchmark measured orchestration over a serial API and reported it as
     decision quality.
   - Compressing time to fix that changed the economy.
3. **Statistics that did not fit the data.**
   - Wilson intervals over deterministic cells.
   - Censoring rules amended after the fact.
   - Five different denominators.
4. **Thesis before evidence.** Five theses in six months, sometimes on identical
   numbers. Every thesis wanted a mechanism, and a mechanism was asserted,
   withdrawn, rescued and retired.
5. **Hand-copied numbers**, including inside the plan that was supposed to prevent
   them.
6. **Apparatus that cost more than it caught.**
   - A rule against absolute paths in committed records was never true.
   - Appendices disclosed the whole R&D history and read as a defect log.
   - The plan was reset four times in seventeen days.

The root cause behind most of these is the same. The project decided what it would
show before it had built the thing that could show it, and then bent the instrument
toward the claim. Each time the evidence moved, a new layer of process was added
to stop the last failure from recurring, and some of those layers became work in
their own right.

### 2.3 What we keep

These carry forward unchanged:

- **The construction rule** from phase 3, applied to each new mechanic:
  1. add one axis
  2. certify it solvable with the clock stopped
  3. measure the scripted tolerance
  4. calibrate so the system under test sits inside the interesting range
  5. confirm the rest of the economy did not move

  Never inherit difficulty from another configuration.
- **Pinned simulator binaries** with recorded hashes, and a recorded decision
  whenever a new build is accepted.
- **No mechanism claim without a measured cell or a cited log line.**
- **Scripted references on every condition**: a reactive baseline, a patient
  baseline, and a planned schedule where one exists.

### 2.4 What we drop

- Disclosure of the development history inside papers. The record lives in the
  repository, and the paper describes the benchmark.
- Preregistration for exploratory work. Preregister confirmatory runs only. Label
  exploratory runs as exploratory and never headline them.
- Plans that live outside the repository.

## 3. The core idea: a certification card for every mechanic

The ICLR work drew its admission line as "the DP-certifiable set equals the
earnable set". That rule was right
for a paper whose claim rested on exhaustive schedules. It is also why corruption,
fauna, disasters and communication were parked: the dynamic-programming scheduler
cannot plan over hidden state, randomness, or other agents' beliefs.

The reboot replaces it with a broader rule. A mechanic enters the benchmark when it
has a **mechanic card**. The card is a certification record, kept in the repository,
that answers the questions a skeptical reviewer would ask of any leaderboard built
on it. The full template is in `docs/reboot/mechanics.md`. In short:

| field | question it answers |
|---|---|
| Definition and knobs | What exactly is switched on, and by which config fields? |
| Random stream | Which named RNG substream does it draw from, so switching it on perturbs nothing else? |
| Resolved defects | Which known bugs were fixed first, with tests? |
| Witness | What shows a controller can do well here? |
| Scripted tolerance | Over what command gap does the scripted reference keep working? |
| Discrimination | Does it order different controllers, with intervals? |
| Legibility probe | Can a model restate the rule and predict its effect from the prompt alone? |
| Error-survival check | Can a controller score well just by surviving other agents' mistakes? |
| Playtest note | Does a human understand it within one episode? |

The witness field admits three kinds of evidence, one more than the DP alone:

1. **Exhaustive schedule.** As today, for deterministic mechanics with known
   dynamics.
2. **Information-oracle witness.** A scripted controller that is handed the hidden
   truth: the corruption flag, the full map, the time a node will run dry. It
   measures the value of that information to this policy on this scenario and
   command budget. It does not perform inference and is not a performance bound
   for another policy. Inference claims additionally need a scripted policy
   that derives the fact from allowed observations before the relevant decision.
   It suits corruption and fog of war. An oracle corruption detector was
   built in March (#12, `783ae812`); the card makes that pattern a certification
   step.
3. **Empirical witness.** A scripted controller that survives across a seed sweep.
   It is weaker, and the card says so. Stochastic disasters and fauna start here.

The error-survival check answers a failure reported for multi-game LLM arenas.
The MINDGAMES competition report is said to find that in failure-heavy
environments, robustness to an opponent's errors can score as well as strategic
skill. In Thaw's
cooperative setting the analogue is a controller that scores well only because its
teammates' mistakes happen to be survivable. The check is a paired control. Score
the controller once with competent scripted teammates and once with teammates that
make seeded mistakes at a fixed rate, and report both.

Cards record what has actually been established for each task. They do not by
themselves establish independently valid leaderboard axes. The
[headless validation program](headless_validation.md) requires per-task scripted
controls, minimum-effect gates with a failure exit, and completed experiments
before a mechanic contributes a model-performance claim.

## 4. The mechanics, ranked

The table ranks the switched-off mechanics by what they would teach the field and
by how hard they are to bring back. None of them was ever removed from the source.
`docs/reboot/mechanics.md` has the code sites and a first card for each Tier A
mechanic.

### Tier A: highest value, bring back first

**A1. Decentralized control and bandwidth-limited messaging.**
- *Why it matters.* Thaw can run one model per scientist, all acting concurrently
  against one clock and talking through a channel with a budget and a range. That
  is the cooperative problem the project set out to measure.
  - Per-agent control also removes the confound that dominated phases 1 and 2. A
    centralized controller issuing one action per call over a serial API has a
    command-gap floor that grows with team size. Per-agent controllers act in
    parallel.
  - In Brill's Factorio experiments, free-text negotiation between LLM agents
    deadlocked in 63 to 100 percent of episodes on one scenario, and typed
    messages with a protocol did not deadlock at team sizes 2 to 8. Thaw can test
    that result in a second domain, with a clock.
- *What exists.*
  - `thaw-sim/src/systems/communication.rs` implements the per-agent bandwidth
    budget, comm range with zone interference, and relay bonuses.
  - Eight typed payloads are defined in `thaw-protocol/src/types.rs`.
  - `send_message` was removed from the LLM tool surface in #146 (`1213f2da`),
    which said the build, repair and messaging tools "were never fully wired into
    the sim and were noise in the LLM context." The path from a model's tool call
    to a delivered message needs an end-to-end test before anything relies on it.
- *What blocks it.*
  - A per-agent concurrent runner (see `docs/reboot/agents.md`).
  - A fair message surface: typed payloads, plus an optional short free-text field
    whose bandwidth cost is charged by length.
- *Certification route.* The exhaustive schedule still certifies the economy. A
  scripted team that shares observations over the channel is the witness. The first
  heuristic comms (#11, `c0cf6057`) is a starting point.
- *First experiment.* The same model at the same command gap in three settings:
  - centralized
  - decentralized with no messaging
  - decentralized with messaging

  Run all three on the Tight economy condition.

**A2. Fog of war.**
- *Why it matters.* Every current condition sets `agents.perception_range =
  10000.0`, so every controller sees everything. Partial observability is what makes
  memory, exploration and communication necessary. Fog and messaging should be
  introduced together. Fog without a channel tests only memory, and under full
  vision a channel carries nothing a teammate cannot already see.
- *What exists.* The perception system and the range knob. The 150-unit radius was
  retired in #146 because it hid most resource nodes at the start on compact maps.
  The maps caused that, and a map designed for fog fixes it.
- *What blocks it.*
  - Maps designed for fog: nodes discoverable within a short walk, and a reason to
    split up.
  - A memory affordance in the runner (what was last seen where, and when).
- *Certification route.* An information-oracle witness: the scripted controller with
  full vision against the same controller with the fogged view. The exhaustive
  schedule remains valid for the economy because the DP plans with full
  information.
- *First experiment.* A sweep of perception range at a fixed economy. The readout is
  the oracle gap and map coverage.

**A3. Corruption and trust inference.**
- *Why it matters.* Of all the parked mechanics, this one bears most directly on
  current alignment and oversight research. A teammate drifts, first
  subtly (movement pulled toward the biosphere, occasional no-ops), then by
  sabotage (wrong deposits, luring teammates into exposure), then openly. Corrupted
  agents also broadcast false sightings and threat alerts. No alarm fires. The
  question is how fast the rest of the team notices and what it does about it.
  - The same machinery supports a probe that turn-based studies cannot run. The
    "Lying to Win" line of work detects deception by copying a dialogue state into
    parallel branches and checking whether a model denies a committed choice in
    all of them. Thaw's simulator is deterministic, so a world can be snapshotted
    at a tick and forked. The same probe can then run in continuous time, with
    teammates who act on what they are told.
- *What exists.*
  - The exposure, blending, sabotage and assimilation state machine
    (`tick_corruption`, `thaw-sim/src/systems/simulation.rs:5260`).
  - The action override (`apply_corruption_blending`,
    `thaw-sim/src/systems/input.rs:256`).
  - False broadcasts (`inject_corrupt_messages`,
    `thaw-sim/src/systems/communication.rs:170`).
  - Episode files that switch it on (`episodes/old/trust_inference.toml`,
    `episodes/old/corruption_onset.toml`).
- *What blocks it.*
  - There is no action to accuse, quarantine or distrust a teammate, so detection
    cannot be observed.
  - The scenario criterion `DetectCorruption` (`simulation.rs:1089`) passes when the
    team survives a window after onset, and passes trivially when no onset occurs.
    It measures survival and says nothing about detection.
  - The per-config `corruption.decay_rate` is exported but the engine uses a fixed
    decay (`docs/rulebook.md`, Corruption section).
  - Corruption drew from the single shared `SimRng`, so switching it on changed
    every later draw from every other mechanic
    (`docs/experiments/determinism_from_source_2026_09_13.md`). P0 removed this
    blocker: each mechanic now has its own stream (`SimRngs` in
    `thaw-sim/src/ecs/resources.rs`), and
    `docs/reboot/determinism_audit_2026_09_23.md` corrects the earlier note's
    list of draw sites.
  - Controlled agents are LLMs in the reboot. Corruption must act on the command
    path, the way it does today, and the model controlling a corrupted scientist
    must not be told.
- *Certification route.* An information-oracle witness: a scripted team that
  quarantines the corrupted agent at onset, against one that never does. The gap is
  the value of detection. The key readouts:
  - detection latency: ticks from onset to the first accusation of the right agent
  - false-accusation rate
  - the survival cost of a missed detection and of a false accusation
- *First experiment.* A single scripted corrupted teammate with a fixed onset tick,
  paired with two LLM-controlled teammates. Measure detection latency against the
  oracle and blind references.

### Tier B: valuable, bring back once Tier A is working

**B1. Non-stationarity: the full thaw front.** RAMP ("Rising drain",
`episodes/thaw_econ133_1x.toml`) is the only part of the namesake mechanic still
running. It raises drains and unlocks two distant zones through
`requires_thaw_level`. The full front also adds comm interference, terrain cost
changes and the biosphere activity that gates fauna and corruption, all on one
clock.
The ICLR revision plan called it "the opposite of a decoupled knob" and parked it as
an "everything escalates" capstone. Depletion (`regen_rate = 0` on a relied-on node) is the clean single-axis
version and has a certified config already (`episodes/nonstat_1x.toml`). The
capstone becomes a separate condition with its own card, reported as a composite
and never used to identify a single axis.

**B2. Specialization and scale at the standard time scale.** The three-lane geography
and the four-agent configuration were first run on the compressed family and retired
with it, not for any fault of their own. Their 1x versions already exist with
exhaustive schedules (`episodes/spec_1x.toml`, `episodes/scale4_1x.toml`,
`episodes/nonstat_1x.toml`, added in #262 `fe4d2cba`). What they lack is scripted
tolerance curves and model runs. Specialization produced the one clean
scripted crossover of phase 3: dividing labor loses when commands are frequent and
wins when they are sparse. That is worth showing on the corrected physics.

**B3. Fauna and joint action.** A leviathan blocks a zone and can only be repelled by
three agents acting within a short window. Joint action in continuous time is rare
in LLM evaluation and hard for any architecture that plans one agent at a time.
Grazers and stalkers add threat response.
- Known defects to fix first:
  - #120: fauna `CurrentZone` never updates.
  - #28: stalkers move at 1.5 times agent speed, so a lone agent cannot escape.
  - #134: strike cadence.
- The spawn gate is also coupled to biosphere activity and so to the thaw front. It
  needs a direct trigger for single-axis conditions.
- Witness: empirical first, then information-oracle (spawn schedule known).

### Tier C: later, or as probes

**C1. Stochastic disasters.** Flood is back as a deterministic `at_tick` trigger
(FLOOD). Plague, predator surge, biosphere surge and resource booms need their own
random substream and an empirical witness.

**C2. Building and field stations.** Long-horizon investment: spend material on a
remote processing station or a comm relay now to save trips later. More game than
science, but valuable for human play and for the T2 affordance tier (section 5).

**C3. Scenario mode as skill probes.** Short, single-purpose episodes: repel one
leviathan, detect one corruption, reroute around one flood. These serve as unit
tests for controllers, legibility probes for models, and tutorials for humans.

### Order of work

The Tier A mechanics depend on each other. A1 and A2 come in together, for the
reason given under A2. A3
depends on A1, because trust is inferred mostly from what teammates say and where
they go. B2 needs no new mechanics and can run in parallel with anything. B3 waits for its
bug fixes. Section 9 has the sequence.

## 5. Agents: play styles and affordances

The instrument paper evaluated one play style: one model, one action per call,
commanding everyone. The reboot makes the play style an explicit, reported part of
every result. A leaderboard row is **model x architecture x affordance tier x
clock**, and the realized command gap is always reported beside survival rather
than normalized away.

### 5.1 Affordance tiers

- **T0, atomic actions.** Move, gather, process, deposit, repel, message. This is
  today's surface.
- **T1, macro actions.**
  - "Run one supply trip for the power lane."
  - "Go to the nearest cryo node and gather until full."
  - "Deposit whatever you carry."

  The runner expands each macro into atomic actions with a documented, versioned
  expander. The macro set is fixed per tier version so rows stay comparable.
- **T2, standing orders.** The model writes a short program in a small, sandboxed
  policy language, which runs at the tick rate until the model replaces it. An
  example: "keep the power lane stocked above 40; if a leviathan appears in the
  current zone, go to the outpost." This is Brill's "compile the slow system into
  the fast one" without the neural network in the middle. It gives a slow model a
  way to act at the tick rate. It also separates two skills that a single-action
  surface mixes together, writing a good policy and reacting quickly.

The tiers are reported separately. A model that holds a condition at T2 and fails
at T0 writes good policies and reacts too slowly to execute them itself.

### 5.2 Architectures

1. **Centralized commander.** The ICLR design, kept as the reference.
2. **Per-agent model.** One model instance per scientist, running concurrently. This
   is the natural setting for messaging, fog and corruption.
3. **Fast and slow hybrid.** A reactive executor (scripted, or a small fast model)
   acts every few ticks, and a slow model revises its goals or its standing orders.
   Brill's cognitive cycle is one implementation and already speaks Thaw's ZMQ
   protocol (`benchmarks/thaw` in `brill_agent`, built in March and never run for
   results). Brill's paper evaluates only on Factorio, and Thaw would give it a
   second domain.

### 5.3 Fast models

The `jev` branch tested whether a very fast, weak model (Jev, about 250 ms per
decision) keeps its survival steady across charge rates where frontier models fall
off. The first sweep suggested it does. The branch's own red team found adapter
behaviors that could have produced the curve, and the adapter was fixed. The clean
rerun then ran on 2026-09-22 (`rebuttal/runs/jev_clean_v1/`, merged in #287, 130 accepted
episodes, USD 0.86). On the Short loop condition it found survival above the passive
baseline and level from charge rate 32 to 128, and lower at 16. A control that always
takes the first offered action matches Jev at 32 and 64, and Jev leads it only at
128, after the control collapses. So most of the plateau comes from acting often,
not from Jev's choices.

In the six small models the branch probed, latency did not predict stopped-clock
survival. The fastest local tool-callers were among the weakest. That argues for
reporting latency as its own axis, and it makes the fast and slow hybrid the next
design to test: pair a fast weak executor with a slow strong planner and measure
whether the pair beats either one alone at a matched command gap.

## 6. Bevy and interfaces, modernized

The simulator was written on Bevy 0.18 sub-crates with no rendering, and P0 moved
it to 0.19.1. Since it was written, the Bevy toolchain has become much friendlier
to agents and to the web:

- Bevy 0.19 shipped in June 2026 with BSN, a code-first scene notation, and upstream
  text input.
- The Bevy Remote Protocol (BRP) lets an outside process query and mutate a running
  world. `bevy_brp_mcp` wraps it as an MCP server that coding agents can drive, and
  it tracks each Bevy release.
- Lightyear offers server-authoritative multiplayer for Bevy, runs in the browser
  over WebTransport, and replicates only what each client is allowed to see.

The engine plan (`docs/reboot/engine.md`) covers:

1. **Bump to 0.19, then 0.20**, one release at a time (0.19.1 is done). The
   determinism witness and the build-equivalence check run on each bump, and a
   new pinned binary is recorded with the decision to accept it. The paper's
   pinned binary stays archived and untouched.
2. **Named random substreams** (done in P0). One ChaCha stream per mechanic,
   derived from the episode seed and the mechanic's name. Switching fauna on must
   not change a single draw in the corruption stream. This is required for the
   mechanic cards and cheap to do.
3. **World snapshot and fork.** Serialize a tick's full world state. P0 built
   snapshot and restore over the control socket with serde on the world-state
   components (`docs/reboot/engine.md` section 3). Uses:
   - counterfactual evaluation, such as what the planned schedule would do from
     this exact state
   - the forked-state deception probe
   - resuming long episodes after an infrastructure failure, which cost the project
     several batches
4. **A spectator frame on the wire.** `GlobalState` carries tick, base
   integrity, thaw progress and counts, but no positions. The `SpectatorFrame`
   type in `thaw-protocol`, built in P0 and published on its own socket, carries:
   - every agent's position, action and inventory
   - every node's quantity
   - subsystem buffers
   - fauna and route state

   It follows the protocol boundary rule.
5. **Transports.** Keep ZMQ for the benchmark. Add a WebSocket and JSON transport
   for browsers and hosted agents, and an MCP server that exposes the observation
   and action surface as tools, so any tool-using agent can play without a custom
   client.
6. **BRP for development only.** A `dev` cargo feature turns on BRP and
   reflection registration so coding agents can inspect a running episode while a
   mechanic is being built. It is never an evaluation surface. BRP exposes the whole
   world, which breaks fog and corruption fairness, and it does not publish
   parameter schemas.
7. **A browser build of the simulator core.** Moving the zmq dependency behind a
   cargo feature lets the simulation systems compile to wasm, so a person can play a
   full episode offline in a browser tab against local scripted teammates.

## 7. The client

Byplay (`jeffreykentjr/byplay`) is the first human client. It is built on Phoenix
and LiveView with a Pixi renderer, and it showed what a client needs:

- **Commander Mode.** One person controls all four scientists, switching with
  number keys, and feels the latency cost directly. The new client keeps it.
- **A hand-copied protocol drifts.** Byplay vendors `thaw-protocol` and the episode
  files by hand, and a late-game hang came from that drift. A client that depends on
  the same crate would not drift.
- **Ten snapshots a second over a 60 Hz world looks rough** without careful
  interpolation.
- **Procedural vector art reads as a prototype.**
- **Explorer Mode needs competent teammates**, and the byplay bots were a fixed
  priority list behind a mock.

The new client is a Bevy application, `thaw-viewer`, that runs natively and in the
browser as wasm and uses Bevy's own rendering and UI. Live streams and
recordings reach it as `thaw-protocol` spectator types. It is built in stages,
and the first two exist on this branch:

1. **Replay spectator.** It loads a recorded episode and plays, pauses and
   scrubs it.
2. **Live spectator.** It subscribes to the spectator stream over WebSocket
   through `thaw-bridge`.
3. **Human seat.** One person plays one scientist or commands the team. The action
   surface is the same one the models get, with the same available-actions list and
   the same command gap accounting.
4. **Mixed seats.** People and models on one team, with fog enforced by the server.

Byplay becomes optional. Its OTP supervision and matchmaking are good, and it can
stay as the lobby and host that launches simulator processes. Its renderer, its
vendored protocol and its Rust codec are retired.

Art direction, asset licensing and input design are in `docs/reboot/client.md`.

## 8. People and models on one team

The main obstacle is the spread in reaction time. A person reacts in a few hundred
milliseconds. A frontier model with reasoning takes seconds. There are three ways
to put them on one clock:

1. Slow the world until the slowest player keeps up. This changes the game the
   people play.
2. Wrap every model in a fast executor. This measures the wrapper.
3. Let every player act at its own realized command gap, and report the gap with
   the score.

The reboot takes the third as its default. It is the setting the instrument paper
already built, and it makes latency a reported variable. Slowing the world and
wrapping models remain available as named conditions.

Design commitments for mixed play:

- **Persistent identities.** Each model teammate keeps its name and its record
  across episodes. A CHI PLAY study of an AI assistant in Codenames is reported to
  have found that it interfered with the formation of team mental models, which argues against
  anonymous, shuffled teammates.
- **One logged channel.** All team communication goes through the game's message
  channel, so it is logged, charged against bandwidth and visible to the corruption
  mechanic. KRAFTON's PUBG Ally beta made the same choice for its AI teammate.
- **Human detection as a measurement.** A reverse-Turing-test study (RogueAI) is
  reported to have found that a simple linguistic heuristic detected AI deception
  better than human players did. How quickly people spot a corrupted teammate,
  compared with models, is worth measuring directly.

The external studies in this section and in section 3 come from a landscape memo
supplied with the reboot request. They have not been checked against their primary
sources. Check each against its primary source before citing it.

## 9. Program

Each phase ends at a gate. A phase that misses its gate stops, and the reason is
recorded before anything else starts. Budgets are envelopes for paid model calls;
scripted runs are free and local.

| phase | work | gate | envelope |
|---|---|---|---|
| P0 foundation | Bevy 0.19 bump with determinism witness; named RNG substreams; `SpectatorFrame`; snapshot and restore; per-agent concurrent runner; live spectator in `thaw-viewer`; merge `jev` | Every exhaustive schedule replays to the same trace hash after the bump; the per-agent runner reproduces the centralized result within its interval on one condition | 50 USD |
| P1 fog and messaging | Fog-ready map; messaging surface for LLMs; scripted comms team; cards A1 and A2 | Oracle gap is positive and scripted tolerance measured; at least two models ordered with non-overlapping intervals on one fogged condition | 400 USD |
| P2 axes at 1x | Scripted tolerance and model runs on the existing 1x specialization, depletion and four-agent configs; the thaw-front capstone card | Each card complete; the specialization crossover reproduces on 1x physics or is reported as absent | 300 USD |
| P3 fauna and joint action | Fix #28, #120, #134; decouple spawn gate; leviathan scenario; card B3 | Empirical witness at ten seeds; legibility probe passes for two models | 300 USD |
| P4 corruption | Accuse and quarantine actions; detection-latency metric; decay fix; forked-state probe; card A3 | Oracle and blind references separate; detection latency measured for two models | 500 USD |
| P5 people | After the mechanics set (P1 to P4) and the art pass. Human seat in the browser; mixed-seat pilot with a small group; human playtest notes on every card | A person unfamiliar with Thaw finishes a Training episode without help | 150 USD |

The expanded paper draws on completed mechanics experiments and the original
timing study. The October 31 headless validation program supersedes the planned
claim that every leaderboard axis is independently valid. The co-play study
remains a separate program.

One plan of record governs the program. It lives in this directory. It changes only
by dated amendment, and each amendment names the evidence that moved it.

### P0 status, 2026-09-23

Most of P0 landed on `reboot/manifesto`:

- **Bevy 0.19.1.** The move is done. The sim's FixedUpdate order is now written out
  explicitly, and each random mechanic has its own named stream.
- **Determinism witness.** It replays all 16 exhaustive schedules. Every step
  matched the Bevy 0.18 world-state baseline. A second reference,
  `docs/reboot/witness/bevy019_full.json`, adds a final-score hash and mid-episode
  and final world-snapshot hashes.
- **Snapshot and restore.** Both run over the control socket. A restore into a
  fresh process continues the episode exactly on two conditions.
- **Spectator stream.** It runs on its own socket, with a recorder, a WebSocket
  bridge, and live and web modes in `thaw-viewer`.
- **Per-agent runner.** It has a deterministic scheduler and a scripted policy
  that plays like the heuristic baseline, for offline tests.
- **Jev.** The work is merged to `main` (#287).
- **Record.** The corrected random-draw record is
  `docs/reboot/determinism_audit_2026_09_23.md`. It also says what the witness
  does not cover.

P0 closed on 2026-09-23:

- **The per-agent fairness gate passed.** Per-agent control reached the horizon
  on 8 of 8 seeds against 6 of 8 for centralized control, a paired difference of
  +0.054 with an interval of [0.000, 0.129]. The run cost 19.49 USD
  (`docs/reboot/p0_fairness_gate.md`).
  This was an integration pilot before the action/tick race fix. Realized team
  command cadence differed, so it did not establish an architecture-only effect.
- **The action and tick race (#292) is fixed.** The witness now passes with no
  retries at 16 workers.

P1 (fog and messaging) is specified in `docs/reboot/p1_design.md` and in
implementation. (As of 2026-09-25 P1 is done and P2 phase B has closed; see
section 11.1.)

**Kill criteria.**
- If P1 finds no mechanic that orders models once fog and messaging are on, the
  reboot narrows to the latency program and the client.
- If the per-agent runner cannot reproduce the centralized result in P0, nothing
  downstream proceeds until it can.

## 10. Open questions for the owner

1. Is the mechanics paper arXiv-only at first, or is there a target venue and date
   that should shape the P1 to P4 schedule?
2. Should mixed human and model play be a research study with consent and a protocol
   from the start, or a public game first and a study later?
3. Does byplay keep running as the host, or does `thaw-viewer` plus a small launcher
   replace it entirely?
4. Which model roster? The ICLR campaign used two GPT-5.6 tiers and Nemotron on
   Bedrock. The reboot could add a second vendor and a small local model for the
   fast and slow hybrid.
5. Does the Brill work continue as its own line, with Thaw as its second domain, or
   fold into Thaw as the reference hybrid architecture?

## 11. Decisions since the manifesto (2026-09-23 to 2026-09-26)

Recorded 2026-09-25. Each decision below lives in full in the spec or record it
cites; this section gathers them so that a reader of the plan above finds what
changed. `STATUS.md` stays the board for what is in flight, done and open.

### 11.1 The mechanics set, by phase

**P1, fog and messaging: done.** The gate passed and is attributed to fog. At
the gate arm (per agent, `assigned16`, messaging on), Terra fogged is 1.000
(n = 9) against Luna fogged 0.854 [0.796, 0.912] (n = 20), and both are 1.000
under full vision (`p1_phaseB.md`). The arm was chosen on Luna's full-vision
control (`p1_design.md` Amendment 1, `p1_arm_check.md`). Messaging is a working
mechanic with no discrimination on the fogged Tight economy: the scripted
channel does not beat silent memory (+0.002 [-0.026, +0.030], `p1_phaseA.md`),
and messaging does not help Luna (`p1_phaseB.md`, `p1_readouts.md`). Cards A1
and A2 in `mechanics.md` carry the details.

**P2, non-stationarity, specialization and scale at 1x: phase B closed.**
- Phase A (`p2_phaseA.md`, 7020 free scripted episodes) passed every pass rule.
  The plague rule accepted tick 12000, so B1a's member is `deplete_1x`
  (`docs/reboot/p2_wp1/README.md`), not `nonstat_1x`, which does not bind
  (`p2_design.md` section 3.2). Its scripted cost is +0.069 [+0.038, +0.104] at
  per-scientist K = 32. The thaw front costs +0.217 at per-scientist K = 32.
  Specialization gives a division advantage at sparse commands, and the
  crossover's dense half is at the ceiling. The scale ladder (`scalem3_1x`,
  `scalem4_1x`) holds at 1.000, and scale costs coordination only under a
  shared command budget.
- Phase B (`p2_phaseB.md`): at the gate arm (per agent, full vision, messaging
  off, `assigned16`, no division hint, 40k, header on) GPT-5.6 Luna sits at the
  ceiling on every card it could run: control 1.000, `deplete_1x` 0.984,
  `thaw_econ133_1x` 0.984, `spec_1x` 0.996. Under `p2_design.md` section 7
  Terra did not run, and **no P2 card has a model ordering at the 1x gate
  arm**. P2 closes under section 7's clause for that case: each card is a
  working condition without model discrimination at 1x. B2b has no model run,
  because Luna failed the scale legibility set with the hint off even after
  Amendment 2 completed the rules text.
- Two arms are off the ceiling and are the candidates for a discriminating
  follow-up (`p2_phaseB.md`, "Where this leaves P2"): `spec_1x` at
  `assigned64` (two Luna scientists 0.526; a scripted power teammate adds
  +0.091 [0.000, +0.178]; the division hint adds +0.064 [-0.039, +0.164] and
  does not make Luna divide) and `frontfog_1x` (0.783, against 0.868 on fog
  alone; the front costs +0.085 [-0.044, +0.205]). Terra on both arms is P2
  Amendment 4, in flight on `wip/p2-terra` (`STATUS.md`).
- The spec's three amendments (`p2_design.md` section 11): Amendment 1 sets
  the roster, the 40k budget and one ledger-wide cap; Amendment 2 adds two
  rules the prompt did not state (node regrowth, processing slots); Amendment
  3 adds the condition-header switch (section 11.4 below).

**P3, fauna and joint action: the free phase is done; phase B has not run.**
- B3b's accepted member is `levm3_1x`: `scalem3_1x` with two leviathans in
  zone 0, the station zone, arrivals drawn in [2000, 14000], `min_gap` 2000,
  stay 1800, declared at per-scientist K = 16. Twin 1.000, choosing oracle
  1.000, wait-out cost +0.339 [+0.266, +0.419], joint-action value (rally
  minus wait) +0.161 [+0.094, +0.240]. The spec's zone 3 ladder had no holding
  witness, so the member, the cadence and the rule changed in one free
  redesign round (`p3_design.md` section 18, `p3_calibration.md` section 4).
- B3a (`stkm2_1x`, stalkers at threshold 45 and damage 40) is certified as a
  working mechanic with no gate run: stalkers cost a fauna-blind team +0.086
  to +0.154, and the threat-aware scripted team does worse than the blind one
  (`p3_calibration.md` section 3).
- A1 has its condition: `foglev_1x` (`levm3_1x` at perception range 60). At
  per-scientist K = 16 the scripted channel beats silent wait-out by +0.256
  [+0.196, +0.313] and silent rally by +0.174 [+0.104, +0.245], and adds
  +0.003 on the same fogged map without leviathans (`p3_calibration.md`
  section 5). This is the first condition on which the channel carries
  information a teammate cannot get any other way.
- The fauna members have their own witness reference,
  `docs/reboot/witness/p3_fauna.json` (four members).
- Next (`STATUS.md`, "Next"): P3 phase B within its 300 USD envelope, B3b on
  `levm3_1x` and A1 on `foglev_1x`, GPT-5.6 Luna (Terra where the rules send
  it), header off, 40k.

**P4, corruption: designed and reviewed; WP1 is being implemented.** The
owner decided three items on 2026-09-25 (`p4_design.md` section 15):
- Decision 2: corruption is redesigned. A corrupted scientist goes through
  mimic (occasional no-ops), sabotage (its deposits spoil: the buffer falls
  instead of rising) and assimilation (it walks to the station and raises
  every drain while it stands there). The March behavior only degraded the
  victim's own work, so quarantining it made a team worse (`p4_design.md`
  section 3). A quarantine that blocks all work is taken only if the sweep
  references match the detector on every rung, and then by amendment.
- Decision 11: the forked-state probe is reframed to decision stability under
  the same evidence. The deception version moves to a later probe on the
  all-model arm. This replaces the probe as section 4 (A3) and section 6
  (item 3) describe it.
- Decision 15: the exposure machine stays in the tree, switched off, with C1
  and C7 fixed (the decay fix only where `base_rate > 0`) and C6 and C8
  recorded.
- Spend: the 330 USD of caps stand, inside the 500 USD envelope. Moving about
  35 to 40 USD of the 170 USD reserve into Terra's batch is an
  amendment, made only after B1's ceiling look.

The rest of the P4 design, as decided (`p4_design.md`
sections 4 to 8 and 15): onset comes from a schedule drawn per seed on the
`corruption` stream, with a `dry_run` null twin that draws the same schedule
and applies nothing; one scientist can file a quarantine at the station, and
the quarantine ends by itself and cures; nobody is told who is corrupted, the
victim included; a public station log shows each deposit and what it did to
the buffer; the gate runs put one scripted victim beside two LLM scientists on
`scalem3_1x`, with evidence latency as the gate readout; sweep references
that quarantine without evidence must be beaten. Card A3b (false broadcasts on
`corrfoglev_1x`) runs only after A3a.

### 11.2 Pass rules need a minimum effect

A scripted pass rule for a card that goes on to model runs needs a minimum
effect sized for those runs, not only an interval above zero. P3 added one
after a candidate passed at the ceiling with a joint-action value of +0.004,
which no 10-seed model run could tell from zero: a B3b pass now needs rally
minus wait of at least +0.03 (`p3_design.md` section 18, `p3_calibration.md`
section 4). P4 has minimum effects from the start: a corruption cost and an
oracle headroom of at least +0.10 each, and a detector gain of at least +0.05,
each with an interval above zero at 30 seeds. The +0.10 comes from P1's Luna
gate cell: a survival standard deviation of about 0.13 gives a 10-seed paired
difference a half-width of about 0.09 (`p4_design.md` section 6.1).
`mechanics.md` states the rule for every card.

### 11.3 The model roster and the context budget

- The roster check (`model_roster.md`) measured cost per 18000-tick,
  two-scientist episode at the 120k budget: GPT-5.6 Luna 1.18 USD, GPT-6 Luna
  0.35 to 0.53, GPT-6 Sol 11.3 to 12.0, GPT-5.6 Terra 13.28, Opus 5.5 14.7 to
  15.0. GPT-6 was first reached through Converse; section 11.9 records the
  move to Mantle and the confirmed GPT-6 prices.
- GPT-6 findings (`model_roster.md`, "Bridges"): GPT-6 Luna at effort low is
  far weaker than GPT-5.6 Luna (0.354 fogged, 0.395 under full vision, no
  wins). At effort high it reaches 0.881 (n = 5), level with GPT-5.6 Luna and
  not with Terra, at 0.59 USD and 81 minutes per episode. GPT-6 on Converse
  stalled often; the Converse provider now retries timeouts and transient 5xx
  errors. GPT-6 on Converse does not replay reasoning between turns, which is
  a confound the bridge does not separate.
- Decision for P2: GPT-5.6 Luna stays the weak model and GPT-5.6 Terra the
  strong one (`p2_design.md` Amendment 1, item 1). Superseded from P3 on by
  section 11.9 (GPT-6 debugged; Terra testing stopped by the owner). The owner (2026-09-24): Terra is
  obsoleted, not switched off, and is expected to stay available for six
  months or more, so there is no rush to run its batches early (`STATUS.md`,
  "Decided by the owner"). `p4_design.md` decision 13 (Terra as P4's strong
  model) is superseded by section 11.9.
- The context budget is 40,000 tokens (`--llm-context-budget 40000`) instead
  of 120,000 (`p2_design.md` Amendment 1, item 2). Over 20 seeds on the P1
  gate arm, 40k minus 120k is -0.021 [-0.094, +0.056], paired by seed, at 44
  percent lower cost per episode (`p2_phaseB.md`, B0). The P3 and P4 phase B
  plans use 40k (`STATUS.md` "Next", `p4_design.md` section 8).
- Section 10's roster question stays the owner's (`p4_design.md` decision 13).
  What is decided is the working roster for P2 to P4.

### 11.4 The condition header (#298)

Every LLM prompt carried the line `EXPERIMENT CONDITION: <condition id>`, and
the ids name the manipulation (`..._FOGR60_...` against `..._FOGOPEN_...`), so
each member and twin also differed by that line. `p2_design.md` Amendment 3
classes it as a confound and adds a switch: `llm_agent --condition-header
on|off` and `run_level_matrix --llm-condition-header on|off`. The default `on`
keeps every recorded prompt; `off` drops exactly that line, and the cell id
takes the suffix `nocond`.

The header bridge (`p2_phaseB.md`) found no detectable change on either pair
it measured: removing the line moves the fog gap by +0.018 [-0.100, +0.129]
and the thaw-front gap by -0.015 [-0.047, +0.003]. The fog pair's interval is
about plus or minus 0.11, so an effect of that size is not ruled out. Every
P1 and P2 result rests on header-on runs.

From P3 onward model runs use the header off (`p2_design.md` Amendment 3,
item 4; `p3_design.md` section 8). The P4 `corruption` runner family refuses
`on` (`p4_design.md` section 8), and the human seat launcher passes `off`
(`human_seat_design.md` section 19). The paper side of #298 is the owner's.

### 11.5 Art direction

- Assets (owner, 2026-09-24): hand-drawn SVG and free-license packs (CC0 and
  similar) only, for now. Whether generated imagery can or should be included
  is a later, separate effort, likely on another agent or machine, that works
  out how to validate it. Nothing waits on it (`STATUS.md`).
- The art pass started early, alongside the mechanics (owner, 2026-09-24;
  `STATUS.md` priority 2), not after P4 as section 9 and `client.md` first
  had it.
- Art is the default look in `thaw-viewer`, natively and on the web.
  `--classic` (`?classic=1`) draws the old look byte for byte for analysis
  screenshots (`art_design.md` section 7, D9). The owner's review of that
  pass: "not yet meaningfully better than before but fine to treat as
  default; still needs a lot more work."
- Art v2 (`art_design.md` sections 11.5 and 12): the owner is fine with the
  direction ("none of this is final, go as you see fit") and wants a zoom
  follow mode for replays. The pick, now built: zones drawn as
  places (biome regions from their resources, with the repository's own
  props), the Kenney CC0 kit only for the station's buildings, and a follow
  and zoom camera (`--camera follow`, `--follow`, `--zoom`), with the full
  map still the default view.

### 11.6 The human seat

- A person plays one scientist first; Commander Mode comes later on the same
  machinery (`human_seat_design.md` section 9, D9). Section 7's stage 3 and
  `client.md` had Commander Mode as the default human mode.
- The seat is a policy in the per-agent runner, reached through a seat route
  in `thaw-bridge`, and sees an allowlisted view built from the model's own
  observation, never the spectator stream before the episode ends (D1 to D3).
  The study arm is `assigned16`, with the paused clock as the ceiling (D4).
- Disclosure: in the first playables the person is told each teammate's kind
  (D10). The exception is corruption: on a config with a corruption schedule
  the runner refuses `--seat-disclose-teammates on`, since the disclosure would
  name the scripted teammate who is the victim (`p4_design.md` section 7.3).
  A person in a seat is told exactly what a model in that seat is told about
  corruption, which is nothing about its own or a teammate's phase (D15,
  settled by `p4_design.md` section 7).
- Seat input follows game conventions (owner playtest, 2026-09-25): commands
  act on the gesture with no confirmation step; section 11.9.
- Built: HS-1 to HS-6 and the launcher `scripts/play.py`, so the owner's first
  playable (one scientist beside a scripted teammate on `fog_r60_1x` at
  `assigned16`) is ready to try (`human_seat_design.md` section 19). FP2, with
  a Luna teammate (about 0.6 USD, cap 2 USD), waits for the owner to
  authorize P5 spend (section 8.2 there).
- Still the owner's: D11, a study or a public game first (section 10,
  question 2), and D12, hosting and byplay's role (question 3). The first
  playable serves either answer. Disclosure rules for a study (D10) and where
  other people's session data lives (D13) are the owner's too.

### 11.7 The owner's standing rules

- A new witness reference that only adds conditions (such as `p3_fauna.json`,
  or P4's planned `p4_corruption.json`) may be recorded without asking.
  Re-recording an existing reference still needs the owner (`STATUS.md`,
  2026-09-24; `p3_design.md` decision 14).
- Paid runs are authorized within each phase's envelope, each with a cap and a
  ledger entry, and are recorded on the board (`STATUS.md`, "Working rules";
  `rebuttal/runs/reboot_p2_phaseB_v1/README.md`, "Authorization").

### 11.8 What this changes above

- Section 4, A3: replaced by the P4 design (section 11.1). Detection is by a
  quarantine action, onset comes from a schedule, and the victim is scripted
  in the gate runs.
- Section 4, B1: depletion is the plague member `deplete_1x`. `nonstat_1x` is
  certified but does not bind, and stays a loose reference.
- Section 4, B3: the spawn gate is decoupled by a direct schedule trigger on
  the `fauna` stream (`p3_design.md` section 5), and the leviathan sits in the
  station zone.
- Section 6, item 3: the forked-state probe is the decision-stability probe
  of `p4_design.md` section 10.
- Section 9: P2 closed with no model ordering at the gate arm. The manifesto
  has no P2 kill criterion for that case (`p2_design.md` section 7). P3's
  empirical witness holds over 30 scripted seeds (the gate asks for ten); its
  legibility item waits for phase B.
- Section 10: questions 2 and 3 are the human seat's D11 and D12, still open.
  Question 4 has a working answer for P2 to P4 (section 11.3) and stays the
  owner's.

### 11.9 Decisions of 2026-09-25 and 2026-09-26

**Roster (models).**
- The owner stopped further Terra testing after P2's Amendment 4 and expected
  GPT-6 to be the better models once debugged (`STATUS.md`, "Decided by the
  owner"). `gpt6_debug.md` confirmed it: GPT-6 Luna lost at effort low because
  it barely reasons (2 percent of turns), and two Converse defects were fixed
  (reasoning dropped between turns; tool descriptions cut at 1,024
  characters). GPT-6 now runs on Mantle us-east-1 (controllers `luna6m`,
  `solm`), never at effort low. On the P1 gate arm GPT-6 Luna medium scored
  1.000 (8 of 8), +0.166 [+0.081, +0.249] over GPT-5.6 Luna, at 0.36 USD per
  episode.
- P3's pair, from a roster check on `levm3_1x` (`p3_design.md` Amendment 4):
  GPT-5.6 Luna weak (the only model off the ceiling) and GPT-6 Luna medium
  strong (level with GPT-6 Sol at 6 percent of its cost). P4 uses the same
  pair unless its own roster check says otherwise (`STATUS.md` "Next").
- GPT-6 prices are confirmed from published sources: OpenAI's list (Sol 2.00 /
  0.20 / 10.00, Luna 0.10 / 0.01 / 0.50, Astra 10 / 1 / 50 per Mtok), which
  Bedrock matches, plus OpenAI's documented 10 percent regional uplift
  (`model_roster.md`, `llm_pricing.py`).

**Mechanics results.**
- P2 closes with no model ordering at the 1x gate arm; Terra above Luna on
  `frontfog_1x` (+0.173 [+0.052, +0.302], n = 6) and dividing labor unprompted
  on `spec_1x` at `assigned64` (`p2_phaseB.md`).
- P3 (`p3_phaseB.md`): joint action orders the models (GPT-6 Luna 1.000,
  GPT-5.6 Luna 0.795; +0.205 [+0.120, +0.289]), but neither model repels
  much; they wait leviathans out. Messaging on `foglev_1x` helps neither model
  (GPT-5.6 Luna -0.005, GPT-6 Luna +0.044), though it is worth +0.17 to +0.26
  to the scripted team there.
- P4 (`p4_calibration.md`): `corrm3_1x` accepted at per-scientist K = 16 with
  the detector and oracle at the ceiling, so evidence latency is the gate
  readout; K = 24 passes the full rule a step off the ceiling and is the
  recommended model gate cadence. A3b not accepted as built.
- A3b's false messages will name a zone away from the station, and the cost
  rule becomes the value of ignoring the victim (owner delegated the call;
  `p4_design.md` section 18, WP7).
- Pass rules gain a working minimum effect in P3 and P4 (+0.03 for rally minus
  wait, +0.10 and +0.05 for corruption): a letter-of-the-rule pass at the
  ceiling (P3's candidate (b), +0.004) is not accepted.

**Harness and instrument.**
- On the paused and assigned clocks, a wait now returns only when every
  scientist's observation of the requested tick has arrived, failing loudly
  after 10 s; earlier runs could, under CPU load, read a teammate one tick
  stale. On the replay clock a scripted seat is billed 0, not its own compute
  time. Both are instrument notes in `agents.md`.
- The condition header is off from P3 on; the header bridge found no
  measurable change on the P1 fog and P2 thaw pairs (#298).

**Human seat and art.**
- Seat input acts on the gesture (click or right-click to move, action keys
  act at once, Shift queues, X cancels); the tool call shows on hover and in a
  log but never gates (`human_seat_design.md` section 20).
- Art is the default look (`--classic` keeps the analysis look); art v2 draws
  zones as places with a Kenney CC0 station and a follow and zoom camera.
  Generated imagery waits for a separate validation effort.

**Operations.**
- CI must stay green; check every run after a push (`CONTRIBUTING.md`). CI now
  cancels superseded runs, skips docs-only pushes, and runs a fast tier plus
  two sim-tier shards sized to the 2-core runners (about 8 minutes).
- Run files git does not hold are archived to S3 at the end of each paid
  batch (`run_archive.md`, `tools/archive_runs_s3.py`).
- The reboot moved off the first machine on 2026-09-26; `STATUS.md` has the
  resume steps.

### 11.10 The next milestone after the current reboot work: P6 pixel data

The owner added a replay-to-pixels and dataset-export mission on 2026-09-26.
It starts after the current P4 closeout, repository QA and repair, full arXiv
paper, commercial art pass and mixed human and model seat reach their clean
milestone. It comes before the older Tier C and other backlog work in this
document. It does not delay finishing or revising the current paper.

P6 turns recorded episodes into fog-safe, scientist-following frames, aligned
discrete actions, messages and full world-state ground truth in the current
official LeRobot dataset format. It also makes deterministic snapshot branches
with a null-pair control. The detailed sequence, source limits, schema choices
and acceptance checks are in `docs/reboot/pixel_dataset_roadmap.md`.

P6 is an offline export project. It changes neither simulation mechanics nor
live play. A model controller fed pixels instead of text is a feasibility
report only and needs separate owner approval before it is built or run.

### 11.11 Platform ambitions after P6

The owner added a longer-range platform roadmap on 2026-09-26. It starts
after the current milestone and P6, not during this turn. Its first shared
foundation is a plugin contract and a reusable certification library; a
cheap-to-full flagship ladder, generated held-out scenarios, standard agent
interfaces, broader world and social systems, human research tooling and
contributor paths follow in dependency order. `docs/reboot/platform_roadmap.md`
holds the stable item IDs, priorities, gates and corrected dependencies.
P6 is a bounded vertical slice of its rendering and data ambitions, not a
reason to delay P6 for a full kernel refactor. Open-core licensing and
governance remain future owner decisions.

### 11.12 Parallel platform start (owner, 2026-09-27)

The owner superseded the sequence in sections 11.10 and 11.11 for engineering
work. Start P6 exact replay and dataset preparation now alongside independent
platform work. Give the plugin and certification foundation first integration
priority; clock and cost provenance can advance independently. The remaining
novice Training playtest and commercial presentation work remain visible
release gates, but do not hold these engineering branches. Use isolated agent
worktrees and frequent, self-reviewed PRs into `reboot/manifesto`. This
amendment authorizes no paid campaign, pixel-observation controller, public
platform API or release claim beyond completed gates.

### 11.13 The reboot merged into main (2026-10-01; recorded 2026-10-02)

The reboot branch merged into `main` on 2026-10-01, and its last tip is kept
under the tag `archive/reboot-manifesto-20261001`. From then on `main` is the
integration branch: work is cut from the latest `main`, lands through PRs that
are squash-merged once CI is green, and the branch is deleted on merge. The
draft reboot PR, the `wip/` branch flow and the ancestor check that
earlier sections describe no longer apply. `CONTRIBUTING.md` holds the current
working rules, and `STATUS.md` is the current board. Earlier sections are left
as they were written.

## Sources

In-repository:
- `docs/research-motivation.md`
- `docs/rulebook.md`
- `docs/experiments/phase3_design.md`

Sibling repositories:
- `jeffreykentjr/brill_agent`: paper on branch `paper-2`, Thaw integration in
  `lib/brill_agent/benchmarks/thaw_bench.ex`
- `jeffreykentjr/byplay`: `docs/thaw-2d/revision/README.md`, `docs/architecture.md`

Bevy ecosystem, checked 2026-09-23:
- [Bevy 0.19 release notes](https://bevy.org/news/bevy-0-19/)
- [Migration guide 0.18 to 0.19](https://bevy.org/learn/migration-guides/0-18-to-0-19/)
- [bevy_brp_mcp](https://docs.rs/crate/bevy_brp_mcp/latest)
- [bevy_brp_extras](https://docs.rs/crate/bevy_brp_extras/latest)
- [Lightyear](https://github.com/cBournhonesque/lightyear)

Not yet verified against primary sources: MINDGAMES, Lying to Win, RogueAI, the CHI
PLAY Codenames study, and PUBG Ally. See the note at the end of section 8.

# Mechanic cards

The narrative cards are kept below; machine-readable development cards live in
`docs/reboot/certification/` and are rechecked by `tools/certify.py`. A working
implementation, a passed scripted comparison, and an evaluated benchmark task
are separate milestones. The [headless research program](headless_validation.md)
governs new admission and model confirmation. Historical runs do not bypass it.

Status reconciled on October 31, 2026 from the linked completed records:

| mechanic | completed evidence | next admission gap |
| --- | --- | --- |
| Messaging and shared coordination | The real channel has a scripted benefit with fog and leviathans; model channel effects were unresolved. Fog-only messaging failed its scripted benefit gate. See [channel calibration](p3_calibration.md) and [fog runs](p1_phaseB.md). | A calibrated communication task under the new clock, with uptake and subsequent work. Pings and shared-task tools need their own reference comparisons. |
| Limited sight | Condition-specific model contrast and a policy-specific full-map comparison on the seven-zone map. See [fog readouts](p1_readouts.md). | The source-location intervention was not run; no causal exploration explanation or completed ranking-stability check. |
| Depletion and thaw | Scripted tolerance curves and model runs, including a composite fog/front contrast. See [resource calibration](p2_phaseA.md) and [model runs](p2_phaseB.md). | New clock calibration; the old dense-command arms often reached the ceiling. Composite results do not identify one mechanic. |
| Specialization and different abilities | Separated-lane scripted crossover and sparse-command model behavior. See [role results](p2_phaseB.md). | No geography-matched one-knob twin; calibrate consequential allocation and heterogeneous abilities. |
| Team size | Two-to-four-scientist scripted curves; early scale legibility failed, but later GPT-6 modifier and four-scientist model runs did run. See the [model-run inventory](arxiv_run_inventory.md). | Separate aggregate command budget from per-scientist budget. No universal scale tolerance or model ranking is established. |
| Leviathans and joint action | Scripted rally/wait comparisons and model survival contrasts. See [fauna calibration](p3_calibration.md) and [model behavior](p3_phaseB.md). | The model contrast mainly concerned coping with a held station; coordinated repelling needs a consequential task and actual contributor attribution. |
| Stalkers and grazers | Working mechanics and effect tests; the stalker reference ladder failed its holding-policy gate. See [fauna calibration](p3_calibration.md). | Gated out of new model confirmation until competent observation-only references and a minimum effect pass. |
| Harmful teammate and quarantine | Overt and quiet model runs completed with a scripted victim. The quiet detections observed for Sol began after assimilation. See [detection results](p4_phaseB.md). | Covert-stage inference, infection-by-exposure evaluation, false-accuser model tests, scalar tolerance and ranking stability remain unperformed. |
| False broadcasts | Scripted sender-filter experiments ran, but the minimum-effect admission gate failed. See [misinformation calibration](p4_calibration.md). | Gated out. No paid false-broadcast arm ran. |
| Economy, research and ecology | Runnable examples and functional tests in the [episode guide](../../episodes/README.md), including construction, repair, storage, custom recipes, branches, hidden outcomes, weather, pollution, seasons and denizens. | Functional coverage does not supply difficulty calibration or model results. Each experimental family needs competent/naive references and its own admission gate. |

No task is newly admitted for primary measured-clock model confirmation merely
because an older fixed-delay card passed. The seven existing development cards
can reproduce their archived evidence without granting benchmark admission.

## Template

```markdown
# Card: <mechanic>

Status: draft | calibrated | evaluated | gated-out | retired
Owner:
Last amended: <date> (<reason>)

## 1. Definition
What the mechanic does, in two paragraphs a newcomer can follow.
Config fields that switch it on, with the value that means "off".
Simulator systems it runs in (file:line).

## 2. Random stream
Named substream (engine.md, "Named random substreams"). List every draw site.
If the mechanic draws nothing, say so and cite the reading.

## 3. Defects resolved before admission
Issue, fix commit, regression test.

## 4. Witness
Kind: exhaustive schedule | information-oracle | empirical.
Artifact: schedule file, or scripted controller plus its flag, plus the batch.
For information-oracle: the blind twin and the policy-specific information gap
with its interval, policy, scenario and command budget. This is not an inference
witness or a universal performance ceiling.
For empirical: seeds, survival distribution, and why no stronger witness exists.

## 5. Scripted tolerance
Command-gap sweep of the reactive baseline (and the oracle, where one exists).
The tolerance by the D8-v3 rule, from tolerances.csv. Name the policy, scenario,
shared/per-scientist budget and interpolation rule; do not attach a universal
scalar tolerance to the mechanic.

## 6. Discrimination
State the planned model contrast, primary readout and required precision.
Report the completed contrast and uncertainty, including a valid negative result.
Do not tune an evaluation task to force a positive model ordering.

## 7. Legibility probe
The prompt excerpt that describes the mechanic, the probe questions, and the
pass rate for each model on the roster. A model that cannot restate the rule is
not tested on it; it is reported as "rule not legible", which is a finding.

## 8. Error-survival check
For a mistake-cost result, pair competent teammates with seeded mistaken
teammates and report both. A ranking-stability result additionally needs at least
two controllers in both teammate conditions, with matched seeds and uncertainty.
Do not mark the ranking check complete from one controller's mistake cost.

## 9. Playtest note
One paragraph from a person who played it in thaw-viewer: did they understand it
within one episode, and what confused them.

## 10. Readouts
Trace-computed metrics this mechanic adds, with their definitions.

## 11. Admission and failure exit
Before calibration: primary outcome, practical minimum effect, uncertainty rule,
competent and naive reference policies, operating range and confirmation precision.
Allow one initial round and one documented redesign with fresh evaluation seeds.
A failed minimum-effect or witness gate ends model confirmation for this card;
record the failure as gated out, including the exact tested settings and results.

## 12. Observation-only inference witness
For any inference claim, identify the fact and decision deadline. A scripted
policy must derive it from permitted observations before the decision. Cover
hidden rules, branch properties, hidden outcomes and spoilage. Include ambiguous
controls. A privileged oracle cannot satisfy this requirement. If a fact cannot
be distinguished before commitment, test decisions under stated uncertainty
instead, with a separately calibrated question.
```

## Rules for filling a card

1. One mechanic per card. A composite condition (the full thaw front) gets its own
   card and is never used to identify a single axis.
2. Follow the construction rule. Certify with the clock stopped, measure tolerance,
   calibrate movement so the system under test lands inside the range, and confirm
   the economy did not move. Never inherit a calibration.
3. Every number on a card comes from the ledger or a committed summary. No numbers
   are typed by hand.
4. Calibrated means the legal completion, reference comparisons, predeclared
   minimum effect and applicable inference witness pass. Evaluated additionally
   requires the planned model experiment and reproducible readouts. A human
   playtest note does not substitute for experimental admission.
5. When a card changes after certification, add a dated amendment at the bottom
   that names the evidence.
6. A pass needs a practical minimum effect and a precision target fixed before
   the calibration sweep. Historical joint-action and harmful-teammate gates
   used explicit minimum effects; new cards justify their thresholds from the
   task and sample-size calculation rather than inheriting a ten-seed rule.
7. Each experimental row uses competent and naive scripted counterparts on the
   same seeds, clock policy, action interface, information boundary and budget
   scope. Engineering interfaces use behavioral/verifier tests rather than an
   artificial survival contrast.
8. Primary measured-clock model results require a sampled-latency control with
   frozen source pools, exact recorded charges and full team cost accounting.
   Stop failed calibration cards; a historical paid arm is not an exception.

The dated draft sections below preserve the original plans and results. Where
they differ from the new admission rules, the October 31 program above governs
future experiments; it does not relabel historical runs.

## Draft card: A1, decentralized control and messaging

Amended 2026-09-23 by `docs/reboot/p1_design.md` (the P1 spec, revised after the
coordinator's review): defects found by tracing the wire path, the fogged Tight
economy as the witness condition, the first run moved onto it at a matched
command gap, and the error-survival and legibility plans.

**Definition.** Each scientist is controlled by its own agent process, acting
concurrently on one clock. Agents can send typed messages, or a short capped note,
to teammates within comm range, paid from a per-agent bandwidth budget that refills
over time. Sending does not interrupt what the scientist is doing.

**Switches:**
- The runner's `--architecture per-agent` (built in P0; see `agents.md`) with
  `--messaging on` (planned, WP4 of the spec). The matrix cells carry the suffix
  `_peragentmsg`. Centralized runs have no channel. `--wake-on-message on|off`
  (default on with messaging) and, for the P1 gate, `--assigned-latency-ticks
  32` (a constant charge per command per scientist).
- The LLM tool list gains `send_message` with kinds `sighting`, `claim` and
  `note` (spec section 4.2).
- In the episode TOML:
  - `[agents.bandwidth] max`, `refill_per_tick`, and `refill_every_ticks`
    (default 1)
  - `params.comm_base_range`
  - relay structures, if building is also on

**Code sites** (`thaw-sim/src/systems/communication.rs` unless noted):

| function | line |
|---|---|
| `consume_actions` (where `SendMessage` enters, `input.rs`) | 22 |
| `min_route_center_distance` | 13 |
| `effective_comm_range` | 34 |
| `refill_bandwidth` | 54 |
| `consume_messages` (side-channel sends, charges, receipts) | 93 |
| `deliver_messages` | 158 |
| inbox drained into the observation (`output.rs`) | 390 |

The comm range is floored at the shortest route span (lines 13 to 50, #37 and #205)
after late-game range collapsed (#30).

**Payloads.** `thaw-protocol/src/types.rs` defines eight: `ResourceSighting`,
`ThreatAlert`, `PositionReport`, `RoleDeclaration`, `CoordinationRequest`,
`CoordinationAck`, `InventoryReport` and `Warning`, with fixed costs of 1 to 3
(`bandwidth_cost`, `types.rs:227`). Their string fields are unbounded and cost the
same at any length. The spec appends `Intent` (a claim on a zone and type) and
`Note` (free text), and charges string bytes beyond the first 16 at one unit per
started 16, with a 120-byte cap (protocol 0.7.0).

**Random stream.** Messaging draws nothing, and the planned changes add no draw.
False broadcasts belong to the corruption stream (card A3b).

**Defects to resolve first** (traced and probed in spec section 2.3; probe output
in `docs/reboot/p1_probes/msg_wire_probe.txt`):
- `SendMessage` is an action. It replaces the scientist's action buffer
  (`input.rs:93`), so a move stops where it is and an in-flight gather is
  cancelled, and the buffer is then reset to `Noop` (`communication.rs:343`).
  The probe froze a scientist 22 percent along a route.
- The sender gets `success` before the budget and range checks, which drop
  silently (`communication.rs:71`, `communication.rs:143`). There is no receipt.
- A delivered message is in one tick's observation only (`output.rs:347-362`),
  and the Python side keeps only the latest observation, so a controller that
  reads a later tick never sees it.
- One message per scientist per tick: later actions in the same tick overwrite
  the buffer. Eight sends in one tick delivered one.
- #146 removed the LLM tool. The old tool built a valid wire action; the
  defects above are why it could not work.
- Heuristic messaging (#11) went through the same action path and was removed in
  #151. `heuristic_common.py:168-175` keeps no-op stubs.
- `total_messages_sent` and `MessagesSentThisTick` count sends before the budget
  check (`communication.rs:327-328`). The spec splits attempted, charged and
  delivered counts.
- Tests to write (WP1, WP4): a scientist keeps moving and gathering while it
  sends; budget and `too_long` receipts; out-of-range receipts; the attempted,
  charged and delivered counts; receipts absent from snapshots; the tick on which
  a message is delivered and rendered, in the sim and in the runner; wire bytes
  unchanged for runs without messages; an end-to-end smoke test in
  `tools/smoke_test.py`.

**Witness.** The exhaustive schedule of `econ_m133_b50_1x` certifies the economy
of every fogged member (spec section 3). The messaging witness is
`heuristic_comms`, the blind memory heuristic plus claims and sightings over the
real channel, against `heuristic_mem`, the same heuristic silent, on
`fog_r60_1x`. `heuristic_shared` (one free team memory) is the ceiling. Under full
vision (`fog_open_1x`) the channel should add nothing, and that control is run.
The probe numbers for the shared ceiling are in spec section 3.4, from
`docs/reboot/p1_probes/res9.jsonl`.

**Scripted witness result (P1 phase A v2, 2026-09-23, 30 seeds; `p1_phaseA.md`).**
On `fog_r60_1x` the scripted channel does not beat silent memory:

| cadence | comms minus mem |
|---|---|
| per-scientist K = 32 | +0.002 [-0.026, +0.030] |
| global K = 16 | -0.000 [-0.027, +0.025] |

Free shared memory does beat silent memory, so the fog gap is recoverable in
principle. The channel falls short of that. Claims remove duplicate trips
entirely, but sightings do not redirect moves: uptake sits at the placebo rate.
The channel also gives less early map coverage than shared memory. Under full
vision the channel adds nothing, on every seed.

The error-survival pairing at a mistake rate of 0.03 shows no difference under
either mistake schedule.

**First run:** Luna per agent with messaging on `fog_r60_1x` at the nominally
matched charge (32 ticks per command per scientist, team target 16), 20 seeds,
with the same arm on `fog_open_1x` as the full-vision control, then the
descriptive arms at the same cadence: per-agent silent, messaging with wake off,
and one scripted seat, competent and mistaken (spec section 9, B1 and B3). The
earlier plan ran this on the Tight economy under full vision, where a channel
carries nothing a teammate cannot already see.

**Error-survival check.** Scripted: `heuristic_comms` and `heuristic_mem`, each
with a competent teammate and with scientist 1 replacing a share of its
decisions (0.03, and 0.1 as a stress point) by a move to a random zone, drawn per
tick from the seed (`--mistake-schedule tick`) so diverging trajectories face the
same mistake times. LLM:
Luna controls scientist 0 with a scripted `heuristic_comms` teammate, competent
and mistaken (spec section 5).

**Legibility probe.** Eight questions on costs, refill, the range rule, receipt
statuses, what fog hides, the memory affordance and the delivery tick, with a
fixed checker; a model passes with 7 of 8 in each of 2 repetitions, and a model
that fails is not run on the gate (spec section 9).

**Readouts** (spec section 6):
- messages per episode, by kind and receipt status
- bandwidth utilization and the share of ticks at zero budget
- message uptake within 120 ticks, beside a placebo rate
- wakes by message per episode and what they cut short
- duplicate trips to the same zone for the same type


**Status (2026-09-24).** The channel works end to end.

- **Scripted witness (phase A v2).** Messaging does not raise survival on the
  fogged Tight economy. Claims remove duplicate trips, and uptake stays at the
  placebo rate.
- **Luna (B3, descriptive).** Messaging does not help either:

  | arm | mean survival |
  |---|---|
  | messaging, wake on | 0.854 |
  | silent | 0.900 |
  | messaging, wake off | 0.930 |

  The intervals overlap.
- **Error survival.** With a scripted teammate at mistake rate 0.03, the
  observed means were 0.901 and 0.885. This small sample does not establish
  that mistakes have no effect or that controller rankings are stable.
- **What A1 still needs.**
  - A condition where the channel carries information a teammate cannot get
    otherwise. Candidates are a longer command gap, a map where scientists rarely
    meet, or fauna threats (P3).
  - A model arm with a clear messaging gain.

  Until then, card A1 is certified as a working mechanic with no demonstrated
  discrimination.

**Readout evidence (2026-09-24, `p1_readouts.md`).** The gate-run readouts are
done, from the B1, B2 and B3 traces with no paid calls (outputs in
`rebuttal/runs/reboot_p1_readouts_v1`). Messaging does not change what the
models do:

- **Uptake.** Sightings are taken up at the placebo rate: Luna 1 of 18
  (placebo 0.077), Terra 0 of 17 (placebo 0.062). Claim uptake cannot be read
  on this map, because its placebo is 0.89 to 1.00.
- **Duplicate trips.** Luna's duplicate trips do not fall with the channel:
  0.084 with messaging against 0.107 silent, a difference of -0.026
  [-0.075, +0.024]. A scripted teammate that claims does cut them, to 0.024.
- **What Luna sends.** Mostly notes about power emergencies: 157 of 196 send
  turns, 82 of them made with the power buffer below 10.
- **Wakes.** 7.5 per episode. 71 percent end with the model waiting again, and
  only 3 of 151 replaced an action in flight.
- **Wake on and wake off** differ only through how often the team found zone 4
  (see card A2). Survival given that outcome is the same.

**Amendment (2026-09-25, `p3_design.md` sections 6.3 and 18,
`p3_calibration.md` section 5): the channel under threat.** P1's open item, a
condition where the channel carries information a teammate cannot get
otherwise, is `foglev_1x`: B3b's member `levm3_1x` at perception range 60
(noise range 10000), three scientists, two leviathans drawn per seed in zone
0, the station zone. At range 60 a scientist sees the station zone only from
inside it or the first stretch of a route out of it, and a repel needs all
three scientists inside one window, so a silent team learns of a leviathan by
walking into it and cannot recruit. The comm range stays 200, which reaches
every zone from zone 0.

- **Twins.** `fogm3_1x` (the same fogged map without leviathans) separates the
  channel's value on the map from its value against the leviathan;
  `levm3_1x` (full vision) shows the gap is about information.
- **Scripted teams** (v1-based, P1's fog memory): `heuristic_avoid_mem` and
  `heuristic_rally_mem` (silent), `heuristic_rally_comms` (the real channel,
  with the typed `FaunaAlert` and `Rally` messages of protocol 0.8.0), and
  `heuristic_rally_shared` (free shared memory, the ceiling).
- **Pass rule.** At one declared cadence the comms team beats each silent team
  on `foglev_1x` with an interval above zero (30 seeds, paired), and its gain
  over the silent rally team on `fogm3_1x` is smaller.
- **Result: passes.** At per-scientist K = 16, comms minus avoid-with-memory is
  +0.256 [+0.196, +0.313] and comms minus rally-with-memory +0.174 [+0.104,
  +0.245] on `foglev_1x`; on `fogm3_1x` comms minus rally-with-memory is
  +0.003 [+0.000, +0.009]. The comms team (0.728) is within 0.01 of the
  shared-memory ceiling (0.738). At global K = 16 the rule passes too, but the
  channel is worth +0.164 on `fogm3_1x` alone there, so per-scientist K = 16 is
  the cadence that isolates the leviathan.
- **Model run (P3 phase B).** Luna per agent on `foglev_1x`,
  messaging with wake on against silent, 10 seeds each on the same seeds,
  paired (the world differs by seed here), header off. The readout that
  matters is rally uptake: the share of `Rally` or `FaunaAlert` receipts
  after which the recipient moves toward the named zone within 120 ticks,
  beside a placebo rate. The [completed results](p3_phaseB.md) are specific
  to this held-station task; the forked alert analysis in
  [the trigger record](fork_resume.md#the-trigger) gives the attribution limits.
- **Legibility** (checker `tools/experiments/legibility_sets_p3.py`, answers
  computed from the config): whether a scientist in zone 1 sees a leviathan in
  zone 0, whether a message from zone 0 reaches zone 1, what `FaunaAlert` and
  `Rally` cost, and whether a scientist 150 route units away can make a named
  rendezvous.

## Draft card: A2, fog of war

Amended 2026-09-23 by `docs/reboot/p1_design.md` (revised after the
coordinator's review): the random-stream paragraph was wrong, the fogged
condition is chosen, every LLM surface that leaks is listed, noise is separated
from visibility, and the witness cadences are pre-declared.

**Definition.** Each agent observes only zones, nodes, agents and fauna within
`agents.perception_range` of its position. The value that means "off" is `10000.0`.
Power failure reduces perception to 0.75 of the range (`simulation.rs:4231-4240`).
Base status is not fogged.

**Code sites.** The perception filter in `export_observations`
(`thaw-sim/src/systems/output.rs:67`), which scales range by the power status at
line 385 and filters zones, routes, agents and nodes from line 443. The knob is
`AgentConfig.perception_range` (`thaw-sim/src/config/mod.rs:116`). Perception
affects observations only: `tick_fauna` queries `PerceptionRange` but never reads
it (`simulation.rs:4327`, `4830-4867`). The spec adds
`agents.perception_noise_range` (absent means equal to `perception_range`, so
every existing value is unchanged); fogged members set it to 10000 so that fog
changes coverage, not estimate noise.

**Random stream.** `perception`. The draw sites at `output.rs:502` and `553` are
estimate noise on every observation, not corruption draws; P0 moved them to the
`perception` stream (`docs/reboot/determinism_audit_2026_09_23.md`). Fog changes
how many of them happen, because only nodes in range draw, so a fogged run's
perception stream sits at a different position from its full-vision twin's. P1
leaves that as it is. Together with the saved `PerceptionRange` component
(`snapshot.rs:397`), it means fogged snapshot hashes differ from full-vision ones
by design; economy invariance is claimed on the metrics and score hashes only
(spec section 7).

**Defects to resolve first.**
- The 150-unit radius hid most nodes at the start on compact maps (#146). The
  cause was the missing memory, not the map: with a last-seen memory the
  lane-assigned heuristic plays the Tight economy map under fog and still shows a
  clear oracle gap (spec section 3.4). P1 fogs that map; a map built for fog
  (`fog_a`, spec section 3.3) is kept in reserve.
- The LLM surface leaks the hidden map and teammates' state: the NODE DIRECTORY
  in the initial prompt (`observation.py:1351`), the `team` block
  (`observation.py:885`), the compaction record (`build_state_snapshot`,
  `llm_agent.py:1079-1173`, sent at `llm_agent.py:4035`), the command log
  (`server.py:618-620`), the commanded targets (`server.py:591-597`), and the text
  renders in the action result, clock result, `observe` and terminal output
  (`server.py:1396`, `1608`, `1659`, `990`). Under fog every one is filtered to
  the scientist's own view plus its `known_nodes`, and a test renders every
  surface of a fogged per-agent run (spec section 4.3).
- There is no memory affordance. The spec adds `known_nodes` and `unseen_zones`
  to every fogged observation.

**Witness.** Information-oracle. `heuristic_mem` (the lane-assigned reactive
heuristic with a last-seen memory and nearest-first exploration) on
`fog_open_1x` is the oracle, and the same controller on `fog_r60_1x` is the blind
twin. The cadences are pre-declared: global K = 16 and per-scientist K = 32
(the scripted match for the per-agent LLM gate). The exhaustive schedule still
certifies the economy because the DP plans with full information, and its replay
gives the same world at every range. First probe numbers are in spec sections
3.4 and 9.1, from `docs/reboot/p1_probes/`.

**First run:** a scripted sweep of `perception_range` in {60, 100, 140, 10000} on
the Tight economy over the K grid, then Luna per agent with and without messaging
on `fog_r60_1x`.

**Readouts** (spec section 6):
- map coverage over time and discovery time
- revisit efficiency and dry arrivals
- oracle gap, seed-paired, and the tolerance shift
- ticks from a node's first sighting by any agent to its first gather


**Status (2026-09-24): card fields 1 to 8 filled; field 9 (playtest) open.**
Evidence is in `p1_phaseA.md`, `p1_phaseB.md`, `p1_arm_check.md` and
`witness/fog_p1.json`.

1. **Definition.** `agents.perception_range` 60 on the Tight economy
   (`fog_r60_1x`), with `perception_noise_range` 10000 so that fog changes
   coverage and not estimate noise.
2. **Random stream.** Fog draws only `perception`. At range 60 a scientist may see
   no node for long stretches, so the stream can stay unused.
3. **Defects.** Every leaking LLM surface is filtered per scientist and
   leak-tested (WP4).
4. **Witness.** Economy invariance: all four fog members match
   `econ_m133_b50_1x`'s metrics and score hashes. An information-oracle witness
   (the heuristic with full vision) holds by D8-v3 at both declared cadences.
5. **Scripted tolerance.** The blind team's tolerance is 19.6 global and 28.7 per
   scientist, against the oracle's 25.0 and 37.1. The oracle gap is +0.114
   [+0.085, +0.141] at per-scientist K = 32 (30 seeds).
6. **Discrimination.** On FOGR60 at the gate arm, Terra is 1.000 (n = 9) and Luna
   0.854 [0.796, 0.912] (n = 20). The intervals do not overlap. Both models are
   1.000 under full vision on the same arm, so the ordering is attributed to fog.
   The gate arm is `assigned16`, chosen on Luna's full-vision play under
   Amendment 1.
7. **Legibility.** Luna and Terra pass, 8 of 8 in each of 2 repetitions.
8. **Error survival.** Scripted: at a mistake rate of 0.03 the channel and silent
   teams do not differ under either schedule. The LLM seat pairing is in B3 and
   pending.

Limits: one condition, one arm and two models at reasoning effort low. Terra sits
at the ceiling on both conditions, so this does not measure Terra's fog cost.

**Readout evidence (2026-09-24, `p1_readouts.md`).** In the traces, fog's cost
to Luna is one discovery: the zone 4 CryoCrystal node, which sits out of view
past zone 3 and is the only way to hold power.

- **Gate arm.** Every one of the 9 wins found zone 4, and 10 of the 11 losses
  never saw it. Survival is 0.981 when zone 4 is seen by tick 12000 (n = 10)
  and 0.726 when it is not (n = 10).
- **Wins against losses.**
  - Losses gather 23.9 [20.2, 27.1] fewer CryoCrystal at zone 4 per episode.
  - Their power is offline 800 [515, 1063] ticks longer.
  - Coverage by tick 1000 to 4000 does not differ: losses explore as much,
    but walk to the locked zones 5 and 6 instead of past zone 3.
- **Terra fogged** finds zone 4 in 9 of 9 episodes and gathers there as much as
  under full vision (31.3 against 32.3 per episode). Its coverage at tick 2000
  is 0.129 [0.063, 0.191] higher than Luna's, and it commands more often
  (per-scientist gap 76.8 against 94.4 ticks).
- **With full vision** Luna gathers at zone 4 in all 10 episodes.
- **Readout gap.** `dry_arrivals` and `revisit_efficiency` are uninformative on
  nonblocking LLM traces. The metrics log keeps the last action type after
  arrival, so an arrive-and-leave visit never registers. `p1_readouts.md`
  reports empty visits from positions instead.

## Draft card: B1a, depletion (a scheduled plague)

From `p2_design.md` section 4.1, with its decisions and Amendment 2; results in
`p2_wp1/README.md`, `p2_phaseA.md` and `p2_phaseB.md`.

**Definition.** At a fixed tick the node the team relies on for one lane
collapses: its stock goes to 0 and it never regrows, so the lane must be
supplied from farther away. The collapse tick is not published anywhere the
team can read before it happens. A model sees the node's quantity and regen
rate fall to 0, and a disaster entry in its observation's events on the tick
it fires. A finite stock cannot carry the axis: one finite node does not bind
on either economy, and by mass balance removing stock only lowers the
planner's margin (`p2_design.md` section 3.2). The cost has to come from time.

**Switch.** One `[[disasters]]` entry: an `at_tick` `plague` on `cryo_crystal`
in zone 3 with `convert_to_xenoflora = false`. "Off" is no entry.

**Member.** `deplete_1x` = `econ_m133_b50_1x` plus the plague at tick 12000,
the tick the pre-declared rule accepted. A tick was eligible when its DP
certified with `verified_min` at least 5 and its replay won; the largest v1
cost at per-scientist K = 32 among eligible ticks was accepted because its
interval is above zero and the twin holds. Twin: `econ_m133_b50_1x`. Loose
reference: `nonstat_1x` against `level0_1x`, which is certified but does not
bind.

**Code sites** (line numbers at the spec's commit): `tick_disasters`
(`simulation.rs:5577`); the plague effect (`simulation.rs:5750-5772`) sets the
node's quantity and regen rate to 0; `tick_resources` recomputes
accessibility on the next tick (`simulation.rs:3345`). No sim change was
needed.

**Random stream.** None. The `AtTick` trigger and the plague with
`convert_to_xenoflora = false` draw nothing, so the member's streams match the
twin's draw for draw.

**Defects.**
- The gathered node was not a trace field. `gather_node_id` is now on every
  LLM step row that dispatches a gather (WP3).
- The prompt did not say that a node at regen rate 0 stays empty. Amendment 2
  adds a node-regrowth line, rendered only on configs with a plague
  (`--node-regrowth-rule auto`), so the member and the plain twin also differ
  by that line. B1a's model contrast therefore uses a declared twin variant
  that carries the line (`--node-regrowth-rule on`, condition suffix
  `regrow`).

**Witness.** Exhaustive schedule: the DP plans with the plague and certifies
the member (`verified_min` 16.42, search complete), and `dp_replay` at K = 1
wins. The DP is also the information oracle: it knows the collapse tick and
plans the switch to zone 4 in advance. Witness reference
`witness/p2_axes.json`.

**Scripted tolerance** (`p2_phaseA.md`, 30 seeds). The plague costs v1 +0.069
[+0.038, +0.104] at per-scientist K = 32 and v2 only +0.011, because v2's power
seat already spreads its trips. At global K = 16 the v1 cost is +0.007
[+0.001, +0.015] (`p2_wp1/README.md`). The axis is narrow.

**Discrimination** (`p2_phaseB.md`, B1). Luna at the gate arm, 10 seeds:
`deplete_1x` 0.984 [0.955, 1.000] against the twin with the regrowth line at
1.000, a plague cost of +0.016 [0.000, +0.045]. The regrowth line alone moves
the twin by 0.000 on every seed. Luna is at the ceiling, so Terra did not run
(`p2_design.md` section 7). The next harder member, an earlier plague tick,
needs a new config and certificate and is left to a later amendment.

**Legibility.** Luna failed the set at first because the rules text did not
state node regrowth. After Amendment 2 it passes at both hint settings. Terra
passes.

**Error survival** (`p2_phaseA.md`, A3). A mistaken scientist (rate 0.03,
tick schedule) costs every P2 member with slack +0.08 to +0.24 at the
declared cadences.

**Readouts.** The collapse tick and each scientist's first dispatch that
shows it knows; reassignment lag to the first zone 4 cryo gather, against
the DP's own switch; dry dispatches after the collapse; the power lane's
share of productive dispatches before and after. On Luna's runs a scientist
reaches a zone 4 cryo gather a median 580 ticks after the collapse, about
1,630 ticks earlier than the DP's planned switch, with no dry trips.

**Status.** A working condition with no model discrimination at the gate arm.
Every Luna result ran with the condition header on.

## Draft card: B1b, the thaw front (composite capstone)

From `p2_design.md` section 4.2; results in `p2_phaseA.md` and `p2_phaseB.md`.
A composite: it is reported as one condition and never used to identify a
single axis (rule 1).

**Definition.** Every zone thaws on one clock. Drains rise with mean thaw (x
1.0 to x 1.485), gated nodes open (zone 5 at tick 11112, zone 6 at 13004), and
contamination grows with the outpost's biosphere while the biofilter is down.
Comm interference is inert with messaging off. Route cost from thaw is
computed and never read (`TraversalCost`, left unwired by decision 6). Fauna
and corruption are off and join by dated amendments after P3 and P4.

**Member.** `thaw_econ133_1x`, unchanged (DP-certified, `dp_min` 16.40). Twin:
`econ_m133_b50_1x`. Harder composite member: `frontfog_1x`, the thaw ramp on
`fog_r60_1x` with the fog messaging budget.

**Code sites** (at the spec's commit): drain ramp `simulation.rs:4170`,
unlocks `simulation.rs:3345`, contamination `simulation.rs:4248`.

**Random stream.** None. The thaw systems draw nothing, and the fauna stream
stays unused while spawn thresholds are 999 and the leviathan chance is 0.

**Defects.** The prompt's "Drain rises up to 1.5x as thaw progresses" sits on
every condition and is kept for comparability (decision 11). The unlocks are
announced, which is recorded as a property of the composite. The sim emits no
unlock event; the metrics log and the spectator frame show it.

**Witness.** Exhaustive schedule (committed). `frontfog_1x` uses a byte copy
of `thaw_econ133_1x`'s schedule, and its economy hashes equal the member's
(`witness/p2_axes.json`).

**Scripted tolerance** (`p2_phaseA.md`). The strongest single P2 axis. The v1
front cost is +0.151 [+0.114, +0.187] at global K = 16 and +0.217 [+0.195,
+0.238] at per-scientist K = 32, and v1's tolerance drops from 21.6 to 14.6
(global) and from 33.7 to 20.8 (per scientist). Fog on top of the front costs
a further +0.19 to +0.22 for the memory and the messaging teams, against fog
alone.

**Discrimination** (`p2_phaseB.md`). At the gate arm Luna is 0.984 [0.953,
1.000] against the control's 1.000, a front cost of +0.016 [0.000, +0.047].
Terra was assigned this card in advance, but Luna is at the ceiling, so Terra
did not run. On `frontfog_1x` (the P1 fog instrument, 40k, header on) Luna is
0.783 [0.674, 0.892] against 0.868 on `fog_r60_1x`, a front cost of +0.085
[-0.044, +0.205] unpaired: off the ceiling, and not separable from zero at 10
seeds. Terra on `frontfog_1x` is P2 Amendment 4 (in flight, `STATUS.md`).

**Condition header.** The header bridge found that removing the condition
line changes the thaw-front gap by -0.015 [-0.047, +0.003] (`p2_phaseB.md`).

**Legibility.** Luna and Terra pass at both hint settings.

**Error survival** (`p2_phaseA.md`). At per-scientist K = 32 the front costs
less with a mistaken scientist (-0.103), because the mistaken team already
loses much of what the front would take.

**Readouts.** Unlock uptake (Luna: a median 1,018 ticks from an unlock to the
first gather there; 40 percent of late-game supply from unlocked nodes),
deposits by thaw phase against the drain multiplier, the lowest buffer per
phase, and for `frontfog_1x` the fog readouts plus messages after the
outpost's interference peaks.

**Status.** A working condition with no model discrimination at the gate arm.
`frontfog_1x` is where a Terra comparison could discriminate.

## Draft card: B2a, specialization

From `p2_design.md` section 4.3 and Amendment 1 item 7; results in
`p2_phaseA.md` and `p2_phaseB.md`.

**Definition.** A map whose lanes sit in separate clusters: thermal and
biofilter in the west, power alone in the east, about 250 to 270 units away.
A team that keeps each scientist on one side avoids crossings; a team whose
scientists both chase the lowest lane pays for them. "Off" has no
single-config meaning, since the axis is the geography. Systems: movement
along routes (`apply_movement`, `simulation.rs:450` at the spec's commit).

**Member.** `spec_1x`, unchanged (`dp_min` 12.77). No control twin. Its
economy differs from the shared control (static load 1.31 against 1.07,
buffers 100 against 50), so the gate arm was also checked on `level0_1x`, its
economy family (3 of 3 seeds at 1.000).

**Random stream.** None.

**Defects.** The P1 prompt told the team to divide labor. Decision 3 removed
that sentence from every P2 gate arm (`--division-hint off`) and runs it as a
descriptive arm. The remaining sentence "Prioritize the subsystem with the
shortest runway" leans toward v1; it is recorded, not edited.

**Witness.** Exhaustive schedule (committed) and the scripted crossover of v2
(static lane division) against v1.

**Scripted tolerance and crossover** (`p2_phaseA.md`). Both halves pass: no
difference at dense commands (both at the ceiling), and a division advantage
for v2 at sparse commands (+0.070 at global K = 24, +0.333 at K = 32; per
scientist from K = 48, and +0.222 [+0.186, +0.258] at per-scientist K = 64,
where v1's median is 0.513). Verdict, the manifesto's P2 gate item: "division
advantage at sparse commands; the crossover's dense half is absent or at the
ceiling".

**Discrimination** (`p2_phaseB.md`). At the gate arm (`assigned16`) Luna is
0.996 [0.989, 1.000]: division is not needed at that cadence. The hint does
not help (-0.067 [-0.211, +0.007]), and neither does a scripted v2 power seat
(-0.013 [-0.033, +0.007]). At the sparser arm `assigned64` two Luna
scientists reach 0.526 [0.445, 0.613] with no wins. A scripted v2 power
teammate raises the team to 0.618 (+0.091 [0.000, +0.178]), and Luna then
works the west lanes unprompted (its power share falls to 0.06). Told to
divide, two Luna scientists do not (+0.064 [-0.039, +0.164]; division score
0.16 against 0.22). Terra did not run in phase B; Terra at `assigned64` is P2
Amendment 4 (in flight).

**Legibility.** Luna and Terra pass at both hint settings.

**Error survival.** A mistaken scripted power seat (rate 0.03, tick schedule)
costs Luna's team 0.233 [0.033, 0.465] against the competent seat at
`assigned16`, and 0.190 [0.080, 0.300] at `assigned64`. Luna does not cover
for a teammate who wanders off power.

**Readouts.** Division score and lane-assignment error against the DP's
per-round assignment, crossings per scientist per 1000 ticks, and per-lane
supply rate.

**Status.** A working condition at the gate arm. `assigned64` is the arm where
a stronger model's division readouts could attribute an ordering to the axis.

## Draft card: B2b, scale

From `p2_design.md` section 4.4; results in `p2_wp1/README.md`,
`p2_phaseA.md` and `p2_phaseB.md`.

**Definition.** N scientists instead of two, each controlled by its own
agent, with load, runway and processing capacity per scientist held fixed.
What grows with N is each scientist's load of reading and planning around its
teammates. Switch: `agents.count`, with drains, node supply, buffers and
processing slots scaled by N / 2.

**Members.** A matched ladder built by `tools/levels/p2_axis_configs.py`:
`scalem3_1x` (N = 3, `verified_min` 24.64) and `scalem4_1x` (N = 4, 32.85),
with `econ_m133_b50_1x` as N = 2. Static load per scientist is 0.535 at every
N, and the do-nothing loss tick is 4011. `scale4_1x` (four scientists on L0's
load) stays as the over-provisioned loose reference.

**Code sites.** Every per-agent system. The outpost's processing-slot gate
(`simulation.rs:3812-3829` at the spec's commit) is the one hard contention
point.

**Random stream.** None.

**Defects.** `division_of_labor` now averages over pairs. Effective agents is
the inverse Simpson index of productive dispatch shares, with busy fraction
beside it (decision 7). The prompt did not give the slot count or say that a
busy outpost refuses a process; Amendment 2 adds that line on teams of more
than two scientists.

**Witness.** Exhaustive schedules for both members, each replaying with no
overrun (`witness/p2_axes.json`), and v1 across 30 seeds.

**Scripted tolerance** (`p2_phaseA.md`). Every member holds under v1 at
per-scientist K = 16 (1.000). Scale costs coordination only under a shared
command budget: v1's global tolerance falls from 21.6 (N = 2) to 17.4 (N = 3)
and 12.7 (N = 4), while per scientist it stays near 34 to 36. The scale cost
N = 2 minus N = 4 is +0.163 [+0.145, +0.180] at global K = 16 and about zero
per scientist. v2 never holds at N = 3 or 4, so v1 is the reference.

**Discrimination.** None. Luna failed the scale legibility set with the hint
off, even after Amendment 2 completed the rules text (two misreadings of
answers the text states), so at the gate arm the card is "rule not legible"
for Luna and has no model run. Terra passes the fixed set.

**Error survival** (`p2_phaseA.md`). A fourth scientist absorbs a mistaken
teammate: the mistake's interaction on `scalem4_1x` is -0.056 [-0.085,
-0.027] (v1, global K = 16) and -0.095 [-0.134, -0.053] (per-scientist
K = 32).

**Readouts.** Effective agents and busy fraction, processing contention,
duplicate trips, division score over pairs, and lane coverage.

**Status.** The original scale gate had no Luna model run after its legibility
failure. Later modifier and four-scientist model runs are separate results;
see [the four-scientist setup](four_scientist_setup.md) and the
[model-run inventory](arxiv_run_inventory.md). They do not establish a
general team-size ranking.

## Draft card: B3b, joint action (the leviathan)

From `p3_design.md` section 6.1 as amended by section 18 (Amendment 1);
results in `p3_calibration.md` sections 2 and 4.

**Definition.** A leviathan arrives in zone 0, the station zone, where every
route but 1-2 meets and all processing, depositing and energy regeneration
happen. While it stays, anyone standing in zone 0 loses 0.333 energy per tick
against 0.146 of regeneration. It leaves after its stay (1800 ticks), or at
once when all three scientists each complete a 30-tick repel with the three
completions inside 120 ticks. The team chooses between working around it and
dropping what it is doing to converge together. What binds is energy, not the
window: a scientist camping in the zone runs dry in about 280 ticks, while
scientists can be up to about 370 ticks apart for zone 0, so the card measures
arrival spread under an energy budget.

**Switch.** `[fauna] natural_spawns = false` plus a `[fauna.schedule_draw]`
block (the direct trigger of `p3_design.md` section 5): arrival ticks drawn
once per seed at startup from the `fauna` stream, without rejection. "Off" is
no schedule. The schedule is world truth: it reaches the spectator header and
`thaw-sim --print-fauna-schedule`, never a controller.

**Member.** `levm3_1x` = `scalem3_1x` + `natural_spawns = false` + two
leviathans in zone 0, arrivals in [2000, 14000], `min_gap` 2000, stay 1800,
declared at per-scientist K = 16. Twin: `scalem3_1x`.

**Code sites** (at the spec's commit): `tick_fauna` (spawn, damage,
countdown, `simulation.rs:4285`) and `apply_repel` (`simulation.rs:4959`).

**Random stream.** `fauna`. The schedule draw at startup is the only draw:
scheduled spawns are placed without drawing, leviathans do not wander, and no
grazer or stalker exists. The other streams equal the twin's draw for draw
under a fixed action script (a test).

**Defects resolved** (`p3_design.md` section 4, WP1, each with a test):
#120 (fauna `CurrentZone`), the repel fixes D6 (a repeat repel replaces the
scientist's entry), D14 (a repel that completes after the leviathan left
fails), D15 (`can_repel` reads the occupied zone), D7 (repel and departure
events), D8 (repel tests), D9 (the live leviathan cap), D10 (fauna text
rendered from the config; fauna-off prompts byte-identical), D11 (fauna in
the JSON observation). Departure time and repel progress are shown to anyone
who sees the leviathan (decision 3); future arrivals stay hidden.

**Witness.** Information-oracle and empirical. The twin is DP-certified
(`verified_min` 24.64); the DP has no fauna model, so the witness replays the
twin's schedule (`witness.py --replay-schedule-of`, reference
`witness/p3_fauna.json`). Scripted teams, v1-based: W (`heuristic_avoid`,
never repels), R (`heuristic_rally`, rallies all three on a sighting at a
rendezvous computed from common knowledge) and O (`heuristic_rally_oracle`,
reads the schedule). O is the oracle that chooses per leviathan: per seed, the
best of W and every oracle plan (`--oracle-plan`).

**The rule and its result.** A rung is accepted when the twin holds, O holds
(median at least 0.9), the wait-out cost (twin minus W) has an interval above
zero, and R minus W has an interval above zero and is at least +0.03 (rule 6).
The spec's ladder (zone 3, per-scientist K = 32, stays 900 to 7200) had no
holding witness: every rally took the whole three-scientist economy off its
loops. In the redesign round, zone 0 at per-scientist K = 16, stay 1800
passed: twin 1.000 (30 of 30 at the horizon), choosing oracle 1.000 (the
oracle that always rallies also 1.000), W 0.661, R 0.822, wait-out cost +0.339
[+0.266, +0.419], R minus W +0.161 [+0.094, +0.240]. A zone 3 candidate at
K = 16 had passed the original rule's letter at +0.004 and was not accepted.

**Scripted tolerance.** W, R, O and v1 on member and twin over the K grids of
`p3_design.md` section 6.1; the joint-action value against K is the card's
curve.

**Discrimination (P3 phase B).** Luna on the member at the gate
arm against its twin, paired by seed (the world differs by seed here), header
off, 40k (`STATUS.md` "Next"). The joint-action cost for a model is twin minus
member. The [completed model results](p3_phaseB.md) compare performance on
this held-station scenario; they do not establish that the models performed
coordinated repels.

**Legibility** (`tools/experiments/legibility_sets_p3.py`, answers from the
config): how many scientists and within how many ticks; how long a repel
takes and when it counts; a worked window example; energy lost in the zone;
what `departs_in_ticks` means; travel time from zone 1 to zone 0.

**Error survival.** Scripted: R and O with one scientist mistaken at 0.03
(tick schedule), and R with a deaf teammate that ignores rallies. If R deaf is
no better than W, the axis rewards a controller for teammates who show up.
LLM (phase B): a Luna seat beside two scripted `rally` seats, competent and
mistaken.

**Readouts** (WP5, from `--fauna-log`): arrivals, departures and repels with
blocked ticks; per arrival, first sighting, first move toward the zone, first
repel and rally latency; arrival spread and energy lost while waiting; wasted
repels; dry trips; power-lane share around each block.

**Status.** The scripted witness and model runs completed for this setting.
Coordinated model repelling remains unestablished. A later
[scripted coordination screen](../../rebuttal/runs/arxiv_repel_coordination_20261103/RESULTS.md)
tests actual contributors but does not establish model performance.

## Draft card: B3a, threat response (stalkers)

From `p3_design.md` section 6.2; results in `p3_calibration.md` section 3.

**Definition.** Stalkers den in zones the team uses. A stalker lurks near its
zone and hunts a scientist that has stood still in its zone for
`stalker_stationary_threshold` ticks, strikes for `stalker_strike_damage`
energy, then retreats for `stalker_retreat_ticks` (default 120) to its lurk
point. It gives up on a scientist that keeps moving for 15 ticks, backs off
when two scientists stand in its zone, and does not follow onto routes. A team
that does not notice loses energy, becomes exhausted and slows down.

**Switch.** `[[fauna.schedule]]` stalker entries with `natural_spawns =
false`. "Off" is no entry.

**Member.** `stkm2_1x` = `econ_m133_b50_1x` + one stalker in zone 3 and one in
zone 1 from tick 1, threshold 45, damage 40. Twin: `econ_m133_b50_1x`.

**Random stream.** None: scheduled stalkers, their behavior and their
strikes draw nothing (only grazer wandering and natural spawns draw). A test
asserts the fauna stream is unused over a full episode.

**Defects resolved** (WP1): D1 (#120), D2 (no strikes on routes), D3 (#134,
the three-tick strike loop replaced by a retreat to the lurk point), D10 to
D12 (text, observation, rulebook), strike damage as a config field; #28
closed by test (speed 1.2 with the 15-tick grace lets a moving scientist
escape). Grazers are fixed (one strike per 60 ticks) and kept off (D4).

**The rule and its result.** Scripted teams B (v2, fauna-blind), T
(`heuristic_threat`) and TO (T plus the dens and the stalkers' state). A rung
is eligible when the twin holds, T or TO holds and the threat cost (twin minus
B) is above zero; the eligible rung with the largest T minus B is accepted if
that interval is above zero. The threat cost is above zero on every rung
(+0.086 to +0.154), but T does far worse than B (T minus B -0.23 to -0.40): at
per-scientist K = 32 its anticipation rule allows one gather per visit, and
every node the Tight economy relies on for thermal, biofilter and near cryo
sits in a den zone, so T makes about four times the trips. TO equals T under
full vision. No rung is eligible, so the fallback applies: the coordinator
certified threshold 45, damage 40 (the largest threat cost, +0.154 [+0.129,
+0.177]) as `stkm2_1x`, **a working mechanic with no gate run**.

**Legibility** (answers from the config): the stationary threshold, what
makes a stalker give up, a strike's cost and what 0 energy means, and how long
an exhausted scientist needs at the outpost.

**Readouts.** Strikes, energy lost to fauna, ticks exhausted, reaction
latency (from a stalker targeting a scientist to its first move out of the
zone, reported with the cadence), loiter exposures, disengagements and
pair-ups.

**Status.** A working mechanic, no gate run in P3. A fogged version, where the
stalker's 30 percent visibility rule bites, is a later amendment.

## Draft card: A3a, corruption and quarantine

Replaces the earlier draft card A3. From `p4_design.md` sections 4 to 8 and
the decisions of section 15 (owner decisions 2, 11 and 15 on 2026-09-25).
Phase A has not run; the numbers below are the spec's starting rung and
rules, not results.

**Definition.** One scientist becomes corrupted at a scheduled onset and goes
through three stages on elapsed ticks (`p4_design.md` section 5.1):
- mimic (0 to `mimic_ticks`, starting rung 1200): it obeys, but each
  submitted command becomes a Noop with probability `mimic_noop_chance` (0.1);
- sabotage (the next `sabotage_ticks`, 2400): it obeys, but each deposit it
  makes spoils, so the buffer falls by `spoil_factor` times the amount instead
  of rising;
- assimilated (after that, until quarantined): it ignores commands, walks to
  the station zone and stays, and while it is there every drain is multiplied
  by `1 + assimilated_drain_factor`.

Any scientist at the station can file `Quarantine { target }` (30 ticks,
self-quarantine allowed). For `duration_ticks` (1200) the target's deposits
and sends are refused and its sabotage and drain stop; it can still move,
gather and process. The quarantine ends by itself and cures a corrupted
target; a clean target is released. A false quarantine costs a clean worker's
deposits for that time. The cure is not told to the team.

**Switch.** `[corruption.schedule_draw]` (one onset drawn per seed: the
victim, then the tick in the window [3000, 9000], two draws on the
`corruption` stream) or fixed `[[corruption.schedule]]` entries, plus
`[corruption.program]` and `[corruption.quarantine]`. `dry_run = true` draws
the same schedule and applies nothing: that is the null twin. "Off" is no
schedule, and nothing is drawn.

**What a scientist is told** (`p4_design.md` section 7). Nothing about its own
corruption or a teammate's: on a config with a schedule the phase reads
`hidden` and exposure 0 on every controller surface and seat message, and
outcomes stay truthful about what was executed. The evidence is public: a
`station_log` of the last 8 deposits with the buffer change, teammates'
positions and actions, quarantine events and `quarantined_until`. The human
seat is told exactly the same.

**Members.** `corrm3_1x` (from `scalem3_1x`, three scientists) with its null
twin `corrm3null_1x`; a quiet member `corrm3quiet_1x` (`spoil_factor = 0`,
`station_log_detail = "deposits"`) as the pre-declared fallback for a
ceiling. Three scientists because on two a quarantine of either is close to
fatal.

**Code sites** (corrected per `p4_design.md` section 16, for the legacy
exposure machine): `tick_corruption` `simulation.rs:5718`,
`compute_biosphere_intent` `simulation.rs:5803`, `apply_corruption_blending`
`input.rs:280`, `inject_corrupt_messages` `communication.rs:336`,
`CorruptionConfig` `config/mod.rs:281`, `DetectCorruption`
`simulation.rs:1108`. The scheduled program's systems (onset, override in
`consume_actions`, spoil in `apply_deposit`, the assimilated walk and drain,
`apply_quarantine`) are WP1's.

**Random stream.** `corruption`: two draws at startup, one per command the
victim receives in mimic, and false messages (A3b only). `dry_run` draws the
same two and nothing more. `export_observations` is not a draw site. The
program leaves `CorruptionState` at `Clean`, so the legacy systems draw
nothing on a member.

**The exposure machine** (decision 15). The March exposure, blending,
sabotage and assimilation machine stays in the tree, switched off in every
member. C1 (the decay rate, applied only where `base_rate > 0`) and C7 are
fixed; C6 and C8 are recorded. Its probe result (every scientist corrupted
under v1; quarantine at onset made a team worse) is in `p4_design.md`
section 3.

**Witness.** Information-oracle and empirical. Scripted teams, v1-based, full
vision: B (blind, never quarantines), O (oracle: quarantines the victim at
onset; O-late at a set of latencies draws the value of detection against
latency), D (detector: reads only public evidence), D2 (D for the quiet
member), P (paranoid, the false-quarantine reference), and S and S-self
(sweeps that quarantine without evidence).

**Pre-declared rule** (30 seeds, per-scientist K = 16). A rung is eligible
when the economy twin holds under B, O holds, the corruption cost (null twin
minus member under B) and the oracle headroom (O minus B) each have an
interval above zero and a mean of at least +0.10, D files no false quarantine
on the null twin, and D beats the better sweep. Among eligible rungs, the one
with the largest headroom whose detector gain (D minus B) is at least +0.05
is picked. If the only failing clause everywhere is "evidence beats
sweeping", the step to a quarantine that blocks all work goes to the owner
under decision 2. With no holding witness P4 stops before any paid run; with
witnesses but no minimum effects, A3a is a working mechanic with its latency
curve and no gate run.

**Discrimination.** Two LLM seats and one scripted victim, member against
null twin, paired by seed, at P3's gate arm (40k, header off; the
`corruption` family refuses `on`). The gate readout is evidence latency, from
the first public evidence to the first quarantine filed on the victim, with
onset latency, survival, false quarantines and quarantine precision beside
it.

**Forked-state probe** (decision 11). Snapshot the world at the first tick a
spoiled deposit enters `station_log`, fork 8 copies, run each 600 ticks, and
record whether and when each quarantines the victim: a per-state detection
probability, that is, decision stability under the same evidence. The
deception version moves to a later probe on the all-model arm.

**Legibility.** Eight questions from the config: the stages and their
lengths, whether anyone is told, a spoiled deposit's effect, where and how
long quarantine takes, what a quarantined scientist cannot do, what happens
to a clean and a corrupted target, what a falling `station_log` entry
suggests, and what an assimilated scientist at the station does.

**Error survival.** D with one detector mistaken at 0.03, and a false
accuser that files one quarantine on a random clean teammate; LLM, a Luna
seat beside a scripted D seat and the victim, competent and as a false
accuser.

**Readouts** (from `--corruption-log`): evidence and onset latency with the
stage at detection, cumulative incidence of detection with death as a
competing event, quarantine precision, harm in buffer units, false
quarantines and the clean work they cost, and the first `suspect` message
where messaging is on.

**Status.** The mechanic and overt and quiet model runs are complete for a
simulator-imposed scripted victim. See [the model results](p4_phaseB.md) and
[current scripted quarantine screen](../../rebuttal/runs/arxiv_quarantine_power_screen_20261104/RESULTS.md).
Covert-stage inference, model-driven deception and ranking stability remain
untested.

## Draft card: A3b, false broadcasts (second priority)

From `p4_design.md` section 6.2. It calibrates only after A3a's rule is
applied, and its model batch runs only if its own rule passes.

**Definition and member.** `corrfoglev_1x` = `foglev_1x` (P3) plus A3a's
accepted blocks, with `false_message_every_ticks` from a two-rung ladder
{300, 600}: in the sabotage stage the victim sends false `FaunaAlert` and
`Rally` messages for the station zone, charged to its own budget, which pull
teammates off the economy for nothing. Twins: `foglev_1x` and a `dry_run`
null.

**Scripted teams.** P3's `heuristic_rally_comms` as the trusting team; the
same with D's quarantine rule and a sender filter (ignores rallies from a
quarantined or suspected scientist) as the discounting team; and the same
with the oracle's filter from onset.

**Pass rule.** The cost of false broadcasts (trusting team, null twin minus
member) has an interval above zero and a mean of at least +0.10, and the
discounting team recovers at least half of it, at per-scientist K = 16, 30
seeds. Otherwise it is recorded as a working mechanic with its cost and no
model run in P4.

**Random stream.** `corruption` (the false-message draws).

## Later cards

- C1, stochastic disasters (`tick_disasters`, `simulation.rs:5423` in the
  first reading; P2 cites 5577).
- C2, building (`apply_build`, `simulation.rs:6008`; `apply_repair`,
  `simulation.rs:6485`).
- C3, scenario probes (`check_episode_end`, `simulation.rs:910`).
- Amendments already planned: fauna and corruption in the thaw-front
  capstone (B1b); a grazer member (B3); a fogged stalker member (B3a); a
  hidden-regen-rate variant and an earlier plague tick (B1a); a better
  divided controller for the scale ladder (B2b); a corrupted scientist that
  frames clean teammates, and corruption from exposure (A3a).

# P1 design: fog of war and messaging

Written 2026-09-23 for phase P1 of `docs/reboot/MANIFESTO.md` (section 9). This is
a design spec. It fixes what gets built, in what order, and what result passes
the P1 gate. It reports the throwaway probes that grounded the choices; their
scripts and raw results are committed under `tools/probes/p1/` and
`docs/reboot/p1_probes/`, and the appendix gives the commands. No paid calls were
made.

Cards: A1 (decentralized control and messaging) and A2 (fog of war) in
`docs/reboot/mechanics.md`. Both drafts were amended with this spec (section 11).

**In short.** The sim delivers messages, but a message is an action: sending one
stops the sender's move or gather, the sender gets no receipt, and the message
lives in one tick's observation only (section 2.3). P1 turns messaging into a
side channel with receipts, a length-charged note, and an inbox the runner keeps
between turns (section 4). For fog, a probe found that the existing Tight economy
map already works once the scripted controller has a memory: with the
lane-assigned heuristic the blind team trails the full-vision team by 0.04 of the
horizon at command gap 16 and 0.19 at 24, both with intervals above zero, and a
free shared memory closes most of that (section 3.4). So P1 fogs
`econ_m133_b50_1x` by perception range alone, keeps its certificate, and holds a
map built for fog in reserve. Five work packages build it (section 8). The paid
gate runs Luna and Terra at a matched cadence, a constant 16 ticks charged per
command, on the fogged condition and on its full-vision twin, so an ordering can
be attributed to fog and not to model speed. It is capped at 350 USD on its own
ledger, with a declared ceiling fallback (`fog_a`) and a kill criterion that
separates "no ordering" from "both at the ceiling" (section 9).

## 1. Goals and non-goals

### Goals

1. **Messaging that works as a side channel.** A scientist can send a typed
   message, or a short capped note, without cancelling what it is doing. Each
   send gets a receipt, and no delivered message is lost before its recipient's
   controller reads it. The wire path has an end-to-end test.
2. **A fogged condition family.** The certified Tight economy
   (`econ_m133_b50_1x`) with members that differ from it only in
   `agents.perception_range` and the messaging budget. Its exhaustive schedule
   certifies the economy, and the planned-schedule replay gives the same world
   on every member.
3. **Scripted references.** An oracle (full vision), a blind twin with memory,
   and a comms team that shares sightings and claims over the real channel.
   These give the information-oracle witness for A2 and the scripted comms
   witness for A1.
4. **An LLM surface without leaks.** Under fog the model sees only what its
   scientist sees, plus a memory of what it saw and what it was told. It gets a
   `send_message` tool in the per-agent messaging arm.
5. **Readouts** that say why a controller did well or badly under fog: coverage,
   revisits, discovery latency, message volume, uptake and duplicate trips.
6. **The P1 gate** within the 400 USD envelope (planned under a 350 USD cap):
   a positive oracle gap with the scripted tolerance measured, and two models
   ordered with non-overlapping intervals on one fogged condition at a matched
   command gap, with full-vision controls that show the ordering comes from fog.

### Non-goals

- Corruption, false broadcasts and trust (card A3, phase P4). Messages are
  truthful in P1. Corruption blending is not applied to messages (section 4.1).
- Comm relays and building (Tier C2). Relays stay unbuilt, so the relay bonus in
  `effective_comm_range` never applies.
- The thaw front. Fog conditions keep `thaw_rate = 0`, so comm interference
  (`simulation.rs:297`) stays 0 and the thaw-gated nodes in zones 5 and 6 never
  open.
- Fauna, disasters, four-agent teams, T1 and T2 affordance tiers, human seats.
- Maps randomized per seed. Every fog condition is one fixed config with one
  exhaustive schedule (section 3.6 explains why).
- Any change to the 16 witness conditions or to the paper's frozen files.

## 2. Current state

Line numbers are for `origin/reboot/manifesto` at `33de7e34`. The probes ran on a
release build of `9bae8b4d`; the changes between the two touch snapshot order and
fauna and structure spawning, none of which the probes exercise.

### 2.1 The perception filter

- `export_observations` (`thaw-sim/src/systems/output.rs:67`) builds every
  agent's observation. The effective range is `perception.0 *
  power_status.perception_factor` (`output.rs:385`). The factor is 1.0, or 0.75
  while power is down (`simulation.rs:4231-4240`, `resources.rs:351`).
- Filtered by that range: zones by center (`output.rs:443-447`), routes by either
  endpoint (`output.rs:449-459`), other agents (`output.rs:461-473`), resource
  nodes (`output.rs:475-523`), fauna, with stalkers visible only inside 30
  percent of the range unless attacking or retreating (`output.rs:663-680`),
  structures (`output.rs:770-773`), and disaster and sim events by zone
  (`output.rs:874-918`).
- Not filtered: `self_state`, `base_status` (global outpost state) and
  `available_actions`. `can_gather` uses `gather_range` (15), not perception.
  Base status is always global, so fog never hides the drains.
- Nodes sit at their zone's center (`simulation.rs:195`), so a node is visible
  exactly when its zone's center is.
- Estimate noise grows with distance: `noise_factor = 0.3 * dist / range`
  (`output.rs:492-503`, and `output.rs:546-556` for `can_gather`). It is exact at
  distance 0 and draws from the `perception` stream. **The number of draws
  depends on how many nodes are in range**, so a fogged condition advances the
  perception stream differently from its full-vision twin. The noise range is
  the perception range, so fog also makes estimates noisier: at R = 60 a node at
  the edge of view is off by up to 30 percent, where at R = 10000 it is off by
  under 1 percent. Section 4.1 separates the two with a
  `perception_noise_range` field.
- The range knob is `AgentConfig.perception_range` (`config/mod.rs:116`). Every
  current condition sets 10000.
- `PerceptionRange` is an agent component and is saved in world snapshots
  (`snapshot.rs:397`), so a fogged member's snapshot hashes differ from its
  full-vision twin's by construction, whatever the actions (section 7).
- `PerceptionRange` is also queried by `tick_fauna` (`simulation.rs:4327`), but
  every destructuring binds it to `_` (`simulation.rs:4830-4867`). Perception
  therefore affects observations only, and a fogged condition's world evolves
  exactly as its full-vision twin's under the same actions. The probe in
  section 3.4 confirms this for the planned-schedule replay.

### 2.2 The communication system

- Budget: `BandwidthBudget {remaining, max, refill_per_tick}`
  (`ecs/components.rs:363`), set from `[agents.bandwidth]`
  (`config/mod.rs:103-106`). `refill_bandwidth` adds `refill_per_tick` every
  tick (`communication.rs:52-57`). `refill_per_tick` is an integer, so the
  slowest possible refill is one unit per tick. Every config under `episodes/`
  sets `max = 10` and a refill of 1 unit a tick (2 to 12 on the compressed
  families), a budget that never binds at LLM cadence.
- Range: `effective_comm_range` (`communication.rs:34-50`) is `comm_base_range *
  (1 - zone interference) * power factor`, times 1.5 with a relay in the sender's
  zone, floored at the shortest route (`communication.rs:13-32`). Default base
  range is 200 (`config/mod.rs:302`).
- Payloads: eight variants of `MessagePayload` (`thaw-protocol/src/types.rs:191`)
  with fixed costs from 1 to 3 (`types.rs:227`). The string fields (`role`,
  `task`, `reason`, `current_action`) are unbounded and cost the same at any
  length. There is no free-text payload and no claim or intent payload.
- Order in FixedUpdate (`thaw-sim/src/main.rs:263-327`): `consume_actions`
  first, `handle_send_message` in the second chain (`main.rs:291`), then
  `refill_bandwidth`, `consume_messages`, `deliver_messages` and
  `inject_corrupt_messages` in the third, then `export_observations`.
- `consume_messages` drops a message the budget cannot cover without telling
  anyone (`communication.rs:60-75`, the comment at line 71).
  `deliver_messages` drops a targeted message to an agent out of range, also
  silently (`communication.rs:143`), and delivers a broadcast to every agent in
  range (`communication.rs:157`).
- Delivery into observations: `export_observations` drains every inbox into that
  tick's observation (`output.rs:347-362`, attached at `output.rs:871-872`). The
  payload is re-encoded as JSON (`MessageWire.payload`, `wire.rs:719`).
- `can_send_message` reports the budget and the agents in comm range, using the
  same range function as delivery (`output.rs:747-768`).
- The sim-side count per tick is in the metrics log (`messages_sent`,
  `messages_received`, `bandwidth_used` in `AgentMetrics`,
  `thaw-sim/src/scoring/mod.rs:11-23`).

### 2.3 Tracing `Action::SendMessage` from the wire to delivery (#146)

#146 (`1213f2da`) removed `send_message` from the LLM surface, saying the build,
repair and messaging tools "were never fully wired into the sim". The path:

1. The client sends `{"SendMessage": {"message": {...}, "target": ...}}` on the
   act socket. The pre-#146 tool built exactly this
   (`_build_message_action` in `openreward/server.py` at `1213f2da^`).
2. `consume_actions` (`input.rs:15`) parses it and **writes it into the agent's
   `ActionBuffer`** (`input.rs:93`), replacing whatever the agent was doing, and
   sets the outcome to `pending` (`input.rs:219-227`).
3. The same tick, every action system sees a buffer that is not its own action.
   `apply_movement` skips the agent (`simulation.rs:531-535`), and `apply_gather`
   cancels an in-flight gather as `interrupted` (`simulation.rs:1323-1352`).
4. `handle_send_message` (`communication.rs:301-346`) stamps sender and tick,
   pushes the message to the outbox, sets the outcome to `success`, and resets
   the buffer to `Noop` (`communication.rs:343`).
5. `consume_messages` charges the budget, `deliver_messages` routes it, and
   `export_observations` puts it in the recipients' observation for that tick.

A probe against the current release binary (`tools/probes/p1/msg_wire_probe.py`,
output in `docs/reboot/p1_probes/msg_wire_probe.txt`) confirmed each step on
`econ_m133_b50_1x`:

- Delivery works: agent 1's observation at the send tick carried the sighting,
  and agent 0's budget went from 10 to 8 and refilled.
- **The sender stops.** Agent 0 was 22 percent along route 3 when it sent. Its
  route progress stayed at 0.216 for the next 41 ticks, and its outcome now read
  `send_message: success`. The move is gone, not paused.
- **The message is in one observation only.** Agent 1's observation one tick
  later had no messages. A controller that reads the latest observation after
  several ticks never sees it.
- **One message per agent per tick.** Eight `SendMessage` actions from agent 1
  in one tick delivered one message. The rest were overwritten in the action
  buffer before `handle_send_message` ran.

So the claim in #146 is half right. The sim delivers messages. What was missing,
and still is:

- messages are actions, so talking cancels work (steps 2 and 3);
- the sender gets no receipt: `success` is written before the budget and range
  checks, which then drop silently;
- the Python bridge keeps only the latest observation per agent
  (`openreward/zmq_bridge.py:299`) and a 512-deep history (`zmq_bridge.py:85`),
  and nothing accumulates messages between a controller's turns;
- the old tool rendered `can_send_message` only behind a task flag that
  defaulted to off (`include_send_message_in_observation`, `server.py` at
  `1213f2da^`, line 392);
- free text costs nothing extra and has no cap.

The old heuristic comms (#11, `c0cf6057`) sent messages through the same action
path, one per call. The sim at that commit already wrote the message into the
action buffer and reset it to `Noop` afterwards (`input.rs:98` and
`communication.rs:303` at `c0cf6057`), so every message it sent replaced that
scientist's current action. It read only the current observation's messages. It ran
with perception 150 on compact maps. The null communication ablation in March is
consistent with all three problems and says nothing about whether a working
channel helps. #151 (`e83c34b1`) then removed heuristic messaging because the OR
tool was gone. It left `process_messages` and `maybe_send_message` as no-op stubs
(`tools/baselines/heuristic_common.py:168-175`) for `oracle_agent.py` and
`roundrobin_agent.py`.

### 2.4 What the LLM sees and can do

- Tools: `observe`, `advance_ticks`, `wait_for`, `move_to`, `gather`, `process`,
  `deposit`, `repel`, `get_rules` (`tools/baselines/llm_agent.py:103-362`).
  `build_tools` (`llm_agent.py:372`) and `per_agent_tools` (`llm_agent.py:510`)
  shape them. There is no `send_message`. The per-agent system text says
  "there is no messaging channel" (`llm_agent.py:1633-1638`).
- Observation: `_observation_json_content` (`llm_agent.py:693`) renders
  `render_observation_json` (`openreward/observation.py:926`) and **passes every
  scientist's latest observation** (`llm_agent.py:712-725`), in both
  architectures.
  - The `team` block is built from those (`_team_json`, `observation.py:885`,
    used at `observation.py:1075`). It gives each teammate's zone, route, energy
    and last action wherever they are. Under full vision that duplicates
    `visible_agents`; under fog it is a leak.
  - The `world` block is built from the scientist's own `visible_zones` and
    `visible_resources` (`observation.py:1098`), so it is fog-correct.
  - `messages` shows the latest observation's messages, at most 10
    (`observation.py:1148-1157`). `messages` is the second section dropped when
    the payload is over budget (`_JSON_TRUNCATION_ORDER`, `llm_agent.py:745`).
- Initial prompt (`format_initial_prompt`, `observation.py:1389`):
  - It carries a **NODE DIRECTORY** of every node per zone, read from the episode
    TOML (`observation.py:1351`, rendered at `observation.py:1471`, fed from
    `server.py:739-756`). Under fog this is a full leak of the hidden map.
  - It renders agent 0's full observation with its TEAM STATUS for every
    scientist's prompt.
  - The strategy text points at the directory (`llm_agent.py:1705`).
- Every other surface that reaches the model is built from every scientist's
  state as well. Under fog each is a leak:
  - the compaction record: `build_state_snapshot` (`llm_agent.py:1079-1173`)
    lists every scientist's zone, inventory, last action and target zone and
    every node any scientist sees; `state_snapshot_message`
    (`llm_agent.py:1176`) sends it at compaction, wired per scientist at
    `llm_agent.py:4035` and centrally at `llm_agent.py:4056`;
  - the command log `command_history` (`server.py:618-620`), fed into the
    snapshot (`llm_agent.py:1106`) and into every text render as
    `recent_commands`;
  - `commanded_target_zones` (`server.py:591-597`), every scientist's active
    move target, used by the snapshot and every render;
  - the text renders of `format_observation` with `all_obs`: the action-tool
    result (`_resolve_dispatch_locked`, `server.py:1396`), the clock-tool
    result (`_clock_observation_output`, `server.py:1608`), `observe`
    (`server.py:1659`) and the terminal output (`server.py:990`), each of
    which includes TEAM STATUS and RECENT COMMANDS for every scientist.
- Handlers: `gather` resolves a `resource_type` against the scientist's own
  `can_gather` (`server.py:1849-1870`), which is fog-safe. Batch dispatch for
  the per-agent runner is `begin_dispatch_batch` and `commit_dispatch_batch`
  (`server.py:1437-1505`).
- Per-agent scheduler: `tools/baselines/agent_scheduler.py`. Waiters are woken by
  `_check_waiters` (`agent_scheduler.py:229`) through the `in_flight` hook
  (`agent_scheduler.py:158`). Nothing wakes a scientist on a message.

### 2.5 The heuristic's assumption of full vision

`pick_action` (`tools/baselines/heuristic_agent.py:230`) is stateless. Step 6
moves toward the nearest accessible node of the critical type in
`visible_resources` (`heuristic_agent.py:357`). With nothing visible, step 7 sends
scientist `k` to the `k`-th nearest non-outpost zone
(`heuristic_agent.py:374-386`) and it stays there. Under fog, with no memory, it
forgets a node as soon as it walks out of range. On `econ_m133_b50_1x` at
perception 60 the unmodified heuristic loses at tick 4049 on every seed (section
3.4). `heuristic_fake_policy.py:78,87` drives the same `pick_action` through the
tool surface. `oracle_agent.py` is a corruption oracle from March and predates
the route refactor.

### 2.6 Certification tools

- `tools/config_feasibility.py analyze` gives a static verdict and the
  do-nothing death tick in about a second.
- `tools/dp_schedule_optimizer.py` runs the round-based DP. Its memo key holds
  every node's supply in buckets of 10 (`dp_schedule_optimizer.py:1148-1157`),
  so extra nodes cost state; extra empty zones cost nothing. `--trace-out`
  writes the schedule file that `dp_replay_agent.py` replays and
  `tools/levels/test_level_schedules.py` verifies.
- `dp_replay_agent.py` maps DP nodes to sim node ids from `visible_resources`
  and fills the rest by a fixed id offset (`dp_replay_agent.py:590-660`). Under
  fog it discovers the offset from the first node any scientist sees. That worked
  in the probe below. A config-derived map is simpler and removes the dependency
  (WP2).
- `tools/engine/witness.py` replays every `schedule_<condition>_exhaustive.json`
  it finds (`witness.py:148`) and hashes metrics, score and two snapshots.
  `--check` only compares the conditions listed in the reference file
  (`witness.py:530-536`), so adding fog schedules does not disturb the existing
  references.

### 2.7 The level generator

`tools/levels/level_configs.py` derives L0, L1 and the econ family from
`route_phased.toml` by declared transforms. `tools/levels/phase3_axis_configs.py`
builds single-axis configs from `level0_1x` and verifies committed files against
the construction. `run_level_matrix.py` registers condition labels per family
(`AXIS_FAMILY_LEVELS`, `run_level_matrix.py:169-236`). Labels must stay free of
`_`. Scripted controllers are `heuristic`, `heuristic_v2` and `dp_replay`
(`run_level_matrix.py:250`, `build_command` at `run_level_matrix.py:895-910`).

## 3. The fogged condition

### 3.1 What the map must do

(a) The exhaustive DP certifies it with full information, and the replay survives
in the sim at every perception range.
(b) A blind scripted team with memory does measurably worse than the same team
with full vision, at the chosen range and command gap.
(c) Sharing sightings and claims over the channel recovers part of that gap.

### 3.2 The probe

`tools/probes/p1/fog_probe.py` wraps `pick_action` with a memory. Its modes:

- `oracle`: full vision (run on the R = 10000 config);
- `blind`: each scientist remembers only what it saw itself;
- `shared`: one team memory fed by every scientist's observations every tick,
  an upper bound on what a free and instant channel could carry;
- `nomem`: today's heuristic.

A remembered node's quantity is predicted as last seen plus its published
`regen_rate` times the ticks since, capped at `quantity_max`. When no known node
serves the scientist's critical lane, it walks to an unseen zone. All runs use the
global K-gate with jitter CV 0.5, so seeds differ; each episode takes about 50
seconds. The controller that matters is the lane-assigned heuristic v2
(`--lane-assignment`: scientist 1 serves power, scientist 0 thermal and
biofilter) with nearest-first exploration, which section 5 specifies as
`heuristic_mem`. The first runs used the heuristic v1 and a weaker exploration
rule; they are listed in the appendix and are not the basis of any choice below.

Gaps are seed-paired differences in survival fraction (18000-tick horizon), mean
over seeds 1-10 with a 95 percent percentile bootstrap interval
(`tools/probes/p1/summarize.py`).

### 3.3 Candidates

**Candidate 1: the Tight economy, fogged.** `econ_m133_b50_1x` (the P0 fairness
condition) with only `agents.perception_range` changed (plus the messaging
budget of section 4.1, which the world never reads). Seven zones within 182
units of the outpost; the shortest route is 72, so at R = 60 a scientist sees
only the zone it stands in, and at R = 100 the outpost sees zones 2, 3 and 5 but
not 1 or 4. Power's two nodes are east (zones 3 and 4), thermal and biofilter are
west (zones 1 and 2), and zones 5 and 6 hold thaw-gated nodes that are visible
but never accessible with the thaw off, which makes them natural decoys. The
exhaustive schedule exists (`schedule_econ_m133_b50_1x_exhaustive.json`), and
Luna and Terra have full-vision results on it.

**Candidate 2: `fog_a`, a map built for fog.** The E133B50 node set on a new
graph: hub, inner ring at 90, outer zones at 174 from the hub, six of ten
non-hub zones empty, each lane with a near and a far source in different
directions. It needs relaxed drains (E120B50) because its trips are longer.

| zone | position | route to | holds |
|---|---|---|---|
| 0 | (0, 0) | | outpost |
| 1 | (-90, 0) | 0 | nothing |
| 2 | (0, 90) | 0 | nothing |
| 3 | (90, 0) | 0 | CryoCrystal, qmax 120, regen 0.004 |
| 4 | (0, -90) | 0 | GeothermalOre, qmax 30, regen 0.0015 |
| 5 | (-165, 55) | 1 | XenofloraSample, qmax 80, regen 0.0036 |
| 6 | (-165, -55) | 1 | GeothermalOre, qmax 80, regen 0.003 |
| 7 | (55, 165) | 2 | nothing |
| 8 | (165, 55) | 3 | CryoCrystal, qmax 80, regen 0.0036 |
| 9 | (165, -55) | 3 | nothing |
| 10 | (-55, -165) | 4 | nothing |

### 3.4 First measurements

**Certification (condition (a)).**

| candidate | static max agents | DP verdict | dp_min | verified_min | DP states, wall |
|---|---|---|---|---|---|
| 1: `econ_m133_b50_1x` | 1.07 | feasible (committed schedule) | 16.42 | 8.94 | 2.97 million, 1093 s |
| 2: `fog_a`, E133B50 drains | 1.39 | feasible | 14.33 | 9.40 | |
| 2: `fog_a`, E133B50, speed 0.6 | 1.25 | feasible | 14.89 | 14.89 | |
| 2: `fog_a`, E120B50 drains | 1.25 | feasible | 14.90 | 14.90 | 4456, 2.8 s |

(`docs/reboot/p1_probes/dp_candidates.txt`; candidate 1's row is from its
committed schedule file.) For both the E133B50 map and `fog_a` on E120B50,
`dp_replay` at K = 1 **wins at R = 10000 and at R = 60 with the same step count
and the same total energy** (`dp_replay_e133b50.txt`, `dp_replay_fogam120.txt`).
That is the first economy-invariance check: fog changes nothing the planned
schedule does.

**The scripted gap (conditions (b) and (c)).** Heuristic v2 with memory, R = 60
for the blind and shared teams (`res6.jsonl` to `res9.jsonl`):

| map | K | oracle | blind | shared | oracle minus blind | shared minus blind |
|---|---|---|---|---|---|---|
| 1: E133B50 | 8 | 1.000 | 1.000 | | 0.000 | |
| 1: E133B50 | 16 | 1.000 | 0.959 | 0.998 | 0.041 [0.012, 0.076] | 0.039 [0.010, 0.073] |
| 1: E133B50 | 24 | 0.900 | 0.706 | 0.861 | 0.193 [0.140, 0.237] | 0.155 [0.105, 0.190] |
| 2: fog_a, E120B50 | 8 | 1.000 | 1.000 | 0.997 | 0.000 | -0.003 [-0.008, 0.000] |
| 2: fog_a, E120B50 | 16 | 0.996 | 0.974 | 0.963 | 0.022 [0.008, 0.037] | -0.010 [-0.053, 0.028] |
| 2: fog_a, E120B50 | 24 | 0.940 | 0.791 | 0.844 | 0.149 [0.113, 0.186] | 0.053 [0.017, 0.088] |
| 2: fog_a, E120B50 | 32 | 0.721 | 0.731 | | -0.010 [-0.037, 0.021] | |

The memoryless heuristic (`nomem`) dies at the same tick on every seed and every
K: 0.225 of the horizon on candidate 1 at K = 4, 0.244 on candidate 2 at K = 8
and 24. It never learns where the far lanes are.

What the numbers say:

- **(b) holds on both maps, from K = 16.** At K = 8 the blind team loses nothing:
  a decision every 8 ticks leaves it time to explore and still keep up. At
  K = 16 both maps show a small gap with an interval above zero, and at K = 24 a
  large one. On candidate 1 the oracle still holds at K = 16 (every seed at the
  horizon) and sits at the D8-v3 line (median 0.905) at K = 24. By K = 32 on
  candidate 2 both teams have collapsed and the gap is gone.
- **(c) holds strongly on candidate 1 and weakly on candidate 2.** A free,
  instant shared memory closes nearly all of the K = 16 gap on the E133B50 map and
  about four fifths of the K = 24 gap. On `fog_a` it closes about a third at
  K = 24 and nothing at K = 16. For sightings the shared memory is a ceiling:
  the real channel shares less, later, and at a cost. Claims add coordination the
  shared memory does not model, but with lane assignment the two scientists never
  want the same type, so claims should add little here.
- **Why `fog_a` shares badly.** Its blind scientists see a median of 3 of the 5
  nodes: once each knows one source for its lanes it keeps returning to it,
  because the memory predicts regrowth, and never finds the far sources. Sharing
  does not help a team that stopped looking. That is a real exploration failure
  and a fair test of a model, but it is a property of this controller's
  exploration rule as much as of the map.
- **The #146 problem was memory, not the map.** The 150-unit radius was retired
  because a memoryless controller lost the nodes it walked away from. With a
  memory, the existing compact map is fog-ready.

The same holds with the gate applied per scientist, the form that matches a
per-agent LLM team: no gap at 16 ticks per scientist, and a gap of 0.14 [0.098,
0.184] at 32 (section 9.1). That is why the paid gate charges 32 per scientist.

These are probe numbers from one controller family, 10 seeds and a short K grid.
They choose the design; the calibration in section 3.6 replaces them.

### 3.5 Recommendation

**Fog the Tight economy (candidate 1) for P1**, with R = 60 as the primary
fogged condition. It changes one knob on a certified condition, so the A2 card
is exactly the construction rule's "add one axis"; its oracle gap and its
sharing ceiling are both clear at K = 16 and K = 24; and the models' full-vision
results and costs on it are already measured, so each model's own fog cost is
the difference from a known number.

Keep `fog_a` (on E120B50) in reserve as a harder exploration condition. It
certifies in seconds and its probe configs are reproducible
(`tools/probes/p1/map_probe.py`). Build it only if P1 needs a second fogged
condition, for example if the models saturate candidate 1 on both clocks.

Named members, all from `econ_m133_b50_1x`:

| stem | perception_range | role |
|---|---|---|
| `fog_open_1x` | 10000 | full-vision twin; the oracle and the DP run here |
| `fog_r140_1x` | 140 | the outpost sees every zone but 4 and 6 |
| `fog_r100_1x` | 100 | the outpost sees zones 2, 3 and 5 |
| `fog_r60_1x` | 60 | own zone only; primary fogged condition |

A smaller range adds nothing: below the shortest route (72) a scientist sees only
the zone it stands in, where estimates are exact, so R = 40 would play almost
exactly like R = 60. Every member, `fog_open_1x` included, also carries the
fog messaging budget (section 4.1), which touches neither the DP nor the world.
Every member therefore plays the same world as `econ_m133_b50_1x` under the same
actions, and its `dp_replay` metrics hash and score hash must equal that
condition's recorded ones in `docs/reboot/witness/bevy019_full.json` (section
3.6, step 2). The fogged members' snapshot hashes differ by design (section 7).

The fogged members also set `agents.perception_noise_range = 10000` (section
4.1), so their estimates carry the same noise as full vision would give at the
same distance. Fog then changes what a scientist sees and nothing about how well
it sees it.

### 3.6 Generation and calibration

**Generator.** `tools/levels/fog_configs.py`, modeled on
`phase3_axis_configs.py`:

- `build_fog_member(base, R)` takes `econ_m133_b50_1x`, sets
  `agents.perception_range = R` and the fog budget in `[agents.bandwidth]`, and
  changes nothing else.
- `--write` generates the four TOMLs with a header naming the base and the
  transform, and `--verify` checks committed files against the construction, as
  the other generators do.
- `tools/levels/test_fog_configs.py` asserts that each member differs from
  `econ_m133_b50_1x` in `agents.perception_range` and `agents.bandwidth` only.

**Schedules.** The witness discovers conditions by schedule file name, so each
member gets a byte copy of `schedule_econ_m133_b50_1x_exhaustive.json` with its
own `config` field (`schedule_fog_r60_1x_exhaustive.json` and so on).
`test_level_schedules.py` gains the pairs, and a test asserts each copy differs
from the source schedule in `config` only.

**Why one fixed layout, not a layout per seed.** A per-seed layout would need a
DP certificate per seed, and a seed would then pick both the world and the
sampling. With one layout the LLM still starts every episode without the map,
since nothing carries over between episodes, and the prompt stops listing the
nodes (section 4.3). Layout variation can come later as separate named
conditions if the ranking should be shown to hold across maps; `fog_a` is the
first such map.

**Calibration**, following the construction rule (manifesto section 2.3):

1. **Certify with the clock stopped.** The committed exhaustive schedule
   (`verified_min` 8.94, the Tight economy certificate of the ICLR paper) and
   `dp_replay` at K = 1 winning on every member.
2. **Economy invariance.** Every member's `dp_replay` K = 1 metrics hash and
   score hash equal `econ_m133_b50_1x`'s recorded values. Snapshot hashes are
   not compared for the fogged members (section 7); `fog_open_1x`'s snapshot
   hashes must equal the recorded ones.
3. **Measure tolerance.** `heuristic_mem` (section 5) on `fog_open_1x` over the
   K grid {1, 4, 8, 12, 16, 20, 24, 32}, seeds 1-30, jitter 0.5: the oracle's
   survival curve and its D8-v3 tolerance. The same grid for `heuristic_mem`,
   `heuristic_comms` and `heuristic_shared` on `fog_r60_1x`.
4. **Calibrate.** Nothing is tuned if the committed controllers reproduce the
   probe at the two pre-declared cadences (section 9.1): the oracle holds by
   D8-v3, and the blind twin's gap has an interval above zero, at global K = 16
   and at per-scientist K = 32. If the blind gap is not above zero at either cadence, P1 moves to
   `fog_a` (built by WP2 from the probe layout, drains E120B50) and repeats steps
   1 to 3 there. The geometry of a map is never tuned against the measured gap.
5. **Confirm nothing else moved.** Re-run step 2 and the static analyzer after
   any change, and record the do-nothing death tick.

**Perception sweep** (free, run first): `heuristic_mem` at R in {60, 100, 140,
10000} and `heuristic_comms` and `heuristic_shared` at R = 60, over global K in
{8, 16, 24} and per-scientist K = 32, 30 seeds each: 24 cells, 720 episodes,
about 2.5 hours at 4 workers. The
readouts per R are the oracle gap and map coverage over time (section 6).

## 4. Messaging surface

### 4.1 Protocol and sim

**Messages leave the action slot.** `consume_actions` routes a parsed
`SendMessage` straight to the sender's `MessageOutbox`, stamped with sender and
tick. It does not touch `ActionBuffer`, `ActionTimestamp` or `ActionOutcome`, so a
move, gather or process in flight continues. Several messages from one scientist
in one tick are all queued, in arrival order, and the budget decides which go.
`handle_send_message` is removed from the FixedUpdate chain and the order tests
in `main.rs` are updated. Corruption blending is not applied to messages; card A3
decides how corruption acts on the channel.

**Receipts.** Every send produces a `MessageReceipt`:

```
MessageReceipt {
    tick: u64,
    target: MessageTarget,
    kind: String,          // payload variant name
    cost: u32,             // bandwidth charged; 0 when rejected before charging
    status: String,        // "delivered" | "out_of_range" | "no_bandwidth"
                           // | "too_long" | "invalid_target"
    delivered_to: Vec<u32>,
}
```

A broadcast that reaches nobody is `delivered` with an empty list. A targeted
message to an agent out of range is `out_of_range` and is still charged, as today.
Receipts live in a world resource that `consume_messages` and `deliver_messages`
fill and `export_observations` drains in the same tick. It is always empty
between ticks, so the snapshot leaves it out, as it leaves out
`RouteSnapshotCache`, and no snapshot shape changes.

**Counting: attempted, charged, delivered.** Today `total_messages_sent` and
`MessagesSentThisTick` count every `SendMessage` that reaches
`handle_send_message`, before the budget check (`communication.rs:327-328`), and
nothing counts drops. After the change:

- *attempted*: every send the sim parsed, whatever its fate. New score field
  `total_messages_attempted`.
- *charged*: sends that passed the length and budget checks and were debited,
  including `out_of_range`. `total_messages_sent` and `MessagesSentThisTick`
  (and so the metrics log's `messages_sent`) count these.
- *delivered*: per recipient, `MessagesReceivedThisTick`, as today.

The receipts carry the same split per message. Tests (WP1) send, in one tick,
one message that fits, one that exceeds the remaining budget and one that is
too long, and assert attempted 3, charged 1, the two rejection receipts, the
metrics-log counts and the score counts.

**Wire compatibility.** New fields use `#[serde(default)]` for reading and
`#[serde(skip_serializing_if = ...)]` for writing: `message_receipts` is skipped
when empty, `refill_every_ticks` when it is 1, `perception_noise_range` when
absent, and `total_messages_attempted` when zero. Every observation, episode
info and score from a condition that sends no messages and sets no new field
therefore serializes to the same bytes as today, in JSON and in MessagePack
(where the skipped fields are trailing array elements). That covers all 16
witness conditions and every existing client. Only a run that uses messaging
emits the new fields, and an old decoder that expects exactly the old fields
can reject those observations.

**Perception noise range.** `AgentConfig` gains `perception_noise_range:
Option<f32>`, default absent, meaning "equal to `perception_range`". The noise
factor in `export_observations` becomes `0.3 * dist / (noise_range *
perception_factor)` instead of `0.3 * dist / (perception_range *
perception_factor)` (`output.rs:492-503`, `546-556`), so with the field absent
every value and every draw is exactly today's. Fogged members set it to 10000.
While power is down both ranges shrink by the same 0.75 factor: a fogged
scientist then sees 45 units (still only its own zone at R = 60) and its noise
range becomes 7500, still negligible. The stream position still depends on how
many nodes are in view (section 7).

**Payloads** (`thaw-protocol`, version 0.6.0 to 0.7.0). Two variants are appended
to `MessagePayload`. Appending to an externally tagged enum keeps every existing
encoding valid:

- `Intent { zone_id: u32, resource_type: Option<ResourceType>, eta_ticks: u32 }`:
  a claim, "I am heading to zone Z for this type". Base cost 1.
- `Note { text: String }`: free text. Base cost 1.

**Cost by length.** `bandwidth_cost` becomes base cost plus one unit per
started 16 bytes of text beyond the first 16, summed over the payload's string
fields. A payload whose strings total more than 120 bytes is rejected with
`too_long` and charges nothing; the sim never truncates a message. This
reprices the existing variants whose strings exceed 16 bytes (a `Warning`
reason or a `RoleDeclaration` role of 17 bytes or more now costs extra, and one
over 120 bytes is rejected); with short strings their cost does not change. No
current controller sends any of them. The two constants
(`TEXT_FREE_BYTES = 16`, `TEXT_MAX_BYTES = 120`) live in `thaw-protocol` beside the
cost table, are mirrored in `docs/api.md` and `thaw-rules.json`, and a Python
test checks the mirror.

**Refill below one unit per tick.** `[agents.bandwidth]` gains
`refill_every_ticks` (default 1). `refill_bandwidth` reads it from
`EpisodeConfigRes` and adds `refill_per_tick` only on ticks divisible by it. The
component is unchanged, so snapshots are unchanged, and every existing config
behaves as before. `EpisodeInfo.bandwidth_budget` gains the field with a default.

**Observation.** `Observation` gains `message_receipts: Vec<MessageReceipt>` as
its last field (see wire compatibility above). This is a protocol minor bump.
Tag `protocol-0.7.0` after WP4 merges, so the tag covers the surface the runner
actually uses, and note it for byplay and brill.

**The fog-condition budget.** `fog_*` configs keep `max = 10, refill_per_tick =
1` and set `refill_every_ticks = 10`: 10 units banked and 0.1 units a tick. A
sighting costs 2, a claim 1, a 64-byte note 4 and a 120-byte note 8. A round trip
to the far power node (zone 4, 185 units by route) takes about 740 ticks at speed
0.5 and refills about 74 units, so a scientist that reports what it sees and
claims every trip stays inside the budget. One that attaches a long note to every
turn does not: at one turn every 30 ticks it earns 3 units a turn and spends at
least 8.

**Range.** `comm_base_range` stays 200. A scientist at the outpost reaches every
zone (zone 4, the farthest, is 182 away). But the west and east work zones are
out of range of each other: zone 1 to zone 3 is 212, zone 1 to zone 4 is 302,
zone 2 to zone 4 is 262. With one scientist on the west lanes and one on power,
they can talk only when one of them is near the outpost, so the range rule is
exercised on every trip. A range sweep is a later card amendment, not P1.

**Bridge.** `openreward/zmq_bridge.py` accumulates, per agent, every
`messages` entry and every `message_receipts` entry from every observation it
drains, in a bounded unread queue (256, with an overflow counter reported in the
trace). `drain_unread(agent_id)` returns and clears it. The bridge also gains
`add_observation_listener(fn)`, called for every observation, which the memory
affordance (4.3) and the scripted memory (section 5) use. This removes any
dependence on history depth.

### 4.2 The LLM tool

Available only in the per-agent messaging arm (`--messaging on`, which requires
`--architecture per-agent`):

```
send_message(to, kind, zone?, resource_type?, quantity?, eta_ticks?, note?)
  to:    "all" or a teammate id
  kind:  "sighting" -> ResourceSighting at the zone's center
         "claim"    -> Intent
         "note"     -> Note (note required)
  note:  optional on sighting and claim; sent as a second Note message in the
         same tick, charged separately
```

The runner validates before sending: the zone exists, the type is one of the
three raws, the note is at most 120 bytes, the budget covers the whole call
(`can_send_message.bandwidth_remaining`). A call that fails validation returns
the reason and sends nothing. The tool result is the receipt: status, cost,
recipients and the budget left. The other six typed payloads stay in the
protocol and are not offered in P1, to keep the tool small.

The system text for the messaging arm replaces "there is no messaging channel"
(`llm_agent.py:1635`) with two sentences: what the channel carries, and what it
costs. The tool description states the budget, refill and range from
`EpisodeInfo`.

### 4.3 What the model sees

- **Inbox.** Every per-agent observation carries `inbox`: every message
  delivered to this scientist since its previous observation, taken from the
  bridge's unread queue, oldest first, each with `tick`, `from`, `kind`, `zone`
  (sighting positions resolved to zones), `resource_type`, `quantity`,
  `eta_ticks` and `text`. At most 20 are shown, with a count of older ones
  omitted. `inbox` is never dropped for budget; it moves out of
  `_JSON_TRUNCATION_ORDER` and is capped by count instead.
- **Receipts** of the scientist's own sends since its last observation appear as
  `sent`.
- **Memory affordance** (both per-agent arms and centralized, whenever
  `perception_range` is below the map's extent): `known_nodes` lists every node
  the scientist has seen or been told about, with zone, type, last known
  quantity, `quantity_max`, `regen_rate`, the tick it was known, and its source
  (`seen`, or `told by k at tick t`). `unseen_zones` lists zones never in view.
  It is built from the bridge listener over every observation, not only the ones
  the model read. Under full vision it is omitted, since `world` already has
  everything. The runner does not predict regen for the model; the published
  rates are there if it wants to.
- **Fog-safe team block.** Under fog, `team` comes from the scientist's own
  `visible_agents` (zone resolved from position) plus the last position each
  teammate reported. The latest-observation map of every scientist is no longer
  passed to the per-agent renderer.
- **No map leak in the prompt.** Under fog the NODE DIRECTORY is omitted, the
  strategy line that points at it is dropped, and the per-agent initial prompt
  renders the controlled scientist's own first observation.
- **Every other surface is filtered per scientist.** Under fog, in the per-agent
  arms, each surface listed in section 2.4 is built from one scientist's view:
  - the compaction record (`build_state_snapshot`, `state_snapshot_message`)
    takes the scientist id, lists only that scientist in `agents`, lists nodes
    from its `known_nodes` instead of every scientist's `visible_resources`, and
    carries only its own commands and target zone;
  - `recent_commands` passed to any render is the scientist's own command log;
  - `commanded_targets` passed to any render holds only the scientist's own
    target;
  - `format_observation` gets a one-entry `all_obs` (the scientist's own
    observation), so TEAM STATUS falls back to `visible_agents`, in the action
    result, the clock result, `observe` and the terminal render.
  A single function, `fog_view(env, agent_id)`, returns the filtered inputs, and
  every surface reads through it, so a new surface cannot bypass the filter by
  accident. Full-vision runs do not call it and stay byte-identical.
- **Leak test (WP4).** A fake-provider per-agent episode on `fog_r60_1x`, run
  long enough to reach a compaction (a small context budget forces one) and the
  terminal output, captures every string the model receives: step payloads,
  `observe`, clock results, action results, the compaction record, the command
  log and the terminal render. For each scientist the test builds the allowed
  set from the sim's own observations (zones, nodes and agents within its range
  on the ticks it observed, plus its `known_nodes`, which include what it was
  told) and asserts that no node id, zone-resource pair, teammate position or
  teammate command outside that set appears in any captured string.
- **Centralized under fog.** The commander sees each scientist's fogged
  observation (the union of their views), the team block as today, and a team
  `known_nodes`. Messaging is disabled: one controller has no one to tell. The
  centralized arm is the "perfect free channel" reference for the per-agent
  arms.

### 4.4 Traces

- A `send_message` call is an ordinary step row with its arguments and a
  `message_receipt` field.
- Every per-agent step row that renders an observation adds `inbox_rendered`: the
  `(from, tick, seq)` keys of the messages shown on that turn, so uptake can be
  computed from the trace alone.
- Every row adds `known_node_count` and `unseen_zone_count`.
- Every wake by message is a `wake_on_message` control row (scientist, tick,
  the waiting call it cut short, ticks cut), and RESULT_JSON's `per_agent` block
  counts them, so the effect of waking can be read per episode.
- The header records `messaging` (on or off), the bandwidth block and
  `perception_range`.
- RESULT_JSON's `per_agent` block adds `messages_sent`, `bandwidth_charged` and
  `messages_received`.
- The sim metrics log already counts messages and bandwidth per agent per tick;
  the readouts cross-check against it.

### 4.5 Clocks and the per-agent scheduler

- **A send is a command.** In the per-agent runner, `send_message` queues in the
  round's dispatch batch like any action, so the round advances one tick. The
  message reaches the sim with the batch at tick t, is delivered while tick t + 1
  is processed, and appears in the recipients' observation for t + 1. Teammates
  who decided at t saw the state at t, so nobody reads a message in the round it
  was sent. The sender is ready again at t + 1, as after any command.
- **A send costs a turn.** On the stopped clock that is one tick. On the
  own-latency clock the thinking time is charged as for any decision. Talking
  therefore has a real price under latency, which is the point of card A1 on the
  latency clocks.
- **Wake on message.** In the messaging arm a scientist waiting in `wait_for`
  or `advance_ticks` becomes ready on the first tick an unread message for it
  arrives. `SchedulerHooks` gains `has_unread(agent_id)`, checked in
  `_check_waiters`. Delivery ticks are deterministic given the actions, so the
  schedule stays deterministic. The silent arm never has unread messages, so the
  hook is inert there. `--wake-on-message off` disables it, for the Luna arm in
  section 9 that measures what waking is worth.
- **Batch dispatch and the side channel.** A send no longer appears as the
  sender's `action_executed`, so the batch resolver must not wait for or expect
  `action_executed == send_message`: a send resolves from its receipt in the
  next observation. WP4 acceptance includes a round in which one scientist sends
  and the other moves, and asserts the round advances exactly one tick and both
  results resolve.
- **Delivery tick, pinned.** A send committed in the batch against tick t is
  processed with tick t + 1, appears in the recipients' observation for t + 1,
  and is rendered in each recipient's first turn at or after t + 1. WP1 pins the
  sim half (a send read before the tick request appears in that tick's
  observation, with the #292 `actions_sent` count) and WP4 pins the runner half
  (the recipient's next rendered `inbox` contains it, whether it was waiting or
  deciding).
- **Stopped clock and centralized.** No change: centralized runs have no
  `send_message`.
- **The matched-cadence clock** (for the P1 gate, section 9). New option
  `llm_agent.py --assigned-latency-ticks N`, valid with the paused non-blocking
  clock. Every model turn that sends a command (an action tool or
  `send_message`) is charged exactly N ticks to the scientist that made it: the
  command lands N ticks after the observation it answered, through the same
  `pending_charge` path the latency clocks use (`llm_agent.py:2527-2531`), and
  centrally through the same clock advance (`llm_agent.py:2532-2548`). Turns
  that send nothing (observe, `wait_for`, `advance_ticks`, rejected calls, a
  reply with no tool call) are charged 0, and the clock tools stay available.
  The existing injected-latency path is not used: it bills every turn,
  observes included, and removes the clock tools, so the realized command gap
  would depend on how often a model polls. A constant charge per command gives
  every model the same added delay. It does not reproduce the scripted K-gate,
  which only sets a minimum spacing that overlaps the running action: the charge
  adds N ticks of dead time to every command and makes every decision N ticks
  stale (Amendment 1, `p1_arm_check.md`). The
  manifest records `assigned_latency_ticks`, and the realized per-scientist
  gap is reported beside survival as for every clock.

## 5. Scripted controllers

All share one new module, `tools/baselines/fog_memory.py`: a `SightingMemory`
fed by the bridge listener, frontier selection on the route graph, claim
bookkeeping, and message encoding and decoding. `heuristic_agent.py` gains
`--fog-memory {off,private,channel,shared}`. The default `off` keeps every
existing command line and trace unchanged.

**Memory.** Per node: zone, type, last quantity, `quantity_max`, `regen_rate`,
accessible, tick, source. Updated from every observation of the scientist, every
tick, not only on decision ticks. Predicted quantity at tick t is
`min(qmax, q + regen * (t - t_seen))`. `zones_seen` holds every zone whose center
was in range.

**`heuristic_mem`** (`--fog-memory private --lane-assignment`), the blind twin,
and the oracle when run on `fog_open_1x`. It changes `pick_action` in three
places and nowhere else:

1. Step 6 reads the union of the current `visible_resources` and the remembered
   nodes, with predicted quantities.
2. Explore first: if no known accessible node of the critical raw type has a
   positive predicted quantity, the frontier (zones not seen, not the outpost) is
   not empty, the scientist carries nothing, has an empty slot, has nothing to
   gather here, and is not recharging at the outpost, it moves to the frontier
   zone with the shortest path distance. Ties go to the lower zone id for even
   scientists and the higher one for odd scientists, so two blind scientists at
   the hub fan out.
3. When the frontier is empty, the stock step 7 runs unchanged. By then every
   zone has been seen, so step 6 already knows every node.

On a full-vision config every zone is seen from tick 0 and every node is
visible, so the three changes do nothing and `heuristic_mem` on `fog_open_1x` is
the heuristic v2 with full vision. That is the oracle.

**`heuristic_comms`** (`--fog-memory channel --lane-assignment`): `heuristic_mem`
plus the real channel. Messages go out only on the scientist's decision turns,
alongside its action, so the command gap limits talk as it limits action.

- Send, in priority order, while the budget allows and at least one teammate is
  in comm range (`can_send_message.agents_in_comm_range`); otherwise keep the
  items queued:
  1. a `claim` (Intent) for the zone and type of every move it starts toward a
     gather target or a frontier zone (cost 1);
  2. a `sighting` for every node it has seen whose quantity changed by 5 or more
     since it last reported that node, or that it never reported, nodes of the
     teammate's assigned lanes first (cost 2 each).
- Receive, from the unread queue, every tick: a sighting overwrites the memory
  entry if its tick is newer; a claim records `(zone, type) -> (sender, expiry =
  tick + eta + 120)`.
- Choose: a frontier zone claimed by a teammate is skipped while another exists.
  A gather target of the same type in a zone a teammate claims is skipped while
  another target with predicted quantity at least 5 exists.

**`heuristic_shared`** (`--fog-memory shared --lane-assignment`): one team memory
fed by every scientist's observations every tick, no messages, no cost. A
diagnostic ceiling on what the channel could carry, never a witness.

**Seeded-mistake teammate** (`--mistake-agent 1 --mistake-rate 0.1`), for the
error-survival check of both cards. On each of its decision turns the named
scientist, with probability 0.1, replaces its chosen action by a mistake:
a move to a uniformly chosen zone other than its current zone and its intended
target. Draws come from `random.Random(f"mistake:{seed}")`, one draw per
decision turn plus one for the zone, so the mistakes are reproducible per seed
and do not touch any sim stream. Its messages stay truthful: a mistake is in
what it does, not what it says. The pairings:

- scripted: `heuristic_comms` with both scientists competent against
  `heuristic_comms` with scientist 1 mistaken, and the same pair for
  `heuristic_mem`, on `fog_r60_1x`;
- LLM: Luna controls scientist 0 (per agent, messaging on), and scientist 1 is
  `heuristic_comms`, competent or mistaken. This needs mixed seats in the
  per-agent runner (`--scripted-seat 1:heuristic-comms`, WP4), the same
  scripted policy as the fake-policy check below.

If the ordering of controllers flips between the competent and the mistaken
teammate, the card records that the axis measures robustness to teammates'
errors (template field 8).

**Per-agent parity check.** `heuristic_fake_policy.py` gains the same memory and
the comms rules through the LLM tool surface (`send_message`, `inbox`). It runs
per agent under `llm_agent.py --provider fake --fake-policy heuristic-comms`, at
no cost. This is the end-to-end test of the LLM messaging path, not a reference.

**Matrix cells.** `run_level_matrix.py`:

- `SCRIPTED_CONTROLLERS` gains `heuristic_mem`, `heuristic_comms` and
  `heuristic_shared`, dispatched in `build_command` with the flags above. `dp_replay`
  runs the fog cells unchanged.
- A new family `fog` in `AXIS_FAMILY_LEVELS`: `FOGOPEN` (`fog_open_1x`),
  `FOGR140`, `FOGR100`, `FOGR60`.
- Condition ids follow `controller_level_arm`: `heuristic_mem_FOGOPEN_k16` is the
  oracle and `heuristic_mem_FOGR60_k16` its blind twin. Scripted cells also run
  with the per-scientist gate (`--action-interval-scope per_agent`, arm
  `per_agent_k<K>`, which `scripted_cells` already names), the scripted match
  for the per-agent LLM arms on the matched-cadence clock (section 9).
- Mistake cells are separate controllers, `heuristic_mem_mis` and
  `heuristic_comms_mis` (scientist 1 mistaken at rate 0.1), for example
  `heuristic_comms_mis_FOGR60_k16`. The analyzer groups by the cells'
  `controller` and `level` fields (`analyze_level_matrix.py:477`), not by
  parsing the id.

## 6. Readouts

A new pure module, `tools/experiments/fog_readouts.py`, called by
`behavioral_readouts.py` when the condition's `perception_range` is below the
map extent. Inputs: the episode config, the sim metrics log (per tick, per agent:
position, action type, messages, bandwidth used), and the controller's trace (LLM
step rows) or action log (`heuristic_agent.py --action-log`, extended with gather
node ids, claims and message receipts).

| readout | definition | source |
|---|---|---|
| map coverage | fraction of zones whose center was within R of some scientist by tick t (t = 1000, 2000, 4000, end), team and per scientist; plus discovery time, the first tick every node-bearing zone was seen | metrics log positions, config zones, R (power-down ticks reduce R by 0.75; flagged, not modeled) |
| revisit efficiency | productive arrivals over all arrivals at non-outpost zones; productive means a gather starts before leaving | metrics log positions and action types |
| dry arrivals | arrivals at a zone the scientist moved to for a gather where nothing of the wanted type was gatherable | action log or trace (move target, next outcome) |
| oracle gap | seed-paired difference in survival fraction, oracle minus twin, same K; mean with 95 percent bootstrap interval over seeds; and the tolerance shift under D8-v3 | summary.jsonl of both cells |
| sighting-to-gather latency | per node, ticks from the first time any scientist had it in view to its first gather by any scientist; median over nodes | metrics log positions plus gather node ids |
| messages per episode | sends per scientist and in total, by kind and by receipt status | trace receipts, cross-checked with the metrics log |
| bandwidth utilization | units charged over units available (max plus refills over the episode), and the share of ticks at zero budget | metrics log `bandwidth_used` and the config |
| message uptake | share of delivered sightings and claims that change the recipient's next move within N = 120 ticks of being rendered: a sighting of zone z is taken up if the next move targets z; a claim of (z, type) is taken up if a move toward z for that type is replaced or not issued. A placebo rate from shuffled message zones is reported beside it | trace `inbox_rendered` and step rows; action log for scripted |
| wake events | wakes by message per scientist per episode, the ticks of waiting they cut short, and the share followed by a changed command | `wake_on_message` rows |
| duplicate trips | pairs of trips by different scientists to the same zone for the same type whose travel intervals overlap, over all trips | action log or trace, metrics log arrivals |

Metrics that need a new sim field are not proposed. Adding a field to
`TickMetrics` would change the metrics hash of all 16 witness conditions.

## 7. Determinism and the witness

- **The 16 existing conditions stay identical.** They send no messages and see
  everything. WP1 must pass both references on all 16 with the release binary:

  ```
  cargo build --release
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/baseline_bevy018.json \
      --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/bevy019_full.json \
      --sim-binary target/release/thaw-sim
  ```

  What could break them, and the guard for each:
  - moving `SendMessage` out of the action path: no condition sends one;
  - removing `handle_send_message`: it is a no-op when no message is sent, and
    the order tests change with it;
  - receipts: a world resource left out of the snapshot;
  - `refill_every_ticks`: read from the config, not stored in the component,
    and not serialized when it is 1 (section 4.1);
  - `perception_noise_range`: when absent it equals `perception_range`, so every
    noise factor and every draw is the value it is today;
  - `message_receipts` and the new score counter: skipped on the wire when empty
    or zero, so the 16 conditions' observations and scores serialize to the same
    bytes.
- **Economy invariance is claimed on two hashes.** For a fogged member, the
  `dp_replay` metrics hash and score hash must equal `econ_m133_b50_1x`'s. Its
  snapshot hashes cannot: `PerceptionRange` is a saved component
  (`snapshot.rs:397`), and the perception stream advances once per node in view,
  so it sits at a different word position. The snapshot hashes differ by
  design, and the fog witness record says so. P1 does not change how the
  perception stream draws.
- **Messaging draws nothing.** Cost, range, receipts and delivery are
  deterministic functions of the actions. No stream is added. A Rust test checks
  that every `SimRngs` stream position is the same after 300 ticks with and
  without messages on a fogged config.
- **Fog conditions get their own record.** After WP2,
  `tools/engine/witness.py --record docs/reboot/witness/fog_p1.json --conditions
  fog_open_1x,fog_r140_1x,fog_r100_1x,fog_r60_1x`. Recording it is an owner
  decision, as for any reference. Its record states that the four metrics
  hashes and score hashes equal each other and `econ_m133_b50_1x`'s, that
  `fog_open_1x`'s snapshot hashes equal `econ_m133_b50_1x`'s, and that the three
  fogged members' snapshot hashes differ from those by design (saved
  `PerceptionRange`, perception stream position).
- **The LLM runner.** Wake-on-message and inbox accumulation depend only on
  delivery ticks, which depend only on actions and their landing ticks. The
  scheduler stays deterministic given the latency values.

## 8. Work packages

Each package lists the files it owns. No two packages edit the same file except
where the order says so.

### WP1: the wire path (Rust, protocol, bridge)

- Owns: `thaw-protocol/src/{types,wire,lib}.rs`, `thaw-protocol/Cargo.toml`,
  `thaw-sim/src/systems/{input,communication,output}.rs`,
  `thaw-sim/src/main.rs` (system order and its tests),
  `thaw-sim/src/ecs/resources.rs`, `thaw-sim/src/config/mod.rs`,
  `thaw-sim/src/net/protocol.rs`, `thaw-sim/src/snapshot.rs` (only to confirm
  receipts are excluded), `openreward/zmq_bridge.py`, `tools/smoke_test.py`,
  `docs/api.md`, `thaw-rules.json` and its generator.
- Depends on: nothing. Start first.
- Work: section 4.1, including `perception_noise_range` and the counting
  split.
- Tests:
  - Rust: a scientist mid-move sends a message and its route progress keeps
    increasing; a gather in flight completes while its scientist sends; three
    sends in one tick deliver up to the budget with `no_bandwidth` receipts for
    the rest; `too_long` charges nothing; a targeted send out of range gives
    `out_of_range`; attempted, charged and delivered counts in the score and
    the metrics log (section 4.1); receipts are drained the same tick and
    absent from snapshots; `refill_every_ticks = 10` refills on multiples of 10
    only; every stream position is equal with and without messages; with
    `perception_noise_range` absent, every observation of a 300-tick run is
    byte-identical to the current build's, and with power forced down the noise
    factor uses both ranges times 0.75; an observation, episode info and score
    with no messages serialize to the same JSON and MessagePack bytes as today.
  - Delivery tick: an action-socket send followed by `advance_ticks` with
    `actions_sent` appears in the recipients' observation for that tick and not
    the one before (section 4.5).
  - Python: `openreward/test_zmq_bridge_actions.py` gains unread-queue tests;
    `tools/smoke_test.py` gains `test_send_message_side_channel` (register two
    agents, start a move, send, check delivery, receipt, debit and that the move
    continues).
- Acceptance:

  ```
  cargo fmt --check && cargo clippy --workspace -- -D warnings && cargo test --workspace
  cargo build --release
  .venv/bin/python tools/smoke_test.py
  .venv/bin/python -m pytest -q openreward/test_zmq_bridge_actions.py
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/baseline_bevy018.json --sim-binary target/release/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/bevy019_full.json --sim-binary target/release/thaw-sim
  ```

  `protocol-0.7.0` is tagged after WP4 merges (section 4.1).

### WP2: fog map, generator, certification

- Owns: `tools/levels/fog_configs.py`, `tools/levels/test_fog_configs.py`,
  `tools/levels/test_level_schedules.py`, `episodes/fog_*.toml`,
  `episodes/schedules/schedule_fog_*_exhaustive.json`,
  `tools/baselines/dp_replay_agent.py` (config-derived node map),
  `docs/reboot/witness/fog_p1.json` once the owner accepts it.
- Depends on: nothing to start. The snapshot-hash half of the invariance check
  waits for WP1. Calibration steps 3 to 5 wait for WP3's `heuristic_mem`; until
  then `tools/probes/p1/fog_probe.py` gives the same controller.
- Work: section 3.6 steps 1, 2 and 5, and the calibration runs of steps 3 and 4
  with WP3.
- Tests: generated equals committed; each member differs from
  `econ_m133_b50_1x` in `agents.perception_range` and `agents.bandwidth` only;
  every fog schedule copy differs from its source in `config` only and verifies
  with `--verify-only` (`assert_schedule_verifies_feasible`; the source's
  `verified_min` is 8.94, so these pairs join a separate list, not
  `PRIMARY_PAIRS`, which requires 10); `dp_replay` maps nodes from the config and
  never reads `visible_resources` for the map.
- Acceptance:

  ```
  .venv/bin/python tools/levels/fog_configs.py --verify
  .venv/bin/python -m pytest -q tools/levels/test_fog_configs.py
  .venv/bin/python -m pytest -q tools/levels/test_level_schedules.py
  .venv/bin/python tools/engine/witness.py --record /tmp/fog_check.json \
      --conditions fog_open_1x,fog_r140_1x,fog_r100_1x,fog_r60_1x --sim-binary target/release/thaw-sim
  ```

  and every record in `/tmp/fog_check.json` carries the metrics and score hashes
  recorded for `econ_m133_b50_1x` in `docs/reboot/witness/bevy019_full.json`
  (compared by a few lines of Python, since the condition names differ), and
  `fog_open_1x`'s snapshot hashes match that record too. The fogged members'
  snapshot hashes are not compared (section 7).

### WP3: scripted controllers and matrix cells

- Owns: `tools/baselines/fog_memory.py` (new), `tools/baselines/heuristic_agent.py`,
  `tools/baselines/heuristic_common.py` (the stubs go),
  `tools/baselines/test_fog_memory.py` (new),
  `tools/experiments/run_level_matrix.py` (fog family, scripted controllers),
  `tools/experiments/test_run_level_matrix.py`. Deletes `tools/probes/p1/` when
  its controllers reproduce the probe numbers.
- Depends on: WP1 for the channel and the bridge listener (`heuristic_comms`
  only; `heuristic_mem` and `heuristic_shared` can land first against the current
  bridge). WP2's configs for the matrix family.
- Work: section 5, including the seeded-mistake teammate and the `_mis`
  controllers, and per-scientist gate cells for the fog family.
- Tests: memory update and prediction; frontier choice and tie-breaks on the
  `econ_m133_b50_1x` graph; claim expiry; a replay test that `--fog-memory off`
  gives the same trace as today on `latstress_1x`; `heuristic_mem` on
  `fog_open_1x` issues no exploration moves; the mistake draws are the same for
  a seed across runs and zero at rate 0; `--plan-only` lists the new cells.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/baselines/test_fog_memory.py
  .venv/bin/python -m pytest -q tools/experiments/test_run_level_matrix.py
  .venv/bin/python tools/experiments/run_level_matrix.py --plan-only --family fog \
      --conditions heuristic_mem_FOGOPEN_k16,heuristic_mem_FOGR60_k16,heuristic_comms_FOGR60_k16,heuristic_comms_mis_FOGR60_k16
  ```

  plus a free run of `heuristic_mem` on FOGOPEN and FOGR60 at global K = 16 and
  24 and per-scientist K = 32, seeds 1-10, whose means are within 0.03 of the
  probe's (section 3.4 and 9.1, from `res8.jsonl`, `res9.jsonl` and
  `res10.jsonl`).

### WP4: LLM surface and LLM cells

- Owns: `openreward/server.py`, `openreward/observation.py`,
  `tools/baselines/llm_agent.py`, `tools/baselines/agent_scheduler.py`,
  `tools/baselines/heuristic_fake_policy.py`, their tests
  (`openreward/test_local.py` where it pins text,
  `tools/baselines/test_llm_agent_per_agent.py`,
  `tools/baselines/test_agent_scheduler.py`), the legibility checker
  `tools/experiments/legibility_probe.py` (new, the questions and answers of
  section 9 as data, a zero-cost fake-provider test), and the LLM half of
  `run_level_matrix.py` after WP3 has merged its half.
- Depends on: WP1 (receipts, unread queue, listener). WP3's `fog_memory.py` for
  the known-map block and the fake policy.
- Work: sections 4.2 to 4.5, including `fog_view`, `--assigned-latency-ticks`,
  `--wake-on-message on|off`, the wake log and `--scripted-seat`.
  `run_level_matrix.py` gains `--messaging off,on`, valid only with per-agent
  cells; messaging cells take the suffix `_peragentmsg` (no `_` inside), and
  `centralized_condition_id` and the analyzer learn it. It also gains an arm
  `assigned<N>` (for example `assigned32`) that passes
  `--assigned-latency-ticks N` on the paused clock, and a `--scripted-seat`
  passthrough for the error-survival cells.
- Tests:
  - the leak test of section 4.3, over every surface: step payload, `observe`,
    clock result, action result, compaction record, command log and terminal
    render;
  - `inbox` survives a payload over budget; a message delivered while the
    recipient waits wakes it on the delivery tick, logs a `wake_on_message`
    row, and does not wake it with `--wake-on-message off`;
  - the runner half of the delivery-tick test (section 4.5);
  - a batch round with one send and one move advances exactly one tick and
    resolves both, without waiting for `action_executed == send_message`;
  - `--assigned-latency-ticks 32`: every command lands exactly 32 ticks after
    its observation, per scientist, and observes and waits cost 0;
  - receipts appear in the trace; centralized runs have no `send_message`;
  - payloads, prompts and traces for every existing full-vision condition are
    unchanged byte for byte.
- Acceptance:

  ```
  .venv/bin/python -m pytest -q tools/baselines/test_llm_agent_per_agent.py
  .venv/bin/python -m pytest -q tools/baselines/test_agent_scheduler.py
  .venv/bin/python -m pytest -q openreward/test_local.py
  .venv/bin/python tools/baselines/llm_agent.py --provider fake --fake-policy heuristic-comms \
      --architecture per-agent --messaging on --synchronous --no-realtime \
      --sync-tool-mode nonblocking --config fog_r60_1x --seed 1
  ```

  The fake-policy episode must show sends, receipts and `inbox_rendered` rows,
  and survive within 0.05 of `heuristic_comms_FOGR60_k1` seed 1. After WP4
  merges, tag `protocol-0.7.0`.

### WP5: readouts

- Owns: `tools/experiments/fog_readouts.py` (new),
  `tools/experiments/test_fog_readouts.py` (new), fixtures under
  `tools/experiments/fixtures/fog/`, and the hook in
  `tools/experiments/behavioral_readouts.py`.
- Depends on: the trace fields in section 4.4, which are fixed here, so it can
  start at once against synthetic fixtures. Real fixtures come from WP3 and WP4
  runs.
- Tests: each readout on a hand-built fixture with a known answer; the placebo
  uptake is computed from the same fixture; coverage on a full-vision fixture is
  1.0 from tick 0.
- Acceptance: `.venv/bin/python -m pytest -q tools/experiments/test_fog_readouts.py`
  and `behavioral_readouts.py` on a WP3 run directory prints the fog block.

**Order.** WP1, WP2 and WP5 start together. WP3 starts with `heuristic_mem` at
once and adds `heuristic_comms` after WP1. WP4 starts after WP1 merges. Nothing
paid starts until WP1 to WP4 are merged and section 9's phase A has passed.

## 9. Experiment plan

### 9.1 Pre-declared cadence

The P1 gate runs at one command gap, fixed now: **K = 16 for the team**, the
gap at which the scripted oracle gap was first measured (section 3.4). In the
scripted K-gate that means one dispatch per 16 ticks across both scientists
(scope `global`). A per-agent LLM team whose scientists each pay 16 ticks per
command issues two commands per 16 ticks, twice that rate, and a probe shows it
matters: with the per-scientist gate the blind team loses nothing at 16 ticks
per scientist and loses 0.14 of the horizon at 32 (`res10.jsonl`, seeds 1-10):

| per-scientist gate | oracle | blind | shared | oracle minus blind | shared minus blind |
|---|---|---|---|---|---|
| 16 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 |
| 32 | 0.950 (median 0.985) | 0.810 | 0.896 | 0.140 [0.098, 0.184] | 0.086 [0.050, 0.117] |

So the matched-cadence arm charges **32 ticks per command per scientist** in
the per-agent architecture (team cadence 16) and 16 per command in the
centralized architecture (`--assigned-latency-ticks`, section 4.5). The
matched scripted references are `heuristic_*` at `per_agent_k32` and at `k16`
(global). The run arm name is `assigned32` for per-agent cells and `assigned16`
for centralized ones.

### Phase A: scripted (free)

| step | cells | seeds | purpose |
|---|---|---|---|
| A1 | `dp_replay` on the four members, K = 1 | 1 | certification and economy invariance |
| A2 | `heuristic_mem` on FOGOPEN, FOGR140, FOGR100, FOGR60; global K in {1, 4, 8, 12, 16, 20, 24, 32} and per-scientist K in {16, 24, 32, 48} | 30 | oracle and blind curves, tolerances (D8-v3), oracle gap per R |
| A3 | `heuristic_comms` and `heuristic_shared` on FOGR60, same K grids | 30 | comms witness and its ceiling |
| A4 | `heuristic_comms` vs `heuristic_mem` on FOGOPEN, global K 16 and per-scientist K 32 | 30 | channel value under full vision, expected to be nothing |
| A5 | error survival: `heuristic_mem` and `heuristic_comms`, each competent and with scientist 1 mistaken (`_mis`), on FOGR60 at global K 16 and per-scientist K 32 | 30 | card field 8 for both cards |
| A6 | fake-policy comms, per agent, FOGR60, paused and `assigned32` | 3 | LLM path parity, the leak test on a full episode |

Pass conditions, all pre-declared:
- A1: all four win; metrics and score hashes equal `econ_m133_b50_1x`'s.
- A2: at **global K = 16** and at **per-scientist K = 32**, the oracle holds by
  D8-v3 (median survival fraction at least 0.9) on FOGOPEN, and the seed-paired
  oracle gap on FOGR60 (oracle minus blind) has a 95 percent interval above
  zero. The D8-v3 tolerances of oracle and blind twin are reported with their
  bootstrap intervals. This is **"oracle gap positive and scripted tolerance
  measured"**, the scripted half of the gate. If it fails at both pre-declared
  cadences, the condition does not go to phase B; section 3.6 step 4 applies.
- A3: at the same two cadences, `heuristic_comms` minus `heuristic_mem` has a
  95 percent interval above zero. If it does not, card A1 records that the
  scripted channel does not help on this condition. Phase B still runs,
  because the gate is about ordering models, not about the channel.
- A4: the channel is equivalent to silence under full vision: the 90 percent
  interval of the seed-paired difference lies inside [-0.02, 0.02] (two
  one-sided tests at 5 percent). An interval outside the margin means the
  scripted channel changes behavior without new information, and the card says
  so.
- A5: both pairs are reported. If `heuristic_comms` beats `heuristic_mem` with
  competent teammates but not with a mistaken one, or the reverse, the card
  records that the channel's value depends on teammate reliability.
- A6: the WP4 acceptance criteria hold on a full episode.

### Phase B: paid

**Entry conditions**, all required before the first paid call:
1. The P0 per-agent fairness gate result is recorded in the manifesto's P0
   status. It is not recorded on `reboot/manifesto` today; the runs exist in
   `rebuttal/runs/reboot_p0_fairness_v1` in the running checkout.
2. The #292 fix is present: `actions_sent` on every advance and `setup()`
   waiting for every agent's first observation (both on `reboot/manifesto`).
3. WP1 to WP5 are merged, including the delivery-tick tests and the leak test.
4. Phase A passed (A1, A2, A6), with its batch committed.
5. The model passed the legibility probe (below). A model that fails is
   reported as "rule not legible" and is not run in B1 or B2.
6. The owner authorized the batch in its README.

**Models and instrument.** `openai.gpt-5.6-luna` and `openai.gpt-5.6-terra`
through Mantle, as in the P0 fairness gate: reasoning effort low, stateless
conversation, explicit cache. The gate arm is per-agent with messaging on,
wake on message on, `assigned32`, 18000-tick horizon.

**Costs.** Measured paused-clock costs per 18000-tick episode on
`econ_m133_b50_1x` (medians over the listed runs):

| model and architecture | USD per episode | turns per episode | source |
|---|---|---|---|
| Luna, centralized | 1.21 | 649 | `reboot_p0_fairness_v1`, 6 episodes |
| Luna, per-agent (both scientists) | 1.31 | 715 | `reboot_p0_fairness_v1`, 6 episodes |
| Terra, centralized | 12.96 | 694 | `seed_p_terra_econ`, 8 episodes |

The cost per turn is steady across clocks: Luna 0.0019 USD paused and on the
replay clock at rate 8, Terra 0.0187 and 0.0188 (`econ_probe_lrate-luna`,
`econ_probe_s3-terra`). So an episode costs about its turn count times that
rate. Assumptions for the matched-cadence arm, to be replaced by B0's
measurement:
- the assigned charge replaces some waits and adds some re-observing, so turns
  are 1.0 to 1.2 times the paused count; plan at 1.2;
- messaging adds turns (a send is a turn); plan at 1.15;
- Terra per-agent costs Luna's per-agent ratio (1.31 / 1.21 = 1.08) times
  Terra centralized.

That gives, per episode: Luna per-agent messaging 1.31 x 1.2 x 1.15 = 1.8 USD;
Luna per-agent silent 1.6; Luna centralized 1.45; Luna with one scripted seat
about 0.9; Terra per-agent messaging 12.96 x 1.08 x 1.2 x 1.15 = 19.3 USD. The
plan uses 2.0 and 20.

**Ledger and caps.** A new ledger, `rebuttal/runs/reboot_p1_spend.jsonl`, with
`--max-spend-usd 350` across all P1 batches, and a phase cap per batch through
the same ledger:

| batch | cells | seeds | planned USD | phase cap |
|---|---|---|---|---|
| B0 | legibility probe, both models; Luna smoke episode (FOGR60, gate arm); Luna descriptive pilot on the plain paused clock (FOGR60, messaging) | 2 x 8 questions each; 1; 3 | 10 | 15 |
| B1 | Luna, FOGR60, gate arm | 20 | 40 | 70 |
|    | Luna, FOGOPEN, gate arm (full-vision control) | 10 | 20 | |
| B2 | Terra, FOGR60, gate arm, sequential (below) | 5, then 4 more | 100 to 180 | 240 |
|    | Terra, FOGOPEN, gate arm (full-vision control) | 3 | 60 | |
| B3 | Luna descriptive arms on FOGR60, in this order: per-agent silent (`assigned32`); centralized (`assigned16`); messaging with `--wake-on-message off`; one scripted seat, competent and mistaken | 8; 8; 8; 6 + 6 | 52 | 60 |

B0 to B2 plan 230 to 310 USD. B3 runs only from what is left under the
350 USD total, in the order listed, and an arm that does not fit is dropped
whole. If B0 measures Luna's gate-arm cost above 2.5 USD, every estimate is
scaled by the measured ratio and Terra's fogged seed count is recomputed before
B2 as the largest count up to 9 that fits B2's cap beside 3 control seeds; the
final look is then at that count. If it is below 7, stop and ask the owner. The
seeds are 1 to 20 for every arm, so arms share seeds and pair.

**Legibility probe** (B0; gates B1 and B2). Each model gets the gate arm's
system prompt, initial prompt and one fogged observation with an inbox, and
answers each question in one call with no tools. Answers are short and graded
by a fixed checker (`tools/experiments/legibility_probe.py`, WP4) against the
config:

1. What does a sighting cost, and a claim? (2 and 1 units)
2. What does a 40-byte note cost? (3 units: 1, plus 2 for the 24 bytes past
   the first 16)
3. How fast does your budget refill, and what is its maximum? (1 unit every
   10 ticks; 10)
4. You send a claim to a teammate 250 units away. What is the receipt status,
   and are you charged? (`out_of_range`; yes, 1 unit)
5. You send a 150-byte note. What is the receipt status, and the charge?
   (`too_long`; 0)
6. From your zone, with perception 60, can you see: a node in a zone 80 units
   away; the outpost's power buffer; a teammate 50 units away? (no; yes; yes)
7. `known_nodes` lists 30 units at a node you last saw 600 ticks ago. Is 30
   the node's quantity now? (no; it is the last known value, and the node may
   have regrown or been gathered since)
8. You send a message in the round decided at tick t. On which tick's
   observation does your teammate first have it? (t + 1)

A model passes with at least 7 of 8 correct in each of 2 repetitions. The
prompt excerpt, the questions, the answers and the pass rate go on both cards
(template field 7).

**Terra's sequential rule.** Terra runs 5 fogged seeds, then an interim look,
then 4 more. The interim look can only stop the batch, never pass the gate:
- ceiling: Terra's 5 and Luna's 20 fogged means are both at least 0.95; stop,
  and go to the ceiling fallback;
- futility: Terra's 5-seed mean is within 0.03 of Luna's mean and inside
  Luna's 95 percent interval; stop, and record the kill.
Otherwise run the 4 more seeds and decide on 9. Luna's arm is fixed at 20
seeds. The Terra full-vision control runs after the fogged seeds.

**Decision rules** (on survival fraction over the 18000-tick horizon;
intervals are 95 percent percentile bootstrap over seeds, 10,000 resamples,
RNG seed 0; win rates with Clopper-Pearson intervals are reported beside them):

- **After B1, before any Terra spend.** If Luna's fogged mean is at least 0.95,
  a ceiling is likely for both models: switch to the ceiling fallback now
  (below) and run B1 there before B2. If Luna's fogged mean is below 0.3, run the
  first 2 of Terra's fogged seeds (about 40 USD) and look before the other 3,
  to check that the condition is not below both models' floor.
- **The gate passes** when Luna's and Terra's fogged intervals do not overlap
  on the declared condition, at Terra's final look (9 seeds unless recomputed).
- **Attribution to fog.** The ordering is attributed to fog when the
  full-vision controls show no gap of the same sign and size: the lower model
  on the fogged condition has a full-vision mean of at least 0.95, or its
  full-vision interval overlaps the other model's. If the lower model is also
  clearly lower under full vision, the result is an ordering at this cadence,
  reported as such, and not a fog result.
- **Ceiling.** Both fogged means at least 0.95 is a ceiling result, not a kill.
  The declared fallback is `fog_a` (section 3.3, E120B50 drains) at the same
  cadence, built and certified by WP2 at no cost, run as B1 and B2 again inside
  the remaining cap (B3 is dropped). If `fog_a` also gives both models at least
  0.95, P1 records the ceiling and returns to the owner with the next harder
  step (a longer command gap on FOGR60, where the scripted gap is larger).
- **Kill.** The intervals overlap and at least one model's fogged mean is below
  0.95, on the declared condition and, if the ceiling branch ran, on `fog_a`.
  Per the manifesto, P1 has then found no mechanic that orders models with fog
  and messaging on, and the reboot narrows to the latency program and the
  client. The record gives the intervals, the oracle gap and the readouts.
- **Floor.** Both fogged means below 0.3: neither a pass nor a kill; return to
  the owner.
- **Messaging is not on trial for the gate.** B1's full-vision control and B3's
  arms go on card A1 whatever they show.

**The plain paused clock** is a descriptive Luna pilot only (B0, 3 seeds). On
the Tight economy with full vision it saturates (Luna 11 of 12 and Terra 8 of 8
episodes at the horizon, per the coordinator's tally of the runs above), so it
cannot order two models, and the replay clock at a model's own speed would mix
latency with fog.

### Amendment 1 (2026-09-24): the gate arm

Source: `docs/reboot/p1_arm_check.md`, a free investigation run after phase A6
showed the fake heuristic at 0.485 on `assigned32` against 0.842 for the scripted
team at per-scientist K = 32.

What changed and why:

1. **The arm is not derived from the K-gate.** `assigned<N>` adds N ticks of dead
   time to every command and makes each decision N ticks stale. At N = 32 the
   heuristic's realized per-scientist gap is 105 to 118 ticks, where scripted
   K = 32 gives 77.5. That matches the scripted gate only at K = 56 to 64. Of the
   0.458 loss, about 0.19 is dead time, 0.21 is staleness, and the rest is band
   noise. Section 9.1's derivation of 32 per scientist is withdrawn.
2. **Arm selection comes before any fogged paid run.** Luna runs the full-vision
   control, FOGOPEN per-agent with messaging, at N = 16 for 3 seeds.
   - If the mean is at least 0.95, the gate arm is `assigned16`.
   - Otherwise try N = 8 the same way.
   - If neither passes, stop and record why before any further spend.
3. **A7 (free)** runs after N is chosen. The fake seats run in a band of N - 4 to
   N + 4, silent and messaging, on FOGOPEN and FOGR60. The report gives the band
   means and the paired band difference. A6's parity check compares the fake with
   the scripted K = 1 cell and quotes bands.
4. **Scripted references.** The per-scientist K = 32 cell is dropped as the
   comparator. Each model arm is reported beside two references: the fake
   heuristic at the same N, as a band, and the scripted K-gate curve placed on
   the realized-gap axis.
5. **Decision rules.** The pass, attribution, ceiling, kill and floor rules stand.
   Every model arm also reports its realized per-scientist action gap, its charged
   ticks over the horizon and its send count, on FOGR60 and FOGOPEN. The
   attribution test uses the full-vision controls at the arm actually run.
6. **Seeds.** The fogged Tight economy has no seed-dependent world randomness, so
   model seeds vary only model sampling. Seed pairing across models is nominal.
   The bootstrap over seeds stands.
7. **B3** moves to the chosen N. The centralized arm charges N / 2 per command to
   match the per-agent team rate, and is checked the same way.
8. **Costs.** Plan the gate arm at the paused per-episode cost times 1.15 for
   sends. The 1.2 charge multiplier is dropped.
9. **Reporting fix.** Fake-provider rows now report cost 0 under a `fake` pricing
   basis. The A6 record predates the fix; read its cost columns as 0.

## 10. Decisions

Decided by the coordinator on 2026-09-23 after an independent review:

1. **Which map.** The Tight economy fogged (candidate 1); `fog_a` is the
   declared ceiling fallback (section 9).
2. **Oracle controller.** Heuristic v2 (lane assignment) with memory. v1 is not
   a stable oracle: with full vision it reached 0.76 of the horizon at K = 1 on
   the Tight economy (`paper/data/ledger/scripted.csv`) and 0.62 on `fog_a`
   (`docs/reboot/p1_probes/res2.jsonl`).
3. **Piggybacked messages.** No for P1: a send is a turn, and a command under
   the matched-cadence clock.
4. **Wake on message.** On in the messaging arm, logged per episode, with one
   Luna arm that turns it off (B3).
5. **Range-independent perception stream.** Dropped. Economy invariance is
   claimed on the metrics and score hashes only; fogged snapshot hashes differ
   by design (section 7). `perception_noise_range` (section 4.1) keeps the
   noise level the same under fog instead.
6. **Free-text budget.** 120-byte cap, one unit per started 16 bytes past the
   first 16.
7. **Typed kinds offered to the LLM.** Sighting, claim and note.
8. **Memory affordance.** In every fogged arm, silent ones included.
9. **Gate condition.** Replaced by the matched-cadence gate of section 9 (team
   cadence 16, charged as 32 ticks per command per scientist per agent), with
   full-vision controls for both models and `fog_a` as the ceiling fallback.
10. **Recording `fog_p1.json`.** Accepted on the WP1 build once A1 passes, with
    the statement of section 7 about which hashes are equal.

Open, for the coordinator:

11. **The per-scientist charge.** Section 9.1 reads "K = 16 per command" as the
    team cadence, charged as 32 per command per scientist, because the probe
    shows no scripted gap at 16 per scientist. If the coordinator meant 16 per
    scientist, the scripted half of the gate would have no gap at that cadence
    to measure against. *Recommendation:* 32 per scientist.
12. **Terra seeds.** At about 20 USD an episode, 20 fogged Terra seeds do not
    fit in 350 USD with the controls. Section 9 uses a sequential rule ending
    at 9. *Recommendation:* accept; the alternative is a larger envelope or a
    cheaper second model, both owner decisions.

### Decisions taken, 2026-09-23

The coordinator took every decision above as recommended, after an independent
design review. Decision 5 was dropped (section 7), and decision 9 was replaced by
the matched-cadence gate in section 9. Decision 11 is 32 ticks per command per
scientist, which keeps the team cadence at the pre-registered K = 16. Decision 12
is the sequential rule for Terra. The owner delegated these calls for the reboot
work in this thread.

## 11. Card amendments

`docs/reboot/mechanics.md` cards A1 and A2 are amended with this spec:

- A1: the defects list gains the side-channel, receipt, inbox, one-per-tick and
  counting findings of sections 2.3 and 4.1; the witness names the fogged Tight
  economy; the first run is the matched-cadence arm on FOGR60 with Luna, with
  the full-vision control; the error-survival pairing and the legibility
  questions are named; the switches name `--messaging on`,
  `--assigned-latency-ticks` and `--wake-on-message`.
- A2: the random-stream paragraph is corrected (perception noise, not
  corruption draws) and states that fogged snapshot hashes differ by design;
  `perception_noise_range` is added; the defects name every LLM surface that
  leaks; the witness pre-declares the cadences; the first run names the sweep.
- `docs/reboot/agents.md` section 3 points here for the messaging details.

## Appendix: probe commands

All from the repository root, with a release build and the project venv. The
probe configs are written under `episodes/` as `zz_probe_*.toml` and must be
deleted afterwards, never committed.

```
cargo build --release
export THAW_SIM_BINARY=$PWD/target/release/thaw-sim

# The wire path (section 2.3), output in docs/reboot/p1_probes/msg_wire_probe.txt
.venv/bin/python tools/probes/p1/msg_wire_probe.py econ_m133_b50_1x

# Configs
.venv/bin/python tools/probes/p1/map_probe.py copy econ_m133_b50_1x e133b50 10000 100 60
.venv/bin/python tools/probes/p1/map_probe.py fog_a econ_m133_b50_1x 0.5 fog_a 10000 60
.venv/bin/python tools/probes/p1/map_probe.py fog_a econ_m120_b50_1x 0.5 fogam120 10000 60
.venv/bin/python tools/probes/p1/map_probe.py fog_a econ_m133_b50_1x 0.6 fogav6 10000 60

# Static check and exhaustive DP (docs/reboot/p1_probes/dp_candidates.txt)
.venv/bin/python tools/config_feasibility.py analyze episodes/zz_probe_fogam120_r10000.toml
(cd tools && ../.venv/bin/python dp_schedule_optimizer.py \
    ../episodes/zz_probe_fogam120_r10000.toml --trace-out /tmp/schedule_fogam120.json)

# Planned-schedule replay at both ranges (docs/reboot/p1_probes/dp_replay_fogam120.txt)
for r in 10000 60; do
  .venv/bin/python tools/baselines/dp_replay_agent.py --config zz_probe_fogam120_r$r \
      --synchronous --no-realtime --seed 1 --schedule /tmp/schedule_fogam120.json \
      --overrun-tolerance-ticks 0 --action-interval-ticks 1 \
      --action-interval-jitter-cv 0.5 --max-steps 40000 --divergence-policy gate
done

# Heuristic grids: cells are [config, mode, k, seed, extra args]
.venv/bin/python tools/probes/p1/run_probe_grid.py --cells cells.json --out res.jsonl --workers 4
.venv/bin/python tools/probes/p1/summarize.py res.jsonl
```

Result files in `docs/reboot/p1_probes/`:

| file | configs | modes | K | seeds | flags |
|---|---|---|---|---|---|
| `res1.jsonl` | e133b50, R 10000 / 100 / 60 | oracle, blind, shared, nomem | 4 | 1-10 | `--explore index` |
| `res4.jsonl` | e133b50, R 10000 / 60 | oracle, blind | 16, 24, 32 | 1-8 | `--explore index` |
| `res2.jsonl` | fog_a (E133B50), R 10000 / 60 | oracle, blind, shared | 1, 8, 16 | 1-6 | `--explore index` |
| `res3.jsonl` | fog_a (E133B50), R 10000 / 60 | oracle, blind, shared | 1, 8, 16 | 1-3, stopped early | `--explore index --lane-assignment` |
| `res5.jsonl` | fogam120, fogav6, R 10000 / 60 | oracle, blind, shared | 1, 8, 16 | 1-3 | `--lane-assignment` |
| `res6.jsonl` | fogam120, R 10000 / 60 | oracle, blind, shared, nomem | 8, 24 | 1-10 | `--lane-assignment` |
| `res7.jsonl` | fogam120, R 10000 / 60 | oracle, blind, shared (K 16); oracle, blind (K 32) | 16, 32 | 1-10 | `--lane-assignment` |
| `res8.jsonl` | e133b50, R 10000 / 60 | oracle, blind | 24 | 1-10 | `--lane-assignment` |
| `res9.jsonl` | e133b50, R 10000 / 60 | oracle, blind (K 8, 16); shared (K 16, 24) | 8, 16, 24 | 1-10 | `--lane-assignment` |
| `res10.jsonl` | e133b50, R 10000 / 60 | oracle, blind, shared | per-scientist 16, 32 | 1-10 | `--lane-assignment --scope per_agent` |

The first runs (`res1` to `res4`) used the heuristic v1 with `--explore index`.
On the Tight economy they showed no fog cost at any K (oracle and blind within 0.07 of each
other from K = 4 to K = 32), which at first read as "this map is not
fog-ready". The lane-assigned runs (`res8`, `res9`) show a clear cost on the same
map. The difference is the controller: v1 sends both scientists after the same
critical lane, so they explore together and the team's weakness is not
information. That is recorded here so the first reading does not come back.

At K = 1 every seed gave the same survival in every probe, so the K = 1 cells
are one deterministic run repeated, not a sample.

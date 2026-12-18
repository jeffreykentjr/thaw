# Human seat design: one person plays one scientist

The [human and hosted play roadmap](../archive/2026-10-viewer-production/play_roadmap.md) supersedes this document's
open product-direction choices. Public demo first, continuous commander play,
and standing orders are the next target; gameplay belongs in Thaw and service
hosting belongs in Byplay 2.0. The dated sections below preserve the original
single-scientist research-seat design and its implementation record.

Written 2026-09-25 on `wip/human-seat-design`, from `reboot/manifesto` at
`8b070601`. This is the P5 design sprint's spec. It is a plan and reports no
results beyond the two feasibility probes in section 13. Nothing here is
built yet, and the owner's priorities still put the build after the
mechanics set and the art (STATUS, priorities 1 to 3).

Updated 2026-09-25 on `wip/human-seat`: an adversarial review (section 14)
with its fixes made in the text, the coordinator's decisions (section 9),
and HS-1 and HS-2 built (section 15). Updated again on
`wip/human-seat-hs36`: HS-3 and HS-6 built (section 17).

Updated 2026-09-25 on `wip/human-seat-hs4a`: HS-4a built (section 16).

Updated 2026-09-25 on `wip/human-seat-hs4b`: HS-4b built (section 18).

Updated 2026-09-25 on `wip/human-seat-hs5`: HS-5 built (section 19).

Amended 2026-09-25 on `wip/seat-direct-input` from the owner's playtest
feedback: commands send on the gesture, with no confirmation step (section
20). Where sections 4.1 and 18 say a gesture is staged first, section 20
replaces them.

The human seat puts a person in one scientist's place, in the browser, beside
scripted or model teammates. The manifesto (sections 7 and 8) and
`client.md` (stages 3 and 4) set the goal: the person sees exactly what a model
in that seat would see, acts through the same action set, and is logged and
scored the same way.

## Summary of the main calls

1. **A human is a seat in the per-agent runner**, not a new client of the sim.
   The runner already owns the clock, the fog filter, validation, charging,
   the trace and the score. A `HumanSeatPolicy` plugs in where
   `--scripted-seat` policies plug in today (behind the fake provider, zero
   tokens), so every clock arm, trace field and readout works unchanged.
2. **The browser reaches the runner through `thaw-bridge`.** The bridge gains
   a seat route (`/seat/<id>`, a token checked in the WebSocket handshake, one
   seat per connection) that relays to a ZMQ socket in the runner. Probe 1
   shows the bridge side works with the crates it already uses. It also shows
   why the relay must end at the runner and not at the sim's action socket:
   the #292 guard counts actions from every sender.
3. **The seat never receives the spectator stream during play.** It gets a
   seat view built by the runner from the model's own JSON observation
   (`fog_view`, the fog tracker's memory), passed through an explicit
   allowlist; messages reach it only in the tool results the model reads. The spectator header alone would leak the node table,
   the fauna schedule and every scientist's corruption phase.
4. **Clock arms for people.** Probe 2 shows that a slow seat leaves the trace
   byte-identical on the paused and assigned-latency clocks and moves it on
   the replay clock. The recommended study arm is `assigned16`, the P1 and P2
   gate arm, where every command costs the same 16 ticks and nobody's thinking
   time counts. The paused clock is the ceiling reference. A person's own speed
   is measured on a new "live" variant of the replay clock (section 5.3),
   later.
5. **First playable:** the owner plays one full `fog_r60_1x` episode locally,
   in the web viewer's art and follow camera, with a scripted `heuristic-mem`
   or `heuristic-comms` teammate on `assigned16`, then with one Luna teammate.
   Nine work packages, about 19 to 27 agent-days in all, touch no sim code.

## 1. Goals and non-goals

### Goals

- A person plays one scientist for a full episode in the browser, locally,
  with scripted or model teammates.
- Information parity with a model in the same seat, enforced on the server:
  the browser never holds data the seat may not see.
- Action parity: the same tools, arguments, validation, rejections and
  charges as a model's tool calls.
- Clock arms under which human and model rows can be compared, stated per arm.
- Sessions that record, replay and score like model runs.
- A path to mixed teams and to a hosted version, with the owner's open
  questions left open.

### Non-goals

- Implementation beyond the two probes.
- Commander Mode (one person, all scientists). It reuses the same machinery
  and follows the single-scientist seat (decision D9).
- Several people on one team, matchmaking, accounts, Lightyear.
- A study protocol. Section 8.3 lists what one would need.
- Any change to the sim, the witness references, `paper/`, `docs/experiments/`
  or `tools/paper/`.

## 2. What exists to build on

| piece | where | what the seat uses |
|---|---|---|
| Per-agent runner and scheduler | `tools/baselines/llm_agent.py --architecture per-agent`, `tools/baselines/agent_scheduler.py` | one loop per scientist on one runner-owned clock; paused, assigned-latency and replay charges; wake on message and on threat |
| Scripted seats | `--scripted-seat SEAT:POLICY`, `build_fake_provider(..., policy_spec, zero_tokens=True)` | the slot a human policy fills: a policy object behind the fake Responses client, priced at zero |
| Fog filter and memory | `fog_view` (`openreward/server.py:834`), `FogTracker` (`llm_agent.py:1438`), the bridge's unread queue (`openreward/zmq_bridge.py`) | the seat view's inputs: own observation, `known_nodes`, `unseen_zones`, inbox, receipts, fog-safe team block |
| Leak test | `test_no_scientist_surface_leaks_under_fog` (`tools/baselines/test_llm_agent_messaging.py:988`) | extended to every message the seat receives |
| Spectator stream | `--zmq-spectate`, `thaw-protocol/src/spectator.rs` | recording and the after-episode reveal only |
| WebSocket bridge | `thaw-bridge/src/lib.rs` | bounded per-client queues, handshake and write timeouts, client cap; it already reads client frames (and drops them) |
| Viewer | `thaw-viewer/` (native and wasm), art v2, follow camera (`src/camera.rs`), fog view (`src/overlay_fog.rs`), message layer | the look, the camera, the fog states and the team log; the web client already has a `web_sys::WebSocket` that can send |
| Recorder | `tools/viewer/record_spectator.py` | the session's `.thawrec` |

What is missing: a seat protocol, a seat route in the bridge, a human policy in
the runner, a seat source and input in the viewer, a launcher, and a replay
check that re-dispatches a trace.

## 3. What the human sees

### 3.1 The seat view

The seat view is what the runner sends the browser. It is the model's own
JSON observation for that scientist (`render_observation_json` over
`fog_view`, the function behind every model tool result), minus the blocks
listed below, passed through an allowlist of fields that is the Rust
`SeatObservation` type. It is built on the runner's thread at pacing points,
never on the bridge's drain thread (review finding L4). It is never derived
from the spectator stream, and the browser never receives the spectator
stream while the episode runs.

| part | source | notes |
|---|---|---|
| Static map | `SeatEpisode`, an allowlisted subset of `EpisodeInfo`: zones (id, name, position, initial terrain), routes (id, endpoints, length, initial terrain, traversable), outpost zone and position, agent count, horizon, perception range, inventory slots, max energy, bandwidth budget | sent at hello. Zone positions are the one thing the model is not given (it gets zone ids and route lengths); a map cannot be drawn without them, so they are a stated presentation asymmetry (5.5). Thaw centers and the fauna and exposure parameters are left out (finding L3) |
| Self | the model render's `agent` block: zone, zone terrain and thaw, location (in zone, or route, progress and heading), energy, inventory, last action outcome | no coordinates: the viewer places the scientist from zone positions and route progress. `corruption_phase` and `biosphere_exposure` pass because the model's renderer shows them today; see 3.4 and D15 |
| In view | the model render's `world` (visible zones with their nodes' noisy estimates), `visible_routes`, `visible_fauna` | the sim's own filter, including the stalker's 30 percent rule and the power-down factor. Nodes sit at zone centers, so no node position is needed |
| Station | the model render's `base` and `extraction` | every model sees them |
| Actions | the model render's `available_actions` | the UI enables exactly these |
| Memory | `known_nodes` and `unseen_zones` from `FogTracker` | read without draining; the same memory affordance the model gets, including sources ("told by 1 at tick t") |
| Team | the model render's team block (under fog, `fog_team_json`: teammates in view by zone, else last seen zone and tick) | never a teammate's position on a route (the model does not get it either); under full vision the model's team block, as the model gets it |
| Channel | not in the view. Inbox and `sent` receipts reach the person only inside `result`, the rendered tool result the model reads, at the turn the model would read them | reading them per tick would drain the inbox the model path renders, change `has_unread` and so the wake schedule, or show messages earlier than a model reads them (finding L1) |
| Clock | `clock`: tick, arm, own turn state, and "waiting on the team" without naming who is thinking | a teammate's thinking state tells when it reached a decision point, which a model is never told (finding L5) |
| Rules | the seat's system prompt (rules text and game summary) and its tool schemas | sent once, at hello |

Under full vision (`perception_range = 10000`) the same path gives the person
the whole map, as it gives the model.

### 3.2 What stays spectator-only

| data | why it must not reach the seat | where it lives |
|---|---|---|
| Node table (every node's position, type, regen) | the fog condition hides nodes until seen or told | spectator header `nodes` |
| True node quantities | the seat sees noisy estimates | spectator frame `nodes` |
| Teammates out of view, their actions, inventories, energy | fog | spectator frame `agents` |
| Fauna schedule | P3: "never in a future human seat's" view | spectator header `fauna_schedule` |
| Fauna out of view | fog, and the stalker rule | spectator frame `fauna` |
| Corruption phase of anyone | P4: spectator-only truth (`ui_design.md` section 2.6) | spectator frame `agents[].corruption_phase` |
| Disaster timing | "the episode config is spectator truth; a future human seat must not see it" (`p2_design.md`, B1a) | episode config |
| Teammates' reasoning, decision lanes, readouts, sidecar | a model does not see its teammates' reasoning | runner trace, sidecar |
| Undelivered messages and other scientists' receipts | only the sender gets a receipt | spectator frame `messages` |

After the episode ends, the seat may open the full spectator replay of its own
session (the reveal), which is the moment `client.md` stage 4 names for showing
corruption.

### 3.3 Rendering

The seat view renders in the viewer's art theme with the follow camera on the
player's own scientist (Z and the wheel as in replays; the full map one key
away). The viewer's fog states come straight from the seat data instead of
being derived from true frames:

- in view: this tick's `visible_*` lists;
- remembered: `known_nodes` not in view, drawn greyed and hatched with the
  remembered quantity (art v2's "fog memory" rule);
- never seen: zones in `unseen_zones`, with no biome, satellites or dressing.

Because art v2 derives a zone's biome from the resources of its nodes, a zone
the seat has never seen has no biome, which is already the art's rule for the
focused fog view. Steam over a vent follows the estimated or remembered
quantity. Edge markers name only zones (known from `EpisodeInfo`) and fauna in
view. Teammates out of view show as a hollow marker at the last seen zone
with its age, as the focused fog view does today. A teammate in view on a
route has no point in the seat data (the model is told only that it is in
view and not in a zone), so it shows as an "in view, on a route" badge beside
the player's scientist. If a point is wanted, it goes into the model's render
first, so both surfaces change in one place.

The HUD keeps the station buffers, energy, cargo and bandwidth, and adds a
turn and clock strip: tick, arm, "your turn" or "waiting: move to Glass Basin,
about 180 ticks" or "waiting on the team", and the pace. The strip never
names which teammate is thinking (finding L5). The team log panel
(`art_design.md` section 1.9) holds every message in and out, with
persistent teammate names and receipts.

When the acting scientist has legal repair offers, the next-action line lists
each structure with its material cost, such as "repair comm relay using 1
glass." The offers come from that scientist's filtered view; a default repair
still names building material.

The analysis layer (key A), decision lanes, timeline markers from other
scientists, the comparison view and the sidecar are off in seat mode. They
would have nothing to show, since the data never arrives, but they are
switched off anyway so an empty panel does not suggest otherwise.

### 3.4 Enforcing the boundary

- **Server-side filter, allowlisted.** The seat view is a typed message with
  named fields. A field added to `Observation` later does not reach the seat
  until someone adds it to the seat view and its test. That matters for P4:
  `SelfState.corruption_phase` is in every observation today, and the model's
  renderer prints it (`openreward/observation.py:669-671`, "Corruption: ...").
  The manifesto says a model controlling a corrupted scientist must not be
  told. P4 decides what a controller sees, and the seat view follows the
  model's renderer in one place, so a person and a model are told the same.
- **One builder for both.** The seat view builder calls the model's JSON
  renderer (`render_observation_json` over `fog_view(env, agent_id)`) and the
  fog tracker's non-draining accessors, the functions every model surface
  already reads through. The fog blocks come from one tracker method shared
  with the model's render, so the two cannot drift.
- **Leak test.** The P1 leak test (WP4) builds each scientist's allowed set
  from the sim's own observations and scans every string the model receives.
  It is extended to scan every seat message of a fogged fake-provider episode
  with a seat bot (section 11), and to assert that no spectator-only key
  (`fauna_schedule`, another scientist's `corruption_phase`, a node id outside
  the allowed set) appears.
- **No spectator route for seat tokens.** The bridge refuses a seat token on
  the spectator route until the episode's `end`.

## 4. What the human does

### 4.1 Gestures and the tool calls they make

Every gesture becomes one of the model's tool calls with the model's argument
shape, and goes through the runner's validation, charging and dispatch. The
UI enables a gesture only when `available_actions` allows it, which is the
same information the model gets as a list.

| gesture | tool call | notes |
|---|---|---|
| Click a zone (map or edge marker) | `move_to(target_zone)` | auto-pathfinds, as for the model; the route preview uses route lengths from `EpisodeInfo` |
| Click a route | `move_to(target_route)` | |
| Click a node in view, or the gather button | `gather(resource_node)` | enabled from `can_gather` |
| Process button (slot picker) | `process(input_slot, station)` | from `can_process` |
| Deposit button (slot picker) | `deposit(target, slot)` | from `can_deposit` |
| Repel button on a leviathan in view | `repel(zone)` | from `can_repel` |
| Message composer | `send_message(to, kind, ...)` | section 4.3 |
| "Wait until done" | `wait_for(max_ticks)` | the default after each command (4.2) |
| "Wait N ticks" | `advance_ticks(N)` | |

Section 20 (owner feedback, 2026-09-25) sets how these gestures send: each
one sends at once, with no confirmation step.

There is no free click-to-position move: the tool surface moves between
zones and along routes, and so does the seat. `get_rules` and `observe` are
not needed as gestures: the rules arrive at hello and the view streams.

### 4.2 Turns, waiting, the queue and interrupts

The scheduler asks a seat for a decision when it is ready. For a person that
means:

- **A turn.** The runner sends `turn` with the reason (ready, action resolved,
  woken by a message, woken by a threat, wait cap reached) and blocks the
  seat's decision until the person answers. On the paused and assigned clocks
  the world does not move meanwhile, for anyone.
- **Automatic wait.** After a command lands, the scheduler makes the seat
  ready on the next tick, where a model usually calls `wait_for`. The seat
  answers that turn itself with `wait_for(1000)` when the person's "wait until
  done" setting is on (the default) and its previous call was a command. A
  wait that ends (resolved, cap reached, woken) always hands the turn to the
  person, so auto-waits never chain (finding C4). It is a non-command turn
  (charge 0), recorded with `source: auto`. Wake on message and on threat
  work as for models in the arms that turn them on.
- **The queue.** `client.md` stage 3 gives people a queue of up to three
  commands, the human analogue of T1. A queued command is released at the
  seat's first turn at which its scientist has no action in flight; before
  that the seat answers `wait_for(1000)` with `source: auto`, so a queued
  gather does not land on top of a move still under way (finding C7). It
  lands with that turn's charge and is recorded with `source: queue`. On the paused and assigned clocks this adds
  no free time, since thinking is free there anyway. On the replay and live
  clocks a queued command would skip the latency charge, so the queue is off
  there (decision D6).
- **Interrupts.** A person watching the paced world may want to cut a wait
  short. Models cannot do that, except through the message and threat wakes.
  In the study arms interrupts are off. In play mode they are on, implemented
  as a third wake source in the scheduler (`has_seat_interrupt`, stepping one
  tick at a time while that seat sleeps, like `wake_on_threat`), and recorded
  with the tick (decision D5).
- **Pacing.** On the runner's clocks the sim can run thousands of ticks in a
  second. With a human seat the runner caps advances at a display pace (120
  ticks a second by default, twice real time, so 18000 ticks take 2.5
  minutes). Pacing changes wall time only; probe 2 shows the tick accounting
  does not depend on wall time on these clocks.
- **Timeouts.** A turn left open gets a reminder at 60 seconds. After 10
  minutes the seat answers `wait_for(1000)` with `source: timeout`. After 30
  minutes without input the session ends as `abandoned`, a pre-declared
  exclusion. While the browser is disconnected, pacing stops and the turn
  stays open. The runner learns of a disconnect from the bridge's `detach`,
  or when no client message (the client pings every 5 seconds) has arrived
  for 15 seconds (finding X3). On the replay clock a timeout answer is a
  decision like any other and is charged its wall time (finding C3). All
  three limits are runner options, so tests can shorten them.

### 4.3 Messaging

The composer offers the kinds the arm offers the model: sighting, claim and
note in P1; threat and rally in the P3 fauna arms. It fills the fields a model
must fill, from the seat's own data:

- sighting: a zone and resource type from `known_nodes`, quantity from the
  remembered estimate;
- claim: a zone, a resource type, and an ETA the person can edit, prefilled
  from route length and speed (both public in `EpisodeInfo`);
- note: free text with a live byte count against the 120-byte limit and the
  bandwidth cost shown before sending (the cost rule the model's tool
  description states).

A send is a command: it costs a turn and, on the assigned clock, the same N
ticks, as for a model (`p1_design.md` section 4.5). The receipt shows in the
team log (delivered, out of range, no bandwidth, too long), and comm range is
drawn around the seat. Incoming messages appear in the team log, as a bubble
over a teammate in view, and as a "told by" source on remembered nodes.

## 5. Clock and fairness

### 5.1 How a person fits the per-agent scheduler

The scheduler is pure tick accounting (`agent_scheduler.py`). At tick t it
asks every ready seat to decide, lands each decision at t + c in agent-id
order, and advances. The charge c is 0 on the paused clock, N per command on
the assigned clock, and floor(carry + t_think * R) on the replay clock. A
human seat is one more decision source. Its decision blocks like a slow model
call. Nothing in the scheduler changes for the paused, assigned and replay
arms.

Probe 2 (section 13) ran the fake heuristic-mem team on `fog_r60_1x` with
every decision slowed to 400 ms, a stand-in for a person thinking:

| clock | fast seat trace | slow seat trace | charged ticks per scientist |
|---|---|---|---|
| paused | `99fc8e05` | `99fc8e05`, identical | 0 |
| assigned16 | `2f274f56` | `2f274f56`, identical | 208 and 224, both runs |
| replay at 20 Hz | `6589efb7` | `2d8ced69`, different | 0 against 322 (8 per call) |

So on the paused and assigned clocks a person's speed cannot change the
episode, and on the replay clock it is charged exactly as a model's latency
is.

### 5.2 The arms

| arm | charge per decision | what a person experiences | comparable with |
|---|---|---|---|
| paused | 0 | turn-based: the world waits for every decision, then plays at the display pace | model rows on the paused clock; the ceiling reference |
| `assigned<N>` | N per command, 0 otherwise | the same, with every command landing N ticks after the view it answered | model rows at the same N; `assigned16` is the P1 gate arm and P2's |
| replay at R | measured wall time times R | stop-motion: the world is frozen while anyone thinks, then jumps by the charge; no clock tools | model rows on the replay clock at R |
| live at R (new, section 5.3) | the same as replay at R | real time: the world moves at R ticks a second while anyone thinks | the same as replay at R |
| realtime | none; the sim ticks on its own at `tick_rate` | real time | nothing directly; the realized command gap only |

### 5.3 The live clock

The replay clock is the right accounting for "each player at its own speed"
(manifesto section 8, option 3), but a person cannot play it: the world
stands still until they act, and the replay arm removes the clock tools. The
live clock keeps the replay clock's accounting and shows the world moving:

- the runner advances the sim at R ticks per wall second while any decision is
  outstanding;
- a decision taken at tick t with thinking time t_think lands at t +
  floor(carry + t_think * R), which is where the paced clock stands when the
  answer arrives, give or take one tick of rounding;
- a model teammate's decision lands at its own tick while the person is still
  thinking, so the scheduler needs a streaming decide (each decision returns
  on its own) instead of today's batch. That is the one scheduler change in
  this design, and it waits until after the first playable.

Given the recorded thinking times, a live episode replays exactly as a replay
arm episode does. At R = 60 (every current config's `tick_rate`) an
18000-tick episode is five minutes of real time. Realtime proper (the sim on
its own clock) stays available for the public game and for practice, but it
is not an arm the per-agent runner can reproduce, and it is not a study arm.

### 5.4 What this means for the research comparisons

- **Decision quality at matched cadence** (`assigned16`): a person, Luna and
  Terra in the same seat with the same scripted teammate on the same condition.
  This is the cleanest human and model comparison the benchmark can make, since
  the P1 gate already rests on it. Recommended as the primary study arm.
- **The ceiling** (paused): what a person does with unlimited time per
  decision. Useful as a legibility check: a person who cannot hold a
  condition with the clock stopped has found a rule the prompt does not
  explain.
- **Speed and quality** (live at R, later): a person's own speed against a
  model's, charged the same way, reported as a realized command gap beside
  survival. This is manifesto section 8's default setting.
- **Mixed teams** on `assigned16`: nobody's slowness costs the team, so a team
  score measures coordination and decisions rather than who waited for whom.
- Human rows carry a controller id `human:<pseudonym>`, are never pooled with
  model rows, and report the same fields: survival, realized per-scientist
  gap, commands, sends, charged ticks, plus wall time per decision.

### 5.5 Known asymmetries

These stay, and each row of results says so:

- **Presentation.** The person sees a map and the model reads text. The data
  are the same; the interface is part of what is being compared.
- **Between turns.** On the paced clocks a person sees every tick's view of
  their own surroundings, while a model sees its view only at its turns plus
  its node memory. Transient sightings (a teammate walking past, a stalker)
  can reach the person between turns. Without interrupts the person cannot
  act on them before their next turn.
- **Learning.** People improve across episodes and remember maps. A fogged
  condition has no seed-dependent world randomness (P1 Amendment 1, item 6),
  so a second episode on the same map is not a fog episode for a person.
  Repeated play needs certified map variants (risk R4).
- **UI aids.** The ETA prefill and the cost preview compute from public
  information that the model also has in text. Greyed-out actions show the
  same list the model gets. No aid may use information outside the seat view.
- **Map layout.** The person sees zone positions on a map; the model gets zone
  ids and route lengths only. Nodes sit at zone centers, so this is layout,
  not resource information. The model's text prompt lists at most eight routes
  (`openreward/observation.py`, `_format_map_geometry`); the FP1 configs have
  seven, and a config with more needs that prompt fixed before a person plays
  it beside a model.

## 6. Architecture

### 6.1 The path

```
browser (thaw-viewer wasm, seat mode)
   |  wss/ws  /seat/<id>?token=...      (seat messages, JSON)
   v
thaw-bridge  -- seat route: token check, one seat per connection, resume
   |  ZMQ DEALER -> ROUTER               (same bytes, seat id framing)
   v
runner (llm_agent.py --architecture per-agent --human-seat 0 ...)
   |  SeatServer -> HumanSeatPolicy (behind the fake provider, zero tokens)
   |  scheduler, fog_view, validation, charges, trace, RESULT_JSON
   |  ZmqBridge: actions (PUSH), observations (SUB), control (REQ)
   v
thaw-sim (--manual-step --json-mode --zmq-spectate ...)
   |  spectator PUB
   v
thaw-bridge spectator route  -> recorder (.thawrec); observers; the seat after `end`
```

### 6.2 Why the relay ends at the runner

Probe 1 (section 13) built the bridge half: a tungstenite server that routes on
the path, checks the token during the handshake (a wrong token gets HTTP 401),
binds the connection to one seat (a message naming another scientist is
refused), and relays a Move to the sim's PULL action socket. The scientist
moved. No sim or control-protocol change was needed, and the web client can
already send on its `web_sys::WebSocket`.

Sending straight to the sim is still the wrong design for the runner's clocks:

- the #292 guard (`AdvanceTicks.actions_sent`) counts action messages from
  every sender. In the probe the sim answered `actions_received: 1` to the
  runner's `actions_sent = 1` when the only message it had read was the
  seat's, so the runner's own action could land a tick late again;
- the scheduler would not know the person had acted, so it could not charge,
  land, wake or trace the decision;
- the command would skip validation, `plan_message`, the fog-safe tool
  results and the trace.

So the bridge relays to the runner, and only the runner talks to the sim. A
direct relay remains possible for a sim running on its own real-time clock
with no runner, which is the realtime play mode, and it is not needed for the
first playable.

Why the bridge and not a WebSocket server in the runner: the Python
environment has no WebSocket library (`requirements-dev.txt`), the bridge
already has bounded queues, timeouts and a client cap, the viewer already
speaks to it with reconnect and backoff, and one front door serves both the
seat and the spectators.

### 6.3 The seat protocol

The seat protocol lives in `thaw-protocol/src/seat.rs` (a minor bump, with
additive, optional view fields): `SeatServerMessage` (runner to browser) and
`SeatClientMessage` (browser to runner), the pair this document calls
`SeatMessage`. It is JSON on the wire, tagged by `type`, so the Python runner
writes it without a MessagePack schema, and the viewer decodes it with serde.
Every struct refuses unknown fields, so the Rust types are the allowlist. The
CONTRIBUTING.md boundary rule gains the seat messages in its list of wire-visible
types (decision D8). Rust writes full fixtures (every optional field set) to
`thaw-protocol/tests/fixtures/seat/`, and a Python test pins the runner's
allowlist and its real output to them, as the message-cost mirror does.

Server to browser (every message carries `seq`, increasing by one):

| message | contents |
|---|---|
| `hello` | protocol version, seat id, session id, arm (clock, N or R, pace, interrupts, queue size, auto-wait default, messaging, wake rules, fog), `SeatEpisode`, teammates (id, persistent name, and kind when disclosed), the seat's system prompt, its tool schemas |
| `view` | tick, the allowlisted `SeatObservation` of section 3.1 |
| `turn` | turn id, tick, reason, tools allowed, queue length, reminder and timeout deadlines, whether this is a reminder |
| `result` | turn id, the call, its source, the runner's tool result text (the exact string the model would read), charge, decided and landing ticks |
| `clock` | tick, state (your turn, running, waiting on the team, paused while disconnected), pace |
| `error` | a refused client message: its type, the turn id if any, a code (`stale_turn`, `no_open_turn`, `tool_not_offered`, `queue_full`, `not_in_this_arm`, `bad_message`) and text |
| `end` | outcome, survival ticks, score summary, and a reveal token slot the launcher fills |
| `pong` | the ping's nonce |

Browser to server: `command` (turn id, tool, arguments, source: click, key,
composer), `queue` (up to the arm's queue size), `interrupt` (play mode),
`settings` (auto-wait; pace in play mode), `resume` (last seq seen), `ping`
(every 5 seconds), and `detach` (sent by the bridge when the WebSocket
closes).

### 6.4 The bridge's seat route

- **Routes.** `/spectate` (today's stream, observers and the recorder) and
  `/seat/<id>`. The existing bare path stays the spectator route for the
  current viewer URLs.
- **Authentication.** The launcher generates a random 128-bit token per seat
  and one for observers, and passes them to the bridge. The browser's
  WebSocket API cannot set headers, so the token travels in the query string
  locally; a hosted version uses `wss://` and short-lived tokens (or the
  `Sec-WebSocket-Protocol` header). Tokens are compared in constant time.
- **One seat per connection, one connection per seat.** The handshake binds
  the connection to the seat. A second connection with the same seat token
  takes the seat over and the first is closed, which covers a page reload or
  a new tab; the takeover is logged. The old connection is closed with a
  close code the viewer treats as "taken over elsewhere" and does not
  reconnect from, or two tabs would take the seat from each other forever
  through the backoff (finding T2).
- **Relay.** One ZMQ DEALER per session connects to the runner's ROUTER.
  Frames are `[seat id, relay key, JSON]` toward the runner and
  `[seat id, JSON]` back. The runner binds its ROUTER on loopback only and
  refuses a frame without the session's relay key, which it writes to the
  endpoints file with owner-only permissions; otherwise any local process
  could drive the seat past the bridge's token check (finding X1). The
  bridge does not interpret commands beyond the seat binding.
- **Logs.** The bridge never logs a query string or a token.
- **Reconnect.** The viewer's existing backoff (0.5 s doubling to 10 s)
  applies. On reconnect the client sends `resume` with the last seq, and the
  runner answers with `hello`, the `result`s after that seq (the last 256 are
  kept), the latest `view` and any open `turn` with its turn id unchanged. A
  command whose turn id is not the open turn's is refused with `stale_turn`
  (`no_open_turn` when no turn is open), so a command resent after a
  reconnect never lands twice (finding T3). A client answers each turn id
  once: a resent turn, or a `turn` that reached it both before and after a
  resume, carries the same id. The seat bot found this the hard way (section
  15).
- **Limits.** Seat connections count against `--max-clients`; a seat's queue
  never drops `turn`, `result` or `end`, only superseded `view`s.

### 6.5 The runner's side

- `--human-seat SEAT` (per-agent only; the paused, assigned and replay clocks;
  combinable with `--scripted-seat` and with model seats).
- `SeatServer`: a ZMQ ROUTER on an ephemeral port written to an endpoints
  file, and one I/O thread that owns the socket, receives commands and sends
  what the runner queues. Views are built on the runner's thread at pacing
  points (after each paced advance and before each decision batch), from
  state the fog tracker has synced; never from an observation listener on the
  drain thread, which would race the runner (finding L4).
- `HumanSeatPolicy`: a fake-provider policy (`(kwargs, call_index) ->
  PolicyResult`) that sends `turn`, blocks until a command (or the queue,
  auto-wait or timeout answers), and returns one `function_call` item. The
  tool result the runner produces comes back in the next request as
  `function_call_output`, and the policy forwards it as `result`.
- Pacing (`--seat-pace-tps`, default 120) in the runner's advance hook, and a
  pause while the seat is disconnected. Neither touches the tick accounting,
  and a test holds the trace identical with pacing on and off (finding C1).
- `--wall-timeout` defaults to four hours with a human seat instead of ten
  minutes, since a person's thinking counts against it; the abandonment rule
  ends idle sessions first (finding C2).
- `seat_io.jsonl` (every seat message both ways, with wall time) is written by
  the runner, which sees every message; HS-5 only places it in the session
  directory.
- Trace rows for the seat carry `seat: "human"`, `source`, `turn_wall_ms`
  (from `turn` sent to command received), `view_seq` (what was on screen), and
  control rows for reminders, timeouts, disconnects and takeovers.
  RESULT_JSON's `per_agent` block adds decision wall time percentiles.
- Compaction, prompt caching and token pricing do not apply to the seat and
  are skipped, as for scripted seats.

### 6.6 The launcher

`tools/seat/play.py`, one command for a local session:

1. builds or finds `thaw-sim`, `thaw-bridge` and the web viewer bundle
   (`trunk build --release`);
2. starts the runner with `--human-seat`, the teammates' seats, the arm and
   `THAW_SIM_EXTRA_ARGS` with `{spectate_port}`; the runner starts the sim.
   It passes no `--condition-id` until `--condition-header off` exists
   (#298), or the rules text at hello names the manipulation (finding L6);
3. reads the runner's endpoints file (seat ROUTER, spectator endpoint) and
   starts the bridge with the tokens;
4. starts the recorder on the spectator endpoint and a static server for the
   viewer bundle on 127.0.0.1;
5. prints `http://127.0.0.1:8080/?seat=ws://127.0.0.1:9111/seat/0&token=...`
   (native: `thaw-viewer --seat ...`);
6. on `end`, writes the session record and prints the reveal link.

The episode starts when the person presses Start: the first decision batch
includes the human seat, so nothing moves before that.

### 6.7 Recording, replay and scoring

A session directory holds:

- the runner's step log (every seat's decisions, the person's included, with
  ticks, charges and sources), RESULT_JSON and the manifest (arm, seats,
  teammate names, pseudonym, binary hashes, protocol version);
- `seat_io.jsonl`: every seat message in both directions with wall time and
  seq, so what the person saw and did can be reconstructed;
- the `.thawrec` spectator recording, for the reveal and for analysis in the
  viewer with the sidecar.

Scoring is the sim's `EpisodeScore` through `final_score`, as for every run.
**Replay check:** `tools/seat/replay_session.py` starts a fresh paused sim with
the session's config and seed, re-dispatches every landed command at its
landing tick in agent-id order (the scheduler's landing rule), and compares
the final score and a final snapshot hash with the session's. The sim is
deterministic given the config, the seed and the tick each action lands on,
so a session that fails this check is an instrument fault. The same tool
checks model runs, which have no such check today.

Session data stays out of the repository by default (`target/sessions/`).
The owner's own playtests may be committed as card records (decision D13).

## 7. Mixed teams

### 7.1 A person with scripted teammates

`--scripted-seat 1:heuristic-mem` (silent, private memory) or
`1:heuristic-comms` (sends sightings and claims on the real channel). Free, and
the first playable. The scripted teammate's messages are the typed kinds, so
the person learns the channel from a competent sender. P3's fauna policies
(`heuristic-rally-comms` and others) give a person a teammate that answers
rallies, for the leviathan conditions.

### 7.2 A person with model teammates

A model seat is the per-agent runner's existing model loop. Nothing changes for
the model: its prompt says its teammates are "controlled independently", and
the person's messages reach it in its `inbox` exactly as a scripted
teammate's would. On `assigned16` a Luna seat costs about 0.6 USD per
18000-tick episode (half of the 1.18 to 1.36 USD measured for two Luna seats).
The world pauses while the model thinks, and the HUD shows it thinking (the
viewer's thinking ring). Paid runs follow `CONTRIBUTING.md`: a fake-provider
rehearsal first, then a capped, ledgered run with the owner's authorization
inside the P5 envelope (150 USD).

### 7.3 The messaging surface between them

- One logged channel (manifesto section 8): every message between a person
  and a model goes through the sim's channel, is charged, is subject to range
  and appears in both traces.
- Persistent names: each scientist keeps a fictional crew name tied to its
  numeric identity across controllers and sessions. Names never disclose
  controller kind. Whether the person is told which teammate is a model or
  scripted is a study decision (D10); that disclosure uses the separate kind
  field. See the [research seat guide](../play/player_guide.md).
- A person's note is untrusted text in a model's prompt. The 120-byte limit
  bounds it, and the model's prompt already frames the inbox as teammate
  messages. A public version may restrict people to the typed kinds (risk R8).

### 7.4 Commander Mode

`client.md` keeps Commander Mode (one person, all scientists, keys 1 to 4) as
the default human mode. The same policy can sit behind the centralized runner
and command any scientist, with the view being the commander's union view. It
comes after the single-scientist seat, because the single seat is the one
mixed teams need (D9).

## 8. Scope

### 8.1 First playable (FP1): the owner, locally, with a scripted teammate

- Condition `fog_r60_1x` (two scientists, fog, messaging), or `fog_open_1x`
  first for a gentler start.
- The owner in seat 0, `heuristic-comms` in seat 1, arm `assigned16` (and
  paused as a check), messaging on, wake on message on, auto-wait on, queue on,
  interrupts off, pace 120 ticks a second.
- Web viewer in art v2 with the follow camera; native viewer as the debugging
  path.
- One full 18000-tick episode, recorded, replay-checked and scored.
- The owner's notes become the playtest field (field 9) of cards A1 and A2,
  which `mechanics.md` requires before a mechanic appears in human play.

A rough size of a session: at Luna's realized per-scientist gap on the gate arm
(about 80 ticks, from the team gap of 38 to 43), a seat makes about 200 to 250
commands per episode; with auto-wait most of the rest are answered by the seat.
At 3 to 5 seconds a command plus 2.5 minutes of paced play, a session takes
roughly 15 to 25 minutes. That is an estimate to check in FP1.

### 8.2 FP2: the owner with a model teammate

The same with seat 1 as a GPT-6 Luna model seat: a fake-provider rehearsal,
then one paid episode on Mantle us-east-1 at medium effort. The launcher
reserves 2 USD in `rebuttal/runs/reboot_p5_spend.jsonl`, reads modeled spend
from the live trace, stops before the cap with an in-flight request reserve,
and settles the ledger even if the session ends early. The session manifest
retains the cost basis and amount. The modeled rate should be reconciled with
Bedrock billing before a larger human campaign.

### 8.3 What a hosted or public version would add (options for the owner)

This is manifesto section 10, questions 2 and 3. FP1 and FP2 serve either
answer. The options, not decided:

| topic | study first | public game first |
|---|---|---|
| Who plays | recruited participants, scheduled | anyone with the link |
| Consent and data | a consent step, a written protocol, pseudonymous ids, a retention rule, review before publishing human data (the co-play paper) | a notice; research use only with an opt-in, and a later study re-consents |
| Arms | fixed and counterbalanced (`assigned16`, paused), a practice episode, map variants | play mode: live or realtime, interrupts on, adjustable pace |
| Teammates | fixed roster and names; disclosure per protocol | scripted by default; model teammates behind a daily spend cap |
| Hosting | local sessions or one private host | a host with TLS, per-session processes, a queue, rate limits |
| Output | study records, card playtest notes | engagement and a leaderboard |

A hybrid is possible: public play with an opt-in research consent at the
start, keeping only opted-in sessions.

Hosting options:

1. Local only, through the launcher (FP1).
2. One host (a VM) running the launcher per session behind a TLS proxy, with a
   small lobby page. Enough for a pilot with a small group.
3. Byplay as the lobby and host: its OTP supervision launches the runner,
   bridge and sim per session and serves the wasm bundle (`client.md`,
   "Byplay disposition").
4. Per-session containers on a cloud service, if demand needs it.
5. The browser sim core (`engine.md` section 7) for offline practice with
   scripted teammates and no server. Model teammates still need a server.

What any hosted version adds beyond FP1: `wss://`, short-lived tokens,
process and CPU limits per session, spend caps per session and per day for
model teammates, abuse handling for free text, browser coverage beyond
Chrome, and an operator view of running sessions.

## 9. Decisions

The coordinator decided on 2026-09-25. D11 and D12 stay with the owner; FP1 and
FP2 serve either answer, so no work package waits on them. The review
(section 14) found no concrete reason to depart from a recommendation; where
it sharpened one, the decision records the sharper form.

| id | question | decision |
|---|---|---|
| D1 | Where does a human seat live? | **Decided (coordinator):** in the per-agent runner, as a policy behind the fake provider, like `--scripted-seat` |
| D2 | How does the browser reach it? | **Decided (coordinator):** a seat route in `thaw-bridge`, relayed over ZMQ (DEALER to the runner's loopback ROUTER, with the session's relay key); never straight to the sim's action socket on the runner's clocks |
| D3 | What does the seat receive? | **Decided (coordinator):** an allowlisted seat view that is the model's own JSON observation (over `fog_view`) plus the fog tracker's non-draining memory blocks; messages only inside tool results; never the spectator stream until `end` |
| D4 | Study arms | **Decided (coordinator):** `assigned16` primary, paused as the ceiling; live at R = 60 later for speed; realtime only as a play mode |
| D5 | Interrupts | **Decided (coordinator):** off in study arms, on in play mode, recorded as wakes (the scheduler wake source is later work; until then the runner refuses `interrupt`) |
| D6 | Command queue | **Decided (coordinator):** up to three on the paused and assigned clocks, each released at the first turn with no action in flight; off on the replay and live clocks |
| D7 | Pace | **Decided (coordinator):** 120 ticks a second by default; fixed and recorded in study arms |
| D8 | `SeatMessage` in `thaw-protocol`, and the boundary rule's list extended | **Decided (coordinator):** yes, as `SeatServerMessage` and `SeatClientMessage`; JSON on the wire; Python pinned to Rust fixtures |
| D9 | Single-scientist seat before Commander Mode (`client.md` says Commander is the default human mode) | **Decided (coordinator):** single-scientist seat first; Commander Mode later, on the same machinery |
| D10 | Is the person told which teammates are models? | **Decided (coordinator):** disclosed in FP1 and FP2 (`hello` carries each teammate's kind). For a study: **owner** |
| D11 | Study or public game first (manifesto section 10, question 2) | **Decided (owner, 2026-10-01):** public demo first; a later study is separate. See the [play roadmap](../archive/2026-10-viewer-production/play_roadmap.md) |
| D12 | Hosting and byplay's role (section 10, question 3) | **Decided (owner, 2026-10-01):** Thaw owns reusable gameplay; Byplay 2.0 owns accounts, rooms, player APIs, and hosting. Rust/Axum is the baseline recommendation. See [Byplay 2.0](../archive/2026-10-viewer-production/byplay2.md) |
| D13 | Where session data lives | **Decided (coordinator):** local `target/sessions/`, not committed; the owner's own playtests may be committed as card records. For other people's data: **owner** |
| D14 | Human rows in results | **Decided (coordinator):** controller id `human:<pseudonym>`, never pooled with model rows, the same fields plus wall time |
| D15 | P4 corruption and the seat | **Decided (coordinator):** the seat view follows whatever P4 decides a model controller is told about its own corruption; today's renderer prints the phase, and so does the seat view, which P4 must settle for both in one place |

## 10. Risks

| id | risk | mitigation |
|---|---|---|
| R1 | Information leaks: the spectator header, viewer-derived fog, `SelfState.corruption_phase`, spectator-only overlays | server-side allowlist, one builder with the model surfaces, the extended leak test, no spectator route for seats until `end`, overlays off in seat mode |
| R2 | Stop-and-go play: the world freezes while a person or a model thinks | pacing, the thinking indicator, auto-wait and the queue; the live clock later |
| R3 | Fatigue: 200 or more commands in a 15 to 25 minute session | auto-wait, the queue, a shorter Training condition for the P5 gate ("finishes a Training episode without help") |
| R4 | Learning and map memory across episodes | a practice episode, counterbalanced order, certified map variants (the P1 level generator) before any repeated-measures study |
| R5 | Human and model rows compared as if the interfaces were equal | the asymmetries of 5.5 on every result row; no pooling |
| R6 | Model teammate cost and latency | fake rehearsal, `assigned16`, per-session caps, the P5 ledger |
| R7 | Replay drift: a session that does not replay | the replay check in every session record, and on CI with a seat bot |
| R8 | A person's note steering a model teammate | the length limit; typed kinds only in a public version if needed |
| R9 | Wasm size (5.60 MB of the 6.1 MB gzipped budget) and text input on the web | measure each step; a DOM text field over the canvas for the note composer instead of Bevy text input on the web |
| R10 | Hosted security: tokens in URLs, open ports | `wss://`, short-lived tokens, loopback-only binds for local play |
| R11 | Scheduling: P5 follows P1 to P4 and the art | HS-1 to HS-6 touch no sim code and can be scheduled whenever the owner opens P5 |

## 11. Test plan

- **Protocol.** Round trips of every `SeatMessage` variant in JSON; Rust
  fixtures; a Python test that the runner's messages decode against them.
- **Seat bot.** A headless seat client (Python, ZMQ, no browser). The
  equivalence bot answers turns with `HeuristicToolPolicy`'s decisions; that
  policy reads the environment (teammates' in-flight state, commanded
  targets), so this bot runs in the runner's process and is oracle-fed like
  the scripted seat, while every turn and command still crosses the seat
  protocol over ZMQ (finding C8). A run with `--human-seat 0` and the bot must
  produce the same decision trace as the same run with
  `--scripted-seat 0:heuristic-mem`, apart from the seat fields. This proves
  the human path is the model path. A second, view-only bot plays from seat
  messages alone and drives the clock, leak and end-to-end tests.
- **Pacing.** The same run with pacing on and off gives the same trace.
- **Clocks.** The bot with a sleep per decision: traces identical to the fast
  bot on the paused and assigned clocks (probe 2, as a test); the replay clock
  charges the measured wait.
- **Leak.** The P1 leak test over every seat message of a fogged episode with
  the bot, plus spectator-only keys; a negative control that fails when the
  allowlist is bypassed.
- **Bridge.** Wrong token (401), unknown seat (404), takeover, resume with the
  open turn resent, a seat token refused on `/spectate` before `end`, slow
  client drops views only; one real WebSocket round trip, as the bridge's
  tests do today.
- **Viewer.** Adapter tests from seat fixtures (the node table grows, fog
  states from seat data); gesture to tool-call mapping; screenshots of seat
  mode at default zoom and in follow mode; the wasm size check.
- **End to end.** The launcher with the bot in place of a browser on a short
  episode in CI; the replay check passes.
- **By hand.** Chrome, native: a full episode; reload mid-turn; kill and
  restart the bridge; idle past the reminder.
- **Sim.** No sim change is planned. If one becomes necessary, both witness
  references run as `CONTRIBUTING.md` requires.

## 12. Work packages

In order. Sizes are agent-days for one implementation agent: S up to 1, M 2
to 3, L 4 to 5.

| WP | contents | depends on | size |
|---|---|---|---|
| HS-1 protocol | `SeatMessage` in `thaw-protocol` (JSON), fixtures, the Python schema test, the boundary-rule line in `CONTRIBUTING.md`, tag after HS-4b merges | none | S |
| HS-2 runner seat | `--human-seat`, `HumanSeatPolicy`, `SeatServer` (ROUTER, endpoints file), the allowlisted seat view from `fog_view`, turns, auto-wait, queue, timeouts, pacing, disconnect pause, trace and RESULT_JSON fields, the seat bot, the equivalence, clock and leak tests | HS-1 | L |
| HS-3 bridge seat route | routes, tokens, seat binding and takeover, DEALER relay, resume, limits, spectator gating, tests | HS-1 | M |
| HS-4a viewer seat view | `--seat` and `?seat=`, the seat adapter (growing node table, fog states from seat data), seat-mode HUD and clock strip, follow camera on the seat, overlays off, screenshots | HS-1 (HS-2 and HS-3 for live testing) | L |
| HS-4b viewer input | the send path in `live.rs` (native and web), gestures to tool calls, the action bar from `available_actions`, wait controls, queue, message composer (DOM text field on the web), team log, turn notices | HS-4a | M to L |
| HS-5 launcher and records | `tools/seat/play.py`, tokens, session directory, recorder, static server, the reveal link (`seat_io.jsonl` is written by HS-2) | HS-2, HS-3, HS-4b | M |
| HS-6 replay check | `tools/seat/replay_session.py` for sessions and model runs; readouts accept human rows | HS-2 | M |
| HS-7 FP1 | the owner plays; fixes from the session; playtest notes for cards A1 and A2 | all above | S (agent support) |
| HS-8 FP2 | a model teammate: fake rehearsal, then one paid episode under the owner's authorization | HS-7 | S |

Later, each its own spec or amendment: the live clock (a streaming decide in
the scheduler), interrupts in the scheduler, Commander Mode, a Training
condition for the P5 gate, map variants for repeated play, and whichever
hosted option the owner picks.

HS-1 to HS-6 add up to about 17 to 25 agent-days, and HS-7 and HS-8 about two
more. HS-3, HS-4a and HS-6 can run in parallel once HS-1 lands.

## 13. Probes

Both probes are free and local. The code is in `tools/probes/human_seat/`, the
outputs in `docs/reboot/human_seat_probes/`.

### Probe 1: a seat route to the sim's action socket

Question: can a WebSocket front door carry one seat's commands from the
browser to the sim without changing the sim or its control protocol?

```
(cd tools/probes/human_seat/seat_ws_probe && cargo build --offline)   # tungstenite 0.29, zmq 0.10
THAW_SIM_BINARY=target/debug/thaw-sim PYTHONPATH=. \
    .venv/bin/python tools/probes/human_seat/seat_ws_probe.py
```

Output: `human_seat_probes/seat_ws_probe.txt`. On `fog_r60_1x` in manual-step
mode, a wrong token was refused in the handshake with HTTP 401, a message
naming scientist 1 on seat 0's connection was refused by the seat binding, and
seat 0's Move was relayed. By tick 62 scientist 0 had moved 30.5 units
along route 0 toward zone 1. Then the runner sent one action of its own and
asked the sim to wait for `actions_sent = 1`; the sim answered
`actions_received: 1`, a count the seat's message had already met. Result:
feasible with no sim change, and a direct relay defeats the #292 guard while a
runner owns the clock (section 6.2).

### Probe 2: a slow seat on each clock

Question: does a slow decision (a person thinking) change the episode on the
runner's clocks?

```
THAW_SIM_BINARY=target/debug/thaw-sim \
    .venv/bin/python tools/probes/human_seat/slow_seat_clock_probe.py OUT_DIR
```

Output: `human_seat_probes/slow_seat_clock_probe.txt` and
`slow_seat_clock_summary.json`. The per-agent fake heuristic-mem team on
`fog_r60_1x`, seed 1, 40 decisions per scientist (81 trace rows), with every
decision at 0 or 400 ms. The paused and `assigned16` traces are identical
between the fast and slow runs (hashes in 5.1). The replay clock at 20 Hz
charged 322 ticks per scientist in the slow run (8 per call) and none in the
fast one. The run is short (to tick 773 on the paused clock), and it tests the
accounting, not play.

## 14. Review

An adversarial pass on 2026-09-25, against the code the design builds on
(`llm_agent.py`, `agent_scheduler.py`, `heuristic_fake_policy.py`,
`fog_memory.py`, `openreward/observation.py` and `server.py`, `thaw-bridge`,
`thaw-protocol`). Each finding has a disposition. "Fixed in the text" means
the section named now says the corrected thing; "built" means HS-1 or HS-2
implements and tests it (section 15).

### Information leaks

| id | severity | finding | disposition |
|---|---|---|---|
| L1 | high | `FogTracker.render` drains the inbox and the `sent` receipts: what it renders is what the model reads. A per-tick view that reads them either steals messages from the seat's own tool results (and changes `has_unread`, so the wake-on-message schedule and the trace change) or shows a person messages earlier than a model in that seat would read them. | Fixed in the text (3.1, 6.3) and built: the view carries no channel block; messages reach the person only inside `result`, the exact tool-result string the model reads, at the turn the model reads it. The equivalence test would catch a drained inbox. |
| L2 | high | The view as first written passed raw `Observation` fields: the scientist's coordinates, `visible_agents` with positions, `visible_resources` with positions. The model's JSON observation has zones, route progress and, under fog, teammates by zone or none; so the raw fields give the person more than the model (a teammate's point on a route, which the model is never told). | Fixed in the text (3.1, 3.3) and built: the view is the model's render (`render_observation_json` over `fog_view`), allowlisted by the Rust type. Nodes sit at zone centers, so nothing is lost for nodes; the viewer places scientists from zone positions and route progress; a teammate in view on a route is a badge, not a point. |
| L3 | medium | `hello` was to carry the whole `EpisodeInfo`. Beyond the map, it holds values the model's prompt never states: thaw centers and intensities, stalker, exposure and repel parameters, build durations. Zone positions are also not in the model's prompt (it gets zone ids and route lengths). | Fixed in the text (3.1, 5.5, 6.3) and built: `hello` carries `SeatEpisode`, an allowlisted subset (map, horizon, perception range, slots, energy, bandwidth); rules come as the seat's system prompt. Zone positions stay, as a stated presentation asymmetry. The model's text lists at most eight routes; the FP1 configs have seven, and a config with more needs that prompt fixed first. |
| L4 | medium | 6.5 had the view built from an observation listener, which runs on the bridge's drain thread. There it races the runner: `fog_view` calls `commanded_target_zones`, which mutates the environment's target map, and the tracker's memory may be mid-sync, so a view could show state the model's render never shows. | Fixed in the text (3.1, 6.5) and built: views are built on the runner's thread at pacing points, after the tracker has synced. |
| L5 | medium | The clock strip named which teammate is thinking. A teammate's turn marks the moment it reached a decision point (its action resolved), which under fog reveals activity out of view; a model is never told this. | Fixed in the text (3.1, 3.3, 6.3) and built: `clock` says "waiting on the team" and names no one. |
| L6 | medium | The rules text at `hello` is the seat's system prompt, which carries `EXPERIMENT CONDITION: <id>` whenever a condition id is set (#298). A person would read the manipulation's name. | Fixed in the text (6.6): the launcher passes no condition id until `--condition-header off` exists. |
| L7 | low | Under full vision the model's team block prints every teammate's energy, zone, action and `corruption_phase`; 3.2 lists corruption as spectator-only. | Kept, per D15: the seat mirrors the model. The leak test checks another scientist's `corruption_phase` under fog only, and P4 settles both surfaces in one place. Corruption is off in every current config. |
| L8 | low | Between turns a person sees every paced view of their own surroundings, a model only its turns (5.5). | Kept as a stated asymmetry. The memory block updates at the runner's syncs for both. |

### Clocks, fairness and determinism

| id | severity | finding | disposition |
|---|---|---|---|
| C1 | high | Pacing splits the runner's advances into small chunks and syncs the tracker after each. Nothing in the design checked that this leaves the trace unchanged. | Built: the runner already chunks advances at 1000 ticks, so smaller chunks take the same path; a test holds the trace identical with pacing on and off. |
| C2 | medium | `--wall-timeout` defaults to 600 seconds and counts the person's thinking, so a human session would end as `wall_budget_exhausted` after ten minutes. | Fixed in the text (6.5) and built: four hours by default with a human seat; the abandonment rule ends idle sessions first. |
| C3 | medium | On the replay clock the ten-minute timeout answer is charged its wall time (36000 ticks at R = 60), which ends the episode. | Kept and stated (4.2): on the replay clock every answer, a timeout's included, is charged its wall time. The replay arm is not an FP1 arm. |
| C4 | medium | "After a command lands" left open whether an auto-wait may follow an auto-wait. Read loosely, a seat with nothing in flight chains `wait_for` answers without the person ever getting a turn. | Fixed in the text (4.2) and built: the seat auto-waits only when its previous call was a command; a wait that ends hands the turn to the person. |
| C5 | medium | Probe 2 slowed every decision of the fake team, not one seat among fast ones. With `parallel` decide a model's call runs while the person thinks; with `--per-agent-serial` it runs after. | No change needed: the charge of each decision is its own (0, N, or its own wall time), so neither order moves ticks. The clock test runs a slow seat beside a fast scripted one. |
| C6 | low | Reminders, timeouts and disconnects depend on wall time, so two sessions of the same person differ in their control rows. | Kept: control rows consume no step and are excluded from the decision trace; the replay check (HS-6) uses landed commands only. |
| C7 | medium | A queued command answered at the next turn lands the tick after the previous command, on top of a move or gather still under way; the sim rejects or replaces it, and on the assigned clock that rejection is charged. | Fixed in the text (4.2, D6) and built: a queued command is released at the first turn with no action in flight; until then the seat auto-waits. |
| C8 | medium | The equivalence test cannot use a bot restricted to seat messages: `HeuristicToolPolicy` reads teammates' in-flight state and the commanded-target map from the environment, which the seat never receives. | Fixed in the text (11) and built: the equivalence bot is oracle-fed in the runner's process, like the scripted seat, and still crosses the seat protocol over ZMQ; a view-only bot drives the other tests. |

### The relay and the #292 guard

| id | severity | finding | disposition |
|---|---|---|---|
| X1 | high | The runner's ROUTER is a side door: the bridge checks tokens, but any local process that finds the port can drive the seat. | Fixed in the text (6.4) and built: loopback bind, a per-session relay key in every inbound frame, and an endpoints file with owner-only permissions. |
| X2 | medium | Section 6.4 said frames "carry the seat id" without a layout, which HS-3 needs. | Fixed in the text (6.4) and built: `[seat id, relay key, JSON]` in, `[seat id, JSON]` out. |
| X3 | medium | Pacing is to stop while the browser is disconnected, but nothing told the runner about a WebSocket close. | Fixed in the text (4.2, 6.3) and built: a `detach` message from the bridge, and a 15-second silence rule with a 5-second client ping. |
| X4 | none | The relay ending at the runner keeps the runner the only action sender, so `AdvanceTicks.actions_sent` stays exact (probe 1). | Confirmed. The seat server never touches the sim. |

### Tokens and reconnect

| id | severity | finding | disposition |
|---|---|---|---|
| T1 | medium | A token in the query string lands in access logs, proxies and browser history. | Fixed in the text (6.4): the bridge never logs query strings or tokens; hosted play keeps the short-lived token plan. |
| T2 | medium | Takeover: two open tabs with one token would take the seat from each other forever through the reconnect backoff. | Fixed in the text (6.4): the displaced connection is closed with a code the viewer does not reconnect from. HS-3 and HS-4a implement it. |
| T3 | medium | A command resent after a reconnect could land twice. | Fixed in the text (6.4) and built: one command per turn id; any other turn id is refused with `stale_turn`; `resume` resends the open turn with its id unchanged. |
| T4 | low | `resume` resent `hello`, the latest view and the open turn, but results missed while disconnected were lost to the team log. | Fixed in the text (6.4) and built: the runner keeps the last 256 results and resends those after the client's last seq. |

### Work packages

| id | finding | disposition |
|---|---|---|
| W1 | `seat_io.jsonl` sat in HS-5, but only the runner sees every seat message. | Moved to HS-2 (section 12). |
| W2 | HS-6 re-dispatches commands at their landing ticks; per-agent command rows carry `decided_tick` only on the assigned clock. | HS-2 adds `decided_tick` and `land_tick` to every human-seat row. HS-6 must derive them for model runs (the landing tick is the `tick_before` of the command's row) and check that on a replay-clock run first. |
| W3 | HS-4a depended on a view shape that L2 changed: no coordinates in the view. | HS-4a places scientists from `SeatEpisode` zone positions and route progress; the fixtures in `thaw-protocol/tests/fixtures/seat/` are its contract. |
| W4 | Order and sizes hold: HS-1 small, HS-2 large, then HS-3, HS-4a and HS-6 in parallel. | No change. |

## 15. Built: HS-1 and HS-2

Built on `wip/human-seat` on 2026-09-25. No sim code changed; the only Rust
change is the new `thaw-protocol` module and the version in its
`Cargo.toml`, which the sim embeds in snapshots and spectator headers (the
witness excludes that field).

### HS-1: the protocol

- `thaw-protocol/src/seat.rs`: `SeatServerMessage` (`hello`, `view`,
  `turn`, `result`, `clock`, `error`, `end`, `pong`) and `SeatClientMessage`
  (`command`, `queue`, `interrupt`, `settings`, `resume`, `ping`,
  `detach`), JSON tagged by `type`, `SEAT_PROTOCOL_VERSION = 2`. Every struct
  refuses unknown fields. The view is `SeatObservation`, the model's JSON
  observation without world coordinates, plus the acting seat's allowlisted
  control offers; the map is `SeatEpisode`.
- `thaw-protocol` is 0.9.0 in the tree and not tagged (tag after HS-4b, as
  planned). `CONTRIBUTING.md`'s boundary rule and layout list the seat module.
- `thaw-protocol/tests/seat_fixtures.rs` writes one full fixture per message
  to `thaw-protocol/tests/fixtures/seat/` (regenerate with
  `THAW_UPDATE_SEAT_FIXTURES=1`), checks round trips, refuses a view with an
  extra field, and decodes `runner_capture.jsonl`, real messages the Python
  runner sent in a fogged messaging episode.
- `tools/baselines/seat_protocol.py` holds the Python allowlists;
  `test_seat_protocol.py` (25 tests, in CI) holds them equal to the Rust
  fixtures key for key and checks the client-message parser.

### HS-2: the runner seat

- `tools/baselines/human_seat.py`: `SeatServer` (loopback ROUTER, relay key,
  owner-only endpoints file), `SeatSession` (seq, turns, queue, settings,
  attachment, results kept for resume, `seat_io.jsonl`), `HumanSeatPolicy`
  (behind the fake provider at zero tokens), `SeatPacer` (paced advances,
  pause while detached, views and clock states on the runner's thread), the
  allowlisted `build_seat_view` and `build_seat_episode`, and `HumanSeatRun`,
  the wiring `run_agent` calls.
- `llm_agent.py`: `--human-seat SEAT` with `--seat-pace-tps` (120),
  `--seat-queue-max` (3; 0 on the replay clock), `--seat-auto-wait`,
  `--seat-reminder-s`, `--seat-timeout-s`, `--seat-abandon-s` (60, 600,
  1800), `--seat-endpoints-file`, `--seat-io-log` (both default next to the
  step log), `--seat-pseudonym`, `--seat-disclose-teammates` (on, D10),
  `--seat-bot BRAIN` and `--seat-bot-delay-ms`. `--wall-timeout` defaults to
  four hours with a human seat. The hooks are small and inert without a
  human seat: `AgentLoop.seat`, `PerAgentRunner.seat_pacer`, a `policy`
  argument to `build_fake_provider`, and `FogTracker.fog_blocks` and
  `send_info`, which the model's render now calls too (the P1 and P2 prompt
  identity pins are unchanged).
- Trace: the seat's rows carry `seat`, `seat_source` (`click`, `key`,
  `composer`, `bot`, `queue`, `auto`, `timeout`), `seat_turn_id`,
  `turn_wall_ms`, `view_seq`, `decided_tick` and `land_tick`; control rows
  `seat_attached`, `seat_detached`, `seat_reminder`, `seat_takeover` consume
  no step. The header and RESULT_JSON carry `human_seats` (controller, arm,
  session id); the seat's `per_agent` block adds the controller
  (`human:<pseudonym>` or `bot:<brain>`), turns, answers by source, decision
  wall time percentiles, reminders, detaches, takeovers, errors and
  abandonment. An abandoned session has outcome `abandoned`.
- `tools/baselines/seat_bot.py`: the headless client, in process
  (`--seat-bot`) or standalone (`seat_bot.py --endpoints FILE`), with the
  view-only brain and the oracle brain.

Tests, `tools/baselines/test_human_seat.py` (22 tests, about 2.5 minutes, in
CI):

- equivalence: the bot playing `heuristic-mem` through the seat protocol
  gives the `--scripted-seat 0:heuristic-mem` trace on the paused clock, and
  `heuristic-comms` gives the scripted trace on `assigned16` with messaging
  (sends, inbox, receipts, the 16-tick charges), apart from wall times,
  reasoning text and the seat fields;
- pacing: the trace is the same at 3000 ticks a second and unpaced;
- clocks: a bot taking 150 ms a decision beside a fast scripted teammate
  leaves the paused and `assigned16` traces unchanged, and the replay clock at
  20 charges it about 3 ticks a decision and the scripted teammate none;
- leaks: every message sent to the seat in a fogged messaging episode passes
  the P1 scanner (node ids, zone and resource pairs, teammate positions,
  state and commands against what the scientist saw or was told), the
  allowlist, the spectator-only key list and a no-positions rule; views
  carry no inbox; messages arrive inside results. The negative control
  (allowlist bypassed, the team's raw observations in the view) fails all
  four checks;
- the session: turns, results with charges, the auto-wait rule (no chains),
  the queue release rule, stale and duplicate commands, resume, reminders,
  timeouts, abandonment, the pause while detached, the relay key and
  takeover on a real ROUTER, the owner-only endpoints file, the arm's
  refusals of pace changes, interrupts and queues on the replay clock;
- an out-of-process runner driven by the standalone bot through its
  endpoints file, and a session nobody answers ending `abandoned`.

Found while building:

- The bot answered turn 1 twice: a `turn` queued before the client attached
  reached it after its `resume`, next to the resent open turn. The runner
  refused the second command, but the oracle brain had already taken a
  second decision and diverged. Clients now answer each turn id once, and
  6.4 says so.
- The sim's own process and deposit options (`can_process`, `can_deposit`)
  carry the station's position. They are part of the model's render and
  the station position is public, so they pass as opaque values; the
  no-positions check exempts them and nothing else.

Not in HS-2, as planned: interrupts and pace changes (refused with
`not_in_this_arm`), the live clock, more than one human seat per run, the
reveal token (the launcher fills it), and the result of the seat's last
call before the end (a model never reads it either).

### What the next packages need to know

- **HS-3 (bridge seat route).** Read `seat_router` and `relay_key` from the
  runner's endpoints file (`--seat-endpoints-file`). Send
  `[seat id, relay key, JSON]` from one DEALER and read `[seat id, JSON]`.
  Forward the browser's messages as they are; send `detach` on close, and a
  `ping` every 5 seconds if the browser does not (the runner treats 15
  seconds of silence as detached). Never drop `turn`, `result`, `error` or
  `end`; a `view` may be superseded. Gate the spectator route for seat
  tokens on the `end` message. As built (section 17): the client sends
  `resume` itself, as its first message on every open, and the bridge
  forwards it and sends none of its own; a connection displaced by a
  takeover is closed with WebSocket close code 4001 (`CLOSE_TAKEN_OVER`),
  after which a client does not reconnect (finding T2).
  `seat_bot.py` is a reference client.
- **HS-4a (viewer seat view).** The contract is the fixtures in
  `thaw-protocol/tests/fixtures/seat/` and `runner_capture.jsonl`. Place
  scientists from `SeatEpisode` zone positions and `location` (route id,
  progress, heading); teammates come by zone or last-seen zone, never as
  points. Build the team log from `result.content` (the model's tool-result
  JSON: `inbox`, `sent`). Answer each turn id once. `clock.state` never
  names a teammate; do not add a thinking indicator per teammate.
- **HS-6 (replay check).** Seat rows carry `decided_tick` and `land_tick`;
  model rows on the paused and replay clocks carry only the landing tick as
  the command row's `tick_before`. `seat_io.jsonl` has every message both ways
  with wall time.
- **HS-5 (launcher).** Run the runner with `--human-seat`, point the bridge at
  the endpoints file, keep `seat_io.jsonl` and the endpoints file in the
  session directory, and pass no `--condition-id` (finding L6).

## 16. Built: HS-4a, the viewer's seat view

Built on `wip/human-seat-hs4a` on 2026-09-25. Only `thaw-viewer/` and two
viewer tools changed; no sim, protocol or runner code.

- **Seat mode** (`thaw-viewer/src/seat/`): `--seat URL` with `--token`
  natively, `?seat=URL&token=T` on the web, and `--seat-capture FILE`
  (with `--at-tick` or `--at-seq`) natively. The app runs the map, the
  scientists, the fauna and the art, fed from seat messages only, and
  leaves out the spectator adapter and live feed, the derived fog table,
  the analysis marks, the message, decision, marker and comparison layers,
  the inspector, the HUD and the timeline. The camera starts on the follow
  mode, focused on the seat's scientist.
- **The model** (`model.rs`): the map from `SeatEpisode` with no nodes; the
  node table grows from `world` and `known_nodes`, every node at its zone's
  center, and the map's views are rebuilt when it grows. The seat's
  scientist is placed from its zone, or its route, progress and heading.
  Teammates get a point only at a zone's center while in view in a zone,
  held there between views (a new `AgentFrame.snap`, so a teammate is
  never drawn between zones); in view on a route they are a badge beside
  the seat, out of view a hollow ring at the last-seen zone with its age
  (or "last seen on a route" in the panel). Zones and routes carry their
  last-seen state. The fog view (in view, remembered, never seen) comes
  from each view's `world`, `known_nodes` and `unseen_zones`, and the
  map, props, regions and steam apply it as they apply the focused fog
  view. A view that arrives before `hello` (queued before the client
  attached) is dropped; the runner resends the latest after it.
- **The seat state** (`state.rs`): turns by id, results by turn id (a
  result resent on resume is logged once), the clock, the last error, the
  end, and the team log from `result.content` (`inbox` entries and `sent`
  receipts, at the turn a model reads them). `answer(turn_id, tool,
  arguments, source)` is the one way a command leaves the seat: it
  refuses while read-only (HS-4a), after the end, for a turn that has a
  result or was answered, for a turn that is not open, and for a tool the
  turn does not offer, and records the turn id so it is answered once.
- **The HUD** (`hud.rs`): the station, the seat's place, energy, bandwidth
  and cargo, each teammate's line, the open turn and its tools, the last
  call with charge and landing tick, the team log; the clock strip (YOUR
  TURN, RUNNING, WAITING ON THE TEAM, PAUSED: DISCONNECTED, EPISODE OVER)
  with the tick, the open turn and the seat's own action, naming no
  teammate; the end card; the waiting card before the first view.
- **The link** (`link.rs`): JSON text over the WebSocket, `resume` with the
  last seq on every open, a `ping` every 5 seconds, the live feed's
  reconnect backoff, and no reconnect after a close with code 4001
  (`CLOSE_TAKEN_OVER`, finding T2). The outbox is cleared on each open.
  Natively a thread polls the outbox between reads; on the web a system
  flushes it.
- **Fixtures and shots.** `thaw-viewer/tests/seat_fixtures/
  session_fog_r60.jsonl` is a real session thinned to a view every 50
  ticks plus the view before each turn (`tools/viewer/
  seat_session_fixture.py`, which gives the free command that made it:
  the in-process seat bot with the heuristic-comms brain beside a
  heuristic-comms teammate, `fog_r60_1x`, assigned 16, messaging).
  `tools/viewer/seat_shots.py` takes `docs/reboot/art_shots/seat_*.png`
  from it.

Tests (viewer 168): every protocol fixture and the runner capture decode
through the seat state; the session builds the model with no node outside
the seat's memory, no node position, no teammate off a zone center, no
fauna schedule, thaw centers, structures, corruption or message payloads;
the capture's view places the seat 0.256 along route 1 and gives the
teammate in view on a route no point; fog states from the seat data; the
team log from the capture's inbox and from synthetic receipts; a resent
result logged once; each turn answered at most once and never while
read-only; a growing node table rebuilds the views; the strip never names
a teammate; the end card; the native client against a local WebSocket
server (resume on open, a message decoded, no reconnect after 4001); and a
source test that the seat module names no spectator type, decoder, live
feed, derived fog table, fauna schedule, thaw centers, corruption or
sidecar. Classic shots stay byte-identical (13 of 13).

### What HS-3 and HS-4b need to know

- **HS-3.** The viewer sends `resume` itself on every open, as its first
  message, with its last seq; the bridge should forward it rather than
  send one of its own (two resumes would make the runner resend twice,
  which the viewer tolerates but the log would show). It closes a
  displaced connection with code 4001 and the viewer stops there. The
  viewer sends text frames and reads text or binary.
- **HS-4b.** Input goes through `SeatState::answer` and then
  `SeatLink::send`; set `read_only` false. Gestures should be enabled from
  `open_turn().tools` and the view's `available_actions` at the newest
  view, not at the playhead. The outbox is cleared on reconnect, so a
  command sent while the socket was down is dropped: the runner resends
  the open turn after `resume`, but `answer` has already recorded the turn
  id, so HS-4b must clear that id from `answered` when a reconnect happens
  before a `result` for it arrives (or re-send the stored command). The
  panel has no hit areas yet; the action bar, wait controls, queue and
  composer (a DOM text field on the web) are HS-4b's. The team log shows
  a receipt's kind but not its content (the receipt carries none); the
  composer can keep what was sent and match it by tick.

## 17. Built: HS-3 and HS-6

Built on `wip/human-seat-hs36` on 2026-09-25. No sim code changed and no
prompt pin moved; `thaw-bridge` gained a module, the runner two options and
a final row field, and two readouts learned the seat's control rows.

### HS-3: the bridge's seat route

`thaw-bridge/src/seat.rs`, wired into the listener in `lib.rs` and the CLI in
`main.rs`:

- **Routes.** With `--seat-tokens`, the handshake routes on the path: `/` and
  `/spectate` serve the spectator stream, `/seat/<id>` a seat. An unknown
  path or seat is an HTTP 404. Without `--seat-tokens` the bridge behaves as
  before (every path is the spectator stream).
- **Tokens.** `--seat-tokens FILE` is JSON, `{"seats": {"0": "<token>"},
  "observer": "<token>"}`, each token at least 16 characters; the launcher
  writes it owner-only. The seat token rides in the query string
  (`/seat/0?token=...`), is compared in constant time, and a
  missing or wrong one is an HTTP 401. No log line prints a query string or
  a token (the end-to-end test greps the bridge's log for them).
- **Spectator gating.** A seat's token opens the spectator route only after
  the runner has sent that seat its `end` (HTTP 403 before). The spectator
  route otherwise needs the observer token. A request with no token is an
  HTTP 401 whether or not an observer token is set (HS-5 made this the
  default); a bridge started without `--seat-tokens` serves the stream to
  anyone, as before.
- **Relay.** `--seat-endpoints FILE` names the runner's endpoints file; the
  bridge waits for it (`--seat-wait-s`, 600) and connects one DEALER to
  `seat_router`. Frames are `[seat id, relay key, JSON]` out and
  `[seat id, JSON]` back. The browser's messages go through as they are,
  its `resume` included: the client sends `resume` with its last seq as its
  first message on every open (the viewer does, HS-4a), and the bridge sends
  none of its own. The bridge adds `detach` when the connection closes, and
  a `ping` when the client has sent nothing for `--seat-ping-ms` (5000). Its
  own ping nonces start at 2^40, and the runner's pongs to them are not
  passed on.
- **Allowlist again.** Every runner message is decoded as a
  `SeatServerMessage` before it is passed on; one that is not (an extra
  field, an unknown type) is dropped, counted and logged. The Rust types
  are the allowlist on this side too.
- **Takeover.** A second connection with the seat's token takes the seat: the
  first gets close code 4001 ("taken over by another connection"), which
  the viewer does not reconnect from, and is not detached from the runner;
  the new one sends its `resume`. Only closing the
  connection that holds the seat sends `detach`.
- **Never dropped.** A seat's queue drops only superseded `view` and `clock`
  messages. With nothing droppable queued it grows past `--client-queue`
  rather than lose a `turn`, `result`, `error`, `hello`, `pong` or `end`; a
  client that stops reading is cut off by the write timeout. Seat
  connections count against `--max-clients`. Client messages are limited to
  64 KiB.
- **After the end.** The bridge keeps the seat's last `hello` and its `end`.
  A connection after the end gets those two, and what a client sends after
  the end goes nowhere (the runner has gone).

On the Python side, `tools/baselines/ws_client.py` is a small standard-library
WebSocket client, `seat_bot.py` gains a WebSocket transport (`--url`; the
bot resumes first thing on either transport, as the viewer does), and
`llm_agent.py` gains
`--seat-bot-url` for the in-process bot.

Tests:

- Rust, 11 in `seat.rs`: the tokens file; routing and token checks
  (percent-encoded tokens, trailing slashes, 401, 404); the spectator gate
  before and after the end; the queue keeps everything but views; runner
  messages outside the protocol are refused and the bridge's pongs held back;
  takeover and detach; hello and end after the end; and over real sockets
  against a fake runner ROUTER, the exact frame layout both ways, takeover
  with close code 4001, detach on close, the ping for a silent client, and
  the handshake refusals.
- `tools/seat/test_bridge_seat_route.py` (in CI): the heuristic-comms bot on
  `assigned16` with messaging, through a `thaw-bridge` process, gives the
  direct-socket trace decision for decision (with the seat's decision
  fields) and the same turns and results at the seat; the refusals before
  the run; the spectator route opening for the seat token after the end and
  a late connection getting hello and end. A second test runs the runner in
  its own process: a first client reads its turn and leaves (the runner
  records `seat_detached`), and the standalone bot connects, gets the open
  turn resent with its id unchanged and plays the episode out.

Found while building:

- The runner's `seat_takeovers` counts changes of the relay peer, which with
  one DEALER per bridge means a bridge restart, not a second tab. A tab
  takeover is the bridge's (logged, counted in its stats line); the runner
  sees the seat stay attached, which is what it is.
- Without an observer token the spectator route answered a request with no
  token, so a seat's browser could open the full stream by leaving its token
  off. HS-5 closed it: with seat tokens configured, a request with no token
  is refused whether or not an observer token is set.

### HS-6: the replay check

`tools/seat/replay_session.py TRACE [--result LOG] [--metrics BIN]`: a fresh
paused sim with the run's config (its `config_sha256` must still match) and
seed; every command that reached the sim re-sent at its landing tick, in
agent-id order, in a dispatch batch through the runner's own tool surface
(`dispatch_tool_call`); the clock advanced through the environment's
`advance_ticks` in chunks of 1000, as the runner does.

- **Landing ticks.** A seat row's `land_tick`; a model row's `tick_before`.
  Wherever a row carries more, the tool checks it: `land_tick` equals
  `tick_before`, and on the assigned clock `decided_tick` plus
  `assigned_charge_ticks` does too. On the replay clock (finding W2), a
  seat taking 150 ms a decision at R = 20 lands its commands ticks after it
  decided them, every seat row's `land_tick` equals its `tick_before`, and
  the run replays exactly; that is a test.
- **Per command.** The replayed call must be queued (it reached the sim in
  the run), and in a non-blocking run its `action_result` and `tick_after`
  must match the row's.
- **Where the run ended.** After the episode's own end, the sim's
  EpisodeScore hashed as the witness hashes it (`score_hash`), the survival
  tick and the outcome. Where the runner stopped it (a step cap,
  abandonment, an error), the canonical sha256 of a world snapshot at that
  tick against the runner's `final_snapshot`: `llm_agent.py --final-snapshot`
  (auto: on with `--human-seat`, off for model runs, whose rows and
  RESULT_JSON are unchanged) takes it while the sim still runs and writes it
  to the `final_state` row and RESULT_JSON.
- **Metrics.** When the run kept the sim's metrics log (paid runs do, under
  `metrics/`), its hash up to the end tick, as the witness hashes it.
- A run passes when everything compared matches and at least one world-state
  reference (score, snapshot or metrics) was there. A run directory's
  `logs/<name>.log` and `metrics/<name>.bin` are found by themselves.

Results, all free and local:

- Fake-provider runs: a seat-bot session, a per-agent run beside a scripted
  seat, a centralized run, the replay-clock session and an episode that ends
  on its own (`level0_12x`) all pass. The negative controls fail as they
  should: a seat command moved one tick later, a changed `move_to` target,
  and a wrong recorded snapshot hash (only the snapshot check fails).
- Seven recorded paid traces from `rebuttal/runs` replay exactly, score and
  per-tick metrics hash both matching, about 30 seconds each: Luna on
  `fog_r60_1x` (`reboot_p1_B1_r60_b` seeds 6 and 7, a win and a loss at
  12949), Luna without wake (`reboot_p1_B3_nowake_a` seed 2), Luna on
  `fog_open_1x` (`reboot_p1_B1_open_a` seed 2), Luna on the paused clock
  (`reboot_p1_phaseA_a6_v1` seed 1, 546 commands), Terra
  (`reboot_p1_B2_r60_s1` seed 1) and a centralized P0 run
  (`reboot_p0_fairness_v1`, `econ_m133_b50_1x` seed 1). The model runs had
  no replay check before; they pass it.

The readouts: `episode_metrics.episode_behavior` and `behavioral_readouts`
(and through it `behavior_digest`) leave the seat's control rows out of the
turn accounting; the other P1 readouts read a seat trace unchanged.

Tests: `tools/seat/test_replay_session.py` (16, about two minutes, in CI).
Its paid-trace case runs when a recorded per-agent trace is present under
`rebuttal/runs` or `THAW_REPLAY_RUNS_DIR`, and skips otherwise.

### What the next packages need to know

- **HS-4a and HS-4b (viewer).** Connect to
  `ws://HOST:PORT/seat/<id>?token=<token>` and send `resume` with the last
  seq seen as the first message (the viewer already does; the bridge sends
  none). Seat messages arrive as text frames; send
  text frames of at most 64 KiB. Close code 4001 means another tab took the
  seat: show it and do not reconnect. Keep pinging every 5 seconds; a pong
  arrives only for your own pings. After `end`, a reconnect gets `hello` and
  `end` only, and `/spectate?token=<seat token>` opens the reveal.
- **HS-5 (launcher).** Start the bridge with `--seat-tokens FILE` (owner-only,
  with an observer token, always) and `--seat-endpoints` pointing at the
  runner's endpoints file; the bridge waits for it. Put the runner's stdout
  (RESULT_JSON) and step log in the session directory, set
  `THAW_METRICS_PATH` for the runner so the sim's metrics log is kept, and run
  `tools/seat/replay_session.py <step log> --result <stdout log> --metrics
  <bin>` into the session record. The runner records the final snapshot by
  itself with `--human-seat`.

## 18. Built: HS-4b, the viewer's input

Built on `wip/human-seat-hs4b` on 2026-09-25, from `reboot/manifesto` at
`b50cfa3c`. Only `thaw-viewer/` and three viewer tools changed; no sim,
protocol or runner code. (HS-3's record on `wip/human-seat-hs36` is also
numbered 16; the merge renumbers one of them.)

- **Gestures and their calls** (`thaw-viewer/src/seat/input.rs`). Every
  gesture of section 4.1 is one of the model's tool calls with the model's
  argument names and types: a zone (on the map or its edge marker) is
  `move_to {"target_zone"}`, a route leaving the seat's zone
  `move_to {"target_route"}`, gather, process and deposit pick from the
  sim's own `can_gather`, `can_process` and `can_deposit` entries (node
  id, slot and station, target and slot), repel reads `can_repel`'s
  `leviathan_zone`, W and E are `wait_for {"max_ticks": 1000}`, T is
  `advance_ticks {"ticks": N}`, and the composer is `send_message`. An
  entry is enabled when the open turn offers its tool and the newest
  view's `available_actions` allows it (never the view at the playhead);
  a refused gesture says why.
- **Staging** (`desk.rs`; replaced by direct input in section 20). A
  gesture first stages its call and the preview shows it (`SEND  move_to {"target_zone":4}`, with the way and the ETA
  for a move); the same key again, a second click on the same place,
  Enter or the send chip sends it, Esc takes it back. Sources are the
  protocol's: `click`, `key`, `composer`.
- **Waits.** W waits until done; E, offered only in arms with wake on
  message, is the same `wait_for` call, labeled for what ends it; T takes
  typed ticks (1 to 1000). A toggles the runner's automatic wait with a
  `settings` message; I sends `interrupt` where the arm has interrupts
  (the runner refuses it today, D5).
- **The queue (D6 and finding C7).** Shift with a gesture, Q first, or
  any command while no turn is open, queues it: up to the arm's size,
  commands only, none on the replay clock; the runner releases it at the
  first turn with nothing in flight. The runner replaces its queue with
  each `queue` message and says nothing when it releases one. The viewer
  drops the front of its copy when a result with source `queue` arrives,
  and adds to a non-empty queue only while its turn is open: then the
  runner is waiting, and every result before the turn has arrived, so the
  copy is exact. Adding while the world runs with a non-empty queue could
  resend a command the runner had just released, which would then run
  twice. Clearing is always allowed.
- **The composer** (`composer.rs`). The kinds come from the seat's
  `send_message` schema (its `kind` enum), so the fauna arms get threat and
  rally with no viewer change. Fields per kind are the model's: a
  sighting's zone, type and quantity from `known_nodes` (newest first); a
  claim's zone (the one the scientist was sent to, else the newest
  remembered node elsewhere), optional type and an ETA along the public
  route lengths at the speed the rules text states; a threat's zone and
  fauna type from a fauna in view; a rally's zone and tick; a note. The
  card shows the cost (sighting 2, claim 1, threat 1, rally 2, a note 1
  plus 1 per started 16 bytes past 16, a note on another kind charged as
  a second message), the units left, who is in comm range, the exact call,
  and any reason `plan_message` would refuse it, in which case Enter does
  not stage it. A test holds the costs to the tool description the model
  reads. On the web the note is a DOM `<input>` over the card's note row
  (`dom.rs`): it holds the focus while the composer is open, types the
  note itself, and passes Tab, the arrows, Enter and Esc on; the canvas
  takes the focus back when the composer closes. Natively the keys type
  into the card, and no other system sees them meanwhile (Z, Space).
- **Reconnects (section 16's rule).** `SeatState::answer` keeps each
  command until its result. When the link opens again the viewer sends
  `resume` and then every command still waiting (`reconnected`). The
  runner accepts one command per turn id: a command lost with the old
  connection answers its turn, which the runner resent with its id, and
  one that had arrived is refused as `stale_turn` and stays answered. An
  error `tool_not_offered` or `bad_message` for a pending command reopens
  its turn. The queue is sent again at the next open turn (when the copy
  is exact) and the auto-wait setting at once.
- **The team log** now shows what the seat's own sends said: the call is
  kept and matched to its receipt by kind and tick (a receipt is stamped
  the tick after the send lands).
- **Watching.** `--watch` (`?watch=1`) keeps HS-4a's read-only view with no
  controls. A capture watches unless `--seat-play`; `--seat-keys` plays
  scripted steps (key letters, `enter`, `zone=N`, `text=...`, `shift+`),
  one a frame, through the same intents keys and clicks produce.

Screenshots (`tools/viewer/seat_input_shots.py`, the session fixture at
turn 135 with the controls on): `docs/reboot/art_shots/seat_input_action_bar_3273.png`,
`seat_input_move_target_3273.png` (move mode with a typed zone: rings on
the zones, the way and the call over the target), `seat_input_move_staged_3273.png`,
`seat_input_composer_3273.png` (a sighting with a note being typed),
`seat_input_claim_3273.png` (a staged claim), `seat_input_queue_3273.png`
(a queued move, a wait staged) and `seat_input_wait_ticks_3273.png`. The
HS-4a `seat_*` shots were taken again, since the team log changed. Classic
shots byte-identical (13 of 13).

Tests (viewer 197, one more ignored):

- every gesture's exact call, its argument names against the tool schemas,
  and the recorded session's own calls in the same shapes;
- enable and refuse from the turn's tools and the newest view's options
  (gather, process, deposit, repel, routes that do not leave the zone,
  the arm's message entries), with the reason shown;
- staging and sending by key, click, typed zone, pick list, typed ticks
  and the composer; every action's key, the composer's keys, the script
  steps, map hit testing (zone, route, edge marker);
- the queue: shift and Q, commands only, the arm's size, the turn rule,
  clearing, the release by a `queue` result, none on the replay clock;
- each turn answered once across a reconnect, against a stand-in for the
  runner's one-command-per-turn rule (a lost command lands, an arrived one
  is refused as stale), a refused tool reopening its turn, the queue and
  setting resent, and in the app: the link drops with a command unsent,
  and the next open sends `resume` then that command, once;
- the composer: the kinds from the schema, each kind's call and cost, the
  byte count, the refusals, the fauna kinds' fields;
- receipts showing what was sent;
- end to end, `tools/viewer/test_seat_input_e2e.py` (about 12 s once the
  viewer's tests are built; not in CI's Python job, which does not build
  the viewer): the per-agent runner on `fog_r60_1x`, `assigned16`, with
  messaging and a heuristic-comms teammate, a human seat 0 reached through
  `tools/viewer/seat_ws_relay.py` (a standard-library WebSocket relay to
  the runner's ROUTER; the test takes the bridge's seat route instead
  when the built bridge has it), and the viewer's `seat_input_e2e` test
  playing a zone clicked twice, a claim from the composer, a shift-click
  queued move and a wait, a typed wait of 40 ticks and move mode with a
  typed zone, then waiting until done. The trace has each as a seat row in
  order with the viewer's tool, arguments and source, the queued move
  released with source `queue`, automatic waits with source `auto`, and
  no turn twice.

Found while building:

- HS-3's bridge sends a `resume` of its own when a seat connects (with
  `last_seq` from the query string), and the viewer sends one on every
  open, as section 16 asked. The runner answers both, so the viewer gets
  hello, the results and the open turn twice; it tolerates that (turn ids
  and result ids dedupe), but one of the two should go. The simplest is
  for the viewer to stop sending it through the bridge, or to put its
  `last_seq` in the URL on each reconnect; this is for the merge of HS-3
  and HS-4b.
- The queue's replace-only protocol has the resend race described above.
  The rule here avoids it without a protocol change; a runner echo of the
  queue after each release would let a person grow the queue while the
  world runs.
- A receipt's tick is the send's landing tick plus one.

### What HS-5 (the launcher) needs to know

- **The URL.** Web: `http://127.0.0.1:8080/?seat=ws://127.0.0.1:PORT/seat/0&token=TOKEN`
  (the bridge's seat route and the seat's token); native:
  `thaw-viewer --seat ws://127.0.0.1:PORT/seat/0 --token TOKEN`. Add
  `&watch=1` (`--watch`) for a view that sends nothing. The page needs no
  change: `index.html`'s canvas already takes focus (`tabindex`), and the
  note field is added to the body while the composer is open.
- **The runner's options** the viewer relies on: `--human-seat`, the
  queue size (`--seat-queue-max`, 3; 0 on the replay clock), the automatic
  wait on by default (`--seat-auto-wait`), messaging for the composer, and
  `--wake-on-message` for the E entry. No `--condition-id` (finding L6).
- **Two resumes** (above): pick one when HS-3 and HS-4b merge.
- **The reveal.** The end card still says the replay opens from the
  session's reveal link; the viewer does not show `end.reveal_token` or
  open the spectator route itself, so the launcher prints the link.
- **Wasm.** 5.77 MB gzipped with the input, from 5.71 (budget 6.1).
- **By hand, still to do in FP1:** the web composer with a real keyboard,
  paste and an input method; a reload mid-turn (the resent command); the
  bridge killed and restarted with a command in flight.

## 19. Built: HS-5, the launcher and session records

Built on `wip/human-seat-hs5` on 2026-09-25. No sim, protocol or runner
code changed; `thaw-bridge` changed one rule, and the launcher is new.

- **The spectator route is closed by default.** With `--seat-tokens`, a
  request to `/` or `/spectate` with no token is an HTTP 401 whether or not
  an observer token is set (section 17 left it open without one). It opens
  for the observer token, or for a seat's token after that seat's `end`. A
  bridge started without `--seat-tokens` serves the stream to anyone, as
  before. The launcher sets an observer token anyway.
- **The launcher.** `tools/seat/play.py`, with `scripts/play.py` as the
  one-line entry. FP1 defaults: `fog_r60_1x`, seed 1, `assigned16`,
  messaging and wake on message on, seat 0, one `heuristic-comms` teammate,
  pace 120, kinds disclosed. It starts the runner (`--human-seat`,
  `--condition-header off`, `--condition-id human_<config>_<arm>`, the
  scripted seats, `THAW_METRICS_PATH` and `THAW_SIM_EXTRA_ARGS` with
  `{spectate_port}`), reads the sim's spectator endpoint from the runner's
  stderr, starts the recorder in its own thread, starts `thaw-bridge` on
  port 0 with fresh 128-bit seat and observer tokens (owner-only file) and
  the runner's endpoints file, and then the viewer: the web bundle
  (`trunk build --release` when it is missing or older than its sources)
  from a quiet loopback static server that logs no request line, opened
  with `?seat=...&token=...`, or the native viewer with `--seat`. Every
  port is assigned by the OS.
- **Teammates.** `--teammate heuristic-comms|heuristic-mem|heuristic`
  scripts every other seat; `--teammate model` runs the per-agent model
  loop on the fake provider (`--teammate-policy`, USD 0). FP2 uses
  `--teammate model --teammate-provider mantle` with `THAW_AWS_PROFILE` set.
  This path pins GPT-6 Luna, Mantle us-east-1, medium effort, 40k context,
  and a 2 USD per-session modeled spend cap, with a P5 reservation and
  settlement ledger. If the cap stops the run, the session records
  `paid_cap_reached` rather than an episode outcome.
- **Shutdown.** The runner and its sim run in their own process group. The
  launcher traps SIGINT, SIGTERM and SIGHUP; on the episode's end or a
  signal it sends the runner SIGINT (then SIGTERM, then SIGKILL to the
  group), stops the bot, the recorder, the viewer, the bridge and the static
  server and writes the record. A browser reload is
  the bridge's takeover and needs nothing from the launcher.
- **The record.** `target/sessions/<session>/` (mode 0700): `manifest.json`
  (config, config sha256, seed, arm, seat, controller, teammates, command
  lines with tokens redacted, the runner's environment, exit codes, the
  recorder's counts, git sha and dirty flag, `thaw-protocol` and seat
  protocol versions, sha256 of the sim, bridge and viewer), `episode.toml`,
  `trace.jsonl`, `seat_io.jsonl`, `seat_endpoints.json` (owner-only),
  `runner.log` (RESULT_JSON), `runner.stderr.log`, `result.json`,
  `metrics.bin`, `session.thawrec`, `bridge.log`, `replay.json` and
  `replay.txt` (`replay_session.py <trace> --result runner.log --metrics
  metrics.bin`), and `summary.md` (outcome, survival, turns by source,
  decision wall time, the seat's commands, the replay verdict, wall time).
- **Headless.** `--headless` runs the standalone seat bot
  (`seat_bot.py --url`, the view brain) through the bridge's WebSocket
  route in place of the browser, with the pseudonym `seat-bot`. The launcher
  exits 0 only when the runner finished, every record file is there and
  the replay check passed. `tools/seat/test_play.py` (in CI) runs it for 30
  steps a scientist and checks the record, the replay verdict, that no
  token reached any record file, that `hello` carries no condition id, and
  the owner-only modes.

Results, free and local: headless sessions at 30 and 40 steps a scientist on
`assigned16` and on the paused clock with a fake model teammate pass the
replay check (snapshot and metrics), and a Ctrl-C mid-session leaves no
process behind and a record marked `interrupted`.

- **The reveal.** After the episode's end the launcher checks that the
  spectator route opens for the seat's token and still refuses a request
  with no token (`reveal_route_status` in the manifest), prints the reveal
  (`?live=ws://.../spectate?token=<seat token>` on the web page, the same
  with `--live` natively, and `--frames session.thawrec` for the whole
  episode), and keeps the bridge and the page up until Enter, Ctrl-C or
  `--linger-s` (1800). The tokens file is deleted as soon as the bridge has
  read it.
- **Resume.** One per open: the headless test holds the runner's
  `seat_io.jsonl` to exactly one `resume` from the client and none from the
  bridge (the merged HS-3 forwards the client's and sends none of its own,
  which settles the two-resume note of section 18).

Merged with HS-4b (section 18) on this branch; the launcher's web page is
the HS-4b viewer with input, so `scripts/play.py` is the FP1 command.

Not in HS-5:

- A session ended with Ctrl-C has no RESULT_JSON (the runner does not write
  one when interrupted), so its record skips the replay check.
- The live reveal shows what the bridge holds of the stream after the end:
  the latest header, frame and end, which is the true final state, not the
  episode. The whole episode is the `.thawrec` in the native viewer; the web
  viewer cannot open a `.thawrec`. `end.reveal_token` stays empty, since the
  runner writes `end` and the bridge passes it through unchanged.
- The runner sees the out-of-process bot as a person (`human:seat-bot`);
  the manifest says `bot:view`.
- CI's headless run uses the seat bot, not the viewer: the Python job does
  not build the viewer. The viewer's input path through the bridge is
  `tools/viewer/test_seat_input_e2e.py`, run by hand where the viewer's
  tests are built.

### What FP1 needs to know

- `scripts/play.py` builds what is missing (the web bundle takes about ten
  minutes the first time), opens the page on seat 0 and prints its URL; a
  reload keeps the seat. Things to try by hand, from section 18: the web
  composer with a real keyboard, a reload mid-turn, the bridge killed with a
  command in flight (the launcher does not restart the bridge; a restarted
  one needs the same tokens, which the launcher has deleted, so that case
  ends the session).
- The record goes to `target/sessions/<session>/`; the owner's playtest
  notes for cards A1 and A2 can cite its `summary.md` and replay verdict.

## 20. Amendment: direct input (owner feedback, 2026-09-25)

The owner's playtest of the HS-4b input: "in GUI play testing, confirming
every command with Enter felt unnecessary and very non-idiomatic to games."
In HS-4b every gesture first staged its tool call in a preview line and
needed the same key again, a second click or Enter to send. This amendment
replaces that with the input model of real-time strategy games, where a
gesture acts at once. It changes only the viewer (`thaw-viewer/src/seat/`);
the protocol, the runner, the one-command-per-turn rule, the reconnect rule
(section 16) and the queue rules of D6 stay as they are.

### 20.1 Commands send on the gesture

- **Moving.** A left click on a zone (on the map or its edge marker) or on
  a route leaving the seat's zone sends `move_to` at once. A right click on
  a destination does the same, as in RTS games. M still opens move mode for
  keyboard play: a click, or a typed zone id and Enter, sends the move.
- **Action keys.** G gather, P process, D deposit, R repel, W wait until
  done and E wait for a message send their call at once. When G, P or D
  has more than one choice (several nodes, several slots), a pick list
  opens and a number or a click on a row sends that choice; the list is a
  choice, not a confirmation.
- **Context actions.** A left click on the seat's own scientist, or on the
  zone it stands in (where its nodes are drawn), opens a list of what can
  be done there now: gather each node, process and deposit each slot,
  repel, the waits and the composer. A number or a click sends the entry.
  A right click there gathers, as a right click on a resource does in RTS
  games (the pick list opens when there is more than one node).
- **Text entry still ends with Enter.** The composer is text entry, so
  Enter sends the message and Esc closes it without sending. T (wait a
  number of ticks) and a zone id typed in move mode are typed numbers and
  end with Enter the same way.
- **Nothing asks for confirmation.** There is no staged state left in the
  desk: every gesture either sends in the same frame or says why it cannot.

### 20.2 The queue: Shift appends, a plain command replaces

Shift with any command gesture (a click, a right click, an action key or a
pick) appends it to the queue, as in RTS games; a command without Shift
replaces the queue.

- A plain command on an open turn clears a non-empty queue (a `queue`
  message with none, sent first) and answers the turn. A wait keeps the
  queue: waiting is how a queue behind an action in flight gets to run.
- A plain command while the world runs (no turn open) cannot answer a
  turn, so it becomes the next command: it replaces the queue with itself
  and the runner releases it at the first turn with nothing in flight.
  Where the arm has no queue (the replay clock, D6), it is refused with the
  reason, since it would skip the latency charge.
- Shift on an open turn with an empty queue and nothing in flight sends the
  command now: it is the head of a queue that starts at once, as a
  shift-click on an idle unit does. With an action in flight, or a
  non-empty queue, it joins the queue and the turn stays open.
- Shift while the world runs appends to an empty queue. It is refused, with
  the reason, when the queue already holds a command, for the resend race
  of section 18 (the runner says nothing when it releases one).
- Waits never queue (the runner's queue holds commands only).

### 20.3 Mistakes are handled the game way

- **The last sent command shows briefly.** The panel over the action bar
  shows `SENT  move_to {"target_zone":4}` (or `QUEUED`, or `NEXT`) with the
  way and the ETA for a move, for four seconds; the seat's last call and
  its landing tick stay in the side panel. This is a log line, not a gate.
- **A queued command can be cancelled.** X cancels the newest queued
  command, Shift+X clears the queue, and a right click on a queued
  command's marker (a numbered badge beside the target zone of a queued
  move, or its row in the queue list) cancels that one. While the world
  runs only the front of the queue can be dropped safely, since the runner
  may have released it already; dropping the front is correct whether it
  was released or not, and any other entry waits for the seat's turn (the
  refusal says so). Clearing is always allowed.
- **A sent command cannot be taken back**, as in the sim. Nothing in the
  viewer pretends otherwise.

### 20.4 Transparency without a gate

- Hovering over a zone or a route shows what a click would send, with the
  exact tool call, the way and the ETA, as a tooltip over the target and in
  the panel.
- H opens and closes the call log: every call the seat sent this session,
  newest first, with how it went (sent, queued, next), its source and the
  tick. The composer's card still shows the exact `send_message` call as it
  is edited.

### 20.5 The queue mirror

Replacing and cancelling while the world runs can leave the viewer's copy
of the queue out of step with the runner's in two ways, and the viewer now
handles both:

- A result with source `queue` drops the front of the copy only when the
  front is that same call (tool and arguments). Before, any such result
  dropped the front, which after a replace would drop the new command.
- At each newly opened turn the runner reports its queue length
  (`turn.queue_len`). When it differs from the copy, the viewer sends its
  copy again: the runner is waiting, every earlier result has arrived, and
  what the person sees is what will run. This also covers the resend after
  a reconnect.

One case stays open: after a replace with a call identical to one the
runner had just released, the copy can show one command fewer than the
runner holds until the next turn. A runner echo of the queue after each
release (section 18) would close it.

### 20.6 Unchanged

The watching mode (`--watch`, `?watch=1`) and scripted-key screenshots
(`--seat-play --seat-keys`), the one-command-per-turn rule, the reconnect
rule, the automatic wait (A), interrupts (I) and the composer's kinds and
costs are as in section 18. Script steps gain `here` (a click on the
scientist) and `rclick=N` (a right click on zone N).

### 20.7 Built

Built on `wip/seat-direct-input` on 2026-09-25, from `reboot/manifesto` at
`a5543b3b`. The changes are in `thaw-viewer/`, two viewer tools and this
document. `desk.rs` has no staged state left. `state.rs` gained
`queue_replace`, `queue_remove` and the mirror rules of 20.5. `controls.rs`
draws the flash, the queue rows and markers and the call log, and maps
left and right clicks.

Screenshots (`tools/viewer/seat_input_shots.py`, turn 135 of the session
fixture): `docs/reboot/art_shots/seat_input_action_bar_3273.png`,
`seat_input_hover_move_3273.png` (what a click would send),
`seat_input_sent_3273.png` (the call just sent), `seat_input_context_3273.png`
(the actions at the scientist), `seat_input_queue_3273.png` (a sent move
and a shift-queued one with its marker), `seat_input_log_3273.png` (the
call log), `seat_input_move_target_3273.png`, `seat_input_composer_3273.png`,
`seat_input_claim_3273.png` and `seat_input_wait_ticks_3273.png`. The
staged-call shot is removed. Two runs give identical files. The classic
shots are byte-identical (13 of 13). Wasm is 5.78 MB gzipped (budget 6.1).

Tests (viewer 207, one more ignored):

- every gesture sends on its first press or click, and no confirmation
  state is reachable;
- clicks, keys, pick lists, the context list, typed ticks, a typed zone
  and the composer each send the model's call;
- Shift appends and a plain command replaces the queue: on an open turn
  it clears the queue first, and while the world runs it becomes the next
  command;
- cancelling the newest command, a marked one and the whole queue, with
  the front-only rule while the world runs;
- a release from a replaced queue keeps the mirror, and a new turn resends
  a mirror the runner does not hold;
- the replay clock's refusals, the call log, map clicks to intents and the
  queue markers.

End to end, `tools/viewer/test_seat_input_e2e.py` passes through the
bridge's seat route. It recorded 40 seat rows: 35 answered by the viewer
and one released from its queue.

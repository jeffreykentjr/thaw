# Pings: a shared vocabulary for people and models

Status: the human seat controls are implemented and undergoing review.
The protocol and sim path are built (protocol 0.11.0). The determinism witness covers the ping path through a new
condition (`ping_latshort_1x`, reference `docs/reboot/witness/pings.json`),
and every earlier reference still passes (`p3_fauna.json`'s `stkm2_1x`
since PR #681 fixed snapshot hashes that had already drifted on main).

## What a ping is

A ping is a short, typed, placed signal: "look here", "danger here", "I am
going there", "need help here". A person sends one with a click on the map or
in first person. A model sends the same thing with one tool call. Both arrive
as the same message and the viewer draws them the same way, so a human
teammate and an LLM teammate share one language that needs no free text.

Free text (`Note`) and the structured sightings already exist. Pings differ in
three ways:

- They are cheap: one bandwidth unit, so a scenario can make them the default
  way to coordinate.
- They are placed: each carries a zone and, for a seat that can see it, a
  point, so they draw in the world rather than in a log.
- They are closed: a fixed list of kinds, each with one plain meaning. A model
  cannot hide instructions in a ping, and a person can read one at a glance.

## The vocabulary

| Kind | Means | Who uses it for |
|---|---|---|
| `look` | Look here | pointing out a site, a node, a creature |
| `go` | I am going here | claiming a destination so others pick another |
| `help` | Need help here | asking for a second scientist at a site |
| `danger` | Danger here | a creature, a flood, a quake site |
| `done` | Done here | a site worked out, a delivery made |
| `no` | Do not come here | a dead end, a spent node, a closed route |

Six kinds keep the signal picker and the model's tool schema small.
New kinds are a protocol version bump, never a free string.

## In the desktop game

A mission opts in by setting `ping_cost` or listing `"Ping"` in
`[agents.bandwidth] channels`. The player can then send a rally, and the crew
panel shows it as sent, reached (and whom) or lost. Everywhere else the desk
offers notes and companions work as before.

On these missions companions act on what reaches their own radio and on what
they see (`thaw-viewer/src/expedition/ear.rs`):

| They hear or see | They do |
|---|---|
| A rally | Everyone who hears it answers and comes. Enough people beside a leviathan drive it off. |
| A leviathan | Report it once, and stay out of its zone unless rallied. |
| A stalker | Report it once and keep working. |

Where one signal takes more than half of a scientist's energy, nobody has a
second, and the crew works differently. This turns on by itself when
`2 * base_repel_cost * repel_duration` is more than `max_energy` and pings are
open. Three signals uses these rules.
The warning comes while there is still time to walk home. The desk estimates
the walk from the last visible position and checks the radio receipts to count
only those called. A companion still walking out finishes that leg first.

| They hear or see | They do |
|---|---|
| Their own name, or everyone, called home | Drop their work, come to Nansen and wait there, before or after the leviathan lands. |
| A leviathan on Nansen, uncalled | Step out to the nearest site. Anyone already out stays there and fills their pack. |
| The count | Everyone who was called and is standing under it signals once. The player's scientist does too. |

On these missions **C** lists the calls: each companion by name, everyone, the
count, and writing a message. A call to one person is a `Rally` sent to them
alone, and the count is a `Ping` of kind `go` from the player.

A companion who is out of range hears nothing and does nothing. The rules do
not read who is corrupted. An isolated companion does not promise to come.

On every mission, a scientist who runs out of energy in the field walks home
slowly, recovers there and goes back to work.

The desk offers a call only if it changed who wins in simulated shifts. Help,
danger and claims did not, and neither did pairing up beside a stalker or
resting before exhaustion, so companions do none of these.

## Protocol (thaw-protocol)

A new `MessagePayload` variant, appended so earlier payloads keep their
encoding:

```rust
/// A placed signal from the shared ping vocabulary (protocol 0.11.0).
Ping {
    kind: PingKind,
    zone_id: u32,
    /// A point in the zone, or None for the zone as a whole. The sender may
    /// only place it where its own observation can see.
    position: Option<Position2D>,
},

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PingKind { Look, Go, Help, Danger, Done, No }
```

- `base_cost` returns 1 for `Ping`. It has no text, so no text charge.
- It is sent with the existing `Action::SendMessage` and `MessageTarget`
  (one teammate or broadcast). No new action: the bandwidth, range, delay,
  drop and garble rules apply unchanged, which is what makes pings a fair
  comparison with the other payloads.
- The seat protocol needs no new message: the seat's composer already sends
  `SendMessage`, and its view already carries the inbox.
- Per the boundary rule in `CONTRIBUTING.md`, `PingKind` lives in thaw-protocol
  because it is in the serialized form of `Action` and `Observation`.

## Sim handling (thaw-sim)

- Validation in `systems/communication.rs`, before charging: the zone must
  exist; a `position` must lie inside that zone and inside the sender's
  current visibility (the same test the sim uses for what the sender can
  see). A ping that fails is rejected as `invalid_target` and not charged, so
  a sender cannot use pings to probe hidden ground.
- Routing, delay, drop and garble are the existing ones. A garbled ping
  arrives as `Garbled`, as any payload does.
- No new random draws. A ping uses the existing message streams, so no other
  stream's draws change. The witness run for the change records new
  conditions that send pings and checks every existing reference still
  passes.
- Pings expire from the inbox like other messages. There is no persistent
  world marker in the sim; persistence is the team marker board's job
  (`SetTeamMarker`).

## Observation exposure

- In the agent observation, a received ping is an ordinary inbox entry:
  `{"kind": "ping", "ping": "danger", "zone": 3, "position": {...}, "from": 1,
  "tick": 2140}`. `position` is present only when the recipient's own
  observation could see that point at delivery; otherwise the recipient gets
  the zone alone. This keeps the fog contract: a ping never shows a recipient
  ground it has not seen.
- The tool surface (`openreward/`) offers pings through the existing
  `send_message` tool rather than a new one: `kind="ping"`, `ping` (one of
  the six words), `zone`, an optional point `x` and `y`, and `to`. The sim
  accepts pings on every config, but the tools offer them only on a config
  that opts in by setting `ping_cost` or listing `"Ping"` in `channels`
  (both reach the tools through the episode info's `bandwidth_budget`), so
  every existing tool, and every preregistered run, is unchanged. The served rules (`thaw-rules.json`) and
  `docs/api.md` each gain a ping section.
- The sender's receipt is the existing `MessageReceipt` (status, cost,
  delivered to).

## Viewer display

Built on the intent marks and message arcs that already ship (the section
"Read what the crew is doing" in [continuous play](continuous_play.md)):

- Isometric: a ground ring at the ping's point (or the zone's marker when it
  has none), in the sender's role color, with the kind as a single caption in
  the world marker style ("DANGER"). It follows the art bible's ring beat:
  250 ms in, a hold, 400 ms out, then a faint ring until the message's 240
  ticks are up. Danger uses the amber-to-red telegraph colors.
- First person: the same ring on the ground, plus the message arc from the
  sender's chest to the recipient's. In a seat an outgoing ping
  arc uses the real send receipt's delivered recipients. It never invents
  delivery from the requested target, and hidden teammates get no arc. Its caption names the kind
  and zone ("danger at Ember Flats").
- The seat's team log shows "Kepler: danger at Ember Flats".
- Seat honesty: the viewer draws a ping only from the seat's own inbox and
  its own sends. A teammate's ping to someone else is never drawn in a seat,
  nor is any arc to or from a teammate the view does not show.
- Sending: Q or More > Ping opens a draft focused on the six-word Signal
  choice. Left and right change the choice; Tab and up/down move between
  fields. The To field explicitly selects all teammates or one named
  teammate. The Place field offers currently visible zones. In isometric
  view, a short left click or tap on visible ground places an exact point;
  changing Place clears that point. In first person, choose a visible zone
  with the Place field. Enter sends once; Esc closes without a send or move.
  Right clicks and route clicks do not issue movement while composing.
  C opens the full message composer, which offers ping on the same missions.
- Costs and channels: the seat copies the episode's optional `ping_cost`
  and `channels` into its public hello. Zero cost and an empty channel list
  retain their meaning. A closed Note channel removes the note field.
  The draft checks its current schema offer, visible place, exact point,
  remaining bandwidth and any attached note immediately before sending.
  The sim remains the final authority if visibility changes during transit.
- Outgoing rings wait for an accepted ping receipt. Refused sends appear in
  the team log with their actual status and cost, without a success ring.
  Received pings and outgoing receipt feedback remain hidden in world-only
  captures.
- Continuous seats copy the selected scientist's current radio offer from
  its own observation. The host retains actual receipts between refreshes
  in its bounded command history, with at most eight distinct receipt states
  per command. It forwards each state on the original turn's result, keeping
  the first observation tick and exact simulator send tick. A queue
  acknowledgment is not delivery. Reconnect resends the retained states
  without resetting a ring's age or resending the command. Adjacent sends to
  the same teammate cannot borrow one another's receipts.

## Exercise signals with an explicit creator config

The eight canonical play missions keep their original settings. First supply
currently does not opt into pings through the player tools, so its historical
signal-enabled runs do not establish current canonical coverage. The retained
`selfplay.py --test-pings` flag now refuses that unavailable offer before
starting a host or viewer.

Use the existing signal-enabled development config for an isolated input
exercise:

```sh
.venv/bin/python tools/viewer/ping_selfplay.py --config episodes/ping_latshort_1x.toml --renderer native --viewer-binary thaw-viewer/target/release/thaw-viewer --bridge-binary target/debug/thaw-bridge
.venv/bin/python tools/viewer/ping_selfplay.py --config episodes/ping_latshort_1x.toml --renderer webgpu --web-dist thaw-viewer/dist --bridge-binary target/debug/thaw-bridge
.venv/bin/python tools/viewer/ping_selfplay.py --config episodes/ping_latshort_1x.toml --renderer webgl2 --web-dist thaw-viewer/dist --bridge-binary target/debug/thaw-bridge
```

Build matching viewer, web and bridge binaries first. The exercise uses real
keys and pointer gestures, the displayed tool offer and actual delivered
receipts. It places and cancels drafts in both cameras, sends each of the six
signals, checks an explicit teammate and exact visible point, then reconnects
without another command or a clock reset. Replayed receipts retain their
original command identity.

Each output directory contains the exact config copy and declared seed,
action and seat traces, screenshots and a scoped result or failure. The local
host reads that copy with no inherited mission modifiers. Interrupting startup
still closes acquired driver resources and the host. Private route logs are
removed, driver cleanup records redact bearer tokens, and a failed report write
retains the original error. Configs without an
offered Ping channel or explicit `ping_cost`, or without two scientists,
are refused before starting a display.

The default pace is ten ticks per second for engineering checks. This exercise
has no mission-win, voice-listening or video acceptance claim. Matching native,
WebGPU and WebGL2 builds each pass all six delivered signals, explicit teammate
and visible-point placement, both-camera cancellation and active-session
reconnect. Fresh independent review verifies their actual receipts, action and
UI chronology, artifact bindings and all forty-five complete screenshots.
Existing cast clips, full radio chronology and normal-speed listening remain
in the presentation course.

Initial paused browser focus clicks inside the canvas away from Start.
Reconnect focuses the existing canvas and verifies DOM focus without pointer
input or a game command; actual signal gestures still use CDP keys and pointer
events. Both browsers retain the same session and seven command identities
across reconnect. Earlier partial inputs, missing-material acceptance and the
absent-Start reconnect failure remain preserved as rejected records.

Capture-only first-person readiness checks current geometry, actual material
and image assets, and a nonempty set of successfully compiled pipelines.
Bevy 0.19 queues a disabled sparse-update compute placeholder on devices with
fewer than three storage buffers per shader stage. It has no shader or layout;
the engine uploads complete buffers instead. Only that exact default compute
descriptor is excluded, and only with the actual low device limit and an
existing empty sparse-job queue. It cannot satisfy the nonempty requirement.
Every other queued, creating or failed pipeline still blocks readiness.
Actual corrected WebGL2 logs confirm the zero-storage-buffer device and one
disabled placeholder. Waiting diagnostics identify the pending pipeline label
and disabled-placeholder count. Readiness observes the preceding processed
render cache; its three-frame guard is not a zero-latency guarantee for arbitrary
late pipeline insertion or device recovery. The source and runtime audit is in
the external `supported-pipeline-reconnect-fresh-review/REPORT.md` peer.

## Ping density as a scenario knob

Pings make coordination measurable without parsing text:

- **Config.** Under `[agents.bandwidth]`, an optional `ping_cost` (default 1)
  and an optional `channels` list of receipt kinds (`["Ping"]`,
  `["Ping", "Note"]`, or every payload, the default). A send of a kind not
  listed is refused as `channel_closed` and charges nothing. A scenario that allows only pings is a "no words"
  arm; one that allows only notes is a "words only" arm. Both are plain
  config, so they are part of the witness hash and the record.
- **Metrics,** computed from a spectator recording's sends, receipts and
  per-frame actions, never from the viewer
  (`tools/experiments/ping_metrics.py RUN.thawrec ... [--window N]`):
  - pings sent per scientist per minute, by kind;
  - uptake: the share of `go` and `help` pings followed within N ticks by a
    recipient moving to that zone (the same uptake rule the message layer
    already uses for sightings);
  - conflict avoided: the share of `go` pings after which no second
    scientist starts a move to the same zone within N ticks;
  - danger response: time from a `danger` ping to every recipient in range
    leaving or avoiding the zone.
- **Comparison.** The same mission run with "pings only", "notes only" and
  "both" arms, by the same controller, with the bandwidth cap held fixed. The
  costs are free with scripted controllers; any paid model arm needs the
  owner's authorization as every paid run does.

## See it and measure it

Record the witness condition with its spectator stream, view it, and measure
it:

```sh
.venv/bin/python tools/viewer/record_spectator.py tcp://127.0.0.1:19317 -o pings.thawrec &
THAW_SIM_EXTRA_ARGS="--zmq-spectate tcp://127.0.0.1:19317" \
  .venv/bin/python tools/baselines/dp_replay_agent.py --config ping_latshort_1x \
  --synchronous --no-realtime --seed 1 \
  --schedule episodes/schedules/schedule_ping_latshort_1x_exhaustive.json
(cd thaw-viewer && cargo run --release -- --frames ../pings.thawrec --at-tick 60 --camera follow --follow 1)
.venv/bin/python tools/experiments/ping_metrics.py pings.thawrec
```

At tick 60 Fourier's "look" ping rings the station door with a LOOK caption,
Kepler's "go" ring sits on zone 3, and the recent-activity feed reads
"Fourier: look at Station Nansen" (`docs/play/shots/pings_iso_look.jpg`). A
scripted ping lands on the tick after its schedule tick, as any action does.
On that run the metric script counts five pings sent (one of each kind but
help), two refused as `invalid_target` (a point outside its zone, a zone the
map lacks), each charged 2 by the condition's `ping_cost`.

## What shipped

1. Protocol: `MessagePayload::Ping` and `PingKind`, appended after `Garbled`
   so every earlier payload keeps its bytes; thaw-protocol 0.11.0; JSON and
   MessagePack round-trip tests.
2. Sim: placement checks and charging in `consume_messages`, the
   recipient-side point rule in `deliver_messages` (no new system, no new
   random draw), and the `ping_cost` and `channels` knobs; tests on the real
   schedule in `thaw-sim/src/messaging_tests.rs`.
3. Witness: `ping_latshort_1x` (latshort_1x plus `ping_cost = 2`) replays
   latshort_1x's exhaustive schedule with seven scripted pings that
   `dp_replay_agent.py` sends from the schedule's `pings` list. Recorded as
   `docs/reboot/witness/pings.json`.
4. Observation and tool: the inbox entry, `send_message` with `kind="ping"`,
   the observation text, the served rules, `docs/api.md`, and a ping round
   trip in `tools/smoke_test.py`.
5. Viewer: rings and captions in isometric and first person from what the
   view may know, hidden in world-only captures (`thaw-viewer/src/pings.rs`).
6. Knob and metrics: `ping_cost`, `channels` and
   `tools/experiments/ping_metrics.py`.

The human seat now composes and places pings, with outgoing rings and
first-person arcs sourced from receipts. Validation and independent review
are recorded below. Left: a free scripted comparison of the "pings only", "notes only" and "both"
arms, which needs a scripted controller that pings.

## Human seat validation

The controls add no sim mechanic or new action. Existing missions retain
their original tool offers; use a local mission that opts in with
`[agents.bandwidth] ping_cost = 2` or `channels = ["Ping", "Note"]` to see
Q and More > Ping. A mission with `channels = ["Ping"]` offers no note box.

Behavior tests cover the six exact tool calls, zero cost, empty and closed
channels, current bandwidth, points no longer visible, cancellation and a
second Enter, public metadata defaults, receipt matching, and receipt-only
outgoing arcs and rings. The local engineering checks passed:

- `tools/viewer/check_viewer.py`: native and web compilation and lint, 574
  tests passed and four existing tests ignored.
- `cargo fmt --check`, workspace clippy and workspace tests, then a matching
  workspace build for the seat runner.
- Separate Python processes for `tools/baselines/test_human_seat.py` (26
  passed), `tools/baselines/test_seat_protocol.py` (27 passed), and
  `tools/seat/test_replay_session.py` (57 passed, four skipped).
- After receipt-path review, separate processes for
  `openreward/test_live_session.py` (eight passed) and
  `tools/seat/test_continuous.py` (seven passed). These use the matching sim
  and bridge binaries and exercise delayed same-target receipts, actual
  refusal, the current radio budget, the real player WebSocket route and
  reconnect with the original receipt timestamps.

These checks used private viewer and backend targets, the repository Python
environment, and the native art pkg-config path. Native input and both browser renderers each sent all six signals, canceled
without a command, reconnected and won the unchanged supply mission. Those
captures predate the merged camera repair; they establish radio input and
receipt behavior, not current camera motion. Independent review found one
clipped final glyph in the narrow browser radio caption while composing.
Compact corner panels now clear the measured command deck, including wrapped
instructions. Fresh native and both 900 by 507 browser runs now win the supply mission;
the whole caption is visible in both browser repair frames. Native passes
eight input checks, each browser thirteen including sound and reconnect.
[Actual-input records](selfplay.md) retain the commands, source and paths.
Fresh independent review accepts the six controls, authoritative receipt
binding and measured command-deck clearance. It inspected the complete repair
frames and original simulator records, reran all 574 viewer tests and real
WebSocket checks, and defeated deliberate clearance, layout-cache and receipt
matching regressions. Human playtesting remains deferred. The controls expose the
displayed composer labels, values and bounds in the read-only `THAW_UI`
probe so an input exercise can choose from what the player sees.

Log inspection subsequently found render allocator errors during startup and
view changes in the otherwise winning captures. Hidden rings and ribbons now
start with valid transparent mesh buffers and retain them when messages expire;
visibility removes the geometry. The stricter selfplay runner rejects these
engine errors, including styled browser logs. Rebuilt native and both browser radio runs now win with zero renderer
errors; their source bindings, commands and full paths are in the
[actual-input record](selfplay.md). The standalone mesh repair has merged
with independent review and green CI; its checks are in
the rendering record. The controls were rebased onto that
main commit without a production-code change. Independent approval covers
radio input, receipts and caption clearance; equipment art, full motion,
subjective sound and human acceptance remain open.

The first live creator exercise exposed a tool-list shape mismatch before game
start. The player connection sends flat tool descriptions, while model API
helpers return function wrappers. The runner checks the player descriptions and
its regression uses the production controller tool builder. A successful host
preflight alone does not establish successful player input or listening.

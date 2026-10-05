# Pings: a shared vocabulary for people and models

Status: built (protocol 0.11.0), except the human seat's ping menu, which
waits for the seat input owner. "What shipped" at the end lists each piece
and what is left. The determinism witness covers the ping path through a new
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

Six kinds keep the radial menu one ring and the model's tool schema small.
New kinds are a protocol version bump, never a free string.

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
  sender's chest to the recipient's. Today that arc draws for every send in a
  replay or a spectator view, but in a seat only for messages that reached
  the seat: the seat's own sends draw none yet. Its caption names the kind
  and zone ("danger at Ember Flats").
- The seat's team log shows "Kepler: danger at Ember Flats".
- Seat honesty: the viewer draws a ping only from the seat's own inbox and
  its own sends. A teammate's ping to someone else is never drawn in a seat,
  nor is any arc to or from a teammate the view does not show.
- Sending: the seat gets a radial menu on a hold of the existing select
  button over the ground (fenced files: `seat/controls.rs` and `seat/desk.rs`
  belong to the seat input track, so this lands with that owner). One ping
  per key press, rate limited by bandwidth alone.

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

Left: the human seat's ping menu (the seat input files are another track's;
the menu lands with that owner), first-person arcs for the seat's own sends,
and a free scripted comparison of the "pings only", "notes only" and "both"
arms, which needs a scripted controller that pings.

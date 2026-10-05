# Pings: a shared vocabulary for people and models

Status: spec only. Nothing here is implemented. It waits for the second wave
of the viewer push, because it adds a sim message and so needs a determinism
witness run that only adds conditions (see `CONTRIBUTING.md`, "Determinism").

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
- The tool surface (`openreward/`) gets one tool, `ping(kind, zone,
  position?, to?)`, documented with the six meanings above and nothing else.
  The rulebook and `docs/api.md` gain one section each.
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
  and an optional `channels` list (`["ping"]`, `["ping", "note"]`, or every
  payload, the default). A scenario that allows only pings is a "no words"
  arm; one that allows only notes is a "words only" arm. Both are plain
  config, so they are part of the witness hash and the record.
- **Metrics,** computed from the action record and receipts, never from the
  viewer:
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

## Wave 2 work list

1. Protocol: `Ping` and `PingKind`, a protocol version bump, round-trip tests.
2. Sim: validation and charging, tests for the fog rule and the rejection.
3. Witness: new conditions that send pings; every existing reference passes.
4. Observation and tool: inbox entry, `ping` tool, rulebook and API sections.
5. Viewer: ring and caption from the seat's inbox; first-person arcs for the
   seat's own sends (from its receipts), which do not draw today; the seat menu with the
   seat input owner.
6. Config knob and the metric script, with a free scripted comparison.

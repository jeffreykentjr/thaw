# Client: thaw-viewer and human seats

The current human and hosted-play direction is in the
[play roadmap](../archive/2026-10-viewer-production/play_roadmap.md), with separate [Thaw gameplay](../archive/2026-10-viewer-production/thaw.md)
and [Byplay 2.0](../archive/2026-10-viewer-production/byplay2.md) tracks. This document preserves the viewer
and research-seat implementation history. Commander is the intended default;
the shipped human seat still controls one scientist through research clocks.

## What byplay taught

Byplay (`jeffreykentjr/byplay`) is an Elixir, Phoenix and LiveView platform. Its
parts:
- It supervises one `thaw-sim` process per episode.
- It fans observations out over Phoenix channels at 10 Hz.
- A Pixi renderer draws procedural vector art.
- A Rust codec (Rustler) translates MessagePack to JSON using a hand-vendored copy of
  `thaw-protocol`.

Its post-playtest critique (`docs/thaw-2d/revision/README.md` in that repo) and its
PRs record the lessons:

| lesson | consequence for thaw-viewer |
|---|---|
| Commander Mode (one person, all four scientists, keys 1 to 4) makes attention under time pressure the game | Keep it as the default human mode |
| The vendored protocol drifted and caused a late-game hang (byplay PR #8) | Depend on `thaw-protocol` directly, starting with the spectator frame in stage 2 |
| 10 Hz snapshots of a 60 Hz world need heavy client interpolation | Interpolate positions along routes; take frames at 20 Hz or more when live |
| Procedural blobs and shapes read as a prototype | A real art direction and a licensed asset set |
| Explorer Mode teammates were a fixed priority list behind a mock model | Seats filled by the scripted baselines or real models through the runner |
| Voice was a stub | Text messages through the game channel only; voice is out of scope |

## Stages

Order set by the owner on 2026-09-23. The full mechanics set comes first: fog and
messaging in P1, then the rest of the roster. The viewer grows the overlays each
mechanic needs as it lands (stage 2b). The overlay design is in
`docs/reboot/ui_design.md`. On 2026-09-24 the owner moved the art pass earlier,
to run alongside the mechanics (`STATUS.md` priority 2), and the human seat was
designed and built on 2026-09-25 ahead of its P5 slot, as a first playable for
the owner (`human_seat_design.md`).

1. **Replay spectator.** Done.
   - `thaw-viewer` (Bevy 0.19.1) plays a `replay.json` with pause, speed and
     scrub, natively and on the web (WebGL2 via trunk).
   - `tools/viewer/export_replay.py` writes `replay.json` from a spectator
     recording (`--frames`), or, for older runs, from the episode TOML plus
     the metrics log. The bundled sample now comes from a recording, so it
     carries true buffers every frame, action progress, node quantities, zone
     terrain and events; the metrics-log path keeps its old gaps (deposits
     logged as moves, buffers held between dispatch lines).
   - Zone names: a zone config may carry an optional `name`, passed to
     viewers in the header's zone list; unnamed zones show as "Zone N".
     Only the viewer fixture (`episodes/test_viewer_fauna.toml`) names its
     zones, so the certified configs are unchanged.
2. **Live spectator.** Working on a branch, stage 2 of P0.
   - `thaw-protocol` 0.6.0 has `SpectatorMessage` (`header`, `frame`, `end`;
     see `engine.md` section 4). The sim publishes it with
     `--zmq-spectate ENDPOINT --spectate-every N` on its own PUB socket.
   - `thaw-bridge` relays it to WebSocket clients and replays the latest
     header, frame and end message to late joiners.
   - `thaw-viewer --live ws://...` natively and `?live=ws://...` on the web
     follow the stream; `--frames run.thawrec` plays a recording from
     `tools/viewer/record_spectator.py`. Replay files, recordings and the
     live stream feed one append-only model through one adapter.
   - `tools/viewer/live_demo.py` runs the whole chain with the scripted
     heuristic.
   - Tested: protocol round trips, the sim's frame builder on a spawned
     world, the bridge's relay and cache logic and one real WebSocket
     round trip, the viewer's adapter, append, sampling and follow logic,
     the recorder and exporter on synthetic recordings. By hand: full
     heuristic episodes recorded (msgpack and JSON), the native viewer
     following a realtime episode, and the web build following one in
     headless Chrome.
   - Drawn: fauna by type (interpolated between frames), structures with
     health, team messages as speech bubbles and in a message and event
     log, zone terrain with flood rings and biosphere glow, flooded routes.
     Both clients reconnect with backoff and show the connection state.
     The bridge bounds memory and threads: a receive high-water mark, a
     per-client queue that drops the oldest frames of a slow client,
     handshake and write timeouts, and a cap on connections (HTTP 503 past
     `--max-clients`). `scripts/quickstart.py` runs the whole chain in one
     command (issue #199).
   - Not done or untested: interpolation along routes (positions are
     straight-line lerps between frames, fine at one frame per tick, crude
     at large `--spectate-every`); no load test with many viewers; the
     WebSocket is plain `ws://` with no auth; structures are drawn from
     unit tests and synthetic data only (the scripted heuristic never
     builds).
2b. **Mechanic overlays.** Done (UI-1 to UI-8, `ui_design.md`). Each overlay
    shows one mechanic:
    - what each scientist sees and remembers under fog;
    - message flow and receipts;
    - per-decision command gap and thinking time;
    - event markers on the timeline;
    - two runs compared side by side (`--compare`).
2c. **Art pass.** Started early and built in stages (`art_design.md` sections
    10 and 12); see "Art direction" below. Art is the default look, and
    `--classic` draws the analysis look.
3. **Human seat.** Built for one scientist (HS-1 to HS-6,
   `human_seat_design.md` sections 15 to 19).
   - The person sees exactly the observation a model would see for that seat, fog
     included. They act through the same action set, the available-actions list
     greys out the rest, and their commands are logged with the same fields.
   - The first implementation shipped single-scientist mode
     (`human_seat_design.md` D9). The next human-play target is continuous
     commander play in Thaw, as described in the [current roadmap](../archive/2026-10-viewer-production/thaw.md).
   - The seat is a policy in the per-agent runner, reached through
     `thaw-bridge`'s `/seat/<id>` route with a token. It gets an allowlisted
     view built from the model's own observation and never the spectator
     stream before the episode's end; with seats configured, `/spectate` is
     closed without a token (D1 to D3; sections 17 and 19).
   - Seat mode in the viewer: `--seat URL --token T` natively, `?seat=URL&token=T`
     on the web; `--seat-capture FILE` plays a recorded `seat_io.jsonl`
     (`thaw-viewer/README.md`). The seat view follows its own scientist in the
     art look, shows teammates only where seen, and has a clock strip that
     names no teammate. Every gesture sends the exact tool call a model would
     make, at once, with no confirmation step (owner playtest, 2026-09-25):
     click or right-click to move, action keys act, Shift queues, X cancels;
     the call shows on hover and in a log (H) but never gates
     (`human_seat_design.md` section 20).
   - Disclosure: in the first playables the person is told each teammate's
     kind (D10), except on a config with a corruption schedule, where the
     runner refuses the disclosure because it would name the scripted victim
     (`p4_design.md` section 7.3). About corruption a person is told exactly
     what a model in the seat is told, which is nothing about any phase
     (D15, settled by `p4_design.md` section 7).
   - A command queue of up to three actions per scientist, visible on screen. This is
     the human analogue of the T1 tier and keeps the game playable at 60 Hz.
   - Quickstart: `scripts/play.py` plays one scientist of `fog_r60_1x` in the
     browser beside a scripted `heuristic-comms` teammate on `assigned16`, and
     writes the session record to `target/sessions/` (`tools/seat/play.py`,
     "How to play" in `thaw-viewer/README.md`, `human_seat_design.md` section 19).
     `tools/seat/replay_session.py` checks the record (`running.md`).
   - Open for the owner: a study or a public game first (D11), and hosting and
     byplay's role (D12). The first playable serves either.
4. **Mixed seats.** People and models on one team, over the bridge first and
   Lightyear later.
   - Persistent model teammate names.
   - Messages shown as a team log.
   - Corruption revealed after the episode, with a timeline of when each player
     first acted on it.

## Art direction

- **Look.** Top-down, slightly isometric, cold. The frozen ground is blue-grey and
  white, thawed ground is dark soil and moss, and the biosphere is bioluminescent
  teal and violet that spreads as the front advances. The station is warm amber, the
  one warm color on the map.
- **Readability first.** Every scientist has a distinct silhouette and color. The
  current action shows as an icon above the scientist with a progress ring. Carried
  items are visible. Subsystem bars sit in a fixed HUD, and a critical subsystem
  pulses.
- **The clock is visible.** A tick counter, the thaw front's position, and, for
  model seats, a thinking indicator that shows how many ticks the model's current
  decision has cost. This makes the latency tax visible to spectators.
- **Assets.** Hand-drawn SVG in the repository and free-license packs (CC0 and
  similar) only, recolored to the palette (owner, 2026-09-24). Whether generated
  imagery can or should be included is a later, separate effort that works out
  how to validate it; nothing waits on it (`STATUS.md`). Every asset file must be
  listed in `thaw-viewer/assets/LICENSES.md` with its source and license, and
  nothing without a clear license enters the repository.
- **As built** (`art_design.md`; flags in `thaw-viewer/README.md`):
  - Art is the default look natively and on the web. `--classic`
    (`?classic=1`) draws the analysis look byte for byte, for screenshots that
    must match older ones; `--art` still parses. In the art theme, key A shows
    the analysis layer.
  - Art v2 (sections 11.5 and 12): zones are drawn as places, biome regions
    chosen from their resources that show thaw, depletion, plague, flood and
    fog memory with cues that read without color; the station is a compound of
    seven Kenney CC0 buildings (vendored under `thaw-viewer/art-src/kenney/`,
    licensed per file); weather is tied to the playhead.
  - The camera: the full map is the default view. Z switches to the follow
    camera (the focused scientist, keys 1 to 9, or the team's action); the
    wheel or a pinch zooms and a drag pans. Flags `--camera follow`,
    `--follow K`, `--zoom Z`; on the web `?camera=`, `?follow=`, `?zoom=`.
    Off-screen zones and scientists get edge markers.
  - The owner's view of the default-zoom pass: "not yet meaningfully better
    than before but fine to treat as default; still needs a lot more work."
    Next: scientists and fauna redrawn at higher resolution with more poses
    (`STATUS.md`, "Next").
- **Sound.** Later. Procedural cues for deposits, alarms and the thaw front, as
  byplay did.

## Byplay disposition

- **Keep, optionally:** the OTP episode supervision, matchmaking, lobby and
  leaderboard. Byplay can launch `thaw-sim` and the WebSocket bridge and serve the
  `thaw-viewer` wasm bundle as a static asset.
- **Retire:** the Pixi renderer, the vendored protocol, the Rustler codec, and the
  mock bots.
- **Decide at P5** whether a small Rust launcher replaces byplay entirely. The
  question is whether matchmaking and accounts are needed at all for a research
  study. It is the owner's D12 (`human_seat_design.md` section 8.3 lists the
  hosting options). The local launcher `scripts/play.py` exists (a Python
  launcher, `tools/seat/play.py`).

## Building the spike

See `thaw-viewer/README.md`.

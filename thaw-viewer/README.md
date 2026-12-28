# Thaw viewer

The viewer turns an episode into an explorable map. Follow each scientist,
watch resources and environmental conditions change, read team messages, and
inspect the decisions and events that shaped an outcome. Use it during a live
run, open a recording, or play as one scientist beside an AI teammate.

## Start here

To play on Linux or macOS, start with
[an offline expedition](#play-an-offline-expedition). The Thaw book's
[First supply](https://jeffreykent.dev/docs/thaw/first-supply.html) page walks
through the first shift. For the Python seat launcher, use
[Direct the expedition](../docs/play/continuous_play.md). Creators can start with
[world authoring](../tools/worlds/README.md) and the
[offline material workflow](../tools/viewer/MATERIALS.md).

Source builds need Git LFS for models, music, menu backgrounds and chapter
films. From the repository root, fetch just the viewer files before
building. The desktop downloads already contain them.

```sh
git lfs install --local
git lfs pull --include="thaw-viewer/assets/**,thaw-viewer/src/expedition/scenes/**" --exclude=""
```

From the repository root, run the complete quick start. It builds the sim,
plays an example episode, records it, and prints commands for native and
browser playback:

```sh
scripts/quickstart.py
```

For the research human seat in the browser, see
[the research human seat](#research-human-seat-scriptsplaypy).

Choose an [episode](../episodes/README.md), then [watch a live run](#live-watch-an-episode-as-it-runs),
[open a recording](#record-and-replay-a-spectator-stream), or
[play as one scientist](#seat-mode-one-scientists-view). The sections below
also cover analysis tools, detailed controls, and the browser build.

For a specific task, jump to [compare two views](#comparison-c),
[inspect fog](#fog-view-f), [follow timeline events](#timeline-markers-e),
[review decisions](#decisions-d-and-the-inspector), or
[read team messages](#messages-m).

## Play an offline expedition

On a Mac, install with `brew install --cask jeffreykentjr/thaw/thaw`. Otherwise
download the game for your system from the GitHub release and open **Thaw**
([install notes](../docs/release/desktop.md)). The desktop game includes the simulator,
art, sounds and every mission. Play without a service, model API or account.
On Ubuntu with X11 the game needs `libxkbcommon-x11-0` at runtime. To build
from source, [fetch the art](#start-here) and use the repository's Rust toolchain. On Ubuntu install
`pkg-config libudev-dev libwayland-dev libasound2-dev` first. Run from the
repository root.

```sh
cargo run --release --manifest-path thaw-viewer/Cargo.toml --features expedition -- --expedition
```

### Your first shift

1. Press **1** or use the arrows for **First supply**. Press **B** for shift setup.
   Keep **Crew**, **Calm** and the field guide on. Press Enter to begin.
   Time starts once the field is ready. Press T to toggle the guide in setup.
2. Click Rime Shelf and press G when you arrive. Once you have the ore,
   click Station Nansen to return. Press P to process a heat cell, then D
   to deliver it. Kepler handles power. Heat and filters are yours: O then 3
   orders a whole filter trip and O then 1 a heat trip.
3. Try V for the helmet camera and H for sent commands. F9 toggles sound.
   Press V again to return to the map. To work manually, use M to move,
   G to gather, P to process, D to deposit and B for local actions. The
   choices depend on what your scientist can see and do.
4. The mission panel counts what has arrived. Hold F to speed up a walk. The
   shift ends when all three counts are met. After a win, press Enter to advance the scene or
   Esc to skip it. On the result screen, B opens the report, N returns to
   mission selection and R retries the shift.

### Crew, pace and progression

Press C at mission selection to switch between companions and Commander where
available. In Commander, Tab changes scientist. Give each a standing order
with O and switch to another while the first continues working. Press P at
mission selection to step through Calm, Standard and Hard. Calm runs at 15
ticks a second, or 10 for First supply. Standard and Hard run at 30. The
difficulty also changes supplies, hazards or the work the crew has to do. Hold F to speed up the clock.
A warning, a chance to signal or an important delivery brings you back to
your chosen pace. The guide explains what happened while you hold the key.
Release F and press it again to speed up.

| Mission | Crew | What changes |
| --- | --- | --- |
| First supply | Companions or Commander | Learn the supply trip, then feed all three reserves. |
| Night shift | Companions | Keep Nansen running all night as three reserves fall at different speeds. |
| Changing habitat | Companions | Help Kepler collect crystal before the melt and move supplies past an icefall. |
| Share the living colony | Companions | Fill a filter order from two banks that seed each other only while half of each is left. |
| Field emergency | Companions | Decide at each visit whether to drive a leviathan off or wait it out. |
| One more reading | Companions | Haul heat and power past a stalker that strikes anyone who stands still too long. |
| Open the living basin | Companions | Fund a pump or a culture bench, open the trail it clears, and cover what it left out. |
| The basin breathes | Commander | Fetch filters from ground that surges, and treat whoever has stood in it too long. |
| Reconnect the expedition | Companions | Haul heat from beyond radio range and rally the crew when a leviathan takes Glass Basin. |
| The cut road | Companions | Get perishable samples to the bench between floods or build a station at Moss Hollow. |
| Three signals | Companions | Call two people home by name, or three on Hard. Use C to give the count when the leviathan lands. |
| Conflicting reports | Companions | Use station receipts and firsthand sightings to decide whether to isolate anyone. |
| The far shore | Companions or Commander | Open two crossings, camp or call everyone south, and bring filters home before Nansen runs dry. |
| What we send home | Companions | Collect moon ice before it melts and split cargo between the station and a departing transport. |

Press X on the briefing screen to switch to challenges. Press S to switch cases
where available. Each case has its own record.

* **The broken causeway** closes both direct routes during a flood. Use the
  bridge and the spur to get home. Kepler can handle power in Crew mode.
* **The other channel** has everyone calling in leviathans that are often
  gone by the time you hear. Press J to check who delivered what. A load that
  lowers a gauge is reason to isolate someone. A late call isn't.
* **The long watch** tracks how long you last as the seasons change. Store
  supplies ahead of each lean season to improve your personal best.
* **Blight** wipes out the crystal at Glass Basin. Find a new source at
  Outer Ridge and restore the pace of deliveries.
* **Aftershock** leaves Fourier alone with two loads of obsidian. Fund
  glassmaking and repair a damaged relay before morning.
* **Cold chain** gives the crew different suits for fieldwork and processing.
  Hand samples directly to a coworker or use the cache between thaws.
* **The seed reserve** puts the last filter crop beside a mine. Clean up
  the pollution before frost stops the crop from growing.

See [the mission guide](../book/src/missions.md) for routes and controls.
All missions are available immediately. Each shift starts with its own
crew and inventory. Companions follow scripted priorities using each
scientist's legal actions and local knowledge. A blocked order can require
your attention. Some radio lines are voiced and others appear only as text.

A story win adds a scene to the **Field log**. Press J at mission selection
and use the arrows to revisit scenes. The footage comes from recorded
expeditions. The crew's notes reflect your latest win in each chapter.

After **The far shore**, mark the crossing with 1 or keep both readings
with 2. Press N to play **What we send home**. When the transport leaves,
your chart leads to **The broken causeway** or **The other channel**.
You can revisit the decision in the field log. All challenges stay open.

Press Esc to close a choice or pause. **Save shift and return to menu**
replaces one local save. Press L on the title screen to resume. Keep the
same game version for an unfinished shift. The game rebuilds your shift
by replaying accepted commands, including changes of scientist and orders.
It stores the shift in `shift.json` and your settings, wins and field log in
`expedition.json`. Both live in `$XDG_DATA_HOME/thaw` when set, otherwise
`~/.local/share/thaw` on Linux or `~/Library/Application Support/thaw` on Mac.

### Check a desktop build

Run `thaw-viewer/target/release/thaw-viewer --check-expedition` after building
with the feature above. The display-free check starts every mission and
completes First supply with three companions. For full local mission proofs,
run `cargo test --release --manifest-path thaw-viewer/Cargo.toml --features expedition expedition:: -- --include-ignored`.
These checks exercise commands and outcomes. They do not test display
drivers or how easily a new player learns the controls.

To see how a mission plays for a novice or an expert, run the
[simulated players](../tools/worlds/README.md#tune-a-game-mission).

The [packaging script](../tools/release/package_viewer.py) makes the desktop
downloads and checks the packaged executable away from the source tree. A
`game-X.Y.Z` tag builds and publishes Linux and macOS; see
[the desktop release notes](../docs/release/desktop.md).

## What the viewer shows

- A map of named zones, routes, terrain, changing environmental activity,
  resource nodes, structures, scientists, and fauna. Episode-defined foraging
  species keep their names in observations and use the generic grazer marker
  until they have their own art.
- Each scientist's visible world, current action, inventory, and team messages.
- Outpost integrity, subsystem buffers, energy, events, and the episode timeline.
- Analysis overlays for fog, messages, decisions, and comparison of views.
- Live spectator streams, saved recordings, and seat-filtered human play.

The illustrated art theme is the default. `--classic` uses the simpler analysis
style. Seat mode shows only the selected scientist's observations; it does not
use privileged spectator information.

For rapid native art iteration, `--asset-override DIR` loads replacement
assets from `DIR/mesh/` and `DIR/materials/` at startup. The filenames must
match the bundled assets in `thaw-viewer/assets/`; files not present in the
override directory keep their bundled bytes. For example, copy
`assets/mesh/thaw_cryo_outcrop.glb` to `DIR/mesh/thaw_cryo_outcrop.glb`, edit
that copy in Blender, and relaunch the same viewer binary with
`--asset-override DIR`. The viewer reports each overridden path and rejects
an empty or misspelled override directory. This native preview option does
not affect browser builds or recorded simulation data. Accepted assets still
belong in `assets/` for the release build.

For live iteration, build with the `dev-assets` feature (native only):

```
cargo run --features dev-assets -- --frames tests/art_fixtures/art_fauna.thawrec \
    --at-tick 2000 --follow 0 --zoom 2.3 --paused --live-shot /tmp/live.png
```

Nothing in `assets/` or the WESL shaders is compiled in; the viewer reads
them from `thaw-viewer/` at startup and hot reloads a GLB, texture or shader
(including the terrain `ExtendedMaterial` shader) about half a second after
it is saved, with no rebuild. `--live-shot PATH` rewrites PATH (offscreen)
once the view settles and again after every reload, for agents that cannot
see the window; deleting PATH asks for a fresh one. With `--features
dev-assets,dev-brp` the viewer also serves the Bevy Remote Protocol with
bevy_brp_extras on port 15702 (or `BRP_EXTRAS_PORT`), so bevy_brp_mcp or
`curl` can query and edit live components, for example the sun's
`DirectionalLight`; delete the live shot to see the result. Its own
`brp_extras/screenshot` captures the window, which is black on a locked
screen. Release, wasm and CI builds leave the feature off and embed
every file as before. The switch lives in `src/asset_source.rs`: a new art
file needs one row in its `ART` table (a new shader one `internal_shader`
call), and then works both ways.

`tools/viewer/shotset.py BIN OUTDIR` captures the review set in parallel
(1080p and 900-pixel full, follow and both seat frames, a HUD state gallery
and a 15-second ordinary-speed clip as WebM) and writes a labeled contact
sheet; `--compare` builds before/after sheets. `tools/viewer/judge_stats.py`
prints measured value, saturation, hue balance and SSIM for the judge.

`tools/viewer/scene_review.py BIN OUTDIR [DIR]` captures the fixed 1080p
full-map, follow, known-seat and unseen-seat review frames from one binary;
the optional directory is passed as `--asset-override`. It writes a log and
PNG for each view, then prints their hashes. Check the shown tick and layers
when comparing older captures, which could still receive live window input.

Zone names come from the optional `name` on each `[[map.zones]]` entry of
the episode config, carried in the spectator header; zones without one are
shown as "Zone N" (the outpost zone as "Outpost"). Only the fixture names
its zones: the certified configs stay byte-identical.

It is a separate Cargo workspace using Bevy 0.20. The root workspace
excludes it, so `cargo build` and `cargo test --workspace` at the
repo root do not build it. It depends on `../thaw-protocol` for the spectator
stream types.

Three sources feed one append-only model (`src/replay.rs`):

| source | native | web |
|---|---|---|
| `replay.json` | `--replay PATH`, or the bundled sample | the bundled sample |
| spectator recording (`.thawrec`) | `--frames PATH` | no |
| live stream over WebSocket | `--live ws://HOST:PORT` | `?live=ws://HOST:PORT` |

A fourth source, one scientist's seat (`--seat`, `?seat=`), builds the model
from seat messages instead; see "Seat mode" below.

## Sound

Interactive desktop expeditions start with sound on. Replay, live spectator
and capture modes start muted. Set `THAW_AUDIO=0` or `THAW_AUDIO=1` to choose
the native startup setting. The `--mute` flag takes precedence over either.
F9 toggles sound during play. Select radio with F5, world effects with F6,
ambience with F7 or music with F8. F10 and F11 lower or raise the selected
volume by ten percentage points. In the browser, click **Enable sound**
and open **Mix** for the sliders.

Action results and visible changes in the world drive the effects. A live
seat hears its own action results and delivered radio messages. The mixer
uses licensed samples and recorded synthetic voices. See the
[asset credits](assets/LICENSES.md) for sources and terms.

## Live: watch an episode as it runs

The sim publishes the spectator stream on its own PUB socket when started
with `--zmq-spectate ENDPOINT` (and `--spectate-every N` for a frame every N
ticks). `thaw-bridge` relays it to WebSocket clients. The demo script does
the whole chain with the scripted heuristic:

```
tools/viewer/live_demo.py              # realtime at 60 Hz, about a minute
MODE=sync tools/viewer/live_demo.py    # as fast as the heuristic steps
VIEWER=1 tools/viewer/live_demo.py     # also open the native viewer
```

It prints the viewer commands:

```
cd thaw-viewer && cargo run --release -- --live ws://127.0.0.1:9111
cd thaw-viewer && trunk serve   # then http://127.0.0.1:8080/?live=ws://127.0.0.1:9111
```

A viewer can join at any time: the bridge sends the latest header, frame and
end message first, and the sim republishes the header every 2 s. The header
carries a per-process `run_id`, so a rerun of the same config and seed starts
a new timeline. A frame at the last tick replaces it (the bridge resends its
latest frame on reconnect), and a frame from an earlier tick, which follows a
snapshot restore, cuts the timeline back to that tick. Both clients
reconnect when the bridge goes away or is not up yet, after 0.5 s, then
doubling to at most 10 s between attempts; the HUD (or the waiting card)
shows CONNECTED, CONNECTING or RECONNECTING IN N S. While live, the view
follows the newest frame (L toggles following, End jumps back to it) and
the timeline spans the episode's `max_ticks`.

The bridge keeps its memory and threads bounded: its ZMQ subscriber buffers
at most 1000 messages, each client has a queue of `--client-queue` messages
(256) from which a slow client loses its oldest frames (never the header or
the end), a client gets `--client-timeout` seconds (5) to finish the
handshake and to take each write before it is dropped, and at most
`--max-clients` connections (64) are served; the next one gets an HTTP 503
and a log line.

`CONTROLLER=chatty` runs `tools/viewer/chatty_heuristic.py` instead of the
heuristic: the same scripted policy, plus a PositionReport broadcast
("heading to Ember Flats") whenever a scientist sets off for a new zone, so
the stream has team messages to show. It is a viewer demo, not a baseline.

To drive the chain by hand, pass sim flags through the Python harness with
`THAW_SIM_EXTRA_ARGS`:

```
cargo build --release -p thaw-sim -p thaw-bridge
target/release/thaw-bridge --spectate tcp://127.0.0.1:9110 --listen 127.0.0.1:9111 &
THAW_SIM_BINARY=$PWD/target/release/thaw-sim \
THAW_SIM_EXTRA_ARGS="--zmq-spectate tcp://127.0.0.1:9110 --spectate-name latstress_1x" \
.venv/bin/python tools/baselines/heuristic_agent.py --config latstress_1x --seed 42
```

`--spectate-name` sets the episode name in the header; the harness runs the
sim on a generated temp config whose file name means nothing.

A fixed endpoint binds once per machine: when a runner starts several sims in
parallel with the same `THAW_SIM_EXTRA_ARGS`, the second sim fails to bind and
exits. Write `{spectate_port}` in place of the port (or `--zmq-spectate
auto`) and each sim binds a port the OS assigns: the harness
(`openreward/sim_manager.py`) passes `*` for the placeholder and reads the
bound endpoint back from the sim's `--endpoints-file`. For a sim binary too
old for that flag it substitutes a free port it picked instead:

```
THAW_SIM_EXTRA_ARGS="--zmq-spectate tcp://127.0.0.1:{spectate_port} --spectate-name latstress_1x"
```

Each sim then prints `thaw-sim spectate endpoint: tcp://127.0.0.1:PORT` on
stderr as it starts (and `SimManager.spectate_endpoint` holds it), which is
where a recorder or bridge for that sim connects. A fixed endpoint is printed
the same way.

## Record and replay a spectator stream

```
.venv/bin/python tools/viewer/record_spectator.py tcp://127.0.0.1:9110 -o /tmp/run.thawrec &
# ... run an episode with --zmq-spectate tcp://127.0.0.1:9110 ...
cd thaw-viewer && cargo run --release -- --frames /tmp/run.thawrec
```

Start the recorder before the first tick: a subscriber sees only what is
published after it connects. A recording is `[len u32 LE][msgpack
SpectatorMessage]` records and holds the true state every frame: buffers,
action progress, node quantities, zone terrain, events and the outcome. At
one frame per tick a 3500-tick episode is about 12 MB.

## Record a matrix cell with its sidecar

`tools/viewer/record_cell.py` runs one cell and seed of
`tools/experiments/run_level_matrix.py` exactly as the runner would, records
its spectator stream, and builds the sidecar: the controller's decisions,
messages with receipts, rendered inboxes, wakes, the memory an LLM was
shown, and the fog readouts' per-item lists (`tools/viewer/build_sidecar.py`,
format in `docs/reboot/ui_design.md` section 3.2). Options it does not know
go to the runner's parser. Only the fake and local LLM providers run here.
A controller that writes neither a trace nor an action log (the scripted
cells outside the fog family, such as `heuristic_L0_k16`) gets its
recording and no sidecar, with the reason on stderr and in the report.

```
.venv/bin/python tools/viewer/record_cell.py --cell heuristic_mem_FOGR60_k16 --seed 1 \
    --out-dir /tmp/rec --plan-only          # print the command
.venv/bin/python tools/viewer/record_cell.py --cell heuristic_comms_FOGR60_k16 --seed 1 \
    --out-dir /tmp/rec --family fog --scripted-k-grid 16
cd thaw-viewer && cargo run --release -- \
    --frames /tmp/rec/heuristic_comms_FOGR60_k16/recordings/heuristic_comms_FOGR60_k16_s1_a1.thawrec
```

The viewer loads `X.sidecar.jsonl` next to `X.thawrec` when it is there, and
skips it with a warning when its `run_id`, seed or config differ from the
recording's; `--sidecar PATH` names one and exits on a mismatch. Native only.
The timeline markers draw its messages, wakes, decision stalls and
readouts; the decision lanes, thinking rings and inspector draw its
decisions, and the message layer its sends, receipts, inbox, uptake and
bandwidth (below).

To make a `replay.json` (for the web build, which has no file access):

```
.venv/bin/python tools/viewer/export_replay.py --frames /tmp/run.thawrec \
    --stride 2 --controller heuristic -o thaw-viewer/assets/sample_replay.json
```

The export keeps fauna, structures, route state (floods), biosphere
activity, team messages and zone names; routes, zones and messages are
written only on frames where they change, and the viewer carries them
forward. The bundled sample was made this way from the synchronous heuristic run
(latstress_1x, seed 42, `--synchronous --no-realtime --action-interval-ticks
1`); it is about 1.1 MB at stride 2.

## Replays from a metrics log (older runs)

Runs recorded without the spectator stream can still be exported from the
episode TOML and the sim's metrics log, with buffers from a controller log or
trace:

```
.venv/bin/python tools/viewer/export_replay.py episodes/latstress_1x.toml /tmp/run.bin \
    --dispatch-log /tmp/run.log --stride 2 -o /tmp/replay.json
```

These replays lack action progress, node quantities, zone terrain and events,
log deposits as moves, and hold buffers between dispatch lines.

## Run natively

```
cd thaw-viewer
cargo run --release                                    # bundled sample replay
cargo run --release -- --replay /tmp/replay.json
cargo run --release -- --at-tick 1800 --screenshot shot.png      # capture and exit
cargo run --release -- --at-tick 1800 --screenshot shot1080.png --screenshot-size 1920x1080
cargo run --release -- --at-tick 1800 --screenshot big.png --screenshot-size 1920x1080 --screenshot-scale 1.5  # larger interface, same pixels
cargo run --release -- --classic                       # the analysis look (no art)
cargo run --release -- --live ws://127.0.0.1:9111 --screenshot live.png --wait-frames 240
```

With `--screenshot`, the capture happens at least `--wait-frames` frames
after the views are built (for a live stream, after the first header and
frame), and not before every world asset and material texture has loaded
and every render pipeline has compiled, so `--wait-frames 1` gives a
complete frame. `--clip OUT.rgba [--clip-seconds 15] [--clip-fps 30]
[--clip-speed TICKS]` instead plays from `--at-tick` on a fixed clock (by
default at the recording's own tick rate) and writes every frame as raw
RGBA to OUT, which may be a FIFO read by ffmpeg.
The capture renders offscreen at the window's logical size (1440x860), so it
works where a window capture comes out black, for example on a locked
screen.

Controls: space play/pause, left/right scrub (tap steps 10 ticks, hold
scrubs), up/down or +/- speed, home/end jump, L follow the live head, Z
the follow camera, the wheel (or a pinch) to zoom and a drag to pan (see
"Camera" below). The
timeline bar is clickable and draggable; its background is the
base-integrity curve, which grows as live frames arrive, and B switches it
to the lowest buffer fraction over the three lanes. N, shift+N, `[` and
`]` work the timeline markers (below).

Focus and layers (`docs/reboot/ui_design.md` section 2.0): keys 1 to 9
focus scientist 0 to 8, 0 or Escape return to the team view, and clicking a
scientist's name in the panel does the same. F, M, D, E and C toggle the
fog, message, decision, marker and comparison layers, and V cycles the
memory display of the focused fog view. Every layer is off by default. The
legend strip names the focus and the layers that are on, with the
recording's frame stride when a derived layer is on. `--layers
fog,messages` and `--focus K` (or `?layers=` and `?focus=` on the web) set
them at start, for screenshots. The fog, message, decision, marker and
comparison layers are drawn (below).

Scientist labels stack by screen proximity: in id order each label starts
one row above its marker and rises just past any label or bubble it would
overlap, so markers a few pixels apart on a route keep readable labels.

## Camera: full map, follow and zoom

The full map is the default and draws as the viewer always did
(`src/camera.rs`). Z switches to the follow camera and back:

- with a scientist focused (keys 1 to 9) the camera follows it at twice
  the full map's zoom (`--zoom Z`; the wheel changes it while following);
- with the team focused (0 or Escape) it follows the action: the
  scientists, the zones they are moving to, zones with events in the last
  300 ticks, and fauna that hunt or hold a zone, framed at 1x to 2.5x.

The wheel, a trackpad pinch or a two-finger touch pinch zooms about the
cursor and a drag (one finger on a touch screen) pans; either one leaves
the follow mode for a free camera, and Z returns to the full map.
Transitions ease; `--screenshot` snaps to the target, so a shot is the
same on every run. Zones and scientists out of view get arrows with their
names at the edge of the map area, and a zone's arrow names a threat in it
("Vent Ridge ! leviathan"). While zoomed, the HUD panel and timeline are
opaque. In the art theme the world grows with the zoom (up to 3x): zones
with their props, scientists and fauna scale with the camera, and labels
and overlays keep their size; the art atlas is packed at 2x so the figures
stay sharp.

```
cargo run --release -- --frames REC.thawrec --camera follow           # follow the action
cargo run --release -- --frames REC.thawrec --follow 0 --zoom 2.5     # follow S0 at 2.5x
```

On the web: `?camera=follow`, `?follow=0` and `?zoom=2.5`.

## Comparison (C)

Two runs of one map side by side in time (`src/compare.rs`,
`docs/reboot/ui_design.md` section 2.5). Native only.

```
cargo run --release -- --frames A.thawrec --compare B.thawrec \
    --compare-curve coverage --layers fog --at-tick 1800 --screenshot cmp.png
```

`--compare` loads B into its own model and turns the layer on; a recording
of another map (zone centers, routes, nodes) is refused with a message and
exit code 2. With the layer on:

- B's scientists are hollow rings in the same colors, labeled "S0 B" to
  the left of the rings, with dashed trails.
- A strip over the timeline overlays one curve over the whole episode, A
  filled and B as a line, with the playhead and both values at it: team
  coverage (zones any scientist has seen, derived as the fog layer does),
  units gathered so far of ore, cryo and flora (every drop in a node's
  quantity between frames, by the node's type), and the thermal, power
  and biofilter buffers as fractions. Shift+C picks the next curve;
  `--compare-curve` (coverage, ore, cryo, flora, thermal, power,
  biofilter) picks the first.
- With the fog layer on, each zone B's team has seen gets an outline
  ring; A's coverage is the fog layer's own dimming of unseen zones.

The strip names each run by its recording's file name. No divergence tick
is drawn: runs with different controllers diverge almost at once.

## Fog view (F)

What each scientist could see, derived in the viewer from the true frames
and the header (`src/derived.rs`), evaluated only at recorded frame ticks.
The rule is a copy of the sim's observation filter: a zone is in view when
its center is within the perception range, a node when its own position
is, a route when either end zone's center is, a teammate or a fauna when it
is, a stalker only within 30 percent of the range unless attacking or
retreating; the range is 0.75 of itself while outpost power is down, and
the edge is inclusive.

- Team view: each scientist's view disc in its color, zones and nodes no
  one has seen yet dimmed, and a coverage line under the legend
  ("coverage team 5/7, S0 5/7, S1 5/7 (derived, frames every tick)").
- A focused scientist (1 to 9): only its disc, and each zone and node in
  view (as without fog), remembered (outline only; the quantity bar shows
  the remembered value hollow over a thin bar of the true value) or never
  seen (faint, no quantity). V switches the remembered bars to the true
  value or to the gap between the two. A teammate out of view gets a
  hollow marker where the scientist last saw it, with the age of that
  sighting, and its true marker (with its label, bubble and trail) dims
  to 35 percent until it is back in view; fauna out of view are hidden.

The memory is the one `heuristic_mem` keeps (`SightingMemory` in
`tools/baselines/fog_memory.py`): one entry per zone and resource type,
overwritten with the quantity seen whenever the node is in view, predicted
as `min(quantity_max, quantity + regen_rate * (t - t_seen))`. The viewer
reads the true quantity where the controller read a noisy estimate. The
disc and dimming strengths are how the result looks: the renderer blends in
linear light, so an alpha a shows at about a^(1/2.2).

Parity with the sim is checked, not assumed. The thaw-sim test
`fog_visibility_fixture_is_current` runs a scripted path on `fog_r60_1x`
(range edges, a node off its zone center, routes, power down, stalkers at
25 and 35 percent of the range in every behavior state) through
`publish_spectator_frame` and `export_observations` and writes
`tests/fixtures/fog_visibility.json` under `THAW_UPDATE_FIXTURES=1`;
otherwise it fails when the checked-in file is stale.
`tools/viewer/fog_parity_memory.py` feeds its observations to
`SightingMemory` and writes `tests/fixtures/fog_memory.json` (its pytest
fails when stale). The viewer's `fog_parity` tests then require the visible
sets to equal the observations on every tick, and the derived memory to
have the same keys and seen ticks, with quantities within the noise bound.
After a change to the sim's filter:

```
THAW_UPDATE_FIXTURES=1 cargo test -p thaw-sim fog_visibility_fixture
.venv/bin/python tools/viewer/fog_parity_memory.py
cd thaw-viewer && cargo test fog_parity
```

## Timeline markers (E)

Where in a long episode things happened (`src/markers.rs`,
`docs/reboot/ui_design.md` section 2.4). Six categories:

| category | markers | source |
|---|---|---|
| world | subsystem failures, disasters (floods, surges, plagues, booms), zone terrain changes, power down and up | frame events; power from the base |
| fauna | spawns, repel attempts, fauna that left the map (departed, repelled or drowned) | frame events and flips |
| scientists | exhaustion starts, corruption phase changes, the outcome | frame flips; the end message |
| messages | every send with its status | sidecar `message` rows; without them the frames' delivered messages |
| decisions | wakes by message; stalls, a gap between decisions over eight times the scientist's median | sidecar |
| readouts | dry arrivals, sighting-to-gather waits, duplicate trips, with their spans | sidecar `readout` rows |

Up to four rows of 2 px ticks sit on the scrub track, one per shown
category in a muted shade of its own, in the order above. Markers in one
pixel column merge; hovering one names it and says how many share the
column, and clicking it jumps there. A marker with a span (a readout, a
stall) also draws the span as a faint bar. The line above the timeline
lists each category with its count, the picked one in capitals, hidden
ones faint, and under it the marker the playhead sits on after a jump
("tick 3132  readouts 3 of 7: node 0 at Zone 1 ... [3132 to 6850]").

Keys: E shows and hides the layer. N picks the next category that has
markers and shows its row (a fifth row hides the least recently shown
one), shift+N hides or shows the picked category, and `[` and `]` jump to
the previous and next marker in it; any of the three turns the layer on.
A jump to a marker with a span focuses the scientist it is about, or the
team when it is about several. By default the rows are the first four of
readouts, world, messages, decisions, fauna and scientists that have
markers. `--markers readouts,world` picks the rows (the first one is
picked for the jump keys) and `--jump N` jumps N markers from
`--at-tick` (negative: back), for screenshots:

```
cargo run --release -- --frames REC.thawrec --layers fog \
    --markers readouts,world,messages,decisions --at-tick 3000 --jump 1 \
    --screenshot jump.png
```

The frame categories are derived as frames are pushed (`FrameMarkers`, a
derived table), so a live stream extends them; the index merges them with
the sidecar's rows when the model changes. While the layer is on, the map
leaves room above the timeline for the two marker lines.

## Decisions (D) and the inspector

What each controller decided and when (`src/overlay_decisions.rs`,
`src/inspector.rs`, `docs/reboot/ui_design.md` section 2.3). Controller
data only: they need a sidecar.

- Decision lanes: with the layer on, one lane per scientist under the scrub
  track, a tick per decision (the sidecar's `decision` rows, placed at the
  tick the command landed) in the scientist's color. A pixel column with a
  command in it is drawn full height; one with only waits (advance_ticks,
  wait_for, observe) short and faint. A gap between commands over twice
  the scientist's median command gap gets a thin warning-colored line
  along the lane's top. Hovering a tick names the call, its gap and its
  charged latency; a click jumps there and focuses the scientist.
- Thinking ring: while a model decision is pending, from the observation
  it answered to the tick its command landed (the charged latency), a
  ring around the scientist fills clockwise from twelve o'clock, with
  "thinking 12/32 t" beside it. A scripted run charges no latency; there
  the ring spans the command gap from one dispatch to the next and reads
  "gate". The ring is drawn with segment quads, like the fog layer's view
  rings. Labels of scientists on one spot stack.
- Inspector: while a scientist is focused, the lower part of the panel is
  its inspector. The decisions section shows a pending decision, then the
  decision at the playhead: the tool call with its arguments, observed and
  landed ticks, charged latency, gap, wall time, tokens, the result, the
  receipts of the messages it sent, a scripted dispatch's note, and the
  reasoning summary and reasoning, each cut at 400 characters (the
  sidecar's text, never paraphrased; absent fields are left out; reasoning
  is shown nowhere else). Under it the recent decisions, runs of one
  repeated call folded into one row. Rows with a tick jump there when
  clicked. Other packages add sections with
  `inspector::register_section`.

The sidecar builder reads the trace's `tick_before` as the tick the command
landed on (the runner advances the clock by the charged latency before it
sends the command) and the observation as `decided_tick`, else
`tick_before` minus the charge (`assigned_charge_ticks` on the
matched-cadence clock, `latency_advanced_ticks` on the latency replay).

```
cargo run --release -- --frames FAKE.thawrec --layers decisions --focus 0 \
    --at-tick 240 --screenshot decisions.png
```

## Messages (M)

Who talked to whom, at what cost, and what happened to each message
(`src/overlay_messages.rs`). Sends
and receipts come from the spectator frames when they carry them. Current
recordings list each send since the previous frame, including the sim's own
receipt, payload and `seq`, plus messages
corruption injected (flagged `injected`), and each scientist's
`bandwidth_remaining`. That works live and without a sidecar. For an
older recording the sends come from the sidecar's `message` rows, and
without those only each scientist's newest delivered message shows; the
line under the legend names the source. Read ticks and uptake always come
from the sidecar.

- A send: a ring in the sender's color expands to its comm range over
  half a second of screen time at the current speed, then fades; above 480
  ticks a second it is skipped. The range is the sim's
  `effective_comm_range`, derived per sender and frame: base range times
  one minus 0.8 times the biosphere activity of the sender's zone, times
  0.5 with outpost power down, times 1.5 with an operational relay in the
  zone (a relay counts for the zone its position is nearest), floored at
  the shortest route.
- Delivered: a solid line to each recipient with a chip at its middle
  ("sighting z2 ore, 2": kind, zone, resource, cost; ": reached none" for
  a broadcast no teammate was in range of). A teammate it was meant for
  but did not reach: a dashed warning line ending in a cross. Rejected
  before charging (`no_bandwidth`, `too_long`, `invalid_target`): a cross
  under the sender with the status word. Marks stay 240 ticks.
- At most three texts on the map, thinking labels included; the oldest
  chips fold into "+N" at their sender, and texts that would overprint
  stack.
- A scientist focused: marks not about it dim, a badge counts its unread
  messages (delivered, not yet rendered by its controller), and a message
  it took up (`uptake` rows) gets a dotted line from its chip to the zone
  its next move went to. The inspector's messages section, shown while the
  layer is on, lists its budget, unread count, recent sends with their
  receipts, and recent messages received with "read t=..." and "taken up:
  move t=..." (a click jumps to the move).
- Injected messages draw the same marks; their chips and inspector rows
  start with "injected".
- Bandwidth: from the frames' `bandwidth_remaining` when they carry it,
  else from a sidecar's `bandwidth` rows (the metrics log's
  `bandwidth_used`, the sim's own count), each scientist's panel
  block has a bar and "7 / 10" under its energy; for 60 ticks after a
  rejected send the bar takes the warning color and the text says
  "rejected". The budget is never rebuilt from receipts.
- With the layer on, the panel log lists the sends with their status.

```
cargo run --release -- --frames REC.thawrec --layers messages --focus 1 \
    --at-tick 300 --screenshot messages.png
```

No controller sends what the sim would refuse (`openreward/server.py`
checks target, length and budget first), so recorded runs have no
`no_bandwidth`, `too_long` or `out_of_range` receipts.
`tools/viewer/receipt_demo.py` drives a short `fog_r60_1x` episode through
the raw action socket to get each of them, and records it with its sidecar:

```
THAW_SIM_BINARY=target/release/thaw-sim \
    .venv/bin/python tools/viewer/receipt_demo.py --out-dir /tmp/receipts
cd thaw-viewer && cargo run --release -- --frames /tmp/receipts/receipts.thawrec \
    --layers messages --at-tick 409
```

## Research human seat (scripts/play.py)

One command, from the repository root, starts a session of the human seat's
first playable: you play scientist 0 of `fog_r60_1x` (fog, messaging on)
beside a scripted `heuristic-comms` teammate, on the `assigned16` clock, where
every command costs 16 ticks and your thinking time costs nothing.

```
scripts/play.py                         # web viewer, opened in the browser
scripts/play.py --viewer native         # the native viewer instead
scripts/play.py --arm paused            # the clock stops for every decision
scripts/play.py --teammate heuristic-mem --seed 2
scripts/play.py --help                  # every option
```

It builds what is missing (the sim and the bridge with cargo, the web bundle
with `trunk build --release`; `--no-build` skips that), then starts the
runner, the sim, `thaw-bridge` with fresh tokens and the recorder, all on
loopback ports the OS assigns, and opens
`http://127.0.0.1:PORT/?seat=ws://127.0.0.1:PORT/seat/0&token=...`. The page
is yours alone: the token in its URL is the seat's, and the spectator stream
stays closed to it until the episode ends.

- The world waits for you: nothing moves until you answer your first turn,
  and on `assigned16` the world stands still while you think.
- After each command the seat waits for it to finish by itself ("wait until
  done", on by default); a wait that ends always hands you the turn.
- Reloading the page, or opening the link in a new tab, takes the seat over
  and the game goes on; the old tab stops. Closing the page pauses the paced
  world until you come back. A turn left open gets a reminder at 60 seconds,
  is answered with a wait after 10 minutes, and 30 minutes without input
  ends the session as abandoned.
- Your teammate is named in the panel with its kind (scripted or model).
  Messages reach you in the team log at the turn a model in your seat would
  read them.
- Ctrl-C in the terminal ends the session at any time. At the end the
  terminal prints a summary and the reveal: a link that opens the spectator
  view with your seat's token (the bridge opens it only after your end), and
  the native command that replays the whole episode from the recording. The
  bridge and the page stay up until you press Enter (`--linger-s`).

The controls are in "Playing the seat" below. In short, every command acts
at once, as in a real-time strategy game, and nothing asks you to confirm:

- Click a zone (or a route leaving yours) to move there; a right click does
  the same.
- Click your scientist for what can be done where it stands; a right click
  on it gathers.
- G, P, D and R gather, process, deposit and repel; W waits until done
  (1 to 9 picks when there is more than one node or slot).
- T and a number, then Enter, waits that many ticks; C opens the message
  composer, where Enter sends and Esc closes.
- Shift with any command adds it to the queue; a command without Shift
  replaces the queue. X cancels the newest queued command, Shift+X clears
  them, and a right click on a queued move's marker cancels that one.
- The call you just sent shows over the action bar for a few seconds, and
  H opens the log of every call sent. A sent command cannot be taken back.

`&watch=1` on the URL opens the seat read-only.

Each session leaves a record in `target/sessions/<session>/`: the config
and seed, the command lines, the versions (git sha, protocol versions,
binary hashes), the runner's trace and `seat_io.jsonl`, RESULT_JSON, the
sim's metrics log, the `.thawrec`, the replay check's report and
`summary.md` (outcome, survival, commands, wall time). The replay check
re-runs every landed command in a fresh sim and must match the session's
end state; a session that fails it is an instrument fault. A session ended
with Ctrl-C has no RESULT_JSON, so its record says so and skips the check.

Model teammates (`--teammate model`) run the model loop on the fake
provider, at no cost. A paid model teammate is not available from the
launcher.

`--headless` puts the seat bot in place of a person, through the bridge as a
browser would (`tools/seat/test_play.py` runs it in CI):

```
.venv/bin/python tools/seat/play.py --headless --max-steps 40 --pace 0
```

## Seat mode: one scientist's view

Seat mode shows only the observations sent to one scientist. It does not read
the spectator stream, research sidecar, or information derived from the full
world state.

```
cargo run --release -- --seat ws://127.0.0.1:9111/seat/0 --token TOKEN
cargo run --release -- --seat ws://127.0.0.1:9111/seat/0 --token TOKEN --watch
cargo run --release -- --seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-tick 1500
cargo run --release -- --seat-capture SESSION.seat_io.jsonl --at-seq 3244 --camera full
cargo run --release -- --seat-capture tests/seat_fixtures/session_fog_r60.jsonl --at-seq 3244 \
    --seat-play --seat-keys "m 3"
```

On the web: `?seat=ws://127.0.0.1:9111/seat/0&token=TOKEN` (add
`&watch=1` to watch without sending). To inspect a recorded session, use
`--seat-capture` with a runner's `seat_io.jsonl` or one server message per
line. It is cut at `--at-tick` (every message up to the first about a later tick) or
after the message `--at-seq`, and the view holds still on the newest view
kept. Seat mode takes none of the replay sources, the sidecar, the
comparison or the layers.

What it draws, from the seat's messages only:

- The map from `hello`'s `SeatEpisode`: zones, routes, the outpost. The
  node table starts empty and grows as views show nodes or the memory
  (`known_nodes`) names them; every node sits at its zone's center, and the
  map's views are rebuilt when the table grows.
- The seat's scientist from its zone, or from its route, progress and
  heading (the sim's own interpolation), in the art theme with the follow
  camera on it (Z for the full map, the wheel and a drag as in replays).
- Fog states from the seat data: in view (this view's `world`), remembered
  (`known_nodes` out of view: greyed and hatched, props at the remembered
  quantity) and never seen (`unseen_zones`: no biome, props or dressing).
- Teammates only by zone. In view in a zone: its marker at the zone's
  center, never drawn between zones. In view on a route: a badge under the
  seat's scientist ("Survey-1 in view, on a route"), since the seat is told
  no point. Out of view: a hollow ring at the zone it was last seen in,
  with the age, or "last seen on a route" in the panel.
- Fauna in view at their zone's center.
- The panel: the station's integrity and buffers, the seat's place, energy,
  bandwidth and cargo, each teammate's line, the open turn and the tools it
  offers, the seat's last call with its charge and landing tick, and the
  team log. The log is built from the tool results (`result.content`, the
  text a model in the seat reads): each `inbox` entry and each `sent`
  receipt, at the turn a model would read it.
- The clock strip in the timeline's place: YOUR TURN, RUNNING, WAITING ON
  THE TEAM, PAUSED: DISCONNECTED or EPISODE OVER, the tick, the open turn
  and, while the world runs, what the seat's own scientist is doing. It
  never names which teammate is thinking.
- After `end`, a card over the map with the outcome, survival and the
  score summary.

The connection sends `resume` with the last seq on every open and a `ping`
every 5 seconds. A close with code 4001 means the seat was opened
elsewhere, and the viewer does not reconnect from it.

### Playing the seat (HS-4b, direct input)

Every gesture becomes exactly the tool call a model in the seat would make,
and it is sent at once: there is no confirmation step (playtest
feedback, `docs/reboot/human_seat_design.md` section 20). Only text entry
ends with Enter: the composer, the ticks of an explicit wait and a zone id
typed in move mode. Entries are enabled from the open turn's tools and the
newest view's `available_actions` (never the view at the playhead); a
refused gesture says why in the panel over the action bar.

The exact call stays visible without being a gate: hovering over a zone or
a route shows the call a click would send, with the way and the ETA; after
a send the panel shows `SENT  move_to {"target_zone":4}` (or `QUEUED`, or
`NEXT`) for four seconds; the side panel keeps the seat's last call with
its landing tick; and H opens the call log, every call sent this session
with how it went, its source and the tick.

| input | gesture | tool call |
|---|---|---|
| click or right click a zone or its edge marker | move there | `move_to {"target_zone": Z}` |
| click or right click a route leaving your zone | move along it | `move_to {"target_route": R}` |
| click your scientist or the zone it stands in | the actions there, as a list (1 to 9 or a click sends one) | the entry's call |
| right click your scientist or its zone | gather (a list when there are several nodes) | `gather {"resource_node": N}` |
| M, then a click, or a zone id and Enter | move mode: rings on the zones, the way along the routes | `move_to {"target_zone": Z}` |
| G (1 to 9 for a node) | gather | `gather {"resource_node": N}` |
| P (1 to 9 for a slot) | process | `process {"input_slot": S, "station": T}` |
| D (1 to 9 for a slot) | deposit | `deposit {"target": T, "slot": S}` |
| R | repel the leviathan here | `repel {"zone": Z}` |
| W | wait until done | `wait_for {"max_ticks": 1000}` |
| E (arms with wake on message) | wait for a message | `wait_for {"max_ticks": 1000}` |
| T, digits, Enter | wait a number of ticks | `advance_ticks {"ticks": N}` |
| C, then Enter (Esc closes) | the message composer | `send_message {...}` |
| Shift with any command | add it to the queue | a `queue` message |
| X | cancel the newest queued command | a `queue` message without it |
| Shift+X | clear the queue | a `queue` message with none |
| right click a queued move's marker or row | cancel that command | a `queue` message without it |
| H | the call log, open or closed | none |
| A | automatic wait after a command on or off | a `settings` message |
| I (play mode arms) | interrupt a wait | an `interrupt` message |
| Esc | close what is open | none |

The composer offers the kinds the seat's `send_message` schema offers
(sighting, claim and note; threat and rally in the fauna arms). Tab or the
up and down arrows move between fields, left and right cycle a choice, and
typing fills the number and note fields. A sighting starts on the newest
remembered node, a claim on the zone the scientist was sent to with the ETA
along the public route lengths at the speed the rules state, a threat or a
rally on a leviathan in view. The card shows the cost (the kind's, plus the
note's 1 per started 16 bytes past 16; a note on a sighting or claim is a
second message), the units left, who is in comm range, the exact call, and
any reason the runner would refuse it. On the web the note is a DOM text
field over the card (typing, pasting and input methods work); natively
the keys type into the card.

The queue follows decision D6: up to the arm's size (none on the replay
clock), commands only, released by the runner at the first turn with
nothing in flight. Shift adds to it and a command without Shift replaces
it, as in RTS games:

- On your turn, a plain command clears the queue and is sent; a wait keeps
  the queue, since waiting is how it gets to run. Shift with nothing queued
  and nothing in flight sends the command at once (the head of a new
  queue); otherwise it joins the queue and the turn stays open.
- While the world runs, a plain command becomes the next one: it replaces
  the queue (refused on the replay clock, where it would skip the latency
  charge). Shift adds to an empty queue.

The runner replaces its queue with each `queue` message and does not say
when it releases one, so the viewer drops the front when a result with
source `queue` for that same call arrives, and at each new turn sends its
copy again if the runner reports a different length. It grows a non-empty
queue, or cancels anything but its front, only on the seat's turn, when
the runner is waiting and every earlier result has arrived; otherwise a
resend could run a released command twice. Replacing and clearing are
always allowed.

Reconnects: every command is kept until its result arrives. When the
connection opens again the viewer sends `resume` and then each command
still waiting; the runner takes one command per turn id, so a command lost
with the connection answers its turn and one that did arrive is refused as
stale. The queue is sent again at the next open turn and the auto-wait
setting at once.

The team log shows what each of the seat's own sends said (matched from
the call by kind and tick), not only its receipt.

`--watch` (`?watch=1`) keeps the read-only view: no controls and nothing
sent. A capture watches unless `--seat-play` turns the controls on (it
still sends nothing); `--seat-keys "STEPS"` plays one step a frame: key
letters, `enter`, `esc`, `tab`, `left`, `right`, `bksp`, digits,
`zone=N`, `route=N` (a click), `rclick=N` (a right click on zone N),
`here` (a click on the scientist), `hover=N`, `text=WORDS` (underscores
for spaces), `tick=N` (hold the rest until tick N),
`calls=N` (list the radio calls to zone N on the message key), and `shift+` before any of them. `tools/viewer/seat_input_shots.py BIN OUTDIR`
takes `docs/reboot/art_shots/seat_input_*` that way.

The end-to-end test `tools/viewer/test_seat_input_e2e.py` runs the
per-agent runner with a human seat, reaches it through the bridge's seat
route when the built bridge has one or else `tools/viewer/seat_ws_relay.py`
(a standard-library WebSocket relay to the runner's seat socket), and runs
the viewer's `seat::e2e::seat_input_e2e` test, which plays scripted
gestures through the input layer; the runner's trace must record each as
the seat's row with the viewer's source.

`tools/viewer/seat_shots.py BIN OUTDIR` takes the seat screenshots
(`docs/reboot/art_shots/seat_*`) from the committed session fixture;
`tools/viewer/seat_session_fixture.py` says how that fixture was made (a
free fake-provider run with the in-process seat bot) and thins a new one.

## Build for the web (WebGL2)

```
rustup target add wasm32-unknown-unknown
cargo install trunk --locked
cd thaw-viewer
trunk serve            # http://127.0.0.1:8080
trunk build --release  # static bundle in dist/
```

The replay, icons, fonts and shaders are compiled into the binary. The
meshes and textures are not: `index.html` has Trunk copy `assets/` next to
the bundle, and at startup the page fetches every file in the `ART` table of
`src/asset_source.rs` in parallel over HTTP, with the progress on the title
card (Begin waits for it), and
builds the views once they are in (the native build still embeds them).
Serve `dist/` as a whole directory. `trunk build
--release` uses the size-optimized `wasm-release` profile (opt-level "z",
fat LTO, one codegen unit, panic abort) and then `wasm-opt -Oz`; the native
release profile is unchanged. Only the Bevy features the viewer uses are
enabled. The mesh world adds scene loading, PBR materials, and reflection
registration. Measure the release bundle and runtime on a real WebGL2
browser when changing the art; there is no fixed byte limit.

## Layout

- `src/replay.rs` data model (append-only, carries slow fields forward) and
  time sampling
- `src/adapter.rs` spectator stream to model: the one place that maps sim
  names (PascalCase resources) to viewer names (snake_case)
- `src/live.rs` WebSocket clients (std thread natively, `web_sys::WebSocket`
  on the web), the shared message queue, and the Waiting/Ready view state
- `src/view.rs` the full-map fit and constant-pixel-size markers
- `src/camera.rs` the camera rig (full map, follow, free), its input,
  the art's growth with the zoom and the edge markers
- `src/map.rs` routes (flood colors), zones (terrain line, flood ring,
  biosphere glow), outpost, resource nodes, icons
- `src/agents.rs` scientist markers, labels, speech bubbles, progress
  bars, trails
- `src/fauna.rs` fauna and structure markers (fixed pools filled per frame)
- `src/hud.rs` side panel, map legend with the focus and layers line,
  waiting card
- `src/timeline.rs` play button, speed, scrub track and its sparkline,
  decision lanes
- `src/overlay_decisions.rs` the decision index (lanes, waits, median
  gaps), pending decisions, the thinking rings
- `src/inspector.rs` the inspector panel, its section registry and the
  decisions section
- `src/overlay_messages.rs` the message layer: comm range, send rings,
  delivery lines, chips, unread badge, uptake links, and the inspector's
  messages section
- `src/markers.rs` timeline markers: the frame-derived marker table, the
  index with the sidecar's rows, rows, hover, click and jump keys
- `src/focus.rs` the `Focus` and `Layers` resources and their keys
- `src/derived.rs` the sim's visibility rule and the fog table (first
  sightings, scripted memory, last teammate sightings); the parity tests
- `src/overlay_fog.rs` the fog layer: view discs, coverage line, teammate
  markers, and the `FogView` states that `map.rs` and `fauna.rs` apply
- `src/playback.rs` playback clock, keyboard controls, live following
- `src/seat/` seat mode: the seat state, team log, pending commands and
  queue mirror (`state.rs`), the seat's messages as the model and its fog
  (`model.rs`), the seat route client and the capture feed (`link.rs`),
  the panel, clock strip, teammate marks and end card (`hud.rs`); the
  input (HS-4b): gestures and their tool calls (`input.rs`), the message
  composer (`composer.rs`), sending at once and the queue (`desk.rs`), the action
  bar, keys, clicks and targeting marks (`controls.rs`), the web note field
  (`dom.rs`)

A `.thawrec` is read record by record from the file rather than all at
once, and a scientist's last message, which the stream repeats on every
frame, is stored once and shared by the frames that repeat it. The
18000-tick fog recording's model is 43 MB (99 MB before), and the viewer's
resident memory playing it is about 265 MB.

The model keeps what the overlays derive from: from the header, perception
range, noise range, comm base range, bandwidth budget, shortest route, repel
threshold and window, frame stride, and each node's own position, regen and
quality; per frame, outpost power status (the perception and comm factors);
per scientist, zone, corruption phase and the sender of its last message;
per event, its kind, tick and zones. Derived tables implement
`replay::DerivedTable`, register with `Replay::register`, and are extended
by every `push_frame` (truncated on a rewind or a resent frame), storing
their state as `ChangeList`s looked up by binary search.

Icons are from Kenney's Board Game Icons pack (CC0); see `assets/LICENSES.md`.

## Art theme (the default) and `--classic`

The viewer draws the orthographic isometric art world by default. Its
camera keeps the simulation's ground coordinates aligned with the 2D
analysis overlay. `src/art/iso_world.rs` draws faceted terrain, state-colored
routes, region props, scientists and fauna; the station is the reconstructed
`assets/mesh/thaw_station.glb`, reproducible from its
[original concept and Blender conversion](../docs/reboot/art_shots/station_whole_compound_2026_09_29/README.md).
An optional [spacious station candidate](../tools/viewer/spacious_station/README.md)
uses its loaded meshes for separate crew work bays, ground wear, standing pads
and camera clearance. It is paired with separate spacious world prototypes;
the compact camp remains the default. Runtime and visual acceptance are open.
The art method and screenshot criteria
are in `docs/reboot/iso_art_direction.md`. `--flat-art` (`?flat=1` on the web)
keeps the previous 2D art theme for comparison.

`--classic` (or `?classic=1` on the web) draws
the analysis look from before the art pass, byte for byte. Use it for
analysis figures and for any screenshot that must match an older one; the
commands in this README and in `docs/reboot/ui_design.md` that were run
before D9 made classic images, so add `--classic` to reproduce them.
`--art` still parses and does nothing. In the art theme, key A (or
`--layers analysis`) brings back the analysis marks: zone rings and ids,
node chips and bars, route lengths, terrain lines and the legend. Zones
are drawn as places: a region of ground per zone with a biome from its
resources (vent field, crystal field, moss hollow, ice sheet, the station's
camp). The flat art fallback retains its Kenney CC0 station compound and
weather treatment. The build log in section 10 of the art spec says what
each earlier art package added.
Screenshots of both themes on the committed fixtures
(`tests/art_fixtures/`): `tools/viewer/art_shots.py`.

`--frame-stats SECONDS` plays at 480 ticks a second, offscreen, and prints
the mean, 99th percentile and worst frame time, the load time and the
resident memory, then exits.

## Bevy 0.20 compatibility

The viewer now pins Bevy 0.20.1 and requires Rust 1.97.1 or newer. The
simulator remains independently versioned. This port follows the official
[0.19 to 0.20 migration guide](https://bevy.org/learn/migration-guides/0-19-to-0-20/)
and [release source](https://github.com/bevyengine/bevy/blob/v0.20.0/Cargo.toml).

The ground, terrain material and HUD shape shaders use `.wesl` files. Older
art records name their former `.wgsl` paths. Native development hot reload
reads WESL into the same fixed shader handles as the embedded build.
`dev-brp` uses `bevy_brp_extras` 0.23.0-rc.1, whose dependency range admits
stable Bevy 0.20.1. The browser audio cursor patch and Kira version are kept.

The HUD uses Bevy's headless buttons and flat pointer events. Its shared
control state derives from `Hovered` and `Pressed` and preserves the existing
press-on-down action behavior. Atmosphere cleanup runs after extracted
commands apply and retires the per-camera buffer along with stale settings.
Queued, creating and failed pipelines remain unfinished, including the new
mesh pipeline descriptor kind.

Compatibility checks are in progress. The frozen Bevy 0.19 inspection bundle
is still the human review reference. This migration does not approve art or
change the presentation acceptance bands.

All HUD font constructors retain explicit sizes. The overlay camera uses
`Tonemapping::Linear` to preserve the former `None` behavior. The geometry
coverage diagnostic keeps the new passthrough `None` with dither disabled
and default grading, so the diagnostic colors remain direct.

The prior compiled migration passed native tests, strict lint, both strict
browser renderer checks, the combined `dev-assets,dev-brp` check and the
original native motion, repeatability, void and exact camera-return gates.
The original failures remain preserved. Eight canonical actual-input outcomes
pass on that executable. A later mission exposed terminal following that held
an interpolation delay after the public episode end. The current repair uses
the actual last frame after completion and preserves unfinished live following
and paused analysis. New compiled native/browser gates, final-build actual
play and fresh review are still required. All three custom shader handles use
the same WESL registration path for embedded assets and native hot reload.
The development watcher dependency is native-only; requesting `dev-assets`
on WASM preserves its normal HTTP assets and compiled startup images/font.

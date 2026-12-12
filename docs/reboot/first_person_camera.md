# First-person seat camera

Status: merged into `main` on 2026-10-03. The camera mode, the perspective rig, the shadows, haze and
light for a perspective view, the sky and world bounds (no voids), live
first-person play in a seat (the view key, the corner map, keys-only
commands), first-person capture and dataset export, the seat's own work at
eye level (the coordinator decision of 2026-10-02, "Own work in first
person" below) and the eye-level look (an irregular horizon, ground detail,
station clearance, sky bands and the sun's aureole, "Eye-level look") are
built. The final review of 2026-10-03 is in "Final verification". The plan
is in the owner approved plan of 2026-10-02, Part B.

The full tier's atmosphere sky, SSAO and contact shadows in first person
are in `docs/play/render_tiers.md`.

## What it is

A first-person camera for the viewer: a perspective view from a scientist's
eye, for human play and for world-model and vision-language-action datasets.
It is a fourth camera next to the full map, follow and scene cameras, and it
uses the same seat-honest data: a seat's view holds only what that scientist
knows, and first person shows no more of it. Dataset frames are world only
(no HUD); live first-person play keeps the seat HUD.

## How to use it

```
# A recorded episode, from scientist 1's eye
thaw-viewer --frames REC.thawrec --camera ego --follow 1

# A seat (live or a recorded session) follows the seat's own scientist
thaw-viewer --seat ws://HOST:PORT/seat/ID --token T --camera ego
thaw-viewer --seat-capture session.jsonl --at-tick 400 --camera ego

# A world-only still for a dataset frame
thaw-viewer --seat-capture session.jsonl --at-tick 400 --camera ego --world-only \
    --screenshot out.png --screenshot-size 960x540 --wait-frames 20
```

On the web, `?camera=ego` does the same. Without `--follow`, `--focus` or a
seat, the camera rides scientist 0, and so does a `--follow K` past the
recording's scientists.

In a seat, live or a recorded session, **V** switches between first person
and the isometric seat camera it came from, at any time (not while typing a
team message). A seat that starts in first person goes to the follow camera.
`--seat-keys "view"` presses it in a scripted capture.

### First-person datasets

`--camera ego` on the capture and export tools renders every seat from its
scientist's eye, world only. The worked command and the dataset rules are in
`tools/pixel/README.md` ("First-person (Ego) export"):

```
.venv-pixel/bin/python -m tools.pixel.export_replay_episode ... --camera ego
```

### Playing in first person

- The seat HUD stays on screen: the scientist card, the clock, the reserves,
  the team channel and the command keys.
- The map takes no clicks or taps (its hit test reads the isometric ground
  plane). Commands come from the keys and the command bar, the same ones as
  on the map: M opens move, and a typed zone id and Enter sends it; the
  prompts say so ("Type a zone ID and Enter", "Next: move to a zone to
  explore (M)").
- The survey map in the bottom right corner shows the zones as the seat
  knows them (in view, remembered, never seen), the routes, the teammates
  and creatures the seat knows of, and the seat's own scientist with an
  arrow for the way the eye looks. It stays in the compact layout too
  (112 px), where zones are labeled by id, the number the move key takes,
  and rises over the command keys with the team channel while they show
  (in a small window the keys can span the whole width).
- The "you" badge that points at the scientist on the map is hidden; the
  eye is the scientist.

## How it works

- `thaw-viewer/src/ego.rs` holds the rig. The eye stands at the scientist's
  drawn position (`agents::visual_position`), 16.5 units over the ground as
  drawn (`visible_ground_height` over the regions the view knows), with a
  75 degree horizontal field of view, near 0.5, far 12000, and an 8 degree
  down pitch. At the station it keeps clear of the station's parts
  (`clear_of_station`): 24 units from the huts, the stack, the tanks and the
  mast's frame, and 12 from the hab's drum, moved out by the least distance
  (the probe eye of `--ego-at` too). The parts are boxes and a disk from
  the station model's layout, checked against `thaw_station.glb` by a
  test; a scientist on the apron therefore looks out from a little behind
  its own spot, whose body first person does not draw.
- The heading is the way the scientist walked over the last 2 ticks; while
  a work beat plays it faces the work (see "Own work in first person");
  while its action works a node or a zone it faces that; otherwise the last
  heading holds (looking back up to 1800 ticks, then toward the middle of
  the map). The eye eases toward that heading at most 110 degrees a world
  second, speeding up and slowing down at 360 degrees a second squared (a
  right angle takes about 1.1 seconds, a reversal about 2), and the look
  toward the work eases at most 45 degrees a second. Repel acquisition and
  release ease with a faster acceleration and a 270 degree-per-second cap.
  The look is integrated in steps of a thirtieth of a
  second on a fixed grid (`eye_look`), each step turning toward the heading
  held at its start, in runs from fixed anchors 8 seconds apart blended
  across each interval, and kept in the model's `EyeMemo` so a frame
  extends them by a step. See "First-person
  turning" in docs/play/reference_bar.md. Everything is a function of the
  replay tick up to the playhead, never a later frame, wall time or a
  random draw.
- The walk bob (0.22 units at 1.9 steps a second) comes from `FxClock`, the
  replay tick in world seconds, and scales with the ground speed.
- The camera rig's center stays on the scientist in first person, so the
  effects that work round it (snow, the action box) work round the eye.
- Orthographic-only systems are switched off or adapted in first person:
  `fit_iso_camera`, the orthographic shadow and haze fit, actor growth,
  steam pull-back, snow extent and flake size (130 units round the eye,
  0.7 flakes, none within 10 units of the eye on the ground and fading in
  out to 24, so no flake streaks across the lens), the shake (a 0.018 unit per pixel eye jitter), edge markers,
  upright text, world text culling, the sun glare and cloud banks, and
  camera input (no zoom, pan or Z switch).
- The overlay camera looks at an empty render layer in first person, so no
  world-anchored 2D mark (zone marks, labels, bubbles, trails, fog discs,
  edge markers) draws; the UI, which render layers do not filter, stays.
  `--world-only` drops the UI as before.
- The followed scientist's own body is hidden (its shadow goes with it).
- A creature whose mesh bounds hold the eye is hidden while they do
  (`clear_eye`): a leviathan holding the zone a scientist stands in would
  otherwise be drawn from the inside. Only creatures: the station's meshes
  have bounds far looser than their shapes.
- A scientist whose ground contact is within 4.5 units of the eye is not
  drawn while it is (`clear_eye_of_actors`, which also covers creatures;
  see "Near field at eye level"), so a teammate walking
  through the seat's scientist is never drawn from inside its suit. It
  only hides: `update_world` sets each scientist's visibility from the
  view's knowledge every frame. Two scientists at one spot stand 8 units
  apart (the co-located spread), so a teammate beside the eye still draws.
- Light and haze (`look.rs`, `camera.ego` in `assets/look.ron`): three shadow
  cascades natively (one on WebGL2) from the eye to 900 units, the first
  bound at 60; an exponential squared aerial fog (density 0.0024, about 50%
  at 350 units and 94% at 700) in the sky's horizon color at full opacity;
  the seat's warm key at 1.4x; and a bloom threshold of 6 so low sun glancing
  off snow crests does not halo.
- The terrain shader (`iso_thermal_material.wgsl`) detects a perspective
  projection and there fades the snow sparkle where its cells shrink under a
  pixel (it would shimmer) and keeps the snow rim to 15%. Orthographic
  output is byte-identical to before.

- The sky (`look.rs`, `ego_sky_cubemap`): a `Skybox` in first person only,
  from the haze color at and below the horizon rising toward the look's
  zenith color (halfway at an elevation whose sine is `horizon_haze`,
  0.22), with the look's sun glow, a band a few degrees deep over the
  horizon that is lighter and warmer on the sun's side, thin high cirrus
  streaks drawn out along one wind (fixed lattice noise on a plane over the
  world, faded at the horizon and the zenith, warm toward the sun), and the
  red dwarf as an opaque disk in the sun's direction (2.4 degree radius,
  `#ffb27a` at the center darkening to a copper `#c04a1c` limb) inside a
  copper aureole that fades over about four degrees. The band and cirrus
  scale with `camera.ego.sky_bands` (1), the aureole with
  `sun_disk.aureole` (1.6). Its brightness undoes the exposure, so a
  texel draws at its own value, the space the aerial fog's color is in:
  the haze-filled far ground meets the sky without a seam. The same cubemap
  is the sky light's specular map in first person (the diffuse map is
  unchanged); the isometric cameras keep their old maps and draw no sky.
  At the stock 35 degree sun the disk is above the frame; it shows at a low
  sun or when the eye looks up. Values sit in `camera.ego` (`horizon_haze`,
  `sky_bands`, `sun_disk`).
- The far ring (`art/iso_horizon.rs`): ground from the edge of the detailed
  terrain out to 1600 units past its farthest corner, on rays from its
  middle through each of its edge vertices. Its relief is the public
  analytic ground (`height_at`, `mass_height`, the route bed) plus
  foothills of fractal knolls and ridges (up to 46 units within 380 of the
  edge), a back wall that rises from 120 to 1300 past the edge to between
  96 and 176 units, and 26 massifs over it. The massifs stand at uneven
  bearings round the map, layered from 320 to 1200 units past the edge,
  each with its own width, depth and height (taller farther out, lower when
  narrow), some broad ice domes and some steep rock peaks with ridged
  crags; a smooth maximum joins them to the wall. Every line of sight ends
  on ground above the horizon. It uses the terrain material with no thaw state and the frozen
  layer weights of a view that knows nothing, casts no shadow, and depends
  only on the map layout. It replaces the dark plane under the map.
- The seam: the terrain's edge can be drawn at different heights by
  knowledge (the glacier shelf, or the baked Rime field up to 40 units
  higher). The ring's inner row stands at the lowest of these, so from the
  map no line of sight passes under the edge, and a wall facing away from
  the map rises to the highest, so a camera outside the map (the isometric
  corners) cannot see under a raised edge. All of these heights are public
  layout (the baked patch is public data); which one a view draws is not,
  and the ring does not depend on it.
- Unknown regions (audit of `region_known`): it gates props, dressing,
  landform patches, the glacier shelf's cut-backs, the Rime bank's rock
  split, flooded surfaces, vent cracks and lights. None of them cuts the
  ground: the continuous terrain mesh always draws, and a region the view
  does not know keeps the public relief with the frozen material (the shelf
  covers it where the shelf runs). So never-seen ground already drew as
  plain public ground and needed no change; the void check confirms it on
  a seat capture early in its episode.
- Eye-level ground (`art/iso_eye_ground.rs`): wind-cut sastrugi, low
  drifts drawn out along the wind, boulders with snow on their tops, talus
  scatters and blue ice plates over the open field between the zones, on a
  17 unit grid, about half its cells left plain in irregular patches, and
  18 tall tors on the near foothills past the terrain edge. The snow and
  rock forms are one mesh in the far ring's frozen terrain material (the
  same snow and rock layers as the ground, rock on their steep faces), the
  plates one mesh in a smooth ice material (the art bible's lit ice face).
  They are spawned the first time the camera is in first person and shown
  only there, so the isometric cameras draw nothing new. Its places
  are a fixed hash of the terrain rectangle, kept 30 units or 1.4 region
  radii from every zone, 110 from the station, 18 from nodes and 11 from
  routes, and out of the baked landform sections; a piece stands only
  where the ground is drawn at one height (within 0.25) with no region
  known, all known and the nearest one known, so it never floats over or
  sinks into ground a view has or has not seen.
- Probe flags (native): `--ego-at FX,FY,DEG[,LIFT[,PITCH]]` places the eye
  at fractions of the terrain rectangle with a heading, and optionally
  lifted and pitched; `--ego-void-probe` draws the sky magenta and clears
  green with tone mapping, grade, bloom and vignette off.

## Limits

- The far ring's rock and snow still break into small teeth along its long
  triangles on the nearest slopes, seen from the terrain edge, and its
  crests show a fine serration at full size. Past about 700 units the haze
  takes the massifs to flat silhouettes in the horizon color.
- A teammate within 4.5 units of the eye is not drawn, and with it goes its
  shadow.
- At a low sun the stock rig leaves the shaded foreground near black; the
  isometric cameras are the same.
- At a terrain corner (unreachable: 240 units past the zone centers) the
  eye can stand against the dark back of a landform section mesh, and at
  the exact edge the seam wall shows as a thin sliver edge on. Neither is a
  void.
- In the isometric cameras the ring and its wall now fill the screen
  corners past the terrain (the full camera at 1440x860 and wider, the
  scene camera), where the dark plane or the clear color showed before.
- No own shadow. The own hand and tool show only while a work beat plays.
- The map is small at eye level: zones are about 80 units apart and a
  scientist is 18.6 tall, so the world reads as a close valley.
- At the station the eye stands 24 units from its parts, which still fill
  a good part of the frame (the dome, a tank or a hut). Lamp posts and
  survey props round the station are not in the clearance.
- The eye-level snow forms are low and blend into the terrain's snow; in
  flat light they read only as soft bumps.
- Ground rings (teammate identity, move destination) are 3D decals and still
  draw; `--no-idle-rings` hides the ice-blue ones.
- `--camera ego` with `--classic` draws nothing useful (there is no 3D world
  in the classic theme).
- The survey map's arrow is the camera's heading (the smoothed walk or
  work direction), not a free look: the player cannot turn the head.
- A zone is reached by its id in first person; the corner map's full size
  shows names, its compact size shows ids.
- Build and repair have no work beat in `fx/beats.rs` (the isometric
  cameras draw nothing for them either), so first person shows no hand,
  tool or turn for them.
- A seat replay carries no tick rate, so its effects keep the 60 ticks a
  second default: in a 2 ticks a second dataset episode a work beat spans
  about 57 ticks and the eye turns up to about 1.8 degrees a tick. The Gather pair's
  four ticks therefore show the tool rising, not the strike.
- The view-model is simple shapes (an enamel sleeve, a graphite glove, an
  alloy tool with a ceramic head); the judge called the sleeve pipe-like.
  Seen from below while repelling, a leviathan shows the unauthored
  underside of its mesh (jagged, open triangles).
- A process at the station shows as the glove reaching toward the
  condenser stack and the stack's puff; the station's window boost is
  behind the eye from the apron.
- Up close, a teammate in an Ego frame fills a third of the frame and its
  suit shades in flat lime blotches (seat 1 in the 24-tick export below).
- In shade under the blue sky light the yellow sleeve reads green (the
  crystal frames on the frozen lake).
- Only a capture that starts in first person compiles pipelines
  synchronously; one that switches to it with `--seat-keys view` could
  still leave a newly seen object out of its first frame.

## Final verification, 2026-10-03

Release viewer and sim built from this branch into `thaw-ego-target`, the
viewer copied so other builds could not swap it mid-run; captures under a
headless mutter (`WAYLAND_DISPLAY=thaw-ego-final`, stopped by its PID).
Frames, sheets, clips, logs and the judge's answer are in
`~/Documents/scratch/thaw-ego-logs/final/` (not in git).

Defects found and fixed:

- **The corner map sat under the command keys** in a small window: at
  640x480, while the world moves, the key bar spans the width and covered
  the first-person survey map (seat ticks 1180 and 1900 of the review set).
  The map now rises over the keys as the team channel does (`over_keys`
  in `seat/hud.rs`, test
  `bottom_corner_panels_rise_over_the_keys_only_when_compact`). The full
  layout and the isometric compact layout, where the map folds away, are
  unchanged.
- **A first-person clip was not repeatable** where something first came
  into view mid-clip: in a clip of scientist 0 of art_pacing walking out,
  gathering and working at the station, the hand at its first gather (tick
  72) and a teammate's cargo tanks (tick 426) were in some runs and not in
  others, and the hand's pose at tick 450 differed. Bevy compiles a new
  render pipeline in the background and leaves an object out until it is
  ready; the isometric cameras see everything while the capture settles,
  but first person only sees what is in front of it. A capture that starts
  in first person now compiles pipelines synchronously (`main.rs`, the
  render plugin), and the view-model's pose runs before visibility is
  propagated (`view.rs`). Six runs of that 30 second clip are now
  byte-equal, and `determinism_check.sh` gained it (`ego_work_clip`).

Results:

- Gate: `THAW_EGO_VOID_CHECK=BIN tools/viewer/check_viewer.sh` prints
  GATE_OK (fmt, native and wasm32 clippy, 381 tests, 2 ignored) and
  EGO_VOID_OK on 208 frames; `SHEET=1 tools/viewer/ego_void_check.sh`
  wrote 7 look sheets, checked by eye.
- Review set: `tools/viewer/ego_review.sh BIN OUT`, 48 frames and four
  sheets, every frame checked by eye before and after the map fix. No
  void, no sky below the horizon, no near-plane cut: the objects cut in the
  frames are cut by the frame edge (a station crate beside the apron, the
  dome 23 units away). The view-model reads as the seat's arm and tool at
  every work site (a gather at a vent, a crystal, a fungus; a process at
  the station).
- Clip: art_pacing, scientist 0, ticks 0 to 1497, 960x540 at 10 frames a
  second (`--camera ego --follow 0 --clip-fps 10 --clip-seconds 30`),
  looked at as strips of every tenth frame and every frame from 6 to 20:
  the walk out, the turn to the vent, the tool rising and striking with
  sparks and steam, the walk back, the deposit and process at the stack,
  the later walk over the glacier. Steady, no cut or flip.
- Determinism: `CAMERA=all determinism_check.sh` passed (the follow clip
  450 frames and the first-person clip 300 frames byte-equal, eight stills
  byte-identical over three runs), and `CAMERA=ego` with the new work clip
  passed (both first-person clips 300 frames byte-equal).
- Frame time (`--frame-stats 15`, 1920x1080, Radeon 8060S, Vulkan; it
  plays at 480 ticks a second): eye on the west edge looking east, mean
  5.30 ms (p99 14.2); east edge looking west, 5.60 ms (p99 13.5); map
  middle facing the sun, 6.24 ms (p99 18.5); riding scientist 1 of
  art_thaw, 6.78 ms (p99 18.3); riding scientist 0 of art_pacing, 5.77 ms
  (p99 17.0). Every mean is under 16.7 ms.
- Live seat play (`session_fog_r60.jsonl`, tick 900, `--seat-play`,
  1440x860): the follow camera then V then V, and first person then V,
  are byte-identical to the follow camera; follow then V is
  byte-identical to first person. With M in first person the move prompt
  reads "Type a zone ID and Enter; Esc closes"; at 960x540 and 640x480 the
  corner map shows above the keys. (A seat with no `--camera` opens on the
  closer scene camera, and V from it returns to it.)
- Honesty: the gate's unit tests (above and in "Seat honesty"), and with
  `THAW_SIM_BINARY` and `THAW_VIEWER_BINARY` set,
  `tools/seat/test_replay_session.py -k hidden_route_change_keeps` 2
  passed (follow and first person, equal pixels for both worlds) and
  `tools/pixel/test_null_pair_export.py` 20 passed (the Ego Gather pair
  strict).
- Isometric unchanged: `tools/viewer/shotset.sh BIN OUT --no-clip --no-hud`
  on this build and on a build of `main` (2af77f51e, the branch's base):
  the same pass-band hits (full 12/12, follow 12/12, seat_1040 12/12,
  seat_3244 10/12) and the same framing. The follow, seat_1040 and
  seat_3244 world frames are byte-identical to main; the full camera
  differs in its far corners (the ring). The isometric stills and clip of
  `determinism_check.sh` are byte-identical to the previous commit's (one
  pixel by one level in one clip frame, the bloom noise the check allows).
  `ab_merge.sh` remains for the land step.
- Claude Opus 5.5 on Bedrock (`trailer/tools/judge.py --model opus`, one
  sheet of 12 tiles: the six review positions, one live, one low sun and
  four clip frames; two calls, the first returned no text, about $0.17).
  It found no void and no clear color, the horizon natural ("varied mesas
  and no sawtooth or seams") and the gather readable. Its other points,
  checked against the frames: the "ice-textured sky" in the crystal frames
  is the frozen lake, with the eye pitched down at the node; the "near
  clipping" is a frame-edge crop and a close teammate (see Limits); the
  arm in world-only frames is by design (datasets see the own work); the
  green sleeve on the lake is the yellow enamel in shade under the blue
  sky light, and the process at the stack reads weakly without the HUD
  (see Limits); the "stray shard" is an ice cliff's edge.

Land checks, 2026-10-03, on 2ecc3ab55 rebased on `main` 2af77f51e
(release viewer and sim from `thaw-ego-target`, headless mutter
`thaw-ego-land`):

- `check_viewer.sh` with `THAW_EGO_VOID_CHECK`: GATE_OK, 381 tests passed,
  2 ignored, EGO_VOID_OK on 208 frames. At the repository root
  `cargo fmt --check`, `cargo clippy --workspace -- -D warnings` and
  `cargo test --workspace` (539 tests) pass.
- Isometric A/B (`ab_merge.sh`, label `ego_2ecc3ab55`, A = `main`, B =
  `main` merged with this branch): the same pass-band hits on both sides
  (full 12/12, follow_s0 11/12, seat_3244 10/12, seat_1040 11/12), every
  `measure_*.txt` identical, so no watched check moved, and no FAILED in
  either capture log. The follow world frame, the seat_3244 world frame
  and the 900 px follow and seat_3244 frames are byte-identical; the
  seat_1040 world frame differs in one edge pixel. The full camera
  differs only in its right corner past the terrain (the ring), and the
  HUD frames of full and seat_1040 differ where that corner shows
  through the glass panels.
- Determinism (`CAMERA=all determinism_check.sh`): the follow clip (450
  frames) and both first-person clips (300 frames each) byte-equal, all
  eight stills byte-identical over three runs.
- Native pixel tests: `test_producer_e2e.py` 8 passed (the Ego episode
  through the official LeRobot loader), `test_null_pair_export.py` 20
  passed, `test_lerobot_schema.py` 6, `test_hf_trajectory.py` 5,
  `test_rlds_export.py` 5, `test_replay_session.py -k "hidden_route or
  p6"` 31 passed. Run beside the 9 minute producer test, one null-pair
  case once landed its action a tick late (issue #292); alone the file
  passed 20 of 20.
- Web (`trunk build --release`, `web_check.py`, with and without
  `?camera=ego`): WebGPU and WebGL2 load with 0 failures, and the
  first-person screenshots show the eye-level opening frame.

## Verification

- Tests in the gate: Ego parsing, the eye transform, the field of
  view, the heading from walk, hold and work, the heading as a pure function
  of the tick, no lookahead (frames after the playhead changed, heading and
  bob unchanged), the bob bounds, the rig centered on the scientist with an
  immediate snap, and the Ego look's cascades (3 native, 1 WebGL2).
- Isometric unchanged: follow, seat and full-map stills from before and
  after the change are byte-identical (the camera rig). After the sky and
  ring: follow and seat stills byte-identical; the full and scene stills
  differ only in the screen corners past the terrain, which now show the
  ring instead of the dark plane or the clear color (checked by eye).
- Determinism: 12 Ego stills (5 replay fixtures, 5 seat ticks) rendered twice
  are byte-identical.
- Stills were checked by eye at 960x540 and 1440x860, from the replay
  fixtures (art_thaw, art_fauna, art_pacing, art_repel) and the seat capture
  `session_fog_r60.jsonl` at ticks 120, 400, 900, 1500 and 2600. Fixed on the
  way: the eye inside a leviathan (art_repel tick 900), a bloom halo on snow
  crests. Consecutive frames of a 3 second walking clip (art_thaw from tick
  6180) showed no visible sparkle shimmer at grazing angles; the sparkle
  fade above guards it.
- No voids: `tools/viewer/ego_void_check.sh BIN [OUTDIR]` renders 13 eyes
  (the middle, the inner field's corners, the terrain edges and corners) at
  8 headings in two worlds (a replay that knows every region, a seat
  capture at tick 120 that knows few) with the void probe, and fails on any
  clear-color pixel or any sky pixel below the horizon row. It prints
  EGO_VOID_OK on 208 frames. On its first run it caught two real voids,
  both fixed: a gap under the baked Rime field where it raises the terrain
  edge (also visible as the navy wedge in the isometric full view), and the
  sky under the ring where it stood above a lower edge. `SHEET=1` writes
  contact sheets in the real look; all were checked by eye.
  `THAW_EGO_VOID_CHECK=BIN tools/viewer/check_viewer.sh` adds it to the
  gate (it needs a display and Python with numpy and Pillow).
- Tests: the ring meets the public ground at the edge and every rim is
  above any eye; the ring and the never-seen public baseline are identical
  for two worlds that differ only in hidden truth (scientist positions,
  flooded routes, thawed zones, fauna, node quantities); the seam range
  contains every height the edge is drawn at for every knowledge set; the
  sky equals the haze at and below the horizon, the disk is warm with a
  darker limb and lands where bevy samples the sun direction; the skybox
  brightness undoes the exposure; `--ego-at` parsing.

### Live play (plan B4)

- How it switches: `CameraRig::toggle_ego` (camera.rs) remembers the camera
  it left; `fit_iso_camera` puts the orthographic projection back when it
  finds a perspective one, and `fit_ego_camera` makes the perspective one.
  The look (sky, haze, cascades) already follows the mode each frame.
  Bevy lays out a world label only while a camera sees its layer, so on the
  way back `ego::overlay_layers` marks the labels changed for 3 frames; the
  first try without it left the zone names merged as they were on the first
  frame.
- Round trips are exact: seat stills from `session_fog_r60.jsonl` at tick
  900, 1440x860, `--seat-play`: follow, follow then V then V (on adjacent
  frames and 6 frames apart), and first person then V are byte-identical
  to the plain follow still; follow then V is byte-identical to the plain
  first-person still. The plain follow still is byte-identical to the one
  from before this step.
- Checked by eye: first person at ticks 1500 and 2600 at 1440x860 and
  at 960x540 (compact), and with move open (the typed-id prompt).
- Tests: the view key both ways, the map gate following it, and V as text
  in the composer (`the_view_key_toggles_first_person`); a click on a zone
  sends a move on the follow camera and nothing, with no hover, in first
  person, through the real `map_pointer` on the seat fixture
  (`first_person_takes_no_map_clicks`); the toggle's return camera
  (follow, scene, from first person) and the projection rebuild (camera.rs);
  the heading mark rides the seat's own mark, rounds to a degree and needs
  a mark and a direction; small maps label zones by id (ui/minimap.rs).

### Seat honesty and repeatability

- Unit tests (`thaw-viewer/src/ego.rs`, `seat/mod.rs`):
  - First person hides the followed scientist's own body; a teammate the
    fog gate hid stays hidden and one in view stays drawn. The isometric
    cameras keep the own body.
  - A teammate out of the seat's view never moves the seat's eye, even
    standing exactly where the seat stands; the same teammate in view does
    (the co-located spread), so the test can fail.
  - The eye passing through a creature hides the creature's meshes and
    gives back only each mesh's own visibility: a creature the seat cannot
    see (its root hidden by the fog gate) stays hidden throughout, and a
    mesh that is not a creature is never touched.
  - `no_spectator_reads` now also scans the first-person sources a seat
    runs (`ego.rs`, `camera.rs`, `look.rs`, `art/iso_horizon.rs`).
- Native negative render (`tools/seat/test_replay_session.py`,
  `test_p6_hidden_route_change_keeps_actual_seat_pixels`, now run for the
  follow and first-person cameras): from one seat prefix, two worlds that
  differ in one hidden route render byte-equal first-person frames (world
  only, 640x480, seat 0 of `session_fog_r60.jsonl` at tick 1, and a series
  at ticks 1 and 35). It also asserts that no viewer command line names
  either world snapshot. Run on 2026-10-02 with
  `THAW_SIM_BINARY=... THAW_VIEWER_BINARY=... .venv/bin/python -m pytest -q
  tools/seat/test_replay_session.py -k hidden_route_change_keeps`: 2
  passed, follow and first person each with equal pixel hashes for both
  worlds. CI builds no viewer, so this runs locally only.
- Why route-only suffices for fauna and teammates: the capture path never
  hands the world snapshot to the viewer (it is hashed for lineage only).
  The viewer's sole input is the filtered seat prefix, which is
  byte-identical for both worlds. Hidden fauna or teammate truth could
  change a pixel only through that prefix, and its typed boundary rejects
  hidden truth (`filtered_view_rejects_hidden_truth_and_keeps_unknown_route_defaults`
  in `seat/offline.rs`), while the unit tests above cover what the view
  does with teammates and creatures it cannot see. The capture's
  `hidden_route_delta` accepts only route changes, so a fauna or teammate
  world pair would add no input the viewer reads.
- Determinism: `CAMERA=ego tools/viewer/determinism_check.sh BIN [OUT]`
  renders two 10 second first-person clips twice (art_thaw from tick 6180,
  scientist 1, walking; art_pacing from tick 0, scientist 0, walking out,
  gathering and working at the station) and four first-person stills three
  times each (the repel frame at tick 900 with a leviathan holding the
  eye's zone, the fauna fixture at tick 2000, the seat at seq 3244, and a
  world-only seat still at tick 400); `CAMERA=all` adds the isometric set.
  The latest results are in "Final verification".

## Capture and export (plan B5)

What it does:

- `tools/seat/offline_capture.py` takes `--camera {follow,ego}` (also
  `capture`, `capture_series` and `_render`). Ego adds `--camera ego
  --world-only` to the viewer command. The world snapshot still never
  reaches the viewer. Reports record the camera (`scientist_follow_snap`
  or `scientist_ego`), its projection and `world_only`. Ego records a
  perspective projection with a 75 degree horizontal field of view, near
  0.5, far 12000, eye height 16.5 and an 8 degree down pitch. These live
  once in `tools/pixel/lerobot_schema.CAMERAS`, and a test reads them back
  from `thaw-viewer/src/ego.rs`.
- `export_replay_window.py`, `export_replay_episode.py`,
  `export_counterfactual_pair.py` and `tools/seat/null_frame_gate.py` take
  and forward `--camera`.
- The assembler replaces the exact camera check with the allowlist. It
  requires one camera across every seat and frame, and a projection equal
  to the allowlist's. A follow report written before these fields still
  passes. The manifest schema is `thaw-p6-v2`, adding `camera`,
  `projection` and `world_only`; `observation.images.seat_{k}` keeps its
  key. `verify_lerobot.py` reads v1 (as follow) and v2, and refuses an
  unknown camera, a mislabeled projection or a lineage camera that differs.
  The HF trajectory gains a `camera` column and the RLDS episodes a
  `camera` field; RLDS refuses an unknown or mixed camera and reads a
  trajectory without the column as follow. The coverage report accepts v1
  and v2.
- The counterfactual pair renders all three branches with the one camera.
  It checks that every frame names it, and the HF pair export checks that
  both branch manifests and the pair report agree.
- `tools/ci/changes.py` runs the pixel jobs when `offline_capture.py` or
  `null_frame_gate.py` changes.

Verification, 2026-10-02:

- Release sim and viewer built into `thaw-ego-target`, then copied so other
  builds could not swap them mid-run (sim sha256 `b5c6fdee...`, viewer
  `67a3db62...`). The viewer was built from this worktree while the live
  play and honesty changes, since committed, were still uncommitted in it.
  The native runs used a headless mutter (`WAYLAND_DISPLAY=thaw-ego-b5`).
  Other jobs on the machine stopped every headless mutter by name several
  times. That made viewer captures fail with `NoCompositor` or a broken
  pipe, so those runs were repeated.
- One process per file, all passing: `.venv`:
  `tools/seat/test_replay_session.py` 60 passed, 1 skipped (it needs a
  recorded paid trace); `test_assemble_lerobot.py` 23; `test_coverage_report.py`
  16. `.venv-pixel`: `test_lerobot_schema.py` 6, `test_hf_trajectory.py` 5.
  `.venv-rlds`: `test_rlds_export.py` 5. New reject tests cover an unknown
  camera, mixed cameras within a seat, across seats and between a series and
  its frames, an Ego name without its projection or HUD flag, a v1 manifest
  that declares a camera, manifest tampering, an unknown camera at the
  writer, the pair camera check, the null frame gate, and RLDS unknown and
  mixed cameras.
- Native, with `THAW_SIM_BINARY` and `THAW_VIEWER_BINARY` set:
  `tools/pixel/test_producer_e2e.py` 8 passed (the complete 24-tick episode
  in follow and Ego through the official loader, manifest `scientist_ego`);
  `tools/pixel/test_null_pair_export.py` (the null pair in follow and
  Ego, byte-equal null frames; the counterfactual Move pair in follow and
  Ego; Gather in follow and Ego; the Note pair); `test_replay_session.py -k "hidden_route or p6"` 31 passed,
  including the hidden-route negative in follow and Ego with byte-equal
  pixels and no snapshot path on any viewer command line.
- The Ego Gather pair now passes too (see "Own work in first person").
  The follow Gather pair shows its first pixel
  difference at tick 3, the view-change tick (a viewer built before this
  branch gives 3 too); the test and `tools/pixel/README.md` say tick 3.
- Ego end to end, by hand (24-tick free episode, `pixel_generated_full_24`,
  seed 6055849967912820470, fake provider):

  ```
  THAW_SIM_BINARY=$SIM .venv/bin/python tools/baselines/llm_agent.py \
    --provider fake --model openai.gpt-5.6-fake --config pixel_generated_full_24 \
    --seed 6055849967912820470 --synchronous --no-realtime \
    --sync-tool-mode nonblocking --architecture per-agent \
    --fake-policy heuristic-mem --max-steps 0 --step-log $W/trace.jsonl \
    --run-id pixel-free/ego-24 --per-agent-serial --messaging off \
    --assigned-latency-ticks 1 --final-snapshot on > $W/result.log
  .venv-pixel/bin/python -m tools.pixel.export_replay_episode \
    --trace $W/trace.jsonl --result $W/result.log --sim-binary $SIM \
    --source-sim-sha256 "$(sha256sum $SIM | cut -d' ' -f1)" \
    --source-runner-commit "$(git rev-parse HEAD)" \
    --viewer-binary $VIEWER --fps 2 --camera ego --out-dir $W/export
  .venv-pixel/bin/python -m tools.pixel.verify_lerobot $W/export/dataset
  .venv-pixel/bin/python -m tools.pixel.export_hf_trajectory \
    --dataset $W/export/dataset --views-dir $W/export/views --out-dir $W/hf
  NO_GCE_CHECK=true .venv-rlds/bin/python -m tools.pixel.export_rlds \
    --trajectory $W/hf --out-dir $W/rlds
  ```

  The export took 194 seconds and 22 MB including intermediate PNGs and
  replay files. The official LeRobot loader verified `thaw-p6-v2`,
  `scientist_ego`, 24 rows, two seats, 640x480, perspective. The HF loader
  read 48 rows, all `scientist_ego`. The TFDS loader read two RLDS episodes
  of 24 steps, both `scientist_ego`. Frames at ticks 1, 12 and 24 for both
  seats were checked by eye. They are world only at eye level with sky,
  haze and the far ring, and show no voids. Seat 0 barely moves in this
  short episode, and seat 1 sees seat 0 close up.

## Review (plan B7), 2026-10-02

Release viewer built from this branch (`thaw-ego-target`), captures under a
headless mutter (`WAYLAND_DISPLAY=thaw-ego-b7`). Logs, frames, sheets and
judge answers are in `~/Documents/scratch/thaw-ego-logs/b7/` (not
in git).

The review set: `tools/viewer/ego_review.sh BIN OUTDIR` renders six seat
positions across the map, live (the HUD a player sees) and captured (world
only), at the stock sun (35 degrees) and a low sun (9 degrees, the stock
look with only the key's elevation changed), at 1920x1080 and 640x480: 48
frames and four contact sheets. The positions are the seat fixture
(`session_fog_r60.jsonl`) at ticks 250, 1180, 1900 and 3250 (in zones 2, 3
and 1 and on the route to zone 6), the fauna fixture following scientist 0
at tick 2000 and the pacing fixture following scientist 1 at tick 3000.
Every frame was checked by eye, at both sizes.

Defects found and fixed:

- **`--follow K` past the team drew garbage.** The first set asked for
  scientist 2 of a two-scientist recording; the eye had no position and
  kept the isometric pose under a perspective projection (a flat gray
  ceiling over dark ground). First person now rides the first scientist,
  as the follow camera falls back to the team. Test:
  `a_focus_past_the_team_rides_the_first_scientist`.
- **The view flipped 180 degrees in one frame** when the scientist turned
  back on its path (art_thaw from tick 6180, gather then walk home: the
  view cut from a cliff to the station between two frames). The heading
  was a weighted mean of past headings, which jumps when they are
  opposite. It turned at most 270 degrees a world second, and since the
  eased turn (2026-10-05) at most 110 with easing. Test:
  `turning_back_turns_the_view_round_smoothly`. After the fix the largest
  frame-to-frame change in the clip is during that turn (mean absolute
  change 44 of 255 at 240x135 against 76 for the cut).
- **The eye passed through a teammate** walking into the seat's
  scientist: frames filled with the inside of a yellow suit. A scientist
  within 4.5 units of the eye is now hidden while it is. Test:
  `a_teammate_walking_into_the_eye_is_not_drawn_from_inside`.
- **The opening frame was the dome's glass.** At the start of an episode
  every scientist stands at the station center, drawn on the station's
  apron, with no heading yet, so the eye looked toward the middle of the
  map, through the dome a few units away; the web `?camera=ego` page
  opened on it. Before a scientist has walked it now looks out from the
  station through its apron stand, and idling, waiting or working at the
  station from beside it no longer turns the eye to the station center.
  Test: `a_scientist_that_has_not_moved_looks_out_from_the_station`.
- **Snow flakes near the lens** could draw as long streaks. No flake falls
  within 10 units of the eye, fading in to 24. Test:
  `first_person_snow_clears_the_lens_and_fades_in`.
- **The web page read the art before it was fetched** in first person:
  `fit_ego_camera` placed the eye on the drawn ground, which reads the
  baked landform patches, from the first frame; the web check counted 10
  "not fetched" errors in both WebGPU and WebGL2 (the isometric cameras
  had none). It now runs once the world is ready.

Judges (Bedrock only, through `trailer/tools/judge.py`; spend about $0.24
of the $2 cap):

- Claude Opus 5.5 critiqued the stock and low-sun 1920x1080 sheets twice,
  before and after the fixes. It found no void, clear color or sky below
  the horizon. Its other points, checked against the frames:
  - A "hidden body's own shadow" on the lake at tick 1900 (low sun):
    not the own body. Kepler stands beside the seat's scientist there (the
    follow view shows both); the own body casts nothing. After the
    teammate fix the shadows left are a crystal cluster and a pole.
  - The fauna frame's near trees and an orange ring on a hillside: trumpet
    trees beside the scientist, and the fauna danger ring draped on the
    slope behind them. Not clipping.
  - The pacing frame's flat red slab at low sun: the station's red alarm
    ring (integrity 0), the same decal the isometric cameras draw.
  - Low sun crushes the foreground: the stock rig at a 9 degree sun, the
    same in every camera; not first-person specific.
  - The sawtooth horizon and the "stamped" figure-8 dirt patches, and the
    regular ring crests: see Limits. Two attempts at the ring (more rows,
    three rays per edge segment) did not remove the teeth, which come from
    the snow and rock weights on long ring triangles, and were reverted.
- Amazon Nova 2 Lite on the 12 second walking clip (art_thaw from tick
  6180, scientist 1, 960x540): no jitter, a natural bob, no popping.
  It gave the clip before the heading fix the same scores, missing the
  180 degree cut, so it is not a reliable motion check here; the frame
  difference measure above and the frames by eye are.

Measured:

- `ego_void_check.sh`: EGO_VOID_OK on 208 frames (13 eyes, 8 headings, two
  worlds), run inside the gate. The look sheets were checked by eye.
- Frame time (`--frame-stats 15`, 1920x1080, Radeon 8060S, Vulkan): at eye
  level on the terrain's west edge looking east across the map, mean
  5.24 ms (p99 12.3); on the east edge looking west, 5.69 ms (p99 11.4);
  riding scientist 1 of art_thaw, 6.29 ms (p99 12.8). All under 16.7 ms.
  A seat capture does not play, so it gives no frame statistics.
- Web check (`trunk build --release`, `tools/viewer/web_check.py ...
  --query camera=ego`): WebGPU and WebGL2 load, fetch the art and build
  the views with 0 failures after the fix; both screenshots show the
  opening first-person frame.
- Determinism (`CAMERA=all determinism_check.sh`): both clips byte-equal
  frame by frame (450 and 300 frames), all eight stills byte-identical
  over three runs.
- Native pixel tests with this viewer: `tools/pixel/test_null_pair_export.py`
  passed except the Ego Gather pair, which passes since "Own work in first
  person"; `test_replay_session.py -k hidden_route_change_keeps` 2 passed.
- `tools/viewer/check_viewer.sh` with `THAW_EGO_VOID_CHECK`: GATE_OK (368
  tests, 2 ignored).

Found, not first-person: at 640x480 the replay HUD's wildlife chip
overlaps the station integrity title (the follow camera too).

## Own work in first person

The coordinator decision of 2026-10-02: an Ego dataset has to see the
effects of the seat's own actions. With the body hidden there was nothing
at eye level for a Gather, so the counterfactual Gather pair had no pixel
difference and the exporter refused it. Built:

- **Beats at the work site** (`fx/beats.rs`, `play_beats`): for the eye's
  own scientist in first person, every beat (gather, deposit, process,
  repel; build and repair have none) starts at the view-model's tool tip
  and lands at the work: the node's contact for a gather, the station's
  door or condenser stack for a deposit or process at the station, a point
  10 units ahead on the ground for a deposit elsewhere, and the creature's
  side toward the eye for a repel. The effects are the isometric ones (the
  gather's amber sparks and dust, the cargo arc and ice ring, the ice pulse
  and its sparks, the stack's puff and window boost) at 0.6 of their
  isometric size; the own gather's sparks play from the beat at its impact
  with about half the isometric reach (`gather_bursts` leaves the eye's own
  scientist out, so they play once).
- **The view-model** (`ego.rs`, `spawn_view_model`, `pose_view_model`): a
  sleeve in the suit's role enamel (surveyor yellow, engineer red,
  biologist green, from the suit models), a graphite cuff and glove, and
  for a gather or repel an alloy tool with a ceramic head and a tip that
  flashes at the impact (the node's lane color, ice for a repel). It is a
  child of the camera, 4.2 units ahead, resting in the lower right as a
  fraction of the frame, and drawn in the world, so world-only captures
  show it. Its pose is a function of the beat's progress: it rises over the
  first fifth, winds back to the impact, strikes and holds, settles and
  sinks out over the last fifth. A repel turns the tool up to 52 degrees
  toward its creature (the pulse leaves along it) and a gather up to 26
  toward its node. It shows only in first person while a work beat plays
  with the scientist standing at it (not idle, not walking, not at
  playback too fast for effects, not for a repel with no creature in
  view), and only for the eye's own scientist under the seat's action-cue
  rule. It is spawned the first time the camera is in first person, so an
  isometric run has no extra entity or asset (an earlier version spawned
  it at start and shifted the HUD's draw order by a few levels).
- **Facing and looking at the work** (`ego.rs`, `raw_heading`,
  `beat_site`, `work_look`, `eye_look`): while a beat plays and the scientist stands,
  the eye turns toward the work (the node's public contact point, the
  station's door or stack anchor, the nearest creature in its zone that
  the view shows) at the usual turn rate, and holds that heading after.
  The pitch eases from 8 degrees toward the work over 0.2 seconds at the
  ends of a run of beats: down to 30 degrees at a node, up to 6 above the
  horizon at the stack, up to 55 for a creature overhead. The turn rate is
  in world seconds, so at the 2 ticks a second of a dataset episode the
  eye has turned to the work within three ticks. The minimap's heading
  arrow is the same function.
- **Honesty**: all of it reads the seat's own frames up to the playhead
  (its beats, its action target, its map, the creatures its frame holds and
  its fog shows) and public layout (node contact points, station anchors).
  A repel aims only at a creature the view's fog shows.

Verification, 2026-10-02 (release viewer from this branch, headless mutter
`WAYLAND_DISPLAY=thaw-ego-vm`; frames, sheets and judge answers in
`~/Documents/scratch/thaw-ego-logs/vm/`, not in git):

- Unit tests: the eye turns to face the node it gathers from (a right
  angle in 20 ticks at 60 a second, by the next tick at 2 a second), holds
  it after the beat, and a walk overrides the work; the eye looks down at
  the work and back, and frames after the playhead do not move it; the
  view-model shows only in first person while a beat plays with the
  scientist standing (not before, after, while walking, or in the follow
  or scene camera); its pose rises, strikes and sinks as a function of
  progress; in first person a gather's sparks fly round the node, once,
  and a deposit leaves from the view-model's tool tip and lands ahead of
  the eye. `check_viewer.sh` with the void check: GATE_OK (374 tests, 2
  ignored), EGO_VOID_OK on 208 frames.
- The Ego Gather pair is a strict pass: the expected-failure mark is gone
  and the case asserts the first pixel difference at or after the view
  change. It comes at tick 3, the view-change tick (the tool tip rising
  into the frame); tick 4 adds the eye's first turn. Native run with
  `THAW_SIM_BINARY` and `THAW_VIEWER_BINARY`:
  `tools/pixel/test_null_pair_export.py` 20 passed;
  `tools/seat/test_replay_session.py -k hidden_route_change_keeps` 2
  passed (follow and first person, equal pixels for both worlds). The
  source run of the pair test sometimes ends at tick 25 instead of 24 under
  load (the late-landing action gap in CONTRIBUTING.md); a rerun passes.
- Isometric unchanged: follow stills at a gather, a process and two
  repels, the paper's repel frame, full, scene, seat and seat play at
  1440x860 are byte-identical to the viewer built from the previous commit.
- Determinism: `CAMERA=ego determinism_check.sh` passed (the 10 second clip,
  which holds a process beat, byte-equal over 300 frames; four stills
  byte-identical over three runs). A gather, a process and a repel still
  are byte-identical after 20, 60 and 120 warm-up frames.
- Looked at: sequences at 640x480 of a gather (art_pacing, scientist 0,
  ticks 55 to 90), a process and a deposit at the station (ticks 200 to
  246), and repels at a leviathan over the station (art_repel, scientist 0,
  ticks 50 to 92; scientist 1, ticks 101 to 650), and stills at 1920x1080
  and 640x480 of a gather (tick 78), a process (tick 222) and a repel
  (ticks 63 and 92). Found and fixed on the way: facing the station's
  middle from the apron filled the frame with the dome (now the door or
  stack); a leviathan overhead was above the frame (the repel's pitch
  limit); a repel waved the tool at nothing after its creature left (now
  hidden); the repel tool pointed into the screen and the pulse came from
  behind the glove (now aimed).
- Claude Opus 5.5 on Bedrock (`trailer/tools/judge.py --model opus`, two
  passes, about $0.10): the gather reads clearly (sparks, steam, node,
  tool); the repel pulse leaving the tool reads; it called the process cue
  weak, the sleeve pipe-like and the leviathan's underside torn (see
  Limits). Its "second tool" in a repel frame is a station lamp post, and
  its "smoke orbs" are the stack's puffs.

## Eye-level look, 2026-10-03

The coordinator's review of the void-check sheets found four problems: the
far ring's crest read as a regular sawtooth, the open field read as plain
snow at eye level, at the station the eye stood against the tanks, and the
sky was a flat blue-grey. What changed is described in "How it works" (the
far ring, the eye-level ground, the eye's station clearance, the sky);
in short:

- The horizon is 26 massifs at uneven bearings and distances over a back
  wall that varies round the map, with fractal foothills, in place of three
  ridged wave trains. The ring's quads split along the diagonal whose ends
  are closer in height.
- Sastrugi, drifts, boulders, talus, ice plates and foothill tors, in the
  terrain's own frozen material, over the open field, first person only.
- The eye keeps 24 units from the station's parts and 12 from its hab.
- A horizon band warmer on the sun's side, thin cirrus, and a copper
  aureole round the red dwarf.

Verification (release viewer from this branch, headless mutter
`WAYLAND_DISPLAY=thaw-ego-look`; frames, sheets and judge answers in
`~/Documents/scratch/thaw-ego-logs/look/`, not in git):

- `ego_void_check.sh` with `SHEET=1`: EGO_VOID_OK on 208 frames before and
  after; all 14 look sheets checked by eye before and after. The sawtooth
  crest and the regular foothill scallops at the map edge are gone; the
  open field between zones carries rocks, plates and soft drifts.
- `ego_review.sh`: 48 frames and four sheets checked by eye; none of its
  six positions faces the sun, and the apron frame (the pacing fixture,
  scientist 1, 43 units from the station's middle) was already clear and
  is unchanged, with the dome 23 units away. In the void check the eye in
  the middle of the station now looks past the tanks and the hut from 24
  units. Probes facing the sun (`--ego-at 0.5,0.5,215` at the review's
  9 degree sun, and pitched 25 degrees up at the stock sun) show the disk
  with its copper limb inside the aureole over the warm horizon band.
- Isometric unchanged: follow, scene, seat, seat play and the fauna follow
  stills at 1440x860 are byte-identical to the previous build except under
  the HUD's glass in two corners, where the ring shows through (largest
  channel difference 9 of 255); world-only follow is byte-identical and a
  world-only seat still differs in 27 pixels. The full camera differs in
  its far corners (the new ring); it holds 12 of 12 pass-band checks before
  and after (`measure_targets.py --camera full`, identical numbers), and
  the world-only seat still holds the same 7 of 12 against `seat_1040`.
  The eye-level detail is spawned only on first entering first person (an
  earlier version spawned it at the start and shifted the HUD's draw
  order).
- Determinism: `CAMERA=ego determinism_check.sh` passed (the 10 second
  clip byte-equal over 300 frames, four stills byte-identical over three
  runs).
- Tests: the station solids cover every part of the station model over 3
  units tall; every point round the station ends clear of every part and a
  clear point does not move; the eye-level detail and the ring are
  identical for two worlds that differ only in hidden truth; the detail
  shows only in first person; the horizon's crest height ranges over more
  than 80 units with unevenly spaced peaks; the aureole is copper and fades
  outward, and cirrus covers part of the sky above the horizon and none
  below it.
- Claude Opus 5.5 on Bedrock (`trailer/tools/judge.py --model opus`, about
  $0.21), pairwise on a 16-tile contact sheet before and after, in both
  orders: the new build won realism and appeal in both. It named the soft
  layered ranges in place of the sawtooth band, the rocks and ridges on the
  open field, the unblocked station view and the warmer sky. Its remaining
  points: the probe eye exactly on the terrain edge (unreachable) shows
  straight route-bed strips meeting the seam; the stock sun's disk is above
  the frame (it shows at a low sun or looking up); the cirrus is faint.

## Near field at eye level, 2026-10-04

What changes for a viewer, in first person only (every isometric frame is
unchanged):

- **The ground inside a zone has small things on it.** Pebbles, stones and
  scree a few centimeters to about a third of a meter across, thin ice
  plates on the ice sheet and vent crust at the vents, frost patches on
  cold ground, dark meltwater pools in the warm biomes and on a thawing ice
  sheet, and boot prints along the routes. Before, the eye looked down on a
  smooth smear of terrain texture right at its feet. The stones carry a
  finer CC0 surface (ambientCG Rock030 at 512 px, baked by
  `tools/viewer/build_near_surfaces.py`, "First-person near surfaces" in
  `tools/viewer/MATERIALS.md`) than the terrain's 256 px layers.
- **Crystals stand at a person's scale.** The cryo outcrop and the crystal
  clusters draw at 0.65 of their isometric size in first person
  (`iso_eye_ground::EyeScale`, about their foot): the outcrop stands chest
  high to the eye instead of a scientist tall at arm's length. The
  isometric cameras keep the exaggerated size they need to read from far.
- **The eye no longer sits inside a leviathan.** The eye keeps 48 units on
  the ground from any leviathan the view can see (`clear_of_creatures`,
  beside `clear_of_station`), so a scientist repelling one under its hull
  sees the animal with its wings from below instead of a hull wall cut by
  the near plane. Any other creature the eye stands inside (a grazer within
  9 units, a stalker within 8) is not drawn while it is, as teammates were
  already (`clear_eye_of_actors`, which replaces `clear_eye_of_scientists`).
- **The eye no longer sits inside a built structure.** A builder stands
  where it builds, so its eye was inside the field station or relay it had
  just raised. The eye now keeps 4 units past the half width of any built
  structure the view draws (`clear_of_structures`; the field station's hub
  4.9 units and the relay's pylon 2.8 at their stock scale, a pack's model
  taken as the hub's size times its scale), moved out by the least
  distance, as `clear_of_station` does for the station.

How to see it: any first-person view, for example

```
thaw-viewer --seat-capture target/play-captures/conflicting_reports/seat.jsonl \
    --at-tick 50 --camera ego --world-only
```

Seat honesty: the stones, crust and boot prints are a function of the
public map only (a fixed hash grid in each zone, off the station and the
routes' treads, with no clearance round the nodes, so the scatter never
marks a node the view has not seen; a test moves every node and finds the
same near field), and a zone's set shows only while the view knows the zone,
the rule `update_dressing` uses. Frost and meltwater follow the zone's thaw
only while the zone is in view: a remembered zone keeps its frost and shows
no meltwater. A test checks the near field is identical for two worlds that
differ only in hidden truth, and `iso_eye_ground.rs` and `iso_eye_zone.rs`
are in the seat's no-spectator-reads list. The leviathan push reads only a
leviathan the view draws (with fog, the frame's own position and never a
hidden one), and the structure push only a structure the view draws (by
the rule `presentation::update_sites` draws by, now shared as
`structure_shown`).

Metric: the mean high-pass luminance energy (the absolute difference from
a 3 px blur) over the lower left of the frame, where the near ground is
clear of the view model, on four world-only first-person stills of the
recorded play missions (1280x720):

| Still | Before | After |
|---|---|---|
| First supply, tick 50 | 3.27 | 4.33 |
| Changing habitat, tick 50 | 3.79 | 4.25 |
| Conflicting reports, tick 50 | 3.57 | 4.57 |
| Field emergency, tick 475 | 0.99 | 1.50 |

The before and after stills are `docs/play/shots/eye-level.jpg`.

Verification (release viewer from `feat/eye-level` after the review
fixes, rebased on main 2fddf7761, headless mutter
`WAYLAND_DISPLAY=thaw-eye-level`):

- `check_viewer.sh` with the void check: GATE_OK, 466 tests passed,
  EGO_VOID_OK on 208 frames.
- `ab_merge.sh feat/eye-level eye_level_3` against main 2fddf7761: 46 of
  48 on both sides (full 12, follow 12, seat 3244 10, seat 1040 12). The
  world-only frames are byte-identical except the mirrored seat 3244
  render (one pixel, one level in the earlier run); frames with the HUD
  differ only under the replay scrubber's glass in the bottom left, by at
  most 9 of 255 levels.
- `CAMERA=all determinism_check.sh`: passed; all three clips byte-equal
  and every still identical over three runs (fig5b within 1 byte). An
  earlier run on the first build had one isometric still differ once each
  time (the bloom flake the script describes, in lit windows and bright
  HUD pixels, at most 17 levels).
- Frame time (`--frame-stats 10`, art_thaw from tick 6180, scientist 1,
  first person, on a machine shared with six builds): mean 15.4 and 15.6
  ms against main's 17.5 and 36.8 on the first build; the noise is larger
  than any cost.

Limits:

- The near field draws only inside the zones (out to 1.05 of a region's
  radius); the open field between zones keeps the larger forms of
  "Eye-level look". A piece is skipped where the ground differs with which
  zones are known: every stone's foot, and every vertex of a mark or a
  crust plate, must stand where the ground is drawn within 0.25 units
  whether the zone is known alone, with any one other zone, or with every
  zone (a test checks each foot and each mark vertex against the all-known
  ground), so a seam can leave a bare strip. Sets of two or more other
  known zones are not checked; on the sample map every such set was found
  within tolerance, but other maps carry no guarantee.
- Pebbles may lie under a node's model; with no clearance round the nodes
  a few poke through its base.
- Cold or warm palette is chosen from the public layout (the warm ochre
  reach of vent, moss and camp zones), not the drawn splat, so a stone near
  that edge can carry a snow cap on ochre ground or none on snow.
- A remembered zone that the view last saw thawed shows frost again; the
  frame's thaw for a zone out of view is not the view's to read.
- The scaled outcrop moves its seam about 1.3 units toward its foot; the
  gather beam and the eye's work heading still aim at the isometric seam
  (about 3 degrees at a 25 unit stand).
- The leviathan push moves the eye up to 48 units from the scientist's own
  spot while one is close, and it appears or leaves with the animal (a
  fog reveal can move the eye in one frame). Grazers and stalkers are
  hidden rather than pushed past, so one walking through the eye blinks
  out for that moment.

# Visual work playbook

How the viewer's look went from a research viewer to a game-like frame in three
days (29 September to 1 October 2026), how to keep improving it, and how to add
visuals for new Thaw content so they fit the world. The
[game-look handoff](ART_HANDOFF_2026_10_01.md) records the current state and
the open work; this document is the method.

It is written so an agent that has never seen the sprint can follow it step by
step. Where a step needs judgment, it says what evidence to collect and what
rule decides.

## Contents

1. What worked: the learnings
2. Terms and prerequisites
3. The loop, step by step
4. Commands and tools
5. Rules that keep the work honest
6. Adding visuals for new content (for Thaw extenders)
7. Known gaps in the viewer's extension points
8. Traps we hit

## 1. What worked: the learnings

Ranked by how much each moved the frame.

1. **A target frame per camera, approved by the owner, before any art work.**
   We painted over real captures of the four review cameras with an image model
   (`docs/reboot/art_shots/game_look_targets/`), showed the owner several
   directions, and locked one. Every later decision compared against those
   frames. Taste came from the approved target, not from the agent. Before
   this, about half of 160 art trials were rejected because nobody could say
   what "better" meant.
2. **Measure, do not eyeball.** The art bible's pass band
   (`tools/viewer/art_bible/measure_targets.py`) scores a frame against
   its target on 12 numbers per camera: 9 whole-frame numbers (L* p95 and p50,
   key contrast, light share, mean saturation, warm/cool balance, cool weight,
   cool light share, clipping) and 3 for the center of the frame (p95, light
   share, cool weight). A change ships only if no camera loses a check. This
   stopped the most common failure: a change that looks better in one crop and
   quietly breaks another camera. The pre-sprint frames pass 19 of 48; the
   final build passes 46.
3. **Independent judges at each checkpoint.** Fresh agents that did not build
   the work compared each camera against its target and the previous
   checkpoint, cited numbers, ranked fixes and routed each to the owning track.
   Builders overrate their own frames; judges found the veil glare, the
   scribbled vent cracks, the green ice and the lime suits that builders had
   passed.
4. **Lighting and grade first.** The single biggest jump came from HDR, bloom,
   a tonemapper, a warm key with a cool fill, and an exposure calibrated to the
   target. It changes every pixel; a new asset changes a few percent of them.
   Do structure and light before surface detail.
5. **One owner per coupled system.** Sun, fill, sky, exposure, tonemap, fog and
   grade belong to one track (look). Terrain material, assets, landforms,
   effects, HUD and audio are separate tracks that work in parallel because
   they touch disjoint files.
6. **A/B every change, both sides built fresh.** `tools/viewer/ab_merge.sh`
   builds the integration tip (A) and the tip plus the candidate (B), captures
   both with the same shotset, and prints hits per camera. Read the numbers
   from its output file, never from memory.
7. **Measure the combined tip after merging a batch.** Changes that pass alone
   often stack across a band edge. It happened six times in this sprint (a
   warmer key plus orange fungus plus an ice fix pushed the full map's balance
   over its limit). Merge, gate, measure, then push.
8. **Fix the cause, not the number.** Several misses looked like light problems
   and were content: the blue in lit snow came from the shadow tint leaking
   onto lit faces; the follow camera's "dark snow" was half building shadow;
   a whole-frame darkening was an animation bug throwing suit parts into the
   sky. Isolate before tuning: measure fixed pixel sets, render layer masks,
   turn one system off.
9. **Deterministic captures.** Screenshots and clips use a fixed capture clock
   and single-threaded schedules, so two runs give the same pixels; without
   it, an A/B measures noise. `tools/viewer/determinism_check.sh` proves it.
   HUD galleries run on real time, and `gallery_still_check.sh` covers them.
10. **Logged exceptions, not silent trades.** When a visible defect could only
    be fixed at the cost of one check (the green seat dome, a grey steam blob),
    the coordinator decided, logged the reason, and owned the recovery.

## 2. Terms and prerequisites

### Terms

- **Integration branch:** `reboot/manifesto` (the default of `THAW_LOOK_BASE`
  in `ab_merge.sh`).
- **Track:** a short name for the area you change. One of: look (`look.ron`,
  lights, grade, fog, exposure), terrain (terrain material and shaders),
  assets (meshes and their materials), landform (terrain shape), vfx (`fx/`),
  hud (`ui/`, `seat/`), audio. Use it in your branch name: `wip/look-<track>`
  or `wip/<track>-<topic>`.
- **Coordinator:** the agent or person who merges into the integration branch.
  If your task does not name you as coordinator, you are not one: stop after
  step 6, push your branch, and report to the owner with the step 5 numbers.
  Never merge into `reboot/manifesto` yourself. Update `docs/reboot/STATUS.md`
  only as `CONTRIBUTING.md` says.
- **Watched check:** a pass-band check close to its limit. In
  `measure_<camera>.txt`, each line shows `cand`, `target` and a band:
  - `(abs N)`: the margin is `N - |cand - target|`;
  - `(ratio (lo, hi))`: the margin is the distance from `cand / target` to the
    nearer of `lo` and `hi`;
  - `(max M)`: the margin is `M - cand`.

  A check is watched when its margin is under 10 percent of the band width
  (for example `abs 4` with `|cand - target|` above 3.6).
- **Shared folder:** `$THAW_LOOK_SHARED`, where A/B binaries, A/B captures and
  checkpoints go. On the owner's workstation it is
  `~/Documents/scratch/thaw-look-shared` (both scripts default to
  `thaw-look-shared` beside the repository checkout). It holds `targets/` (the
  approved frames as PNG), `captures/` (the pre-sprint base set),
  `checkpoints/` and `ab/`. On another machine, create it:

  ```
  mkdir -p "$THAW_LOOK_SHARED"/{targets,captures,checkpoints,ab}
  for f in docs/reboot/art_shots/game_look_targets/*.jpg; do
    magick "$f" "$THAW_LOOK_SHARED/targets/$(basename "$f" .jpg).png"; done
  ```

  and copy a baseline shotset into `captures/`. Without them shotset skips the
  compare sheets but still scores the pass band.

### Prerequisites

Check once per machine:

```
for t in uv magick ffmpeg trunk chromium-browser; do command -v $t || echo MISSING $t; done
rustup target list --installed | grep wasm32 || echo MISSING wasm32 target
```

- `uv` (measurement scripts), ImageMagick 7 (`magick`), `ffmpeg` built with
  libsvtav1 (clips; `--no-clip` skips it), `trunk` and `chromium-browser`
  (web checks only), `rustup target add wasm32-unknown-unknown` (the gate),
  the repo `.venv` from `requirements-dev.txt` (fixtures and some tools), and a
  machine with a working GPU: captures render offscreen but still need one.
- Blender 5.2.1, for meshes and portraits only. On the owner's workstation it
  is at `~/.local/opt/blender-5.2.1-linux-x64/blender`, which
  `tools/viewer/blender_path.py` finds. Elsewhere, unpack the Linux x64 5.2.1
  tarball from blender.org into `~/.local/opt/` or set `THAW_BLENDER`.
- Native viewer builds need the wayland, alsa, xkbcommon and X11 development
  files. The owner's workstation lacks the wayland ones and uses stub
  `.pc` files: if `~/thaw-art-pkgconfig` exists, export
  `PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig`; otherwise install
  the real packages (`wayland-devel alsa-lib-devel libxkbcommon-devel
  libX11-devel`, or the apt equivalents).
- On the owner's workstation the system Python and some virtual environments
  have numpy 1.26 on Python 3.14, which silently miscomputes large-array math.
  Run measurement scripts through uv as shown in section 4.

### Time and disk

A cold release viewer build takes many minutes, a `--no-clip --no-hud`
shotset several minutes, an A/B tens of minutes, and the two web bundles 10
minutes warm and 15 to 25 minutes cold. Run anything over a minute detached
(`setsid nohup CMD > LOG 2>&1 &`, or your harness's background job) and poll
the log; do not run it in the foreground of a tool call that has a timeout.
Each cargo target dir needs several GB of free disk.

## 3. The loop, step by step

Follow these steps in order for any visual change. Each step names the check
that must pass before moving on.

### Step 0. Name the goal

Load the `thaw-art-bible` skill, or, without a skill tool, read
`tools/viewer/art_bible/README.md` in full (sections 4 palette, 5 light
rig, 7 scale, 8 motion, 12 ban list, 13 rubric are cited below). Open the four
target frames in `docs/reboot/art_shots/game_look_targets/` (`full.jpg`,
`follow_s0.jpg`, `seat_3244.jpg`, `seat_1040.jpg`) next to a current capture.

Write down which camera, and which bible token or pass-band check, the change
targets. An owner request counts as the goal even when no automated check
measures it (for example "lower the station window glow"): name the token it
touches (here `window.lit` in section 4) and measure it yourself with
`judge_stats.py --crop X,Y,W,H` over the affected pixels in base and
candidate. If the request would push a token outside the bible's stated range
(for example window emissive below twice the bloom threshold), make the
change, report the conflict with numbers, and let the owner decide.

### Step 1. Set up an isolated workspace

```
git fetch origin
git worktree add ../thaw-<track> -b wip/look-<track> origin/reboot/manifesto
cd ../thaw-<track>
git config core.hooksPath .cargo-husky/hooks
ls tools/viewer/check_viewer.sh tools/viewer/ab_merge.sh
```

If either script is missing, your base predates this playbook; stop and ask
which branch to base on.

One worktree and one cargo target dir per agent. Never share a target dir
between agents: two builds in one target fight over its lock and can leave
half-written artifacts that a later build silently reuses.

Coding agents usually do not keep `export` or `cd` between commands. Write
your environment to a file once and source it at the start of every command:

```
cat > .thaw-env <<EOF
export CARGO_TARGET_DIR=$PWD/../thaw-targets/<track>
export THAW_LOOK_SHARED=~/Documents/scratch/thaw-look-shared
export PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig   # owner's workstation only
EOF
source .thaw-env && <command>
```

### Step 2. Capture the baseline

```
source .thaw-env && (cd thaw-viewer && cargo build --release)
source .thaw-env && ls -l $CARGO_TARGET_DIR/release/thaw-viewer
source .thaw-env && tools/viewer/shotset.sh $CARGO_TARGET_DIR/release/thaw-viewer $SCRATCH/base_$(date +%s) --no-clip --no-hud
```

Use a fresh output directory each run (here under your scratch folder), never
a fixed shared path. Confirm the binary's time is after your build. Read
`measure_full.txt`, `measure_follow_s0.txt`, `measure_seat_1040.txt` and
`measure_seat_3244.txt` in the output, and list the watched checks: those are
the ones your change is most likely to break.

### Step 3. Make the smallest change that targets the goal

Prefer, in order: a `thaw-viewer/assets/look.ron` value, a material or token
value, then code. Change one system per commit. Use per-camera overrides
(`camera.scene_*`, `camera.follow_exposure_ev`, `camera.full_sun_color`) for
camera-specific problems rather than moving the shared rig.

Every `look.ron` field is documented in `thaw-viewer/src/look.rs`; grep the
field name there and in `thaw-viewer/src/` before changing it. Example: the
station window glow is `emissive.materials` (material `station_windows`), the
warm light it casts on the ground is `point_lights.station`, and the Process
beat brightens the windows further in `fx/station.rs`.

Fast look loop: `THAW_LOOK_FILE=$PWD/my_look.ron` makes any native build read
that file (a debug build also hot-reloads it every quarter second), and it
works for one-shot screenshots too:
`THAW_LOOK_FILE=$PWD/my_look.ron tools/viewer/shotset.sh <release bin> OUT --no-clip --no-hud`.
Set it on one command line only, never with `export`, and never in
`.thaw-env`: captures read `THAW_LOOK_FILE` and `THAW_LOOK_PRESET`, so an
exported value makes both sides of an A/B use the same look. Release builds
otherwise use the copy compiled in: commit the edit to
`thaw-viewer/assets/look.ron` and rebuild before the A/B.

Fast mesh loop: `--asset-override DIR` replaces any file that already has an
`ART` row (for example `DIR/mesh/thaw_grazer.glb`) without rebuilding. A new
file needs its row and a rebuild first. For live editing of GLBs, textures and
shaders, build with `cargo run --features dev-assets` (native only).

### Step 4. Gate the code

```
source .thaw-env && tools/viewer/check_viewer.sh
```

It runs, in `thaw-viewer/`: `cargo fmt --check`, native
`cargo clippy -- -D warnings`, wasm32 `cargo clippy --target
wasm32-unknown-unknown -- -D warnings`, and `cargo test`. It is stricter than
CI on purpose: CI only runs `cargo check` for wasm32, and a native-only import
or a cfg slip breaks the web build silently. Do not commit unless it prints
`GATE_OK`. Do not pipe it through `tail`; that hides the exit status. CI uses
the current stable Rust with no pinned version, so run `rustup update stable`
first if CI flags something your run did not.

### Step 5. A/B against the integration tip

`ab_merge.sh` measures your pushed branch, not your working tree. Commit, then
`git push -u origin wip/look-<track>`, and check that `git rev-parse HEAD`
equals `git rev-parse origin/wip/look-<track>`. Then, detached:

```
date -Is > $SCRATCH/ab_start
source .thaw-env && setsid nohup tools/viewer/ab_merge.sh wip/look-<track> <track>_$(git rev-parse --short HEAD) > $SCRATCH/ab.out 2>&1 &
```

Pass the branch without `origin/`. Use a new label for every run (the commit
hash in the label does that). The script pins both revisions at the start,
builds A and then B in one A/B worktree and target dir per branch
(`../thaw-ab-<suffix>`, `../thaw-ab-targets/<suffix>`), stops with
`BUILD FAILED` or `MERGE CONFLICT` instead of measuring a stale binary,
captures both sides, prints hits per camera, and runs the framing guard. Do
not run two A/Bs of the same branch at once.

When it finishes, before reporting:

- quote the `== A` and `== B` blocks from
  `$THAW_LOOK_SHARED/ab/<label>.summary`;
- check `ls -l --time-style=full-iso $THAW_LOOK_SHARED/ab_<label>_A.bin
  $THAW_LOOK_SHARED/ab_<label>_B.bin` against `$SCRATCH/ab_start`;
- `grep FAILED $THAW_LOOK_SHARED/ab/<label>.A.log $THAW_LOOK_SHARED/ab/<label>.B.log`:
  any hit voids the run;
- list every watched check that moved toward its limit, with numbers.

Accept rule: no camera may lose a check. If a visible defect can only be fixed
at the cost of one check, report it as a proposed exception with the numbers
and let the coordinator or owner decide.

### Step 6. Look at the frames

Numbers pass bad pictures (a veil glare passed every check). Open
`$THAW_LOOK_SHARED/ab/<label>/B/<camera>_world.png` at full size and
`<camera>_900.png`, and compare them with the A frames and the target. Check
for the bible's ban list (section 12): haze veils, scribbles or noise as
detail, outlines, orange washes, style mixing, grey or green snow.

### Step 7. Check the web build when needed

Run this after any change to `main.rs`, the app schedule or asset loading,
and after adding any `ART` row (the web build fetches assets over HTTP and a
missing one fails only there):

```
source .thaw-env && (cd thaw-viewer && trunk build --release)
uv run --no-project --with websocket-client python tools/viewer/web_check.py thaw-viewer/dist $SCRATCH/web
```

Zero failed requests, exceptions and panics on both WebGPU and WebGL2.

### Step 8. Merge, then measure the combined tip (coordinator)

The coordinator merges verified rounds into the integration branch, runs the
gate, builds the tip and runs a shotset on it. If the combined tip lost a
check that no single round lost, find which pair stacked (compare each
round's watched checks) and assign the recovery before merging more work.

### Step 9. Checkpoint (coordinator)

At a checkpoint, capture everything (`shotset.sh` with clips, HUD states and
`--web DIST`), run `determinism_check.sh` on the same binary, and run the
judges (section 4). Route each judge fix to its track as a ranked list.

## 4. Commands and tools

All paths are from the repository root. The viewer is its own Cargo
workspace: run cargo commands inside `thaw-viewer/`. Python tools are not
executable files; always name the interpreter.

### Capture and measure

- `tools/viewer/shotset.sh BIN OUT [--no-clip] [--no-hud] [--jobs N]
  [--compare BEFORE_DIR [TARGET_DIR]] [--no-compare] [--framing-ref DIR]
  [--web DIST] [--asset-override DIR]`. Captures the four cameras at 1080p,
  900 px and world-only, the mirrored `seat_3244` frame, the biologist shots,
  the HUD state set and two clips, then scores each camera
  (`OUT/measure_<camera>.txt`) and builds `contact.png`. `--compare` needs an
  existing directory after it. `shotset.sh - OUT` re-scores an existing set.
- Pass band, one frame:
  `uv run --no-project --with 'numpy>=2.3' --with pillow python3
  tools/viewer/art_bible/measure_targets.py --check FRAME.png --camera
  CAM [--mirrored MIRROR.png]`. Prints `CAM: H/12`, one PASS or miss line per
  check, and the palette tokens. Tokens are printed for judgment only; they
  are not part of the 12 checks.
- `python3 tools/viewer/judge_stats.py CAND.png BEST.png [TARGET.png]
  [--crop X,Y,W,H]`: luminance, chroma, value groups, SSIM (it re-runs itself
  under uv when needed).
- `python3 tools/viewer/clip_metrics.py CLIP.log`: camera speed and jerk,
  actor distance from center, actor step per frame.
- `tools/viewer/determinism_check.sh BIN [OUT]`: three runs of four stills
  (full, seat, and the paper's Figures 5a and 5b) and two runs of a 15 s clip.
  Stills may differ in at most 16 decoded bytes; a clip frame may have at most
  16 pixels that moved more than 8 levels, because Bevy 0.19.1's bloom lands
  in one of two states per process about one run in fifteen.
- `tools/viewer/gallery_still_check.sh BIN OUT`: HUD galleries at two wait
  lengths must match, and the followed scientist must not move.
- `uv run --no-project --with websocket-client python
  tools/viewer/web_check.py DIST OUT`: headless Chromium on the real GPU, both
  renderers.

### Build and gate

- `tools/viewer/check_viewer.sh`: the gate in step 4.
- `tools/viewer/ab_merge.sh BRANCH LABEL`: the A/B in step 5. Environment:
  `THAW_LOOK_BASE` (default `origin/reboot/manifesto`), `THAW_LOOK_SHARED`,
  `THAW_AB_ROOT`, `THAW_AB_TARGETS`, and optional `AB_BEFORE`/`AB_TARGET`
  compare directories.

### Viewer flags

- Replay: `--frames REC --at-tick N --paused --camera full|follow|scene
  --follow K --zoom Z`.
- Seat: `--seat-capture FILE --at-seq N [--seat-play]` (a capture watches by
  default and shows no command bar).
- Capture: `--screenshot OUT --screenshot-size WxH --wait-frames N`;
  `--clip OUT --clip-seconds S --clip-fps F --clip-speed T`; `--fx-shake S`.
- Captures only: `--world-only` (hides HUD and overlays, keeps the sun glare),
  `--sun-azimuth DEG --fill-azimuth DEG`.
- Other: `--asset-override DIR`, `--ui-gallery DIR`.
- Viewer environment: `THAW_LOOK_FILE`, `THAW_LOOK_PRESET`,
  `THAW_GALLERY_FRAMES`, `THAW_GALLERY_HUD_ONLY`. Tools environment:
  `THAW_BLENDER` (Blender path for `restyle_family.py` and `asset_sheet.py`).

### Judges

Run one fresh judge per camera (full, follow, each seat), one for the HUD
states and one for motion (the clips). Give each:

- the bible path and its rubric (section 13), the target frames, and the base,
  previous and current checkpoint frames (checkpoint sets are in
  `$THAW_LOOK_SHARED/checkpoints/<name>/`; use directories that have
  `measure_full.txt`, since `_det` directories are determinism runs);
- the measurement command, and an instruction to cite numbers for base,
  candidate and target;
- a fixed output: verdict against the base, distance to target, pass-band
  numbers, up to eight fixes ranked by visual impact and routed to one track
  each, and ban-list hits;
- every decision already made (logged exceptions, owner rulings), so they are
  not re-litigated.

Then write one fix list per track from the judges' output, blocking items
first. If you cannot start independent judges, say so and ask the owner or
coordinator to run them. Do not judge your own frames as a substitute.

## 5. Rules that keep the work honest

- **The fog contract.** A restricted seat must not gain any pixel, sound or UI
  from state it has not observed. Every renderer that reads replay state runs
  `.after(FogCompute)` and gates on `FogState::InView` or `fauna_hidden`. Add a
  test with each new renderer, next to the honesty tests in `fx/mod.rs`. A
  vent crack drawn at an unseen node was a real leak found this sprint.
- **Determinism.** Effects are functions of replay time (`FxClock`) and stable
  ids, never of wall time or a random draw. Use `fx::particles::hash` and
  `hash3` for variety. Inserting a random draw shifts every later draw and
  rearranges the world.
- **Sim untouched.** Visual work never changes the simulation or its timing.
- **Licenses.** Every file under `thaw-viewer/assets/` has a row in
  `thaw-viewer/assets/LICENSES.md`. The `art::registry` test fails when a file
  has no row and when a row names a missing file. CC0 first; CC-BY only with
  owner approval.
- **The paper boundary.** arXiv figures are refreshed from a checkpoint build
  with no text change, through the documented capture and determinism run.
- **Report what happened.** Quote logs, give before and after numbers, say
  when a check was skipped. A wrong number reported as fact cost hours once in
  this sprint.

## 6. Adding visuals for new content (for Thaw extenders)

You do not need to make the viewer extensible to add a creature, a resource, a
structure or an event. You need to know which hooks exist, follow the art
direction, and prove the result with the loop above. This section is the map.

### How content reaches the screen

1. The sim publishes spectator messages (`thaw-protocol/src/spectator.rs`): a
   header with the map, nodes and the fauna schedule, then frames with agents,
   nodes, zones, fauna, structures and events. Frame kinds are strings
   (`fauna_type`, `structure_type`, `terrain`, `resource_type`). The header's
   fauna schedule uses the `FaunaKind` enum in `thaw-protocol/src/types.rs`,
   so a new scheduled kind is a protocol change.
2. `thaw-viewer/src/adapter.rs` is the only place that knows both
   vocabularies. It turns sim names into viewer names (snake_case) and copies
   what the viewer uses into `thaw-viewer/src/replay.rs`. Fields it does not
   copy are dropped: a zone keeps only id, terrain, thaw level and biosphere
   activity; an event keeps kind, tick, zones, text and a few fauna fields.
3. Seat mode builds the same `Replay` from the seat's own messages
   (`thaw-viewer/src/seat/model.rs`), never from the spectator stream.
4. The 3D world is spawned in `art/iso_world.rs` and the site modules in
   `art/`; effects in `fx/`; the HUD in `ui/` and `seat/`; sound cues in
   `audio.rs`.

If your mechanic adds a field the viewer must draw, plan four edits: protocol
field, adapter mapping, replay struct field, and (for seats)
`seat/model.rs`.

### Art direction, in one paragraph

Stylized PBR. Cool blue-white snow and cerulean shadow, warm ochre ground,
warm lit rock, a cream and teal station with amber windows, role colors kept
saturated, one warm key from the upper left with a cool fill. Every new thing
uses the palette tokens in the bible (section 4), the scale chart (section 7:
one scientist is 1.82 m, about 18.6 viewer units), and the ban list. A new
animal or object should read as part of the same world at 900 px: similar
detail, similar material response, no outlines, no glow used as decoration.

### Recipe: a new fauna kind

1. **Mesh.**
   - Author the raw mesh with a Blender script like
     `tools/viewer/build_fauna_meshes.py` (the grazer), or take a CC0 model
     (license row required). Save the raw GLB outside `assets/`, for example
     `target/art/thaw_<kind>_raw.glb`.
   - In `tools/viewer/families/pbr.json`, add `scale_chart.<kind>`
     (`{"su": <length in scientist heights>, "measure": "length"}`; the grazer
     is 1.8) and an entry in the `assets` list:
     `{"name": "thaw_<kind>", "source": "target/art/thaw_<kind>_raw.glb",
     "family": "fauna", "chart": "<kind>", "game_scale": <the uniform scale
     iso_world.rs spawns it with>, "tri_budget": 6000}`, as `thaw_grazer` has.
   - Run `.venv/bin/python tools/viewer/restyle_family.py
     tools/viewer/families/pbr.json --out $SCRATCH/restyled --only thaw_<kind>
     --sheets $SCRATCH/sheets`. It applies the family palette, baked AO and
     scale (Blender 5.2.1). Review the contact sheet, then copy
     `$SCRATCH/restyled/mesh/thaw_<kind>.glb` into `thaw-viewer/assets/mesh/`.
   - Textures must be embedded PNG (JPEG drops the scene on small builds; a
     test enforces it). Y-up.
   - Rigs: keep the hierarchy with scale on the root. The viewer picks clips
     by GLB animation index, not by name (the stalker's are Attack=0, Idle=1,
     Walk=2; see `stalker_clips` in `spawn_world`). Build a
     `FaunaRigAnimation` for the new kind with its own index order and insert
     it in the spawn loop.
2. **Register.** One `ART` row in `thaw-viewer/src/asset_source.rs`, written
   as a literal `embedded://...` path (the ART test skips formatted paths, and
   a missing row then fails only on the web build). One row in
   `thaw-viewer/assets/LICENSES.md`: copy the `mesh/thaw_grazer.glb` row and
   edit it (File, Source as the build script, Author, License, date,
   Modifications as restyle, triangle count and bytes).
3. **Find every place a kind is named.** Run
   `grep -rn '"grazer"\|Grazer' thaw-viewer/src`. Each hit needs an arm for
   the new kind or an explicit decision to use the fallback. As of 1 October
   2026 they are:
   - `art/iso_world.rs`: the spawn tuple list next to
     `thaw_grazer.glb#Scene0`, `fauna_pose` (one arm per state the sim sends;
     the forager's is `foraging`), and height offsets in `update_world`;
   - `fx/decals.rs`: contact-shadow radius and `is_threat`;
   - `palette.rs`: `fauna_color_in`;
   - `hud.rs`: the legend and counts;
   - `fauna.rs`: `KINDS`, `shape_kind`, labels (unknown kinds draw as a grazer
     shape);
   - `art/beasts.rs` and `art/registry.rs`: the 2D overlay sprites
     `fauna/<kind>/<state>`, built from `art-src/` by
     `tools/viewer/build_atlas.py`;
   - `fauna_close_view.rs`: the portrait struct field, its `assets.load`, and
     a match arm before the `_ => &portraits.grazer` fallback;
   - `ui/assets.rs`: `UiIcon` for the HUD and toast icon; `ui/minimap.rs`
     tint; `timeline.rs` spawn icon; `seat/composer.rs` `FAUNA_TYPES`;
     `derived.rs` `fauna_in_view`;
   - `audio.rs` and `audio/bank.rs`: spawn events are matched on their text
     and fall back to the grazer cue, so a hostile animal would be announced
     as "Grazers sighted".
4. **Portrait.** Copy `tools/viewer/render_stalker_ridgeback_portrait.py`,
   point it at the new GLB, write `thaw-viewer/assets/ui/fauna_<kind>_close.png`
   (480x300, transparent), run it with Blender, and register it as
   `art!("assets/ui/fauna_<kind>_close.png" => "ui/fauna_<kind>_close.png",
   startup)` (startup files load before the view starts).
5. **Species ids in seats.** Spectator frames and recordings always name a
   forager `forager`. Seat observations name an authored forager by its
   species id (from the episode's `[[fauna.forager_species]]`), and
   `seat/model.rs` copies that string into `FaunaFrame.kind`. Map those ids to
   the mesh family there; do not change the adapter for this.
6. **Fog.** 3D fauna are hidden by id in `update_world` (`fog.fauna_hidden`);
   2D markers in `fauna.rs` and `art/beasts.rs`. Add a test next to the
   existing honesty tests (`fx/mod.rs` `honesty` module) that builds a seat
   frame with the new animal unseen and asserts no model, marker, shadow decal
   or cue appears.
7. **Prove it.** Record a fixture (below), run the loop including step 7 (new
   ART rows), and look at it at 900 px next to the stalker and grazer.

### Recipe: a new resource type

There is no generic node mesh today. A new resource needs:

- a site module like `art/iso_resource_site.rs`, gated on `FogState::InView`
  for its node, as `update_sites` there and `node_current` in
  `art/iso_geothermal_site.rs` do;
- a `node_contact` arm in `art/iso_effects.rs` (where scientists stand to
  work);
- the word and color hooks: `ui/words.rs::resource`, `palette::resource_lane`,
  `map.rs` icons, `fx/beats.rs` lanes, `art/actors.rs` cargo pips;
- if the resource should change the ground (like vents or moss),
  `art/regions.rs::biome_for` and the `Biome` enum, which drive terrain
  splats, dressing and lights; adding a biome touches several exhaustive
  matches.

Then the fixture, the loop and step 7.

### Recipe: a new structure

Structures have no 3D form yet; they draw as 2D markers in `fauna.rs`. A 3D
structure needs a new spawn and update system in `art/`, a mesh from the
station kit family (`tools/viewer/build_station_kit.py`, the `outpost_kit`
family in `pbr.json`), a fog gate, and, for seats, `seat/model.rs` must fill
structures (it leaves them empty today). Then the fixture, the loop and
step 7.

### Recipe: a new action or event

- A scientist action gets a beat through `fx/beats.rs` (`BeatKind`,
  `from_action`, a length) and a body motion through `AgentMotion` in
  `art/iso_world.rs`; unknown verbs play idle with no beat. Keep the bible's
  motion vocabulary (section 8): one strong beat per event, timings in
  milliseconds at 1x, no line gizmos.
- An event that should be seen or heard: extend `EventFrame` through the
  adapter if it carries data the viewer needs, then `audio.rs::heard` for a
  cue, `ui/toasts.rs::cue_toast` for words, and `markers.rs` for the timeline.
- A new effect is a new emitter in `fx/` added to the `FxEmit` chain in
  `fx/mod.rs`, using `FxClock` and `hash3`, with an honesty test.

### Recipe: a new zone state or terrain look

`update_world` in `art/iso_world.rs` maps terrain strings (thawing, thawed,
flooded, overgrown); anything else renders frozen. A new state needs that map,
the shader state, the adapter and replay fields, and the legend swatch in
`art/mod.rs`. Terrain material values live in `TerrainParams::default()`
(`art/iso_thermal_material.rs`), not in `look.ron`, so they need a rebuild.

### Fixtures: show your content to the cameras

The review cameras use committed recordings in
`thaw-viewer/tests/art_fixtures/`.

1. Copy `episodes/test_viewer_fauna.toml` to
   `episodes/test_viewer_<thing>.toml` and enable your mechanic. Keep the map,
   so the review cameras and landform patches still apply. For a forager, add
   the `[fauna.forager]` section and a `[[fauna.schedule]]` entry with
   `kind = "forager"` as `episodes/README.md` shows, plus xenoflora nodes for
   it to eat.
2. Add a block to `tools/viewer/record_art_fixtures.sh` guarded by
   `if want <thing>; then ... fi` (the script's `want` helper) and writing
   `art_<thing>.thawrec` (use a scripted driver like
   `fauna_fixture_driver.py` if the heuristic agent will not trigger it).
3. Record only that block: `ONLY=<thing> tools/viewer/record_art_fixtures.sh`.
   Never run it without `ONLY`: it re-records every committed review fixture,
   which moves every review camera and the pass band. It needs the repo
   `.venv` and builds `target/release/thaw-sim`. Recording uses the heuristic
   agent, so it is free.
4. Trim to under 3 MB with `.venv/bin/python tools/viewer/trim_recording.py IN
   OUT --from A --to B --every N`, commit the fixture, and capture your own
   camera on it with `--frames`. Add it to `shotset.sh` as a review shot
   (outside the pass band) if it will be judged. A new file under `episodes/`
   puts the change on CI's sim tier.

## 7. Known gaps in the viewer's extension points

These are not bugs to fix before adding content, but an extender should know
them:

- Fauna kinds are hard-coded in about a dozen places with no kind table;
  `forager` and `seed_carrier` exist in the protocol but draw nothing in 3D.
- Resource types are hard-coded to the three current resources in about 20
  places; a registry resource gets no 3D object and the generic flora icon.
- `Biome` is a closed enum with exhaustive matches.
- Structures have no 3D form and do not consult fog.
- The adapter drops several zone fields (pollution, weather, noise) and most
  event payload.
- `TerrainParams` is code, not `look.ron`; `look.ron`'s `biome_tint` is parsed
  but unused.
- Authored landforms and review cameras assume the `latstress` map family; a
  new map gets analytic ground and biome splats only.
- The vent-mouth fog gate in `update_world` has no unit test.

## 8. Traps we hit

- Piping a gate through `tail` hid a failed build, and a broken merge was
  pushed. Use the gate script and its `GATE_OK` line.
- Two agents building in one target dir corrupted each other's output.
- A toolchain update in the middle of an A/B made the B build fail, and the
  old script measured a stale binary. `ab_merge.sh` now clears its outputs and
  stops on a failed build.
- Editing a shell script while other runs executed it: bash reads scripts as
  it goes, so the running copies can break. Write a new file instead.
- Killing processes by a pattern that also matched the killing command.
- CI builds with the newest stable Rust, which moved twice in two days
  (1.98, then 1.99), each time adding a clippy lint that failed the viewer
  job on code that passed locally. Run `rustup update stable` before the gate.
- A glare that passed all 12 checks washed out the frame; always look at the
  pictures.
- A random draw added for color variety rearranged every later placement; hash
  from stable ids instead.
- The idle animation clip barely moves, so resting scientists read as statues;
  a procedural breath fixed it.
- The `seat_3244` review camera captures a watch-only seat, so it shows no
  command bar by design; a watcher's clock says "RECORDED TURN".
- Agents that started a long build in the background and went idle never
  acted on its result; the coordinator now checks progress on a timer.
- GitHub's REST API rate limit stops `gh run` and log reads for hours under
  heavy use; CI status still reads through the GraphQL API
  (`statusCheckRollup` on the commit).

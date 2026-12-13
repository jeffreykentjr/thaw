# Visual work playbook

How the viewer's look went from a research viewer to a game-like frame in three
days (29 September to 1 October 2026), how to keep improving it, and how to add
visuals for new Thaw content so they fit the world. The
[game-look handoff](ART_HANDOFF_2026_10_01.md) records the current state and
the open work; this document is the method.

The production course in `docs/play/production_course.md` extends this method
to whole scenes, first person and complete gameplay.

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
6. **A/B every change, both sides built fresh.** `tools/viewer/ab_merge.py`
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
   it, an A/B measures noise. `tools/viewer/determinism_check.py` proves it.
   HUD galleries run on real time, and `gallery_still_check.py` covers them.
10. **Logged exceptions, not silent trades.** When a visible defect could only
    be fixed at the cost of one check (the green seat dome, a grey steam blob),
    the coordinator decided, logged the reason, and owned the recovery.

## 2. Terms and prerequisites

### Terms

- **Integration branch:** `main` (the default of `THAW_LOOK_BASE`
  in `ab_merge.py`).
- **Track:** a short name for the area you change. One of: look (`look.ron`,
  lights, grade, fog, exposure), terrain (terrain material and shaders),
  assets (meshes and their materials), landform (terrain shape), vfx (`fx/`),
  hud (`ui/`, `seat/`), audio. Use it in your branch name: `wip/look-<track>`
  or `wip/<track>-<topic>`.
- **Coordinator:** the agent or person who merges into the integration branch.
  If your task does not name you as coordinator, you are not one: stop after
  step 6, push your branch, and report to the owner with the step 5 numbers.
  Never merge into `main` yourself. Update `docs/reboot/STATUS.md`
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
  `thaw-look-shared` beside the main checkout, also when run from a worktree). It holds `targets/` (the
  approved frames as PNG), `captures/` (the pre-sprint base set),
  `checkpoints/` and `ab/`. It is evidence, not build cache; worktree cleanup
leaves it alone. On another machine, create it:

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
minutes warm and 15 to 25 minutes cold. Use the long-run-systemd skill for
supervised jobs, with wrappers, logs and required artifacts on durable storage.
Poll the unit and its log; a launched job is not a completed check. Obtain
the coordinator's build and GPU slots. Use separate targets, check space
against observed build and planned output sizes, and clean completed targets
after preserving their evidence. Never use `/tmp` or `/run` as the only copy.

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
git worktree add .worktrees/<track> -b wip/look-<track> origin/main
cd .worktrees/<track>
unset CARGO_TARGET_DIR
git config core.hooksPath .cargo-husky/hooks
ls tools/viewer/check_viewer.py tools/viewer/ab_merge.py
```

If either script is missing, your base predates this playbook; stop and ask
which branch to base on.

One worktree and one cargo target dir per agent: each worktree builds into its
own `target/` (the viewer into `thaw-viewer/target/`). Never set
`CARGO_TARGET_DIR` to a shared or out-of-tree path: two builds in one target
fight over its lock and can leave half-written artifacts that a later build
silently reuses, and an out-of-tree target survives worktree cleanup. When the
track merges or is abandoned, follow the cleanup in `CONTRIBUTING.md` (`cargo clean`
in the worktree and in `thaw-viewer/`, `git worktree remove`, `git worktree
prune`) for your worktree and for its A/B worktree from step 5.

Coding agents usually do not keep `export` or `cd` between commands. Write
your environment to a file once and source it at the start of every command:

```
cat > .thaw-env <<EOF
unset CARGO_TARGET_DIR
export THAW_LOOK_SHARED=~/Documents/scratch/thaw-look-shared
export PKG_CONFIG_PATH=~/thaw-art-pkgconfig/pkgconfig   # owner's workstation only
EOF
source .thaw-env && <command>
```

### Step 2. Capture the baseline

```
source .thaw-env && (cd thaw-viewer && cargo build --release)
source .thaw-env && ls -l thaw-viewer/target/release/thaw-viewer
source .thaw-env && tools/viewer/shotset.py thaw-viewer/target/release/thaw-viewer $SCRATCH/base_$(date +%s) --no-clip --no-hud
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
`THAW_LOOK_FILE=$PWD/my_look.ron tools/viewer/shotset.py <release bin> OUT --no-clip --no-hud`.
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
source .thaw-env && tools/viewer/check_viewer.py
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

`ab_merge.py` measures your pushed branch, not your working tree. Commit, then
`git push -u origin wip/look-<track>`, and check that `git rev-parse HEAD`
equals `git rev-parse origin/wip/look-<track>`. Put the following in a durable
wrapper, then run it through a transient user systemd service:

```
date -Is > $SCRATCH/ab_start
source .thaw-env
tools/viewer/ab_merge.py wip/look-<track> <track>_$(git rev-parse --short HEAD) > $SCRATCH/ab.out 2>&1
```

Pass the branch without `origin/`. Use a new label for every run (the commit
hash in the label does that). The script pins both revisions at the start,
builds A and then B in one A/B worktree per branch
(`.worktrees/thaw-ab-<suffix>` in the main checkout, building into its
own `thaw-viewer/target/`), stops with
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

At a checkpoint, capture everything (`shotset.py` with clips, HUD states and
`--web DIST`), run `determinism_check.py` on the same binary, and run the
judges (section 4). Route each judge fix to its track as a ranked list.

## 4. Commands and tools

All paths are from the repository root. The viewer is its own Cargo
workspace: run cargo commands inside `thaw-viewer/`. Python tools are not
executable files; always name the interpreter.

### Capture and measure

- `tools/viewer/shotset.py BIN OUT [--no-clip] [--no-hud] [--jobs N]
  [--compare BEFORE_DIR [TARGET_DIR]] [--no-compare] [--framing-ref DIR]
  [--web DIST] [--asset-override DIR]`. Captures the four cameras at 1080p,
  900 px and world-only, the mirrored `seat_3244` frame, the biologist shots,
  the HUD state set and two clips, then scores each camera
  (`OUT/measure_<camera>.txt`) and builds `contact.png`. `--compare` needs an
  existing directory after it. `shotset.py - OUT` re-scores an existing set.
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
- `tools/viewer/determinism_check.py BIN [OUT]`: three runs of four stills
  (full, seat, and the paper's Figures 5a and 5b) and two runs of a 15 s clip.
  Stills may differ in at most 16 decoded bytes; a clip frame may have at most
  16 pixels that moved more than 8 levels, because Bevy 0.19.1's bloom lands
  in one of two states per process about one run in fifteen.
- `tools/viewer/gallery_still_check.py BIN OUT`: HUD galleries at two wait
  lengths must match, and the followed scientist must not move.
- `uv run --no-project --with websocket-client python
  tools/viewer/web_check.py DIST OUT`: headless Chromium on the real GPU, both
  renderers.

### Build and gate

- `tools/viewer/check_viewer.py`: the gate in step 4.
- `tools/viewer/ab_merge.py BRANCH LABEL`: the A/B in step 5. Environment:
  `THAW_LOOK_BASE` (default `origin/main`), `THAW_LOOK_SHARED`,
  `THAW_AB_ROOT` (default `.worktrees` in the main checkout),
  `THAW_AB_TARGETS` (default: the A/B worktree's own `thaw-viewer/target/`;
  if you set it, clean `$THAW_AB_TARGETS/<suffix>` yourself), and optional `AB_BEFORE`/`AB_TARGET`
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

Updated October 6. The earlier instructions described the viewer before
presentation packs and generated worlds. Start with the current
[world authoring guide](../../tools/worlds/README.md),
[offline material guide](../../tools/viewer/MATERIALS.md) and
[production course](../play/production_course.md). The authoring examples and
current parser decide which fields work; planned extensions do not.

### Separate behavior from appearance

An episode and its registry or Lua rules define resources, recipes, species,
controls and goals. A presentation pack maps observed resource, fauna and
structure names to GLB appearances. A model does not create a new action,
recipe, animal behavior or scoring rule. Use the runnable episode examples
before adding compiled mechanics.

Native packs use `--presentation-pack PATH/pack.json`; browser packs use the
URL-encoded `pack` query and assets served with the page. Existing bundled
assets can be reused through `embedded://` paths. New custom appearances do
not need another hard-coded built-in enum or embedded asset row. New bundled
files still need their production registration and source/license rows.

Unknown observed resources have a neutral sample fallback; unmapped custom
foragers have a generic grazer fallback. Preserve those fallbacks. Existing
packs must continue loading as optional presentation features are added.

### Build a family and show its work

1. Name the complete scene and activity the family supports. Use the approved
   palette, scale and material response in the art bible. Start from an actual
   overview, local isometric and first-person frame, not a studio render.
2. Author related large, medium and small forms with editable Blender source
   or clean licensed ingredients. Include stable origins, physical footprints,
   spatial UVs and reusable materials. Repair shape before adding fine detail.
3. Bake offline and stage GLBs through native `--asset-override DIR` or a
   presentation pack. Review the actual source and exported rig transforms;
   imported armature scale must not enlarge meter-authored attachments.
4. For a resource, optional `contacts` are points in the exported scene's
   coordinate system before appearance scale. Scene placement and work
   targets must share the same observed terrain, stock and transform. Do not
   treat a shorter distance metric as visible hand contact.
5. Judge the complete activity in the scene: approach, contact, observed
   consequence and recovery. Include changed stock, thaw, depletion,
   interruption, visibility and rewind. Compare whole frames and motion,
   then measure the native and both browser renderers.
6. Update the player explanation and a runnable creator example with the
   accepted feature. Keep unaccepted previews separate from bundled assets.

### Connect a new observed effect

The protocol contains only serialized types. The spectator adapter and the
seat model project their respective inputs into the viewer. A restricted seat
must never read spectator truth to fill a missing effect field. Inspect the
current projection before adding protocol data; add only what a renderer or
player workflow actually consumes.

Body motion, carried goods, effects, UI and sound use the same observed target
and outcome. World effects follow replay time and stable IDs. A quake or other
short event needs retained observed history so a display refresh cannot miss
it. New cues require fog-honesty and replay/seek checks, plus actual gameplay
inspection. The [gameplay inventory](../play/visual_gameplay.md) names the gaps.

## 7. Current extension limits

- Resource contact points are implemented. Item appearances and arbitrary rig
  clip mappings remain planned; custom species use generic root motion unless
  they replace a compatible built-in rig and its animation path.
- Structure appearances exist. Damaged/inactive state selection is in review;
  default bundled damage and repair art is unfinished.
- Packs choose from existing biome looks. New biome behavior or action
  semantics require the appropriate viewer or mechanic extension.
- Generated landscapes support three to 128 zones with explicit limits; graph
  reachability does not establish mission solvability or grounded dressing.
- Terrain refresh and discovery lifecycle repairs are in integration. Source
  approval does not establish complete transition rendering or frame pacing.
- Offline equipment recipes are reproducible previews. Full first-person
  surfaces, physical work contact and transfer are not accepted as finished.

## 8. Traps we hit

- Piping a gate through `tail` hid a failed build, and a broken merge was
  pushed. Use the gate script and its `GATE_OK` line.
- Two agents building in one target dir corrupted each other's output.
- A toolchain update in the middle of an A/B made the B build fail, and the
  old script measured a stale binary. `ab_merge.py` now clears its outputs and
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

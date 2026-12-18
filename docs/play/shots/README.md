# Playable-world captures

The [gallery](worlds.jpg) has seven rows, one per curated mission, and three
columns: expedition overview, local isometric crew, and helmet view. All images
are native renders of granted-seat recordings. Overview and follow views use
tick 2100; helmet views select visible work: supply and habitat at tick 50,
colony at 250, relay at 310, emergency at 475, research at 540, and reports at 50. Captions and layout
are added after capture; the worlds are not painted or staged afterward.

The 24-second reel `tools/worlds/showcase.py` writes (`richer-worlds.mp4`, not committed) has six chronological excerpts from
separate missions: changing habitat, the living colony, reconnecting the
expedition, field emergency, research expedition, and conflicting reports. It retains recorded HUD state at its
playhead and uses 30 simulation ticks per second. Audio accompanies only an
actual delivered message matching the recorded sender and phrase. There is no
music or added narration.

These captures use scripted controllers and do not satisfy the
[human playtest requirements](../../archive/2026-10-viewer-production/playtest_handoff.md). Their configs and seeds
are the curated files under `episodes/play/`; admission checks start from those
unchanged configurations and verify wins, repeats, and exact action replay.

## Reproduce

Use a graphical display, ffmpeg, the repository Python environment, and a
release viewer. From the repository root:

```sh
.venv/bin/python tools/worlds/verify.py
.venv/bin/python tools/worlds/capture.py --help
.venv/bin/python tools/worlds/capture.py --out target/play-captures
.venv/bin/python tools/worlds/showcase.py \
  --viewer thaw-viewer/target/release/thaw-viewer \
  --captures target/play-captures --output target/play-showcase
```

Select the simulator through `THAW_SIM_BINARY` when using a separate target.
Pass the actual viewer binary location to `--viewer`. Capture outputs include
commands and viewer logs. The gallery resizes the rendered viewports and adds
plain camera and mission labels.
The reel is encoded directly from the viewer's raw 1280 by 720 RGBA frames.

## Capture a selected mission or moment

The tool includes the colony and research expedition in its default collection,
producing seven gallery rows and six excerpts totaling 24 seconds. Overview and
follow stills default to tick 2100, while helmet stills select recorded work
moments. `--at-tick` sets one playhead for every camera; repeat `--shot` to
override individual `MISSION:CAMERA:TICK` stills.
To work on one mission, capture its admitted play first, then
select its gallery playhead and recorded motion excerpts:

```sh
.venv/bin/python tools/worlds/capture.py --mission living_colony \
  --out target/colony-capture
.venv/bin/python tools/worlds/showcase.py \
  --viewer thaw-viewer/target/release/thaw-viewer \
  --captures target/colony-capture --output target/colony-showcase \
  --mission living_colony --at-tick 250 \
  --shot living_colony:ego:245 \
  --clip living_colony:follow:100 --clip living_colony:ego:245
```

Repeat `--mission` for several gallery rows and `--clip` for several excerpts
of the same mission. Each clip is four seconds at 30 frames per second and
30 simulation ticks per second; `--clip-seconds` changes its duration.
Use `--shots-only` for a gallery without video. A requested playhead or excerpt
must fit within the recorded granted views. Custom clip selections replace the
default excerpts; they do not change the controller's recorded actions.

The capture controller sends a second granted scientist to the farthest public
site while its mission scientist remains available for later work. At idle
moments it selects the explorer through the ordinary scientist-selection
command. New repair or threat work selects the mission scientist again. The
controller's previous single-scientist tour left a relay unrepaired after a
later quake and failed the mission. The new simulator-backed regression checks
the legal win, both scientists' actual action ticks, granted selection, and
exact action replay. It passes in about 45 seconds on the local debug binary;
that is development evidence, not human feedback.

A failed rerun removes the previous finished gallery and reel. Every rendered
image must be fresh, nonblank, and exactly 1920 by 1080. Every raw clip must
contain the requested complete frames; ffprobe decodes the encoded clips and
reel to check their dimensions and frame counts. These checks catch stale,
clamped, and truncated artifacts. They do not establish visual quality or
human playability. Inspect the actual full frames and chronological video.

The October 4 development check captured the colony at tick 250 and two
four-second excerpts starting at ticks 220 and 245. All three images rendered
at 1920 by 1080; both encoded clips decoded to 120 frames at 1280 by 720,
and the assembled eight-second reel decoded to 240 frames. Local output is
`target/showcase-selected`; its command list and logs reproduce the inputs.
This verifies the selected-mission path, not the default seven-world reel or
the art quality of the colony.

## Seven-world review

The October 4 collection uses `target/current-worlds-selected-travel-captures`
and `target/current-worlds-selected-travel-showcase`. All eight curated mission
captures finish with a legal win. The gallery contains 21 whole 1920 by 1080
stills; the reel decodes to 720 frames at 1280 by 720, 30 fps, and 24 seconds.
Independent review inspected every still at full size and 900 px and every
chronological reel frame, with original-size video spot checks. It accepted the
collection as an engineering demonstration of layout variety and recorded work.
The relay excerpt now selects the traveling scientist immediately after departure;
a regression checks the recorded route view at tick 1400 and the later repair.

Remaining defects include a very close cropped threat in the emergency helmet
view, a bottom-cropped grazer in the colony helmet view, mostly ground and tool
in the research helmet still, and dense overview labels. Repeated station and
flora assets still share a visual vocabulary. This review does not establish
arbitrary-seed quality, human enjoyment, polished trailer quality, audio quality,
or official art-target pass bands for these unmatched layouts.

[Material comparisons](materials.jpg) are paired rendered captures of the old
and accepted crystal surfaces. Their sources and review limits are recorded in
[the material review](../material_review.md). Artwork and voiced phrases have
their source and license rows in
[the asset license record](../../../thaw-viewer/assets/LICENSES.md).

[Helmet work comparisons](helmet-work.jpg) retain the whole rendered frame for
gathering, processing, and repelling. Independent review accepted reduced
obstruction and the glove silhouette after inspecting all 540 decoded frames
in paired three-second clips. [Animation notes](../animation.md#helmet-work-model)
record the unchanged camera and transition defects and reproduction inputs.

[Colony play comparisons](colony.jpg) show the native, WebGPU, and WebGL2 field,
visible menu, and winning debrief. Independent review accepted the revised
layout and copy. [Selfplay notes](../selfplay.md#shared-stock-colony) retain
reproduction inputs and the remaining animal overlap and helmet-visibility limits.

[Generated terrain dressing](terrain-dressing.jpg) compares the previous bars
and surface patches with grounded formations and shared terrain materials, in
overview, follow, and helmet views. Both columns use the same granted-seat
living-colony record at sequence 850. The [material record](../material_review.md#generated-terrain-dressing)
gives the review scope and remaining seams.

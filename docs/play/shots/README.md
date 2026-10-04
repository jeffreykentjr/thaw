# Playable-world captures

The [gallery](worlds.jpg) has five rows, one per curated mission, and three
columns: expedition overview, local isometric crew, and helmet view. All images
are native renders of granted-seat recordings at tick 2100. Captions and layout
are added after capture; the worlds are not painted or staged afterward.

The [16-second reel](richer-worlds.mp4) has four chronological excerpts from
separate missions: changing habitat, reconnecting the expedition, field
emergency, and conflicting reports. It retains recorded HUD state at its
playhead and uses 30 simulation ticks per second. Audio accompanies only an
actual delivered message matching the recorded sender and phrase. There is no
music or added narration.

These captures use scripted controllers and do not satisfy the
[human playtest requirements](../playtest_handoff.md). Their configs and seeds
are the curated files under `episodes/play/`; admission checks start from those
unchanged configurations and verify wins, repeats, and exact action replay.

## Reproduce

Use a graphical display, ffmpeg, the repository Python environment, and a
release viewer. From the repository root:

```sh
scripts/play_worlds.sh --verify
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

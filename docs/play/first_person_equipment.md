# Close-view field equipment

The helmet camera uses a formed gloved forearm and a reusable sampling
instrument. The arm retains the scientist's role color. The instrument has a
wrapped grip, ceramic housing, service inset, frame rails, status panel and
contact jaws. These are original repository assets, with offline material tiles
and no image-generation API dependency.

The replacement is an incremental asset improvement. It does not complete
first-person play: fingers are still rigid, gathering lacks clear extraction,
processing and delivery lack held goods and physical handoffs, and some repel sequences
frame only the creature's underside before an abrupt disappearance. The
[gameplay visual inventory](visual_gameplay.md) keeps these separate action gaps.

The [work completion correction](animation.md#work-completion-and-delivery)
keeps the delivery gesture visible after processing without completing cargo
handling.

## Author and reproduce

See [the material guide](../../tools/viewer/MATERIALS.md#close-view-field-equipment)
for the Blender build and offline texture commands.
[The source model](../../tools/viewer/build_field_instrument.py) owns geometry
and continuous tube UV charts; [the material recipes](../../tools/viewer/materials/field_instrument_profiles.json)
own relief and physical families. The forearm and instrument are separate
GLBs so actions can expose the instrument independently. Both must finish
loading before the first-person work model appears.

Keep the sampling tip at `ego::VM_TIP`, preserve the ten-viewer-units-per-meter
convention, and inspect an actual camera render after export. Blender coordinates
are converted to the viewer's Y-up convention. A neutral asset preview is
insufficient: the player's foreground distance changes apparent texture scale.

The shared tile workflow bakes normal strength into its pixels. Bevy 0.19's
glTF loader ignores `normalTexture.scale`; changing that field alone does not
change the rendered relief. New equipment recipes use restrained fabric relief
so the weave does not dominate the form. Existing bundled world surfaces remain
unchanged.

## Review record and limits

On October 4, independent fresh visual review rejected the first textured
candidate because repeated textile highlights dominated glove and sleeve.
The corrected candidate passed scoped equipment review after inspecting all
720 frames across gathering, processing, delivery and repelling, plus seven
selected actual whole frames at 1920 pixels and 900 pixels wide. The instrument
and curled grip improve on the primitive tool; the noisy weave is resolved.

This is acceptance of an incremental equipment asset, not owner acceptance or
a claim that the four actions are visually complete. The original sequence
review retained all 1,440 baseline and candidate frames. Four corrected clips
use the same legal emergency seat record, starts at ticks 30, 110, 200 and 440,
and quarter-speed playback at 30 frames per second. Durations are four, six,
six and eight seconds, with decoded frame counts 120, 180, 180 and 240.

The [equipment contact sheet](shots/field-equipment.jpg) shows the corrected
models and names the remaining action gaps. Scratch evidence lives under `target/field-instrument-corrected/` and
`.cache/playable-worlds/field-instrument-baked-review/`. It can be reproduced
with the viewer's `--seat-capture`, `--camera ego`, `--follow 0`, `--at-tick`,
`--clip-fps 30`, and `--clip-speed 15` capture options. Do not treat these
recorded renders as actual-input browser validation. The official world-camera comparison
retains 46 of 48 checks: full, follow and camp pass twelve each, and the vent
pass retains ten including the required mirrored checks. Independent review
found four pixel-identical pairs and only a one-pixel, one-channel-step change
in the mirrored pair. These are world checks, not a first-person quality score.
The packaged build then won the emergency mission through actual Start,
gather, process, deposit and repel inputs: native passed five checks and
WebGPU and WebGL2 passed nine each. Browser canvases were 900 by 507 pixels.
Strict native and WASM viewer checks passed 436 tests with two ignored;
the offline material suite passed 26.

Independent review inspected all five native screenshots at their original
1280 by 763 dimensions and at 900 pixels wide, plus all eight screenshots
from each browser renderer. Visible glove, wrist plate, cuff and sleeve
retain the quiet materials, with no new visible equipment or HUD defect.
These packaged snapshots do not independently establish the instrument
housing's appearance: the repel snapshot still shows the preceding
closed-hand pose, with equipment obscured by interface and station geometry.
The complete recorded motion review above supplies the housing review.

The actual-input records are `target/ui-selfplay/native-field_emergency-095c6bb1`,
`target/ui-selfplay/webgpu-field_emergency-ed672a4b`, and
`target/ui-selfplay/webgl2-field_emergency-055893c9`. After the deliberate browser
scheduling stall, both final output observers report zero late buffers and
maximum overlap one. These checks establish working input and output, not
subjective audio quality or completed first-person actions.

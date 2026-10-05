# Close-view field equipment

## Handover: gather framing (2026-10-05)

Merged on October 5. What ships: deposit contact at the station's
door with the cargo cartridge handover; gathers that aim at the near face
of the node's site (outcrop mass edge, vent scan-rock edge) with a 3 unit
dip, the sparks on that face, and any creature or teammate between the eye
and the node hidden; the hinged fingers and their grip poses; the raised
arm through runs of beats; the repel's pitch cap; broad particles thinning
near the eye; and the view-model contact metric. A process is framed as on
main (a step in to the door's panel cropped the frame to the door and lost
the station; it was backed out).

What is unfinished: a gather rarely touches its node. From where the
scientist stands the near face is mostly out of arm's reach or below the
frame, and the glove then rests, aimed at it. Tried and backed out (the
branch history has each step): a step in to the node, which put the eye
among an outcrop's spires, inside vent steam or behind a creature; and an
extra yaw toward the face, which pushed camera turn p95 past main's.

Next step: the camera turning work is now on main. Give a gather
its own look, a pitch and yaw toward the node's near face rate limited
together with the heading's turn, so the face and the glove's reach meet
inside the frame. Judge it on the gather stills below against main at full
size and land it only where it reads more clearly at every node. Gates to
run: `check_viewer.sh` with the void check, `CAMERA=all
determinism_check.sh`, `ab_merge.sh`, and `tools/viewer/motion_check.sh`
(camera jerk, turn and pops within main's on ego_work and ego_walk). The
final rebases were merged with green CI, but their display checks were not
rerun. Integrated captures found camera jerk regressions; the continuation
is repairing those before accepting further framing changes. Gather and
process contact are still open.

Reproduce the contact numbers (contact at each beat's impact on the motion
check's first-person work clip, art_pacing, scientist 0):

```
WAYLAND_DISPLAY=<display> tools/viewer/motion_check.sh BIN OUT
.venv/bin/python -c "import sys; sys.path.insert(0, 'tools/viewer'); \
  import motion_metrics as mm; print(mm.view_model(mm.parse('OUT/ego_work.log')))"
```

Gather stills, at the impacts of the art_pacing gathers (ticks 75, 431, 797,
1191, scientist 0) and `first_supply` seat tick 50:

```
thaw-viewer --frames tests/art_fixtures/art_pacing.thawrec --at-tick 75 --paused \
    --follow 0 --camera ego --world-only --screenshot OUT.png \
    --screenshot-size 960x540 --wait-frames 30
```

The helmet camera uses a formed gloved forearm and a reusable sampling
instrument. The arm retains the scientist's role color. The instrument has a
wrapped grip, ceramic housing, service inset, frame rails, status panel and
contact jaws. These are original repository assets, with offline material tiles
and no image-generation API dependency.

Since October 5 the glove reaches the station's door for a deposit, hands
cargo over and curls its fingers, and a gather aims at its node's near face
("Reach, grip and handover" below). The remaining gather framing work is in
"Handover: gather framing". The owner has not reviewed the motion. The [gameplay
visual inventory](visual_gameplay.md) keeps the remaining action gaps.

The [work completion correction](animation.md#work-completion-and-delivery)
keeps the delivery gesture visible after processing without completing cargo
handling.

## Reach, grip and handover

What changes for a player in first person:

- **A deposit touches the station's door.** The eye steps in to the door
  (`work_offset`, the one named offset in `eye_pose`), easing in over
  0.45 s and back over 0.7 s with a smootherstep and holding while the
  scientist's action is still that work, 5.5 units from the door and bent
  4; the look turns toward the door by at most 30 degrees. The glove
  reaches on a two-bone arm (`fx::bones::two_bone`) as the eye settles,
  timed by `motion_plan::reach_weight`.
- **A gather aims at its node.** The eye stays where the scientist stands
  and dips 3 units; its look is the heading's own and the pitch aims at the
  near face of the node's site (a cryo outcrop's crystal mass, a vent's
  scan rocks), where first person also puts the gather's sparks; the
  isometric views keep the seam. The glove reaches for that face only when
  it is within reach and in the frame; otherwise it rests, aimed at it. A
  creature or teammate between the eye and the node is not drawn while the
  eye gathers (`clear_eye_of_actors`).
- **A process is framed as before**, its glove open.
- **The fingers curl.** The forearm model's fingers are two hinged segments
  each, plus a hinged thumb (`build_field_instrument.py`). The viewer opens
  them from the authored grip: closed on the instrument for a gather or a
  repel; closed on a cargo cartridge into a deposit and opened as it is
  handed into the door; open for a process; half shut as the arm settles.
- **The cargo is handed over.** If the scientist's own frame shows cargo
  going into a deposit, a cartridge rides in the glove, is left at the door
  where the glove lets go at the impact, and sinks into it by the hold's
  end.
- **No abrupt stow.** The arm stays raised through a run of beats, and only
  the run's ends ease it in and out.
- **Steam thins near the eye**: broad particles fade within 14 units of it
  in first person.
- **Repel** looks up no more than 30 degrees, so the horizon stays in frame.

How to see it: `thaw-viewer --frames tests/art_fixtures/art_pacing.thawrec
--camera ego --follow 0`. Stills before and after (five gather nodes, a
deposit while carrying and at its impact, a process, a repel) are
`docs/play/shots/viewmodel-hands.jpg`.

Metric: the motion log records the view-model's contact point and work site
(`devtools::log_motion_frame`, `view_model`), and
`tools/viewer/motion_metrics.py` reports their distance at each beat's
impact (see the handover above for the numbers and how to reproduce them).

Limits:

- A gather rarely touches its node (see the handover).
- A deposit moves the eye up to 24 units from the scientist's own spot
  while it plays.
- A repel against a leviathan hovering over the station still shows mostly
  its underside.
- The glove is small against the sleeve, as authored, and one cartridge
  stands in for every cargo type.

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

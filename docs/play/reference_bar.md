# Motion reference bar

What changes for a viewer: nothing yet. This page and the motion check give
the motion work a number to move. Each clip the check records now reports
how far planted boots slide, how far the hand is from the work when the
action lands, how fast and how smoothly the camera turns, whether suits stand
inside each other or inside a creature, and how often something jumps. The
check fails when one of those gets worse than main's baseline. The targets
below come from published conventions of shipped games and from the motion
research literature. They are what the motion work aims for. They are not
enforced.

## How to run it

```
tools/viewer/motion_check.sh BIN [OUTDIR]
THAW_MOTION_CHECK=BIN tools/viewer/check_viewer.sh   # the gate, opt in
.venv/bin/python tools/viewer/motion_metrics.py CLIP.log --json OUT.json
```

`BIN` is a built viewer. The check needs a display, like every capture. It
records four 30 fps clips at 1280x720 from the committed fixtures. Their RGBA
frames go to `/dev/null`, and the whole run takes about 35 seconds on the
workstation:

| Clip | Fixture | Camera |
| --- | --- | --- |
| `iso_follow` | `art_fauna` from tick 1870, 15 s | follow scientist 0, zoom 2.3 (the determinism clip) |
| `iso_work` | `art_pacing` from tick 0, 10 s | follow scientist 0, zoom 2.3 |
| `ego_walk` | `art_thaw` from tick 6180, 10 s | first person, scientist 1 |
| `ego_work` | `art_pacing` from tick 0, 10 s | first person, scientist 0 |

The check prints every gated number with its baseline and target, then
`MOTION_OK` or `MOTION_FAIL` with what failed. A number fails when it rises
more than 5% over the baseline plus a small allowance in its own units.
The allowances and targets are in `GATES` in `motion_metrics.py`. The check
also fails when the viewer exits with an error, when a clip has a different
frame count or tick span than its baseline (a clip that ended early would
otherwise score better), when a clip in the baseline was not measured, and
when a gated number stops being measured or appears where the baseline has
none. The last case covers losing the bone tags or the beat targets. A
number that newly becomes measurable needs `UPDATE=1`. After a change that is meant to
improve motion, run `UPDATE=1 tools/viewer/motion_check.sh BIN` to record the
new baseline, and commit `tools/viewer/motion_baseline.json` with the change,
so that later work cannot give the gain back.

### Where the numbers come from

`--clip` prints a `motion {json}` line beside each `clip frame` line. A
devtools system (`log_motion_frame` in `thaw-viewer/src/devtools.rs`) writes
it from the transforms after propagation, so it records what the frame drew.
It holds:

- the camera mode, position, rotation, vertical field of view and aspect;
- each scientist's scale and whether it is drawn, and for a drawn one its
  root and the world positions of its `Foot.L`, `Foot.R`, `Wrist.L` and
  `Wrist.R` bones. A scientist the frame does not draw logs no position;
- where its current beat lands and the tick the action resolved. This is
  the impact point `fx::beats::play_beats` already computes, now kept in
  `BeatTargets`;
- each drawn creature's position, kind and footprint radius.

Everything is a function of the replay tick on the capture's fixed clock. A
clip measured twice gives the same numbers, and two runs on main matched
exactly. The log only reads state the frame already drew. It runs only with
`--clip` and adds nothing to seat or spectator data.

Distances are in suit meters, meaning world units divided by the scientist's
root scale times the 1.4 shell scale the suit sits in, because the suit is
authored in meters (its feet rest at 0.02 m and its head at 1.59 m). The map is drawn at a
much larger scale than the suits walk in. A scientist crossing a zone
therefore covers many suit meters a second. For that reason a pop is
measured as a sudden change of velocity, not a large step.

## Targets

| Quantity | Target | Main today (baseline) | Basis |
| --- | --- | --- | --- |
| Foot slide while planted, p95 | 10 cm/s or less | 156 to 700 cm/s | Motion papers count a contact frame as skating above 2 cm of travel between frames, and report learned controllers near 0.1 cm a frame ([Ling et al. 2020, Motion VAEs](https://arxiv.org/abs/2103.14274); [Zou et al. 2020](https://openaccess.thecvf.com/content_WACV_2020/papers/Zou_Reducing_Footskate_in_Human_Motion_Reconstruction_with_Ground_Contact_Constraints_WACV_2020_paper.pdf)) |
| Slide over one contact, p95 | 2 cm or less | 87 to 120 cm | Same sources: one contact should stay under the per-frame skate threshold |
| Hand to work at the action tick, median (gathers and deposits) | 0.1 m or less | 2.1 to 2.7 m (none in `ego_walk`) | The hand should land on the frame the action resolves; at 30 fps one frame is 33 ms, inside the 45 ms at which viewers start to notice audio running ahead of picture ([ITU-R BT.1359](https://www.itu.int/rec/R-REC-BT.1359/en)) |
| First-person camera turn, p95 | 120 deg/s or less, eased | 270 and 276 deg/s | Meta's reference smooth turn is 120 deg/s, with speed and acceleration tuned for comfort ([Meta locomotion best practices](https://developers.meta.com/horizon/design/locomotion-best-practices/), [turning](https://developers.meta.com/vr/documentation/iwsdk/concepts/locomotion/turn/)) |
| Camera pops (one-frame velocity change over 1 m) | 0 | 2 and 8 in first person, 0 in isometric | A playback camera should never cut unless the viewer asks for it |
| First-person horizontal field of view | 75 to 90 degrees | 75 (vertical 46.7 at 16:9) | About 60 degrees on console and 90 to 100 on PC ([Field of view in video games](https://en.wikipedia.org/wiki/Field_of_view_in_video_games)) |
| Head bob, p95 off the running mean | 1.5 to 2.5 cm, with an off switch | 4.3 cm walking, 13.3 cm working (reported, not gated) | The body's center of mass rises and falls about 3 to 5 cm a stride at walking speeds ([Orendurff et al. 2004](https://pubmed.ncbi.nlm.nih.gov/15685471/)); accessibility guidance asks for camera bob to be avoidable ([Xbox Accessibility Guideline 117](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117)) |
| Suits inside each other, share of frames | 0 | 6% and 7% isometric | Bodies do not interpenetrate |
| Suits inside a creature's core, share of frames | 0 | 9% in `iso_follow` | Same; the core is half the creature's footprint radius |
| Scientist pops (one-frame velocity change over 1 m) | 0 | 0 in every clip | Starts, stops and turns ease over several frames |
| Creature pops (one-frame velocity change over 1 m) | 0 | 10 in `iso_follow`, 0 elsewhere | Same |

The baselines are the values in `tools/viewer/motion_baseline.json`, recorded
from main at `948d6cb30` (2026-10-05), after the library clips, the
first-person near field, the render tiers, the audio and the work captions
merged. Only the library clips moved a number. The ranges above span the four clips.

### Reading today's numbers

- The feet slide because the walk clip's stride is fixed at about 18 viewer
  units a cycle (`art/locomotion.rs`), while the recorded travel between
  ticks is sometimes many strides long. The `art_fauna` fixture moves
  scientists about 20 viewer units every two ticks, which is why
  `iso_follow` is the worst clip.
- The arms now reach for the work (`reach_arms` in `fx/bones.rs`), but the
  hand still ends about 2 m from where the beat lands. The suit stands at
  its recorded position, and even the closest the wrist gets over a beat is
  about 2 m off, so the landing point (the node or the station anchor)
  appears to lie beyond arm's length. The reach also peaks at the beat's
  impact, partway through the beat, while this number is taken at the tick
  the action resolved. The closest the wrist gets over the beat
  (`reach.closest_m_median`) is the companion number.
- The first-person camera turns at a constant 9 degrees a frame until it
  faces the new heading. In `ego_work` the eye jumps several times, by up to
  90 viewer units in a frame, when the followed scientist's position snaps.
  Those jumps are the camera pops.
- The eased body path removed the scientist pops (82 in `iso_follow`
  before it merged). The 10 creature pops left in `iso_follow` are abrupt
  starts, stops and reversals in the fixture's creature paths, which have
  no easing yet.

## What the check does not cover

- View-model framing, meaning where the arm and tool sit in the first-person
  frame. The log does not record the view model, so this is still judged by
  eye.
- The eye's own scientist is hidden in first person. Its feet and hands are
  left out of that clip's numbers, which then come from teammates in view.
- Processes and repels land on the station's stack top and on the creature,
  out of reach. They are reported per kind under `reach.by_kind_m_median`
  and are not gated.
- A planted foot is any foot within 3 cm of its lowest height over its root
  in the clip. The suit bob moves the root by a few centimeters, so slow
  slides near that limit are approximate.
- Creature overlap uses half the footprint radius as the body. A long
  leviathan or a wide grazer can still overlap a suit outside that core.

No frames from commercial games are kept in the repository. The sources
above are linked by URL only.

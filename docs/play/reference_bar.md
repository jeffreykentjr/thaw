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
tools/viewer/motion_check.py BIN [OUTDIR]
THAW_MOTION_CHECK=BIN tools/viewer/check_viewer.py   # the gate, opt in
.venv/bin/python tools/viewer/motion_metrics.py CLIP.log --json OUT.json
```

`BIN` is a built viewer. The check needs a display, like every capture. It
records five 30 fps clips at 1280x720 from the committed fixtures. Their RGBA
frames go to `/dev/null`, and the whole run takes about 35 seconds on the
workstation:

| Clip | Fixture | Camera |
| --- | --- | --- |
| `iso_follow` | `art_fauna` from tick 1870, 15 s | follow scientist 0, zoom 2.3 (the determinism clip) |
| `iso_work` | `art_pacing` from tick 0, 10 s | follow scientist 0, zoom 2.3 |
| `ego_walk` | `art_thaw` from tick 6180, 10 s | first person, scientist 1 |
| `ego_work` | `art_pacing` from tick 0, 10 s | first person, scientist 0 |
| `ego_fauna` | `art_fauna` from tick 2700, 10 s | first person, scientist 1 (two repels) |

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
improve motion, run `UPDATE=1 tools/viewer/motion_check.py BIN` to record the
new baseline, and commit `tools/viewer/motion_baseline.json` with the change,
so that later work cannot give the gain back.

The clip log must contain contiguous frame numbers. Coverage includes the
sampled scientist, bone and action cases, so missing frames or work cases
cannot improve a score by disappearing. First-person contact distances use
the propagated root of the arm and tool. This coverage and contact metadata
was added from integrated main with a logging-only capture, preserving the
existing numeric limits. Measuring contact does not make it player-ready:
the recorded glove and tool can still miss the work by several suit meters.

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
| Slide over one contact, p95 | 2 cm or less | 86 to 120 cm | Same sources: one contact should stay under the per-frame skate threshold |
| Hand to work at the action tick, median (gathers and deposits) | 0.1 m or less | 2.1 to 2.7 m (none in `ego_walk`) | The hand should land on the frame the action resolves; at 30 fps one frame is 33 ms, inside the 45 ms at which viewers start to notice audio running ahead of picture ([ITU-R BT.1359](https://www.itu.int/rec/R-REC-BT.1359/en)) |
| First-person camera turn, p95 | 120 deg/s or less, eased | 110, 119 and 123 deg/s, the last with a repel's fast look up (270, 276 and 270 before the eased turn) | Meta's reference smooth turn is 120 deg/s, with speed and acceleration tuned for comfort ([Meta locomotion best practices](https://developers.meta.com/horizon/design/locomotion-best-practices/), [turning](https://developers.meta.com/vr/documentation/iwsdk/concepts/locomotion/turn/)) |
| Camera pops (one-frame velocity change over 1 m) | 0 | 0 in every clip (2, 8 and 6 in first person before) | A playback camera should never cut unless the viewer asks for it |
| First-person horizontal field of view | 75 to 90 degrees | 75 (vertical 46.7 at 16:9) | About 60 degrees on console and 90 to 100 on PC ([Field of view in video games](https://en.wikipedia.org/wiki/Field_of_view_in_video_games)) |
| Head bob, p95 off the running mean | 1.5 to 2.5 cm, with an off switch | 4.8 cm walking, 12.8 cm working (reported, not gated) | The body's center of mass rises and falls about 3 to 5 cm a stride at walking speeds ([Orendurff et al. 2004](https://pubmed.ncbi.nlm.nih.gov/15685471/)); accessibility guidance asks for camera bob to be avoidable ([Xbox Accessibility Guideline 117](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/117)) |
| Suits inside each other, share of frames | 0 | 6% and 7% isometric | Bodies do not interpenetrate |
| Suits inside a creature's core, share of frames | 0 | 9% in `iso_follow` | Same; the core is half the creature's footprint radius |
| Scientist pops (one-frame velocity change over 1 m) | 0 | 0 in every clip | Starts, stops and turns ease over several frames |
| Creature pops (one-frame velocity change over 1 m) | 0 | 10 in `iso_follow`, 0 elsewhere | Same |

The baselines are the values in `tools/viewer/motion_baseline.json`, recorded
from main at `16df6ca79` (2026-10-05), after the library clips, the
first-person near field, the render tiers, the audio and the work captions
merged, with the eased first-person turn on top. The ranges above span the clips.

### Reading today's numbers

- The library clips and their state machine cut foot slide by about a
  factor of five in `iso_follow` (3348 to 700 cm/s). The feet still slide
  where the recorded travel between ticks outruns the clip's stride: the
  `art_fauna` fixture moves scientists about 20 viewer units every two
  ticks, which is why `iso_follow` is still the worst clip.
- The arms now reach for the work (`reach_arms` in `fx/bones.rs`), but the
  hand still ends about 2 m from where the beat lands. The suit stands at
  its recorded position, and even the closest the wrist gets over a beat is
  about 2 m off, so the landing point (the node or the station anchor)
  appears to lie beyond arm's length. The reach also peaks at the beat's
  impact, partway through the beat, while this number is taken at the tick
  the action resolved. The closest the wrist gets over the beat
  (`reach.closest_m_median`) is the companion number.
- The first-person camera turn is eased and its pops are gone; see below.
  The fastest frame in either first-person clip turns 119.5 deg/s.
- The eased body path removed the scientist pops (82 in `iso_follow`
  before it merged). The 10 creature pops left in `iso_follow` are abrupt
  starts, stops and reversals in the fixture's creature paths, which have
  no easing yet.

## First-person turning

What changed for a viewer: in first person the view no longer whips round
at 270 degrees a second, starting and stopping at full speed, and it no
longer jumps across the station or around a creature. A turn now speeds up
and slows down (`eye_look` in `thaw-viewer/src/ego.rs`):

- The heading turns at up to 110 degrees a second, changing speed at most
  360 degrees a second squared. A right angle takes about 1.1 seconds and
  turning right round about 2.
- The look down at the work eases the same way at up to 45 degrees a
  second, so a turn and a look together stay near 120.
- A repel uses faster acceleration, up to 2160 degrees a second squared,
  and a 270 degrees a second speed cap, because a creature can come into
  view a third of a second before the beam. The fast look now accelerates
  and brakes instead of changing speed immediately. Its pitch still reaches
  the recorded target within 5 degrees when the beam fires. In `ego_fauna`
  those frames are the only ones over 120.
- Teammates' suits still turn at 270 degrees a second, because a walking
  suit has to face along its path or its feet slide. The eye's own suit is
  not drawn.

The look is integrated on a fixed grid of a thirtieth of a second, in runs
that start at rest at fixed anchors 8 seconds apart (`eye_look`). A tick
reads the run that started one to two anchors back, blended by a
smoothstep across the interval from the run that started an anchor before
that, so the view is continuous at every anchor. Once the eye has settled
on its targets the two runs are the same, so the blend changes nothing.
While the targets change faster than the eye can settle (a scientist
zigzagging every second), the two runs can differ. When they differ by
less than half a turn the blend adds at most about 34 degrees a second to
the turn. Runs can also settle a whole turn apart, because the blend
chooses which whole turn from the short way between them at the interval's
start; then the blend sweeps that turn. A review probe with random headings
held for 20 to 140 ticks measured up to 177 degrees a second there, against
270 with jumps on main (open item below). A first version restarted the
turn from rest 2.5 seconds back on every frame, so the restart point decided
the answer and the view jumped up to 170 degrees in a frame. The runs are
kept in the model (`EyeMemo`, a derived table), so playback extends them by
a step a frame. A step is kept only once the frame after the next has
arrived, a replaced or rewound frame drops the steps it could change, a new
model starts over, and only the runs in use and the last few eyes
(scientist and fog) are kept. Seeking anywhere gives what a fresh model
computes, which a test checks.

The camera pops came from the pushes that keep the eye clear of the
station, of built structures and of leviathans. Each moves a point out of a
part, a structure or a creature by its nearest side, so when a scientist
crosses the station compound the side the eye is pushed to swaps at once:
in `ego_work` the eye jumped about 90 viewer units in one frame. The
combined push is now averaged over the last 0.4 seconds, the middle of
that span weighing most (`eye_ground`), so the eye glides across in about a
third of a second. While it glides it can pass closer to a station part, a
structure, a creature or a teammate than the usual clearance.

Each step of the history, push and look alike, uses the fog of its own
tick: in a seat, the seat's own fog from its frames; in a spectator's fog
layer, the layer at that tick. So the eye moves only for what the view saw
at the time: a creature that was out of view moves nothing even after it
has left, and one coming into view eases the eye aside. The look at the work is aimed
from where the eye stood at that step.

![First person at tick 356 of art_pacing, before (top, pushed about 90 units off to the station's far side) and after (bottom, mid-glide behind a teammate)](shots/ego_turning_station.jpg)

At tick 356 of `art_pacing`, main shows the view from about 90 units away,
on the far side of the station. With the glide the eye is half way across,
just behind a teammate who fills much of the frame for a moment.

Cost: a seek integrates at most 24 seconds of look history plus the short
ground and clearance windows, however long the episode. In a release build
with the rendered terrain and a scientist's fog layer on, on episodes built
by repeating `art_fog` end to end, the first `eye_pose` at the end took 76
milliseconds at 10 minutes, 59 at 40 and 80 at 60. Playback took 153 to 182
microseconds a frame, including the fog at each new step. These local CPU
timings vary with the anchor and machine load; they do not measure GPU frame
pacing. Reproduce them with `cargo test --release eye_cost -- --ignored
--nocapture`, from `thaw-viewer/`, in a process running only that ignored
probe. Before the bounded history rework a first seek built the whole
episode: 20 to 37 seconds at 60 minutes with fog.

To see it, record `ego_work` or `ego_fauna` with
`tools/viewer/motion_check.py`, or play `art_pacing` in first person past
tick 350, where the scientist crosses the station.

### Terrain height and fast look acquisition

The eye now averages the terrain under its cleared position over the last
0.2 world seconds, with a smooth weight that vanishes at both ends. The
horizontal clearance glide remains the same. This reduces vertical shaking
as that glide crosses uneven ground. Each terrain sample uses its own tick's
fog and position before sideways avoidance. The work dip, walk bob and
height change from stepping toward the station's door retain their authored
motion. Pitch targets use the same averaged terrain height.

The terrain samples share the bounded eye memo, are discarded when a frame
is replaced or rewound, and are rebuilt on a seek. Tests cover seek equality,
causal fog, terrain invalidation and repel acceleration. Removing the repel
ease makes the acceleration test fail at tick 2774, at about 8100 degrees a
second squared; the eased version stays within its 2160 limit and retains
the beam timing test.

The five committed clips, captured at 1280x720 and 30 fps with
`tools/viewer/motion_check.sh BIN OUTDIR`, passed both the original motion
gate and its coverage and contact additions on 2026-10-05:

| Quantity | Integrated main | Camera fix | Existing reference |
| --- | --- | --- | --- |
| Walking linear jerk, p95, m/s3 | 1441.113 | 938.460 | 1441.113 |
| Work linear jerk, p95, m/s3 | 4929.241 | 4844.403 | 4629.125 |
| Repel angular jerk, p95, degrees/s3 | 30308.037 | 11342.852 | 15129.535 |

All five clips retain their frame counts and tick spans, and the three
first-person clips have zero camera pops. Work jerk remains above the older
reference, within its existing 5% plus 2 m/s3 allowance. The numeric reference
was not raised. The terrain filter follows ground changes about 0.1 seconds
behind the cleared position. It does not resolve the turn-history winding
issue below or prevent the clearance glide from passing close to a station
part.

### Open item: the blend can sweep a whole turn

The anchor blend (`eye_look` in `thaw-viewer/src/ego.rs`) picks which whole
turn separates the two runs from the short way between them at the start
of the interval. Two runs that start that interval on opposite sides of a
heading can then settle 360 degrees apart, and the blend sweeps the turn,
up to 177 degrees a second in a review probe with random headings held for
20 to 140 ticks. The tests alternate between two headings and do not catch
it. Picking the turn relative to each run's target instead fixed random
headings but broke the 2-ticks-a-second zigzag and an `art_fauna` scan, so
it was not merged. A fix needs a rule that holds for both, tested with
random-heading walks (`turns_that_never_settle_stay_eased`) asserting the
turn rate stays under the cap plus the blend's allowance.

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

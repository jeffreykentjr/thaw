# Scientist motion

Scientist walk poses now follow recorded travel distance rather than a fixed
wall-clock cadence. A slower route or stopped move slows or stops the gait;
faster movement advances it more quickly. An arrived Move command blends into
idle when its observed position stops, allowing the lifted boot to settle.
Pausing or seeking reconstructs the same pose and blend at the same tick.
Independent review accepted the focused gait and settling improvement. Stiff
joints, faces, and convincing long foot-contact holds remain unfinished.

![Previous and revised moving and stopped poses in whole game frames](shots/gait.jpg)

## Authoring a walk

The current surveyor, engineer, and biologist share the same 1.333-second walk
clip. At root scale 7.3 and shell scale 1.4, the authored feet sweep about nine
viewer units forward and backward. Twice that excursion gives an approximately
18-unit full stride. `art/locomotion.rs` uses that distance per cycle. A new rig
with different proportions or a different walk needs its measured stride
updated and inspected at real play scale; changing a clip's duration alone
does not change its spatial stride.

Travel is accumulated incrementally from the replay's known positions, then
sampled at the same interpolation fraction as the drawn scientist. Missing
positions and snapped teammate markers do not supply a hidden path or animate
a teleport. Stops retain the distance phase while their walk weight fades into
idle. Replaced frames and snapshot rewinds
truncate the derived history before extending it again. This history stays
local to the viewer and adds no simulator or wire state.

The walk clip and the small suit bob use the same cycle. Ground and focus rings
cancel that bob so their ground contact remains fixed. Work, idle, gesture,
and repel clips retain their existing timing.

## Verification and limits

The viewer tests cover speed differences, stopped movement, interpolation,
turns, repeated seeking, corrected and rewound frames, unknown positions, and
snapped teammate locations. These check the motion calculation. Actual game
clips still need review for foot sliding, transitions, silhouette, and contact
with sloping terrain when the rig or stride changes. The current rig has no separate run clip or foot inverse
kinematics, and this change does not repair stiff joints or faces.

Use the normal [viewer review set](../../tools/viewer/MATERIALS.md#acceptance)
for static material and silhouette checks. For motion, reproduce the full
follow clips with `tools/viewer/shotset.sh`, using
`tests/art_fixtures/art_pacing.thawrec` at the recorded half-speed and game-speed
inputs. Compare full frames and 900-pixel versions against the existing gait.
Keep all requested decoded frames; an incomplete recording is not acceptance.

## Accepted local review

The October 4 review used `art_pacing.thawrec` from tick 1100, Follow scientist
0 at zoom 2.3, world only, 1920 by 1080. Both the previous and revised builds
recorded six seconds at 30 capture frames per second, at 30 and 60 replay ticks
per real second. Each clip has all 180 decoded frames. Whole frames and
900-pixel versions were inspected, including consecutive decoded movement and
stop transitions. For example, with a raw-video FIFO and encoder prepared as
described in [capture acceptance](../../tools/viewer/MATERIALS.md#acceptance):

```sh
thaw-viewer --frames tests/art_fixtures/art_pacing.thawrec --at-tick 1100 \
  --camera follow --follow 0 --zoom 2.3 --world-only \
  --screenshot-size 1920x1080 --wait-frames 20 \
  --clip /tmp/thaw-gait.fifo --clip-seconds 6 --clip-fps 30 --clip-speed 30
```

The first candidate froze a raised boot while an arrived Move command remained
active. Its replacement blends the known stationary interval into idle.
Consecutive frames at ticks 1300 through 1316 show gradual settling; by tick
1350 both stopped scientists stand grounded. The reviewer observed reduced
skating during travel and no abrupt transition pop or reversed stepping alias
in the inspected sequences. Normal cadence remains brisk and doubled playback
is very compressed. Torso and backpack remain rigid, with short contact holds.

The four matched static cameras and vent mirror are byte-identical between
builds: full 12/12, follow 12/12, camp 12/12, vent 10/12. Existing vent value
gaps remain. Clips and full samples are local generated evidence under
`.cache/playable-worlds/gait-settle-review`; the sheet above records the moving
and stopped comparisons. This is neither a human playtest nor a full animation
acceptance.


## Helmet work model

The helmet camera's work model keeps the glove and instrument in the lower
right during gathering, processing, delivery, and repelling. Its sleeve now
extends out of frame toward the elbow rather than back toward the eye. The
sleeve tapers, and the glove and thumb use rounded geometry. Existing action
beats still determine the raise, strike, hold, and lowering; no new asset or
paid generation is needed. The tool tip remains the source of action effects.

The local review pairs three-second gathering, processing, and repelling
clips at thirty capture frames per second and thirty simulation ticks per
second. All ninety decoded frames per clip are retained for timing and
clipping inspection. The generated grove still uses its original seat record
at sequence 850, while the process and repel clips use the committed pacing
and fauna fixtures. Whole 1920 by 1080 and 900-pixel frames accompany the clips.
Independent review accepted the reduced obstruction and rounded mitten silhouette.
It inspected all 540 decoded frames chronologically, with selected interactions
and transitions enlarged to full 1920 and 900 pixels. No new mesh holes,
glove/tool separation, or geometry flicker were found. The five matched official
world frames are byte-identical: full 12/12, follow 12/12, camp 12/12, vent
10/12. Existing vent value gaps remain.

![Previous and revised helmet gathering, processing, and repelling](shots/helmet-work.jpg)

The cuff remains bulky and the sleeve featureless. Both versions retain abrupt
hand retractions and camera changes: processing retracts between decoded
frames 10 and 11 and returns at 14; repel changes view between 56 and 57.
Gathering also contains abrupt changes. The accepted geometry does not resolve
these motion defects or establish hand anatomy, tactile feedback, or human
acceptance. Complete clips and paired frames remain local generated evidence
under `.cache/playable-worlds/helmet-work-motion` and `helmet-work-review`.

## Helmet pitch transitions

The camera approaches its observed work pitch at the existing horizontal turn
limit of 270 degrees per simulation second. The integration uses a fixed
past-time grid, preserving repeated seeks and excluding later observations.
A missing repel target returns the eye toward its resting pitch over time.

A regression uses the committed fauna recording at ticks 2717 through 2807;
it covers the target change at tick 2774, limits consecutive pitch changes,
and requires acquisition by the recorded beam interaction. Repeated seeking
matches, as does a recording truncated at the playhead. An initial ninety-degree
limit removed the snap but failed visual review: the new repel target remained
off screen when the beam fired. The faster revision resolves that failure.

Independent review inspected all 540 decoded frames in paired three-second
gather, process, and repel clips, plus whole-frame comparisons at 1920 and
900 pixels. The threat is readable by frames 71 to 72 and behind the beam at
frame 75, recorded tick 2792. Gathering shows the work area by frame 12 and
readable tool interaction at frame 26; processing retains contact at frame 75.
No new tool separation, sleeve clipping, or geometry flicker was found.
Official static views remain pixel-identical and retain 46 of 48 checks.

Reproduce the clips using the capture command above with `--camera ego`,
`--clip-seconds 3 --clip-fps 30 --clip-speed 30` and these inputs:

- A granted-seat living-colony capture, gathering at tick 245.
- `art_pacing.thawrec`, processing at tick 235, scientist 0.
- `art_fauna.thawrec`, repelling at tick 2717, scientist 1.

The accepted local pairs are under `.cache/playable-worlds/helmet-pitch-fast-motion`
and `helmet-pitch-fast-review`. The cuff remains bulky and the sleeve plain.
Horizontal turns, position changes, and hand retractions remain abrupt;
processing removes the hand between frames 10 and 11 and restores it at 14.
This acceptance covers the vertical transition and recorded interaction
readability, not complete animation polish or comfortable human play.

# Scientist motion

Scientist walk poses now follow recorded travel distance rather than a fixed
wall-clock cadence. A slower route or stopped move slows or stops the gait;
faster movement advances it more quickly. An arrived Move command blends into
idle when its observed position stops, allowing the lifted boot to settle.
Pausing or seeking reconstructs the same pose and blend at the same tick.
Independent review accepted the focused gait and settling improvement. Stiff
joints, faces, and convincing long foot-contact holds remain unfinished.

![Previous and revised moving and stopped poses in whole game frames](shots/gait.jpg)

## Continuous body motion

The sim moves a scientist in straight steps: full speed on the first tick of
a move, a dead stop on arrival, and a corner taken in one frame. The viewer
now draws the suit on a body path instead (`thaw-viewer/src/art/motion_plan.rs`):

- **Eased starts, stops and corners.** The drawn position is the recorded
  path averaged over a short window of world time. A spectator's window is
  0.3 s centered on the playhead, so the suit stays where the sim put it on
  a straight run and only the starts, stops and corners soften. A focused
  seat and the first-person eye use a 0.2 s window that ends at the
  playhead. Like the recorded position on main, it reads no frame beyond
  the one the playhead is interpolating toward, so a seat cannot see a
  turn or a stop ahead of time; the cost is a 0.1 s lag. A
  held (snapped) or unknown position cuts the window, so a last-known
  teammate marker never glides along a path the seat did not see. The
  station apron step, which swings a suit up to 45 units sideways near the
  station, is averaged over the same window.
- **The gait matches the body.** The walk cycle reads the distance walked
  over the same window, so the stride slows and stops with the suit.
- **Turning.** The suit turns at the first-person eye's bounded rate (270
  degrees a second) toward its walk or its work, in both views, instead of
  snapping to face the work when a beat starts. A spectator's suit reads the
  path 0.1 s ahead, so it leads into a turn; a seat's does not.
- **Reach.** During a gather, deposit or process beat, a two-bone solve on
  the upper arm and forearm (`fx::bones::two_bone`, wrist as the end) moves
  the hands from the clip pose to the work. The reach peaks at the beat's
  impact, the tick its sparks and sounds land, and eases out with the beat.
  Gathers and deposits use both hands a shoulder apart, a process the right.
- **Cargo hand-off.** A deposit keeps showing the scientist's earlier cargo
  until the impact while the canisters slide from the back rack to the right
  wrist, then hands them over.

To see it, compare `--frames tests/art_fixtures/art_pacing.thawrec --camera
follow --follow 0 --zoom 4 --paused --at-tick 246` on main and on this
change (below: main left, new right; the pink scientist holds the canister
out at the hand). Clips show the eased starts and corners better than stills.

![Deposit reach before and after](shots/motion_deposit_reach.jpg)

Metric: scientist screen acceleration in a fixed full-map camera, from the
`--clip` log (`art_pacing`, 12 s from tick 0, 30 fps; pixels a frame
squared in 1920x1080 viewport pixels; it includes the walk bob):

| | main p95 | main max | new p95 | new max |
|---|---|---|---|---|
| scientist 0 | 3.44 | 7.00 | 1.33 | 3.96 |
| scientist 1 | 5.60 | 18.89 | 2.18 | 4.63 |

With the motion metrics (`tools/viewer/motion_check.sh` from the motion
metrics work, run on main merged with each side; suit meters):

| clip | number | main | new |
|---|---|---|---|
| iso_follow | scientist velocity pops | 82 | 0 |
| iso_follow | scientist accel p95, m/s2 | 1321 | 266 |
| iso_follow | foot slide p95, cm/s | 5295 | 3348 |
| iso_work | scientist accel p95, m/s2 | 160 | 45 |
| iso_work | foot slide p95, cm/s | 707 | 495 |
| ego_walk | camera jerk p95, m/s3 | 2842 | 1441 |
| ego_work | scientist accel p95, m/s2 | 273 | 72 |
| iso_work | slide per contact p95, cm | 108 | 131 (worse) |
| ego_work | slide per contact p95, cm | 129 | 161 (worse) |
| iso_follow | scientist pair overlap share | 2.7% | 6.2% (worse) |
| iso_follow | hand to work at the action tick, m | 2.40 | 2.75 (worse) |

The worse rows have known causes. Slide per contact rose on this change
alone because the clip then still switched on the recorded travel while
the eased body drifted at the ends of a move. The animation library work
now switches walk and stand on the eased body speed, which brings slide
per contact below main on all four clips. The pair
overlap comes from two scientists passing at the station: in this fixture
they walk out and back in an eighth of a second at 540 units a second,
which the window averages into a shorter excursion where they cross.
Avoidance is later work. Hand to work is measured at the action tick, where
the reach has not started; over each beat the solve brings the wrist 0.6
to 1 suit meter closer, but most work points stand 1 to 2 suit meters from
where the sim puts the scientist, beyond arm's reach.

Limits:

- The reach timing is the beat's impact, not the recorded action tick. The
  beat starts at the tick the action resolved, so a peak on that tick would
  need frames the viewer does not have yet in a seat.
- The turn is rate limited, so a scientist that arrives facing away from its
  node turns for up to two thirds of a second before facing the work.
- A deposit away from the station reaches a point in front of the suit.
- The hands cannot touch a work point the sim leaves out of reach; a step
  toward the work during a beat would close it but slides the feet until
  a clip steps.
- `bevy_mod_inverse_kinematics` 0.12 builds against Bevy 0.19 but solves
  iteratively from the previous frame's `GlobalTransform` in `Update`,
  before the animation pass rewrites the pose, and pulls in `bevy_render`.
  The analytic solve here reads only this frame's local transforms, like the
  beat bends, so a pose depends on the tick alone.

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

## Measuring motion

`tools/viewer/motion_check.sh BIN` records four fixed clips, two isometric
and two first person, and measures planted-foot slide, the hand's distance
from the work when the action lands, camera turn rate, jerk and pops, overlap
between suits and with creatures, and sudden velocity changes. It fails when
a number gets worse than main's committed baseline. To include it in the
viewer gate, run `THAW_MOTION_CHECK=BIN tools/viewer/check_viewer.sh`. The
metrics, today's values, the targets taken from shipped-game conventions,
and what the check leaves out are in the
[motion reference bar](reference_bar.md).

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

The owner assessed the arm, held tool, and untextured surfaces as too crude on
October 4. They remain unfinished. The earlier independent review below covers
a narrower geometry correction. The [gameplay visual inventory](visual_gameplay.md)
records the close-view asset and interaction work still needed.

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

## Observed animal placement

Live continuous seats can carry an animal's observed position as well as its
species, state, and zone. The viewer interpolates those observed positions
between restricted frames. Older recordings without coordinates retain the
zone-based appearance. A currently hidden animal does not supply a future
position or a travel heading. Historical model observations remain unchanged.

Several feeding animals may share exactly one simulation coordinate. For
restricted human-seat replays, animals of the same species within two units
receive diagonal spacing based on the loaded model's horizontal bounds,
including hierarchy transforms, appearance scale, and pose scale. The gap is
2.2 times the radius plus two units. A weighted twenty-tick history eases
birth-related changes. The actual seat behavior is named `foraging`; older
records using `feeding` are also supported. This is a visual layout, not
flock physics; the recorded coordinates and gameplay ranges remain unchanged. Hidden current
animals and other species do not alter that spacing. A previously observed
animal leaving the frame eases out of the spacing history without retaining
a visible body or inventing its new position. Large or densely populated
creator species need their own scale review.

Tests use the actual `foraging` state and check model dimensions, parent
transforms, separation, gradual births, repeated seeks, unchanged records,
visibility filtering, observed departures, later hidden frames, different
species, and traveling animals. Independent review accepted all 540 decoded
frames across paired birth,
travel, and feeding clips, eight static camera pairs at full size and 900 px,
and corrected native input captures. Three grazer silhouettes retain ground
gaps through feeding and departure. All four official camera bands remain
46 of 48. The [contact sheet](shots/animal-placement.jpg) shows the sampled
colony; complete clips stay local under
`.cache/playable-worlds/observed-fauna-bounds-motion`.

Integration with the landed terrain, showcase, and helmet pitch was checked
again against the same accepted main build. Independent inspection of all 540
integrated motion frames and sixteen matched static views retained separation
and all 46 of 48 official camera checks. Complete integrated clips stay local
under `.cache/playable-worlds/observed-fauna-integrated-motion`. The integrated
native input sample `native-living_colony-71aab4c7` passes four checks and wins;
WebGPU `webgpu-living_colony-904b562e` and WebGL2
`webgl2-living_colony-39ead095` each pass seven and win at an actual 900 by 507
viewport with clicked Start and sound enabled. These are actual UI actions,
not direct protocol submissions. Strict native and WASM checks pass 428 tests.

The prior viewer cannot parse optional coordinates, so its comparison record
removes only that field from the same granted views. The candidate reads the
untouched record. This is an optional-coordinate ablation, not a different
world or action schedule. A first spacing trial was inactive because its
fixtures used `feeding` instead of the simulator's `foraging`; pixel review
exposed the unchanged output before acceptance.

Newborns still appear at full size, travel has stiff root motion and sliding
feet, and a smaller animal can overlap a scientist's boots. The actual native
helmet view contains a cropped animal partly behind the HUD; useful whole
animal framing remains open. Spacing does not establish general avoidance of
scientists or props, flock physics, or human acceptance. Root placement does
not add skeleton clips to an unrigged creature.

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

## Authored animal clips

Creators can stage ordinary skinned GLBs with named idle, walk, and feeding or
attack clips. The [animation author guide](../../tools/viewer/ANIMATION.md)
describes the clip contract, consumed stride metadata, offline quadruped
prototype, and required in-game review. The bundled grazer retains accepted
texture data and uses the reviewed offline rig.

The October 4 staged grazer retains its accepted geometry and atlas. Independent
review accepted the corrected first pose and the bowed, stationary feeding
loop. A complete twelve-second slow-walk comparison was rejected: grounded
paws appeared to slide, and the head and feet snapped when walking changed to
feeding. Both versions have all 360 decoded frames, with full-size and 900-pixel
samples under `.cache/playable-worlds/grazer-slow-walk-review`. The source is
`target/grazer-motion/travel-record-slow-colony/seat.jsonl`, from seed 1209,
an unchanged recorded action schedule, and a slowed configured forager; it is
a motion fixture, not a winning mission or human playtest.

[Whole-frame walk, transition, and feeding comparisons](shots/grazer-motion.jpg)
retain three moments from the complete paired clips.

The accepted correction preserves low-speed travel heading, holds it through
stops, and eases observed pose changes over a quarter of a simulation second.
Independent review inspected all 720 chronological whole frames in twelve-second
A/B clips and 48 whole 900-pixel motion samples. Repeated stance and low swing
steps follow actual travel; the previous stop snap is absent, with the head
bowing gradually between frames 290 and 303. Shells, UVs, height, and visible
contact remain stable. The corrected local evidence is under
`.cache/playable-worlds/grazer-heading-blend-review`.

Eight latest static pairs were inspected at full size and 900 px, including the
vent mirror. Official counts retain 12/12 full, 12/12 follow, 12/12 camp seat,
and 10/12 vent seat, or 46 of 48 overall. Native actual-input run
`native-living_colony-e8b58c2b` uses the staged asset and wins four checks;
its six captures were independently inspected. Strict native and WASM checks
pass 434 tests, and thirteen offline rig checks pass.

Packaged native run `native-living_colony-2de0e737` wins four actual-input
checks. WebGPU `webgpu-living_colony-dd7727b1` and WebGL2
`webgl2-living_colony-f1c8591e` each win eight checks at 900 by 507, including
mouse helmet look and reset, visible mission actions, finite nonzero audio
output, and debrief sound controls. Independent review inspected all 26
screenshots at original size and whole 900-pixel native versions. Every
isometric grove shows continuous shell plates, head, and legs without missing
skin or gross deformation. Browser stills do not certify all animation states.
Reproduce with the colony commands in [selfplay](selfplay.md), using a viewer
or web bundle built with this runtime asset. Local build and input commands are
in `.cache/playable-worlds/grazer-packaged-play.sh` and its log.

Acceptance covers the observed slow walk, initialization, basic stationary
feeding, and stop into feeding. Turns, feeding back into walking, every travel
speed, and arbitrary-slope contact remain unreviewed. Helmet animal readability
remains open: the generated view clips the head and feet below the frame and
the native grove shows a partial animal beneath the HUD. Central scientist and
animal overlap also remains. These limits do not establish complete animation
polish or human enjoyment.

## Small-world follow framing

The local isometric seat camera bounds its base view height between 240 and 320
world units before the player's wheel zoom. Previously a tiny map could magnify
the scientist until its torso and station filled the viewport. The same local
framing now applies to all art-mode human seats. Full-map analysis, classic
presentation, and helmet views retain their existing fits.

[Whole-frame comparisons](shots/local-camera.jpg) show a two-site creator world
and the five-site introduction using identical records before and after the fix.
Independent review inspected all eighteen paired original frames and their
900-pixel versions, including the four official cameras and mirrored vent seat.
The two-site view restores the scientist's complete body and surrounding work;
the five-site view gains the dome, tanks, survey apparatus, and open ground.
The selected scientist remains about 15% and 13% of frame height respectively.
Twelve-site and forty-site comparisons and every official camera are
pixel-identical. Official checks remain 46 of 48.

Native actual-input run `native-first_supply-a91cb55f` with one scientist and
scripted supply companions passed seven checks and won: travel, gathering,
processing, delivery, both views, radio, and reconnect. Its ready, field,
radio, reconnect, and debrief captures were inspected at full size and 900 px.
No open-menu image was supplied, so this review makes no menu acceptance claim.
The strict viewer native and WASM checks pass with 431 tests and two ignored.

Local reproduction inputs and commands are in
`.cache/playable-worlds/small-world-camera-review`, the paired capture wrapper
`small-world-camera-static.sh`, and its log under `.cache/playable-worlds/`.
The tiny record is `target/grazer-motion/travel-record-two-sites/seat.jsonl`,
follow scientist 0 at tick 130 and zoom 2.3; introduction uses the admitted
`target/current-worlds-explorer-captures/first_supply` at tick 50. Larger samples
use colony at tick 250 and reports at 2100.

This acceptance covers local framing. Suit facets, crystal and station
surfaces, scientists obscured by props, labels crossing terrain, sparse helmet
scenery, and animal overlap remain. Still frames do not prove animation quality.

## Work completion and delivery

Gathering and processing completion keep their actual result effects without
restarting a long hand pose when the start was already observed. Previously
processing at tick 205 could hide the immediate delivery at 206. If a display
refresh misses processing's start, its completion uses a short pose so the
following delivery still fits the action queue's delay limit. This changes
presentation scheduling, not simulator timing or player commands.

[The delivery comparison](shots/work-completion.jpg) uses the same legal
emergency seat record and authored equipment before and after the correction.
Independent review inspected all 1,440 chronological frames across gathering,
processing, delivery and repel, with selected whole 1920 and 900 pixel pairs.
The correction removes stale repeated mining and shows delivery turning toward
the dome entrance instead of continuing processing toward the stack. The five
official static pairs, including the vent mirror, retain 46 of 48 checks;
full and follow change the work pose and show the delivery ring, while the
three seat pairs have no visible change. Strict native and WASM checks pass
438 tests with two ignored. Tests also retain result events and rewind
behavior, and cover a missed start followed immediately by delivery.
Actual native Start, travel, gathering, processing, delivery and repel input
won five checks in `target/ui-selfplay/native-field_emergency-2f389c29`.

Local evidence is `.cache/playable-worlds/work-beat-review`, its capture wrapper
`work-beat-review.sh`, and `work-beat-static-review` under the same directory.
The source is `target/current-worlds-selected-travel-captures/field_emergency/seat.jsonl`;
clips start at ticks 30, 110, 200 and 440, use quarter-speed 15-tick playback
at 30 frames per second, and retain 120, 180, 180 and 240 frames per version.

This accepts incremental scheduling. Delivery still uses an empty fist with
rigid fingers, processing lacks a distinct receiving port, harvesting lacks
a convincing withdrawal, and the close cropped creature and tool still vanish
abruptly at the end of repel. These remain in the [visual inventory](visual_gameplay.md).

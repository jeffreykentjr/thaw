# Motion evidence validation

The motion check must reject a failed recording or a missing actor or action,
rather than scoring its absence as an improvement. This change protects the
camera and animation review workflow; it does not certify asset quality.

## What the checker now requires

- Frames arrive in order, start at zero and are contiguous. Ticks advance at
  the fixed clip stride, allowing only a shortened final step and final hold
  at the recording's last tick. The baseline binds the frame rate, stride,
  number of advancing frames and last advancing step. Playing faster and
  holding the final tick early cannot improve the score.
- Positions, rotations and scales are valid finite measurements. Camera
  rotations are unit quaternions.
- Camera modes match the reviewed clip. Drawn scientist and bone sample
  counts cannot fall below the baseline, and each named hand-reach or
  first-person work case must still be measured.
- First-person contact uses the propagated view-model transform, including
  camera effects. The requested point from the pose system is not substituted
  for the rendered attachment.
- Each physical contact case and the worst physical contact retain their
  measured distance allowances. A repel is ranged: its target distance is
  reported, and its case must be present, but it is not a hand-touch gate.

Existing numeric gates and their allowances are preserved. Coverage and the
new contact measurements were added from five integrated-main captures with
the logger correction alone. This is an extension of the measured evidence,
not acceptance of worse camera numbers or satisfactory action contact.

## Reproduction and results

Base build: main `a95a36ce0d226b3b297ceb699f57cb8c9a6898d6`, plus this
change to `devtools.rs`. Build `thaw-viewer` in release mode with its default
features. The five fixtures, start ticks, cameras, zoom, frame counts and
30 fps capture schedule are specified in `tools/viewer/motion_check.py`.
Use a private 1920x1080 headless Mutter display and run from the checkout:

```
PYTHON=$PWD/.venv/bin/python JOBS=1 tools/viewer/motion_check.py BIN OUT
.venv/bin/python -m pytest -q tools/viewer/test_motion_metrics.py
```

Recorded on October 5 in
`~/Documents/scratch/thaw-presentation-validation/.cache/continuation/contact-motion/`.
The local synthetic suite has 38 passing tests. Before the repair, ten added
regressions failed because duplicate frames, missing cases, or absent contact
were accepted. The viewer's release suite passed 561 tests with four ignored,
and release clippy passed. The logger-only captures retain all old numeric
measurements and expose these integrated-main failures:

| Clip | Measurement | Main | Existing baseline | Allowed maximum |
| --- | --- | --- | --- | --- |
| First-person work | Linear jerk p95, suit m/s cubed | 4929.241 | 4629.125 | 4862.581 |
| First-person fauna | Angular jerk p95, degrees/s cubed | 30308.037 | 15129.535 | 15896.012 |

The camera repair is separate; these limits were not raised. All other old
numeric gates and all added coverage checks pass on the logger-only captures.

Independent review found two additional gaps: a doubled stride followed by an
early hold could match the frame count and tick endpoints, and malformed work
vectors could be silently truncated. The clock binding and exact three-value
checks close those gaps. Their regressions also preserve legitimate final
clamps and reject a changed frame rate. Clock metadata was read from the same
logger-only captures without changing any existing numeric baseline entry.

## Limits

The baseline still contains poor hand and tool distances. Its first-person
work clip has a worst physical distance of 4.864 suit meters, and the walking
fixture's process case is 6.388 meters away. Those readings direct the next
contact and framing work; they are not a claim that gathering or processing
looks finished. The bone sample guard detects disappearing evidence, not
whether a loaded mesh is attractive, unoccluded, or comfortable to play.
Independent full-motion visual review and browser input checks remain required.

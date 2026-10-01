# P6 offline seat frame slice

`tools/seat/offline_capture.py` renders filtered seat messages through the
viewer's existing native offscreen screenshot path. It accepts a raw P6.1
snapshot for state lineage, checks that its tick equals the selected
`SeatView.obs.tick`, and never passes full world state to the viewer. The seat
path has no spectator overlays. `--follow` and screenshot camera snap make the
scientist camera independent of wall-clock easing. The output records the
source and canonical world hashes, source seat-message file, filtered view and
prefix hashes, viewer
binary hash, exact tick and `sim_time`, PNG hash, decoded RGBA pixel hash,
resolution, and selected seat message sequence.

For one frame:

```
.venv/bin/python tools/seat/offline_capture.py \
  --seat-messages SESSION/seat_io.jsonl \
  --world-snapshot BUNDLE/snapshots/tick_00000001.msgpack \
  --viewer-binary PATH/TO/thaw-viewer --seat 0 --tick 1 \
  --size 1440x860 --out-dir OUTPUT
```

For a fixed tick interval, use `--snapshot-dir BUNDLE/snapshots`,
`--ticks 1,61,121` and `--interval 60`. Every requested tick must have its own
filtered view and raw snapshot. A missing tick fails before any image is
written. Each frame is rendered separately at its exact post-tick state; no
frame is held or interpolated. The writer still needs to decide how the sim
tick interval maps to its pinned video frame rate.

The optional `--alternate-hidden-snapshot` negative gate permits exactly one
unseen route's saved components to change, while every other world field and
the filtered seat prefix stay fixed. It renders both frames and compares
decoded RGBA bytes. A local free fixture changed hidden route 2 from frozen
and traversable to flooded and blocked at tick 1: canonical world hashes
`ad85c9e560e2` and `e008bc9fa762` differed, while both 640 by 480 pixel
hashes were `8061920b77f0` on the AMD Vulkan viewer. A separate two-frame
capture at ticks 1 and 35 produced different pixel hashes, so the control
did not pass on a blank or held frame. Run the GPU test with
`THAW_VIEWER_BINARY=PATH .venv/bin/python -m pytest -q
tools/seat/test_replay_session.py -k p6_hidden_route`.

This slice uses a retained seat-message capture. Historical P1 to P4 model
traces may not have such a capture, so an offline `SeatObservation` projection
from a reproduced world remains necessary. Matching tick numbers alone does
not prove that an arbitrary capture came from the supplied world snapshot;
visible-object alignment and full replay-bundle lineage remain open gates.
The screenshot still includes the seat HUD and uses the current native viewer
art. Large frame sets, LeRobot encoding, and renderer pixel tests on CI remain
outside this slice.

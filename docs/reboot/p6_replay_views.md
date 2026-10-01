# P6 replay to filtered seat views

`tools/seat/replay_views.py` bridges a passed P6.1 state timeline to the
viewer's seat-message input. It starts a fresh sim with the exact source
config, seed and binary, dispatches only the source commands at their recorded
landing ticks, and checks every canonical post-tick snapshot hash against the
passed P6.1 report. It never calls a model, human or scripted controller.

The bridge attaches the runner's `FogTracker` before the first recorded tick,
processes every scientist's observations in tick order, and calls the existing
`human_seat.build_seat_view` at requested ticks. That builder passes through
the same `fog_view`, memory and typed allowlist used by a live human seat. Raw
world snapshots remain in the verification path and are never serialized
into the emitted `hello` and `view` messages.

```
.venv/bin/python tools/seat/replay_views.py \
  --trace TRACE.jsonl --source-report P6_BUNDLE/report.json \
  --sim-binary PINNED/thaw-sim --seats 0,1 --ticks 1,61,121 \
  --out-dir OUTPUT
```

The output has one `seat_<id>.jsonl` per requested scientist and a report
with the source hashes, condition, seed, captured ticks and number of
timeline ticks verified. The report also pins the direct Python replay and
seat-projection source files; these hashes identify the projection code used,
but do not assert a complete dependency lockfile. Each seat file has one
capture-only `hello` followed
by the requested filtered `view` messages. A source run's human-seat arm is
retained when present. For model-only histories the arm and teammate names
are neutral capture metadata, with no controller inference or hidden identity
disclosure; the empty system prompt and tool list are not original run data.
The original command and message events remain in the source trace and need
separate P6.3 alignment.

A free fake-provider session with one seat bot and one scripted teammate
matched the live seat capture's complete filtered observation dictionaries
at ticks 1, 17, 18 and 35. The bridge verified all 178 snapshotable ticks in
that replay, produced views for both scientists, and its generated seat file
rendered in the native viewer at tick 35.

The checksum-verified P4 `quiet_luna` model trace is a first historical
end-to-end source. Its indexed P6.1 report has SHA-256
`78b2d4023dd651097a5fe50e9910b22674b79492e2ec4048a1f73d89b17f3762`.
The bridge rechecked its manifest, checksum index, source files and every one
of 10,792 replay ticks, then emitted two post-tick views (ticks 1 and 60) for
all three scientists. The seat file hashes are recorded in the bridge report,
SHA-256 `11bfaaaa9f63d70b40dc663276c3cda22645c25b5114277cd9981c4a5c2e7cee`.
The offline viewer captured fixed 640 by 480 frames for all three seats at
both ticks. For seat 0, the two pixel hashes are
`c023cf250694e51d1f2b38f9973e8a54d61c7f281541701e79512adbfb13edd5`
and `ecedf4bc25bd934cfd929d587781563b8da0df313dc2f7e7dcc39ab303528d11`.
Each frame's selected view tick and world snapshot tick match the requested
tick; the viewer received only the filtered seat file. The source's
perception range makes all seven routes visible to every seat, so this
historical run cannot serve as a hidden-route pixel negative control. That
control remains covered by the free offline renderer fixture.

The indexed P4 manifest and checksum list independently record the runner
commit and original sim binary digest. Flat archive files remain eligible only
when their hashes match those committed records. Other historical traces need
their own artifact and binary checks before replay.

The P6 producer also assembled a second capture from the same P4 source at
ticks 10,791 and 10,792, the last two replay ticks. This schedule is exactly
2 FPS at the source's 2 ticks per second and includes its last command,
which landed at tick 10,791. The replay report SHA-256 is
`be9b9a5ef171ddce0cb9e500e22e6070fc3c8f670d146bc4e8589a4d34849403`;
the seat-view report SHA-256 is
`b1700c41254bcf79d411475e7b941e2e88330e8aed0523fff1038d5e25eae363`.
All six 640 by 480 frames passed the offline capture check. Producer tip
`09ec5128` wrote a local LeRobot 0.6.1 dataset whose export manifest SHA-256
is `390336a099e31c7baf29c190975eff3d261d490bcc8bc17106bab09c27df7448`.
The official loader reopened its published path and the verifier passed:
two rows, three seat videos, exact state hashes, and 508 original actions
(137, 230 and 141 by seat) in the first row. The second row has no action.
This is a terminal two-frame sample, not temporal coverage of the full
episode. The source has no send events, and the producer does not yet
establish delivery or receipt coverage. The PNGs and dataset remain in
private temporary storage outside Git.

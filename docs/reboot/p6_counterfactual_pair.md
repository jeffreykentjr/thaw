# P6.4 snapshot pair slice

`tools/seat/counterfactual_pair.py` takes a raw snapshot, a passed P6.1 replay
report for historical sources, exact wire dispatches indexed by landing tick,
and a pinned sim binary. It requires the snapshot's raw and canonical hashes
to equal the report's timeline entry at the branch tick before forking. The
report's source identity must equal the caller's source, and its SHA-256 and
condition are recorded in pair lineage. A free no-model fixture can omit the
replay report only with an explicit fixture label and no historical source
fields. Pass the historical report path as `source_replay_report`.

The dispatch schedule after the branch tick is supplied by the caller. This
slice does not compare it with the original trace or compare the control
continuation with later P6.1 timeline rows. Historical lineage verifies only
the starting snapshot. The report labels every baseline as a new-schedule
fork, with `historical_continuation_verified: false`, even when the null pair
passes.

The runner restores the snapshot into two fresh processes and runs the
identical schedule. Every
post-fork serialized snapshot must be byte-identical before an intervention
run is allowed. The report also records canonical hashes and named RNG stream
positions at each tick.

An optional intervention adds exactly one existing wire action at one tick.
The two branches must agree at the branch tick, and a canonical state change
must first appear after the intervention dispatch. Callers must declare which
named streams are unrelated; any difference in those streams rejects the pair.
The API records pair ID, source lineage, source snapshot hash, measured config
and binary digests, schedule hash, seed, tick rate, controller version, action
payload, and branch tick. The source must pin the config name and digest,
binary digest, seed and tick rate; those are checked against the inputs before
any fork. Caller-provided source and controller fields remain provenance
assertions. The pair runner does not run policies or generate frames; the
separate gate below renders only a verified null control.

The free test uses `fog_r60_1x` with seed 7, forks at tick 3, and sends a note
at tick 3 in only one branch. Its five named RNG streams stay aligned.
The free no-command-tail renderer gate below checks one null pair; broader
branch rendering and P6.3 dataset linkage remain open. One P4 quiet_luna source
has a checksum-verified trace, log and metrics and an independently identified
matching release binary. Its one-tick null fork passed, but no historical
rendered pair has been produced; other sources need their own eligibility proof.

## Free rendered null-pair gate

`run_pair` can optionally retain raw control and null-repeat snapshots at
declared capture ticks with `snapshot_dir` and `capture_ticks`. The default
report remains hash-only. The retained records name each file and its raw and
canonical SHA-256, and the two restored branches must already pass the
byte-identical null gate before any file is written.

`tools/seat/null_frame_gate.py` consumes that pair report, its passed P6.1
source report, a source-bound `replay_views` report and filtered seat file,
and the native viewer binary. It accepts only a **no-command source tail**:
the pair schedule must be empty, the source trace must have no dispatched
command from the branch tick through the selected frame, and both restored
canonical timelines must match the P6.1 source at every intervening tick.
It also verifies report, trace, seat-file and retained-snapshot hashes before
rendering. Each branch is rendered separately with the same filtered source
seat prefix. The report records both world and pixel hashes and passes only
when the actual decoded RGBA pixel hashes agree. Full world snapshots are
used for lineage checks and never sent to the viewer.

For a report and view bundle already produced by the free test, run:

```
.venv/bin/python tools/seat/null_frame_gate.py \
  --pair-report PAIR/report.json --source-report REPLAY/report.json \
  --view-report VIEWS/report.json --trace TRACE.jsonl \
  --seat-messages VIEWS/seat_0.jsonl --viewer-binary PATH/thaw-viewer \
  --seat 0 --tick T --size 640x480 --out-dir FRAMES
```

The free fixture gate in `tools/seat/test_replay_session.py` uses an exact
replayed fake-provider source and a one-tick restored no-command tail. Its
native test requires `THAW_VIEWER_BINARY`; without that binary CI runs the
pure refusal checks and skips the pixel comparison. A changed schedule,
intervening source command, changed branch state or altered seat file fails
closed. This gate does not certify changed-schedule forks: a sim snapshot
does not preserve the runner's FogTracker seat memory, so those branches
require separately reconstructed and verified filtered views. It also does
not export a non-null pair or establish historical P1 coverage.

One local native free check passed at 640 by 480 pixels. Its generated report
records the exact simulator, viewer, world and pixel hashes. The result is
same-machine evidence, not a cross-GPU pixel guarantee.

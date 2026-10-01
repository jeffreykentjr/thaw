# K1 first certification card: P2 B1a

Status: first implementation slice, 2026-09-27. This binds the K2
`resource_plague` declaration's `P2 B1a` ID to a machine-readable card. It
does not claim that the whole certification library or benchmark loader is
complete.

The single command is:

```
.venv/bin/python tools/certify.py \
    --card docs/reboot/certification/p2_b1a.json \
    --sim-binary target/release/thaw-sim
```

The command checks source artifact hashes, reconstructs `deplete_1x` as one
scheduled plague added to its twin, recomputes the predeclared seven-tick
selection rule from 30 paired scripted seeds, checks the DP oracle and replay
gate, and runs the committed witness condition with the specified binary. It
emits one JSON report. Without `--sim-binary`, it checks archived evidence but
marks the witness `not_run` and the mechanic uncertified for this execution.

The original P2 gate arm did not show model discrimination. The card carries
that failure and the command reports `benchmark_admitted: false`, even when
the scripted, oracle and witness checks pass. The card's legibility status is
archived evidence, not a new model call. `require_benchmark_admission` is the
guard for a later platform scenario loader; no existing episode path is
changed by this slice.

Further K1 work adds the remaining gate adapters and cards and representative
CI witness runs. K4 already guards benchmark admission at its scenario
resolver. The plugin access validator and migration of other mechanics remain
K2 work. Existing witness references and registered P2 thresholds are unchanged.

## Two-condition free development check

The same command now accepts more than one card. This example rechecks the
plague card and the existing three-scientist scale condition using one shared
P2 witness run:

```
.venv/bin/python tools/certify.py \
    --card docs/reboot/certification/p2_b1a.json \
    --card docs/reboot/certification/p2_b2b_n3_dev.json \
    --sim-binary target/debug/thaw-sim
```

The scale card checks that `scalem3_1x` is the declared N=3 transform of its
N=2 reference. It reads the committed free scripted rows for both conditions,
requires seeds 1 through 30 and the declared per-scientist K=16 cell, and
recomputes the 0.9 median hold gate. It verifies the committed oracle schedule
with the optimizer. The two cards share one invocation of the
committed `p2_axes.json` witness. Without a sim binary, both witness fields are
`not_run`.

This is a development check of one B2b member, not the complete scale ladder
or a certified K2 mechanic. Luna failed the archived scale legibility entry,
so no scale model run followed. The plague model-discrimination gate also
failed.
Both cards therefore report `benchmark_admitted: false`; the command never
starts a paid model run or changes a witness reference. CI checks the archived
gates without requiring a local sim binary.

A free local run of the command above passed construction, scripted and
witness checks for both conditions in about one minute. The model and
benchmark statuses remained failed or not run as stated above. The JSON
report includes the binary digest for that invocation.

## Four-scientist scale development check

The same command can check both scale-ladder members and the matched
two-scientist reference in one run:

```
.venv/bin/python tools/certify.py \
    --card docs/reboot/certification/p2_b2b_n3_dev.json \
    --card docs/reboot/certification/p2_b2b_n4_dev.json \
    --sim-binary target/debug/thaw-sim
```

The four-scientist card reconstructs `scalem4_1x` from the matched N=2
configuration, rechecks its committed 30-seed per-scientist K=16 scripted cell,
and requires the member and reference medians to stay at least 0.9. Both scale
cards rerun the DP optimizer's fast `--verify-only` path on their schedules.
With a sim binary, the two ladder members share one live determinism witness
call. The oracle schedule's positive buffer margin and replayed win are
separate checks; without a binary, the replay status is `not_run`.

This checks development evidence for the existing scale ladder. Luna failed
the archived legibility entry and no model-discrimination run followed. Both
cards remain outside benchmark admission. The registered thresholds and
witness reference are unchanged.

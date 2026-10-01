# A1 first mechanic authoring template

Status: first A1 slice, 2026-09-27. `templates/mechanic/` gives a public
descriptor, a K2 declaration skeleton, a working built-in plague example and
a broken event-link example. This is a walkthrough of the current K2, K3 and
K1 contracts. It is not a general plugin loader or the independent-agent A1
acceptance gate.

From the repository root, build the simulator and run the free one-command
validation and certification walkthrough:

```
cargo build --bin thaw-sim
.venv/bin/python tools/author_mechanic.py \
    --descriptor templates/mechanic/resource_plague.example.json \
    --sim-binary target/debug/thaw-sim
```

The command checks the candidate K3 registry with the simulator's
`--check-content-registry` path. That path verifies the event's mechanic ID
against the compiled K2 declaration registry, but does not enforce the
declaration's ECS access list. Normal simulator startup now checks the
built-in plague effect's direct Bevy parameters against that list; the author
command and other mechanics do not get a complete access check. The command
then checks that the descriptor's
event, condition and K1 card IDs link, rechecks the card's archived sources,
construction, oracle and scripted gates, and runs the committed K1 witness
with the named binary. Its JSON report includes the descriptor, registry,
card and binary SHA-256 hashes. It makes no model calls and changes no
simulator state or witness reference.

For a fast structural and archived-evidence check, add `--archived-only`.
That skips the witness and reports `mechanic_certified: false` for this
execution. CI uses this form for the positive example and also checks that
`broken_event.example.json` fails with a named missing-event diagnostic.
The full local example passed the witness and reported
`mechanic_certified: true`, but `benchmark_admitted: false`: the original
P2 B1a model-discrimination gate failed. A validated descriptor cannot
override that result.

The authoring exercise added an eventless descriptor for opt-in vein shedding.
The validator now checks the mechanic ID against the binary's compiled
declarations and runs the built-in direct Bevy access check. It permits omitted
event, condition and card links, and reports certification as not provided in
that case. New event kinds still need compiled registry handlers; benchmark
admission still needs a certification adapter and evidence. The access check
does not inspect deferred commands or caller-prepared inputs. A K3 candidate
check validates data against compiled handlers; it does not install the
candidate in a binary.

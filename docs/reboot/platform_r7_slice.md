# R7 provisional scripted reference

Status: first R7 slice, 2026-09-27. This pins one free scripted reference
result at seed 42 for each of B1's three provisional tiers. The tiers share
the scenario resolver and controller settings already measured in B1. This
slice adds a portable result comparison and a live local sentinel; it does
not certify the tiers or claim oracle solvability.

From the repository root, build the simulator and run all three tiers with one
command:

```
cargo build --bin thaw-sim
.venv/bin/python tools/run_r7_reference.py \
    --sim-binary target/debug/thaw-sim \
    --out-dir /tmp/thaw-r7-reference
```

The command checks the pinned result in `scenarios/ladder_reference_v1.json`.
It writes `reference_report.json` and B1's materialized configs, logs and
resource measurement under `measurement/`. No model provider is invoked. The
default run covers Classic candidate, intermediate route and flagship route
at seed 42. To measure a changed build without claiming a match, pass
`--no-reference-check`; the report still records the binary SHA-256.

The reference records the outcome, survival ticks, decision steps and total
reward with each tier's resolved config and scenario hashes. A SHA-256 over
those canonical fields is the portable result fingerprint. The controller's
imported local helpers, measurement tool, runner and result parser also have
source hashes. The controller and result parser hashes are pinned; the model
prompt text is recorded but not pinned because the scripted controller does not
consume it. Prompt behavior is tested separately. The resolver
and certification adapter hashes are recorded while the effective config,
scenario and live tier results are compared. This allows unrelated adapter
extensions without rewriting the historical fixture. The run report records
the exact simulator binary hash and `reference_check: matched` or `skipped`.
A failed comparison does not emit `reference_report.json`. Wall time,
sampled RSS, local paths and the binary hash are excluded from the portable
fingerprint because they describe the host or build, not the terminal result.
The pinned binary hash documents the development build used to establish the
fixture; a different binary can pass if its result and source hashes agree.

On 2026-11-03 the reference was measured again after the scripted corruption
detector changed. All three portable result rows matched the previous reference;
the fixture now records the sources and simulator used for the new measurement.
The previous record remains in Git history. This ladder uses the blind heuristic,
not the revised detector; no corruption calibration is implied.

| Provisional tier | Seed 42 outcome | Survival ticks | Steps | Total reward |
|---|---|---:|---:|---:|
| Classic candidate | win | 3,000 / 3,000 | 127 | 22.0755 |
| Intermediate route | win | 18,000 / 18,000 | 753 | 96.6285 |
| Full flagship route | win | 36,000 / 36,000 | 2,964 | 309.1 |

The local sentinel runs only Classic candidate:

```
.venv/bin/python tools/run_r7_reference.py \
    --sim-binary target/debug/thaw-sim \
    --out-dir /tmp/thaw-r7-sentinel --ci-sentinel
```

It checks the same pinned source and result fields. The local debug run took
about seven seconds; the full three-tier debug run took about three minutes.
CI checks the fixture rows and pinned source hashes without
replaying them. A source or outcome change requires a reviewed new reference;
the `--no-reference-check` switch is for diagnostics, not an automatic update.

This one-seed reference is a regression target for a scripted policy. It is
not a baseline distribution, a difficulty ordering, an oracle proof, an RL
training result, or a language-agent result. R7 still needs those references
on certified tiers with explicit training budgets and evaluation seeds.

## Matched passive control

`measure_ladder.py` already runs every provisional tier with the maintained
heuristic and reports its outcome and runtime. For a paired free control,
run the same tier configs and seed with the existing passive Noop controller:

```
.venv/bin/python tools/compare_ladder_controls.py \
    --sim-binary target/debug/thaw-sim \
    --out-dir /tmp/thaw-r7-paired
```

This calls the unchanged ladder measurer for the heuristic arm, then gives
each materialized config to `passive_agent.py`. It prints both controllers'
terminal outcomes, survival ticks, and wall times for each tier and a final
JSON row list. The heuristic report remains under `heuristic/report.json`;
each passive run writes its own JSON result and log beside it. The command
defaults to seed 42. Use `--seeds 42,123` for a matched two-seed path check
or `--tiers classic_candidate` for the shortest smoke run. It makes no model
calls and does not alter the pinned R7 reference fixture.

The passive arm is a lower control, not an oracle or an estimate of agent
difficulty. Both arms can reach a tier's horizon, so a win in this small
development sample does not establish that the tier distinguishes policies.
Wall time also depends on the local build and host.

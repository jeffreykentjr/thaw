# Independent pre-run instrument review

Decision: REJECT pending one bounded finite-exit repair.

Target: `~/Documents/scratch/thaw-weather-supply`, pushed producer
`d1cc3281350e6a26c639204687f974ea8b414f05`, original declaration
`33ca5dca6`. During review HEAD and origin advanced to
`0513ee780b12b0e42e6e576c12c59144b22f3fd4`. I verified the complete diff:
one generated arXiv inventory comment changes 133 to 137 scenario files.
Producer, policies, configs and runtime remain byte-identical. This finding
therefore applies to both revisions. Fresh built-in reviewer; direct execution,
no delegated review and no implementing conclusions used as evidence.

## Blocking finding

`tools/experiments/run_weather_supply.py:170` admits the easier repeat from an
initial report containing unresolved right-censored cells. `summarize` calls a
240-row corpus `reference_screen_complete` even when `complete_uncensored` is
false. `validate_initial` checks that status and a failed holding requirement,
but never requires every source group to be uncensored. A low cap can therefore
be interpreted as a demonstrated holding failure and open the preset repeat.
The frozen card requires every cell to be uncensored and valid and binds the
repeat to a complete failed initial holding result. A capped lower bound does
not establish that holding failed.

Reproducer: `exit_probe.py`, output `exit-probe/result.json`. It creates only
synthetic 240-row metadata, with controls winning and competent-on capped at
tick 100. It calls the real summarizer and isolates `validate_initial` after
the verified-report return using an explicit local stub for the expensive
checker. Both groups have `required_holding=false` and
`complete_uncensored=false`; the repeat is admitted. No evaluation episode ran.
Require all groups' `complete_uncensored is True` before allowing the repeat,
including rejection of missing or malformed flags, and add a regression.

## Positive instrument evidence

All evidence and reviewer writes are under this `/tmp` directory. Repository
source and original raw traces were read only. Test caches and temporary files
were redirected here. Initial and conditional evaluation remain unexecuted;
no paid call was made.

Verified simulator SHA-256 values:

* Primary release: `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
* Retained development debug: `bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.

The actual full `--check` exited zero: all four original hosted raw sources
were validated and freshly replayed, then all eight capped rehearsal episodes
were reconstructed and freshly replayed with metric and final-snapshot checks.
`check.log` contains the resulting rehearsal-only report: eight episodes, no
failures, zero model cost/calls, synthetic tokens, no reference or model gate.
The Luna sources retain seed 8003; Sol retains seed 8004 and allowance-censored
historical prefixes. Raw SDK receipt, token/cost, sampler pool and replay
bindings were exercised, not merely read from source labels.

Independent `audit.py` and `audit-evidence.json` bind every captured production
source/config file from the repaired development corpus to the exact pushed
producer bytes. All nine production files match. The captured four-world test
differs from the current three-world completing test, as documented; it is not
used as a production-source identity. The four retained repaired full traces
pass actual-input reconstruction and fresh debug command/metric/score replay.
Their outcomes are three wins at 18000 and initial-on loss at 11366.

Independent arithmetic recomputed every sampled draw and fractional carry in
the eight rehearsal and four full development traces: 16468 billed windows,
including 182 summary windows and eight undelivered responses. The production
validator additionally reconstructs every ordinary and undelivered action from
its preceding actual rendered JSON, resetting factual input after compaction.
An independent simple-path enumeration checked selected power destinations and
explicit next hops using actual public prompts and tool JSON. Hidden snapshot,
future-weather and altered event-end decoys leave decisions unchanged; removing
the active public slowdown restores the direct first hop.

Independent readout recomputation matches all twelve traces. At first power
departure the observed multiplier precedes the command: Luna tick 7 then 16;
Sol tick 6 then 13. Aware-on dispatches zone 4; static-on and both controls
dispatch zone 3. The two static-on rehearsals have 30 and 28 sampled slowed-route
observations, respectively, versus zero for aware-on. These are sampled counts,
not exposure duration. Rehearsals have zero FuelRod deposits. The four full
repaired traces have 68, 20, 68 and 44 successful FuelRod deposit commands.

The shared helper changes preserve both old direct policies: 31596 independent
old-versus-current decisions match across real captured public observations.
No old closed scientific corpus was modified or reopened.

## Contract and development adherence

I read CLAUDE, AGENTS, STATUS, the gameplay skill, the frozen card and its
development witness, and compared the original declaration to the current
contract. The matched world tests establish that each off world equals its
declared base plus route 7, and on differs only by route 3's 0.03 speed during
ticks [1,12000). No simulator or protocol physics file changed.

The pre-freeze destination correction changes the shared new policies' frame
consistently and preserves the old variants. Captured failed and repaired
sources retain the actual WIP bytes rather than pretending the base revision
reproduces them. The earlier failed authoring traces remain separate: initial-on
lost at 10878, other three won; saved replays report passes. I did not freshly
replay that superseded failed policy. Its source diff is the stated shared
intermediate-destination repair, not a weather/delay/seed search.

Initial-on is an unadmitted scientific candidate with no completing reference.
The negative result is valid development evidence, not an instrument failure
or established winnability. The three completing engineering profiles pass
fresh full release playthroughs; short live/replay tests cover all four
candidates. All 240 initial scientific cells remain required. The tick-space
1800 threshold, positive bootstrap lower bound, three holding/completion gates,
2000 resamples with seed 10301, censoring labels and no-model-admission behavior
match the card. The finite-exit defect above is the sole blocker found.

## Commands and results

Working directory for commands is the target checkout. Commands used the
repository `.venv/bin/python`; every invocation had
`TMPDIR=/tmp/thaw-weather-supply-instrument-review-20261101/tmp`,
`PYTHONDONTWRITEBYTECODE=1`, and the local cache directory. Sim-backed tests set
`THAW_SIM_BINARY` to the pinned primary release binary.

```sh
.venv/bin/python tools/experiments/run_weather_supply.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_weather_supply_20261101/rehearsal \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --check
.venv/bin/python -m pytest -q tools/experiments/test_weather_supply.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-weather --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-weather
.venv/bin/python -m pytest -q tools/experiments/test_weather_supply_winnability.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-winning --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-winning
.venv/bin/python -m pytest -q tools/baselines/test_llm_agent_per_agent.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-agent --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-agent
.venv/bin/python -m pytest -q tools/experiments/test_headless_clock.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-clock --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-clock
.venv/bin/python -m pytest -q tools/experiments/test_clock_source_probe.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-source --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-source
.venv/bin/python /tmp/thaw-weather-supply-instrument-review-20261101/audit.py
.venv/bin/python /tmp/thaw-weather-supply-instrument-review-20261101/exit_probe.py
```

Results: 14 weather tests (12.65 s), one three-episode completion test (40.31 s),
69 controller tests (43.23 s), 28 clock tests (25.69 s), 25 source tests
(0.07 s), all pass. Their CI registration places weather and clock tests in
the fast tier and the full completion test in the sim tier. Direct negatives
also reject omitted rich inputs/routes, wrong config hash, wrong hop/tool/args,
corrupt draw/carry, and two whole-check declaration mutations. The clock suite
exercises bad terminal/snapshot/summary/undelivered metadata, cost/row labels
and source provenance. Exact fresh development replay commands and per-file
hashes are in `audit-evidence.json`. The first independent script attempt
incorrectly indexed an absent optional undelivered content field; correcting
the reviewer script to use `.get` left raw files unchanged and the rerun passes.

Limits: this is bounded pre-run instrument acceptance, not corpus/scientific
acceptance or model admission. Full rendered-observation authenticity is not
proved by unsigned logs; reconstruction tests internal consistency and replay
binds dispatched commands and the required world projections. Terminal
score/metric replay does not establish whole-trace full-snapshot equality.
Current full CI was not independently rerun; the orchestrator is handling the
generated inventory comment failure. No files were committed or pushed by this
reviewer. A fresh completed-corpus review and archive verification remain due
after any authorized scientific run.

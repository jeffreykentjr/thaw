# Independent bounded repair review

Decision: APPROVE the pre-run instrument at pushed revision
`e35397f1f836e84d42cb37f764809aaaf1a0be73` on
`research/weather-supply` in `~/Documents/scratch/thaw-weather-supply`.
HEAD and the remote-tracking branch both resolve to that exact revision.
The original `REVIEW.md`, rejection reproducer and evidence are preserved.

The sole blocking finding is repaired. `validate_initial` now requires every
initial source group's `complete_uncensored` value to be exactly `True` before
testing the failed holding condition. This closes the path from unresolved
capped lower bounds into the preset easier repeat. The README makes that
existing requirement explicit and distinguishes historical timing-source
prefix censoring from evaluation-cell censoring.

I independently re-executed the original reproducer, redirecting only its
output directory to preserve the earlier result. It now raises
`weather repeat requires an uncensored initial screen` for the original
240-shaped capped report. `repair-original-exit-probe/result.json` records it.
`repair_audit.py` independently exercises thirteen admission cases: complete
uncensored natural holding failure remains eligible; False, None, integer 1
and missing uncensored flags are rejected; an actual summarizer-produced
240-row censored initial report is rejected; passed, incomplete, holding-pass
contrast-fail, changed source, changed report hash, easier-as-initial third
repeat and rehearsal inputs are rejected. These are synthetic metadata
probes, with an explicit local stub only at the expensive verified-report
return. They do not execute scientific episodes. The separate actual full
checker below runs in a fresh, unpatched Python process.

The actual full `--check` again passed, freshly validating and replaying all
four original historical raw sources and all eight existing capped rehearsal
episodes with the pinned release simulator. Its report is byte-identical to
the initial review's `check.log` (`cmp` exited zero). It remains rehearsal-only,
with zero model calls/costs and no model or reference admission. All fourteen
weather tests independently pass in 11.12 seconds against the pinned release
binary, including the added regression and all four candidates' short live
input/replay tests.

Runtime compatibility was checked directly, not inferred from the commit
message. The diff after the inventory-comment repair contains only the two
guard lines, regression additions, explanatory README text and retained
initial rejection report. Captured source/config hashes still match for all
eight unchanged production files. Parsing the weather producer before and
after the repair shows every top-level AST node except `validate_initial`
unchanged, including all runtime, policies, settings, cells, summarization,
inspection and checker logic. The guard diff was inspected in full. Evidence
is in `repair-audit-evidence.json`. The earlier 137 passing focused tests,
four independently replayed retained terminal traces, independent draw/carry
and route-readout checks, and old-policy compatibility comparisons therefore
remain applicable without repeating the full playthroughs.

Verified simulator hashes remain:

* Release: `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
* Development debug: `bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.

Commands executed from the target checkout, using repository Python and the
same `/tmp` temporary/cache environment as the initial review:

```sh
.venv/bin/python /tmp/thaw-weather-supply-instrument-review-20261101/repair_audit.py
.venv/bin/python -m pytest -q tools/experiments/test_weather_supply.py -o cache_dir=/tmp/thaw-weather-supply-instrument-review-20261101/cache/pytest-weather-repair --basetemp=/tmp/thaw-weather-supply-instrument-review-20261101/pytest-weather-repair
.venv/bin/python tools/experiments/run_weather_supply.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_weather_supply_20261101/rehearsal \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --check
cmp /tmp/thaw-weather-supply-instrument-review-20261101/check.log /tmp/thaw-weather-supply-instrument-review-20261101/repair-check.log
```

Logs: `repair-audit.log`, `repair-tests-weather.log`, `repair-check.log`.
All commands exited zero. Only this existing `/tmp` review tree was written.
The repository remains unchanged by this reviewer, with the preexisting
untracked rehearsal directory; no reviewer commit or push occurred.

No evaluation seed or paid call was run. This approves the bounded instrument,
not its scientific hypothesis, a benchmark, a model campaign or completed
corpus. Initial weather-on remains an unadmitted candidate with the retained
natural development loss. The complete declared initial evaluation is still
required, followed by a separate fresh completed-corpus review and the declared
archive verification. CI completion and merge are outside this bounded repair
review and remain the orchestrator's checks.

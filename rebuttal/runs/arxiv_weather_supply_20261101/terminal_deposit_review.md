Decision: APPROVE the bounded terminal-deposit replay instrument repair.

This is independent pre-run repair acceptance for repeating the entire unchanged 240-episode initial weather design in a new directory. It is not completed-corpus acceptance, a scientific result, permission to use the easier preset, or approval for paid/model work. All original initial episodes remain incomplete and excluded. A separate fresh completed-corpus review remains required.

Verified target and contract

- Checkout: `~/Documents/scratch/thaw-weather-supply`.
- Exact reviewed commit: `fb1ffae26e5a06d5affe3a184c7f79a3a43446b9`. HEAD, its upstream, and `git ls-remote origin refs/heads/research/weather-supply` agree. Working tree clean before and after execution. No source changes or commits by this reviewer.
- Original producer: `e35397f1f836e84d42cb37f764809aaaf1a0be73`.
- Simulator: `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`, SHA256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
- Read the red-team skill, target CONTRIBUTING.md, status board, batch README.md and INSTRUMENT_FAILURE.md directly. Read the implementing runtime probe scripts, but wrote and executed independent probes here.
- Verified all 1207 files against `runtime/terminal_deposit_repair/original-sha256.json` before and after execution. Manifest SHA256: `494096ce46bad5b8362d3c7464edfccb58549be467f0941d93d4b70662194204`.
- Original declaration SHA256: `dc4d28c43a731485f58a0a6d51f5aa5a86cda778494f4b019529cd3225804d5f`.
- Original rows SHA256: `1aebf230d6f6894418750fe2d42f0f92781adc98149b5fc87998a52f2384c99c`.
- Original report SHA256: `b59bcff9abccce80e88ab417545bfeac2394738f24a39835d17b5e411ba32f16`.

Findings, in severity order

No blocking findings in the bounded repair.

1. The new projection is restricted to a success/finished deposit pair at the one-tick advance to the scored terminal tick. It binds source dispatch metadata and arguments, scientist, target, current public receipt, and the complete action outcome in the reliable control snapshot. Snapshot tick, action timestamp, location, and empty deposited inventory slot are checked. It retains the exact receipt as report evidence. Explicit failure and other-action results remain ordinary comparison failures.
2. Both wrapper directions execute through the actual replay comparison integration. Seed 1025's recorded success projected to a forced genuine terminal wrapper; seed 1001's recorded finished projected to a forced ordinary success. Each replay executed 451 retained commands, had zero command/landing mismatches, and matched score, terminal tick/outcome, and all 18000 metric records. Each retained one `terminal_deposit_receipt` projection using an actual reliable snapshot. The observed native outputs themselves were respectively finished and success during these positive runs. Snapshot evidence is retained here; no source replay was overwritten.
3. Six independent full retained-trace replays include both positive directions plus corrupted source receipt and explicit-failure negatives in each direction. Each negative retained exactly one command mismatch and no projection, while score and metric references still matched. Thus matching aggregate references alone do not waive a command error.
4. An additional 34 direct helper probes mutated independently captured real snapshots/public receipts in both directions. Wrong before/after/score tick, scientist, target, receipt detail, public/snapshot slot, snapshot tick/scientist/target/receipt/timestamp/location, absent snapshot, explicit failure, and wrong tool all rejected. Existing focused tests cover further source metadata and wrapper inconsistencies.
5. Relative to the original producer, the only changed executable files are `tools/seat/replay_session.py` and `tools/seat/test_replay_session.py`. The source addition is the new helper and its result-comparison integration. There are no controller, policy, scenario, configuration, clock, latency sampling, or gate changes. The existing pending-move guard is identical by independent AST comparison; its focused regression cases pass.
6. Independently recomputed the original report from all 240 retained rows: incomplete, one error, `groups: []`, and no reference/model gate admitted. The original seed-1025 replay still has exactly its saved success-versus-finished mismatch and `passed: false`. Calling actual `validate_initial` on the original directory freshly validates its historical sources, then rejects with `incomplete weather instrument cannot pass verification`. The easier repeat remains closed.

Commands and execution evidence

All Python commands used target `.venv/bin/python`, cwd `~/Documents/scratch/thaw-weather-supply`, and this common environment:

```sh
export PYTHONDONTWRITEBYTECODE=1
export THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim
export TMPDIR=/tmp/thaw-weather-terminal-deposit-review-20261101
```

```sh
git rev-parse fb1ffae26 HEAD '@{upstream}'
git ls-remote origin refs/heads/research/weather-supply
git diff --name-only e35397f1f836e84d42cb37f764809aaaf1a0be73 fb1ffae26
git diff HEAD^ HEAD -- tools/seat/replay_session.py tools/seat/test_replay_session.py
sha256sum ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim

.venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/thaw-weather-terminal-deposit-review-20261101/pytest-seat \
  tools/seat/test_replay_session.py -k 'terminal or pending_move'

.venv/bin/python -m pytest -q -p no:cacheprovider \
  --basetemp=/tmp/thaw-weather-terminal-deposit-review-20261101/pytest-weather \
  tools/experiments/test_weather_supply.py

.venv/bin/python tools/experiments/run_weather_supply.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir ~/Documents/scratch/thaw-weather-supply/rebuttal/runs/arxiv_weather_supply_20261101/rehearsal \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --check

.venv/bin/python /tmp/thaw-weather-terminal-deposit-review-20261101/probe.py
.venv/bin/python /tmp/thaw-weather-terminal-deposit-review-20261101/final_checks.py
git status --porcelain=v1
```

- Focused replay suite: exit 0, 112 passed, 58 deselected, 0.74 s; `pytest-seat.log`.
- Weather suite: exit 0, 14 passed, 11.88 s; `pytest-weather.log`. Its four existing short development fixtures use seed 9001 and temporary output.
- Full weather `--check`: exit 0; `weather-check.log`. It binds and freshly replays all four historical source traces and all eight capped development rehearsal cells. Result remains `rehearsal_complete`, 8 episodes, no failures, zero model calls/cost, no admitted gate.
- Independent six retained-trace replays and 34 boundary controls: exit 0; `probe.py`, `probe.log`, `replay-*.json`, `negative-boundaries.json`, `native-output-*.json`, `snapshot-*.msgpack`, and `bindings.json`.
- Actual excluded-initial rejection, unchanged pending-move AST, code-scope and final hash/status checks: exit 0; `final_checks.py` and `final-checks.log`.

Limits and write scope

No new calibration/evaluation seed or model request was run. Retained seed-1001/1025 action schedules were replayed only as instrument probes. No original corpus file, source, policy, record, or saved replay/report was changed. Reviewer-created artifacts are confined to `/tmp/thaw-weather-terminal-deposit-review-20261101/`; pytest caches/temporary files are directed there and Python bytecode writes are disabled. The original full-corpus checksum manifest was verified again at the end.

This bounded review does not rerun the entire 240-episode initial design, establish holding/effect results, prove full terminal-snapshot equality, validate archive uploads, or replace CI/full unrelated test suites. The stored actual terminal snapshots support the narrow receipt proof; score/metrics remain the terminal world references. Future source changes invalidate this exact-revision acceptance.

# Independent completed weather-corpus review

Decision: APPROVE the repaired initial corpus's integrity and readout, and confirm
eligibility under the initial-result guard for the sole declared easier preset.

This review covers the repaired initial 240-cell corpus only. It does not accept
the excluded original attempt, any future corpus, a model result, an architecture
comparison, or paid work. Archive upload and versioned-download verification are
outside this review and remain the main thread's closeout check.

## Target and bindings

- Checkout: `~/Documents/scratch/thaw-weather-supply`.
- Producer and reviewed HEAD: `fb1ffae26e5a06d5affe3a184c7f79a3a43446b9`.
  HEAD, upstream, and the live remote branch agree.
- Contract: `rebuttal/runs/arxiv_weather_supply_20261101/README.md`, with
  `instrument_review_accepted.md`, `terminal_deposit_review.md`, the development
  witness, and the excluded-attempt failure record read directly.
- Corpus: `rebuttal/runs/arxiv_weather_supply_20261101/initial_repaired/`.
- Declaration SHA256:
  `6e903037e0a2672a50546cc4b853166c12156b37956e46118c92fd8dc8a6ca6b`.
- Rows SHA256:
  `ab4a1fe26743d4b94d7fe342cc0d73a37c41e57668c26dbc7a578af555eeadf5`.
- Report SHA256:
  `fbf0130554a479233edea3ab35b072b4a2e7af22c14ea9dbf17d4cece02aa1f3`.
- Release simulator:
  `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`,
  SHA256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
- `corpus-before.json` binds every one of 1207 corpus files, including all 1200
  raw cell files, rather than aggregate metadata alone. Its SHA256 is
  `6ff674d1d2470cd12c6ecc4d9d9013b3d59b67d57a15aae1b89c54016307c1d7`.
- The excluded original's 1207-file manifest, under the batch's
  `runtime/terminal_deposit_repair/original-sha256.json`, has SHA256
  `494096ce46bad5b8362d3c7464edfccb58549be467f0941d93d4b70662194204`.
  Every entry verifies. Its report remains incomplete with one error and no
  scientific groups. The original producer tag still resolves to
  `e35397f1f836e84d42cb37f764809aaaf1a0be73` locally and remotely.

## Findings and independently recomputed results

No blocking findings. The actual full fresh checker passes, and every corpus
file and original-attempt preservation hash remains unchanged after the audit.

The denominator is exactly two frozen per-scientist pools, two policies, two
worlds, and 30 world seeds 1001 through 1030: 240 unique cells and artifact
directories. All sampler seeds are world seed plus 4000, rate eight ticks per
sampled second, with independent streams for scientists 0 and 1. Every cell is
a natural terminal win or loss. There are zero instrument errors, zero caps,
zero censored evaluation cells, zero model calls, and zero new model cost.
Development playthroughs, rehearsals, historical source prefixes, and the
excluded original attempt do not enter this denominator.

The independent script reads the runner terminal result, terminal trace row,
saved score/metric witness, and raw trace for every cell. It reconstructs all
486018 ordinary decisions, including undelivered responses, using a separately
written policy reconstruction driven only by the preceding actual rendered JSON
and the actual seat prompt. It independently reproduces all 491486 sampled
draws and fractional clock carries, including 5468 summary windows and 472
undelivered responses. Compaction clears factual JSON before the next decision.
All token totals match the runner totals; tokens are synthetic. The raw traces
contain no issued hosted SDK request. This is a scripted sampled-delay screen.

The primary outcome is calculated per same-seed four-arm block, separately for
each pool, in integer ticks before conversion to survival fraction. The three
required holding conditions are the weather-aware arm with weather on and both
policies with weather off. Each needs a median of at least 16200 ticks and at
least one completing trace. All cells must also be valid and uncensored.

| Timing pool | Mean interaction, ticks | Mean survival fraction | Nominal paired 95% interval, fraction | Holding: aware on / aware off / static off | Reference gate |
|---|---:|---:|---|---|---|
| Luna-derived | 4877.666666666667 | 0.2709814814814815 | [0.25743518518518516, 0.28452777777777777] | fail / pass / pass | fail |
| Sol-derived | 5854 | 0.32522222222222225 | none, all 30 contrasts equal 5854 | fail / pass / pass | fail |

The independently implemented 2000-resample percentile calculation uses seed
10301 and reproduces the Luna bounds, equivalent to [4633.833333333333, 5121.5]
ticks. It does not manufacture an interval for the constant Sol contrasts.
Both interactions exceed 1800 ticks and have a positive lower bound or constant
contrast. Both overall gates fail because required weather-on holding fails.
This is a valid negative initial reference result, not an invalid experiment.

| Pool | Policy | Weather | Wins / 30 | Median survival, ticks | FuelRod deposit commands | Median episode team command gap, ticks | Scientist 0 / 1 median gaps |
|---|---|---|---:|---:|---:|---:|---|
| Luna-derived | aware | off | 30 | 18000 | 1765 | 29 | 41.75 / 42 |
| Luna-derived | aware | on | 0 | 8439 | 400 | 34 | 42 / 47.75 |
| Luna-derived | static | off | 30 | 18000 | 1765 | 29 | 41.75 / 42 |
| Luna-derived | static | on | 0 | 4049 | 0 | 41.25 | 42.5 / undefined |
| Sol-derived | aware | off | 30 | 18000 | 1885 | 25 | 35.25 / 34 |
| Sol-derived | aware | on | 0 | 9903 | 480 | 29 | 34 / 40.75 |
| Sol-derived | static | off | 30 | 18000 | 1885 | 25 | 35.25 / 34 |
| Sol-derived | static | on | 0 | 4049 | 0 | 33.5 | 35.5 / undefined |

Cadence counts actual dispatched world commands, not observation or summary
requests. There are 64645 total dispatched commands. An undefined gap means the
scientist has fewer than two commands; it is not imputed to zero. The table
reports medians of episode medians. Full per-episode and arm readouts are in
`independent-readouts.json`.

At the first power departure, every weather-aware on cell sees route 3's active
public multiplier before dispatching to zone 4. Static on and both off policies
depart toward zone 3. Recomputed slowed-route observation counts are zero for
aware on; static on has 8197 Luna-derived and 11814 Sol-derived scientist-1
observations, with zero successful FuelRod deposits. These are sampled
observation counts, not continuous exposure. No future event schedule is used.
Both on policies share all supply rules and differ only in current public
route-speed weighting. Every matched off policy pair, all 60 pairs, agrees in
its full metric-stream and score hashes, cadence, first hops, and deposits.
The same-seed arms share the expected per-seat sample sequence at every checked
draw. Eight retained first-departure frames also pass direct actual-policy
probes: inactive public speed restores zone 3; hidden-state and future-schedule
decoys do not change decisions; counters do not change decisions; empty input
after compaction chooses Observe; missing required route input rejects.

Source raw timing and costs were independently reconstructed from all four
original hosted traces, in addition to the actual checker's source validation.
Their sorted measured billed windows reproduce the exact retained pool values
and their trace, pool, and value hashes.

| Source | Source seed | Billed windows | Historical modeled team cost, USD | Source label |
|---|---:|---:|---:|---|
| Luna commander | 8003 | 911 | 0.8548033065 | terminal win at 18000 |
| Luna per scientist | 8003 | 2463 | 2.2530815835 | terminal win at 18000 |
| Sol commander | 8004 | 751 | 13.69739536 | allowance-censored prefix at 8504 |
| Sol per scientist | 8004 | 1477 | 26.4759572 | allowance-censored prefix at 7632 |

These four traces contain 5602 billed windows and 43.28123745 USD historical
modeled cost. This source subset is not the whole historical allocation ledger.
Both commander sources are bound and replayed but do not supply scientific
cells here. Sol's source prefixes are not terminal task losses. Marginal draws
from these one-episode pools do not reproduce chronology, context progression,
queueing, correlations, or a full-episode model latency distribution.

The producer, policy, rendering/request/runtime sources and all four configs
are byte-identical to the accepted original instrument revision where required.
The only executable differences since that acceptance are the separately
accepted receipt-bound terminal-deposit replay repair and its tests. Ten exact
production/config file hashes and the full changed-path check are retained in
`source-boundary-evidence.json`. The matched on/off config comparison confirms
that only the declared route-3 event differs; both contain the same route 7.
There is no policy, cell, source, threshold, or seed search during this review.

Thirteen local metadata negative probes reject missing/duplicate cells, wrong
sampler seeds, cost labels, synthetic-token labels, malformed censoring,
inconsistent censoring, failed replay labels, four unresolved/malformed initial
uncensored flags, and contrast-only failure as repeat admission. A synthetic
instrument error produces no scientific groups. The actual verified report
passes the isolated admission guard. The guard probes explicitly stub only
the expensive checker return and do not replace the actual fresh full check.

## Preset eligibility

The initial-based conditions for the sole declared easier preset are satisfied: every initial
cell is valid and uncensored, both groups fail required holding, and the complete
failed initial report and unchanged source identities are bound above. The
only eligible repeat is the declared `level0_1x` demand/buffer bundle, using
240 cells with fresh world seeds 1101 through 1130 and sampler seeds 5101
through 5130. Routes, weather, policies, pools, clock, caps, and interface must
stay fixed. It changes a bundle, not an isolated demand parameter. No repeat
was run by this reviewer. This review cannot accept that future corpus or
authorize model work. A failed repeated gate ends this weather card's model
work for the sprint.

## Commands and execution evidence

All Python commands use the target repository `.venv/bin/python`. The common
environment is `PYTHONDONTWRITEBYTECODE=1`,
`TMPDIR=/tmp/thaw-weather-initial-corpus-review-20261101/tmp`, and
`XDG_CACHE_HOME=/tmp/thaw-weather-initial-corpus-review-20261101/cache`.
The checker additionally sets `THAW_SIM_BINARY` to the exact pinned release.
Working directory is the target checkout.

```sh
git status --porcelain=v1
git rev-parse HEAD '@{upstream}'
git ls-remote origin refs/heads/research/weather-supply refs/tags/archive/weather-supply-original-20261101
git diff --stat e35397f1f836e84d42cb37f764809aaaf1a0be73 HEAD
git diff e35397f1f836e84d42cb37f764809aaaf1a0be73 HEAD -- tools/seat/replay_session.py

.venv/bin/python tools/experiments/run_weather_supply.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir ~/Documents/scratch/thaw-weather-supply/rebuttal/runs/arxiv_weather_supply_20261101/initial_repaired \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --check

.venv/bin/python /tmp/thaw-weather-initial-corpus-review-20261101/audit.py
.venv/bin/python /tmp/thaw-weather-initial-corpus-review-20261101/source_and_boundary_audit.py
.venv/bin/python /tmp/thaw-weather-initial-corpus-review-20261101/public_input_probes.py
.venv/bin/python /tmp/thaw-weather-initial-corpus-review-20261101/final_bindings.py
```

The actual full checker exits zero after binding and freshly replaying all four
original hosted raw sources and all 240 declared cell schedules. It verifies
the submitted commands and landing ticks, outcome, scored survival tick, and
all per-tick metric records, with zero command or landing mismatches. Its
`check.log` is byte-identical to the saved `report.json`, with SHA256
`fbf0130554a479233edea3ab35b072b4a2e7af22c14ea9dbf17d4cece02aa1f3`.
The report remains `reference_screen_complete`, 240 episodes, zero failures,
both source groups `gated_out`, and no model admission.

The independent scripts exit zero and retain `audit.log`,
`source-boundary.log`, `public-input-probes.log`, and their JSON evidence.
An additional inline Python command independently verifies the 60 matched off
metric/score hashes and readouts, retaining `same-seed-controls.json`.
Local reviewer-script corrections handled an optional undefined cadence median,
the source pool's run-relative nested path, and its sorted rather than
chronological values. These were audit-script assumptions, not target defects;
the corrected scripts were rerun. No target input was changed.

`final_bindings.py` exits zero and retains `final-bindings.log` and
`final-bindings.json`. Both 1207-file corpora were checked again. The repaired
corpus's before/after manifests are byte-identical, SHA256
`6ff674d1d2470cd12c6ecc4d9d9013b3d59b67d57a15aae1b89c54016307c1d7`.
The original preservation manifest and all its entries still match. Simulator,
HEAD, upstream, live remote branch, and original producer tag still have the
exact identities listed above.

## Limits and write state

The audit reconstructs unsigned rendered inputs for internal consistency; it
does not authenticate every observation against a simulator snapshot at every
decision. Command landing, terminal score, outcome, and all metric records are
the declared replay references. Terminal score/metric equality does not claim
whole-trace or full terminal-snapshot equality. The prior accepted narrow
terminal-reply projection remains part of the checker; no broader equivalence
was introduced. No full unrelated CI/build suite or archive download check was
run by this reviewer.

Reviewer writes are confined to
`/tmp/thaw-weather-initial-corpus-review-20261101/`, including temporary replay
outputs and caches. No source/corpus edits, new episode, policy search, or paid
call occurred. No commit or push was made. The preexisting untracked repaired
corpus and terminal repair review remain the only untracked paths in the target
checkout, with no tracked changes. Final post-check hashes and status are
recorded above. The archive closeout remains separate and no future corpus or
model campaign is accepted in advance.

# Free headless reference calibration

Declared October 31, 2026 before the sweep. This batch makes no model calls
and spends no model dollars. It rechecks existing scripted research scenarios
on the current simulator. It does not establish model performance or admit a
mechanic to confirmation.

Run from the repository root:

```
.venv/bin/python tools/experiments/run_headless_calibration.py \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_headless_calibration_20261031/round1 \
  --workers 6
.venv/bin/python tools/experiments/run_headless_calibration.py \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_headless_calibration_20261031/round1 --check
```

The runner freezes all 570 cells and configuration/build identities before
launch. Each of nineteen cells uses seeds 101 through 130. Scripted scientists
use separate command budgets, nominal intervals declared in the runner, and
seeded command-gap jitter with coefficient of variation 0.5. The timing pair
changes only that interval. Other competent/naive pairs share the same nominal
interval, allowed actions and information access. The corruption oracle is a
separate privileged-information reference and is not the competent policy.

The first gates use paired differences in survival fraction. The timing
contrast requires 0.10, unreliable-teammate detection requires 0.05, and joint
action, communication and stalker response require 0.03. These are reference
screening thresholds: respectively 1800, 900 and 540 ticks of the existing
18000-tick horizon. They exclude negligible changes to episode survival.
They are not retrospective thresholds or a power calculation for model runs.
Every gate additionally requires a positive lower paired bootstrap bound,
competent median survival of at least 0.9, and an observed completing run.
Constant paired differences have no uncertainty interval. Thirty seeds are a
bounded reference screen, not a claim of adequate model-confirmation precision.

Passing this screen still requires matched intervention controls, mechanism
attribution, operating-range checks and observation-only identifiability where
relevant. All reports retain `model_confirmation_admitted: false`. A failed
screen is reported as gated out for these settings; at most one documented
redesign using fresh evaluation seeds is allowed this sprint. An invalid or
missing episode is incomplete evidence, not a negative scientific finding.
The timing screen does not replace the measured/sampled clock instrument or
the architecture comparison. Surviving a leviathan scenario does not establish
coordinated repel; the retained fauna events must identify actual participants.

The record keeps commands, outcomes, action schedules, simulator metrics, and
fauna/corruption logs. The checker verifies frozen cell coverage, exact build
and configs, command/interface metadata, usable action/metrics evidence and
recomputed cadence and gates. Bulk artifacts stay local under `round1/artifacts/`
and are not a released portable dataset. No claim of historical model replay
or full mechanic certification is made by this batch.

The initial instrumentation attempt was stopped after nineteen completed cells
when a valid loss exposed a metrics-tail guard error. Its commands, declaration,
rows and interrupted artifacts are preserved under `instrument_attempt1/` and
are excluded from calibration denominators. The simulator can emit metrics
after the scored terminal tick while delivering the terminal result. The
repaired checker requires complete contiguous coverage through that score,
retains the tail, and computes cadence only through the scored tick. The repeat
uses the same frozen settings and seeds; this is an instrumentation repair,
not a task redesign or a selection of favorable seeds.

A second instrumentation attempt stopped after forty-two completed cells when
one controller submitted a command during the same terminal-delivery tail.
Its records remain under `instrument_attempt2/`, also excluded from final
calibration denominators. All forty-two completed cells now pass artifact
validation. The checker retains all recorded commands, requires their ticks to
fall within complete retained metrics, reports post-score dispatch and metric
counts, and excludes that tail from scored cadence. This preserves evidence of
the runner's stopping behavior without changing the simulator's terminal score.

## Completed reference screen

All 570 final cells completed. The scorer's initial log parser incorrectly
rejected sixty messaging-policy cells because their action logs include inbox
and message-receipt records alongside numbered dispatches. The readouts were
rebuilt from the retained evidence with:

```
.venv/bin/python tools/experiments/run_headless_calibration.py \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_headless_calibration_20261031/round1 \
  --rebuild-readouts
```

`round1/rows.initial.jsonl` and `report.initial.json` preserve the original
readouts, and each corrected row retains its `initial_validation_error`.
Only parsing and readouts changed: commands, outcomes, seeds, budgets, source
artifacts and predeclared gates did not. Independent validation checked all raw
result identities, recomputed all paired effects and bootstrap bounds, sampled
six full metrics readouts, verified every original artifact hash remained
unchanged and ran the full record checker successfully.

| Reference contrast | Mean survival difference | Paired 95% interval | Competent median | Reference decision |
| --- | ---: | --- | ---: | --- |
| Frequent versus sparse commands | +0.4720 | [0.4486, 0.4978] | 1.0000 | Passed screen |
| Rally versus waiting | +0.0566 | [0.0081, 0.1184] | 0.8025 | Gated out: competent team does not hold |
| Messaging versus private memory under fog and wildlife | +0.1503 | [0.0803, 0.2177] | 0.7692 | Gated out: competent team does not hold |
| Stalker response versus blind policy | -0.3775 | [-0.3971, -0.3571] | 0.4281 | Gated out: response is worse and never completes |
| Evidence-reading detector versus blind team | +0.3089 | [0.2671, 0.3476] | 1.0000 | Passed screen |

Every contrast uses thirty paired seeds. None is admitted to model confirmation.
These are results for these policies, scenarios and command budgets. Historical
leviathan admission used a schedule-informed policy to establish holding; this
screen instead requires the competent observation-limited reference to hold.
The changed rule and new seed set preclude interpreting the new failure as a
simulator regression. Messages have a positive measured benefit here even though
the competent-team holding gate fails.

The simulator is the release build with SHA-256
`cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.
The declaration records the episode runner revision. Readout repair is reproduced
by the current `--check`; it neither reruns policies nor selects new seeds.

## Generated research and observation checks

The existing generated-research evaluator passed thirteen public training
pairs, five public held-out-development pairs, and six branch-profile pairs.
Every filtered-seat planning policy completed its goal, and no passive control
did. These are public development samples, not a held-out generalization test or
a model-difficulty calibration. Reports and action sequences are under
`generated-research/`. Reproduce with `tools/evaluate_generated_research.py`
using profiles `train`, `public-heldout-dev`, and `branches`; the last uses
`--seeds 101,102,103,104,105,106`. All use the same release binary above.

`identifiability/report.json` records two additional free observation checks:

- Two hidden thermal-research multipliers have identical public metadata,
  commands and observed histories through commitment, and reveal different
  effects afterward. This fixed probe offers no precommit inference witness.
  It does not claim equivalence under every possible policy.
- A policy using only consecutive tick/quantity observations distinguishes the
  tested spoilage intervals before taking cache stock. Its finite hypothesis
  class is integer intervals one through ten; independent runtime checks
  identified all ten and rejected an outside interval of twenty. This is a
  conditional observation witness, not a universal unknown-rule detector.

Reproduce the four-arm observation report with:

```
.venv/bin/python tools/experiments/check_observation_identifiability.py \
  --sim-binary target/headless-research/release/thaw-sim \
  --out-dir target/observation-identifiability
```

The output refuses overwriting an existing record. Independent review also
checked malformed histories, ambiguous and empty-cache controls, offered
commands and output collisions. No benchmark admission follows from these
probes. Consequential spoilage, hidden rules and irreversible-choice tasks
still need their own calibrated decisions and reference comparisons.

## Actual mechanic use

`inspect_mechanisms.py --check` verifies `mechanism_readouts.json` against the
retained event logs through each scored tick. Every successful repel names its
actual distinct contributors and matches completed repel actions within the
configured strict window. Quarantine stages are at completed filing, not first
suspicion. Independent review recomputed all 570 episodes and exercised twelve
negative and preservation fixtures.

The full-vision rally reference completed four repels in four of thirty
episodes. Under fog the messaging rally reference completed three repels in
three episodes, and the private-memory reference six in four episodes. Thus
the messaging survival benefit is not evidence that messaging caused more joint
repels. These are scripted references, not new model observations.

The evidence-reading detector correctly quarantined the victim in all thirty
quiet-member episodes, each during sabotage. The privileged oracle did so in
all thirty, each during mimicry; that is supplied schedule information, not
inference. Neither detector nor blind policy quarantined anyone in the paired
clean controls, and no false quarantine occurred. This supports the feasibility
of early detection by these scripts on these seeds, not a claim that models
perform it or that every task observation identifies the victim immediately.

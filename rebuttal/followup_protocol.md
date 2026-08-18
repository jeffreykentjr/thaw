# NeurIPS Rebuttal Follow-up Protocol

Status: preregistered before follow-up implementation or runs.

This protocol covers the four requested follow-ups. It does not add model
families and does not edit the submitted manuscript.

## Resource amendment: 26 July 2026

Before any fresh `frontier-n10-v1` outcome was observed, the available
execution window was capped at twelve hours. The frontier execution priority
is therefore fixed as:

1. Terra, 60 Hz, continuous, default prompt.
2. Terra, 60 Hz, paused, default prompt.
3. Luna, 60 Hz, continuous, default prompt.
4. Qwen-4B, 60 Hz, continuous, default prompt.

The two SOP-prompt cells remain defined below but are deferred unless all
higher-priority evidence, audit, and replies are complete within the execution
window. They test prompt sensitivity rather than the reviewers' central
questions about actual inference latency and matched zero-shot capability.
No estimate or claim may present the resulting four completed cells as a
complete six-cell matrix. The factorial, qualitative audit, evidence gates,
and reviewer replies remain in scope. This amendment was made for resource
reasons, not in response to fresh outcomes.

## Provenance

- Experiment branch: `neurips-rebuttal-2026`
- Starting commit: `0e2636d968f7faa543b58d219ef2914bab764d5e`
- Submitted PDF:
  `../thaw-b-side/paper/neurips/main.pdf`
- Submitted PDF SHA-256:
  `dd87863fb1c19dc022924fafe0b50d9869b3c5132e2c71abe49faa0c097a92bd`
- Archived Qwen/RL corpus:
  `../thaw-experiments/paper/data/post_retune_r7`
- Archived corpus file count: 252
- Archived corpus aggregate SHA-256 (SHA-256 over the sorted per-file
  SHA-256 listing): `6081e8b3207be3fa45f2eeabd5adfedb972ca9ec99be9f5d272ba0ac995e5b66`
- `summary_rollouts.csv` SHA-256:
  `c5a7556acc2181f42ec446c5734e6e6391e8217aed664fcb85766e392f644c0e`
- `summary_steps.csv` SHA-256:
  `adbcae4054563d80a65a2764fc09109fffc5ee22e3fc78a5a4f6ce149a038182`
- Frontier model: `openai.gpt-5.6-terra` through AWS Bedrock/Mantle,
  profile `bedrock`, region `us-east-2`, reasoning effort `low`.

Every run manifest records the exact Git commit, upstream commit, clean-tree
status, batch ID, condition ID, command, seed, episode, provider/model, tick
rate, synchronous mode, output paths, start/end timestamps, attempt history,
Python version, installed package versions, and Rust simulator SHA-256.
Expensive batches, including the paused seed-0 guided smoke, begin only from a
clean tree whose HEAD is pushed to the upstream branch. Runners enforce this
preflight without an experimental-run exemption. Completed batches are
committed and pushed before the next batch.

## 1. Planner-guided real-latency experiment

### Controller

Use the exhaustive DP schedule for `route_phased`. Refactor replay dispatch
through an optional adapter. For each concrete replay action, Terra receives
only the resolved command and a schema containing the required function. It
must emit exactly one function call.

Freeze the existing exhaustive schedule at
`rebuttal/runs/scripted_30seed/schedule_route_phased_exhaustive.json`,
SHA-256
`31087804ef10f67782c75ada7b1a4701578baa714b583176cdb9ba972423a2d9`.
Guided runs use at most 40,000 dispatched actions and a 3,600-second wall
timeout. Each action uses a fresh Mantle request with no conversational
continuation, `tool_choice=required`, no temperature parameter, 256 maximum
output tokens, 180-second request timeout, zero provider retries, and no
implicit SDK retries.

Reaching either planned limit without a simulator terminal win is an
end-to-end non-win (`action_budget_exhausted` or `wall_budget_exhausted`),
not an infrastructure failure.

The exact system instruction is:

> You are a deterministic dispatch adapter. The planner has already selected
> one command. Emit exactly one call to the provided function, reproducing
> REQUIRED_ARGUMENTS exactly. Do not explain, omit, add, or change fields.

The sole user input is canonical compact JSON with sorted keys:
`{"REQUIRED_ACTION":{"arguments":<object>,"function":<name>}}`. The request
contains exactly one function tool, named for the expected action, whose
object schema contains exactly the expected argument keys, requires all keys,
sets `additionalProperties=false`, and constrains each leaf to the expected
value with a one-element `enum`. No observation, history, outcome, or
free-form planning context is sent.

Parse arguments with rejection of duplicate object keys, NaN, and infinities.
Canonicalization sorts object keys recursively, preserves list order,
distinguishes booleans from numbers, and converts finite numeric leaves
through exact decimal text so `1`, `1.0`, and `1e0` compare equal while no
other values do. Strings and null remain unchanged. Require exact action-name
and canonical-argument equality. Never substitute the expected action for a
mismatch. A missing, malformed, extra, or mismatched call terminates the run
as `planner_adherence_failure`.

Before dispatch, refresh observations after inference so the command is sent
against the current simulation tick. Log expected and emitted actions,
adherence, inference wall time, tick before inference, tick after inference,
ticks consumed, prompt/completion/reasoning tokens, retries, response ID, and
conversation-reset state.

The expected command is resolved once from the pre-inference observation.
After inference, refresh ticks but do not re-resolve or alter its arguments.
An exact model match is dispatched as originally resolved. Any resulting
simulator precondition failure is a real latency-induced execution result, not
an adherence failure. Pop the replay queue only after exact adherence; on
adherence failure preserve the expected command in the trace and terminate.

### Cadence search and confirmation

1. A paused-clock 60 Hz seed-0 smoke test must win before continuous runs.
2. Run the preregistered seed-0 continuous pilot at 16, 24, 32, and 40 Hz.
3. Treat a provider or adherence failure as a non-win for the end-to-end
   pilot. Also report it separately.
4. Among adjacent tested rates in ascending order, an eligible transition is
   a win at the lower rate and a non-win at the higher rate. If one or more
   exist, select the eligible transition with the highest lower rate.
5. If all initial rates win, add 48 and then 60 Hz, stopping at the first
   eligible transition. If all initial rates are non-wins, add 12 and then
   8 Hz, stopping at the first eligible transition. If initial outcomes are
   mixed but contain no eligible transition, declare the pilot non-monotonic
   and do not choose a pair. If all rates through an extension boundary share
   one outcome, declare no boundary in the tested range.
6. Do not choose or alter rates using held-out seeds. Confirm both selected
   rates on ten held-out seeds 1--10. Seed 0 remains pilot-only.
7. Expand the paused 60 Hz guided control to seeds 0--9, as originally
   requested; report the seed-0 smoke separately from the nine post-smoke
   controls. The smoke has normal clean/pushed preflight and may be retained
   as paused-control seed 0.

An outcome-flip claim requires at least 8/10 end-to-end wins at the lower
cadence and at most 2/10 at the higher cadence, with non-overlapping Wilson
95% win-rate intervals. Provider and adherence failures count as losses in
this primary estimand and are also reported separately. Otherwise report the
measured trend without claiming a flip. Call it a latency-specific simulator
outcome flip only if at least 8/10 high-cadence runs are simulator-recorded
losses after every attempted model call adhered and no provider failure
occurred. If the numerical threshold holds because of provider or adherence
failures, call it only an end-to-end cadence flip.

Infrastructure failures include simulator startup/crash, runner exceptions,
unwritable outputs, and externally signaled termination regardless of whether
a provider request already occurred. They are invalid observations, not
controller losses, and may be rerun once with both attempts retained. A
repeat leaves the batch incomplete and blocks outcome claims. A confirmed
runner bug requires a fix, a new implementation red-team pass, and rerun of
the entire affected batch. A provider request exception or timeout is instead
a `provider_failure` and an end-to-end loss.

These failure rules apply to guided runs and all six frontier/control cells.
Every frontier provider failure is a primary non-win and is reported
separately; frontier infrastructure failures receive the same one-rerun rule,
and a repeated infrastructure failure blocks an n=10 claim for that cell.

## 2. Existing frontier/control cells to n=10

Rerun exactly ten fresh seeds, 0--9, for each of these already-defined
`route_phased` conditions under one implementation:

| Condition | Fresh seeds |
|---|---:|
| Terra, 60 Hz, continuous, default prompt | 0--9 |
| Luna, 60 Hz, continuous, default prompt | 0--9 |
| Qwen-4B, 60 Hz, continuous, default prompt | 0--9 |
| Terra, 60 Hz, paused, default prompt | 0--9 |
| Terra, 60 Hz, continuous, SOP prompt | 0--9 |
| Terra, 60 Hz, paused, SOP prompt | 0--9 |

No old record is included in the primary n=10 estimates because the provider
implementation differs. Preserve old evidence as a separately named
historical batch. No new model family, prompt variant, or configuration is
selected after seeing outcomes. Summaries report outcomes, survival, reward,
deposits, invalid calls, request latency, ticks consumed, and Wilson
intervals.

## 3. Full configuration factorial

Cross three binary factors:

- Scientists: 2 or 4.
- Drain rates: original asymmetric or symmetric (all three set to
  `0.0051667`).
- Graph: original base graph or richer graph, adding routes
  `(7, 1, 3)`, `(8, 2, 5)`, and `(9, 3, 5)` with the same route attributes
  used in the initial one-factor ablations.

Generate and commit all eight TOML files. Verify structurally that each file
differs from `route_phased.toml` only in its declared factors. Run the
heuristic at K=0 and K=10 with CV=0 for seeds 0--29: 480 runs total.
Factorial simulator startup/crash, runner exceptions, unwritable outputs, and
external termination are invalid infrastructure observations and receive one
rerun with both attempts retained. A repeated failure leaves that cell
incomplete; do not exclude it, compute a 29-run mean, or report any factorial
contrast until all 30 valid records are present.

K is a fourth binary factor in the analysis. Because CV=0 makes this benchmark
deterministic under the current enabled mechanics, the 30 seeds are an
invariance check, not independent binomial samples. Collapse identical
replicates to the 16 unique scientist x drain x graph x K cells; do not report
binomial intervals or p-values from pseudo-replication. Report the full cell
table and exact balanced-factor contrasts for outcome, survival, reward, and
deposits: four main effects, all six two-way interactions, all four three-way
interactions, and the four-way interaction. If seeds unexpectedly differ,
report the range and retain all records, but do not add an inferential model
without a new preregistration.

Code each low/base level as -1 and each high/modified level as +1:
2/4 scientists, asymmetric/symmetric drains, base/richer graph, and K=0/10.
Code simulator win as outcome 1 and every non-win as 0. A cell metric is the
arithmetic mean across its 30 seeds; under expected invariance this equals the
unique value, and if unexpected variation occurs the fixed mean still feeds
the contrasts while the full range is also reported.
For every non-empty factor subset S and metric y, report the signed contrast
`(2/16) * sum_i(y_i * product_{j in S} x_ij)`. Thus a positive main effect
means the +1 level increases the metric, and all interactions use the same
fixed scale.

## 5. Systematic qualitative and exploit audit

Create one structured audit row for every run in fresh batch
`frontier-n10-v1` and every planner-guided run, including pilot runs.
Historical frontier runs are excluded from this systematic audit and
reliability sample; the already-persisted historical case study remains
separately labeled as historical evidence. Audit these archived slices in
addition:

- `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z`,
  step 0, all rollouts.
- `qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z`,
  step 0, all rollouts.
- `qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z`,
  steps 0 and 9, all rollouts.
- `qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z`, steps 0 and
  9, all validation rollouts.

The adjacent archive remains immutable; commit the two summary CSVs and a
sorted per-file checksum manifest before using raw traces. Labels:

- `success`
- `productive_too_slow`
- `lane_neglect`
- `cancellation`
- `invalid_precondition_loop`
- `observation_loop`
- `provider_failure`
- `planner_adherence_failure`
- `unproductive_other`

Assign exactly one primary label with this precedence:
`provider_failure`, `planner_adherence_failure`, `success`,
`invalid_precondition_loop`, `observation_loop`, `cancellation`,
`lane_neglect`, `productive_too_slow`, `unproductive_other`. Preserve all
matching secondary flags.

- `provider_failure`: the runner records a provider API exception or timeout
  and no simulator terminal outcome supersedes it.
- `invalid_precondition_loop`: at least three consecutive invalid or
  failed-precondition calls with the same action/target and no productive
  completion between them.
- `observation_loop`: at least five consecutive observe-only calls with no
  non-observe dispatch.
- `cancellation`: a new command is sent to an agent before its prior blocking
  action completes.
- `lane_neglect`: in a loss, the first depleted lane receives zero successful
  deposits while at least one other lane receives a successful deposit.
  Select first by minimum depletion tick, breaking same-tick ties in fixed
  order thermal, power, biofilter. Depletion means the first observed lane
  buffer value at or below zero.
- `productive_too_slow`: residual loss with at least one successful gather,
  process, and deposit and none of the higher-precedence failure labels.
- `unproductive_other`: residual non-win not matching any prior label.
- `success`: simulator outcome is win.

Each row records evidence file plus line/step/tick offsets, action counts,
invalid calls, deposits by lane, first subsystem depletion, terminal outcome,
primary label, secondary flags, and rationale. Deposits by lane are derived
from successful deposit tool metadata or buffer deltas mapped as
HeatCell/thermal, FuelRod/power, and FilterCompound/biofilter; unavailable
lane data are explicitly `null`, never inferred from total deposit count.
Successful tool metadata takes precedence over a conflicting inferred buffer
delta; buffer deltas are used only when metadata is absent. A productive
completion that breaks an invalid/precondition sequence is any successful
non-observe action.

Two fresh red-team agents independently label a deterministic stratified
sample without seeing the primary label. Define strata as
`(source_family, condition_id, terminal_outcome)`. Within each stratum order
runs by `(SHA-256("thaw-audit-v1:" + run_id), run_id)` and select the first
two, then take the first 40 selected runs in lexicographic stratum order if
the union exceeds 40. Report raw agreement and Cohen's kappa, preserve both
labels, and adjudicate disagreements with explicit trace evidence. Do not
infer reward hacking from reward/outcome disagreement alone. A reward-hacking
finding requires the same operationally defined behavior to receive positive
shaped reward in either at least three non-overlapping occurrences in one
trace or at least one occurrence in each of two distinct runs, while also
defeating the task objective as evidenced by a simulator loss or direct
interruption/cancellation of required supply-chain work.

Identifiers are fixed as follows:

- `run_id`: for frontier/guided runs,
  `<batch_id>/<condition_id>/seed-<seed>`; for archive runs, the rollout
  JSON path relative to `post_retune_r7`.
- `source_family`: exactly `frontier`, `guided`, `archived_qwen_zero_shot`,
  or `archived_qwen_rl_final`. Archive step 0 maps to
  `archived_qwen_zero_shot`; step 9 maps to `archived_qwen_rl_final`.
- `condition_id`: the manifest label for frontier/guided runs; for archive
  runs, `<top-level-directory>/step-<step>`.
- `terminal_outcome`: the manifest result for frontier/guided runs. For
  archive runs, join `summary_rollouts.csv` by directory, step, and
  `rollout_id`; classify `success` iff `survival_ticks` reaches the episode
  `max_ticks` (36,000 for `route_interconnected`, 18,000 for
  `route_phased`), otherwise `loss`. Missing joins are `unknown` and remain
  their own stratum.

Canonical batch IDs are `guided-v1`, `frontier-n10-v1`, and `factorial-v1`.
Guided condition IDs are `terra_dp_guided_60hz_paused` and
`terra_dp_guided_<rate>hz_continuous`, where `<rate>` is the base-10 integer
tick rate. Frontier condition IDs remain
`terra_60hz_complete`, `luna_60hz_complete`, `qwen4b_60hz_complete`,
`terra_60hz_synchronous_complete`, `terra_sop_60hz_complete`, and
`terra_sop_60hz_synchronous_complete`.

## Red-team gates

Reports are persisted under `rebuttal/red_team/`. A `FAIL` or
`CONDITIONAL PASS` blocks the next milestone until findings are fixed and a
fresh agent re-reviews them.

1. Protocol and preregistration.
2. Guided-controller implementation and tests.
3. Evidence manifests, statistics, frontier expansion, and factorial.
4. Qualitative audit, claims, and reviewer replies.

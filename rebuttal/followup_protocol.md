# NeurIPS Rebuttal Follow-up Protocol

Status: preregistered before follow-up implementation or runs.

This protocol covers the four requested follow-ups. It does not add model
families and does not edit the submitted manuscript.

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

Every run manifest records the exact Git commit, command, seed, episode,
provider/model, tick rate, synchronous mode, and output paths. Expensive
batches begin only from a clean tree whose HEAD is pushed to the upstream
branch. Runners enforce this preflight unless explicitly invoked in
`--smoke-test` mode. Completed batches are committed and pushed before the
next batch.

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

Normalize JSON object key order and numeric representations, then require an
exact action-name and argument match. Never substitute the expected action for
a mismatch. A missing, malformed, extra, or mismatched call terminates the run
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
   controls.

An outcome-flip claim requires at least 8/10 end-to-end wins at the lower
cadence and at most 2/10 at the higher cadence, with non-overlapping Wilson
95% win-rate intervals. Provider and adherence failures count as losses in
this primary estimand and are also reported separately. Otherwise report the
measured trend without claiming a flip. An infrastructure failure means the
simulator did not start, an output path could not be written, or the process
was externally killed before a provider request; only these failures may be
rerun once, with both attempts retained.

## 2. Existing frontier/control cells to n=10

Extend only these already-defined `route_phased` conditions:

| Condition | Existing seeds | Add |
|---|---:|---:|
| Terra, 60 Hz, continuous, default prompt | 0--4 | 5--9 |
| Luna, 60 Hz, continuous, default prompt | 0--4 | 5--9 |
| Qwen-4B, 60 Hz, continuous, default prompt | 0--4 | 5--9 |
| Terra, 60 Hz, paused, default prompt | 0--2 | 3--9 |
| Terra, 60 Hz, continuous, SOP prompt | 0 | 1--9 |
| Terra, 60 Hz, paused, SOP prompt | 0 | 1--9 |

No new model family, prompt variant, or configuration is selected after
seeing outcomes. Summaries report outcomes, survival, reward, deposits,
invalid calls, request latency, ticks consumed, and Wilson intervals.

Old and added records retain a `batch_id` and implementation commit. Before
combining them, compare Git blob IDs for `llm_agent.py`, `llm_providers.py`,
the trace schema, OpenReward server/reward code, and `route_phased.toml`.
If any behavior-relevant blob differs, rerun all ten observations for the
affected condition under one implementation. Otherwise combine while
retaining batch as a reported provenance field.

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

## 5. Systematic qualitative and exploit audit

Create one structured audit row per frontier and planner-guided run. Audit
these archived slices in addition:

- Both 27B `route_interconnected` directories, step 0, all rollouts.
- 4B `route_interconnected`, steps 0 and 9, all rollouts.
- 4B `route_phased`, steps 0 and 9, all validation rollouts.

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

Assign exactly one primary label with this precedence:
`provider_failure`, `planner_adherence_failure`, `success`,
`invalid_precondition_loop`, `observation_loop`, `cancellation`,
`lane_neglect`, `productive_too_slow`. Preserve all matching secondary flags.

- `invalid_precondition_loop`: at least three consecutive invalid or
  failed-precondition calls with the same action/target and no productive
  completion between them.
- `observation_loop`: at least five consecutive observe-only calls with no
  non-observe dispatch.
- `cancellation`: a new command is sent to an agent before its prior blocking
  action completes.
- `lane_neglect`: in a loss, the first depleted lane receives zero successful
  deposits while at least one other lane receives a successful deposit.
- `productive_too_slow`: residual loss with at least one successful gather,
  process, and deposit and none of the higher-precedence failure labels.
- `success`: simulator outcome is win.

Each row records evidence file plus line/step/tick offsets, action counts,
invalid calls, deposits by lane, first subsystem depletion, terminal outcome,
primary label, secondary flags, and rationale. Deposits by lane are derived
from successful deposit tool metadata or buffer deltas mapped as
HeatCell/thermal, FuelRod/power, and FilterCompound/biofilter; unavailable
lane data are explicitly `null`, never inferred from total deposit count.

Two fresh red-team agents independently label a deterministic stratified
sample without seeing the primary label. Define strata as
`(source_family, condition_id, terminal_outcome)`. Within each stratum select
up to two runs with the lexicographically smallest
SHA-256(`"thaw-audit-v1:" + run_id`), then take the first 40 selected runs in
lexicographic stratum order if the union exceeds 40. Report raw agreement and
Cohen's kappa, preserve both labels, and adjudicate disagreements with
explicit trace evidence. Do not infer reward hacking from reward/outcome
disagreement alone; require a repeated behavior that increases shaped reward
while defeating the task objective.

## Red-team gates

Reports are persisted under `rebuttal/red_team/`. A `FAIL` or
`CONDITIONAL PASS` blocks the next milestone until findings are fixed and a
fresh agent re-reviews them.

1. Protocol and preregistration.
2. Guided-controller implementation and tests.
3. Evidence manifests, statistics, frontier expansion, and factorial.
4. Qualitative audit, claims, and reviewer replies.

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
- Frontier model: `openai.gpt-5.6-terra` through AWS Bedrock/Mantle,
  profile `bedrock`, region `us-east-2`, reasoning effort `low`.

Every run manifest records the exact Git commit, command, seed, episode,
provider/model, tick rate, synchronous mode, and output paths. Expensive
batches begin only from a clean tree whose HEAD is pushed to the upstream
branch. Completed batches are committed and pushed before the next batch.

## 1. Planner-guided real-latency experiment

### Controller

Use the exhaustive DP schedule for `route_phased`. Refactor replay dispatch
through an optional adapter. For each concrete replay action, Terra receives
only the resolved command and a schema containing the required function. It
must emit exactly one function call.

Normalize JSON object key order and numeric representations, then require an
exact action-name and argument match. Never substitute the expected action for
a mismatch. A missing, malformed, extra, or mismatched call terminates the run
as `planner_adherence_failure`.

Before dispatch, refresh observations after inference so the command is sent
against the current simulation tick. Log expected and emitted actions,
adherence, inference wall time, tick before inference, tick after inference,
ticks consumed, prompt/completion/reasoning tokens, retries, response ID, and
conversation-reset state.

### Cadence search and confirmation

1. A paused-clock 60 Hz seed-0 smoke test must win before continuous runs.
2. Run the preregistered seed-0 continuous pilot at 16, 24, 32, and 40 Hz.
3. If all win, extend to 48 and then 60 Hz until a loss is observed. If none
   win, extend to 12 and then 8 Hz until a win is observed.
4. Select the highest winning rate and the next higher losing rate. Do not
   choose rates using held-out seeds.
5. Confirm both rates on held-out seeds 1--9.
6. Expand the paused 60 Hz guided control to seeds 0--9.

An outcome-flip claim requires at least 8/10 wins at the lower cadence and at
most 2/10 wins at the higher cadence, with non-overlapping Wilson 95% win-rate
intervals. Otherwise report the measured trend without claiming a flip.
Provider failures and adherence failures are reported separately and are not
silently rerun as outcome observations. Infrastructure failures may be rerun
once with both attempts retained in the manifest.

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

Report win rates with Wilson 95% intervals and a binomial logistic model with
main effects and interactions where estimable. Also report survival and
deposits so separation in binary outcomes does not hide useful effects.

## 4. Systematic qualitative and exploit audit

Create one structured audit row per frontier and planner-guided run. Labels:

- `success`
- `productive_too_slow`
- `lane_neglect`
- `cancellation`
- `invalid_precondition_loop`
- `observation_loop`
- `provider_failure`
- `planner_adherence_failure`

Each row records evidence offsets/ticks, action counts, invalid calls,
deposits by lane, first subsystem depletion, terminal outcome, and a concise
rationale. Audit every frontier/guided trace and selected archived Qwen/RL
groups used in the rebuttal.

Two fresh red-team agents independently label a deterministic stratified
sample without seeing the primary label. Report raw agreement and Cohen's
kappa, preserve both labels, and adjudicate disagreements with explicit trace
evidence. Do not infer reward hacking from reward/outcome disagreement alone;
require a repeated behavior that increases shaped reward while defeating the
task objective.

## Red-team gates

Reports are persisted under `rebuttal/red_team/`. A `FAIL` or
`CONDITIONAL PASS` blocks the next milestone until findings are fixed and a
fresh agent re-reviews them.

1. Protocol and preregistration.
2. Guided-controller implementation and tests.
3. Evidence manifests, statistics, frontier expansion, and factorial.
4. Qualitative audit, claims, and reviewer replies.


# Proposed paid latency-source probe

This is a proposal, not authorization. It is not launch-ready. Independent
prelaunch review rejected the reservation-only budget bound and the runner's
automatic continuation after failures. The request-cost bound and per-cell
served-model/accounting gate must be repaired and rechecked before approval is
requested. Every command here remains a dry run. The free reference screen and exact clock
replay checks are in [the validation record](headless_instrument_validation.md).
No task is admitted to model confirmation by this probe. Its purpose is to
measure the current GPT-6 endpoint's decision-time distribution and team cost,
so subsequent scripted operating-range checks and sampled controls use observed
latency rather than an assumed provider speed.

## Exact scope and budget

Four measured-clock episodes: GPT-6 Luna medium and GPT-6 Sol medium, each under
one central controller and separate scientist controllers. All use the full-
vision, two-scientist tight economy (`econ_m133_b50_1x`), no messaging, seed 8001,
eight charged simulation ticks per second of decision latency, stateless
Responses with explicit caching, a 120000-token context budget, a 4000-token
summary cap and a 1024-token decision-output cap. Model calls use the existing
Mantle Responses aliases `luna6m` and `solm` in us-east-1. The maximum is 4000
team decisions and four hours per episode; a capped or failed episode remains
recorded. There is one attempt per cell and one concurrent model episode.

Request at most **60 USD of additional modeled model spend**, including failures
and the calls paid for after termination. Historical per-agent GPT-6 Sol
main-member episodes cost about 8.56 USD each and Luna about 0.48 USD each
([observed costs](p4_phaseB.md)); those are historical observations, not a
current provider quote. Reservations conservatively use 10 USD per central
cell and 20 USD per separate-controller cell, totaling 60 USD. The experiment
may stop before all four cells if the cap or projection gate prevents a launch.

The shared ledger is `rebuttal/runs/reboot_spend.jsonl`. The October 31 read-only
snapshot commits 20.994841685 USD, including an old unresolved 1.50 USD
reservation. It is retained. The proposed cumulative ledger ceiling is
**80.994841685 USD**, not an additional grant on top of a later balance. Do not
increase that ceiling if another campaign consumes headroom. Other paid stages
and model confirmation require their own authorization.

## Launch after recorded owner approval

Use a clean, pushed revision after the clock/reference changes land. Record
approval, the exact simulator and runner, the ledger snapshot and rate basis in
the batch README before launching. A proposal dry run has resolved precisely
four cells with the settings below; `--plan-only` makes no model request.

```
THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 \
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/arxiv_clock_source_v1 --batch-id arxiv-clock-source-v1 \
  --family econ --llm-controllers luna6m,solm \
  --conditions luna6m_E133B50_replay_f1_nocond,luna6m_E133B50_replay_f1_peragentnocond,solm_E133B50_replay_f1_nocond,solm_E133B50_replay_f1_peragentnocond \
  --architecture centralized,per-agent --messaging off --seeds 8001 \
  --llm-replay-rates 8 --llm-provider mantle --llm-reasoning-effort medium \
  --llm-context-budget 120000 --llm-summary-max-output-tokens 4000 \
  --llm-max-output-tokens 1024 --llm-conversation-mode stateless \
  --llm-cache-mode explicit --llm-condition-header off \
  --llm-sample-model-latency-only --llm-max-steps 4000 \
  --llm-max-steps-scope team --llm-wall-cap-seconds 14400 \
  --llm-workers 1 --max-attempts 1 --registration none \
  --episode-cost-estimate-usd 10 --max-spend-usd 80.994841685 \
  --spend-ledger rebuttal/runs/reboot_spend.jsonl \
  --sim-binary target/headless-research/release/thaw-sim --plan-only
```

The printed condition names index the rate list; the resolved rate is eight.
Check the resolved manifest rather than interpreting the suffix as a rate.
Removing `--plan-only` requires the recorded approval. The existing per-request,
team cost and shared ledger accounting remains active. Record the configured
price basis and actual token/cache usage; do not assume historical episode
costs or ledger estimates are billed-dollar reconciliation.

## Readouts and exit

Retain every attempt, exact response and command schedule, observed request
spans, precise billed inputs, actual terminal clipping, summaries and total
team tokens and modeled dollars. Verify charge reconciliation, exact replay
and final-state equality before accepting a source trace. Stop for a different
served model, missing accounting, unreplayable commands, a failed request with
unknown accounting, or an exhausted cap. Do not silently replace a failed cell
or omit it from the source record.

Build one frozen pool per model and controller architecture with
`tools/experiments/build_injected_latency.py --billed-windows`, including billed
summaries and zero-tick windows. Retain the source seed, pool and exact draws.
All subsequent primary measured-clock results require a sampled-latency control
using these frozen pools and independent sampler seeds. Source episodes do not
establish task performance, an architecture-only advantage or confirmation
precision; do not present them as primary model results.

The next free step uses the observed distributions to test scripted operating
ranges, then freezes tasks, precision and confirmation cells. Joint action,
messaging and stalker response retain their failed reference decisions and
cannot enter model confirmation merely because latency pools exist.

## Free rehearsal

The selected four cells also ran with the fake provider at 20 ms synthetic
latency and an eight-decision team cap, preserving every condition and harness
setting above except provider, synthetic delay and the shortened cap. All four
ended with the expected action-budget censoring and zero modeled cost; these
are not completed episodes. Their precise clock accounting reconciled. The
separate full clock check also replayed all four architecture/clock cases to
identical final snapshots. The initial rehearsal command was refused before
launch because the runner requires a positive spend cap even for fake tokens;
using a nominal one-dollar cap with the fake provider still spent zero.

Local rehearsal artifacts are under
`target/headless-research-run/clock-source-fake/`; the proposal's paid plan output
is `target/headless-research-run/clock-source-paid-plan.txt`. Neither is evidence
of a hosted provider call. The paid command above remains a dry run until owner
approval is recorded.

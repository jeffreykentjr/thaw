# Phase 3 LLM confirmation runbook

Status: DONE 2026-08-29. All four LLM confirmations ran and merged (R1 #254, R2
#255, R3 #256, R4 #257; batches rebuttal/runs/phase3_r{1,2,3,4}_v1, S3-synced,
~$650 total). Each was red-teamed by a fresh-context agent and corrected before
merge. This runbook is retained as the procedure for re-runs and follow-ups (the
clean R4 agent-count sweep, a like-for-like scripted division_score for R2, a
per-gather node-id trace field for a true R3 reassignment-lag readout).

Pricing note (2026-09-02): USD figures here are the old flat model charged
against the caps at the time; invoice-reconciled figures are in
docs/experiments/cost_floor_readout.md Section 5.
Operational lessons learned this session are folded in below.

Note on credentials: the "blocked on SSO" that stalled these runs was softer than
believed -- a plain `aws sts get-caller-identity --profile <sso-profile>`
silently refreshed the session (live browser SSO cookie auto-completes the OIDC
redirect), and `aws configure export-credentials` then minted ~8h role creds
written to a static profile the runner used with no per-episode SSO round-trip.
Try that before declaring an SSO hard block.

## 0. Credentials (2026-09-03)

Long-running paid runs use the long-lived IAM user profile
`bedrock` (policies bedrock-mantle, -invoke,
-s3-artifacts). Its access key is installed locally in ~/.aws/credentials
(a second key created 2026-09-03; the July key remains active). Bearer
tokens minted from it are refreshable indefinitely, so no episode can cross
a credential expiry.

    export THAW_AWS_PROFILE=bedrock
    export THAW_AWS_REGION=us-east-2
    command aws sts get-caller-identity --profile bedrock

Use `command aws` for this profile: the shell wrapper in ~/.aws/sso-auto.zsh
assumes every profile is SSO-backed and tries to log in. The SSO profile
AdminAccess-ACCOUNT_ID remains the console and Cost Explorer identity;
its role credentials expire after 8 h and are a fallback for short probes
only.

## 1. Operational notes (learned this session)

- Long episodes exceed the 10-min foreground cap; launch each runner detached
  (`nohup ... & disown`) and monitor.
- The runner locks PER CONDITION: max parallelism = number of conditions (one
  runner each, seeds sequential). Do NOT split one condition's seeds across two
  runners (the second dies on the lock).
- The run dir must be gitignored so parallel runners pass require_clean_head;
  commit summary/manifest/analysis with `git add -f` after.
- manifest.json is clobbered by parallel runners (#218): regenerate it for the
  full condition set after the run (build_manifest over the full grid).
- Fast-family paused episodes need `--llm-max-steps 800` (the tighter gap
  needs ~560-610 dispatches); the default 450 censors wins.

## 2. The runs (each is one command per condition, seeds sequential)

Base runner:
    python tools/experiments/run_level_matrix.py --out-dir <DIR> \
      --batch-id <ID> --family <FAMILY> --llm-rt-rates 2.0 \
      --conditions <COND> --seeds 1-10 --llm-max-steps 800 \
      --llm-wall-cap-seconds 2700 --max-spend-usd 1500

### R1 -- economy, full 10-seed confirmation (family 6x_fast)
The recalibrated L1 (lambda 1.20) is already on main. Directional (n=3) showed
Terra 0.82 / Luna 0.34. Run the full L1 arms (L0-fast data already exists in
rebuttal/runs/phase2_v1):
    conditions: terra_L1_paused, terra_L1_rt_f1, luna_L1_paused, luna_L1_rt_f1
    batch phase3_r1_v1. Gate: economy axis discriminates cleanly at the SUT
    cadence (Terra ~holds/partial, Luna collapses; DP roofline holds).

### R2 -- specialization (family spec)
    conditions: terra_SPEC_paused, terra_SPEC_rt_f1, luna_SPEC_paused,
                luna_SPEC_rt_f1
    Analyze with behavioral_readouts (division_score is the key readout). Gate:
    does the stronger model DIVIDE LABOR (high division_score) and hold like
    heuristic-v2 where the weaker converges and fails like heuristic-v1. The
    scripted crossover (v2 ~0.91 vs v1 0.66 at K=8) is the reference.

### R3 -- non-stationarity (family nonstat)
    conditions: terra_NONSTAT_paused, terra_NONSTAT_rt_f1, luna_NONSTAT_paused,
                luna_NONSTAT_rt_f1
    Gate: does the model NOTICE the near power node depleted (observation shows
    it empty) and reassign to the far node, or keep dispatching at the dead
    node and starve power. The reassignment-lag readout (to build) reads this;
    power_gather_rate and offline_ticks already show the starvation.

### R4 -- scale (family scale)
    conditions: terra_SCALE4_paused, terra_SCALE4_rt_f1, luna_SCALE4_paused,
                luna_SCALE4_rt_f1
    Survival is NOT the estimand (over-provisioned). Read agent_balance /
    idle-unit ticks vs the 2-agent L0-fast reference. Gate: does the model keep
    four scientists busy (high balance) or does effective parallelism collapse
    to two.

## 3. Analysis (already built)

For each run dir:
    python tools/experiments/behavioral_readouts.py <DIR>
    python tools/experiments/analyze_level_matrix.py <DIR>   # survival curves
Then write the per-axis results doc (phase3_r{1,2,3,4}_*.md have the scripted
certification + the gate; append the LLM result), regenerate the manifest for
the full grid, add SHA256SUMS, red-team, and merge.

## 4. Remaining tooling (creds-independent, optional)

- R3 reassignment-lag readout in behavioral_readouts.py (the depletion tick is
  computable; lag = ticks from node-unavailable to first far-node gather).
- The scripted axis arms (heuristic/dp on spec/nonstat/scale) run via the same
  runner; the scale4 dp arm needs a higher --overrun-tolerance (4-agent
  serialization lag exceeds the default 6).

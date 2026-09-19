# Preflight report

Run: ~/code/thaw-compact/rebuttal/runs/compaction_probe_120k_v1
Preregistration: reset8_2hz_amendment1
Attempts: 4; episodes (latest attempt): 4
Overall: PASS

| predicate | status | detail |
|---|---|---|
| plan_complete | PASS | 4 planned pairs present, cap not hit |
| terminal_or_disclosed_cap | PASS | 4/4 attempts disclosed |
| infra_fraction_under_threshold | PASS | threshold 0.2; all conditions under |
| cost_within_projection | SKIP | uncalibrated: limits date from the 8-turn reset instrument; 4 episodes evaluated, 4 above the old limit (terra_L1_paused seed 0 12.23 > 7.27; terra_L1_replay_f1 seed 0 107.29 > 66.24; luna_L1_paused seed 0 1.30 > 0.12; luna_L1_replay_f1 seed 0 11.08 > 6.36); re-derive per_call_cost_usd and episode_cost_estimate_usd from the compaction smoke |
| hash_freeze | PASS | one prompt, schema, and config hash per condition |
| replay_clock_reconciles | PASS | 2 episodes reconcile |
| deposits_match | PASS | 4 episodes match |
| stateless_cache_band | SKIP | bands not calibrated for compaction_mode tokens (measured on the 8-turn reset instrument) |
| context_budget_respected | PASS | 4 episodes within budget and under the 272K tier |
| compaction_summaries_ok | PASS | 4 episodes, every summary call completed |
| injected_tool_surface | SKIP | no injected arm |

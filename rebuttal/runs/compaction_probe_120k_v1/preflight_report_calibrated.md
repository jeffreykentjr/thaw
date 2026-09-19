# Preflight report

Run: rebuttal/runs/compaction_probe_120k_v1
Preregistration: reset8_2hz_amendment1
Attempts: 4; episodes (latest attempt): 4
Overall: PASS

| predicate | status | detail |
|---|---|---|
| plan_complete | PASS | 4 planned pairs present, cap not hit |
| terminal_or_disclosed_cap | PASS | 4/4 attempts disclosed |
| infra_fraction_under_threshold | PASS | threshold 0.2; all conditions under |
| cost_within_projection | PASS | factor 1.5; 4 episodes within limit |
| hash_freeze | PASS | one prompt, schema, and config hash per condition |
| replay_clock_reconciles | PASS | 2 episodes reconcile |
| deposits_match | PASS | 4 episodes match |
| stateless_cache_band | PASS | 4 episodes inside the band |
| context_budget_respected | PASS | 4 episodes within budget and under the 272K tier |
| compaction_summaries_ok | PASS | 4 episodes, every summary call completed |
| injected_tool_surface | SKIP | no injected arm |

# Pre-registration: exogenous injected-latency dose-response on LATSTRESS

Date: 2026-09-09. Author: Thaw benchmark team. Binary (all runs): the archived,
content-addressed thaw-sim-d39c71f491bf (sha256 d39c71f491bf...). Repo HEAD at
registration: 1cca2aa4 (adds the three draw pools this document registers).

This document is registered BEFORE the confirmatory data exists. At the time of
writing, only an N=3 terra cost-sizing probe (rate 8 and rate 16) has run on the
injected arm; those three-seed cells are pilots for cost/gap calibration and are
reported as such, not as confirmatory evidence. The full grid below is not yet
run.

## Why this pre-registration exists (honest status of the prior latency result)

The observational latency dose-response already recorded in
docs/experiments/experimental_program.md (SS4c) and latency_stress_condition.md
is EXPLORATORY, for three reasons that must be stated plainly:

1. The LATSTRESS condition was ENGINEERED after inspecting the mechanism: its
   short service loop was chosen so the certified holdable dispatch gap (~8.8)
   sits BELOW the LLMs' realized 8/16 Hz dose. The condition was selected to make
   latency bite; the dose-response measured on it is therefore not an
   out-of-sample test.
2. The replay dose-response x-axis is ENDOGENOUS: the realized dispatch gap is the
   rollout's OWN realtime inference latency times the replay rate, so a rollout
   that happens to think longer both moves right on x and may be a worse policy.
   x is self-selected, not assigned.
3. The paused -> replay step bundles latency with a TOOL/PROMPT change (replay
   drops the advance_ticks/wait_for clock tools and switches the guidance prompt).
   The observational contrast cannot separate latency from that bundle.

Separately disclosed for honesty: the registered PRIMARY contrast of the parent
campaign (terra economy, paused vs 2 Hz; prereg.py amendment1) returned a NULL --
the economy has no deadlines so latency does not bite on it; that failure is what
motivated the environment/latency conditions. FLOODR3 was retuned mid-campaign
(flood duration 2500 -> 2200) for a clean witness. Neither is hidden.

## What this registers (the confirmatory tests)

The injected-latency arm imposes an EXOGENOUS per-turn dose drawn with replacement
from a fixed, content-addressed pool (seeded by the episode seed), and drops the
clock tools uniformly at every dose. This makes x assigned (not self-measured) and
holds the tool change constant across the dose-response. Draw pools (committed,
1cca2aa4), each harvested from that model's own 8 Hz LATSTRESS replay per-call
latencies:

| model | pool n | p50 ms | values_sha256 |
|---|---|---|---|
| terra (openai.gpt-5.6-terra) | 1321 | 1477 | 2bcd4d3fd3bc1cbb |
| luna (openai.gpt-5.6-luna) | 1186 | 1458 | 56446cc94199272a |
| nemotron (nvidia.nemotron-super-3-120b) | 175 | 2723 | 687843568b9260bc |

Realized exogenous gap ~= pool_p50_seconds * replay_rate. Rate ladder {2,4,8,16}
gives terra/luna gaps ~{2.9, 5.9, 11.7, 23.5} and nemotron ~{5.4, 10.9, 21.8,
43.6}. Cross-model comparisons are made at MATCHED realized gap (per-rollout gap
binning), not at matched nominal rate.

### A-priori prediction (independent of the LLM data)

The certified heuristic/DP holdable for LATSTRESS is ~8.8 (config_feasibility
FEASIBLE; exhaustive DP dp_min 17.65; dp_replay K=1 gate, 0 overruns, strict
tolerance). The mechanism predicts survival collapses as the realized dispatch gap
crosses that holdable, REGARDLESS of controller. This location is fixed by the
config certificate before any LLM is run.

### Registered hypotheses

- H1 (within-model dose-response cliff): for each model, mean survival on the
  injected arm is high (>= 0.9) at exogenous gaps below the certified holdable
  (~8.8) and falls monotonically as the gap crosses it. Primary model: terra.
- H2 (capability ordering under exogenous latency): at MATCHED realized gap,
  survival is ordered terra >= luna >= nemotron, with at least the terra-vs-luna
  contrast CI-separated at the crossing gap (~11.7).
- H3 (tool-confound control): at the near-zero exogenous dose (rate 2, gap ~2.9)
  WITH the clock tools dropped, terra survival is >= 0.9 -- i.e. dropping the
  clock tools alone, without latency, does not by itself cause the collapse. This
  isolates latency from the tool change. (N=3-5 anchor; survival, not a powered
  contrast.)
- H4 (held-out falsification): a NEW short-service-loop config built and certified
  to a DIFFERENT holdable (target ~5) will show its survival cliff at ITS
  predicted holdable, not at LATSTRESS's ~8.8 -- the cliff LOCATION tracks the
  certificate, not the benchmark. Registered before that config's LLM runs; its
  config + certificate will be committed before its confirmatory cells run.

### Design

- Controllers: terra, luna, nemotron. Arm: injected (condition id
  <model>_LATSTRESS_injected), clock mode injected_latency, --llm-injected-latency-file
  the model's own pool above.
- Doses (rates): the crossing/collapse cells {8, 16} at N=10 per model (primary);
  a below-holdable survival anchor {4} at N>=5; the tool-control anchor {2} at
  N>=3 (terra). For nemotron whose pool is slower, lower rates {2,4,8} place it at
  gaps comparable to terra/luna's {4,8,16}.
- Seeds: 201.. (seed 0 excluded per the standing rule; provider_failure and
  action_budget rows excluded from all statistics; excluded-row counts reported).
- N target: 10 per primary (crossing) cell; the anchors as noted. Any deviation
  reported.
- Statistics (pre-declared): win-rate = Wilson 95%; interior mean survival =
  percentile-bootstrap 95%; the scripted/DP baseline is deterministic (exact, no
  CI) so LLM-vs-baseline are one-sample tests against a constant. Claims reported
  only where CI-separated. Per-rollout gap binning for all cross-model
  comparisons. A robustness table re-includes excluded rows mapped to 0.0 as a
  worst-case bound.

### What would falsify

H1 fails if terra survival does not fall as the exogenous gap crosses ~8.8 (i.e.
the fast-tempo latency effect was an artifact of the endogenous axis or the tool
change). H4 fails if the held-out cliff sits at LATSTRESS's holdable rather than
its own -- evidence the effect is condition-shopping, not a mechanism. Both
outcomes will be reported.

# Design of Experiments and Cost Estimates

Status: readiness and decision record, authoritative as of 2026-09-02
(cost sections re-based on measured cache-aware billing; design-option text
unchanged from 2026-09-01). Branch of record: experimental-bugs.

Verification: the pilot spend ledger confirms the five settled costs
(terra_L0_paused 37.0054, terra_L0_replay 152.188, terra_L1_paused 34.609,
luna_L0_paused 8.328, luna_L0_replay 81.627); the pilot summary confirms
terra_L0 both arms win at tick 18000 (S=1.0, a ceiling null) and terra_L1_paused
S=0.869; the corrected campaign confirmatory table confirms Terra L1 +0.163
(raw 0.004, Holm 0.016) and Luna L1 -0.044 (raw 0.074, Holm 0.223). The flat-model scenario
arithmetic of 2026-09-01 reproduces (a 1508.49, b 3400.43, c 6845.54 with
no-retry 5059, d 2053.66) and is kept for continuity; the 2026-09-02 revision
re-bases every cost on the measured cache-aware billing of
docs/experiments/cost_floor_readout.md (multipliers relative to the flat
model for the campaign instrument, stateless: terra 0.141, luna 0.013; Cost
Explorer reconciled; the chained-instrument figures are retired since
Amendment 1 Part A took effect on 2026-09-02) and on the measured per-cell
retry overhead (cost_reduction_options.md W5) in place of attempt-count
multipliers.

## 1. Purpose

This document is a readiness record, not a run. No full-cost LLM experiment is
authorized by committing it. Its job is to map each experiment the paper depends
on to the paper claim it supports, attach a defensible per-episode cost, and
state exactly what significance each level of spend would and would not buy, so
the owner can decide what to fund.

Money envelope (docs/experiments/spend_ledger.md): fresh new spend is capped at
USD 1500 total, with a USD 1000-1500 working target. The approximately USD 5000
full 8-cell by 10-seed matrix is deferred. Documented all-time paid spend across
every prior envelope is approximately USD 2986.93 plus an unquantified July
rebuttal-era amount. This record does not spend against the envelope; it prices
the options.

All per-episode costs below are either pilot-measured (2 Hz uncapped, seed 0,
corrected_phase12_reset8_2hz_pilot_v1) or a stated proxy for a cell that was
never run. Proxies are marked.

## 2. Paper thesis and the load-bearing result

Thesis: the simulation clock never pauses, so charging a controller's real
computation time to the world converts inference latency directly into lost
cooperative throughput. The resulting LLM failure is capability as much as
latency, not latency alone. The causal half of the argument (latency degrades
cooperation, but is necessary and not sufficient) is what raises the work above
a leaderboard.

Load-bearing result under the corrected instrument: the Terra L1
paused-minus-replay survival contrast of +0.163 (sign-flip raw p=0.004, Holm
p=0.016). rebuttal/corrected_campaign_summary.md calls this the campaign's only
surviving confirmatory contrast. If it does not hold, the causal claim has no
significance-backed support left: the Luna contrasts are null and
infrastructure-invalid, Terra L0 is a retracted step-cap artifact, and the
paper's currently printed causal arm (the C3 latency-injection arm) was never
regenerated on the corrected instrument.

Readiness gap: both paper versions (arxiv/main.tex on this branch and the b-side
paper-docs-combined manuscript) still present the LLM latency result via the
rescue-era Gen1 arms (16-40 Hz frontier band, paused-clock control, latency
injection). Neither yet contains the corrected paused-vs-replay L0/L1
confirmatory contrasts. The corrected campaign supersedes the historical results
for primary claims, and the reset-8 / 2 Hz rerun
(rebuttal/reset8_2hz_rerun_preregistration.md) is the pending, unfunded
experiment that would re-confirm the one surviving contrast at the corrected
uncapped settings.

## 3. Claim-to-experiment map

Status legend:
- live-confirmable: a fresh LLM run at the corrected settings can support or
  refute it inferentially.
- retracted-artifact: withdrawn as an instrument artifact; a run only confirms
  the withdrawal.
- null-descriptive: real result, but a null; no p-value can establish it, only a
  CI or equivalence bound.
- scripted-done: complete and archived (scripted or prior LLM); no new spend.
- deferred: priced here, not funded now.

| # | Paper claim | Supporting contrast / cells | Status |
|---|---|---|---|
| 1 | LOAD-BEARING: measured inference-time advancement materially harms Terra on L1; paused-minus-replay survival +0.163 (raw p=0.004, Holm p=0.016), the only Holm survivor of the 4-contrast family | terra_L1 paused vs replay, n=10 paired seeds (corrected_phase12_1x_v1); reset-8 / 2 Hz rerun re-tests uncapped | live-confirmable |
| 2 | Charged their measured request time, frontier LLMs never win (0/80 across the 16-40 Hz band; 0/40 paused controls) | Gen1 C1 frontier band (frontier_band_v1); corrected family shows 0 wins in every cell except terra_L0_paused | scripted-done, with a stated tension (see note) |
| 3 | Frontier models fail inside the realized-gap window a scripted controller survives, so the limitation is capability as much as latency | Gen1 C1 overlay (Terra @16/24 Hz, 0/10) on the scripted tolerance axis; corroborated by corrected matched-cadence medians | live-confirmable |
| 4 | Pausing the clock raises survival and completed deposits but still never wins (0/40): latency necessary, not sufficient | Gen1 C2 paused-vs-continuous (frontier_band_paused_v1); corrected path is the paused arm of the 4 contrasts (terra_L1_paused 0.709 > replay 0.532) | live-confirmable |
| 5 | Injecting latency at fixed model quality causally lowers survival (Terra +0.854 s, 8/10 seeds) | Gen1 C3 latency injection (frontier_latency_injection_v1, Terra @24 Hz) | scripted-done, SUPERSEDED (not regenerated on corrected instrument) |
| 6 | RETRACTED: Terra L0 paused-minus-replay +0.302 is a step-cap artifact | terra_L0 paused vs replay; all 10 replay seeds right-censored at the #270 cap; uncapped pilot shows replay wins | retracted-artifact |
| 7 | NULL: Luna shows no latency benefit; luna_L1 -0.044 (raw p=0.074, Holm p=0.223); Luna replay cells breach the 20% infra-validity threshold | luna_L0 and luna_L1 paused vs replay (corrected_phase12_1x_v1) | null-descriptive |
| 8 | Archived Qwen3.5-27B yields 2.5-2.8x the deposits of 3.5-4B despite a larger call gap (latency-quality association) | Archived matched zero-shot Qwen, route_interconnected, n=10, 2 Hz | scripted-done, context only (not a clean capability isolation) |
| 9 | 144-trajectory audit: dominant failures are 58 observation loops and 44 productive-but-too-slow losses; judge-vs-rule-engine agreement raw 0.714, Cohen kappa 0.658 | 144-run audit inventory + C5 judge-provenance relabel of a 35-run sample | scripted-done |
| 10 | Trained Qwen3.5-4B policies win 0/15 route_phased and 0/10 route_interconnected; reward-survival correlation only 0.246 | Final trained-policy evaluations (archived RL) | scripted-done |
| 11 | DP-guided adapter wins 16-32 Hz on the seed-0 pilot but only 3/10 at 32 Hz held-out (0/10 at 40 Hz), missing the 8/10-vs-2/10 robust-transition threshold | Guided Terra cells: 4-rate seed-0 pilot + held-out 32/40 Hz + confounded paused 60 Hz control | scripted-done |
| 12 | Shaped-reward exploitation bound: reward-bearing interrupting calls and observation loops appear only in archived Qwen traces | Operational reward audit over the 144-run inventory | scripted-done |
| 13 | Feasibility ceiling: every configuration is controllably solvable; exhaustive DP replay won 30/30 on L0 and L1, min buffer 17.32, zero divergence exclusions | Scripted DP-replay roofline + heuristic tolerance sweeps (cost 0) | scripted-done (free to regenerate) |

Notes on tensions the funding decision must carry:
- Claim 2: the blanket "never win" is contradicted at terra_L0. terra_L0_replay
  was right-censored (hit the #270 step cap alive in all 10 seeds), and the
  reset-8 uncapped pilot shows terra_L0_replay now wins (seed-0 outcome win,
  tick 18000, S=1.0). The claim is safe only when qualified to the informative
  16-40 Hz cadence and L1. Zero observed wins is not proof a model can never win
  (Wilson upper bound approximately 0.28 at 0/10).
- Claim 4: part of the deposit gain is mechanical (synchronous stepping lands
  deposits as successes rather than stale cancellations). Report as "more
  completed work," not "better control." The Luna 24 Hz paused gain is within
  noise.
- Claim 5: this is the paper's currently printed clean causal test, but it is
  not part of the corrected 4-contrast family and was never rerun after the
  #259/#260 fixes. To keep the causal claim defensible under corrected timing
  semantics, the Terra L1 contrast (claim 1) must re-confirm uncapped, because
  it now carries the causal estimand C3 used to carry.
- Claim 6: the fix for the artifact is precisely removing the #270 cap (uncapped
  steps in the rerun). L0 replay cells are the most expensive cells in the whole
  matrix.

## 4. The Design of Experiments

Corrected settings for every fresh cell: 2 Hz measured-latency replay (#275
modeling decision; OpenReward deprecated), reset interval 8 (#272),
max_output_tokens 1024 (#250), uncapped steps (#270), wall cap 14400 s,
18000-tick horizon.

### 4.1 The eight LLM cells

Per-episode cost is pilot-measured (flat model) unless marked proxy, then
re-based to true billing. The 2026-09-01 version of this table applied
attempt-count ratios (2.3x, 2.0x, 1.2x) as cost multipliers; that was an
error. Failed attempts die fast and cheap: across the corrected campaign the
27 excluded attempts cost USD 33.95 against USD 1065.07 kept, and the
measured per-cell cost overhead is what is applied below
(cost_reduction_options.md Section 1 item 5 and W5). The USD column applies
the smoke-measured stateless multipliers of cost_floor_readout.md Section 3
(terra 0.141, luna 0.013) to the historical flat figure; Cost Explorer
confirmed the multiplier basis on the pilot day (cost_floor_readout.md
Section 5). The flat column is the historical 2.5/10.0 model, kept only for
continuity with earlier records.

| Cell | Arm | Historical flat USD | Source | Retry overhead | USD |
|---|---|---:|---|---:|---:|
| terra_L0 | paused | 37.01 | pilot measured (settled 37.0054) | 0 | 5.22 |
| terra_L0 | replay | 152.19 | pilot measured (settled 152.188); 542 dispatches, 60M prompt tokens, 8788 s wall, the costliest cell | 0 | 21.46 |
| terra_L1 | paused | 34.61 | pilot measured (settled 34.6089) | 0 | 4.88 |
| terra_L1 | replay | 116.24 | proxy (unrun): 152.19 x campaign terra-replay L1/L0 ratio 0.764 | 0 | 16.39 |
| luna_L0 | paused | 8.33 | pilot measured (settled 8.3280) | 0.1 percent | 0.11 |
| luna_L0 | replay | 81.63 | pilot measured (settled 81.627) | 16.8 percent | 1.24 |
| luna_L1 | paused | 6.31 | proxy (unrun): 8.33 x campaign luna-paused L1/L0 ratio 0.758 | 1.9 percent | 0.08 |
| luna_L1 | replay | 69.63 | proxy (unrun): 81.63 x campaign luna-replay L1/L0 ratio 0.853 | 7.8 percent | 0.98 |

Paired cost per seed (paused + replay, retry overhead applied), historical
flat / current:
- terra_L1: 150.85 / 21.27
- terra_L0: 189.20 / 26.68
- luna_L1: 81.49 flat with measured overhead (6.31 x 1.019 + 69.63 x 1.078;
  146.83 under the withdrawn attempt multipliers) / 1.06
- luna_L0: 103.68 flat with measured overhead (8.33 x 1.001 + 81.63 x 1.168;
  197.74 under the withdrawn attempt multipliers) / 1.35

These flat-with-overhead pairs reproduce the corrected family totals of
cost_reduction_options.md W5: 10 x (150.85 + 189.20 + 81.49 + 103.68) =
5252.2 against 5251.91, and 3 x the same sum = 1575.7 against 1575.57 (the
residual is proxy rounding).

The luna cells are effectively free and both terra cells together cost
about USD 48 per seed pair; the cost of the family is set by terra alone.

### 4.2 The four confirmatory contrasts

| Contrast | Campaign result | Can ever reach significance | n required |
|---|---|---|---|
| terra_L1 paused vs replay | +0.163, raw p=0.004, Holm p=0.016; the one confirmatory survivor | yes (real effect) | n>=6 single-test (floor 0.031); n>=8 under Holm-of-4 (floor 0.0078 < 0.0125) |
| terra_L0 paused vs replay | +0.302 retracted as #270 artifact; uncapped both arms saturate S=1.0, paired difference collapses to ~0 | no (ceiling null) | never; no non-zero pairs, so no n yields a p |
| luna_L1 paused vs replay | -0.044, raw p=0.074, Holm p=0.223; null; replay cell breaches 20% infra threshold | no (null) | never; needs equivalence/precision CI, not a p |
| luna_L0 paused vs replay | not estimable in campaign (censored); uncapped both arms lose (paused S=0.363, replay S=0.471), null direction | no (null/censored) | never; needs equivalence CI |

### 4.3 Secondary contrasts (analysis-only, no incremental runs)

| Contrast | Result | Significance | Incremental cost |
|---|---|---|---|
| L0-vs-L1 latency-margin gradient (within model, per arm) | descriptive: L1 lowers survival vs L0; terra paused 1.000 to 0.709, luna paused 0.390 to 0.302; consistent-sign gap | reachable at n>=6 single-test (no Holm family) | USD 0; re-pairs episodes already funded for the confirmatory cells |
| Cross-model Terra-vs-Luna capability gap (matched level/arm) | descriptive: large controller-quality gap at every matched cell (L1 paused 0.709 vs 0.302), persists at matched cadence | reachable at n>=6 single-test | USD 0; re-pairs already-funded episodes |

Both secondaries support the residual-capability-gap half of the thesis
(claim 3), the half that does not depend on the single fragile contrast.

## 5. Statistics of significance

The confirmatory instrument is a seed-paired sign-flip (exact permutation) test
on per-seed paused-minus-replay differences. Its smallest attainable two-sided p
at n pairs is 2 / 2^n:

| n pairs | sign-flip floor p | crosses single-test alpha 0.05 | crosses Holm-of-4 threshold 0.0125 |
|---:|---:|---|---|
| 3 | 0.250 | no | no |
| 5 | 0.0625 | no | no |
| 6 | 0.031 | yes | no |
| 8 | 0.0078 | yes | yes |
| 10 | 0.002 | yes | yes |

Consequences the budget cannot escape:
- A minimum of n=6 paired seeds is required for any single confirmatory test to
  be able to reach alpha=0.05, and n=8 for a test to clear the Holm threshold
  when corrected across the 4-contrast family.
- Significance is attainable only for a contrast with a real, consistent-sign
  effect. Of the four confirmatory contrasts, only terra_L1 qualifies. terra_L0
  is a ceiling null (both arms saturate S=1.0 uncapped, so there are no non-zero
  pairs and no n produces a p). luna_L0 and luna_L1 are nulls; a sign-flip test
  can never establish a null. The Luna cells need a precise confidence interval
  or an equivalence bound, not a p-value, and adding seeds does not move a null
  across alpha.
- The reset-8 / 2 Hz rerun as pre-registered (Option A, seeds 1-5) is n=5. At
  n=5 the floor is 0.0625 > 0.05, so the rerun can only directionally confirm
  the Terra L1 effect uncapped; it cannot re-establish significance. The
  pre-registration states this explicitly. Re-establishing significance at the
  corrected settings requires n>=6 (single primary) or n>=8 (under Holm).

Exact plug-in power on the observed terra_L1 pool (not the floor argument
above) is tabulated in cost_reduction_options.md Section 4, S0: at alpha 0.05
the single-primary power is 0.531 at n=6, 0.962 at n=8, 0.998 at n=10, and
1.000 at n=12; under Holm-of-4 it is 0.430 at n=8, 0.930 at n=10, and 0.996
at n=12. The tie-attainability failure channel depends on the design: under
Holm-of-4 (8 informative pairs needed) it is 7.0 percent at n=10 and 0.4
percent at n=12; under the single primary of Amendment 1 (6 informative
pairs needed) it is 0.16 percent at n=10 and about 0.005 percent at n=12.
The luna equivalence (TOST) table is in the same section, S4.

## 6. Cost scenarios

Projected spend is the sum over included cells of per-episode cost times seed
count, with the measured retry overhead applied to the luna replay cells. The
flat column is the 2026-09-01 figure (kept for continuity; its luna rows carry
the withdrawn attempt multipliers, so the corrected flat total for the family
is 5251.91 and for the n=3 scenario 1575.57, per cost_reduction_options.md
W5). The USD column is the number that now governs.

| Scenario | Scope | Historical flat USD (2026-09-01) | USD | Reaches significance on | Fits USD 1500 |
|---|---|---:|---:|---|---|
| (a) terra_L1 only, n=10 | 20 episodes | 1508.49 | 212.7 | claim 1 (terra_L1 paused > replay); as a lone primary n>=6 suffices | yes |
| (b) both Terra contrasts, n=10 | 40 episodes | 3400.43 | 479.5 | claim 1 only; terra_L0 is a ceiling null (claim 6 descriptive) | yes |
| (c) full 4-contrast family, n=10 | 80 episodes | 6845.54 (5251.91 corrected) | 503.6 | claim 1 (n>=8 under Holm-of-4); luna cells buy equivalence bounds (claim 7), terra_L0 the descriptive collapse (claim 6) | yes, about three times over |
| (d) all-4 descriptive, n=3 | 24 episodes | 2053.66 (1575.57 corrected) | 151.1 | none; point estimates only | yes |

Variants of scenario (a), historical flat / current:
- terra_L1, n=12: 1810.20 / 255.2 (single-test power 1.000;
  single-primary tie-attainability residual about 0.005 percent; chosen for
  power margin against a future sign reversal, see Amendment 1 B1).
- terra_L1, n=9: 1357.65 / 191.4.
- terra_L1, n=8: 1206.80 / 170.2 (the Holm-of-4 minimum).
- terra_L1, n=6: 905.10 / 127.6 (single-test minimum).

The efficient frontier has moved: the full family at n=10 costs about a
third of the envelope, and the program in Amendment 1 of
rebuttal/reset8_2hz_rerun_preregistration.md (primary at n=12, terra_L0 at
n=6, both luna cells at n=12 for equivalence, an injected-latency arm, a
reset ablation, seed-0 preflight, and one restart margin) totals about USD
720.

## 7. Recommendation framing (owner decides)

- The envelope no longer binds the four-contrast family. The family at n=10
  is about USD 504 and the full Amendment 1 program about USD 720 against the
  USD 1500 cap. The binding constraints are now scientific: the fully censored terra_L0
  ceiling cell, the two expected-null luna cells, Holm attainability and
  ties on the single live contrast, luna's day-scale latency variation in
  the replay arm, and reviewer credibility of any instrument change.
- The design that addresses those constraints is written as Amendment 1 of
  rebuttal/reset8_2hz_rerun_preregistration.md: a single confirmatory
  terra_L1 contrast at n=12 (no Holm family), terra_L0 as a descriptive
  manipulation check, preregistered TOST equivalence for both luna cells, a
  futility look at n=6 that doubles as the data-quality checkpoint, an
  injected-latency arm that re-anchors the causal claim (replacing the
  never-regenerated C3 test, claim 5), and a reset-interval ablation as a
  registered secondary.
- The instrument is decided: the behavioral equivalence probe
  (docs/experiments/instrument_equivalence.md) passed on 2026-09-02 and
  Amendment 1 Part A is in force (stateless conversation mode, explicit
  cache, reasoning replay by id, mechanics block in the system prompt).
- No full-cost run is authorized by this record; campaign launch is a
  separate owner decision. All secondaries in 4.3 and the scripted feasibility
  roofline (claim 13) are USD 0 and accompany whatever is funded.

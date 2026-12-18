# Cross-campaign paid spend ledger

Status: authoritative as of 2026-09-01. This is the single accounting record
for paid LLM spend across all campaign eras. Result documents remain
authoritative for scientific claims; this ledger is authoritative for money
and caps. Every figure cites its committed source.

## Accounting rules

1. A figure enters this ledger only if it is committed: a spend ledger JSONL,
   a manifest spend field, a sum over committed summary rows, or a stated
   figure in a committed result document. When a stated figure disagrees with
   a committed machine-readable sum, the machine-readable sum governs and the
   disagreement is recorded.
2. Settled spend is authoritative. Reservations that never settled are
   released, not counted.
3. Preflight, smoke, dry-cell, and pilot spend is real spend and is counted
   in the envelope that paid for it.

## Paid spend by campaign

All amounts USD. "Cap regime" names the envelope the spend was charged to at
the time.

| Date | Campaign | Settled USD | Committed source | Cap regime |
|---|---|---:|---|---|
| 2026-07 | NeurIPS rebuttal era (frontier_matrix, frontier_n10_v1, guided_v1, factorial, Qwen cells) | not recorded | rebuttal/progress_log.md contains no USD figures | none recorded |
| 2026-08-18 | C1 frontier band (frontier_band_v1) | 183.14 | frontier_band_v1/manifest.json:13 (cumulative_spend_usd 183.144753) | rescue envelope; manifest max_spend_usd 1500.0 (line 18) |
| 2026-08-18 | C-arm dry cell (frontier_band_drycell) | 10.66 | frontier_band_drycell/manifest.json:16 | rescue envelope; batch cap 60 |
| 2026-08-18 | C2 paused arm (frontier_band_paused_v1) | 90.83 | frontier_band_paused_v1/manifest.json:13 | rescue envelope; batch cap 300 |
| 2026-08-18 | C3 latency injection (frontier_latency_injection_v1) | 22.12 | frontier_latency_injection_v1/manifest.json:13 | rescue envelope; batch cap 300 |
| 2026-08-18 | C5 judge provenance calls | ~1.50 | docs/archive/2026-08-rescue/judge_provenance_c5_results.md:118-122 ("roughly 1-2 USD"); no ledger | rescue envelope |
| 2026-08-28 | Phase 1 fast-family LLM (phase1_llm_v1) | 102.40 | sum of cost_usd over phase1_llm_v1/summary.jsonl (102.3963) | phase 1 registered cap (docs state est. 540, phase1_design.md:211; manifest spend_cap_usd 400.0) |
| 2026-08-28 | Phase 2 fast-family (phase2_v1) | 397.38 | sum over phase2_v1/summary.jsonl (397.3841); phase2_results.md:13-14 | phase 2 registered cap 480 |
| 2026-08-29 | Phase 3 R1 (phase3_r1_v1) | 176.99 | sum over phase3_r1_v1/summary.jsonl; phase3_r1_recalibration.md:122 | per-run |
| 2026-08-29 | Phase 3 R2 (phase3_r2_v1) | 99.86 | sum over phase3_r2_v1/summary.jsonl; phase3_r2_specialization.md:168 | per-run |
| 2026-08-29 | Phase 3 R3 (phase3_r3_v1) | 221.42 | sum over phase3_r3_v1/summary.jsonl; phase3_r3_nonstationarity.md:76 | per-run |
| 2026-08-29 | Phase 3 R4 (phase3_r4_v1) | 253.29 | sum over phase3_r4_v1/summary.jsonl; phase3_r4_scale.md:65 | per-run |
| 2026-08-30 | Corrected phase 1-2 LLM campaign (corrected_phase12_1x_v1; 3 Hz measured-latency replay) | 1099.02 | sum of cost_usd over llm/summary.jsonl, 107 attempts (1099.0193); run README.md:36 | corrected rerun cap 1500 |
| 2026-08-30 | Corrected campaign setup/smoke | 14.56 | derived: corrected_campaign_summary.md:92-94 (1113.58 inclusive) minus 1099.02; not separately committed | corrected rerun cap 1500 |
| 2026-08-31 | Reset-8 2 Hz pilot (corrected_phase12_reset8_2hz_pilot_v1) | 313.76 | spend_ledger.jsonl: 5 settled episodes, 313.758075, no open reservations | launched with its own 500 cap (manifest.json:150); counted against the corrected envelope by this ledger |
| 2026-09-02 | Billing probe (cost_floor_smoke_v1/probe, 36 direct API calls, both models) | 0.16 | probe/probe.json usage fields priced at Bedrock list with cache-aware identity (0.1557); 0.32 under the old flat model | new envelope (authorized 2026-09-01) |
| 2026-09-02 | Cost-floor smoke episodes (cost_floor_smoke_v1, 4 settled 40-step episodes) | 1.14 | cost_floor_smoke_v1/spend_ledger.jsonl: 4 settled rows, 1.139102, no open reservations; rows priced at Bedrock list, cache-aware (schema 5) | new envelope (authorized 2026-09-01) |
| 2026-09-03 | Seed-0 preflight of the eight base cells (preflight_amendment1_v1, 8 settled episodes, Amendment 1 instrument) | 79.70 | preflight_amendment1_v1/spend_ledger.jsonl (79.7033); rows priced at Bedrock list, cache-aware (schema 7) | new envelope |
| 2026-09-03 | Effort sizing probe (effort_probe_v1, 80 direct calls, 4 effort levels x 2 models) | 0.14 | effort_probe_v1/effort_probe.json total_cost_usd 0.1352 | new envelope |
| 2026-09-03 | Luna equivalence block and luna paused effort curve, partial (luna_block_partial_v1; 31 complete episodes plus 7 partial episodes stopped by the operator) | 8.52 | luna_block_partial_v1/spend_ledger.jsonl (38 settled rows; 4.97 of it partial, not measurements) | new envelope |
| 2026-09-03 | Compaction measurement, first launch, aborted (compaction_probe_120k_v0_aborted; one settled terra_L1_paused episode with failed summaries, plus an unsettled partial replay episode) | 11.74 settled plus about 2 unsettled | compaction_probe_120k_v0_aborted/spend_ledger.jsonl (11.7382 settled); the partial replay episode was in flight for a few minutes when stopped and has no ledger row | new envelope |
| 2026-09-03 | Compaction measurement, second launch, aborted before any settlement (summary calls missed the cache; 584 steps of terra_L1_paused at stop time) | about 11 unsettled | estimate: 584 calls at the measured 0.0189 per call; the run directory was replaced by the relaunch and has no ledger row | new envelope |
| 2026-09-03 | Cache-prefix probes (16 direct luna calls) and a 60-step luna cache check episode | 0.10 | luna_cache_check ledger 0.0548 plus 16 probe calls at about 0.003 each; not committed | new envelope |
| 2026-09-03 | Compaction measurement (compaction_probe_120k_v1; four L1 cells at seed 0) | 131.90 | compaction_probe_120k_v1/spend_ledger.jsonl (131.8995 settled, no open reservations) | new envelope |
| 2026-09-02 | Instrument equivalence probe (instrument_equivalence_v1; three paused arms x seeds 101-103 plus a replay pair on seed 101, terra_L1, full episodes) | 136.20 | instrument_equivalence_v1/spend_ledger.jsonl: 11 settled rows, 136.202, no open reservations; per batch A 29.74, B 32.69, C 12.61, A_replay 37.56, C_replay 23.60; rows priced at Bedrock list, cache-aware | new envelope (authorized 2026-09-01) |

The pilot settled 5 of 8 cells, all on smoke seed 0 (terra_L0_paused 37.01,
luna_L0_paused 8.33, luna_L0_replay_f1 81.63, terra_L0_replay_f1 152.19,
terra_L1_paused 34.61); terra_L1_replay_f1, luna_L1_paused, and
luna_L1_replay_f1 were never attempted.

Known discrepancies, committed sums govern:

- phase3_llm_confirmation_runbook.md:5 states "~$650 total" for R1-R4; the
  committed summaries total 751.56.
- docs/rescue_summary.md:43 states "~$300" for the C arm; the committed
  manifests total 306.75 before C5.
- phase1_results.md:26-27 states a $540 phase 1 cap; the committed manifest
  records spend_cap_usd 400.0. Spend (102.40) was under both.

Documented all-time paid spend across every envelope: approximately 2,986.93,
plus an unquantified July rebuttal-era amount.

## The old USD 1500 cap

The cap is stated in five places and the statements disagree on scope:

1. docs/experiments/timing_correction.md:82 (preregistered 2026-08-29):
   corrected results must "share one aggregate hard paid-rerun cap of USD
   1500".
2. rebuttal/corrected_campaign_summary.md:76-77: "Paid launches share an
   atomic USD 1,500 cap."
3. rebuttal/corrected_campaign_summary.md:92-94: "The paid campaign cost USD
   1,099.02 against the USD 1,500 cap, or USD 1,113.58 including setup/smoke
   runs."
4. rebuttal/runs/corrected_phase12_1x_v1/README.md:36: "The campaign cost USD
   1099.02 under the preregistered USD 1500 cap." Machine form:
   llm/manifest.json:164, spend_cap_usd 1500.0.
5. docs/rescue_summary.md:43-44 (2026-08-18, rescue era): "Spend ~$300 of the
   $1500 cap." Machine form: frontier_band_v1/manifest.json:18,
   max_spend_usd 1500.0.

Disagreements:

- Scope. Statement 5 predates statement 1 by eleven days and charges the
  rescue C arm to a USD 1500 cap; statements 1 through 4 define a USD 1500
  cap for the corrected paid reruns and count only corrected spend against
  it. Either these are one envelope, in which case it is overspent, or two
  envelopes that share a number.
- Smoke. Statement 3 gives an exclusive figure (1099.02) and an inclusive
  figure (1113.58) without saying which one counts against the cap.
- Atomicity. Statements 1 and 2 require one shared atomic cap, but the
  completed campaign's aggregate ledger lives outside the repository
  (llm/manifest.json:2, ~/code/thaw-corrected-spend-ledger.jsonl)
  and the pilot launched under a separate fresh USD 500 cap with a fresh
  in-repo ledger (pilot manifest.json:86-89, 150) rather than drawing down
  the shared ledger.

## Cap arithmetic

Every row includes the pilot's 313.76, because timing_correction.md:82 makes
the cap aggregate across all corrected paid reruns.

| Reading | Total against old cap | Remaining of 1500 |
|---|---:|---:|
| A: C arm excluded, setup/smoke excluded | 1412.78 | 87.22 |
| B: C arm excluded, setup/smoke included (adopted) | 1427.34 | 72.66 |
| C: full C arm (306.75) counts, setup/smoke excluded | 1719.53 | -219.53 |
| D: full C arm counts, setup/smoke included | 1734.09 | -234.09 |
| E: literal C1 batch only (183.14) counts, setup/smoke included | 1610.48 | -110.48 |

Adopted reading: B.

- The corrected-era cap was preregistered on 2026-08-29 for corrected phase
  1-2 and phase 3 results. The C arm ran on 2026-08-18 on the rescue branch
  under its own envelope and per-batch sub-caps, and the corrected campaign's
  own accounting carries no C-arm balance in. The two USD 1500 figures are
  two envelopes that share a number.
- Setup/smoke counts because it is real settled spend, the campaign summary
  publishes the inclusive figure, and counting preflight is the conservative
  choice the new envelope makes explicit.

Status under the adopted reading: the old cap is exhausted for practical
purposes. Nominal headroom of 72.66 is below the cost of any informative next
step: settled 2 Hz episodes ranged 8.33 to 152.19 (median 37.01) and the two
settled replay episodes cost 81.63 and 152.19. Under readings C, D, and E the
cap is already overspent. All readings reach the same operational conclusion:
no further spend was possible under the old cap.

## New envelope, authorized 2026-09-01

The owner authorized a fresh envelope on 2026-09-01. It replaces the old USD
1500 cap, which is retired at the adopted closing balance of 1427.34 spent.

- Hard maximum: USD 1500 total new spend. Preflight, smoke, pilot completion,
  and retries are all included. Nothing is exempt.
- Target spend: USD 1000 to 1500.
- Prior spend does not carry in; the new envelope starts at zero.
- The previously projected 80-episode full matrix, at approximately USD 5000,
  is explicitly not authorized and remains deferred.

Status 2026-09-03 (evening): 382.58 spent (billing probe 0.1557,
smoke 1.1391, equivalence probe 136.202, seed-0 preflight 79.7033, effort
probe 0.1352, luna block partial 8.52, compaction measurement
131.90 settled plus 11.74 settled and about 13 unsettled from
its two aborted launches and 0.10 of probes), 1117.42 remaining.
Unsettled partial episodes are counted here at their trace-based estimate
because the money was spent even though no ledger row settled. Pricing basis changed on 2026-09-02: rows from schema 5 onward are
priced per model at Bedrock list with cache-aware billing
(tools/baselines/llm_pricing.py) and also carry cost_usd_legacy_flat; earlier
rows in this table are the old flat 2.5/10.0 model. See
docs/experiments/cost_floor_readout.md for the repricing of historical spend
and its Section 5 for the Cost Explorer reconciliation (invoice 80.89 for the
rescue arms, 1287.66 for Aug 28 to 30, 73.41 for the pilot; unit prices match
llm_pricing.py on every line). The figures in the table above remain the
modeled flat amounts that were charged against the caps at the time.

Rules for the new envelope:

1. One committed in-repo spend ledger JSONL records every reservation and
   settlement for the whole envelope. Batches append to it or reference it;
   no out-of-repo ledger paths.
2. No forked caps. A batch may declare a lower operational stop, but its
   spend draws down this single envelope.
3. Reservations that never settle are released, not counted; settled spend is
   authoritative.
4. Any USD figure quoted in prose must match the committed ledger sum, and
   this document's table is updated in the same change that commits new
   spend evidence.

Authorization 2026-09-04: calibration probes, no spend yet. The owner
authorized GPT calibration probes on Bedrock for the economy gradient
calibration (docs/experiments/economy_gradient_calibration.md Section 6)
up to USD 400 of the 1117.42 remaining, in staged ceilings S1 9, S2 81,
S3 123, S5 40, S4 147 (cumulative 400), on probe seeds 0, 201, and 202
only, on the compaction instrument, under a recorded prereg divergence
because the econ configs are not yet registered. No spend has occurred
under this authorization: the remaining balance stays 1117.42 until a
probe settles, at which point the table above gains a row citing
rebuttal/runs/econ_gpt_probe_v1/spend_ledger.jsonl and this note is
updated in the same commit. The probes draw down this envelope through
the single shared ledger (rule 1); the 400 is an operational stop under
rule 2, not a forked cap.

## Sources checked that contain no USD figures

- rebuttal/progress_log.md: zero USD figures.
- rebuttal/frontier_band_v1_preregistration.md: no spend cap stated.
- rebuttal/runs/smoke/ traces: no cost fields.
- corrected_phase3_1x_v1 and corrected_phase3_per_agent_scale_1x_v1: scripted
  only; all committed cost_usd fields are 0.00.

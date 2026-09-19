# Reset-8 / 2 Hz corrected rerun: preregistration

Status: preregistered 2026-09-01. Design frozen at this document. Any change
after the first paid episode is an amendment appended here with its rationale.
Amendment 1 (2026-09-02, in force as of 2026-09-02 after the equivalence probe
verdicts in docs/experiments/instrument_equivalence.md) is appended at the end
of this document; it supersedes the Option A design and the instrument list
below.

Scope note (2026-09-01): docs/experiments/doe_and_costs.md is the authoritative
design-of-experiments and cost record. It establishes that Option A below (n=5)
can only DIRECTIONALLY confirm terra_L1; the sign-flip floor is 2/2^5 = 0.0625,
so no contrast reaches significance at n=5. Re-establishing significance needs
n>=6 (single primary) or n>=8 (under Holm-of-4), which within the USD 1500
envelope is feasible only as a terra_L1-only primary test. The funding scope is
an open owner decision (see doe_and_costs.md Section 7); when it is made, the
design below is superseded by an amendment recording the chosen scope and n.

This run re-tests the corrected phase 1-2 LLM contrasts at the corrected
uncapped settings (2 Hz measured-latency replay, reset interval 8, no step
cap), where the step-cap censoring artifact of the completed 3 Hz stratum
(#270) is gone. It is scoped to fit the fresh spend envelope in
docs/experiments/spend_ledger.md, not the deferred approximately USD 5000 full
matrix.

## Fixed configuration

| Parameter | Value | Source / rationale |
|---|---|---|
| Replay rate | 2 Hz (2 base ticks / wall second) | timing_correction.md "Replay-rate decision (#275)" |
| Mantle reset interval | 8 | phase1_design.md A10 (#272); scoped, not ablated |
| max_output_tokens | 1024 | phase1_design.md A9 (#250) |
| Step cap (llm_max_steps) | 0 (uncapped) | removes the #270 step-cap censoring confound |
| Wall cap | 14400 s per episode | run_level_matrix.py; 9000 s pure-replay floor at 2 Hz + headroom |
| Horizon | 18000 ticks | level0_1x / level1_1x max_ticks |
| Models | terra, luna | run_level_matrix.py LLM_MODELS |
| Reasoning effort | low | run_level_matrix.py REASONING_EFFORT |

## Design (Option A: gated L1 pairs)

Preflight (all at smoke seed 0), completing the three cells the pilot never
reached: terra_L1_replay_f1, luna_L1_paused, luna_L1_replay_f1. After
preflight, all four L1 cells have seed-0 descriptive coverage (terra_L1_paused
seed 0 is already in the pilot).

Main run: the four L1 cells (terra/luna x paused/replay_f1) at five fresh
matched seeds (1 to 5). Seeds are paired across the paused and replay arms.

Cut relative to the full matrix: all L0 cells beyond the pilot's single seed,
and seeds 6 to 10. These are descriptive-only in this run, not inferential.

Estimands:

- terra_L1 paused-minus-replay (re-test of the campaign's only surviving
  confirmatory contrast, +0.163 at 3 Hz capped) at n = 5 paired seeds.
- luna_L1 paused-minus-replay (campaign null) at n = 5 paired seeds, a
  consistency check.

Seed 0 is smoke/selection only and never enters an estimand denominator
(phase1_design.md Section 2.2). All inferential claims rest on seeds 1 to 5.

Power: the campaign detected terra L1 +0.163 at n = 10 (Holm p = 0.016). At
n = 5 paired seeds only a similar-or-larger effect can reach significance, so
this run is directional confirmation, not a fresh powered test; luna L1 is a
consistency check. This limitation is stated up front, not discovered after.

## Budget and stopping rules

- Governing envelope: docs/experiments/spend_ledger.md, fresh USD 1500 maximum
  total new spend (preflight and retries included), USD 1000 to 1500 target.
- One in-repo spend ledger JSONL for the whole envelope; no forked caps, no
  out-of-repo ledger paths.
- Hard `--max-spend-usd` set to the envelope, drawing on the single shared
  ledger. Mid-campaign-block validity: the runner interleaves seed-major
  (run_level_matrix.py; outer loop over seeds, inner loop over conditions,
  paused before replay within a seed), so a cap-stop leaves every completed
  seed as a full matched set and at most orphaned paused episodes in the
  blocking seed. The #278 common-seed restriction (paired_diffs and
  paired_diff_bounds intersect the seed sets across arms) drops those orphans,
  so a block yields a valid paired design at reduced n, never an unbalanced
  one. Pin `--llm-workers 1`: a single worker makes the within-seed halt
  deterministic and removes the multi-worker reservation-race window that could
  orphan a replay arm.
- Per-condition cost estimates are set from pilot-observed costs, not the
  runner defaults, so the reservation gate is honest before observations
  accrue: terra_L1_paused ~35, terra_L1_replay ~116-152, luna_L1_paused
  ~6-23, luna_L1_replay ~70-173 (per-episode USD; docs/experiments/
  spend_ledger.md and the reset-8 pilot).
- Per-condition 3x hard gate retained (phase1_design.md): a cell whose
  realized per-episode cost exceeds 3x its point estimate stops for
  re-projection before continuing.
- Projected total at pilot-observed costs: ~USD 1376 (preflight ~242 + main
  ~1134). Worst case on paper exceeds the envelope; the hard cap plus the
  per-condition 3x gate bind it, and the seed-major order means a stop still
  leaves a valid paired design at reduced n.
- `--llm-max-steps 0` removes the #270 step cap, so the observation-contract
  fail-closed path (#277) is exercised for the full 18000-tick horizon. That
  path is now graded: dropping an optional observation section is recorded and
  non-fatal, and only a genuine core overflow becomes a distinct
  observation_contract_overflow outcome that is excluded and not retried
  (no paid retry loop).

## Analysis handling (pre-committed)

- Censoring: a wall-censored episode is partially identified, not voided. The
  contrast reports the clean-pair point estimate, mean-paired-difference
  bounds, and sign identification descriptively. A censored contrast does NOT
  gate significance: it contributes 1.0 to the confirmatory Holm family. A
  valid worst-case p for the sign-flip test over the identified set is
  intractable, and a per-coordinate heuristic is anti-conservative (it can
  manufacture significance), so the sound path to a significant censored
  contrast is a targeted rerun of the censored episode to make it estimable
  (analyze_level_matrix.py paired_diff_bounds, #278). With the step cap removed
  and any censored episode rerun when the envelope allows, the key contrasts
  are expected to be fully estimable.
- Infra threshold: the preregistered unrecoverable-fraction rule governs cell
  validity; per-seed attempt counts are reported as a survivorship diagnostic,
  not an automatic invalidator (phase1_design.md A11).
- Stratum separation: this 2 Hz run is never pooled with the completed 3 Hz
  stratum; the analyzer dedupes on (condition_id, seed) and would overwrite
  rows across rates.
- Truncation billing: max_output_tokens retries bill their wall time into the
  replay clock and are counted in output_cap_retries per episode (#276).

## Go / no-go gates (all must hold before the main paid run)

G0. Projected cost <= envelope under pilot-derived per-condition estimates,
with the hard `--max-spend-usd` set. Verified from the committed ledger.

G1. Blocking code fixes merged with tests green: #276 truncation billing, #278
partial-identification estimator, wall-cap derivation, plus the recorded
amendments (A9, A10, A11; #275 decision; spend_ledger.md).

G2. A fresh red-team round PASSES on the #274-era surface (contract, censoring
analysis, spend gate, wall cap, billing). No provider run starts without an
unqualified PASS (progress_log.md standing rule).

G3. Preflight soundness proof (the three seed-0 cells above). 2 Hz soundness is
demonstrated, not asserted, before any scale:
  - every preflight episode terminates cleanly (a natural win/loss or a
    disclosed cap hit), with wall time inside the 14400 s cap;
  - billing is correct and complete: for each episode the replay clock
    (latency_replay_total_ticks) reconciles with the summed provider-latency
    windows in the trace, output_cap_retries is recorded, and truncation
    retries (including the truncated-failure and post-truncation timeout exits)
    bill their window. This preflight is the integration check for the #276
    billing path, which has no unit-level regression guard: the episode loop
    needs a live sim and provider, so it is verified here on real traces.
  - the paused and replay arms are estimable and produce a well-formed
    contrast under the committed analysis;
  - realized per-episode costs re-project the main run to fit the envelope;
    if not, the design is re-scoped (fewer seeds) before proceeding.

Partial or aborted preflight is disclosed in the run record with its cause
(the pilot's undisclosed 5-of-8 stop is the failure mode this gate exists to
prevent).

## Deferred

The full 8-cell x 10-seed matrix (~USD 5000) is not authorized. If terra L1
replicates directionally here and a powered test is wanted, that is a separate
funding request, with per-cell costs now calibrated by this run.

## Amendment 1 (2026-09-02)

Status: drafted 2026-09-02; in force as of 2026-09-02. The instrument part
(A) was conditional on the verdicts recorded in
docs/experiments/instrument_equivalence.md; those verdicts are C PASS and B
PASS, resolving Part A to stateless / explicit conversation mode, reasoning
replay by id, mechanics block on (arm C). The replay-arm latency p50 shift
between A and C was -12.3 percent on one seed (1353 to 1187 ms), under the 15
percent rule, and is accepted as a disclosed instrument difference
(instrument_equivalence.md Section 3.6): the campaign's replay arm measures
the stateless instrument's own latency. The stateless column of Part C
applies (720.0 total, about 780 headroom under the 1500 cap). No paid
campaign episode has run under this preregistration, so this amendment
replaces the Option A design rather than modifying a live run.

Rationale. The cost batch (commits b91c021 through 1cd0374 on
experimental-bugs; docs/experiments/cost_floor_readout.md) changed the
instrument in two ways and repriced every cell. Cost Explorer reconciliation
(cost_floor_readout.md Section 5) confirmed the per-model unit prices and the
cache-billing semantics. At the measured multipliers the money envelope no
longer binds the four-contrast family, so the design question becomes what the
family should be, not what it can afford (docs/experiments/doe_and_costs.md
Section 7).

### Part A: instrument

| Parameter | Option A value | Amendment 1 value | Source |
|---|---|---|---|
| Conversation mode | chained (previous_response_id, checkpoint reset every 8 turns) | stateless (explicit input array: developer instructions, local history since the last reset, new turn items; reset-8 window preserved by construction) | tools/baselines/llm_providers.py; cost_floor_readout.md Section 1 |
| Cache mode | none read | explicit (breakpoint markers, prompt_cache_key = run id per episode) | same |
| Reasoning replay | server-side by chain | by id (encrypted fallback available) | probe E5, cost_floor_readout.md Section 2 |
| Mechanics block | in every per-turn observation | once, in the system prompt | tools/baselines/llm_agent.py |
| Provider client | new bearer token and HTTP client per call | one per episode | llm_providers.py |
| Pricing basis | flat 2.5 / 10.0 USD per Mtok | bedrock_list, cache-aware per model (tools/baselines/llm_pricing.py); cost_usd_legacy_flat retained on every row | cost_floor_readout.md Section 5 |
| Summary schema | 4 | 6 (adds tokens_cached, tokens_cache_write, pricing_basis, deposits by tick, throughput and behavior columns) | tools/experiments/run_level_matrix.py |

Unchanged: 2 Hz replay rate, reset interval 8, max_output_tokens 1024,
uncapped steps, 14400 s wall cap, 18000-tick horizon, reasoning effort low,
terra and luna, level0_1x and level1_1x.

Equivalence evidence. Three-arm probe on terra_L1, level1_1x, uncapped, seeds
101 to 103 (outside the campaign seed set), recorded in
docs/experiments/instrument_equivalence.md and
rebuttal/runs/instrument_equivalence_v1:

| Arm | Conversation / cache | Mechanics block | Runs |
|---|---|---|---|
| A (pilot instrument) | chained / off | off | paused seeds 101-103; replay_f1 seed 101 |
| B | chained / off | on | paused seeds 101-103 |
| C (candidate) | stateless / explicit, reasoning by id | on | paused seeds 101-103; replay_f1 seed 101 |

Pre-stated reading rules (fixed before any probe spend; descriptive, since
n = 3 cannot test, so the rules are about consistent-sign shifts):

- Primary behavioral endpoints, paired by seed: survival_fraction, deposits by
  T for T in {2000, 4000, 8000, final} from the metrics file,
  decision_efficiency (dispatch turns over decision turns, clock turns counted
  separately).
- C is accepted as the campaign instrument unless C minus A shows a same-sign
  shift on all three seeds larger than 0.10 in survival_fraction, or larger
  than 25 percent relative in deposits by 4000 or 8000, or larger than 0.10
  absolute in decision_efficiency. B minus A attributes any such shift to the
  mechanics block; if B fails and C passes the block is switched off in the
  amendment.
- Replay: report latency p50/p95 per call, ticks advanced per call,
  latency_replay_total_ticks, and cost for A vs C. A p50 shift under 15
  percent is noted and carried into the amendment as a disclosed instrument
  difference; a larger shift is flagged to the owner before the amendment is
  committed.
- Instrument metrics per episode: tokens (prompt, cached, write, completion),
  cached fraction, cost at list, resets, output_cap_retries,
  observation_sections_dropped.
- Failure handling: an infra-excluded episode is retried once by the runner;
  a second failure leaves that seed unpaired and the readout says so.

Conditional clause. The following items of Part A are unconditional and
take effect with this amendment regardless of the probe verdicts: the
pricing basis (bedrock_list, cache-aware, per model, with
cost_usd_legacy_flat retained), summary schema 6, cache telemetry in every
trace and row, and one bearer token and HTTP client per episode. Only the
conversation mode, the cache mode, and the mechanics block are conditional,
resolved by the verdicts for arms B and C (each PASS or FLAG under the rules
above; INSUFFICIENT_PAIRS counts as unresolved and requires the missing seed
to be rerun before this clause can resolve):

| C | B | Campaign instrument | Basis |
|---|---|---|---|
| PASS | PASS | stateless / explicit, mechanics block on | arm C, probed |
| PASS | FLAG | stateless / explicit, mechanics block off | unprobed combination: requires a two-seed re-probe (seeds 104 and 105, terra_L1 paused, against arm A) that PASSes before in-force |
| FLAG | PASS | chained / off, mechanics block on | arm B, probed |
| FLAG | FLAG | chained / off, mechanics block off | arm A, the pilot instrument |

Under the two chained rows the chained column of the Part C budget applies
with the re-scoping stated there. In every row a replay-arm latency p50 shift
above 15 percent between A and C is an owner decision before this amendment
is marked in force.

### Part B: design

B1. Single confirmatory contrast. terra_L1 paused minus replay_f1
survival_fraction, exact paired sign-flip test at alpha 0.05, n = 12 paired
seeds 1 to 12. Seed 0 is smoke and selection only (phase1_design.md Section
2.2). There is no Holm family. Justification: on the observed terra_L1 pool
(mean +0.1633, sd 0.0702, d_z 2.33, one structural zero in ten) the exact
plug-in power at alpha 0.05 is 0.998 at n = 10 and 1.000 at n = 12
(docs/experiments/cost_reduction_options.md Section 4, S0 table and S1).
Under a single primary the sign-flip floor needs only 6 informative pairs,
so the tie-attainability channel is already small: at the observed 1-in-10
tie rate the probability that ties alone make the test unattainable is 0.16
percent at n = 10 (5 or more ties of 10) and about 0.005 percent at n = 12
(7 or more of 12); the 0.4 percent figure in the S0 table is the Holm-of-4
channel and does not apply here. n = 12 rather than 10 is chosen for power
margin: the observed pool contains no negative paired difference, so the
plug-in power is optimistic for a future that contains a sign reversal
(with one reversal the exact p at n = 12 is still 0.0063 when the other
eleven agree), and the two extra seeds also buy the luna TOST precision in
B3 at negligible cost. Option A's n = 5 (floor 0.0625) is withdrawn.

B2. terra_L0 as a manipulation check. n = 6 paired seeds 1 to 6, descriptive
only: both arms are expected to saturate at S = 1.0 uncapped (pilot,
doe_and_costs.md Section 4.2), so the cell documents the collapse of the
retracted +0.302 (claim 6) and reports point estimates and bounds. No test.

B3. Luna equivalence. luna_L1 and luna_L0 paused minus replay, n = 12 paired
seeds 1 to 12 each, preregistered two one-sided tests (TOST) at alpha 0.05
with equivalence margin delta = 0.10 on survival_fraction; delta = 0.163 (the
terra effect size) reported secondarily. Basis: the corrected campaign's
luna_L1 paired sd of 0.0633 (cost_reduction_options.md Section 4, S4); at
that sd the 90 percent CI half-width at n = 12 is about 0.033 and TOST power
at delta 0.10 under a true difference of zero exceeds 0.999 (normal
approximation, derived from the S4 table basis). luna_L0 also reports the
partial-identification bounds for any censored pair (analyze_level_matrix.py
paired_diff_bounds, #278). The unrecoverable-infra rule of phase1_design.md
A11 governs cell validity; attempt counts are reported as a survivorship
diagnostic.

B4. Futility look. After seeds 1 to 6 of terra_L1 are settled in both arms,
compute the mean paired difference; if it is below 0.05 the terra_L1 cell
stops and the amendment's confirmatory claim is reported as not supported at
n = 6 (the plug-in false-futility risk when the terra-like effect is real is
below 0.1 percent; cost_reduction_options.md Section 4, S3). The rule is
alpha-free (it can only stop, never declare). The same look is the mandatory
data-quality checkpoint: attempt-infra fraction under 20 percent, tie count,
censoring count, per-condition cost re-projection against the cap, and
cache telemetry sanity (cached fraction and cache writes inside the band in
Part C, G3). Any failed check pauses the campaign for owner review. A
futility stop of terra_L1 also stops B5 and B6, which depend on the terra_L1
paused episodes and on the confirmatory claim they qualify.

B5. Causal re-anchor (S6). An injected-latency arm on terra_L1, k = 8 seeds
1 to 8, seed-paired with the campaign's own paused terra_L1 episodes as the
shared control (no new paused episodes). Synthetic latency is drawn per call
from the empirical distribution of the campaign's own measured terra
inference_wall_ms values in the replay arm's trace rows of seeds 1 to 8
(the treatment as actually measured; the paused arm's latencies come from a
different tool set and observation mix and would under-dose the injection),
and advances the sim through the same latency-replay path as the replay
arm. The injected arm therefore runs after seeds 1 to 8 of both main arms
have settled, outside the seed-major order of the main run. Tested
fixed-sequence after B1 at alpha 0.05 (no multiplicity penalty; if B1 is
not significant the S6 test is reported descriptively). This replaces the
paper's printed C3 latency-injection test, which was never regenerated on
the corrected instrument (doe_and_costs.md claim 5). Implementation status
(2026-09-02): built. The runner enumerates the arm with
--llm-injected-latency-file, llm_agent.py substitutes a per-call draw for
the measured window (7 tools, the replay arm's tool schema), and
tools/experiments/build_injected_latency.py builds the draw pool from the
replay arm's traces; the analyzer reports the contrast fixed-sequence after
the primary (analyze_level_matrix.py --prereg amendment1).

B6. Reset-interval ablation (T4). terra_L1 paused at reset interval 2, 4, and
8, seeds 1 to 3, registered as a descriptive secondary (9 episodes; the
reset-8 seeds 1 to 3 episodes may be shared with B1's paused arm when the
instrument is identical). Readouts: survival_fraction, deposits by T,
decision_efficiency, tokens and cost per episode. No test. The campaign
instrument is otherwise frozen at reset 8 (phase1_design.md A10).

B7. Unchanged text. Estimands, the censoring handling, the analysis
handling, stratum separation (this 2 Hz stratum is never pooled with the 3
Hz stratum), and truncation billing remain as written in the sections above.
Seed-major order and --llm-workers 1 remain mandatory so any cap stop leaves
a valid paired design at reduced n.

### Part C: budget and gates

Resolution (2026-09-02). Part A is in force (instrument_equivalence.md: B
PASS, C PASS, replay latency rule PASS), so the chained column of the tables
below and the chained re-scoping order are retired. The stateless column is
the budget of record: 117 episodes, USD 720.0, about USD 780 of headroom
under the USD 1500 cap. The tables are kept as written for the record.
Preflight cost floors (2026-09-02): the coded preflight and the runner's
reservation floor use the probe-observed per-episode figures where they
exceed this table: terra_L1 paused 4.85 (the table's 4.88 is the
pre-probe proxy) and terra_L1 replay and injected 23.60 USD
(rebuttal/runs/instrument_equivalence_v1). Replay and injected episodes are
also limited per call (0.00716 USD per terra call, 0.00072 per luna call,
times the call count times the 1.5 factor), because their call counts scale
inversely with provider latency. The program total is
unchanged in this table; the observed figures raise the B1 and B5 lines by
about 60 USD, inside the headroom.

Per-episode costs. Pilot flat figures (rebuttal/runs/
corrected_phase12_reset8_2hz_pilot_v1/summary.jsonl; proxies for the two
unrun cells as in doe_and_costs.md Section 4.1) scaled by the multipliers
relative to the flat model, smoke-measured and reconciled against Cost
Explorer for the pilot day (cost_floor_readout.md Sections 3 and 5: chained
at true billing terra 0.321, luna 0.032 [the luna chained figure is a proxy
from terra's token structure at luna prices, backed by the invoice ratio
0.031]; stateless terra 0.141, luna 0.013). Luna replay cells carry the measured retry overhead (W5: luna_L0
replay 16.8 percent, luna_L1 replay 7.8 percent; luna paused 0.1 and 1.9
percent; terra zero).

| Cell | Arm | Pilot flat USD | Chained true billing USD | Stateless USD |
|---|---|---:|---:|---:|
| terra_L0 | paused | 37.01 | 11.88 | 5.22 |
| terra_L0 | replay | 152.19 | 48.85 | 21.46 |
| terra_L1 | paused | 34.61 | 11.11 | 4.88 |
| terra_L1 | replay | 116.24 (proxy) | 37.31 | 16.39 |
| luna_L0 | paused | 8.33 | 0.27 | 0.11 |
| luna_L0 | replay | 81.63 | 3.05 (with 16.8 percent retry) | 1.24 |
| luna_L1 | paused | 6.31 (proxy) | 0.21 | 0.08 |
| luna_L1 | replay | 69.63 (proxy) | 2.40 (with 7.8 percent retry) | 0.98 |

Paired cost per seed: terra_L1 48.42 chained / 21.27 stateless; terra_L0
60.73 / 26.68; luna_L0 3.32 / 1.35; luna_L1 2.61 / 1.06. Seed-0 preflight
of all eight cells: 115.08 / 50.36.

| Item | Episodes | Chained true billing USD | Stateless USD |
|---|---|---:|---:|
| B1 terra_L1 primary, n = 12 | 24 | 581.0 | 255.2 |
| B2 terra_L0 manipulation check, n = 6 | 12 | 364.4 | 160.1 |
| B3 luna_L1 equivalence, n = 12 | 24 | 31.3 | 12.7 |
| B3 luna_L0 equivalence, n = 12 | 24 | 39.8 | 16.2 |
| B5 injected-latency arm, k = 8 (priced as replay episodes; the paused-like bracket is about a third of this) | 8 | 298.5 | 131.1 |
| B6 reset ablation, 9 episodes at the reset-8 paused price (6 if shared with B1) | 9 | 100.0 | 43.9 |
| Seed-0 preflight, 8 cells | 8 | 115.1 | 50.4 |
| One preflight restart margin | 8 | 115.1 | 50.4 |
| Total | 117 | 1645.2 | 720.0 |

Envelope: the fresh USD 1500 envelope (docs/experiments/spend_ledger.md, New
envelope section) is the hard cap (--max-spend-usd 1500 on the single shared
in-repo ledger). Under the stateless column the full program fits with about
USD 780 of headroom. Under the chained column (the conditional clause of Part
A) the program exceeds the cap and is re-scoped in this order until it fits:
drop the restart margin (to 1530.1), reduce B2 to n = 4 (to 1408.6). Runner
settings: --llm-workers 1, seed-major order, --pricing bedrock_list,
per-condition reservation with --projection-abort-factor 1.5, per-condition
cost estimates set from the table above.

Go / no-go gates, superseding the list in the section above:

G0. Projected cost under the applicable column fits the cap with the hard
--max-spend-usd set. Verified from the committed ledger and this table.

G1. Blocking code merged with tests green: the #276, #278, and wall-cap
fixes; the cost batch commits b91c021 through 1cd0374 (cached-token billing,
per-model pricing, stateless mode, fake provider, per-condition reservation,
reconcile_spend.py); the schema-6 summary columns; the equivalence
verdicts recorded in docs/experiments/instrument_equivalence.md with the
Part A conditional clause resolved; and the pre-campaign hardening
(commits c948bd9 through 91f66b6, 2026-09-02): the injected-latency cell and
per-call draws (B5), the per-record metrics flush in the sim, the prereg
pinned in code with a launch-time check (tools/experiments/prereg.py), the
coded preflight predicates (tools/experiments/preflight_check.py), the
analyzer's single-primary, TOST, futility, and injected-contrast paths with
a synthetic-truth dry-run suite, and runner defaults set to the Part A
instrument. Status: merged, tests green.

G2. A fresh red-team round PASSES on the amended surface (instrument, cost
identity and pricing table, comparison pipeline, censoring analysis, spend
gate, wall cap, billing). No provider run starts without an unqualified
PASS.
Status: a red-team round on the hardening surface (prereg block versus
code, injected-arm semantics, analyzer statistics, preflight predicates,
sim flush) ran on 2026-09-02; its three blockers and twelve should-fix
findings are closed in 91f66b6. A final PASS on the frozen surface is still
required immediately before the seed-0 preflight.

G3. Preflight soundness proof on seed 0 across the eight cells, all of the
following on real traces:
  - every preflight episode terminates cleanly (a natural win or loss, or a
    disclosed cap hit) inside the 14400 s wall cap;
  - billing is complete: latency_replay_total_ticks reconciles with the
    summed provider-latency windows in the trace; output_cap_retries is
    recorded and truncation retries bill their window (#276);
  - deposits by T from the per-tick metrics file equal the count of
    successful deposit rows in the trace at every T;
  - cache telemetry is inside the smoke-observed band for the stateless
    instrument: cached fraction between 0.78 and 0.90 of prompt tokens and
    cache writes between 800 and 2000 tokens per call, the band coded in
    tools/experiments/prereg.py (the probe observed 0.86 and about 1.5k on
    full episodes; cost_floor_readout.md Section
    3); a preflight outside the band is investigated before the main run;
  - the paused and replay arms are estimable and produce a well-formed
    contrast under the committed analysis;
  - realized per-episode costs re-project the program to fit the cap; if
    not, the design is re-scoped per Part C before proceeding.

Status (2026-09-03): PASS. rebuttal/runs/preflight_amendment1_v1: eight cells, seed 0, one attempt each, no infra failures, 79.70 USD, cap not hit. All predicates PASS (plan complete, terminal outcomes, infra fraction, cost within projection on the per-call basis, hash freeze, replay clock reconciliation, deposits match, cache band 0.86 on every episode). Outcomes: terra L0 win/win, terra L1 0.646 paused vs 0.521 replay, luna L0 0.308/0.417, luna L1 0.292/0.250. Replay episodes cost about twice the Part C table (terra L0 replay 43.97, terra L1 replay 23.44) because provider latency was low (p50 1.0 to 1.2 s), which raises the call count; the per-call cost matched the probe.

Partial or aborted preflight is disclosed in the run record with its cause.

In force as of 2026-09-02. Part A's conditional clause resolved to its first
row (C PASS, B PASS) in docs/experiments/instrument_equivalence.md Section
3.5; the replay latency disclosure (-12.3 percent p50, one seed) is recorded
in its Section 3.6 and accepted. The stateless budget column of Part C
applies. Option A is superseded. Campaign episodes may run once gates G0 to
G3 hold.

## Amendment 2 (2026-09-03), part 1: reasoning-effort curve and the luna block

Status: in force 2026-09-03 for the items below; the remaining Amendment 2
items named in docs/experiments/campaign_plan_of_record.md Section 6
(throughput secondary, latency-rate curve at 4 and 8 Hz, task-axis
endpoints) are drafted there and are added to this document before their
blocks run.

Effort curve (descriptive; no test). Reasoning effort in {none, low, medium,
high} on the paused arm only, terra L1 and luna L1, seeds 1 to 10 (low is
the campaign instrument and is shared with the primary and luna blocks).
Endpoints: survival fraction and deposits by tick 4000 per level, with
per-call latency, reasoning tokens, and cost per level from the traces.
Rationale: effort reaches the replay arm only through per-call latency
(sizing probe rebuttal/runs/effort_probe_v1: p50 0.7 s at none to 1.3 s at
high, reasoning tokens 0 to 87 per call, per-call cost within 30 percent
across levels), which the latency-rate curve maps to survival; one replay
composition check (terra L1, 2 Hz, medium effort, seeds 1 to 6) tests that
the paused effort effect and the dose effect compose. The runner flag is
--llm-reasoning-effort; levels other than low are registered here and are
not prereg divergences (tools/experiments/prereg.py design.effort_levels).
The effort setting is recorded in every manifest and summary row.

Execution note. The luna equivalence block (B3, seeds 1 to 12, both levels,
both arms) and the luna paused effort curve run as several concurrent
runner processes on one machine, each with one worker and its own seed
range or effort level. The paused arm does not use latency as treatment, so
concurrency cannot affect paused outcomes; the luna replay arm's latency is
measured per call as in every replay run and its cost cannot approach the
cap. Seed-major pairing holds within each process; the analyzer combines the
run directories.

## Amendment 2 (2026-09-03), part 2: token-budget compaction instrument

Status: measured 2026-09-03; the instrument is pinned in the code and the
runner defaults (tools/experiments/prereg.py instrument: compaction_mode
tokens, context_budget_tokens 120000, reset_interval none), its bands are
calibrated from the measurement (bands_calibrated true), and the choice of
this instrument for the paid campaign is an owner decision recorded in
docs/experiments/campaign_plan_of_record.md Section 9, because it changes
the cost basis of every block. No paid campaign block runs before that
decision. Evidence: rebuttal/runs/compaction_probe_120k_v1; readout
docs/experiments/compaction_readout.md.

What changes in the instrument (Part A of Amendment 1 otherwise unchanged).
The 8-turn checkpoint reset is replaced by a compaction triggered when the
last request's input reached 120000 tokens (every request stays under the
272000-token pricing tier by construction: budget plus one turn plus a
fixed slack of 8000). At compaction the model writes a summary of play for
itself (one extra call, same tools, tool_choice, and reasoning as a turn so
it reads the cached prefix, store false, 800 output tokens at most), and
the history is replaced by one user message: the summary, a deterministic
state snapshot from the simulator, the action-history tail, and the last
tool result. The system prompt gains one paragraph describing compaction
(system_prompt_sha256 changes for every arm equally). The summary call's
tokens are logged on a compaction row (agent_id -1, not a step) and its
wall time is billed to the replay clock (deployed semantics; the clock
reconciliation counts it). A failed summary is used as fallback text and
counted; the preflight predicate compaction_summaries_ok fails a run with
any failed summary.

Measured on the four L1 cells at seed 0 (one worker, prereg gate green):

| Cell | Outcome | Calls | Compactions | Cached frac | USD | USD per call |
|---|---|---|---|---|---|---|
| terra L1 paused | win, 1.000 | 648 | 8 | 0.978 | 12.23 | 0.01887 |
| terra L1 replay 2 Hz | win, 1.000 | 6167 | 53 | 0.984 | 107.29 | 0.01740 |
| luna L1 paused | win, 1.000 | 701 | 8 | 0.977 | 1.30 | 0.00186 |
| luna L1 replay 2 Hz | win, 1.000 | 5887 | 71 | 0.978 | 11.08 | 0.00188 |

Against the reset-8 preflight on the same cells and seed: per-call cost
2.5 to 2.8x on both models (a 63k-token average prompt read from cache),
per-episode cost 4x and up because every cell that lost under reset-8 won
under compaction and so ran to tick 18000. No summary failed; no request
crossed the pricing tier.

Re-based constants (tools/experiments/prereg.py, in force for any run on
this instrument):

- per_call_cost_usd: terra 0.01887, luna 0.00188 (measured maxima;
  the preflight limit is 1.25x).
- cached_fraction_band: 0.948 to 1.0 (measured minimum 0.977 minus 0.03).
- cache_writes_per_call_band: 800 to 1852 (measured maximum 1482 plus 25
  percent; replay episodes write less per call than paused).
- episode_cost_estimate_usd (reservations): terra L1 paused 13.5, terra L1
  replay 118, terra L1 injected 118, luna L1 paused 1.5, luna L1 replay
  12.2; L0 cells are scaled from the reset-8 preflight by
  the measured per-call ratio (terra L0 paused 15, terra L0 replay 200,
  luna L0 paused 1.5, luna L0 replay 12.2, the luna L1 figure, because the
  reset-8 luna L0 episodes were short losses) until measured.

Windows ablation (registered in Amendment 1 as the reset ablation, now the
memory ablation): terra L1 paused, seeds 1 to 3, at the 8-turn reset and at
token budgets 32000, 64000, and 120000 (the 120000 point is shared with the
primary block if this instrument is chosen). Descriptive: survival and
deposits by 4000 per window, plus per-call cost per window, which is also
the sizing data for a smaller budget if the owner chooses one.

Behavioral note recorded before any campaign data: with all four L1 cells
at seed 0 surviving fully, the paused-versus-replay primary contrast may sit
at a ceiling on L1 under this instrument. The registered ways off a ceiling
are the rate curve (4 and 8 Hz) and the L0 level; the futility look after
seeds 1 to 6 (Amendment 1 Part B) applies unchanged and a ceiling would
trigger it. No new level is registered here.

Two harness defects found by the first launches and fixed before the
measurement counted are recorded in rebuttal/runs/compaction_probe_120k_v0_aborted/README.md
and docs/experiments/compaction_readout.md Section 1; neither affects the
reset-8 evidence (equivalence probe, preflight, partial luna block), which
stays the prior-instrument record.

## Amendment 3 (draft, 2026-09-04): difficulty recalibration to an economy-gradient level

Status: DRAFT, NOT IN FORCE. This section states what will be registered
once the economy gradient calibration
(docs/experiments/economy_gradient_calibration.md) has picked a level and
the instrument soundness audit
(docs/experiments/instrument_soundness_2026_09.md) has a recorded verdict.
Every value marked pending is filled in from those documents' committed
tables, the owner marks the amendment in force with a date, and only then
does any campaign block run on the new level. Until then Amendments 1 and
2 stand as written for level0_1x and level1_1x, and the econ configs are
not in tools/experiments/prereg.py: a calibration probe on them runs under
a recorded prereg divergence (--allow-prereg-divergence) on probe seeds 0,
201, and 202 only, and no probe episode enters any estimand.

Rationale, recorded now. Under the compaction instrument every L1 cell at
seed 0 wins on both models and both arms (Amendment 2 part 2, behavioral
note), and the aborted first launch at commit 437d8ac5, before #285, had
already won terra L1 paused with 107 deposits against 44 under reset-8, so
the loss-to-win flip is the memory window and not the prompt change. The
owner accepts the compaction instrument as fixed and does not re-test that
confound. The LLMs at about 1 s latency realize dispatch gaps of 22 to 41
ticks, inside the band the greedy heuristic holds on L1 (holdable to 41.7,
falling between 56.4 and 73.5), so L1 is no longer a discriminating level
for a controller with memory. The registered ways off a ceiling (the rate
curve and L0) do not move the paused arm; a harder economy does. Owner
decisions of 2026-09-04 are recorded verbatim in
docs/experiments/campaign_plan_of_record.md.

What this amendment registers when it is put in force:

1. The level. One econ config, chosen by the calibration's acceptance
   criteria C1 to C4 and the probe stages S1 to S5: stem pending (one of
   econ_m120_1x, econ_m128_1x, econ_m133_1x, econ_m140_1x,
   econ_m120_b50_1x, econ_m133_b50_1x), label pending, runner family
   econ. Its drains: level0_1x thermal 0.00375, power 0.00615, biofilter
   0.001725 each multiplied by m (pending), buffer_max pending (100 or
   50), initial buffers 20, 25, 20 unchanged, thaw, fauna, corruption,
   and disasters disabled, horizon 18000. Its certificates: analyzer
   verdict and do-nothing loss tick (pending), the exhaustive schedule
   file and its verified minimum (pending), dp_replay K=1 wins of 30
   (pending), the reference heuristic's holdable threshold and fall
   bracket at 30 seeds (pending), the dp_replay-under-K roofline
   (pending). The task block of prereg.py gains the config, its drains,
   and its buffers; the runner's family table gains econ.
2. The rate set. Paused and replay at 2 Hz remain the primary pair. The
   rate curve on the new level is registered at the rates the probes
   measured (8 Hz and 16 Hz from stage S3) with the trend test fixed in
   Amendment 2; whether the plan of record's 4 Hz point is kept is an
   owner decision recorded here (pending). The paused arm keeps its 9
   tools and the replay arm its 7.
3. Cost estimates for the new cells. Design.episode_cost_estimate_usd gains
   the per-episode reservations measured by the probes (terra paused,
   terra replay at 2, 8, and 16 Hz, luna paused, luna replay 2 Hz, and
   terra paused at high effort), all pending; the per-call figures and
   cache bands stay at the compaction values unless a probe episode falls
   outside them, in which case the readout says so and the band is
   re-derived before in-force.
4. The primary contrast moves to the new level: terra on the chosen level,
   paused minus replay 2 Hz survival fraction, exact paired sign-flip test
   at alpha 0.05, n = 12 paired seeds 1 to 12, single test, seed-major
   order, one worker. The futility look and data-quality checkpoint after
   seeds 1 to 6 (Amendment 1 B4) apply unchanged. The injected-latency
   re-anchor (B5) moves with the primary and draws its pool from the new
   level's replay traces.
5. L1 is retained as a secondary stratum. The L1 cells already measured
   under the compaction instrument, and any L1 cells still run, are
   reported descriptively as the ceiling case of the instrument (both
   models, both arms) with point estimates and bounds; no confirmatory
   test is registered on L1. Which L1 cells keep n = 12 and which are cut
   is an owner decision recorded here (pending). L0 keeps its role as the
   manipulation check.
6. The model classes, including the local primary. The paper's primary
   model is one of the local Qwens (qwen3.8-27b dense or qwen3.6-35b-a3b
   MoE), served by LM Studio at zero provider cost; the choice, the served
   model id, the loaded context length, and the parity probe result are
   recorded here at in-force time (pending). gpt-5.6-terra and
   gpt-5.6-luna remain commercial comparison classes on Bedrock. This
   supersedes the plan of record's "Phase A produces no paper numbers":
   local-model runs on the registered design are paper evidence. The
   allocation of the confirmatory contrast between the local primary (n
   = 12 at zero cost) and terra (n = 12 or as the envelope allows) is an
   owner decision recorded here (pending). In the local model's replay
   arm the dose is the local GPU's measured latency; every local run
   record states this, the local latency distribution is reported next to
   the commercial one, and local and commercial replay cells are never
   pooled.
7. The secondary endpoint decision. Amendment 2 drafted deposits by tick
   4000 as the fixed-sequence secondary. The compaction measurement found
   deposits by 4000 identical between the terra paused and replay arms at
   seed 0 under both instruments (14 and 14; 40 and 40), with the arm
   difference appearing by 8000 and at the end. The decision recorded
   here (pending) is one of: keep T = 4000; move to T = 8000 with
   partial-identification bounds for episodes that end before 8000;
   register the final count with censoring bounds. It is made from the
   probe's deposit trajectories on the chosen level, before in-force,
   and the analyzer's fixed-sequence test uses the registered T.
8. Seeds and instrument. Campaign seeds 1 to 12 are untouched by the
   probes; probe seeds 0, 201, 202 never enter an estimand. The
   compaction instrument at 120000 tokens is fixed as measured; the
   windows ablation (Amendment 2) is re-based to the new level or dropped
   (pending).
9. Envelope. 1117.42 USD remained before the probes; up to 400 is
   authorized for them (docs/experiments/spend_ledger.md, authorization of
   2026-09-04). The commercial blocks on the new level are sized here
   from the probe costs against what remains after settlement (at least
   717.42 if the probes spend the full cap), with the block order and the
   binding rule of the plan of record.

| Registered value | Amendment 3 entry |
|---|---|
| Level stem, label, m, buffer_max | pending |
| Drain vector (thermal, power, biofilter) | pending |
| Analyzer verdict, do-nothing loss tick | pending |
| Exhaustive schedule, verified minimum | pending |
| dp_replay K=1 wins / 30 | pending |
| Reference controller (soundness check G) and its holdable threshold, fall bracket | pending |
| dp_replay-under-K median S at realized gap >= 40 | pending |
| Rate set | pending (paused, 2 Hz, 8 Hz, 16 Hz; 4 Hz pending) |
| Per-episode cost estimates, new cells | pending |
| Primary contrast | terra, chosen level, paused minus replay 2 Hz, n = 12, sign-flip, alpha 0.05 (level pending) |
| L1 secondary stratum cells and n | pending |
| Local primary model, served id, context length, parity result | pending |
| Allocation of the confirmatory contrast between local primary and terra | pending |
| Secondary endpoint T | pending |
| Windows ablation on the new level | pending |
| Probe spend settled, remaining envelope | pending |
| In force as of | not in force |

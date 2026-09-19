# Cost Reduction Options for the Confirmatory Program

Status: option catalogue and evidence record, prepared 2026-09-02.
Branch of record: experimental-bugs.

Superseded in part (2026-09-02): the premises that no caching exists in the
stack and that both models bill at 2.5/10.0 USD per Mtok were wrong; see
cost_floor_readout.md (per-model list prices, cache-aware billing, Cost
Explorer reconciliation) and instrument_equivalence.md. T1 and T2 are done.
The cost figures below are the old flat model and are 3 to 7 times too high
for terra and about 30 times too high for luna; the current per-cell costs
are in doe_inventory.md. The option analysis and the W1-W5 statistical
material remain valid.

This document characterizes a range of composable options for reaching a
submittable paper without the projected cost of the current design. It decides
nothing. Scope and funding decisions remain with the owner; every option is
presented with its evidence basis, quantified cost impact, scientific risk,
and the free or cheap validation that would prove it sound before any paid run.
The final-run planning ceiling used throughout is USD 10000; the current fresh
envelope is USD 1500 (docs/experiments/spend_ledger.md).

Tagging convention for every figure: [M] measured from committed data,
[D] derived arithmetic from measured figures, [P] proxy or assumption that
requires the listed recomputation or probe before it is load-bearing.

Evidence sources: the reset-8 / 2 Hz pilot
(rebuttal/runs/corrected_phase12_reset8_2hz_pilot_v1), the corrected campaign
(rebuttal/runs/corrected_phase12_1x_v1, 107 attempts, 80 measurements), the
rescue-era frontier runs (rebuttal/runs/frontier_band_v1 and
frontier_band_paused_v1, the only tick-resolved arm-vs-arm traces in the
repo), docs/experiments/doe_and_costs.md, docs/experiments/spend_ledger.md,
docs/experiments/timing_correction.md, and the full issue history. Five
supporting analyses (W1-W5 below) were computed read-only over those
artifacts for this document; each is reproducible from committed data, and
cross-checks against committed totals passed exactly (the campaign's 107
attempt costs sum to 1099.02; kept rows to 1065.07; excluded to 33.95; the
frontier-band trace tokens reproduce the manifest's 183.144753 to four
decimals).

- W1: deposits-by-tick-T paired arm separation and death-time mass, from the
  frontier-band traces and both corrected-instrument summary files.
- W2: exact sign-flip power and equivalence tables by plug-in resampling from
  the observed per-seed differences, validated against the analyzer's own
  sign_flip_p_value on the real data (exact match, 0.00390625).
- W3: token decomposition of the per-call bill by string audit of the as-run
  prompts plus regression over 5871 billed calls.
- W4: covariate (CUPED) feasibility from the scripted stratum.
- W5: corrected cost scenarios, per-arm splits, and stack arithmetic.

## 1. Why the projections keep exploding

The projected cost of the confirmatory family went from roughly USD 1 per
episode (phase 1 fast family, 3000 ticks, reset-2) to a USD 62.75 pilot
average (median 37.01) per episode, and the full-family projection reached
USD 6845. That growth decomposes into identified factors, most of them
correctness fixes that were individually right and collectively never priced
before launch:

1. Family change 3000 to 18000 ticks (after #232/#233 invalidated the
   compressed families): terra_L0_paused went from 8.03 to 17.95 USD/episode
   [M], sub-linear because the paused arm's call count is economy-bound.
2. Reset interval 2 to 8 (#272): 2.06x cost on the same cell reaching the
   same tick (17.95 to 37.01 USD; prompt tokens 6.83M to 14.60M, 2.14x) [M].
3. Uncapping steps (#270): replay episodes run to natural death instead of
   the 1600-step cap; the pilot's terra_L0_replay made an estimated ~4900
   calls against the campaign's capped ~1600-step ceiling [D].
4. Replay rate 3 Hz to 2 Hz (#275): at fixed death tick, replay calls scale
   inversely with the rate (each second of latency advances fewer ticks, so
   more calls are needed to traverse the same tick span). The rescue band at
   16-40 Hz cost 0.76-5.40 USD/episode versus 81.63-152.19 at 2 Hz [M].
5. A retry-model error: doe_and_costs.md Section 4.1 applies attempt-count
   multipliers (2.3x/2.0x/1.2x) as cost multipliers. Those multipliers are
   exactly the episode-count ratios (attempts/kept) [M], but failed attempts
   die fast and cheap: the campaign's 27 excluded attempts cost USD 33.95
   total against USD 1065.07 kept (3.19 percent of kept; mean excluded
   attempt USD 1.26, median 0.01) [M, W5]. Rebuilding the scenarios with
   per-cell measured cost overhead moves the full 4-contrast family from
   the committed 6845.54 to 5251.91 and the all-4 n=3 scenario from 2053.66
   to 1575.57 [D, W5] (the rebuild reproduces the committed old totals to
   within 0.6 USD of proxy rounding). This document deliberately corrects
   doe_and_costs.md
   on this point; terra-only scenarios are unchanged (terra's measured
   overhead is exactly zero across 40 episodes).

On top of the per-episode growth sits the redo tax. Of approximately USD 2987
documented all-time spend, about USD 2365 bought data later invalidated or
superseded as primary evidence (wave 2 fast-family campaigns 1251.34; the
corrected campaign 1113.58, i.e. the 1099.02 of attempts plus 14.56 of
setup and smoke, of which the headline contrast was retracted
post-spend and only terra_L1 +0.163 survives). The still-usable primary paid
result is essentially one contrast, and it sits on the abandoned 3 Hz clock.

The controlling observation from the issue history (about 25 distinct
invalidation events across four waves): nearly every defect caught after
money was spent was findable offline for zero dollars. #270 was one division
(horizon / (rate x latency) versus the step cap), stated as prose in two
places and coded nowhere. #232 was TOML arithmetic. #241 was a diff of two
JSON files. #249 was later reproduced in a pure unit test with no sim and no
provider. #234 was a string assertion on the paused arm's prompt. The redos
were not intrinsically expensive to catch; the checks did not exist as code.
Section 5 turns that pattern into a layered validation architecture.

## 2. The measured cost identity

Per-episode cost is dominated by input tokens: prompt tokens are 98.5-99.1
percent of cost on the reset-8 / 2 Hz pilot episodes, 97.8-98.7 percent on
the frontier band, and 94.3-96.6 percent on the reset-2 / 3 Hz campaign
[M]. Cost per LLM call is
constant at approximately USD 0.030-0.031 for both models at reset-8
(median 11565 / mean 12249 prompt tokens per call across 5871 billed
frontier-band calls, stationary across the episode) [M]. Therefore:

    episode cost = (LLM calls) x (tokens per call) x (price per token)

and the option space factors the same way: price per token (options T1, T2),
tokens per call (T3, T4), calls per family (T5, T6, T7, T9, and all of
Section 4). Options compose multiplicatively across factors.

Where the tokens actually go (W3, regression over every billed frontier-band
call, r2 0.997-0.9995 per condition):

- Within a reset window, billed tokens grow by a near-constant 2559-2572 per
  turn, and the growth is almost content-free: an observation-bearing turn
  adds only ~204 tokens of content on top of a ~2308-token constant that
  matches the instructions' size exactly. First-of-episode calls are
  bit-identical at 3109 tokens (instructions 2308 + tool schemas 762 + user
  message 39); post-checkpoint window starts are ~3475 (range 3305-3805).
  The inference [D,
  confirmable by the T1 probe]: the Mantle Responses chain re-bills the
  instructions once per chained turn.
- Bill shares on the 71.9M-token frontier-band batch: replayed instructions
  64.5 percent, current-call instructions 18.8 percent, tool schemas 6.2
  percent, actual conversation content (observations, outputs, checkpoints)
  10.4 percent [M]. About five of every six input dollars pay for copies of
  the static prompt.
- Applicability caveat: those traces are the as-run rescue instrument (prose
  observations capped at 1200 chars). The current instrument sends JSON
  observations up to 6000 chars (roughly 1600-2400 tokens of real content
  per turn), which raises the content share, but the per-turn instruction
  re-billing term is unchanged and remains the largest single component
  [D; the pilot's tick-resolved traces are S3-only, so the current-
  instrument decomposition needs either the archive or a probe].
- The repo's 2.5 chars/token convention overestimates prose and schema
  tokens by ~72 percent (calibrated: instructions 3.93 chars/token, schemas
  5.41) [M]; savings arithmetic below uses the calibrated rates.
- No prompt caching exists anywhere in the stack: no cache points, and the
  usage parser never reads cached_tokens, so even a provider-side discount
  could not enter the ledger [M]. The ledger itself is modeled spend (token
  counts x flat 2.5/10.0 USD per Mtok); it has never been reconciled against
  an actual AWS invoice [M].

Where the calls go:

- Replay arms bill 4.1-7.5x the paused arms per tick [M]. An estimated 89-93
  percent of replay-arm paid calls dispatch no productive action; they are
  observation polls while the clock advances (dispatches/calls 0.07-0.11 in
  replay versus 0.29-0.35 paused) [D from measured cost/call]. In replay
  mode the two clock tools (advance_ticks, wait_for) are stripped from the
  tool surface, so polling is the only way a replay agent experiences time
  [M, build_tools in tools/baselines/llm_agent.py].
- Horizon utilization: only terra_L0, the ceiling-null cell, ever reaches
  tick 18000. terra_L1 deaths: replay median 9568, paused median 12756,
  maximum 13633 at 3 Hz (15634 in the 2 Hz uncapped pilot). Every luna
  death is at or below tick 10090. Cost accrues linearly in ticks
  (per-episode mean on the band traces: 22.8 / 48.3 / 73.7 / 88.9 percent
  of cost by 25/50/75/90 percent of episode ticks) [M]. Consequence: simply
  truncating the horizon saves only about 4-11 percent, because episodes
  that die stop billing anyway; shrinking the task economy is the lever
  (option T6).
- Call-count invariance under compression: calls/episode is set by total
  drain serviced divided by per-deposit yield, and is independent of tick
  compression (compression scales drain up and horizon down by the same
  factor). This is why the old 6x/12x families never reduced LLM cost
  structurally, separately from their #232/#233 invalidation.
- Provider latency: terra p50 is stable at 1.4-1.5 s across days; luna p50
  varied 1.46-3.44 s across days [M]. In replay arms, day-scale latency
  variation moves both treatment intensity and cost.

## 3. Task and cost-structure options

Each option lists mechanism, quantified impact, scientific risk, validation
path, and composability. None is a recommendation.

### T1. Billing-truth probe and invoice reconciliation

The highest information-per-dollar item in this document, and it gates the
pricing of everything else.

- Mechanism: (a) a standalone probe script calls the Responses API directly
  and dumps the raw usage object, checking whether input_tokens_details /
  cached_tokens exists and what it reports for a chained
  (previous_response_id) versus stateless session with an identical prefix;
  this also directly tests W3's instruction-re-billing inference. (b)
  Reconcile the pilot day's modeled ledger (the five settled episodes,
  313.76 at full precision; the rounded per-episode figures 37.01, 152.19,
  34.61, 8.33, 81.63 sum to 313.77 [M]) against AWS Cost Explorer for those
  dates (needs owner console access, zero compute cost).
- Impact: none directly; potentially reprices everything. If Mantle already
  applies an OpenAI-style cached-input discount server-side, true historical
  spend may be a large factor below the ledger and every scenario in this
  document and in doe_and_costs.md is conservative by that factor. If
  billing is flat, W3's decomposition says exactly what T2 and T3 can buy.
- Risk: zero. Cost: approximately USD 1 plus console access.
- Composability: universal; gates the pricing of every other option.

### T2. Cache-aware call structure

- Mechanism: an alternate provider mode that drops previous_response_id and
  sends an explicit input array: [static prefix: instructions + tools] +
  [rolling window of prior turns] + [new observation]. Conversation history
  is append-only, so under prefix caching everything except the new
  observation is cache-eligible.
- Impact, three brackets computed from the measured per-call sequences
  against the measured 12137-12290 tokens/call: (i) restructuring alone,
  with no cache discount at all, sends static prefix + rolling window +
  new observation = ~4330-4380 tokens/call, ~36 percent of current input
  cost, because it stops the per-turn instruction re-billing [D on the W3
  re-billing inference]; (ii) transparent caching of the unchanged chain
  at a 10 percent cached rate would be ~3266-3280 effective tokens/call,
  ~27 percent [D]; (iii) the restructured call under prefix caching is
  ~630-650 effective tokens/call, ~5 percent [P: discount rate and cache
  mechanics unverified until T1]. Applied to the corrected family baseline
  of 5251.91 [D, W5]: roughly USD 1900 with no cache discount, down to a
  few hundred under full prefix caching.
- Risk: instrument change. Stateless resend does not restore server-retained
  reasoning items, so behavior can shift (mitigated by reasoning effort low,
  but must be measured). Second-order thesis interaction: cached prefixes
  can reduce prefill latency, which in replay arms lowers treatment
  intensity; the estimand (replay of measured latency) stays coherent
  because latency is measured per call, but the observed effect may shrink.
  Probes must log latency deltas.
- Validation: T1 probe (USD ~1); LM Studio full-loop rehearsal of the
  stateless path (USD 0); a 2-seed paired behavioral probe chained-versus-
  stateless on a cheap cell (USD ~15-75) [D].
- Composability: multiplicative with T4-T7. Reduces the cost value (not the
  scientific value) of T3 and T4, since cached copies are cheap.

### T3. Static-prompt and observation slimming

- Mechanism, independent cuts: (a) slim GAME SUMMARY (4741 chars as-run) and
  STRATEGY HINTS (2187 chars as-run) [M, W3 string audit of the real
  strings]; (b) slim tool schemas (4124-5382 chars depending on arm and
  code version: band/replay 4124-4472, current paused arm with its 9 tools
  5382; ~760-995 tokens/call calibrated) [M]; (c) move the mechanics block
  (byte-identical
  in every observation of an episode) into the system prompt; (d) lower the
  observation char budget below 6000 with the existing graded drop order.
- Impact [M counterfactuals on the band batch except as tagged]: because
  instructions are re-billed every chained turn, halving GAME SUMMARY plus
  STRATEGY HINTS alone removes 31.7-31.9 percent of the whole input bill at
  calibrated chars/token (upper bound ~50 percent at the repo's 2.5
  convention). Mechanics-block dedup is small on its own: ~5.6 percent [D,
  a current-JSON-instrument counterfactual pending the Section 7 item-2
  decomposition]. Combined plausible range for the
  option: 30-45 percent per call; corrected family from 5251.91 to roughly
  USD 2900-3700 [D]. Under T2 caching, these savings shrink to ~10 percent
  of face value (cached copies are already cheap); the two options overlap
  rather than stack.
- Risk: the prompt is the instrument; hints are capability support, and
  slimming can move performance either direction. Both arms share the
  prompt, so paired contrasts stay internally valid, but comparability with
  the pilot breaks; a slimmed prompt must be locked before the final run,
  never mixed mid-campaign. Smaller prompts also reduce prefill latency
  (same treatment-intensity note as T2).
- Validation: USD 0 token audit against traces (done, W3); USD 0 LM Studio
  rehearsal; about USD 10 paid probe on two short paused episodes comparing
  decision_efficiency.
- Composability: multiplicative with T4-T7; largely subsumed by T2 under
  caching.

### T4. Reset-interval ablation (2/4/8)

- Mechanism: --mantle-reset-interval already exists. Run terra_L1_paused
  (the load-bearing cell's cheap arm) at reset 2/4/8 x 3 seeds.
- Impact: reset-2 is 2.06-2.14x cheaper per episode [M]; reset-4 estimated
  about 1.5x [P, interpolation]. Ablation cost about USD 224 (3-point) or
  USD 154 (2-point) [D]. If behavior is invariant, the family at reset-4 is
  about USD 3500 and at reset-2 about USD 2500 [D].
- Risk: #272's objection (reset-2 collapses memory to a 2-call window and
  changes the estimand toward single-shot decision quality) is a recorded
  hypothesis that was never tested; phase1_design.md A10 states reset-8 is
  restored, not validated. If the ablation shows invariance, the objection
  is empirically discharged and the interval becomes a costed choice; if it
  shows divergence, reset-8 stands and the spend bought a publishable
  memory-cadence ablation either way. This is the cheapest way to de-risk
  the single largest deliberate cost multiplier in the instrument (gap G10,
  Section 5). W3 adds context: the reset checkpoint is itself the largest
  cost control already in place (it caps the per-turn growth at window
  length 8; without it the bill would grow ~2565 tokens per turn without
  bound).
- Validation: USD 0 LM Studio pass at 2/4/8 first; the paid probe is the
  ablation itself.
- Composability: multiplicative with T3/T5/T6/T7. Its cost leverage (not
  its scientific value) collapses under T2 caching.

### T5. Replay-arm call-burn reduction (task redefinition)

- Evidence: 89-93 percent of replay-arm paid calls dispatch nothing [D];
  replay arms are 4.1-7.5x paused per tick [M]; the arms currently differ in
  tool surface (paused sees 9 tools, replay 7) [M].
- Mechanism (primary variant): restore a capped wait tool to the replay arm
  so both arms expose the same tool surface. A voluntary wait advances the
  sim through identical dynamics without an LLM call; every actual decision
  call still pays its measured latency through the replay clock. The precise
  semantic choice, to be stated in any prereg: voluntary waiting bills no
  provider latency because no inference happens during it; inference latency
  remains fully charged.
- Deployed-semantics justification: deployed controllers schedule timers and
  interrupts rather than busy-polling; the thesis charges inference time to
  the world, and voluntary sleeping while no decision is pending is not
  inference. Equalizing the tool surface also removes a live confound inside
  the causal contrast: today the arms differ in tools, not only in the
  clock.
- Impact [D on P]: if realistic replay call counts land at 1.5-2x the paused
  arm rather than 4x, replay episodes drop from about 152 to about 55-75 USD
  on the costliest cell; family from 5251.91 to roughly 2400-2900.
- Risk: the highest of the task options. Part of the observed +0.163 may
  currently be polling tax rather than latency conversion; isolating the
  latency effect may shrink it. This is an instrument change: pilot
  comparability breaks and a fresh replay probe is required. #228 history
  (the paused arm silently serializing long actions) is the cautionary
  precedent for any change to time semantics; the guardrails below are
  mandatory, not optional.
- Validation: USD 0 scripted parity battery driving identical action
  sequences through poll-mode and wait-mode and diffing trajectories
  (verify_synchronous_parity.py and validate_tick_semantics.py are prior
  art); USD 0 LM Studio replay rehearsal; USD ~20-40 paid probe (1-2
  terra_L0_replay episodes against the USD 152.19 pilot benchmark).
- Variants considered and set aside: harness-imposed longer poll spacing
  (changes the decision-opportunity rate, collides with the #275 decision);
  a two-tier cheap-poll context (forks the conversation chain, a second
  instrument change with worse audit properties).

### T6. Shorter-economy task (9000 or 6000 ticks at constant drains)

- Mechanism: not temporal compression (that multiplies drains, saves nothing
  by the call-count identity, and reproduces the invalidated #232/#233
  transform class). Instead a new family: max_ticks H in {9000, 6000}, drain
  rates unchanged, initial buffers scaled by H/18000 so the passive-death
  guard ratio is preserved (currently 5065/18000 = 0.281 against the 0.30
  bound [M]; at H = 9000 passive death lands near tick 2530). Per-deposit
  economics, latency, and the per-decision bite of the adversary are
  unchanged; only the total economy shrinks. Note tools/levels/
  level_configs.py validate_base hard-asserts the canonical 18000; the new
  family needs a deliberate validator branch, which is a feature: it forces
  explicitness. DP schedules re-solve exhaustively in about 4 s of CPU [M].
- Impact [D]: calls scale with total drain serviced, so H = 9000 roughly
  halves calls and cost (family about 2600 USD), H = 6000 roughly thirds it
  (about 1750 USD). Savings concentrate exactly where cost does (the cells
  that currently run longest).
- Risk: a new estimand (a different task), the cleanest one available: the
  per-decision latency cost is identical and only episode length changes.
  The open question is contrast preservation: under proportional buffer
  rescale the passive component rescales exactly and the agent-driven
  component approximately [P; the paid pilot below tests it]. Reviewer
  optics at 6000 ticks (small task) are weaker than at 9000 standalone;
  6000 pairs naturally with T7.
- Validation: the entire free acceptance battery before any paid call
  (passive-death fraction, heuristic K=1 win, exhaustive DP verified
  minimum, zero-overrun DP replay; all scripted baselines regenerate for
  USD 0), plus LM Studio rehearsal. Paid effect-preservation pilot: terra_L1
  both arms x 3 seeds at H = 9000, about USD 226 (3 seed-pairs x 150.85 x
  0.5) [D on P].
- Composability: multiplicative with T2/T3/T4/T5; pairs with T7 into the
  deepest-redefinition stack.

### T7. Continuous throughput endpoint (deposits by tick T)

- Evidence (W1, computed for this document from the seed-matched
  frontier-band arms; the seed match was verified file by file): paired
  paused-minus-continuous deposit differences at T = 2000 are significant in
  every measured cell, with exact sign-flip p <= 0.0059 in all four cells
  present in both arms; a Holm-of-4 family on deposits-by-2000 would reject
  all four [M]. Effect sizes are model-dependent and this matters: luna
  d = 3.73-5.45 at T = 2000 (huge); terra d = 1.39-1.46 at T = 2000, and
  at larger T the two terra cells diverge (terra_32hz rises to 2.31 at
  T = 6000 and 2.07 at final, terra_24hz declines to 1.36 and 1.16) [M].
  For terra, the throughput effect is therefore NOT larger than the
  survival effect the corrected campaign measured (survival d_z = 2.33,
  W2) at any T in half the terra evidence; the honest power case for the
  endpoint rests on eliminating ties and censoring and on enabling shorter
  episodes, not on a bigger terra effect [M]. The fully-observed property
  is strong: across every kept episode in the corrected campaign and the
  pilot, the earliest termination of any kind is tick 4503, so
  deposits-by-T at T <= 4000 is fully observed everywhere, with no
  censoring machinery needed [M]. (At T = 6000, 0-70 percent of luna
  episodes are already dead depending on cell, 0/10, 2/10, 4/10, 7/10
  across the four luna cells, which does not censor the count but shifts
  what it measures toward pre-death throughput.)
- Mechanism: primary endpoint cumulative deposits by tick T (survival
  retained as a gatekept secondary so throughput cannot be gamed by dying
  rich); plumb the deposit metrics that already reach RESULT_JSON across
  the summary-row boundary where they are currently dropped (verified: no
  deposit/throughput/score field exists in either campaign's summary rows
  [M]); episodes end at T. Candidate T in [3000, 4000]: fully observed,
  past the separation floor, and containing several reset windows.
- Impact [D]: with cost linear in ticks, T = 4000 puts the family near
  USD 1200-1500 before any per-call savings; combined with T6 at 6000
  ticks this is the fundamentally cheaper task. Endpoint bonus: terra_L0
  stops being a ceiling null (both arms survive but their throughput can
  differ), converting the family's most expensive dead cell into an
  informative one.
- Risk: outcome-switching optics, because the separation evidence comes
  from observed (rescue-era, different-instrument, 16-40 Hz) data, and the
  2 Hz terra effect size at small T is unmeasured [P]. Mitigations: the
  evidence instrument is demoted and different from the confirmatory one;
  the endpoint and T must be preregistered before any 2 Hz spend; survival
  stays in the claim hierarchy so the family is a superset, not a swap. The
  estimand changes (deposits more, not survives longer); which claim the
  paper needs is a scope decision that belongs with the owner.
- Validation: the USD 0 part is done (W1); the open number is the 2 Hz
  terra effect at the chosen T, a USD ~30-60 paired terra_L1 probe.
- Composability: designed to pair with T6; multiplicative with T2/T3/T5.
  Tension with T9's drop-the-ceiling-cell variant: under a throughput
  endpoint terra_L0 is worth keeping; under survival it is dead weight.
  Choose one.

### T8. Paper feature-scope cuts (USD 0, removes forced future spend)

- Mechanism, all documentation and LaTeX edits: (a) fix the Disabled
  Mechanics accuracy gap: the section lists corruption, fauna, and
  disasters, but not the thaw front (zero_thaw() is applied to every level
  config while the Setting section describes the mechanic), nor
  build/repair/send_message (present in the sim and protocol, absent from
  the controller surface), extraction and scenario modes, team sizes above
  2, or the absence of a 1x route_interconnected config [M]; (b) resolve
  the superseded causal test: the printed C3 latency-injection arm was
  never regenerated on the corrected instrument. Two lines: cut C3 and let
  the corrected terra_L1 paused-versus-replay contrast carry the causal
  claim (zero incremental cost beyond the family), or regenerate an
  injected-latency arm on the 2 Hz clock (priced in S6). (c) striking
  mechanics from scope also strikes their implied validation campaigns from
  any future spend path; that is avoided cost, not saved cost.
- Risk: minimal; accuracy improves. The owner's constraint explicitly
  permits this direction (no growing back into features that cannot produce
  publishable data points).
- Validation: a consistency grep of mechanic mentions across paper/shared
  plus regenerated tables.

### T9. Arm-structure economies

All corrected-basis figures from W5.

- Drop or demote the ceiling null: under the survival endpoint, terra_L0 at
  n=10 costs 1891.94 [D] and buys a guaranteed null. Demoting it to a
  descriptive manipulation check at n=4-5 saves 946-1135 [D]. Mutually
  exclusive with T7's rescue of the cell.
- Per-cell n asymmetry: only terra_L1 can reach significance under the
  survival endpoint; the null cells carry the capability leg and need CI
  width, not attainability. Corrected pricing: terra_L1 n=10 plus n=5
  everywhere else = 3380.20; an A1-style design (terra_L1 n=10
  confirmatory, terra_L0 n=4 descriptive, luna paused n=6 each, no luna
  replay) = 2353.85 [D].
- Luna replay eligibility: both luna replay cells show 50 and 57 percent
  attempt-infra fractions [M], and the retries were cheap (measured cost
  overhead 16.8 and 7.8 percent [M]). Whether that invalidates the cells
  is itself contested between committed documents: the preregistered rule
  (phase1_design.md, reaffirmed by amendment A11) counts unrecoverable
  infra exclusions, and every luna attempt was recovered to a final
  measurement (unrecoverable fraction 0 percent), so under the literal
  preregistered rule the cells are valid but retry-survivorship-suspect;
  doe_and_costs.md claim 7 applies the attempt-based reading and calls
  them threshold breaches. Luna's day-scale latency swings (1.46-3.44 s
  p50) also make its replay treatment dose uncontrolled [M]. Options in
  order of discipline: root-cause the infra failures (Section 5, V2/V4)
  and re-enter with a 2-seed probe (about USD 294 at the old loading, less
  on the corrected basis [D]); or demote luna to paused-only descriptive
  (luna paused is 8.33/6.43 per episode corrected [M/P]) and disclose; or
  run it at full n with the survivorship question unresolved, which
  repeats the catalogued redo pattern.

## 4. Statistical architecture options

All power numbers below are plug-in computations from the observed per-seed
differences (W2), not normality assumptions. The observed terra_L1 pool
(mean +0.1633, sd 0.0702, d_z = 2.33, nine positive diffs and one exact
structural zero) has no negative diffs, which makes these estimates
optimistic for futures containing occasional sign reversals; the W2 closed
form matches the resampling to Monte Carlo error.

### S0. What the current design actually buys (baseline)

Corrected cost 5251.91 for the 4-contrast family at n=10 [D, W5]. Of the
four contrasts, terra_L0 is untestable as run (all ten replay episodes
right-censored at the step cap; the uncapped pilot shows both arms
saturating S=1.0, a ceiling), and both luna contrasts are empirically
null-leaning rather than structurally dead: luna_L1 sits at p=0.074 at
n=10 with the sign favoring replay (opposite the thesis effect), and
luna_L0's complete-case p is 0.86. Neither is expected to support a
confirmatory rejection, though nothing structural prevents one at larger
n. So about 3743 of the family price (everything except terra_L1's
1508.49) is spent on cells that are untestable as run or expected nulls
under the survival endpoint [D]. On the one live contrast, exact power at
alpha 0.05 and at the Holm-of-4 first threshold (0.0125):

| n | power at 0.05 (single primary) | power at 0.0125 (Holm-of-4) |
|---|---|---|
| 5 | 0.000 | 0.000 |
| 6 | 0.531 | 0.000 |
| 7 | 0.850 | 0.000 |
| 8 | 0.962 | 0.430 |
| 9 | 0.992 | 0.775 |
| 10 | 0.998 | 0.930 |
| 12 | 1.000 | 0.996 |

[M plug-in; exact closed form, since the pool's nonzero diffs are all
positive the sign-flip p is 2/2^m with m ~ Binomial(n, 0.9), and the
20000-draw resampling check agrees to Monte Carlo error]. Attainability
floors, not the effect, drive the zeros: at the
Holm threshold, n minus ties must be at least 8. Tie risk is real: with the
observed 1-in-10 tie rate, the probability that the Holm threshold is
unattainable purely from ties is 7.0 percent at n=10 (0.4 percent at n=12)
[M]. So the current design at full price has 0.93 power and a 7 percent
structural-failure channel on its only live contrast.

### S1. Single-primary family

- Mechanism: prereg the 2 Hz campaign with terra_L1 as the only confirmatory
  contrast at alpha 0.05; terra_L0 becomes a manipulation check, luna cells
  move to equivalence estimation (S4). No Holm penalty.
- What it buys (from the S0 table): at n=8 the difference is decisive
  (0.962 versus 0.430); n=6-7 become usable at all (0.531 / 0.850 versus
  zero); at n=10 it converts the 7 percent tie-attainability risk into
  near-immunity (single-test floor needs only 6 informative pairs). In
  money: a fully powered primary at n=8 costs 1206.79 [M pricing] instead
  of n=10 at 1508.49, and the sole-confirmatory framing is what makes the
  Section 3 trims (T9) coherent rather than ad hoc.
- Risk: a prereg change, but the 3 Hz to 2 Hz clock migration already
  forces a fresh prereg, and the facts above (a fully censored ceiling
  cell, two expected nulls, zero Holm power below n=8) are the disclosed
  reason. The selection concern (terra_L1 chosen partly because it won) is
  mitigated by framing: the old prereg's Holm-significant result is itself
  the hypothesis under re-confirmation on a corrected instrument.
- Composability: pairs with S2 by fixed-sequence gatekeeping (test
  throughput first at full alpha; if significant, test survival at full
  alpha; no multiplicity penalty, both claims preserved).

### S2. Continuous endpoint statistics

The statistical face of T7, stated honestly against W1/W2: for terra the
deposits endpoint does not offer a bigger standardized effect at small T
(d 1.4-1.5 at T=2000 versus survival d_z 2.33), so the power case is not
"stronger signal." What it does offer: near-zero tie mass (the observed
terra_L1 structural zero becomes informative), full observability at
T <= 4000 (no censoring machinery in the primary), terra_L0 becomes
testable, and it is the enabler of genuinely shorter episodes (T6+T7),
which is where the money is. For luna the throughput effects are enormous
(d 3.7-5.5 at T=2000 [M]), which matters for S4: luna equivalence or
contrast claims on throughput are cheap and clean. The open number is the
2 Hz terra effect at the chosen T [P; USD ~30-60 probe].

### S3. Sequential structure

- Futility-only stopping (always available, alpha-free): W2 tuned the rule.
  A look at n=6 with "stop the cell if mean diff < 0.05" has false-futility
  risk below 0.1 percent when the terra-like effect is real, while firing
  on about 75 percent of true nulls [M plug-in]. Cannot inflate alpha; the
  final analysis is unchanged. Its real value is program-level redo
  insurance: a dead 2 Hz effect is discovered for 6 seeds of spend, not 10,
  and the abort tree fires before the other cells burn.
- Two-look efficacy (single-primary only): alpha split 0.025 at n=8
  (attainable exact level 0.0234) and 0.025 at n=12. Exactly valid, trivial
  prereg mechanics. Expected saving on the effect cell is small (it is the
  cheapest cell per seed); what it buys is power insurance at max-n 12 plus
  a mandatory structured interim that doubles as the data-quality
  checkpoint (infra fraction, tie count, censoring, cost re-projection).
- Where sequential genuinely saves money: the estimation cells. Given the
  measured luna sd (S4), CI targets are hit at n=6 with margin, so
  CI-width-targeted extension is mostly a formal safeguard; the saving
  versus fixed n=10 luna is on the order of USD 400-800 on the corrected
  basis [D].

### S4. Equivalence framing for the null cells

Convert luna (and terra_L0 under the survival endpoint) from sign-flip
NHST, which structurally cannot confirm a null, to preregistered TOST or 90
percent CI equivalence at a margin delta. With the measured luna_L1 paired
sd of 0.0633 [M], the numbers are cheap (W2, normal approximation, true
diff 0):

| n | 90 percent CI halfwidth | TOST power, delta=0.10 | TOST power, delta=0.163 |
|---|---|---|---|
| 6 | 0.052 | 0.974 | 1.000 |
| 8 | 0.042 | 0.995 | 1.000 |
| 10 | 0.037 | 0.999 | 1.000 |

n=6 already gives near-unity equivalence power at the tight margin; the
observed luna_L1 mean of -0.044 would tighten the realized bound further on
one side. Bonus descriptive from W2: the censored luna_L0 contrast is
sign-identified from committed data (partial-identification bounds
[-0.066, -0.023], both endpoints negative; complete-case p 0.86), i.e. the
null cells can already be reported informatively without any new spend.
Whether the equivalence margin is effect-sized (0.163) or tight (0.10) is a
paper-scope choice; both are affordable at n=6-8.

### S5. Covariate adjustment (CUPED): gate evaluated, option closed

The gate was computed (W4) and fails. Five of the nine candidate scripted
cells are constant across all 30 seeds on level1_1x (heuristic K <= 24 and
dp_replay K=1; the F3 determinism pattern persists), two more are
degenerate on the paired seeds (a 1-tick split and a one-seed dummy), and
the best genuinely continuous candidates correlate with the terra_L1
paired diff at rho^2 of 0.011-0.029. The only nominal rho^2 above 0.2 is
the 1-tick artifact, and the max-|rho| permutation test puts the whole
family at p = 0.39 against chance; at n=10 with this many candidates,
chance alone produces rho^2 > 0.2 about 85 percent of the time [M].
Preregistering CUPED here would be preregistering noise. The scripted
stratum's residual value is anomaly detection (a seed whose scripted
outcome is an outlier flags config irregularities before LLM spend,
Section 5 V5), not variance reduction.

### S6. Re-anchoring the causal claim (C3 replacement)

The paper's printed causal test (latency injection) predates the corrected
instrument. The cheapest sound replacement: an injected-latency arm on the
2 Hz clock (synthetic latency drawn to match the measured provider
distribution), seed-paired against the main campaign's paused arm, reusing
those paused episodes as the shared control so only the injected arm is new
spend. Cost brackets from W5: if an injected episode costs like a replay
episode, k=6 is 697 and k=8 is 930 [P]; if injected latency is drawn at
terra's measured ~1.4-1.5 s p50 so call counts match replay but per-call
cost stays paused-like, k=6 is 273 and k=8 is 364 [D]. The bracket is real
(replay bills ~111k prompt tokens per dispatch versus ~35k paused [M]);
the truth depends on how the injected arm's conversation accumulates, which
the first two probe episodes settle. Contrasts sharing a control arm are
positively correlated; Holm remains conservative, and fixed-sequence
placement after the primary avoids any penalty. The zero-cost alternative
is T8's line (a): let the terra_L1 replay contrast carry the causal claim
alone.

## 5. Anti-redo validation architecture

Ordering principle from the catalogue: no dollar should be spent answering
a question a cheaper layer could answer. Layers are cumulative; each lists
the historical defect classes it would have caught and the residual it
cannot.

Safeguard gap inventory referenced below (current state, verified):
G1 billing path has no regression test (the fake client exists only inside
a unit-test file and is unreachable from the runner CLI); G2 no detector
for harness-versus-deployed semantics divergence (#228 class); G3 no
detector for false-invariance config transforms (#232/#233 class); G4 no
coded assertion that step or wall budgets do not bind (#270 class); G5 no
single-source-of-truth check on constants (six locations stated two
different replay rates); G6 no mechanical prereg-versus-implementation
comparison (#278 second half); G7 no design-time power or estimability
check (the 2/2^n floor was discovered after the prereg was frozen); G8 cost
re-projection is prose, not code (the default episode estimate of USD 2.00
is 18.5x below the measured median of USD 37; the pilot under-reserved its
costliest cell 6.1x); G9 trace completeness is not enforced (#252 made five
defects invisible in committed data); G10 reset-8 was restored but never
ablated; G11 main carries the first rescue commit (#274, merged 2026-08-31)
but not the pilot evidence, the reset-8 prereg, the spend ledger,
doe_and_costs.md, or the later harness and analyzer changes, which live
only on experimental-bugs.

| Layer | Cost | Effort | Kills |
|---|---|---|---|
| V1 CI invariant battery | 0 | M | #270 #232 #233 #241 #234 #271 #278; G4 G5 G6 G7 |
| V2 fake-provider full loop | 0 | M | #276 #277 #249 #250; G1 |
| V3 LM Studio dress rehearsal gate | 0 | S | #228-class, end-to-end plumbing; exercises G9 |
| V4 Bedrock micro-probes as fixtures | 1-10 | S | billing-field truth, provider drift |
| V5 staged campaign with coded aborts | in-envelope | M | #279, #272-class silent changes; G8 G10 G11 |
| V6 trace-completeness contract | 0 | S | #252; G9 |
| V7 analysis dry-run harness | 0 | M | #278/#271 classes; analyzer-meets-data-after-spend |

- V1, CI invariant battery on committed configs and artifacts: the
  budget-binding division (horizon / (rate x latency p95) against step and
  wall budgets with margin, per cell; the canonical #270 miss); a
  single-source-of-truth constants module with a doc-grep test; a
  machine-readable prereg block diffed against runner and analyzer
  constants (including prompt-content assertions of the #234 kind); a
  power-floor and estimability gate that refuses to freeze a prereg
  containing a contrast whose floor exceeds its threshold; transform-
  invariance arithmetic for any config transform claiming invariance; the
  DP schedule label diff; analyzer property tests (censored contrast yields
  p=1.0, Holm monotonicity, zero-variance interval refusal); and the
  promised-but-unpropagated output_cap_retries field asserted into summary
  rows.
- V2, fake-provider full loop: promote the existing FakeClient into a
  registered --provider fake reachable from the runner CLI, with scripted
  responses, latencies, truncations, resets, and infra-failure injection.
  Assertions: a golden episode (byte-stable summary row and trace under a
  fixed script; any measurement drift breaks it) and billing reconciliation
  including the retry path (ledger reserve/settle equals summed per-call
  billing). This converts the #276/#277 fix classes from one-off patches
  into permanent regression tests and falsifies the standing claim that the
  billing path needs a live sim and provider to test.
- V3, LM Studio dress rehearsal as a protocolized gate: two seeds across
  all retained cells through the real runner, real sim, real loop, local
  model, with the replay clock fed by recorded provider-latency traces,
  followed automatically by the full analyzer, the V1 battery, and the V6
  schema check on the produced artifacts. Catches harness-semantics
  divergence of the #228 kind pre-spend. Cannot catch Bedrock billing
  fields, the provider infra taxonomy behind the luna failures, or true
  cost; the gate definition should say so.
- V4, micro-probes committed as fixtures: single-call and single-episode
  probes for cached_tokens semantics, incomplete_details behavior, and
  usage-field-to-ledger reconciliation, re-run and diffed at campaign start
  and mid-campaign so provider drift becomes a detected event instead of a
  confound. The T1 probe is the first member of this layer.
- V5, staged campaign skeleton with coded aborts: smoke seed, then a coded
  preflight (seed-0 across retained cells, roughly USD 525 at the
  corrected per-seed family cost of 525.19 [D]) with mechanical pass/fail
  predicates in the runner
  (attempt-infra fraction under 20 percent, cost within 1.5x projection,
  zero schema violations, budget-binding margins hold); then interim block
  (hosting S3), then completion. Cost re-projection as code: replace the
  USD 2.00 default estimate with a running per-cell median check at every
  settle, abort the cell when projection exceeds reservation by a
  preregistered factor, and use measured per-cell cost overhead (W5) in
  projections. Instrument freeze: hash the measurement and analysis code
  set into every summary row; any diff after preflight restarts preflight
  (restart cost about USD 525 versus historical post-spend waves of
  1113-1251). Final-run precondition: the campaign commit is reachable from
  main (G11), so the paper's data provenance does not point at a side
  branch.
- V6, trace-completeness contract: every LLM call record carries prompt (or
  hash plus retrievable blob), raw response, token counts, latency,
  truncation flag, and reset markers; the runner refuses to settle an
  episode with a schema-invalid trace and the analyzer refuses
  schema-invalid input. This is what makes every offline audit in this
  history possible at all.
- V7, analysis dry-run harness: a synthetic generator producing summary
  rows and traces under known ground truth (null, injected effects,
  censoring patterns, tie clusters, infra rates), with the analyzer
  required to recover truth in CI. Dual use: the same generator is the
  plug-in power and boundary simulator behind Section 4 (the W2
  computations are its seed). The corrected campaign's analyzer met real
  data for the first time after USD 1099 of spend; this layer ends that
  pattern.

Residual risk no layer covers: genuine model-behavior surprises at scale,
provider-side behavioral drift between probe times, and calibration
judgments of the #272 kind, which the freeze rules constrain but only an
ablation (T4) actually measures.

## 6. Composition map

Lever algebra: (price per token: T1 gates, T2 acts) x (tokens per call: T3,
T4) x (calls per family: T5, T6, T7, T9, S1-S4). Exclusions: T9's
drop-terra_L0 conflicts with T7's rescue of it; T5's variants are mutually
exclusive with each other; T3 and T4's cost leverage (not their scientific
value) collapses under T2.

Illustrative stacks (W5 arithmetic, base = corrected full family 5251.91;
every factor labeled; none a recommendation):

- Stack 0, billing truth (always first): T1, about USD 1. If caching
  already applies, everything below is re-priced before any choice.
- Stack 1, same instrument, trimmed: terra_L1 n=10, terra_L0 n=5, luna
  paused n=5 each, luna replay dropped = 2528.28 [D]; with reset-4 if the
  T4 ablation passes, x0.67 [P] = 1693.94.
- Stack 2, cheaper task, same endpoint: Stack 1 trims x 0.5 (9000-tick
  task [D]) x 0.75 (prompt slimming [P]) = 635-950 on the trimmed base, or
  1969.46 applied to the untrimmed family [D].
- Stack 3, redefined task: trimmed design with a 6000-tick economy (x1/3
  calls [D]), throughput endpoint (the enabler, no cost factor), replay
  wait tool (replay component x 1/3 to 1/2 [P]), and slimming (x0.7 [P]) =
  roughly 290-370; with reset-4 carried, 195-245 [D on P]. Highest
  scientific risk; every element has a USD 0 pre-check and a small paid
  probe, and the probe budget (~300) is of the same order as the campaign
  itself.
- Statistical overlay for any stack: S1 (+S2 under T7) + S3 futility + S4
  equivalence + S6 causal re-anchor, with V1-V7 as the gate structure and
  V5 as the campaign skeleton.

What the ~USD 10k ceiling buys under different stacks [D, illustrative]: at
the corrected baseline, the full family at n=10 plus preflight, ablation,
probes, S6, and one full preflight restart fits with margin; under Stack 1
or 2, the same program fits two to four times over, allowing n=12 on the
primary (which removes the tie-attainability channel entirely, 0.4 percent
residual) or a second map family; under Stack 3, program cost is dominated
by its validation probes, and the binding constraint becomes reviewer
credibility of the redefined task, not money.

## 7. Numbers to confirm before any figure here is load-bearing

Note (2026-09-02): the cost figures in this document are the retired flat
model; current pricing and the resolved items are in cost_floor_readout.md
and doe_inventory.md.

Resolved for this document (USD 0, reproducible): the per-cell retry cost
overhead and corrected scenario table (W5); the plug-in power, tie, TOST,
and futility tables (W2); the deposits-by-T paired effects, T*
thresholds, and death-mass observability (W1); the token decomposition and
slimming/caching counterfactuals on the as-run instrument (W3); the CUPED
gate, which fails (W4).

Still open:

| # | Number | Method | Cost |
|---|---|---|---|
| 1 | Mantle cached-input billing; instruction re-billing mechanism | RESOLVED 2026-09-02 (cost_floor_readout.md Section 2): cached_tokens reported, implicit caching on by default, chain re-bills instructions every turn. Ledger-versus-invoice gap still needs Cost Explorer | console access |
| 2 | Current-instrument (JSON-observation) token decomposition | RESOLVED 2026-09-02 (cost_floor_readout.md Section 3): chained grows ~3700 tokens per turn, stateless ~1250; per-call traces committed | done |
| 3 | 2 Hz terra deposits-by-T effect at candidate T | paired terra_L1 probe | ~30-60 USD |
| 4 | Reset-4 per-call cost and behavior | T4 ablation | ~154-224 USD |
| 5 | Replay call count under a wait tool | parity battery + LM Studio, then probe | 0 + ~20-40 USD |
| 6 | Latency shift from smaller or cached prompts | log latency in every probe above | 0 marginal |
| 7 | Shorter-task effect preservation | T6 pilot | ~226 USD |
| 8 | Luna replay infra root-cause and re-entry | V2/V4 then 2-seed probe | ~294 USD |
| 9 | Unrun-cell proxies (terra_L1_replay, luna_L1 both arms) | first family seeds double as measurement | in-family |
| 10 | Seed-0 preflight of the retained design | V5 stage 1 | ~525 USD |

## 8. Framing

This document characterizes options and the evidence behind them. It makes
no scope, design, or funding decision. It deliberately corrects one
committed document in place: the retry cost model of doe_and_costs.md
Section 4.1 (attempt-count multipliers applied as cost multipliers; the
measured cost overhead basis and the corrected scenario totals are in
Sections 1 and 3 here, W5). It also supersedes this session's earlier
working assumption that the current design is underpowered at n=10: the
plug-in computation shows 0.93 power at the Holm threshold, and the
design's structural problems are instead the fully censored ceiling cell,
the two expected-null cells, the zero-power region below n=8, and the
tie-attainability channel. Where an option would change the instrument or the estimand, that
change requires its own preregistration and the validation path listed with
it; nothing in this document authorizes spend.

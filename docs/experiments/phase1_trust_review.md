# Phase 1 trust review (mid-experiment red team)

Status: complete, 2026-08-28. Audits the merged phase-1 campaign
(docs/experiments/phase1_design.md, docs/experiments/phase1_results.md) for
implementation errors that could invalidate its conclusions, and answers the
external DoE review (Robert, Section 6). New measurements:
rebuttal/runs/phase1_audit_v1 (140 scripted episodes, local, no LLM spend);
enriched analysis: rebuttal/runs/phase1_combined_v2/analysis/.

## 1. What the base-level experiments must show

The phase-1 design measures a survival gradient with four load-bearing legs:

1. Solvability ceiling: the DP roofline certifies each level winnable
   latency-free (S = 1 at K = 1, #197 hard gate). Without it, LLM failures
   could mean a broken level.
2. Baseline gradient: the greedy heuristic degrades as dispatch cadence
   coarsens (K sweep) and as the economy tightens (L0 to L1). Without it,
   there is no scale to place the LLMs on.
3. Cadence-fair LLM measurement: LLM cells labeled by realized (not nominal)
   cadence, compared to baselines at matched realized gap.
4. The headline: the naive "baselines clear, LLMs fail" was a cadence
   confound; the L0-fast intervention showed Terra holds when its cadence
   is brought into the holdable regime.

Tracking after this audit: legs 1 and 2 stand as measured. Leg 3 was
methodologically weak (interpolation across an unmeasured cliff) and is now
re-measured; the comparison direction flips but the conclusion survives
(Section 3, finding F2). Leg 4 stands and is strengthened: it no longer
depends on any interpolation, and the "no controller holds at the LLM's
cadence" claim is now measured rather than asserted (finding F1).

## 2. Method

Three passes: (a) code audit of the sim RNG surface, LatencyGate, both
baseline executors, the LLM agent's paused/realtime mechanics, the campaign
runner, and the analyzer; (b) re-derivation of every number in
phase1_results.md from the committed summary.jsonl files; (c) targeted
re-runs where a phase-1 claim had no measurement behind it: dp_replay at
K in {8,16,24,48} (both levels, 10 seeds, divergence-policy report) and the
heuristic at K in {12,16,20} (both levels, 10 seeds), plus a timeboxed
patched-greedy probe on L1.

## 3. Findings

Ordered by impact. S1 = would have changed a stated conclusion,
S2 = changed a number or its evidentiary status, S3 = hygiene.

### F1 (S1). "DP also fails at the LLM's cadence" was asserted, never measured

phase-1 ran dp_replay only at K = 1 (ROOFLINE_K, run_level_matrix.py) on the
rationale that a throttled replay "overruns rounds and starves the base".
That rationale was written without running the cell. Mechanically the replay
executes the schedule in order under a K-gate, just late (nothing is
skipped); the #197 gate then relabels a completed episode plan_divergence
even though its survival outcome is real. Measured now (phase1_audit_v1,
divergence-policy report, 10 seeds/cell):

| level | K8 | K16 | K24 | K48 |
|---|---|---|---|---|
| L0 median S | 1.000 (9/10 wins) | 0.470 | 0.267 | 0.267 |
| L1 median S | 0.375 | 0.218 | 0.218 | 0.218 |

- At K = 8 on L0 the late-executed schedule HOLDS (median max round overrun
  ~1150 ticks and it still wins): lateness per se does not invalidate the
  plan. The phase-1 framing was wrong in mechanism.
- At the LLM's realized gap (~16.3) it collapses to 0.470. The
  phase1_results.md sentence "no controller holds at the LLM's cadence" was
  therefore TRUE, but unmeasured when written. It is now measured.
- On L1 at K = 8 the late schedule (0.375) falls BELOW the greedy heuristic
  (0.531): the tightly packed L1 plan is brittle under lateness where the
  economy binds. "DP degrades gracefully and beats greedy under latency"
  (the reviewer's expectation) holds on L0 at moderate K and fails on L1.

Fixes shipped: dp_replay --divergence-policy {gate,report} (gate unchanged
for K = 1 roofline certification), runner --dp-k-grid, analyzer
dp_replay_under_k section with overrun covariates.

### F2 (S1). The matched-cadence comparison interpolated across a cliff

The phase-1 heuristic K grid {1,8,24,48} left one 15-tick-wide unmeasured
segment (realized gap 9.5 to 24.7, median S 0.849 to 0.267), and every LLM
cell (gaps 16.3 to 25.7) was compared against a LINEAR interpolation inside
it. The audit filled the segment (K 12/16/20, 10 seeds): the true curve is a
cliff. Heuristic L0 measures 0.470 across gaps 13.5-16.8, against the 0.589
the phase-1 analysis had interpolated at Terra's gap 16.3.
Consequence: the phase-1 sentence "the LLM sits slightly below the heuristic
at matched cadence" REVERSES. With measured brackets, every one of the 8 LLM
cells is at or slightly above the heuristic at its own realized gap
(e.g. Terra L0 paused 0.483 vs heuristic 0.470 at gap 16.3-16.8; Luna L0
paused 0.343 vs bracket [0.267, 0.470] at gap 19.2). The qualitative
conclusion ("LLM per-decision quality is comparable to the heuristic; the
binding limit is the cadence floor") survives and is slightly strengthened.

Also fixed: phase1_results.md Section 4 cited a "direct check (heuristic,
level0_6x): K=12 -> S=0.47, K=16 -> S=0.26" with no data on disk behind it;
its K=16 value was wrong (audit: K=16 -> 0.470; the 0.26x plateau starts at
K=20). The analyzer now emits the measured bracket and the interpolation
segment width per comparison, so an interpolated point can no longer stand
in for missing data silently.

### F3 (S2). The scripted stratum is deterministic at K = 1, and the design doc's variance claim was wrong

phase1_design.md 2.2 said "across-seed variance comes from harvest_noise and
gate jitter". Audit: harvest_noise is not noise. It is a deterministic gather
energy-cost multiplier and fauna-aggro accumulator
(thaw-sim/src/systems/simulation.rs); gather amounts and process yields have
no RNG. The only live RNG in the level0/level1 configs is a sub-1 percent
perception perturbation that no scripted policy reads. At K = 1 the
LatencyGate is disabled and its jitter RNG is never drawn, so scripted K = 1
cells are exactly deterministic: in the campaign data, 8 of 10 scripted
cells are outcome-identical across all 30 seeds (identical survival_ticks
and outcome; the 4 K = 1 cells are fully byte-identical, while the K = 24/48
cells vary in realized gap yet hit a fixed collapse tick; only the two K = 8
cells vary in outcome, via gate jitter). 30 seeds on deterministic cells wasted only compute, not validity,
and the analyzer's zero-variance guard (#190) labeled them correctly. Seed
policy corrected for the next phase: n = 1 plus a determinism spot-check for
gate-off scripted cells; n = 10 where jitter is live.

### F4 (S2). The heuristic's L1 loss is not explained by the obvious implementation taxes

The code audit flagged two plausible non-strategic taxes: the regen stall
preempts deposits (an agent arriving loaded idles until energy 0.90 before
unloading), and lane criticality ranks by buffer level rather than
time-to-empty. A timeboxed probe patched both into a scratch variant
(level1_6x, K = 1, seed 1; baseline survival 2531, deterministic):
unload-before-stall alone 2510 (indistinguishable); both changes 2334
(worse; the differenced-drain estimate is noisy). Neither explains the L1
shortfall. With the DP certificate showing L1 winnable, the greedy-vs-DP gap
on L1 is real and appears strategic (energy-aware trip packing, lane
division of labor). Evidence: rebuttal/runs/phase1_audit_v1/greedy_probe.json.
The probe was reverted; the shipped baseline is unchanged mid-campaign.
Remaining implementation nits are tracked (issue): hardcoded
distance/energy constants unscaled by config, and agent 1's exploration
fallback targets permanently inert zone 5.

### F5 (S2). Verified sound: paused-mode cadence, gap units, reset interval, wall caps

- Paused mode advances the sim until the dispatched action resolves (move
  ~33 ticks, process ~8, gather 4, deposit 1 on the 6x configs), one tool
  call per action, agents commanded serially. The measured realized gap
  (16.3 weighted mean) reproduces exactly from the per-action trace. Wall =
  calls x latency (~275 x ~5 s, ~23 min), not horizon x latency.
- Gap units are commensurable across strata: both compute
  tick_before[i] - tick_before[i-1] over dispatches on the same sim clock;
  "advanced_ticks" vs "sim_ticks" records clock mode, not a different unit.
- Reset-interval 2 is a conversation checkpoint (previous_response_id
  dropped, action-history summary carried), not an episode reset. Traces
  confirm every-other-call resets, median prompt ~4k tokens, with Terra
  still able to hold L0-fast. It works.
- Realtime wall time is horizon / tick_rate (25 min at 2 Hz, 12.5 min at
  4 Hz for 3000 ticks); the 2700 s cap covers both plus paused. The cap is
  now documented as derived; a stale help string was fixed.

### F6 (S2). Number corrections in phase1_results.md

From re-derivation: the L0-fast Luna median is 0.597 (the superseded 0.58
appears to be a truncated mean; the mean is 0.589, which rounds to 0.59);
Terra's near-miss seed died 40 ticks short (not 39); Section 1's "26+ LLM
episodes" is stale (80); the realtime realized-gap range is 20-45 per
episode (cell medians 22.0-25.7), not "~22-42"; the L0-fast heuristic curve
is single-seed (now stated). The L0-fast LLM cells are n = 3 seeds and
labeled preliminary. All other quoted numbers in Sections 2, 3, 4, and 7
re-derive exactly from the committed summaries.

### F7 (S3). Hygiene

- Zeroing thaw does not remove the zone 5/6 nodes from the config: they
  remain, permanently inert (requires_thaw_level 0.5 vs thaw pinned 0), and
  the routes to them stay traversable, so an agent can burn energy walking
  to a dead zone. Design doc phrasing corrected.
- The runner's --llm-wall-cap-seconds help text said "default 360"; fixed.
- Summary schema v2 adds divergence covariates (additive; v1 readable).

## 4. Verdicts on the phase-1 conclusions

| conclusion | verdict |
|---|---|
| Levels solvable (DP roofline S = 1, both levels, 30/30) | STANDS |
| Scripted gradient (heuristic falls with cadence on L0 and on economy on L1) | STANDS; L1 "economy channel" now probe-tested (F4): the shortfall is strategic depth, not a code artifact |
| Cadence floor: LLM realized gap ~16-19 even latency-free | STANDS (directly measured, re-verified from traces) |
| "No controller holds at the LLM's cadence" | STANDS, upgraded from asserted to measured (F1) |
| "LLM slightly below heuristic at matched cadence" | REVERSED in direction, unchanged in substance: LLMs at or slightly above the heuristic at matched cadence (F2) |
| L0-fast intervention: Terra holds when the floor is lowered; Luna gap is real | STANDS with stated caveats (n = 3, preliminary; single-seed heuristic curve) |
| DP roofline only meaningful at K = 1 | REVISED: K = 1 stays the certification cell, but dp-under-K is measurable and now measured (F1) |

Net: no phase-1 conclusion of record is invalidated. Two supporting claims
were unmeasured or mismeasured and are now on measured ground, with one
comparison direction reversed in the LLMs' favor.

## 5. Corrections applied

- phase1_design.md: amendments section added (variance claim, DP-under-K
  framing, seed policy, K1/K2 naming, wall-cap derivation, node phrasing).
- phase1_results.md: Sections 1, 4, 5, 7 corrected per F2/F6; audit summary
  section added.
- Code: --divergence-policy, --dp-k-grid, analyzer brackets +
  dp_replay_under_k + segment widths, schema v2, help-text fix (all
  regression-tested; default behavior unchanged).
- Forward spec: docs/experiments/phase2_design.md (remediated, awaiting
  go-ahead) carries the corrected methodology.
- GitHub issues filed for the deferred items: #218 (runner seed-policy
  automation, plus manifest merge-on-resume), #219 (heuristic-v2 baseline,
  includes the inert-zone fallback fix), #220 (fast-family generation +
  re-certification), #222 (latency-aware DP planning at gap ~16).

## 6. Response to the external DoE review

Each item: the concern, what the audit found, and the disposition.

R1. "The heuristic falling on the economy is unlikely; greedy is basically
optimal without complex interacting constraints."
Finding: the heuristic does lose L1 at every cadence including latency-free
(0.844 at K = 1, deterministic), by power-buffer depletion, while the DP
holds L1 (S = 1). The audit took the concern seriously enough to test the
two most plausible implementation-tax explanations in a patched probe; both
came back null (F4). So on this map the economy channel is real for THIS
greedy: L1's binding lane is simultaneously fastest-draining, lowest-yield
(cryo 0.6), and second-farthest, and holding it requires energy-aware trip
packing and lane division that a reactive policy does not do. The reviewer's
general point stands as a caution: "greedy" here is one specific reactive
policy, not an upper bound on greedy play, and the doc now says so. A
stronger heuristic-v2 is specced as a separate preregistered arm (issue).
Disposition: concern legitimate, tested, current claim stands with sharper
wording; no data invalidated.

R2. "The DP replay can dispatch with a gap of K and still work; it is
approximate to start with, so this hardly matters. Give it a delay of 30 and
it still runs the strategy, better than the greedy."
Finding: correct in mechanism and half-correct in outcome. The replay under
a K-gate does execute the plan in order, late, and on L0 it holds at K = 8
outright. But by K = 16 (the LLM's cadence) it is at 0.470 and by K = 24 at
the do-nothing floor; on L1 it drops below the greedy already at K = 8 (F1).
So "still works better than greedy" holds on the slack level at moderate
delay and fails where the plan is tight. Disposition: implementation
changed (divergence-policy report, --dp-k-grid); phase-1's roofline-only
framing corrected; the dp-under-K arm is now standard.

R3. "Removing the thaw-gated resources makes the game harder, maybe
impossible without other changes."
Finding: correct that it is a hardening, and the design compensated for
exactly that: all three resource types remain reachable (5 of 8 nodes),
drains were relaxed 0.80 after compression, and feasibility is certified by
a constructive DP schedule executed in the real sim (S = 1 both levels,
30/30), not by inspection. "Impossible" is ruled out by that witness. Two
real structural consequences are now documented: xenoflora is single-source,
and the inert zones remain walkable (energy trap). Disposition:
misunderstanding on "removed" (nodes are inert, not deleted; wording fixed);
the hardening concern was already handled by re-certification, now stated
explicitly.

R4. "No idea what K1/K2 are; a paused LLM needs tick gaps or the run is
18000 x latency seconds long."
Finding: misunderstanding of paused-mode mechanics, enabled by stale doc
placeholders. K1/K2 were TBD symbols later resolved to realtime rates
2.0/4.0 Hz; the doc now names them. Paused mode is not one-call-per-tick:
each dispatched action blocks until it resolves (a move alone advances ~33
ticks), so an episode is ~275 calls x ~5 s, about 23 minutes, as measured in
P1 and re-verified from traces (F5). No tick gap is needed for wall-clock
sanity. Disposition: docs clarified; no implementation change.

R5. "'Throttling the DP overruns rounds and starves the base' is just not
true. Nothing the agents tell you about why they lose will be true; they
guess, they do not read the logs."
Finding: the specific claim was half wrong (overruns happen, starvation at
moderate K does not; the schedule holds L0 at K = 8), and the deeper charge
is upheld: that sentence was written without running the cell or reading a
log. The audit's rule going forward, now in the design amendments: no
mechanism claim enters a results doc without either a measured cell or a
cited per-episode log. Disposition: accepted; the unmeasured claim is
replaced by measurement (F1).

R6. "Harvest noise?? Unclear if jitter applies to the deterministic agents;
if not, do one run not ten."
Finding: correct on both counts. There is no stochastic harvest mechanism;
the design doc's variance sentence was wrong (F3). Jitter does apply to
scripted agents but only at K > 1 (the gate is disabled at K = 1), so the
K = 1 cells were 30 identical runs. Disposition: design doc corrected; seed
policy changed to n = 1 plus a determinism spot-check for gate-off cells;
the wasted compute was local and did not bias any estimate (the analyzer
had already flagged those cells zero-variance).

R7. "The plan_divergence gate is a miss of how the dp agent works."
Finding: partly agreed. For the K = 1 roofline certification the hard gate
is right: a feasibility witness that skipped actions or failed
preconditions is invalid, and in certification runs it fired zero times.
For deliberate cadence ablation it was wrong, exactly as the reviewer
implies: late execution is the phenomenon under study, not a fault.
Disposition: split the semantics (gate for certification, report for
ablation); implemented and preregistered forward.

R8. "Reset interval 2 won't work probably" and "just calculate the wall cap;
it is the episode length if you are not paused."
Finding: reset interval 2 demonstrably works (F5: checkpoint mechanism,
every-other-call reset confirmed in traces, ~4k median prompt tokens, Terra
holds L0-fast under it). The wall cap is now presented as the calculation
the reviewer asked for: realtime wall = horizon / tick_rate = 25 min at
2 Hz; paused wall = calls x latency ~23 min; cap 45 min covers both.
Disposition: docs updated, stale help string fixed; no behavior change.

## 7. Data provenance

- Audit cells: rebuttal/runs/phase1_audit_v1/ (summary.jsonl, manifest.json,
  SHA256SUMS, greedy_probe.json committed; bulk logs gitignored, pinned by
  the SHA256SUMS).
- Enriched analysis: rebuttal/runs/phase1_combined_v2/ (phase-1 campaign
  rows + audit rows; analysis/report.md carries the measured-bracket
  matched-cadence tables and the dp_replay_under_k section).
- L0-fast follow-up numbers (F6, Section 4 verdicts):
  rebuttal/runs/phase1_l0fast_v1/ (llm_probes.jsonl, heuristic_curve.json).
- Provenance scope: every cell median, gap, bracket, win count, and overrun
  figure re-derives from the committed summary files with
  tools/experiments/analyze_level_matrix.py at the commit that ships this
  document. Exceptions, stated as such: the F4 probe numbers are recorded in
  greedy_probe.json (hand-run scratch variant, patch reverted), and the F5
  trace-derived figures (~275 calls, ~5 s latency, ~4k median prompt tokens,
  every-other-call resets) come from per-episode traces that are gitignored
  and are not independently re-derivable from committed files.

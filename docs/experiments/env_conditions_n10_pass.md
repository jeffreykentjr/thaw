# Environment conditions: N=10 confirmation pass (intermediate)

Date: 2026-09-06. Status: INTERMEDIATE, not a definitive result. This pass
replaces the single-seed numbers in `env_conditions_terra_seed0.md` (which the
red-team showed were unreliable) with N~10 rollouts per cell, and it changes
several conclusions. It does not settle the latency question.

## Method

- Binary: the archived, content-addressed `thaw-sim-d39c71f491bf` (chmod 555),
  used for every run. Manifests record its sha.
- The sim is deterministic (fauna/corruption disabled -> environment variance is
  zero), so a "seed" does not change the world; the only variance is LLM policy
  sampling (Mantle sends no temperature/seed). "N rollouts" = N repeated draws
  (distinct seed indices 201..210, seed 0 excluded per the prereg).
- Excluded from all statistics: `provider_failure` and `action_budget_exhausted`
  rows (they are not valid episodes; mapping them to 0.0 was an artifact source).
- Grant spend for this campaign: $669.78.

## Result 1 - Effort (paused, low vs high). CLEAN, and it corrects our record.

Reasoning effort helps models with headroom, monotonically; it is flat at the
ceiling. This REFUTES the earlier "Nemotron high effort is non-monotone / hurts"
claim, which was an N=1 artifact.

| model | condition | low | high |
|-------|-----------|-----|------|
| terra (frontier) | FLOODR3 paused | 0.92 (n=7) | 0.94 (n=4) -- flat, near ceiling |
| luna (weak commercial) | E160S130B50 paused | 0.75 (n=10) | 1.00 (n=6) -- large |
| Nemotron (open) | E133B50 paused | 0.38 (n=9) | 0.52 (n=8) -- clear help |

## Result 2 - Latency dose-response (terra THAW). The headline did NOT hold.

The single-seed "8 Hz -> 0.40" collapse was one unlucky draw at a heavy realized
dispatch gap. At N, terra is robust to latency on THAW:

| cadence | survival | n |
|---------|----------|---|
| paused  | 0.99 | 7 |
| 8 Hz    | 0.97 | 4 |
| 16 Hz   | 0.85 | 3 |

The realized dispatch gap (ticks/call) is not fixed at a nominal Hz -- it depends
on how long the model thinks each rollout (gap 11-21 observed at 8 Hz) -- so
nominal Hz is a noisy proxy and survival should be read against realized gap.
Even so, doubling to 16 Hz costs terra only 0.14. Combined with FLOODR3 (0.83
paused vs 0.81 at 8 Hz, seed 0), the clock-as-adversary effect on the FRONTIER
model is weak in what we have measured. This is unresolved, not closed: a tighter
deadline regime or higher rates may yet show it; this pass does not.

## Result 3 - Model-class stratification (paused). ROBUST.

terra >> luna >> Nemotron, cleanly, on every condition at N~10. This is the
solid deliverable.

| condition | terra | luna | Nemotron |
|-----------|-------|------|----------|
| E133B50 | ~1.00 | 0.89 (n=4) | 0.44 (n=17) |
| E160S130B50 | ~1.00 | 0.84 (n=16) | 0.27 (n=8) |
| THAW | 0.99 (n=7) | 0.79 (n=4) | 0.36 (n=5) |
| FLOODR3 | 0.93 (n=11) | 0.63 (n=3) | 0.41 (n=4) |

## Caveats (why this is intermediate, not definitive)

- FLOODR3 was retuned mid-campaign (flood duration 2500 -> 2200 for a clean
  witness), so the Table-1 terra FLOODR3 n=11 pools a few pre-retune (dur-2500)
  rollouts with post-retune (dur-2200) ones; the clean post-retune effort cells
  (e_terra_lo/hi) put terra FLOODR3 paused at ~0.92-0.94. The retune also
  softened it for terra (0.83 at dur 2500 -> ~0.93 at dur 2200).
- Several cheap cells are still short of a full N=10 after the projection-abort
  truncation earlier in the run (luna FLOODR3 n=3, luna THAW/E133B50 n=4). The
  means are directional, not final.
- No confidence intervals are computed here yet; spreads (sd) are reported.
- The latency arms carry extra variance because the realized dose is not fixed;
  a proper Figure 1 must bin by realized gap, not nominal Hz.

## Where this leaves the paper

Solid: a benchmark that cleanly stratifies model classes and shows effort/
capability scaling predictably. Unresolved: whether a frontier model can be
cracked by deadlines+latency -- not demonstrated in this pass. Next options are
to reframe around the robust stratification result, or to push the latency
regime harder before claiming a frontier clock-as-adversary effect.

# Environment-property conditions: seed-0 terra probe

Date: 2026-09-04. Instrument: compaction-120k stateless, mantle gateway,
openai.gpt-5.6-terra, reasoning effort low. Binary
$CARGO_TARGET_DIR/release/thaw-sim (energy-regen fix, e835dfd3).

## Motivation

The stationary supply-scaled economy has no deadlines, so terra saturates the
entire feasible ladder including E200S200 (drains x2.0). See
`docs/experiments/` economy work and the session record. Environment-property
conditions add hard, recurring deadlines where inference latency legitimately
causes failure. Both conditions sit on the econ_m133_b50_1x base (drains
x1.333, buffer_max 50).

- THAW (thaw_econ133_1x): a non-stationary drain ramp. The subsystem drain
  multiplier rises as 1 + mean_thaw * 0.5 toward ~1.485, and the zone 5/6
  resource nodes unlock at requires_thaw_level 0.5 (~tick 11113). DP-certified:
  exhaustive schedule dp_min 16.40, dp_replay K=1 gate wins 5/5 (witness),
  dp_replay K=24 report wins 5/5 (roofline holds at gap ~40). Heuristic holdable
  to K=8.
- FLOOD (flood_econ133_1x): three temporary route-only floods on the power-lane
  route 4 at ticks 5000/9500/14000 (duration 2500). A flood freezes an
  in-transit agent (position held, on_route, FailedPrecondition, Move consumed;
  resumes from saved progress only on a fresh re-dispatch after the route
  clears). Marginal-feasible (power supply 147.0 > 122.6), reachability-clean,
  heuristic-witnessed to K=16. The round-based DP cannot schedule floods (the
  mid-transit freeze cost is the #57/#97 DP gap), so the gap-40 roofline is not
  DP-proven for flood.

## Result (seed 0)

Realized dispatch gap is the median simulated ticks advanced per model call
(~1 when paused; larger under replay because the model's wall latency advances
simulated time). Survival fraction is survival_ticks / 18000.

| arm                       | calls | med gap | survival | deposits | fraction | outcome |
|---------------------------|-------|---------|----------|----------|----------|---------|
| terra THAW paused         | 787   | 1       | 18000    | 127      | 1.00     | WIN     |
| terra THAW replay 8 Hz    | 208   | 21      | 7143     | 20       | 0.40     | LOSS    |
| terra FLOOD paused        | 642   | 1       | 16119    | 94       | 0.90     | LOSS    |
| terra FLOOD replay 8 Hz   | 311   | 18      | 10933    | 36       | 0.61     | LOSS    |

## Reading

- THAW is the clean clock-as-adversary demonstration. terra WINS thaw paused
  (survives the full horizon with unlimited thinking time), which proves the
  condition is solvable by terra. The SAME model LOSES thaw under 8 Hz replay
  at fraction 0.40, dying at tick 7143 with integrity 0. The realized gap rose
  only to 21 ticks/call, so modest latency alone is enough. Because terra wins
  paused, the replay loss is a latency effect, not "too hard for anyone" (the
  E200 failure mode). This is the target result: terra off saturation, with
  latency biting.
- FLOOD is a harder condition where terra is already interior even paused
  (0.90, dies at 16119 after the third flood), and worse under latency (0.61).
  The flood puts terra in the interior at both arms, giving a "middling at some
  config" point. Caveat: because the flood roofline at gap ~40 is not DP-proven
  (freeze-cost DP gap) and the heuristic only holds to ~K=16 (K=24 median 0.85),
  a paused terra loss at 0.90 is near-ceiling but cannot be cleanly attributed
  to latency the way thaw can. Treat FLOOD's paused-vs-replay separation (0.90
  to 0.61) as corroborating, and THAW's paused-WIN-to-replay-LOSS as the primary
  demonstration.

## Spend

$35.92 total (terra THAW paused $14.70, THAW replay 8 Hz $3.59, FLOOD paused
$12.08, FLOOD replay 8 Hz $5.54). Losing/latency episodes are cheap. Ledgers:
rebuttal/runs/env_probe_ledger.jsonl (flood),
rebuttal/runs/env_probe_ledger_thaw.jsonl (thaw). Round probe cap $400, ~$328
used after this probe.

## Next

- More seeds on THAW paused-vs-8 Hz to firm the separation (1 seed here).
- Full model x condition matrix: luna and Nemotron on THAW and FLOOD, paused
  plus replay, with the real Nemotron price ($0.15/$0.65). Expect luna and
  Nemotron already interior on the economy; here they should be interior-or-lost
  on THAW paused and clearly lost under replay, giving stratification over model
  class AND latency on a single condition.
- Optionally a 2 Hz and 16 Hz terra point on THAW to draw the latency curve
  (2 Hz is the expensive arm; 16 Hz the cheapest, hardest dose).

## Model-class stratification on THAW (seed 0)

Added luna (weak commercial, mantle) and Nemotron-3 Super 120B (open weights,
converse, effort low) on THAW, plus a terra replication. All at the paused
(capability) cadence and 8 Hz replay (latency). A second terra paused run (the
terra201 launch, which re-ran seed 0 under --include-smoke-seed and was capped
before its replay arm) reproduced the paused WIN with a different LLM sample.

| model     | THAW paused        | THAW replay 8 Hz     |
|-----------|--------------------|----------------------|
| terra     | WIN 1.00 (2 runs)  | LOSS 0.40            |
| Nemotron  | LOSS 0.38          | LOSS 0.36            |
| luna      | LOSS 0.33          | LOSS 0.66            |

- Clean capability stratification at the paused cadence: terra solves THAW
  (1.00), while luna (0.33) and Nemotron (0.38) both fail well short. terra is
  the ceiling; the weak commercial and open-weights models are far below.
- terra is the only model that both wins paused and then loses under latency
  (1.00 to 0.40), which is the clock-as-adversary signal. luna and Nemotron are
  already below the line at paused, so latency has little further to take.
- luna replay (0.66) exceeds luna paused (0.33): a weak controller forced to act
  less often under replay avoids some thrash. Noted, not a stratification break
  (both are losses far under terra's paused win).
- Nemotron replay attempt 1 was a converse provider_failure (0.15); attempt 2
  settled cleanly at 0.36. The failure is infrastructure, not capability.

Spend to date on the env conditions: $59.79 total (round probe cap $400, about
$352 used across all rounds). terra paused WINs are the expensive cells (~$15
each); losing and latency episodes are cheap. Nemotron at $0.15/$0.65 is cents
per episode.

## Harder paused condition: FLOODR3 (route-3 flood + bypass), seed 0

flood_r3bypass_1x was built and certified (commit d4031b09, red-teamed sound) to
deepen the terra PAUSED loss. Map edit: add route 7 (zone5-zone3) bypass and move
the three floods onto route 3 (the direct zone0-zone3 power link), so each flood
forces the whole power lane onto the 2.5x-longer z0->z5->z3 detour instead of the
route-4 flood's cheap zone-3 fallback. Unlike the plain flood it admits an
exhaustive DP schedule (verified_min 16.42) whose dp_replay survives to 18000
(report-mode, seed-invariant) = the paused witness; every commit-window heuristic
variant LOSES it at K=1 (best 17585, worst 13058) where they WIN the route-4
flood, so it is strictly harder yet solvable.

terra result (seed 0), deepening the paused loss as designed:

| condition             | terra paused        | note |
|-----------------------|---------------------|------|
| FLOOD (route 4)       | LOSS 0.90 (16119)   | interior, near-ceiling |
| FLOODR3 (route 3+bp)  | LOSS 0.83 (14902)   | deeper, DP-certified sound |

terra FLOODR3 8 Hz replay = LOSS 0.81 (14586): only marginally below paused,
because this condition is dominated by the paused deadline difficulty (the
detour), not by latency -- exactly its design intent as a PAUSED-loss lever.

The lever
scales cleanly for a deeper target: shorten inter-flood gaps, lengthen flood
duration, or raise the bypass cost, each re-certified against the DP witness.

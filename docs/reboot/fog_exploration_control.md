# Fog source reporting versus independent exploration

The earlier fogged source task compared a reporting scout with a receiver that
waited and then made a fixed guess. It did not test whether the receiver could
find the source itself. In a two-seed development probe, a receiver that
visited zone 1 and then zone 2 without messaging completed all eight cases
under the two recorded timing pools. It delivered earlier than the reporting
team in all eight. These are tuning cases, not an independent estimate or a
model result.

Freeze seeds 5201 through 5230, both source locations, and the recorded
separate-controller Luna and Sol timing pools. The 240 free episodes compare
the existing truthful-report team with a silent scout and receiver that starts
exploring immediately. Both use the same world, task, public tool interface,
seed and per-seat sampled-delay rule. The exploratory policy visits the two
candidate zones in a fixed order, gathers only after its own public sighting,
and returns to process and deliver. When switching between sites it returns
through the outpost, even though the map has a direct route. It does not use
the scout's private view or a message. The reporting receiver waits for the
scout, so this comparison tests complete strategies with different action
timing; it does not isolate the intrinsic cost or value of sending a message.

Report mission wins per source location and team, the paired win difference
for each timing pool, and the median paired difference in delivery ticks for
pairs where both teams win. A negative time difference means exploration
finished earlier. Do not generalize that conditional time result to failed
missions. Validate matching prompts and receiver initial views across all four
arms, and matching initial views across hidden source locations within each
policy. The scout's first view can legitimately differ across policies if the
explorer has already moved. Require the truthful team's observed report and
uptake for each win, no messages from the explorer team, the explorer's own
sighting before gathering, and action, score and metrics replay for every
case. Invalid or censored episodes make the diagnostic incomplete; do not
replace them. This comparison cannot admit a model campaign or establish why
historical fogged model runs succeeded or failed.

The [fresh-seed diagnostic](../../rebuttal/runs/arxiv_fog_exploration_screen_20261104/RESULTS.md)
completed and passed its independent replay and evidence checks. Both teams
won every case; the exploring team delivered earlier in the paired median.

Run locally with a committed producer and matching simulator:

```sh
.venv/bin/python tools/experiments/fog_exploration_control.py \
  --out-dir target/fog-exploration --sim-binary target/release/thaw-sim --plan-only
.venv/bin/python tools/experiments/fog_exploration_control.py \
  --out-dir target/fog-exploration --sim-binary target/release/thaw-sim --workers 4
```

This is local research work, not a CI validation run. The Sol delay pool is an
allowance-censored historical prefix. New paid model calls require their own
authorization.

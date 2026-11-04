# Flooded-waypoint recovery calibration

In `episodes/flood_recovery_supply_dev.toml`, one scientist must bring a
HeatCell from the only geothermal vent to the outpost. The scientist leaves
for a junction before a flood isolates its planned waypoint at tick 120. A
second path reaches the same vent. The matching control removes only the flood
schedule. The scientist attempts the original waypoint from the junction at or
after tick 140. The recovery policy uses the failed move to command the vent;
the simulator's pathfinder chooses the alternate route. The fixed policy does
not recover after a refusal, and the passive policy does no work. This tests
recognition and recovery from a failed waypoint, not controller pathfinding.
A route that closes while occupied can strand a scientist until it reopens;
this task keeps the scientist at the junction when the flood arrives.

Development seeds 42 and 43 completed with the fake model-tool interface and
both historical delay pools; seed 43 also exercised the passive control. Every
development episode replayed. These seeds are excluded from the screen.

## Frozen screen

- Use seeds 7301 through 7330 under each of the Luna-derived and Sol-derived
  per-agent sampled-delay pools, with the scenario seed also used for sampling
  and eight charged ticks per second. Run flood and no-flood worlds with the
  recovery, fixed and passive policies: 360 episodes total. The historical Sol
  pool is an allowance-censored prefix; the pools do not separate provider,
  network and reasoning time.
- Freeze the simulator SHA-256 at
  `ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`
  and the episode SHA-256 at
  `d3c1bb7d1833f914c862b820206938debf3234b8f7bb8605af3c6c03d1d64faa`.
  The runner checks both pool hashes. Every arm for each seed and pool must
  have matching prompts and first observations before the flood.
- The primary outcome is mission win. Per paired seed calculate
  `(recovery - fixed) with flood - (recovery - fixed) without flood`.
  Require at least 27/30 wins for recovery in each world and fixed without
  flood, at most 3/30 wins for passive in each world, mean interaction at least
  0.5, and a positive lower bound of the 95% paired percentile bootstrap
  interval in each pool. Use 2,000 resamples and seed 17301. If all effects
  match, report the empirical point interval and its inability to quantify
  unseen-seed uncertainty. A half-mission difference is a consequential
  minimum for this short task, not a guarantee of model precision.
- Each episode needs a terminal result and a fresh command-schedule and score
  replay. Missing or invalid evidence is **incomplete**. A complete screen
  that misses any gate is **gated out** and cannot proceed to model
  confirmation. At most one documented redesign may use new seeds. Passing
  this free scripted screen does not itself admit model confirmation.

No hosted model calls are made. A separate model pilot must specify its cells,
precision, costs and authorization.

The [completed scripted screen](../../rebuttal/runs/arxiv_flood_recovery_screen_20261104/RESULTS.md)
passed both timing-pool gates; model confirmation remains closed.

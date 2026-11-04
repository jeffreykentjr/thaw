# Flooded-route supply calibration

This is a preregistered free scripted calibration, not model confirmation. In
`episodes/flood_route_supply_dev.toml`, one scientist and the outpost start at
a junction with two equally distant geothermal vents. A scheduled flood closes
the preferred vent's only route at tick 120 through the tick-600 deadline; the
other route stays open. The matched control removes only the flood schedule.
The team must process and deliver a HeatCell. This task selects an alternate
source; it does not test a detour to the same destination or flood recovery.

Development seeds 42 and 43 showed a completing model-tool route and a contrast
under both historical sampled-delay pools. Those seeds are excluded from the
screen. The [development probe](../../rebuttal/runs/arxiv_flood_route_probe_20261104/RESULTS.md)
records its inputs and limits.

## Frozen screen

- Use seeds 7201 through 7230, with the scenario seed also used as the sampled
  latency seed. Use the Luna-derived and Sol-derived per-agent pools from
  `repel-current-20261104`, separately, and charge eight ticks per second. The
  pools were collected under historical inputs; the Sol pool is an
  allowance-censored prefix and neither pool separates provider queueing,
  network and reasoning time.
- Freeze the simulator SHA-256 at
  `ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`
  and the episode config SHA-256 at
  `b21e81abc496366d28bf369a0258fceb828838edf46ba5644f23773fd990e156`.
  The source pool hashes are in the development probe record; the screen
  refuses a different simulator, config or source pool.
- For each seed and pool, run both worlds with two filtered-observation
  policies. Both wait until tick 140. The route-aware policy chooses the
  alternate vent if the preferred route is visibly closed; the fixed policy
  chooses the preferred vent and does not replan after a refusal. Both then
  use offered gather, process and deposit actions. All four arms must have
  matching prompts and first observations before tick 120.
- The primary outcome is the simulator's binary mission win. For each paired
  seed calculate `(aware - fixed) with flood - (aware - fixed) without flood`.
  Require at least 27 of 30 wins for the aware policy in each world and the
  fixed policy without flood. The mean paired interaction must be at least 0.5
  and the lower bound of its 95% paired-seed percentile bootstrap interval must
  exceed zero in each timing pool. Use 2,000 bootstrap resamples and seed
  17201. For identical paired effects, report the empirical point interval and
  explicitly state that it does not quantify unseen-seed uncertainty.
- A half-mission success difference is a substantive minimum for this small
  route-choice task. A prospective 30-per-arm model pilot would target a
  per-world win-rate difference interval no wider than about 0.25 on either
  side in the illustrative 0.75-versus-0.25 case. This approximation does not
  guarantee that precision for the interaction. The actual interval must be
  reported, and model cells, precision and spend require a separate proposal
  and authorization.
- Every one of the 240 episodes must have a terminal result, the expected
  instrument and a fresh successful command-schedule and score replay. An
  instrument failure, missing cell, first view after the flood, unmatched view
  or replay failure makes the screen incomplete. A complete screen that
  misses any gate is **gated out** and may not proceed to model confirmation.
  At most one documented redesign may use new seeds. Passing this scripted
  screen alone does not admit model confirmation.

The fixed policy is deliberately simple and does not replan after a refused
move. The screen tests route-aware source selection against that control, not
whether models infer flood dynamics or whether all alternative policies fail.
There are no hosted model calls or model costs.

The [completed scripted screen](../../rebuttal/runs/arxiv_flood_route_screen_20261104/RESULTS.md)
passed both timing-pool gates; model confirmation remains closed.

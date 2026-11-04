# Forager pressure on carrier-restored supply

This is a preregistered free scripted calibration, not model confirmation. The
candidate `episodes/forager_carrier_supply_dev.toml` starts one scientist next
to an empty Xenoflora patch, with a blocked route to a stocked patch. A seed
carrier and an authored forager arrive at tick 120. The carrier replenishes the
accessible patch; the forager consumes it. The paired control removes only the
forager schedule entry. The scientist must process and deliver a FilterCompound
by tick 600.

The [completed screen](../../rebuttal/runs/arxiv_forager_carrier_screen_20261104/RESULTS.md)
passed both scripted gates and replayed all 240 episodes. Model confirmation
remains closed.

Development seeds 42 and 43 showed that the patch appears and later depletes,
and that the contrast below is feasible with the two historical sampled-delay
pools. Those seeds are excluded from this screen. The [development probe](../../rebuttal/runs/arxiv_forager_carrier_probe_20261104/RESULTS.md)
records its policy, inputs and limits. The no-carrier comparison belongs to the
separate [carrier supply check](seed_carrier.md#a-consequential-supply-mission).

## Frozen screen

- Use seeds 7101 through 7130, with the scenario seed also used as the sampled
  latency seed. Use both the Luna-derived and Sol-derived per-agent pools from
  `repel-current-20261104`, separately. Charge eight ticks per second. The
  pools were measured under historical inputs; the Sol pool is an
  allowance-censored prefix and neither pool separates provider queueing,
  network and reasoning time.
- Freeze the simulator SHA-256 at
  `ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`
  and the episode config SHA-256 at
  `2f2b5d3f0dc2a2169c24d01521a27a126f786b26f893843a0700e85e7342c200`.
  The source pool hashes are in the development probe record; the screen
  refuses a different simulator, config or source pool.
- For each seed and pool, run the forager and no-forager worlds with two
  filtered-observation policies. The prompt policy observes and gathers as soon
  as a Xenoflora offer appears, then processes and deposits using actual offers.
  The delayed policy follows the same rule after tick 400. Both otherwise
  observe. They see the same instructions and first observation before tick 120.
- The primary outcome is the simulator's binary mission win. For each paired
  seed calculate `(prompt - delayed) with forager - (prompt - delayed) without
  forager`. Require at least 27 of 30 wins for the prompt policy in each world
  and the delayed policy without the forager. The mean paired interaction must
  be at least 0.5 and the lower bound of its 95% paired-seed percentile
  bootstrap interval must exceed zero in each timing pool. Use 2,000 bootstrap
  resamples and seed 17101. For identical paired effects, report the empirical
  point interval and explicitly state that it does not quantify unseen-seed
  uncertainty.
- A half-mission success difference is a substantive minimum for this small
  timed task. A prospective 30-per-arm model pilot would target a per-world
  win-rate difference interval no wider than about 0.25 on either side in the
  illustrative 0.75-versus-0.25 case. That approximation is not a precision
  guarantee for the interaction, and the actual interval must be reported.
  Model cells, precision and spend require a separate proposal and authorization.
- Every one of the 240 episodes must have a terminal result, the expected
  instrument and matching first prompt and observation before tick 120, and a
  fresh successful command-schedule and score replay. An instrument failure,
  missing cell or replay failure makes the screen incomplete; it is not a
  failed difficulty gate. A complete screen that misses any gate is **gated
  out** and may not proceed to model confirmation. At most one documented
  redesign may use new seeds. Passing this scripted screen alone does not admit
  model confirmation.

The delayed policy is a deliberately simple fixed-timing alternative. This
screen tests whether a forager creates a consequential supply window for these
policies, not whether models reason about ecology or whether no stronger fixed
schedule can solve the task. There are no hosted model calls or model costs.

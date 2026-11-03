# Pollution cleanup and delivery candidate

The fresh reference screen and retained failed attempt are summarized in
[RESULTS.md](RESULTS.md).

Two matched missions require delivery of one HeatCell while the outpost remains
intact for 1,000 ticks. The geothermal gather needed for the HeatCell creates
local extraction pollution, which increases the outpost biofilter drain.
One scripted scientist performs the production; a second either watches the
public local pollution reading and gathers xenoflora to clean a substantial
spill, or leaves it alone. The production scientist retries an unsuccessful
gather and the cleanup reference only acts on a visible local reading.

Both worlds enable the same pollution interface and differ only in pollution
per geothermal gather: 0.25 in the large-spill world and 0.000001 in the
tiny-spill control. The control is not literally pollution-free; the tiny
residual keeps the visible interface and rules enabled in both worlds while
making the added biofilter drain negligible for this task. Both scientists
start at the outpost, with initially empty inventories. Delivery requires the
production step, so simply waiting cannot complete the mission.

A free eight-cell development probe used seed 9005 and sampler seed 16005
under each of the two historical per-agent timing pools. Both teams delivered and survived with the
tiny spill; the cleanup team delivered and survived the large spill; the idle
team delivered but the outpost failed under the large spill. All eight runs
replayed, and initial seat views and prompt hashes matched across worlds and
references within each timing pool. These probes select a candidate only. The
[local full-episode proof](../../../tools/experiments/test_pollution_cleanup_winnability.py)
checks legal offered commands, public pollution before and after cleanup,
delivery, the outcome and exact replay. It is local-only and excluded from CI.
The Sol timing pool comes from an allowance-censored prefix and is not a
full-episode latency distribution.

The first 240-episode screen used seeds 6101 through 6130. It is incomplete:
in five matched seed and timing-pool sets, the cleaner's first observation
arrived after production created the spill, so the predeclared requirement for
identical first views failed. The recorded actions and outcomes are retained;
they do not pass the reference gate. The corrected scripted producer waits
until tick 200 before gathering, allowing both seats to see the starting world.
The check still rejects a first view that differs; the wait is not a guarantee
under every possible latency distribution.

The outpost starts at integrity 10 with a biofilter buffer of 2 and zero base
drain. These deliberately tight settings make the cleanup consequential; they
are not calibrated difficulty for the rest of the game.

For the fresh evaluation freeze seeds 6201 through 6230, both timing pools, both
spill magnitudes and both references on every seed. Use the same public tool
surface, team command budget and 1,000-tick mission. Give every controller the
same [public task brief](../../../docs/reboot/pollution_cleanup_task_brief.txt),
which explains the causal rule but does not reveal the spill magnitude. The
brief is a new input contract and the development probes above did not use it. The primary outcome is
survival ticks; the paired interaction is (cleanup large minus idle large)
minus (cleanup tiny minus idle tiny). Require all episodes complete and
uncensored with exact replay, at least 90% wins for cleanup-large,
cleanup-tiny and idle-tiny, a mean interaction of at least 100 ticks, and a
positive lower bound of a 95% paired-seed bootstrap interval. Identical paired
effects yield a point interval that does not quantify unseen-seed uncertainty.
Every large-spill cleanup episode must show the cleaner observing pollution
before gathering xenoflora and observing a reduction after; every idle-large
episode must show the spill remains. The production and delivery actions must
occur in both references. Missing or invalid episodes make the screen
incomplete; failure gates that condition out of model work.

One hundred ticks is ten percent of the mission. A conservative
distribution-free 95% interval with half-width 100 for an interaction bounded
by -2,000 and 2,000 ticks requires 2,952 independent paired seeds by
Hoeffding's inequality. This is a prospective worst-case precision bound, not
an authorization or a claim of precision for the reference screen. Any model
study needs its own frozen design, measured and matched sampled clocks, and
team token and dollar accounting. No paid calls or model confirmation are
authorized by this candidate.

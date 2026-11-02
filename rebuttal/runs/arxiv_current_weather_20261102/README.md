# Current-interface route weather calibration

This free screen repeats the already selected Level 0 route-weather task with
the current simulator and corrected model-facing instructions and observations.
The weather-aware and static public-input policies, matched on/off worlds,
clock rate, stopping rules and prior practical-effect gate are unchanged.
This is a compatibility replication, not a new task redesign or model result.

Use the independently verified historical Luna and Sol per-scientist timing
pools. Their original simulator verifies their own recorded commands. A
separate current simulator executes and replays the new episodes. The old
sources describe the earlier model context; their sampled delays do not
establish the latency distribution of the revised model instructions.

For each source, run both policies in each world on world seeds 1201 through
1230, with independent sampler seeds equal to world seed plus 4000. This gives
240 episodes at eight ticks per sampled second. Seed 9001 is reserved for a
short instrument rehearsal and separate full development playthroughs; neither
belongs in the evaluation. All calls use the fake provider and cost zero.

The primary outcome is the paired policy-by-weather survival interaction,
in ticks: (aware on minus static on) minus (aware off minus static off).
For each source require an uncensored complete screen, median survival of at
least 16200 ticks and at least one win for aware-on, aware-off and static-off,
and a mean interaction of at least 1800 ticks with a positive lower bound from
the existing 2000-resample, seed-10301 paired bootstrap. When every paired
contrast is identical, the bootstrap bound is that common value and the
degenerate interval is omitted from the report. Report the actual
first route choices, observed slow-route exposure, power deposits, and team
and scientist command cadence. Zero synthetic team cost is labeled as such.

Passing establishes this scripted contrast for these conditions, not model
performance or the revised models' actual latency. A failed or incomplete
screen does not open model runs. There is no further task redesign in this
replication. Model confirmation requires its own matched timing controls,
precision plan and authorized budget.

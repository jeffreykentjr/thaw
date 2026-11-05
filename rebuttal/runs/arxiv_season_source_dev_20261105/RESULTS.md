# Seasonal source selection: development controls

This free development probe tested whether a scientist can use its current
visible resource estimates to choose between two sources whose recovery
schedules differ. Both sources start empty and dormant. In the unequal world,
one begins recovering at tick 120 while the other remains dormant until after
the 400-tick deadline. The equal control gives both the earlier recovery
schedule. A mirrored unequal world swaps the dormant source. The exposed model
tool observations include current resource estimates and effective rates, but
the optional world-detail fields carrying the future seasonal schedules are
off. The controller therefore reacts to visible stock; this is not a test of
predicting a seasonal cycle.

The first probe used seeds 42 and 43 and a shorter 200-tick dormant period for
the delayed source. The stock-aware and fixed-source scripts won all 16
episodes. The [longer-dormancy probe](long_dormancy.json) used seeds 44 and 45:
the stock-aware script and both scripts in the equal control won in both
timing pools, while the fixed-source script was partial in all four unequal
worlds. That contrast alone is against a controller that never changes its
source after finding it empty.

A stronger follow-up used seeds 46 and 47, both recorded timing pools, three
worlds and four policies, for 48 episodes. The stock-aware script selected a
source from the visible quantities. Two fixed scripts each chose one source.
The retry script initially chose source 1, but switched to source 2 after
arriving at an empty source. All stock-aware and retry episodes won. Each
fixed policy won when its source recovered early and was partial when its
source stayed dormant. All four policies won in the equal control. See the
[individual results](strong_controls.json). The stronger retry control shows
that early source selection is not necessary for mission success in this
short-travel sample, so the fixed-source contrast is insufficient to admit a
seasonal reasoning benchmark.

Two further probes moved the sources farther away, reduced movement energy cost
and increased sight range to keep both sources visible. In the first, with
seeds 48 and 49, the stock-aware policy won all cells; a retry starting at the
dormant source was partial in 2/2 Luna and 1/2 Sol cells. A second probe on
seeds 50 and 51 mirrored the retry policy as well as the dormant source. The
stock-aware policy again won every cell; a retry starting at the dormant source
was partial in 4/4 Luna cells but won all 4/4 Sol cells. These are small
development samples, so the larger travel separation has not established a
stable practical effect across the two timing pools. The [travel-cost](travel_cost.json)
and [mirrored-retry](mirrored_retry.json) rows retain all 84 cells.

All 164 episodes had the same initial prompt and first observation within each
seed and timing pool, before the recovery schedules diverged. Every recorded
action schedule and score passed replay. Running the saved strong-control
script again reproduced all 48 results and recorded actions exactly. This is a
small exploratory sample,
not a predeclared gate, held-out evaluation or model result. The Sol timing
pool is an allowance-censored historical prefix. No hosted model calls were
made.

The source checkout was `ffacdacd9`; the release simulator SHA-256 was
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
The [first](initial.py), [longer-dormancy](long_dormancy.py),
[strong-control](strong_controls.py), [travel-cost](travel_cost.py) and
[mirrored-retry](mirrored_retry.py) scripts generate their configs and save
traces locally. The copies resolve the checkout root from their own location;
the episode logic is the same as the development producers. With the matching
simulator selected by `THAW_SIM_BINARY`, restore the Luna and Sol timing-pool
JSON files under `target/fog-exploration-archive-restored/arxiv_fog_exploration_screen_20261104/data/sources/`
from the [fog archive](../../../docs/reboot/run_archive.md), then run a script
with `.venv/bin/python`. Each requires a new output directory under `target/`.

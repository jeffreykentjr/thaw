# Seasonal harvest-cost development probe

A free follow-up to the [earlier seasonal probes](../arxiv_season_supply_dev_20261104/RESULTS.md)
tested whether making harvest work more costly would distinguish waiting for
visible stock from gathering immediately. It used seeds 9012 and 9013, both
recorded per-scientist timing pools, seasonal and matched flat-growth worlds,
and the same two scripted policies. Gather duration was 35 ticks; seasons
lasted 80 ticks each and the deadline was 300 ticks. Every one of the 16
policy, world, timing and seed cells won. All action, score and metrics replays
passed. The [individual rows](rows.jsonl) and [producer](run.py) retain the
inputs and outcomes.

This exploratory sample did not separate the policies by mission success.
It is not a preregistered calibration, model result or evidence of seasonal
reasoning. The Sol timing pool is an allowance-censored historical prefix.
No hosted model calls were made. The source checkout was `cc5315002`, and the
release simulator SHA-256 was
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.

In a fresh checkout, copy `run.py` to
`target/season-harvest-cost-dev-20261105.py` and the earlier
[scripted fake-provider policy](../arxiv_season_supply_dev_20261104/season-supply-probe-agent.py)
to `target/season-supply-probe-agent.py`. With the matching release simulator
at the producer's named path and a new output directory, run
`PYTHONPATH=. .venv/bin/python target/season-harvest-cost-dev-20261105.py`.

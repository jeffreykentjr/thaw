# Development playthroughs before evaluation

The first full authoring test used the four unmodified weather-supply configs,
the weather-aware script, world seed 9009, sampler seed 13009, a fixed development
pool of 1000 ms, eight charged ticks per second and a 20000-decision team cap.
It used the fake provider, zero model calls/dollars and synthetic token counts.
This is a physical playthrough witness, not calibration under either hosted
timing pool. It is outside the 240-cell evaluation denominator.

Command, from the weather-supply checkout:

```sh
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/experiments/test_weather_supply_winnability.py
```

The test failed in 76.46 seconds. Both weather-off configs and the easier
weather-on config won at tick 18000. The initial weather-on config lost at
tick 10878. All four saved command/score/metric replays passed. The raw original
traces, logs, metrics, pools, replays and exact development source copies remain
unchanged under `development_winnability_failed/`, excluded from evaluation and
scheduled for the closed batch's private archive. These sources were uncommitted
development code based on `9922f9b0cef5526343c047d747f9e677c6b2e092`; that base
alone does not reproduce the failed code, so the source copies are retained.
The debug simulator SHA-256 is
`bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.

The route code priced a destination at the higher-quality site, but its shared
gather-first rule harvested at an intermediate site. The retained initial-on
trace confirms repeated lower-quality crystal batches and power exhaustion.
A pure regression reproduces the destination mismatch without a simulator.
The correction applies the same outpost-based destination criterion at
intermediate hops in both new variants. Their only difference remains use of
currently visible route speeds. Existing raw-batch, energy, processing and
deposit guards remain shared; the original direct-routing policies keep their
previous behavior. No weather strength, window, route, base demand, delay pool,
clock rate, effect threshold or evaluation seed changed.

This correction precedes producer freeze and independent pre-run review.
The failed development witness is not relabeled as a passed task or pooled
with later evidence. The unchanged four-world test was repeated after the
destination correction, using the same binary, development seeds, constant
delay and limits. All four replays again passed. Both controls and easier
weather-on again won at tick 18000; initial weather-on lost at tick 11366. The
second test failed in 77.97 seconds and its complete raw files and exact policy
sources are retained separately under `development_winnability_repaired/`.
The correction makes the higher-quality destination actually reached but does
not establish holding in the tight weather world. No further policy change is
made from these outcomes.

The automated acceptance now separates engineering feasibility from scientific
admission: full playthrough tests require completion of both controls and the
easier weather world, with exact replay; short actual-tool tests check all
four candidates' route inputs, first hops and capped snapshots. The initial
weather-on candidate has no completing reference yet. It remains in every cell
of the declared initial calibration, which may validly fail its holding gate.
CI does not require that scientific hypothesis to pass or enforce its observed
loss tick. No authored mission or benchmark admission is claimed for that
candidate. The split completing-reference test then passed in 76.70 seconds,
with exit code zero, using the same debug binary and 1000 ms development pool.
Its three full episodes cover both unchanged controls and the easier weather
profile. The separate short suite covers the actual public inputs and capped
snapshot replay for all four candidates. Initial and conditional evaluation
remain unlaunched.

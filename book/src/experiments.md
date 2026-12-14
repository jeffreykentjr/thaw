# Watch and measure a team

A station can survive a visiting leviathan because the crew drove it off together, or because the crew worked elsewhere until it left. Decide which behavior you want to measure before comparing survival times.

## Watch a recording

After [setup](install.md), run a scripted team through a wildlife scenario. The quick start also builds release binaries. It replaces the previous recording for that scenario in the output folder.

```sh
.venv/bin/python scripts/quickstart.py
(cd thaw-viewer && cargo run --release -- --frames ../target/quickstart/test_viewer_fauna.thawrec)
```

Use the overview to find a moment when two scientists split up, then follow each one in turn. The spectator recording shows the world. To establish what a scientist actually knew, inspect that seat’s observations and delivered messages. A message sent to a teammate might never arrive.

This demonstration uses a script. The research comparisons in *Thaw: A Continuous-Time World for Cooperative AI Research* use separate runs. In the draft’s main outpost defense comparison, the GPT-6 Luna team survived every episode and repelled two of 20 leviathans. The single-scientist [Field emergency](missions.md#field-emergency) has different rules.

## Check the clock

Thaw can pause during decisions, advance the world in proportion to measured decision time, or use a delay drawn from a recorded pool. Sampling lets you vary waiting time independently of the current decision. In the draft’s fast supply experiment, each of the three models in the shared-pool comparison survived less of the episode with the longer delays.

Try the timing tools with synthetic responses. Pick a fresh output directory each time.

```sh
.venv/bin/python tools/experiments/check_headless_clock.py \
    --sim-binary target/debug/thaw-sim --out-dir target/clock-example
```

Open `target/clock-example/report.json`. It covers measured and sampled delays with one controller for the team and with a controller per scientist. Each case includes timing checks, a command trace path and a replay result. This short check tests how the simulator charges time. It cannot tell you how well a language model plays.

## Compare runs

Keep the simulator build, scenario, seed and controller fixed when varying the clock. Record the tick each command took effect. To repeat a run you need those ticks as well as the actions. Compare command gaps, the fraction of the episode survived, and the behavior that matters for your question. For a warning, count recipients who moved toward the reported site and teams that eventually drove the animal away separately.

To change just one decision, [branch from a snapshot](branches.md).

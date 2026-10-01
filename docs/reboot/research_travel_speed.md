# Research that makes travel faster

An opt-in research node can now improve how quickly scientists travel between
zones. The runnable example is
[`research_travel_speed_dev.toml`](../../episodes/research_travel_speed_dev.toml):
depositing a HeatCell commits `thermal_focus`, which also raises movement speed
by 50 percent.

The effect uses the existing research graph and action system. Add this effect
to a node's `effects` list:

```toml
[[tech_tree.nodes.effects]]
type = "movement_speed_multiplier"
multiplier = 1.5
```

The multiplier must be greater than 1 and at most 2. If multiple committed
nodes grant this effect, their multipliers combine up to a total of 2. The
simulator applies the bonus to each scientist's configured movement speed;
existing per-seat speed modifiers still apply, and exhaustion still halves
the resulting speed. The filtered seat view reports the current effective
speed as `own_movement_speed`, including after research is committed. Use that
value when estimating travel time.

Run the episode from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/research_travel_speed_dev.toml
```

This is a development example, not a benchmark task. A focused simulator test
commits the research, compares travel against the same episode without the
speed effect, and checks that a saved world continues identically after
restore.

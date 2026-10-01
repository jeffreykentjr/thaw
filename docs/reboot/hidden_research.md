# Hidden research outcomes

An opt-in research node can keep its benefit secret until the team commits to
it:

```toml
[[tech_tree.nodes]]
id = "thermal_focus"
prerequisites = ["survey"]
choice_group = "focus"
hide_effect_until_commit = true

[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"

[tech_tree.nodes.effect]
type = "drain_multiplier"
subsystem = "thermal"
multiplier = 0.5
```

The public research graph still shows the node, its prerequisites, its
commitment trigger, and its choice group. It marks the effect as hidden but
omits the effect details. After a successful deposit commits the node, every
scientist's observation includes its actual benefit in
`research_revealed_effects`. That list stays available after snapshot restore,
so a reconnecting controller can see what the team discovered. The existing
`research_unlocked` list and `tech_committed` event still report the choice.

Only an effect on a deposit-triggered node can be hidden. Start nodes cannot
hide an effect because they are already committed before play begins. A
visible effect remains public as before; omitting the option preserves current
episodes. The effect still changes the simulator when the node commits. This
is an information and commitment mechanic, not a new kind of research effect
or a general hidden-rule engine.

Try the existing thermal-versus-power choice with both outcomes hidden:

```sh
cargo run --bin thaw-sim -- --config episodes/hidden_research_dev.toml
```

To play the small example with the repository's scripted controller:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
  tools/baselines/heuristic_agent.py --config hidden_research_dev --seed 42 \
  --tick-rate 60 --no-realtime --synchronous --max-steps 12000 \
  --lane-assignment --priority runway --commit-window
```

The first successful HeatCell deposit commits the thermal branch and reveals
that it halves thermal drain. The alternative FuelRod deposit commits the
power branch and reveals that it halves power drain. The observation reports
effects for every committed hidden node, so the team sees a shared research
result even if a different scientist made the deposit.

The scientist registration is the player view and redacts hidden effects. The
spectator header retains the full graph as privileged scenario truth. This
first slice supports effects already available to research nodes; hidden
prerequisites, belief scoring, and custom research effects are outside its
scope.

# Research that improves ecosystem recovery

A tech node can now make xenoflora regrow faster after the node is unlocked by
depositing its configured research item:

```toml
[[tech_tree.nodes.effects]]
type = "xenoflora_regrowth_multiplier"
multiplier = 2.0
```

The plural `effects` list can combine this benefit with a node's older singular
`effect` field. Both forms accept the new effect. Its multiplier must be finite
and greater than 1, up to 4. Unlocked benefits multiply together, with the
total capped at 4. The benefit applies only to continuous xenoflora regrowth.
It composes with the existing season and local pollution rules:

```text
effective growth = base growth * season factor * pollution factor * research factor
```

Pollution can still suppress growth to zero; research cannot override it.
Ore and crystal recovery, fixed recovery pulses, pollution generation and
cleanup are unchanged. With no unlocked research benefit, existing rates stay
the same. A scientist sees the combined effective rate on visible xenoflora
nodes. The numeric action catalog reports each research node's configured
factor as `research_xenoflora_regrowth_multiplier`.

Run the short episode with:

```sh
cargo run --bin thaw-sim -- --config episodes/ecology_research_regrowth_dev.toml
```

Its FilterCompound branch unlocks the recovery benefit; its HeatCell branch
reduces thermal drain. The episode ends after 32 ticks and is a development
example, not an ecology certification or a balance claim.

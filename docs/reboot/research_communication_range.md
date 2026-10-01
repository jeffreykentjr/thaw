# Research that extends team radio

The team can choose a radio upgrade as part of an opt-in research tree. After
the required HeatCell is deposited at the outpost, the upgrade extends each
scientist's message range. Before the deposit, a teammate outside the normal
range is absent from `can_send_message.agents_in_comm_range`; afterward, that
teammate is offered and can receive a message. The same calculated range is
used for the offer and delivery, and the committed benefit survives snapshots.

## Configure the benefit

Add `communication_range_multiplier` to a node's `effect` or `effects` list:

```toml
[[tech_tree.nodes]]
id = "radio_focus"
prerequisites = ["survey"]

[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"

[tech_tree.nodes.effect]
type = "communication_range_multiplier"
multiplier = 1.75
```

The multiplier must be greater than 1 and no greater than 2. Multiple
committed radio effects multiply together, with their combined benefit capped
at 2. The result modifies `params.comm_base_range` together with existing
weather and pollution effects. The simulator's shortest-route range floor and
relay rules still apply, so the final distance may be bounded by those rules.
Radio research does not change message bandwidth or message costs.

When a research range benefit is active, the scientist's observation includes
`own_comm_range` in meters. The offered teammate list remains authoritative
for whom the scientist can contact. The new field is omitted when research
does not change the configured range, preserving the old observation shape.
OpenReward's readable text and JSON views show this value for the acting
scientist only; they continue to use the sim's filtered recipient list for
valid targets.

## Try the episode

`episodes/research_radio_range_dev.toml` is a short mission with two mutually
exclusive research branches. Depositing a HeatCell commits radio range and
travel speed; depositing a FuelRod commits lower power drain. Either branch
wins the mission. Its legal-action test starts from the unmodified episode,
gathers and processes cargo through offered actions, and commits a branch.

Run it with:

```sh
cargo run --bin thaw-sim -- --config episodes/research_radio_range_dev.toml
```

This is a development example, not a benchmark-admitted episode. It shows one
new research effect within the current fixed action and world model; it does
not let episode authors define new actions or communication protocols.

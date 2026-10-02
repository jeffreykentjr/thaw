# E2 first research tree slice

Status: draft implementation, 2026-09-27. `episodes/tech_choice_dev.toml`
is an opt-in development episode derived from `level0_1x`. Legacy episodes
have no `[tech_tree]` block and keep their existing action, snapshot and
witness behavior.

The versioned `tech_tree.schema_version = 1` data contains ordered `nodes`.
Each node has a stable `id`, a list of prerequisite node IDs, a `trigger`, an
optional `choice_group`, and an optional `effect`. The validator rejects
missing prerequisites, cycles, duplicate or malformed IDs, a start node with
prerequisites, a one-member choice group, and nonfinite or out-of-range drain
multipliers. Node order is the deterministic tie break if one deposit is
eligible for several nodes. Eligibility uses the set unlocked before that
deposit, so a single deposit cannot skip a prerequisite level. This graph
shape can be emitted by a future generator; generation, hidden rules and
belief scoring are outside this slice.

The sample graph grants `survey` at episode start. A successful deposit of a
HeatCell into the station commits `thermal_focus`; a FuelRod commits
`power_focus`. Both require `survey` and belong to the `focus` choice group.
The first successful deposit fixes that group for the episode. Failed,
spoiled, or depot deposits do not commit a node. In this example, the thermal
branch halves thermal drain, increases CryoCrystal gathered per action by 50
percent, and increases CryoCrystal recovery by 50 percent. The power branch
halves power drain and gives the same two benefits to geothermal ore. The sim sends a
`tech_committed` observation event with the chosen node. The committed state
is saved in world snapshots and restores into a fresh process. The versioned
static graph is included in opt-in registration `episode.tech_tree`; the
field is absent from legacy registration bytes.

The free focused witness runs the real fixed-tick sim, stocks one processed
item to isolate the choice, sends the existing Deposit action, checks that
the two branches cause different buffer trajectories, and checks exact
snapshot continuation:

```
cargo test -p thaw-sim tech_choice_deposit_witness --bin thaw-sim
```

An opt-in node can now use `effect = { type = "unlock_recipe", recipe_id =
"geothermal_ore_to_fuel_rod" }` when `params.geothermal_fuel_recipe = true`.
The ID must name an existing nondefault geothermal recipe. Until that node
commits, the fuel recipe is absent from each scientist's filtered
`can_process.recipes`, and an explicit Process request for it fails. The
ordinary heat-cell recipe remains available. The free
`tech_commit_unlocks_fuel_recipe_and_restores_processing` test adds a node
after `thermal_focus`, commits it with a second HeatCell deposit, processes
FuelRod, and compares a snapshot continuation. The original sample episode
and graph are unchanged.

A separate free scripted path check starts with an empty inventory and uses
the existing heuristic controller to gather, process and deposit from the
opt-in episode. On seed 42 it reaches the 3,000-tick endurance horizon and
wins, with the first processed deposit at tick 571:

```
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
    tools/baselines/heuristic_agent.py --config tech_choice_dev --seed 42 \
    --tick-rate 60 --no-realtime --synchronous --max-steps 12000 \
    --lane-assignment --priority runway --commit-window
```

This is a first research commitment mechanism, not a certified task or a
general science system. It supports start and successful station deposit
triggers, drain multipliers, and this one recipe unlock. Agents learn the
graph from registration; dynamic rule discovery, research goals beyond node
completion, other item unlocks, and generator solvability proofs remain open.

Scenario mode can now require an opt-in set of deposit-triggered research nodes
with `complete_research`. The loader rejects an absent graph, unknown or
duplicate goals, start-only goals, and goals that require incompatible choice
branches. The criterion appears in registration and is scored at the scenario
deadline. Opt-in seat observations carry the persistent team-public
`research_unlocked` list so a controller can resume after a snapshot without
reconstructing past `tech_committed` events. Legacy episode observations are
unchanged.

Scenario mode also accepts `complete_any_research` with two or more distinct,
non-start nodes. Each alternative must be individually reachable in the
research graph; the terminal score passes when at least one is committed. This
lets a choice group contain mutually exclusive winning branches. Registration
and terminal `scenario_results` expose the alternatives and chosen node.

## Combine benefits on a research branch

A node may retain its original single `effect` field or use `effects` to grant
several benefits together. For example, a research choice can both lower
thermal drain and unlock another processing recipe:

```toml
[[tech_tree.nodes]]
id = "thermal_focus"
prerequisites = ["survey"]
choice_group = "focus"

[tech_tree.nodes.trigger]
type = "station_deposit"
item = "heat_cell"

[[tech_tree.nodes.effects]]
type = "drain_multiplier"
subsystem = "thermal"
multiplier = 0.5

[[tech_tree.nodes.effects]]
type = "unlock_recipe"
recipe_id = "geothermal_ore_to_fuel_rod"
```

All benefits on a node take effect when that node commits. The single `effect`
field remains supported for existing episode files. These examples expand
development-tree behavior but do not make this graph benchmark-admitted.

## Increase raw goods gathered per action

A research node can increase the amount of one configured raw resource taken
from its site each time Gather completes:

```toml
[[tech_tree.nodes.effects]]
type = "gather_yield_multiplier"
resource_type = "cryo_crystal"
multiplier = 1.5
```

The multiplier must be greater than 1 and no greater than 2. It changes both
the amount removed from the resource site and the amount placed in inventory.
The episode must configure at least one site of that resource type. The bonus
starts only after its node commits and stacks with other committed bonuses up
to 2. A larger haul also uses up a finite site faster. This does not change
Gather duration, energy cost, raw quality, or the stack-size limit.

The [`tech_choice_dev.toml`](../../episodes/tech_choice_dev.toml) example
offers one raw-resource bonus on each mutually exclusive research branch. It is
an endurance mechanic demo without a mission objective. Run the focused
simulator check with:

```
cargo test -p thaw-sim committed_research_increases_gathered_raw_amount_for_its_resource --lib
```

## Improve recovery of a selected resource

A research node can also change how quickly one configured resource site
recovers:

```toml
[[tech_tree.nodes.effects]]
type = "resource_regrowth_multiplier"
resource_type = "cryo_crystal"
multiplier = 1.5
```

The resource ID must have at least one site in the episode. The multiplier must
be greater than 1 and at most 4; matching committed benefits stack up to 4.
Recovery still follows the site's season, local pollution, and active weather
rules. This effect applies to raw built-in and registered custom resources.
Each visible resource reports its effective `regen_rate`, so clients can show
the rate the simulator actually uses without rebuilding the modifiers.

The [research choice example](../../episodes/tech_choice_dev.toml) improves
CryoCrystal recovery on its thermal branch and geothermal ore recovery on its
power branch. The lower-rate base resource keeps the two choices tied to the
episode's selected field site rather than changing every site.

## Change how a resource spreads

A research node can scale colonization from sites configured with
`[resources.spread]`:

```toml
[[tech_tree.nodes.effects]]
type = "resource_spread_multiplier"
resource_type = "xenoflora_sample"
multiplier = 2.0
```

The episode must have at least one spread-enabled site of that resource. A
committed effect multiplies each seasonal spread amount; stacked effects cap
at four, and zero pauses that resource's spread. This does not bypass the
site's interval, source threshold, route, access, or stock-cap rules.

The [research and colony example](../../episodes/research_colony_spread_dev.toml)
offers two deposit-triggered research choices with different dispersal rates.
It is a free-play mechanic demo with no victory objective. The
[colony-spread guide](resource_colony_spread.md#let-a-research-choice-change-dispersal)
covers the full set of spread rules.

## Change team radio range

An opt-in research node can include
`{ type = "communication_range_multiplier", multiplier = 1.75 }` in its
`effect` or `effects` list. The value must be greater than 1 and at most 2;
committed radio multipliers stack up to a combined cap of 2. The simulator uses
the result in both `can_send_message.agents_in_comm_range` and message
delivery. A scientist's observation reports the active `own_comm_range` in
meters while this benefit is active. The
[radio research guide](research_communication_range.md) explains the bounds
and its [runnable episode](../../episodes/research_radio_range_dev.toml).

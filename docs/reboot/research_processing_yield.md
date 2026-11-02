# Research that improves processing output

Research can now increase the output yield of one named built-in processing
recipe. This gives a team an economy choice: research can improve station
reserves, help restore local wildlife, or make a selected production route
more efficient.

## How the example works

Run `episodes/processing_yield_research_dev.toml`. It is a mechanic demo with no
mission victory objective. The required raw materials are available at the station,
and the 3000-tick episode leaves room to try the recipes. With fresh crystal
of quality 1, the filter recipe produces two units before research and three
afterward.

Depositing a HeatCell commits the `thermal_focus` research choice. That choice
keeps its existing thermal
drain reduction and also increases the output yield of
`cryo_crystal_to_filter_compound` by 50 percent. The bonus does not change the
FuelRod recipe or apply before the choice is committed.

The process still uses the recipe's normal input quality and yield calculation.
Research multiplies the recipe yield factor before the simulator rounds the
result to whole items. The maximum factor from stacked yield research is four
times the recipe's configured factor.

## Configuration

Add a `recipe_yield_multiplier` effect to a node's `effect` or `effects` list:

```toml
[[tech_tree.nodes.effects]]
type = "recipe_yield_multiplier"
recipe_id = "cryo_crystal_to_filter_compound"
multiplier = 1.5
```

The multiplier must be greater than 1 and at most 2 for each effect. The recipe
ID must exist in the built-in processing catalog. Multiple unlocked effects for
the same recipe compose, up to an overall multiplier of four. Existing episode
files without this effect keep their current processing behavior.

## What policies can read

The recipe list in `available_actions.can_process` reports each option's
effective `yield_factor`, including committed research. The numeric Gymnasium
catalog exposes `research_yield_recipe_codes` and
`research_recipe_yield_multiplier` by research-node position. Its candidate
features continue to report the effective yield for a process action.

The research commitment is part of the simulator snapshot. Restoring a saved
episode preserves the bonus and the reported recipe yield.

This first version changes yields for the existing named recipes. It does not
add recipe definitions or let creators author new input and output types.

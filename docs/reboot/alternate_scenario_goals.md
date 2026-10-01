# Alternate ways to complete a scenario

Scenario goals can offer a choice between delivery and construction. A team can
win by completing either alternative, while separate top-level goals remain
required together.

`episodes/alternate_scenario_goals_dev.toml` demonstrates a mission that can be
completed by building a CommRelay in the Meltwater Basin or delivering one
FuelRod to the outpost:

```toml
[[scenario.success_criteria]]
type = "any_of"

[[scenario.success_criteria.criteria]]
type = "build_structure"
structure = "CommRelay"
zone_id = 1

[[scenario.success_criteria.criteria]]
type = "deliver_item_quantity"
item = "FuelRod"
quantity = 1
```

An `any_of` group needs at least two goals. It currently accepts delivery and
construction goals, including their live progress in scenario observations.
Add another top-level success criterion to require it alongside the choice.

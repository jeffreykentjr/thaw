# Alternate ways to complete a scenario

Scenario goals can offer several different ways to finish a mission. A team
can win by building a relay, delivering a FuelRod, or committing either
research focus. Separate top-level goals remain required together.

`episodes/alternate_scenario_goals_dev.toml` demonstrates a mission with four
paths: build a CommRelay in the Meltwater Basin, deliver one FuelRod to the
outpost, or commit either research focus by depositing its item at the station.
The group contains ordinary mission goals and research goals together:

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

[[scenario.success_criteria.criteria]]
type = "complete_research"
node_ids = ["thermal_focus"]

[[scenario.success_criteria.criteria]]
type = "complete_research"
node_ids = ["power_focus"]
```

An `any_of` group needs at least two goals. It accepts every goal kind except
`survive_ticks` and another `any_of`. Research alternatives are validated
against the episode's tech tree and shown in the seat's mission panel using
that seat's visible research state. Add another top-level success criterion to require it
alongside the choice.

# Keep a damaged structure working

Thaw missions can ask a team to build a structure and finish the episode with
it above a chosen health level. This example schedules a stalker beside a comm
relay near the end of the episode. Stalkers damage nearby structures through
contact. A scientist can spend one carried BuildingMaterial on each Repair
action; Repair restores one quarter of the structure's maximum health when it
finishes.

Run the example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/structure_repair_dev.toml
```

The scientist starts at the outpost. Gather CryoCrystal, process it into
BuildingMaterial, move to the Meltwater Basin, then build a CommRelay near the
scheduled threat. When the relay is damaged, its health fraction appears in the
visible structures list and its ID appears in `available_actions.can_repair`.
Repair it until it is at least 80 percent healthy at the episode deadline.

The two goals are separate: the relay must exist in the named zone, and its
health must meet the configured threshold when the episode ends. If several
matching structures exist, the healthiest one counts. A missing structure
counts as zero health. The condition is checked at the scenario deadline; it
does not require holding that health continuously.

Use `maintain_structure_health` in a scenario goal:

```toml
[[scenario.success_criteria]]
type = "maintain_structure_health"
structure = "CommRelay"
zone_id = 1
min_health_fraction = 0.8
```

The threshold must be greater than zero and at most one. Fauna are the current
source of direct structure damage: grazers and stalkers damage structures they
touch. Other hazards do not damage structures yet.

The observation field `scenario_structure_health_progress` reports whether a
matching structure exists, its current health fraction, and the required
fraction. This is public team progress, so every scientist receives it even
when the target zone is outside their visible area. `available_actions.can_repair`
remains the filtered action offer, including the target ID and current condition.

This is a playable repair objective, not a general durability system. Weather,
pollution, and other environment effects do not wear structures down.

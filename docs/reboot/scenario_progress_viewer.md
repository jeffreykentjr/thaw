# See mission progress while playing

The human-seat viewer shows live team progress for missions that ask the team
to deliver goods, build a structure, complete research, or clean up pollution.
A compact panel appears at the upper right when one of those goals is
configured and visible to the scientist.

- Delivery rows show the item and the delivered amount, such as `Fuel rod
  1/2`. The count changes when the team deposits the required item at the
  outpost.
- Construction rows show the structure, its named zone, and whether it has
  been built there. The status changes when construction finishes.
- Research rows show the named focus and how many required nodes have been
  committed, such as `Research power focus  1/1`.
- Required delivery, construction, and research goals are labeled `Required`.
  A choice between those goals is headed `Complete either`, with each live row
  listed below it. This makes a mission with both required goals and a choice
  clear without changing how progress is counted.
- Pollution rows show the visible target zone and its current level against
  the cleanup limit, such as
  `Required: Clean zone 0 pollution  0.18 / 0.25 max`. A target outside the
  scientist's visible area has no row or displayed level.

These are team totals, so each scientist sees the same objective progress.
The viewer reads objective progress from that scientist's filtered
observation. Pollution rows use only the visible entries in
`scenario_pollution_progress`; an empty list hides all pollution goal details.
Research rows use only the team's public `research_unlocked` state. The seat
hello carries only the public labels for delivery, construction, and research
goals, plus their all-required or choose-one grouping. It does not include
private scenario settings.
The viewer does not use spectator state or show a teammate's location,
inventory, or hidden map information. Episodes without these goals have no
objective panel.

Try the [FuelRod delivery mission](../../episodes/deliver_goods_dev.toml) or
the [CommRelay construction mission](../../episodes/build_relay_dev.toml).
For a mission that offers a choice between delivery, construction, and
research, try the
[alternate-goals mission](../../episodes/alternate_scenario_goals_dev.toml).
For an ecology objective, try the
[pollution cleanup mission](../../episodes/pollution_cleanup_goal_dev.toml).
For a delivery goal using an episode-defined good, try the
[Ceramic delivery mission](../../episodes/custom_material_delivery_dev.toml).
It needs the custom-material registry. From the repository root, run:

```sh
cargo run --bin thaw-sim -- \
    --config episodes/custom_material_delivery_dev.toml \
    --content-registry thaw-sim/content/registry_custom_materials.toml
```

The panel explains whether supported delivery, construction, and research
rows are required together or are alternatives in an `any_of` goal. For other
scenario criteria, consult the episode's scenario definition for how the goals
combine.

# See mission progress while playing

The human-seat viewer shows live team progress for missions that ask the team
to deliver goods, build a structure, or clean up pollution. A compact panel
appears at the upper right only when one of those goals is configured and
visible to the scientist.

- Delivery rows show the item and the delivered amount, such as `Fuel rod
  1/2`. The count changes when the team deposits the required item at the
  outpost.
- Construction rows show the structure, its named zone, and whether it has
  been built there. The status changes when construction finishes.
- Required delivery and construction goals are labeled `Required`. A choice
  between goals is headed `Complete either`, with each live delivery or build
  row listed below it. This makes a mission with both a required goal and a
  choice clear without changing how its progress is counted.
- Pollution rows show the visible target zone and its current level against
  the cleanup limit, such as
  `Required: Clean zone 0 pollution  0.18 / 0.25 max`. A target outside the
  scientist's visible area has no row or displayed level.

These are team totals, so each scientist sees the same objective progress.
The viewer reads objective progress from that scientist's filtered
observation. Pollution rows use only the visible entries in
`scenario_pollution_progress`; an empty list hides all pollution goal details.
The seat hello carries only the public delivery and construction goal labels
and their all-required or choose-one grouping. It does not carry other
scenario criterion settings to describe the groups.
The viewer does not use spectator state or show a teammate's location,
inventory, or hidden map information. Episodes without these goals have no
objective panel.

Try the [FuelRod delivery mission](../../episodes/deliver_goods_dev.toml) or
the [CommRelay construction mission](../../episodes/build_relay_dev.toml).
For a mission that offers either delivery or construction, try the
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

The panel reports progress for each configured delivery or construction
criterion. It does not yet explain whether several rows are all required or
are alternatives in an `any_of` goal; use the episode's scenario definition
to determine how its criteria combine.

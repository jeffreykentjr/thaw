# Build a structure in a chosen zone

A scenario can ask the team to construct an existing buildable structure at a
particular site. This creates a mission that uses the normal resource,
processing, travel, and Build actions.

```toml
[scenario]
[[scenario.success_criteria]]
type = "build_structure"
structure = "CommRelay"
zone_id = 1
```

`structure` is an existing buildable type: `CommRelay` or `FieldStation`.
`zone_id` must match a zone in the episode map. The Build action assigns the
finished structure to the nearest zone, so place it near the intended zone's
center. The team succeeds if it has built that structure in the chosen zone by
the scenario deadline. A structure built elsewhere does not count.

Every scientist sees the criterion in registration and the team's current
status in `scenario_structure_progress`. The status changes when construction
finishes and remains available after snapshot restore. Without this criterion,
the observation field is absent.

In a human-seat session, the viewer shows the named structure, its zone, and
whether construction is complete. See the [mission progress guide](scenario_progress_viewer.md).

Try `episodes/build_relay_dev.toml`. It asks the team to gather CryoCrystal near
the outpost, process it into BuildingMaterial, then travel to the Meltwater
Basin and build a CommRelay. Start the simulator from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/build_relay_dev.toml
```

This first slice covers one structure type and one zone per criterion. It does
not add new structures, construction costs, or Build actions.

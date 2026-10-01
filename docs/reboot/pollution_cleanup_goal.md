# Pollution cleanup goal

A scenario can ask the team to clean pollution from a chosen zone before the
deadline. Add `clean_zone_pollution` to `[scenario.success_criteria]`:

```toml
[scenario]
[[scenario.success_criteria]]
type = "clean_zone_pollution"
zone_id = 0
max_level = 0.25
```

The zone must exist, pollution must be enabled with
`params.extraction_pollution_per_gather`, and `max_level` must be between zero
and one. The scenario wins when pollution in that zone is at or below the
maximum at the deadline. Pollution is otherwise part of the existing
extraction system: geothermal Gather adds it, and Xenoflora Gather removes it.

Try [`pollution_cleanup_goal_dev.toml`](../../episodes/pollution_cleanup_goal_dev.toml).
It starts at the outpost, where geothermal ore and Xenoflora are both
available. Mining ore raises pollution above the goal; gathering Xenoflora
cleans the zone enough to win. Run it from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/pollution_cleanup_goal_dev.toml
```

The filtered observation includes `scenario_pollution_progress` only for a
configured cleanup goal. It carries a zone's current and maximum pollution
only while that zone is visible to the seat. If no target zone is visible, the
field is an empty list; episodes without this goal omit the field. Scenario
pass or fail is still evaluated from the complete world state at the deadline.

The human-seat viewer shows a mission row for each target present in the
acting scientist's filtered observation, with its visible zone ID, current
pollution and cleanup limit. It shows no pollution row or target details while
the target is unseen. See [mission progress while playing](scenario_progress_viewer.md)
for the other objective rows.

This adds one reusable ecology objective. It does not add new pollution
sources, cleanup actions, or a general mission scripting system.

# Configure scheduled weather effects

An episode can schedule temporary effects in selected zones and on selected
routes. Each schedule can affect scientist energy, energy recovery, resource
regrowth, communication range, travel speed, pollution, or a combination of
them.

```toml
[params]
extraction_pollution_per_gather = 0.25

[weather]

[[weather.events]]
start_tick = 2
end_tick = 6
zone_id = 0
energy_regen_multiplier = 0.25
comm_range_multiplier = 0.5

[[weather.events]]
start_tick = 2
end_tick = 6
zone_id = 1
route_ids = [0]
resource_regrowth_multiplier = 0.5
travel_speed_multiplier = 0.5
energy_drain_per_tick = 0.5

[[weather.events]]
start_tick = 12
end_tick = 18
zone_id = 1
pollution_delta_per_tick = -0.1

[[weather.events]]
start_tick = 24
end_tick = 28
zone_id = 1
pollution_delta_per_tick = 0.1
```

The start tick is included and the end tick is excluded. A zone event defaults
to the outpost when `zone_id` is omitted. A route event lists one or more
existing `route_ids`. Zone and route effects can share a schedule. When
schedules overlap, their multipliers multiply, so two half-speed effects make
movement one quarter as fast for the overlap.

Each effect multiplier is bounded from 0 to 4. A value of 0 pauses that rate,
1 leaves it unchanged, and values above 1 increase it. Overlapping effects
multiply and the combined value is capped at 4.

Weather can also tire scientists working in a zone. Set
`energy_drain_per_tick` from 0 to 100 on a zone event to subtract that much
energy from each scientist there on every active tick. Overlapping drains add.
The loss is scaled by the episode's tick compression and stops at zero energy.
This can turn a resource trip into a choice between exposure and staying near
the outpost. It does not damage health or structures.

Weather can add or remove pollution in one zone each active tick with
`pollution_delta_per_tick`. Positive values model contamination carried by a
storm; negative values model rain washing an existing site clean. The value
must be nonzero and between -0.25 and 0.25. The episode must enable extraction
pollution. The change is applied after ordinary pollution decay and spread for
that tick, before resource growth, and clamps the zone between clean and fully
polluted. If several events affect the same zone, their changes add.

## Weather can warm or refreeze a zone

A weather event can also warm or refreeze one zone with
`thaw_delta_per_tick`. Its value must be nonzero and between -0.25 and 0.25.
The change adds to the episode's normal thaw for each active tick and the zone
stays between fully frozen (0) and fully thawed (1). Overlapping changes add.
The terrain and biosphere summaries follow the resulting thaw level. A resource
site that crosses its configured thaw threshold becomes accessible on the next
tick; a site with a degradation threshold can become inaccessible again if the
zone cools below its limit. The changed thaw level remains after the weather
ends, while the episode's normal thaw continues as configured.

`episodes/weather_thaw_access_dev.toml` uses a short warming spell to expose a
CryoCrystal seam at Relay Ridge. The team must reach it after the weather has
raised the local thaw level, then gather and deliver the material to win. Its
playability check uses the episode unchanged and acts only through offered
movement, gathering, processing, and delivery actions.

Energy recovery changes only while a scientist is physically in a selected
zone. To make a resource respond to weather, give its `[[resources]]` entry a
`weather_regrowth_multiplier`. Its value combines with any active
`resource_regrowth_multiplier` in that zone. Nodes without that setting keep
their normal recovery rate. Communication range uses the active zone's
`comm_range_multiplier`; it combines with pollution and other existing signal
effects, so affected teammates can fall out of radio range during a storm.

The seat sees `weather_active: true` only on a selected zone that is currently
visible. Its existing `thaw_level` and `terrain` fields show local warming or
refreezing; no extra weather-specific thaw field is needed. If positive energy drain is active there, `weather_energy_drain_per_tick`
reports its current amount; the field is omitted otherwise. Visible routes
report the active `movement_speed_multiplier` and the next tick when their
speed can change. The schedule never reveals future weather or unseen zone and
route state. Restore resumes the same schedule from the saved tick.

Run the example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/cold_snap_dev.toml
```

The example shows an outpost cold snap, a cold-sensitive flora site, and a
route slowdown. Its outpost storm halves energy recovery and radio reach; the
storm over the basin drains energy from scientists working there. The older
`map.route_storms` setting remains available for a simple route-only schedule.
This episode demonstrates a mechanic and has no mission objective.

For a storm that gradually cleans a contaminated zone, run
`episodes/weather_cleaned_ecology_dev.toml`. The mission asks one scientist to
extract geothermal ore, which pollutes the outpost, while a teammate processes
and delivers a FuelRod. The rain then cleans the zone enough to satisfy the
other mission goal. The simulator test wins this episode from its initial
configuration using offered actions and checks the same continuation after a
snapshot restore.

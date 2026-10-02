# Schedule resource growth through a season cycle

An episode can make continuous resource recovery follow a repeating cycle of
two to eight seasons. A site can use a local cycle with equal-length seasons,
or several sites can follow one named episode calendar with uneven phase
lengths. Each site chooses how its recovery changes in each phase. The same
calendar can also time colony spread; see the
[seasonal spread guide](resource_colony_spread.md#let-a-shared-season-pause-or-boost-dispersal).
Existing local schedules still alternate exactly as before.

With the local form, each configured resource site owns its own cycle. Two
sites can use different cycle lengths or growth patterns.

This example makes the Xenoflora patch in zone 1 dormant, then lets it recover
in spring, grow fastest in summer, and slow in autumn:

```toml
[[resources]]
zone_id = 1
resource_type = "xenoflora_sample"
quantity_max = 80.0
quality = 0.7
regen_rate = 0.0036
requires_thaw_level = 0.0
harvest_noise = 1.5
seasonal_regrowth = { period_ticks = 15, multipliers = [0.0, 0.5, 1.5, 0.25] }
```

`period_ticks` is the length of each season, not the length of the whole year.
With a period of 15, ticks 1 to 15 use the first multiplier, ticks 16 to 30
use the second, and so on. The whole cycle repeats after 60 ticks. Multipliers
must be finite and nonnegative, and at least one must allow growth. Seasonal
recovery requires a positive continuous `regen_rate` and cannot be combined
with `recovery_pulse`.

The current season comes from the saved global tick, so restoring a snapshot
continues the same cycle. A scientist can see the current effective recovery
rate for a visible resource node. Two-season schedules keep the existing
`season_multipliers` observation field; longer cycles use the appended
`season_cycle_multipliers` field. For longer cycles, the legacy field still
contains the first two values so older clients can decode the observation.
New clients should use the full-cycle field when present. The
[`four_seasons_dev.toml`](../../episodes/four_seasons_dev.toml) example has no
mission objective; it is a short world-mechanics demonstration, not a
solvability or balance claim.

Run it from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/four_seasons_dev.toml
```

This changes resource regrowth only. It does not change travel, energy, or
temperature.

## Let several sites share a named calendar

Define two to eight named phases once for the episode. Each phase can last a
different number of ticks:

```toml
[world_seasons]
[[world_seasons.phases]]
name = "dormancy"
duration_ticks = 10

[[world_seasons.phases]]
name = "recovery"
duration_ticks = 15

[[world_seasons.phases]]
name = "peak_growth"
duration_ticks = 20

[[world_seasons.phases]]
name = "slowdown"
duration_ticks = 5
```

Any resource site can follow this same calendar with its own response:

```toml
seasonal_regrowth = { calendar = "world", multipliers = [0.0, 0.5, 1.5, 0.25] }
```

The multiplier list must have one value per calendar phase. This lets authors
coordinate several habitats while making one resource dormant and another
grow best during the same phase. The active phase name and effective recovery
rate appear on each visible resource site in the observation. The calendar is
episode timing; it does not establish a planetwide season or climate fact.

[`shared_seasons_dev.toml`](../../episodes/shared_seasons_dev.toml) shows two
resource sites using one uneven calendar with different responses. It has no
mission objective and is a short mechanic demonstration.

```sh
cargo run --bin thaw-sim -- --config episodes/shared_seasons_dev.toml
```

# Give a resource site a four-season cycle

An episode can make continuous resource recovery follow a repeating cycle of
two to eight seasons. Each season lasts the same number of global ticks; the
configured multipliers apply in order and repeat. Existing two-value schedules
still alternate exactly as before.

The cycle belongs to each configured resource site, not to a world-wide
calendar. Two sites can use different cycle lengths or growth patterns.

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

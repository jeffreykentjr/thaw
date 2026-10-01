# Different shelf lives in the shared raw cache

The outpost's shared raw cache can give each raw material its own spoilage
interval. On each matching global tick, a stored stack loses one unit. A
material-specific interval overrides the shared interval; raw materials without
an override use the shared interval. With no interval configured, cache stock
does not spoil. Items carried by scientists keep using the separate carried
decay setting.

For example, this config makes CryoCrystal spoil every two ticks, GeothermalOre
every five ticks, and any other raw material every eight ticks:

```toml
[outpost]
raw_cache_slots = 3
raw_cache_spoilage_ticks = 8
raw_cache_spoilage_by_item = { CryoCrystal = 2, GeothermalOre = 5 }
```

Each interval must be positive. The per-item map accepts raw materials only
and requires the shared raw cache to be enabled. Stacks are aged before actions
on their spoilage tick, so a teammate taking stock that tick receives the
reduced quantity.

Try the runnable example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/cache_shelf_life_dev.toml
```

The example offers CryoCrystal and GeothermalOre at the outpost. Gather a stack
of either, store it with `StoreRaw`, and observe the `raw_cache` quantities in
subsequent observations. The short interval makes the storage tradeoff visible
without changing carried decay or the default behavior of other episodes.

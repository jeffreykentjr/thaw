# Trigger an event when a structure is built

A disaster can fire once when a completed structure exists in a chosen map
zone. The existing `resource_boom` effect makes that new opportunity visible
to scientists through their ordinary resource observations.

```toml
[[disasters]]
id = 12
[disasters.trigger]
type = "when_structure_built"
structure = "CommRelay"
zone_id = 1
[disasters.effect]
type = "resource_boom"
zones = [1]
resource_type = "xenoflora_sample"
quantity = 12.0
quality = 0.8
```

`structure` must name a supported buildable type, currently `CommRelay` or
`FieldStation`. `zone_id` must exist in the episode map. The event is checked
when the completed structure enters the world and uses the normal disaster
snapshot state, so restore does not duplicate the boom.

Try [`episodes/relay_boom_dev.toml`](../../episodes/relay_boom_dev.toml). It
asks the team to build a CommRelay in the Meltwater Basin, then adds a
xenoflora deposit to that zone. Run it from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/relay_boom_dev.toml
```

# Resource colonies spread through connected habitats

An episode can start a resource site depleted and let an existing colony seed
nearby sites over time. This makes habitat connectivity and a colony's stock
matter: a seeded zone can later reach another zone, while a blocked route,
frozen site, or empty source cannot spread the resource.

Run a full short example from the repository root after building the simulator:

```sh
cargo build
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python \
  tools/baselines/heuristic_agent.py --config xenoflora_colonies_dev \
  --synchronous --no-realtime --max-steps 12
```

The seed site begins with 10 Xenoflora Samples. The two connected sites begin
empty. With a two-tick interval and a source threshold of five, zone 1 receives
three units at tick 2 and grows to six by tick 4. It can then seed zone 2 at
tick 6. The simulator test exercises these exact stock changes and checks that
a saved world continues identically after restore.

## Configure a colony

Starting stock is optional. Without `initial_quantity`, a site still starts at
its configured `quantity_max`, preserving existing episodes. To make a depleted
site that can be colonized, give it a lower starting amount:

```toml
[[resources]]
zone_id = 0
resource_type = "xenoflora_sample"
quantity_max = 10.0
initial_quantity = 10.0
quality = 1.0
regen_rate = 0.0
requires_thaw_level = 0.0
harvest_noise = 0.0

[resources.spread]
interval_ticks = 2
source_threshold = 5.0
amount = 3.0
```

Add another site of the same resource in each zone where it may spread. Set its
`initial_quantity` to `0.0`; give it the same `[resources.spread]` block if the
new colony should continue seeding farther sites. A site's maximum is still
`quantity_max`, and spread never pushes stock above that capacity.
Because spread policies are configured per zone and resource type, an episode
can have only one site of that type in a zone when spread is enabled there.
Episodes without spread can still declare multiple same-type sites in a zone.

A spread pulse reads stock from the start of that tick. It adds the configured
amount to each adjacent, accessible site of the same resource, using the map's
currently traversable routes. A newly seeded site can spread on a later pulse,
not in the same tick. Sites remain subject to their existing thaw and
resource-access rules. The mechanic is deterministic and consumes no random
stream.

The current slice spreads only into resource sites already declared in the
episode. It does not create new zones or resource types, move colonies across
closed routes, or model reproduction or genetic variation.

## Let a shared season pause or boost dispersal

Resource spread can follow the episode's named season calendar. Add one
`seasonal_multipliers` value for each phase in `world_seasons`; zero pauses
colonization from that site, and other values scale the spread amount. The
existing interval, source threshold, route, and target-access rules still
apply. Each source site can use a different response.

`[resources.spread]` can look like this:

```toml
[resources.spread]
interval_ticks = 2
source_threshold = 5.0
amount = 3.0
seasonal_multipliers = [0.0, 1.0]
```

This example keeps a Xenoflora colony dormant for one phase, then spreads it
through nearby habitats during the dispersal phase:
[`seasonal_colonies_dev.toml`](../../episodes/seasonal_colonies_dev.toml).
It is a free-play mechanic example with no victory objective.

## Let a research choice change dispersal

A committed research node can scale the spread from sites of one resource
type. Add a `resource_spread_multiplier` effect to a tech-tree node:

```toml
[[tech_tree.nodes.effects]]
type = "resource_spread_multiplier"
resource_type = "xenoflora_sample"
multiplier = 2.0
```

The selected resource must have at least one spread-enabled site in the episode.
Multipliers from committed nodes combine up to four; zero pauses that
resource's spread. A research multiplier applies after the site's seasonal
multiplier, so a dormant phase remains dormant. Interval, source stock,
routes, target access, and capacity rules still apply.

In [`research_colony_spread_dev.toml`](../../episodes/research_colony_spread_dev.toml),
depositing a HeatCell commits the faster dispersal branch, while depositing a
FuelRod commits a more measured branch. The episode also lets the team gather
and process the materials locally. It has no mission victory objective; the
example and simulator test show how a research choice changes the visible
spread of an existing colony.

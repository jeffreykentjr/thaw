# Seed carriers establish nearby habitats

A seed carrier is a distinct scheduled wildlife type. It eats Xenoflora in its
current zone, stores a configured amount of seed cargo, then replenishes an
underfilled Xenoflora patch in a nearby zone. This can make an otherwise empty
zone usable without a resource-spread pulse. Seed carriers are opt-in, so
episodes without them keep their current wildlife behavior.

Run the example from the repository root:

```sh
cargo run --bin thaw-sim -- --config episodes/seed_carrier_dev.toml
```

This is a short mechanic demo, not a mission with a player victory objective.

The example schedules one carrier beside a stocked patch and starts a second
patch empty in the neighboring zone. Its settings are:

```toml
[fauna.seed_carrier]
consumption_per_tick = 1.0
seeds_per_feed = 1.0
deposit_amount = 2.0
carrying_capacity = 4.0
dispersal_range = 20.0
deposit_quantity = 4.0
perception_range = 20.0
speed_multiplier = 1.0

[[fauna.schedule]]
kind = "seed_carrier"
zone = 0
at_tick = 1
```

Each feeding tick reduces the source Xenoflora stock by
`consumption_per_tick` and adds `seeds_per_feed` to the carrier's cargo, up to
`carrying_capacity`. Once it carries at least `deposit_amount`, it finds the
nearest accessible Xenoflora node in a different zone that is below capacity
and within `dispersal_range` of the feeding site. A tie goes to the lower node
ID. It adds up to `deposit_quantity`, capped by the target node's capacity,
then spends `deposit_amount` cargo. If it cannot find a target, it keeps its
cargo until a target becomes available.

This first version disperses seeds between nearby zones, but does not travel
along routes or search beyond the configured range. A target must be an
already configured Xenoflora node; the carrier restores an empty or depleted
site rather than creating a new node. Route connectivity does not affect its
search. The cargo is part of the saved fauna state, so restoring between
feeding and dispersal continues the same behavior. It uses no random draws.
Scientists see the new stock and the dispersal event only when both patches
and the carrier are within their normal perception.

A short fake-provider check exercises the model observation path with the
example's normal sight and with limited sight. The normal view receives the
carrier, its visible position, the replenished patch and the dispersal event;
the limited view receives neither the hidden patch nor that event. This checks
the interface and visibility boundary, not a calibrated ecology task or model
performance. The full simulator test also checks the no-carrier control and
snapshot continuation of stored cargo.

## A consequential supply mission

`episodes/seed_carrier_supply_dev.toml` puts one scientist and the outpost
beside an empty patch. A blocked route separates them from a stocked patch;
the carrier arrives at tick 120 and can still disperse to the empty patch
because dispersal does not use routes. Gather the replenished Xenoflora,
process it and deliver a FilterCompound before tick 600.

On development seeds 42 and 43, a filtered-observation policy completed the
mission and repeated its action schedule and outcome. In a matched world with
the carrier removed, the same policy could not gather and finished partial; a
passive team and a team that gave up after its blocked move also finished
partial in the carrier world. The blocked move to the stocked source was
refused in both worlds. Separate fake-provider playthroughs completed the
mission through model tools with a stopped clock and a fixed 250 ms decision
delay charged at eight ticks per second. Both recorded command schedules and
terminal scores, excluding timing-derived score fields, passed fresh replay.
This fixed delay is a control, not a measured model latency. Run the full local
checks with:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
    -m local_validation tools/worlds/test_fauna_mission.py -k seed_carrier
THAW_SIM_BINARY=target/debug/thaw-sim .venv/bin/python -m pytest -q \
    -m local_validation tools/baselines/test_llm_agent_fake_loop.py -k seed_carrier_supply
```

An [eight-case-per-seed sampled-delay probe](../../rebuttal/runs/arxiv_seed_carrier_probe_20261104/RESULTS.md)
also completed and replayed the mission and controls under historical
Luna-derived and Sol-derived timing pools on two development seeds.

These are small development checks of a consequential mechanic, not a
calibrated benchmark or a model result. The no-carrier contrast tests whether
the mechanic can enable this delivery. The give-up control is deliberately
simple; it does not establish difficulty against a capable alternative policy.

Seed carriers are a compiled built-in denizen, with behavior tuned by episode
data. This does not yet let an episode define an arbitrary species or provide
one shared behavior, perception, memory, and needs contract for wildlife,
NPCs, rivals, and automatons. Those remain separate roadmap work.

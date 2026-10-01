# Extraction pollution

Set `extraction_pollution_per_gather` under `[params]` to a number greater
than zero and at most one. The option is absent by default. A successful
geothermal ore Gather adds that amount to pollution in the node's zone, capped
at one. A successful xenoflora Gather in the same zone removes the same amount,
floored at zero. Cryo crystal gathering has no effect. Failed, interrupted, or
merely started gathers do not change pollution.

Each polluted zone adds `0.01 * pollution_level * tick_compression` to the
outpost biofilter's buffer drain every tick. The added drain ends when the zone is clean. The
existing filter compound deposit can replenish that buffer; xenoflora
gathering also reduces its future drain. Pollution is local even though the
outpost pays the filtration cost. On its own, this option does not alter fauna
or xenoflora recovery.

Creators can optionally set `pollution_signal_loss` under `[params]` to a
fraction greater than zero and at most one. It requires
`extraction_pollution_per_gather`. At full pollution, that fraction of the
sender's normal radio range is lost; at partial pollution, the loss scales
with the zone's pollution level. It combines with existing biosphere signal
interference. The shortest-route range floor still applies, so this setting
cannot reduce radio range below the shortest route between zone centers.
The teammate list in `can_send_message` and actual message delivery use the
same range, and pollution in the sender's zone determines the loss. When the
setting is absent, pollution does not affect communication.
With pollution spillover enabled, a dirty route-connected zone can also lose
radio reach as pollution arrives there. A live interaction test checks the
clean reach before spillover and the smaller teammate offer afterward.

An optional `xenoflora_pollution_regen_penalty` under `[params]` also slows
continuous xenoflora recovery in a polluted zone. It requires extraction
pollution and accepts a fraction greater than zero and at most one. The tick
rate is `base regen_rate * season_multiplier * (1 - penalty * pollution_level)`;
the factor is bounded at zero. Ore and cryo recovery and fixed recovery pulses
are unchanged. The visible node's `regen_rate` reports that effective rate,
while hidden nodes remain hidden. A free real-schedule test checks both
seasons, an unsuppressed control, and exact snapshot continuation.

## Pollution damage to living stock

Pollution can also damage an existing Xenoflora patch, not just slow its
recovery. Set `xenoflora_pollution_loss_per_tick` to a fraction in `(0, 1]`.
Each tick, a patch loses that fraction of its current stock multiplied by the
zone's pollution level. For example, `0.2` at pollution `0.5` removes ten
percent of the remaining stock that tick. The loss runs after normal regrowth,
so a polluted patch can shrink even when its configured growth is positive.
It requires `extraction_pollution_per_gather` and is absent by default. Ore
and CryoCrystal nodes are unaffected.

Try [`pollution_damaged_habitat_dev.toml`](../../episodes/pollution_damaged_habitat_dev.toml).
The mission mines geothermal ore, then gathers Xenoflora to clean the polluted
zone before the episode ends. A focused live-sim test compares the same legal
actions with stock loss on and off and checks snapshot continuation. This adds
direct damage to Xenoflora stock; it is not a general health model for every
habitat or population.

An optional `extraction_pollution_decay_per_tick` under `[params]` lets each
polluted zone clean naturally by a configured amount per tick, bounded to
`(0, 1]`. It requires extraction pollution. Cleanup happens before continuous
resource recovery; Gather may then change the level before the same tick's
biofilter drain. Zero-level zones are removed from pollution state. Without
the option, a polluted zone stays polluted until xenoflora Gather cleans it.
A matched persistent-pollution control checks that the recovering zone regains
xenoflora growth and lowers the public biofilter load; the filtered seat view
and saved-episode continuation are checked as well.

The current pollution level appears on a zone only when that zone is in the
acting scientist's filtered `visible_zones`. The spectator sees all zones.
The public biofilter buffer remains visible to the team. Episodes without the
option keep the old zone wire shape and snapshot bytes.

The free real-schedule test
`cargo test -p thaw-sim ore_pollution_drains_biofilter_and_xenoflora_cleans_it_after_restore`
compares the same ore and xenoflora actions with the rule on and off. It
checks the extra buffer drain, local cleaning, remote-seat filtering, and an
exact snapshot continuation. The spillover interaction has its own
`pollution_spreads_to_route_neighbor_and_slows_visible_regrowth_after_restore`
live test. These are not a population model or a certified ecology scenario.

## Spillover between connected zones

Set `extraction_pollution_spread_per_tick` to move part of each zone's
pollution evenly to its neighbors in the map route graph. The value is a
fraction from greater than zero through one. Each tick uses the pollution
levels from the start of that spread step, so transfers do not depend on route
ordering. Pollution can spread even when a travel route is temporarily closed;
the route graph defines neighboring zones, not an air seal. The option requires
`extraction_pollution_per_gather` and is absent by default.

The research and changing-ecosystem example now places xenoflora beside a
geothermal site and enables spillover:

```toml
[params]
extraction_pollution_per_gather = 0.25
xenoflora_pollution_regen_penalty = 0.8
extraction_pollution_spread_per_tick = 0.12
```

Run it from the repository root with
`cargo run --bin thaw-sim -- --config episodes/ecology_research_choice_dev.toml`.
Ore gathering raises pollution; it then reaches connected habitat, where it
slows visible xenoflora regrowth and adds load to the outpost filter. Gathering
xenoflora still cleans its own zone. Creators can adjust the spread fraction,
map links, resource placement, seasonal growth, and research branches to make
extraction either a local cost or a pressure on neighboring habitat. This is
one deterministic spillover rule, not a general climate or pollution model.

## Pollution from processing

Set `processing_pollution_per_unit` alongside
`extraction_pollution_per_gather` to make each unit successfully produced add
the configured pollution to the scientist's current zone. The setting is
absent by default. Interrupted processing and failed recipe checks produce no
pollution; the amount uses the actual output quantity after recipe yield and
research effects. Pollution adds to the local biofilter load, and gathering
xenoflora in that zone removes `extraction_pollution_per_gather` as usual.

Run `cargo run --bin thaw-sim -- --config episodes/processing_pollution_dev.toml`
for a short example. Gather cryo, process it into fuel rods, and gather
xenoflora to clean the manufacturing pollution before delivering a rod. The
scientist sees pollution only for zones in its filtered `visible_zones` list.
This is a deterministic processing byproduct rule, not a model of industrial
emissions.

## Scheduled cleanup events

Episode authors can schedule a one-time cleanup in selected zones with a
`pollution_cleanup` disaster effect. It requires
`extraction_pollution_per_gather`, names existing zone IDs, and removes a
bounded amount (at most `1.0`, enough to clear a fully polluted zone) from
each zone when its trigger fires. Before the trigger, pollution is unchanged.
The normal filtered zone view shows the result. The `pollution_cleanup` event
lists only affected zones visible to that seat.

Try [`pollution_cleanup_event_dev.toml`](../../episodes/pollution_cleanup_event_dev.toml).
Gather geothermal ore in the outpost zone to raise pollution; the scheduled
front at tick 8 removes `0.2`. The example also leaves Xenoflora available for
further cleanup. This is a one-shot configured event, not a general event
scripting interface.

## Pollution-threshold events

Use `when_zone_pollution_above` to fire an event when enabled pollution in one
zone reaches a configured threshold. The trigger checks the current saved
level on each tick with `pollution >= threshold`, so restoring near the
threshold or advancing over it cannot skip the event. It fires once and can
use any existing disaster effect.

```toml
[[disasters]]
id = 2
[disasters.trigger]
type = "when_zone_pollution_above"
zone_id = 0
threshold = 0.5
[disasters.effect]
type = "pollution_cleanup"
zones = [0]
amount = 0.25
```

The trigger requires `params.extraction_pollution_per_gather`, an existing
zone, and a finite threshold in `(0, 1]`. Effect validation still applies, so
`pollution_cleanup` also requires pollution and existing affected zones.
Scientists see pollution changes only for zones in their filtered
`visible_zones` list.

Try [`pollution_threshold_event_dev.toml`](../../episodes/pollution_threshold_event_dev.toml).
Two geothermal gathers raise the outpost zone to `0.5`, then the event lowers
it by `0.25`. Run it with:

```sh
cargo run --bin thaw-sim -- --config episodes/pollution_threshold_event_dev.toml
```

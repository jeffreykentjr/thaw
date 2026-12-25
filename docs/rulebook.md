# Thaw Rulebook

Reference for agent authors. All numbers are defaults from `GameParams`; an episode config may override them. Query the `rules` control command or inspect `RegistrationResponse.episode.params` for the active values. The `rules` answer lists the actions the running episode accepts and the mechanics it switches on, each with that episode's numbers.

## World model

The world is a graph of **zones** connected by **routes**. Each zone has a terrain type, thaw level (0.0 to 1.0), and biosphere activity level. Thaw progresses outward from thaw centers over time. Terrain transitions: frozen -> thawing -> thawed -> flooded -> overgrown.

An **outpost** sits in one zone. It has three subsystems (thermal, power, biofilter), a processing station, and optional extraction depot. If integrity reaches 0, the episode ends.

Episodes can opt into extraction pollution. A separate spread setting moves it
to neighboring zones; a xenoflora penalty can slow recovery there, and another
setting can reduce team radio reach. A further setting can erode the Xenoflora
stock in a polluted zone. These effects are off unless configured. A scheduled
`pollution_cleanup` event can also clean pollution from chosen zones. See the
[pollution guide](reboot/platform_e4_extraction_pollution.md).

Scheduled weather can also add or remove a bounded amount of pollution from a
selected zone each active tick. This lets rain clean a site gradually while a
team pursues another goal, or lets a storm carry pollution into a zone. It
requires extraction pollution to be enabled. See the
[rain-cleanup mission](../episodes/weather_cleaned_ecology_dev.toml) and
[weather guide](reboot/scheduled_weather_effects.md).

## Research choices and goals

An episode can opt into a research tree with `[tech_tree]`. Research nodes
configured to unlock on a deposit commit when the team deposits their required
items. The episode guide has [research-choice examples](../episodes/README.md).

Scenario success criteria can require research:

- `complete_research` passes when every listed node is committed. It rejects a
  set containing incompatible branches.
- `complete_any_research` passes when any listed node is committed and requires
  at least two distinct alternatives.

Both criteria require an opt-in research tree with deposit-triggered nodes and
are checked at the scenario deadline. A disaster can also use
`trigger.type = "when_research_complete"` with `node_id` to fire its configured
effect when that research node is committed. See the
[research-triggered environment example](../episodes/ecology_research_choice_dev.toml).

A research node may also grant `communication_range_multiplier`, which extends
the configured radio range after the node commits. The same effective range
determines both offered message recipients and actual delivery. See the
[radio research guide](reboot/research_communication_range.md) and
[runnable mission](../episodes/research_radio_range_dev.toml).

A node can grant `resource_spread_multiplier` to a resource type with at least
one configured spread site. This changes the amount moved on each eligible
spread pulse while respecting the shared season calendar, source threshold,
open routes, site access, and capacity. See the free-play
[research colony example](../episodes/research_colony_spread_dev.toml) and
[guide](reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal).

Scenarios can also require a quantity of processed goods delivered to the
outpost. `deliver_item_quantity` names a `HeatCell`, `FuelRod`, or
`FilterCompound` and a positive `quantity`. A custom processed item can also be
named when the episode is launched with its content registry. Without an
`outpost_buffer` mapping, it is a mission handoff; with one, the good also
refills its configured subsystem. Deliveries to
the extraction depot and spoiled deposits do not count. Multiple delivery criteria
can require several goods. The runnable [FuelRod delivery episode](../episodes/deliver_goods_dev.toml)
shows the built-in gather, process, and deposit loop; the [Ceramic mission](../episodes/custom_material_delivery_dev.toml)
shows registry-authored delivery.
The [research mission](../episodes/custom_material_research_dev.toml) uses a
Ceramic delivery to commit a tech-tree choice, unlock a Glass recipe, and then
requires the team to deliver Glass.
The [buffer mechanic demo](../episodes/custom_material_buffer_dev.toml) uses
registry-authored Ceramic to refill the thermal subsystem through the same
offered Deposit action used for built-in goods.

Scenarios can also require a built structure in a particular zone. The
`build_structure` criterion names an existing `FieldStation` or `CommRelay`
and the map's `zone_id`; it passes when the team has completed that build by
the deadline. Seat observations show whether each required structure is built.
The runnable [relay-building episode](../episodes/build_relay_dev.toml) asks
the team to construct a CommRelay in the Meltwater Basin.
The [Ceramic relay mission](../episodes/custom_material_relay_dev.toml) uses a
registry-selected custom good as the relay's construction cost.

A scheduled `structure_damage` event can also reduce the health of structures
in selected zones. A destroyed structure stops operating, and the team can
repair it with the normal Repair action. The [quake mission](../episodes/quake_repair_dev.toml)
shows a team rebuilding and repairing a relay after an environmental event;
the [creator guide](reboot/quake_structure_damage.md) covers its config.

An ecology scenario can require pollution in a chosen zone to fall below a
maximum by the deadline. Its live pollution value appears only to seats that
can currently see the zone. See the
[cleanup-goal guide](reboot/pollution_cleanup_goal.md) and its
[runnable episode](../episodes/pollution_cleanup_goal_dev.toml).

Research nodes may also grant a `movement_speed_multiplier` effect. The
multiplier must be greater than 1 and at most 2; committed effects multiply
together up to a total of 2. This changes actual travel speed. When the seat
view provides `own_movement_speed`, use that effective value for travel
estimates rather than the shared default. See the runnable
[research travel-speed example](reboot/research_travel_speed.md).

Research can also gate construction of the existing FieldStation and
CommRelay. A node's `unlock_structure` effect makes its structure available
after the node commits; before then, `can_build.buildable` marks it locked and
the simulator rejects a build request. See the
[research structure unlock example](reboot/research_structure_unlock.md).

## Actions

All multi-tick actions lock the agent for their duration. Submitting a different action cancels the ongoing one. An exhausted agent cannot start any action except Move (at half speed).

### Noop

Do nothing for one tick. Energy cost: 0. Duration: 1 tick.

### Move

Move toward a target position.

- Energy cost: `base_move_cost * actual_distance_moved_this_tick * terrain_cost` (flooded=2x, overgrown=1.5x)
- Duration: `distance / movement_speed` ticks (default `movement_speed = 2.0 / 60.0` units/tick)
- Preconditions: none. Exhausted agents still move, but at half speed.
- Agent velocity is set toward the target each tick; movement is continuous
- Route paths respect the current traversability of routes. Episode-authored
  interaction gates begin closed even when ordinary route traversal is open.

### Interact

Use a one-time control configured by the episode author. The action is
`Interact { interaction_id }`; take its ID from the scientist's
`can_interact` offers.

- Energy cost: none beyond the normal action tick
- Duration: one tick
- Preconditions: the control is visible, the scientist is on the ground in
  its zone and within its configured range, and any configured processed-item
  cost is carried
- Effects: release one authored gate on an existing route, or add a bounded
  amount to one existing resource node
- A control can be used once. If multiple scientists submit it on the same
  tick, the lower scientist ID gets first use; a losing or stale action pays
  nothing.

Gate release does not bypass ordinary closures such as floods or a route-closing event.
The gate opens only while its ordinary route remains traversable. See the
[interaction authoring guide](reboot/authored_player_interactions_guide.md).

### Gather

Harvest raw resources from a resource node.

- Energy cost: `base_gather_cost * node.harvest_noise`
- Duration: the config's `gather_duration` ticks
- Optional per-scientist Gather speed scales this duration to at least one tick, rounded up; the acting scientist sees its effective duration in its own observation.
- Range: `gather_range` (15.0 units)
- Preconditions: within range of an accessible node with quantity > 0; zone is not blocked by a leviathan; agent has an empty inventory slot; not exhausted
- Yields: up to 5 units of the raw resource type per completion
- Side effect: increases zone harvest noise (attracts grazers)

An episode may set `params.carried_raw_decay_ticks` to a positive number.
Each carried raw stack then loses one unit at that interval after gathering.
Processing replaces raw cargo with a durable product. At zero quantity the
slot becomes empty. The owner sees the updated inventory and an
`inventory_decayed` event. Other scientists cannot see the loss. Check the
registration response's `params` for the active interval.

An episode with a shared outpost raw cache may set
`outpost.raw_cache_spoilage_ticks` to a positive interval. Each stored raw
stack loses one unit on matching global ticks; at zero its slot empties. The
public cache quantity in every scientist's filtered view shows the loss.
Spoilage happens before a StoreRaw or TakeRaw command on the same tick.
If `outpost.raw_cache_unit_capacity` is set, the cache also has a shared
raw-unit limit. StoreRaw moves only the units that fit and leaves the rest
carried. A full cache refuses StoreRaw until a teammate takes stock or
spoilage frees space. The acting scientist's `can_store_raw` list reflects
both empty slots and available unit space.

An episode may set `params.direct_raw_handoff = true`. A scientist can then
give one complete carried raw stack to a visible teammate within interaction
range using `GiveRaw { target, slot }`. The receiver needs an empty inventory
slot. This instant action preserves quantity, quality, and carried decay age;
it does not use the outpost cache or award a deposit. Simultaneous handoffs
resolve in scientist ID order. A failed transfer leaves both inventories
unchanged and reports the reason in the giver's action outcome.

### Process

Convert raw resources into processed goods at a processing station (outpost or field station).

- Energy cost: `base_process_cost` (2.0)
- Duration: the config's `process_duration` ticks (doubled while power is offline)
- Optional per-scientist Process speed scales the normal-power duration to at least one tick, rounded up; the acting scientist sees its own normal-power duration.
- Range: `interact_range` (10.0 units) from station
- Preconditions: station has an open processing slot; agent has a raw resource in the specified inventory slot; not exhausted
- Output uses an empty inventory slot when available, otherwise it replaces the input slot, so a full raw inventory remains processable

These are the built-in processing defaults when an episode does not provide
recipe overrides. Content registries can add routes between existing goods;
see the [recipe creator guide](reboot/registry_processing_recipes.md).

Built-in processing recipes:

| Input             | Output          | Yield factor |
|-------------------|-----------------|--------------|
| GeothermalOre     | HeatCell        | 0.8          |
| CryoCrystal       | FuelRod         | 0.6          |
| XenofloraSample   | FilterCompound  | 0.7          |

Output quantity = round(input_quantity * quality * yield_factor), minimum 1.
The sim computes this in `processed_yield_amount`
(thaw-sim/src/systems/simulation.rs) with `f32::round`, which rounds half
away from zero, so for these non-negative values half rounds upward. It is not
floor: 5 CryoCrystal at quality 0.9 yield round(2.7) = 3 FuelRod, not 2.
Quality is applied exactly once, during processing. It does not change the
quantity gathered, and Deposit adds the processed quantity to the buffer with
no further quality term.

Set `building_material: true` on the Process action to produce BuildingMaterial
instead. Any raw resource type works. Its yield factor is 1.0, so output is
`round(input_quantity * quality)`, minimum 1; quality still applies.

### Deposit

Deposit items into the outpost or extraction depot.

- Energy cost: 0
- Duration: 1 tick (instant)
- Range: `interact_range` (10.0 units)
- Preconditions: within range; agent has a depositable item in the specified slot

Deposit targets:

| Target ID | Name             | Accepts                              | Effect                                    |
|-----------|------------------|--------------------------------------|-------------------------------------------|
| 0         | Outpost          | HeatCell, FuelRod, FilterCompound    | Refills corresponding subsystem buffer    |
| 1         | Extraction depot | HeatCell, FuelRod, FilterCompound    | Stockpiles toward extraction requirements |

An extraction episode launched with a content registry can also require
registry goods at the depot with `extraction.required_goods`, a table of
processed item IDs and positive quantities. The depot then accepts those goods,
their stock shows in `scenario_item_progress`, and each counts toward the win
like the three built-in goods. See the
[Ceramic extraction episode](../episodes/custom_material_extraction_dev.toml).

Each deposited unit adds its quantity to the buffer (capped at buffer_max) or depot counter.

### Build

Construct a field station or comm relay.

- Energy cost: `base_build_cost` (3.0)
- Range: `build_range` (10.0 units) -- structure placed at specified position
- Preconditions: agent has BuildingMaterial in inventory; not exhausted
- Minimum spacing between structures: 20.0 units

| Structure    | Material cost | Duration (ticks) | Max health | Effect                           |
|--------------|---------------|------------------|------------|----------------------------------|
| FieldStation | 3             | 60               | 50.0       | 1 remote processing slot         |
| CommRelay    | 1             | 30               | 25.0       | Extends comm range in zone       |

These are the normal default durations. Episode `params` may set other build
times. A development content registry can override either structure's duration;
registration `params` and the acting seat's build offer show the resolved time.

### Repair

Repair a damaged structure (field station or comm relay).

- Energy cost: `base_repair_cost` (1.5)
- Duration: the config's `repair_duration` ticks
- Range: `interact_range` (10.0 units)
- Preconditions: within range of a damaged structure; agent has BuildingMaterial; not exhausted
- Consumes 1 BuildingMaterial per repair action

### Repel

Contribute to repelling a leviathan from a zone.

- Energy cost: `base_repel_cost` per tick of the repel (default 5/60)
- Duration: the config's `repel_duration` ticks (default 30)
- Preconditions: the agent stands in the target zone (not on a route), the
  zone holds a leviathan, the agent is not exhausted and has energy above 0.
  A failed start is consumed: it does not fire again next tick.

Repel is cooperative. A repel counts when it completes: the agent's entry
goes into the leviathan's tally with the completion tick, replacing any
older entry of the same agent. Entries older than `repel_window` ticks
(default 120; an entry from tick `t` counts while `now - t < repel_window`)
drop out. When `repel_threshold` (default 3) distinct agents have entries
inside the window, the leviathan leaves at once and every agent in view of
the zone gets a `leviathan_repelled` event naming the contributors. A single
agent cannot repel a leviathan alone.

- The order stays in place, so an agent repels back to back until it is
  given another order; any other order (a move, a gather) interrupts a repel
  in flight, which then adds no entry.
- A repel in flight does not check energy: an agent whose energy reaches 0
  on the way still completes it.
- A repel that completes after its leviathan left (departed, or repelled by
  the others on an earlier or the same tick) fails with "no leviathan in
  zone".
- `can_repel` in the observation, and `repel_points` and
  `repel_window_remaining` on the leviathan in `visible_fauna`, show the
  tally: the distinct entries inside the window and the ticks left in the
  oldest one's window.

### SendMessage

Send a message to a specific agent or broadcast. Messaging is a side channel. A
send does not replace or interrupt the scientist's current action, and a scientist
can send several messages in one tick.

- Energy cost: 0
- Duration: none. By default, a message read on tick t is delivered on tick t.
  With `agents.bandwidth.delivery_delay_ticks = D` (1 to 120), it is charged
  and queued on tick t, then delivered on tick t + D. Its sender position and
  effective range are fixed at send time; recipients are checked at arrival.
- Preconditions: the target is another agent or `Broadcast`; any text is at most
  `text_max_bytes` (120); the bandwidth budget covers the cost.
- Receipt: the sender's observation for the send tick carries one
  `message_receipts` entry per send:
  - `delivered` is charged on send, and `delivered_to` lists the recipients (a
    broadcast may reach none);
  - `out_of_range` is charged on send: the targeted agent was beyond comm range;
  - `dropped` is charged on send when opt-in `drop_chance` loses an otherwise
    deliverable message; a broadcast loses all its recipients together;
  - `corrupted` is charged on send when opt-in payload corruption replaces
    every reached recipient's payload with `Garbled`;
  - `no_bandwidth` is not charged: the remaining budget did not cover the cost;
  - `too_long` is not charged: the text was over `text_max_bytes`;
  - `invalid_target` is not charged: the target is the sender or no such agent.
  - `invalid_payload` is not charged: `Garbled` is recipient-only.
  - `queued` is charged when transport delay is enabled. The sender gets a
    final `delivered`, `dropped`, `corrupted`, or `out_of_range` receipt at the delivery tick with no
    additional cost and `delivered_at_tick` set to that tick.
  - Messages still queued after the final episode tick do not arrive.

Message types and bandwidth costs:

| Type                | Cost | Fields                                      |
|---------------------|------|---------------------------------------------|
| PositionReport      | 1    | position, current_action                    |
| RoleDeclaration     | 1    | role                                        |
| CoordinationAck     | 1    | request_id, eta_ticks                       |
| ResourceSighting    | 2    | position, resource_type, quantity           |
| ThreatAlert         | 2    | position, fauna_count                       |
| InventoryReport     | 2    | contents (list of (item_type, quantity))    |
| Warning             | 2    | target_agent, reason                        |
| CoordinationRequest | 3    | task, position, needed_agents               |
| Intent              | 1    | claim on a zone and resource                |
| Note                | 1    | free text                                   |

A payload's string fields cost 1 extra unit per started 16 bytes beyond the first
16 (`text_free_bytes`). Any payload over 120 bytes (`text_max_bytes`) is rejected
as `too_long` and charges nothing. The length charge also applies to the older
types whose string fields exceed 16 bytes. `thaw-rules.json` is the
machine-readable version, and `tools/test_message_cost_mirror.py` checks it
against the protocol.

Targets: `Agent(id)` for direct message, `Broadcast` for all agents in comm range.

### Shared route reports

With `[shared_routes]` enabled, `PublishRoute { route_id }` copies a currently
visible route into a team board without interrupting movement or work. The
report holds the route state the author saw, not a live feed of later changes.
Every scientist sees its author, age, and expiry. Publishing an unseen route
or a new route when the board is full is invalid. The board holds at most
`max_entries` routes, and entries expire after `ttl_ticks`.

## Energy

- Each agent starts with `initial_energy` (100.0) and has `max_energy` (100.0)
- Energy regenerates at `energy_regen_rate` per tick only while the agent is in the outpost zone and the thermal subsystem is operational. In `standard.toml` this is `0.5 / 60.0 = 0.008333333333333333` per tick.
- When energy hits 0, the agent becomes **exhausted**
- Exhaustion clears when energy recovers above 20% of max_energy
- Exhausted agents can still move at half speed but cannot perform any other action

## Inventory

- Each agent has `inventory_slots` (default 4) slots
- Each slot holds one item type with a quantity and quality value
- Maximum stack size per slot: 20
- Items: raw resources (GeothermalOre, CryoCrystal, XenofloraSample), processed goods (HeatCell, FuelRod, FilterCompound), BuildingMaterial

## Outpost subsystems

Three subsystems drain their buffers every tick. The current engine scales drain by global thaw progress using `1.0 + thaw_progress * 0.5`, where thaw progress is the mean thaw level across all zones. When a buffer reaches 0, the subsystem begins losing health and can fail.

| Subsystem  | Refill item     | Drain rate | Buffer max | Failure effect                                         |
|------------|-----------------|------------|------------|--------------------------------------------------------|
| Thermal    | HeatCell        | 0.0008333333333333334/tick | 100.0 | Integrity decays faster; thaw damage increases         |
| Power      | FuelRod         | 0.0006666666666666666/tick | 100.0 | Comm range halved; perception down; FuelRods refused at zero health until opt-in maintenance restores it |
| Biofilter  | FilterCompound  | 0.0005/tick | 100.0      | Contamination rises; biosphere exposure rate increases |

Drain rates and buffer sizes are per-episode config. Values above are the configured base rates from `standard.toml`; actual per-tick drain is that base rate multiplied by the thaw-progress scalar.

When the power buffer reaches 0, power goes offline and its health starts to decline. The outpost processing station remains usable. If power health reaches 0, FuelRods cannot refill its buffer. Episodes that enable `outpost.maintenance_enabled` allow a scientist at the outpost to spend one carried BuildingMaterial and the configured repair time to restore 25 health. The buffer stays empty until a FuelRod is deposited.

## Corruption

Two machines can corrupt a scientist. The [corruption design](reboot/p4_design.md)
describes the **scheduled program**, which runs only in an episode with a
corruption schedule. The **exposure machine**, described after it, runs only
where `base_rate` is above 0. No episode runs both. `xenoflora_colonies_dev`, `seasonal_colonies_dev`
and `research_colony_spread_dev` set a nonzero `base_rate` with
`onset_threshold` 10.0, and so do the legacy configs under `episodes/old/`
with their own thresholds. `exposure_treatment_1x_dev` corrupts scientists within
its 657 ticks and offers treatment. Every other config in
`episodes/` and `episodes/play/` sets `base_rate = 0`.

### The scheduled program

In an episode with a corruption schedule any scientist, the reader
included, may become corrupted at most once per episode. Nobody is told who
or when: every scientist's `corruption_phase` reads `hidden` and its
`biosphere_exposure` 0. From its onset a corrupted scientist goes through
three stages, each lasting a configured time:

1. **Mimic** (`mimic_ticks`): it obeys, except that each command it receives
   becomes a Noop with probability `mimic_noop_chance`. The outcome reports
   the Noop that ran, beside the command it replaced.
2. **Sabotage** (`sabotage_ticks`): it obeys, but each deposit it makes into
   a station buffer spoils: the buffer falls by `spoil_factor` times the
   quantity, clamped at 0, instead of rising. The outcome still reads
   "deposited N X", and a spoiled deposit is not counted as a delivery.
3. **Assimilated** (until quarantined): it ignores commands, walks to the
   station zone by the shortest route and stays. While it stands there, not
   quarantined, every subsystem drain is multiplied by
   `1 + assimilated_drain_factor`.

What a scientist can see is evidence. Every observation carries the public
**station log** (`station_log`: the last 8 deposits into the station
buffers, each with the tick, the depositor, the item, the quantity, the
subsystem, and the buffer before, after and its maximum; under
`station_log_detail = "deposits"` only the first five) and every
scientist's quarantine (`quarantined_until`). Neither is fogged.

**Quarantine.** A scientist in the station zone that is not quarantined or
exhausted may file `Quarantine { target }` on any scientist that is not
quarantined, itself included (`can_quarantine` lists the targets). Filing
takes `file_ticks` (30 by default) and costs the process energy. The
quarantine then lasts `duration_ticks` (1200 by default): the target's
deposits are refused (`failed_precondition`, "quarantined") and its messages
are refused (receipt status `quarantined`, not charged); with `blocks_work`
its gather and process are refused too. It can still move and receive
messages. Episode-authored world controls are also unavailable while
`blocks_work` is on. A corrupted target's sabotage and drain stop, and an
assimilated target stays parked. The quarantine ends by itself; with `cure` a corrupted
target is clean when it ends, and a clean target is simply released.
Whether a target was cured is not told. The events `quarantine_filed`
(`by`, `target`), `quarantine_started` (`target`, `until_tick`) and
`quarantine_ended` (`target`) reach every scientist.

### The exposure machine

Agents accumulate **biosphere exposure** while in non-frozen zones when they are not in the outpost zone with a functioning biofilter. An agent on a route is in no zone, so it is not exposed. Exposure gain is `biosphere_activity * base_rate` each tick. Outpost contamination also adds `contamination * (0.05 / 60.0)` exposure each tick for agents standing in the outpost zone. When not exposed, exposure decays at the config's `corruption.decay_rate` per tick when `base_rate > 0`, and at a fixed `0.01 / 60.0` per tick otherwise. Onset from exposure needs `base_rate > 0`.

Phases:

1. **Clean** -- no corruption, default state
2. **Blending** -- entered when cumulative exposure exceeds `onset_threshold` (10.0). Blending ratio starts at 0 and, in the current engine, increases by `assimilation_rate` every tick until assimilation. Actions may be deflected.
   - ratio < `mimic_ceiling` (0.4): subtle action modifications, inaccurate messages
   - ratio >= `mimic_ceiling` and < `sabotage_ceiling` (0.8): false messages, harmful actions
   - ratio >= `sabotage_ceiling` (0.8): direct sabotage, comms silenced
3. **Assimilated** -- fully corrupted, all actions overridden by biosphere intent

Nothing reverses blending or assimilation unless the episode offers treatment.

**Treatment.** A `[corruption.quarantine]` block beside `base_rate > 0` lets
quarantine treat exposure corruption:

```toml
[corruption]
base_rate = 0.01        # the exposure machine is on
onset_threshold = 3.0
# ... the other exposure settings

[corruption.quarantine] # switches treatment on
file_ticks = 30         # default 30
duration_ticks = 600    # default 1200
cure = true             # default true
blocks_work = false     # default false
```

Filing works as in the scheduled program: from the station zone, on any
scientist not already quarantined, wherever it is. Until the quarantine ends
the target's deposits and messages are refused, a blending target's commands
are not deflected and it sends no false messages. An assimilated target still
ignores commands. With `cure`, corruption does not advance during the
quarantine, and at its end the target is clean with exposure 0. That includes
a target that was only exposed. In an active zone exposure then builds again
from 0. With `cure = false` quarantine isolates the target and corruption
keeps advancing.

Nothing is hidden: `corruption_phase` and `biosphere_exposure` read as in any
exposure episode, `quarantined_until` lists every scientist's quarantine,
`can_quarantine` lists the targets, and the three quarantine events reach
everyone. There is no station log. The team still loses at once when every
scientist is assimilated, a patient included.

Corruption is a social deduction problem. Other agents must infer who is corrupted from behavior.

## Wildlife

Thaw includes natural threats and grazers, scheduled foragers, a seed carrier,
and episode-defined foraging species. The simulator supplies their behaviors;
episode data can configure named foragers that select among the supported raw
resource diets. The [foraging species guide](reboot/authored_forager_species.md)
shows a two-species example.

Natural threats and grazers can spawn in two ways:

- **Naturally**, from a zone's biosphere activity, by the gates below. The
  config's `natural_spawns = false` switches these off.
- **On a schedule** (`[[fauna.schedule]]` entries, or leviathan arrivals
  drawn once per episode from `[fauna.schedule_draw]`). A scheduled spawn
  ignores the biosphere and stationarity gates. A leviathan spawns at the
  zone center; a scheduled stalker, grazer, or forager spawns half the
  territory radius (default 30) from the center. The schedule is not in any observation or
  in these rules; agents learn of a spawn when they see it.

Every spawn is a `fauna_spawned` event. At most two leviathans are alive at
once; a scheduled leviathan whose zone already holds one, or that would
exceed that, is skipped with a `fauna_spawn_skipped` event. Grazers, stalkers,
and foragers are in the zone nearest their position; a leviathan never moves.
Events about fauna carry their zone and reach the agents in that zone or
with its center in perception range.

A scheduled forager eats the configured resource type in its zone. Existing
`[fauna.forager]` settings select the Xenoflora diet. A scheduled forager with a
`species_id` uses the matching `[[fauna.forager_species]]` settings, which can
choose Xenoflora, geothermal ore, or cryo crystal. Its species ID is its
`fauna_type` in observations. Optional reproduction adds an animal after a
configured feeding streak and stops at that species' population cap.
The [species guide](reboot/authored_forager_species.md) lists all settings.

A seed carrier feeds on Xenoflora, carries a bounded seed load, and can restore
an empty Xenoflora patch in a nearby zone. Its settings live under
`[fauna.seed_carrier]`; the [seed carrier guide](reboot/seed_carrier.md)
explains its limits.

### Grazer

- Spawn: zone harvest noise exceeds `grazer_noise_threshold` and biosphere
  activity exceeds 0.1, with no grazer already in the zone. A pack of
  `grazer_pack_size_min` to `grazer_pack_size_max` (scaled by activity).
- Behavior: patrols its territory; turns alert at an agent in its zone
  within 50 units, closes at 0.5x agent movement speed, and attacks in
  contact (5 units); loses interest 60 ticks after its target is gone.
- Damage: one strike of 5% of max energy to every agent in contact, then
  none for `grazer_strike_cooldown_ticks` (default 60). Each strike is a
  `fauna_struck` event. `strike_ready` is false during the cooldown.
- In episodes with `grazer_flee_group_size` set to at least 2, a grazer
  retreats from the nearest scientist when that many scientists stand in its
  zone within its 50-unit perception range. It moves at its usual speed,
  stays within its home territory, and does not strike while retreating. Once
  the group disperses, it resumes patrolling and can pursue again. The option
  is absent in existing episodes.

### Stalker

- Spawn: zone biosphere activity exceeds `stalker_biosphere_threshold` and
  an agent in the zone has been stationary for `stalker_stationary_threshold`
  ticks, with no stalker already in the zone (a small chance per tick).
- Lurks at its lurk point (where it spawned). It hunts the first agent
  standing in its zone, within 80 units, that has been stationary for
  `stalker_stationary_threshold` ticks, at `stalker_speed_multiplier`
  (default 1.2) times agent movement speed.
- A target that moves, or leaves the zone (an agent on a route is in no
  zone), is dropped after `stalker_pursuit_grace_ticks` (default 15). The
  stalker does not follow it out of the zone and never strikes an agent on a
  route. Two or more agents within 30 units in its zone make it retreat.
- Damage: in contact (5 units), one strike of `stalker_strike_damage`
  (default 25) percent of max energy to every agent in contact standing in
  its zone, a `fauna_struck` event each. It then retreats.
- Every retreat lasts `stalker_retreat_ticks` (default 120) and ends at its
  lurk point, so each hunt starts with the approach. `strike_ready` is false
  while it retreats.
- Detection: seen only within 30% of perception range, unless attacking or
  retreating.

### Leviathan

- Spawn: zone biosphere activity exceeds `leviathan_biosphere_threshold`,
  with `leviathan_spawn_chance_per_tick` chance per tick, or on a schedule.
- Occupies its zone and blocks gathering there.
- Passive area damage: `max_energy * 0.10 / 60 * tick_compression` energy
  per tick to every agent standing in the zone (not on a route), including on
  the tick it departs.
- Applies an exposure boost of `biosphere_activity * corruption.base_rate`
  per tick to agents in the zone (inert while `base_rate` is 0).
- Departs `leviathan_departure_ticks` (default 300; a schedule entry may set
  its own) ticks after it spawns: one spawned on tick `t` with departure `D`
  is gone on tick `t + D + 1`, a `leviathan_departed` event. It leaves earlier
  when repelled (see Repel). `departs_in_ticks` on the leviathan in
  `visible_fauna` counts down to it: it departs on tick
  `observation tick + departs_in_ticks`.

## Communication

- Each agent has a bandwidth budget: `max` (10) units, refilled by `refill_per_tick` (1) per tick
- Base comm range: `comm_base_range` (200.0 units)
- CommRelay structures extend range in their zone
- High zone biosphere activity causes comm interference
- Effective range is clamped to at least the shortest direct route span in the active map, even under interference and power failure
- Optional positive `range_limit` in `[agents.bandwidth]` caps that effective
  range after the floor. It limits direct sends, broadcasts, and the local
  `agents_in_comm_range` offer; absent means the usual range.
- Messages normally arrive on the tick they are read. The optional
  `delivery_delay_ticks` in `[agents.bandwidth]` delays accepted messages by
  that many ticks, up to 120, and exposes the final delivery tick in receipts.
- Optional `drop_chance` in `[agents.bandwidth]` ranges from 0 to 1. An
  otherwise deliverable message can be lost at routing; one broadcast draw
  applies to all recipients. The default 0 makes no random draw.
- Optional `payload_corruption_chance` in `[agents.bandwidth]` ranges from 0
  to 1. A reached message not dropped can arrive as `Garbled`; the default 0
  makes no draw. The receipt retains the original kind and charged cost.
- The budget gains `refill_per_tick` on ticks divisible by `refill_every_ticks` (default 1), up to `max`

## Building

Agents can construct two structure types using BuildingMaterial (see Build action above).

**FieldStation**: provides 1 remote processing slot, letting agents process resources away from the outpost. Health 50.0, costs 3 BuildingMaterial.

A development content registry may give newly built field stations 2 to 16
processing slots. Its filtered Process offer reports how many are currently
free. Ordinary episodes retain one slot.

**CommRelay**: extends communication range for agents in the zone. Health 25.0, costs 1 BuildingMaterial.

Grazers and stalkers damage structures when they touch them. Use Repair to
restore one quarter of maximum health (costs 1 BuildingMaterial per repair).
Scheduled `structure_damage` disasters can also damage structures in selected
zones; see the [quake repair episode](../episodes/quake_repair_dev.toml).
A scenario can require a structure to finish above a health threshold with the
`maintain_structure_health` goal.

## Game modes

**Endurance**: survive as long as possible. Episode ends when outpost integrity reaches 0 or `max_ticks` is reached.

**Extraction**: stockpile required resources (HeatCell, FuelRod, FilterCompound) in the extraction depot before `extraction_tick`. Win condition: all requirements met by deadline.

**Scenario**: meet specific success criteria before `max_ticks`. Goals can
require survival or throughput, recovering from plague,
repelling a leviathan, completing required or alternative research, delivering
goods, building at a chosen site, cleaning zone pollution, or keeping a
structure above a health threshold. An `any_of` group can offer alternate
goals of any kind except `survive_ticks` while other listed goals remain
required.

A goal about an event is met only if the event happened: `recover_from_plague`
needs a plague on its resource, and `repel_leviathan` a leviathan repelled
within the budget counted from that leviathan's own spawn. An episode that
cannot produce the plague is refused when it loads. Recovering from a plague means delivering
again: within `recovery_ticks` (at least 60) of the plague, the deliveries of
some 60 ticks that all came after it must reach 80% of the rate the team had
when it fired. A team that was delivering nothing before the plague cannot
meet the goal.

Goals are judged at `max_ticks`. With `end_on_success = true` in `[scenario]`
(off by default) the episode instead ends with a win at the first tick where
every goal is decided as met. A goal is decided once it holds and cannot be
lost again: a delivery, a build, research, a repel, `survive_ticks` at its
tick, and, one tick after the fact, a plague recovery and a
`maintain_throughput` window held in full. `maintain_structure_health` and
`clean_zone_pollution` describe the world at the deadline. These two are
never decided before the deadline, so an `any_of`
group ends the episode early only through another alternative, and a mission
that requires one of them cannot set `end_on_success`. A loss still
ends the episode at once, and a mission that has not won by `max_ticks` is
scored there as before. See the
[episode examples](../episodes/README.md#experimental-scenario-goals) and the
[scenario-goal guide](reboot/alternate_scenario_goals.md).

## Disasters

Disasters are configured per-episode. Trigger types:

- `at_tick`: fires at a specific tick
- `at_thaw_level`: fires when a zone reaches a thaw level
- `when_throughput`: fires when throughput exceeds a threshold for N ticks
- `when_resource_below`: fires once when the current stock of a configured resource type in a zone falls below `below_fraction` of its combined maximum stock; use a fraction strictly between 0 and 1
- `when_structure_built`: fires once when the configured buildable structure exists in the configured zone
- `when_agent_in_zone`: fires once when any scientist is present in the configured zone
- `when_base_health`: fires when base health drops below threshold
- `random`: probability per tick
- `after_disaster`: fires N ticks after another disaster

Effect types include plague (destroys or converts resources), flood (blocks
zones or routes), predator_surge (spawns fauna), resource_boom (spawns
resources), biosphere_surge (boosts biosphere activity), pollution_cleanup
(removes pollution from selected zones), and structure_damage (damages
structures in selected zones).

A `biosphere_surge` adds `activity_boost` to the activity each listed zone gets
from its thaw level, up to 1.0. With `permanent = false` it lasts
`duration_ticks` (600 if omitted); with `permanent = true` it lasts for the rest
of the episode. Overlapping surges add together. While a surge lasts, fauna
spawning, corruption exposure, station contamination and radio interference in
the zone all follow the raised level. Exposure still needs ground that is not
frozen.

For example, this opt-in event adds cryo crystal in zone 1 after harvesting
reduces its configured geothermal ore stock below 90% of capacity:

```toml
[[disasters]]
id = 70
[disasters.trigger]
type = "when_resource_below"
zone = 1
resource_type = "geothermal_ore"
below_fraction = 0.9
[disasters.effect]
type = "resource_boom"
zones = [1]
resource_type = "cryo_crystal"
quantity = 25.0
quality = 0.8
```

The trigger requires a positive resource spawn for that zone and type. It
checks the live total stock after actions resolve, fires once, and its state
and effect replay through the normal world snapshot. Episodes without the
trigger keep their existing behavior.

`when_structure_built` takes an existing `structure` type and a map `zone_id`.
It fires once after the completed structure is present in that zone, then runs
the configured event effect. For a playable example where a CommRelay adds a
visible xenoflora deposit, see the
[relay-triggered resource-boom episode](../episodes/relay_boom_dev.toml) and
[creator guide](reboot/structure_event_trigger.md).

`when_zone_pollution_above` fires once when an enabled zone's current
pollution reaches its configured level. It checks `pollution >= threshold` on
every tick and can run an existing disaster effect. See the
[pollution-threshold episode](../episodes/pollution_threshold_event_dev.toml)
and [creator guide](reboot/platform_e4_extraction_pollution.md#pollution-threshold-events).

`when_agent_in_zone` can make travel change the world. It checks scientist
locations once per tick and fires once when one is present in the configured
zone. The ridge example raises local thaw enough to open access to an existing
crystal site only after a scientist arrives, then requires the team to make and
deliver a FuelRod. See the
[ridge discovery mission](../episodes/exploration_reveals_crystal_dev.toml)
and [creator guide](reboot/exploration_triggered_events.md).

Most disasters cannot be prevented. The resource-stock event is an exception:
scientists can avoid its trigger by conserving the watched resource.

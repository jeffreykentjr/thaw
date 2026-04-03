# Thaw Rulebook

Reference for agent authors. All numbers are defaults from `GameParams`; an episode config may override them. Query the `rules` control command or inspect `RegistrationResponse.episode.params` for the active values.

## World model

The world is a graph of **zones** connected by **routes**. Each zone has a terrain type, thaw level (0.0 to 1.0), and biosphere activity level. Thaw progresses outward from thaw centers over time. Terrain transitions: frozen -> thawing -> thawed -> flooded -> overgrown.

An **outpost** sits in one zone. It has three subsystems (thermal, power, biofilter), a processing station, and optional extraction depot. If integrity reaches 0, the episode ends.

## Actions

All multi-tick actions lock the agent for their duration. Submitting a different action cancels the ongoing one. An exhausted agent cannot start any action except Move (at half speed).

### Noop

Do nothing for one tick. Energy cost: 0. Duration: 1 tick.

### Move

Move toward a target position.

- Energy cost: `base_move_cost * distance * terrain_cost` per tick of movement (flooded=2x, overgrown=1.5x)
- Duration: `distance / movement_speed` ticks (movement_speed = 2.0 units/tick)
- Preconditions: not exhausted (but exhausted agents can move at half speed); route between zones must be traversable
- Agent velocity is set toward the target each tick; movement is continuous

### Gather

Harvest raw resources from a resource node.

- Energy cost: `base_gather_cost * node.harvest_noise`
- Duration: `gather_duration` (15) ticks
- Range: `gather_range` (15.0 units)
- Preconditions: within range of an accessible node with quantity > 0; zone is not blocked by a leviathan; agent has an empty inventory slot; not exhausted
- Yields: up to 5 units of the raw resource type per completion
- Side effect: increases zone harvest noise (attracts grazers)

### Process

Convert raw resources into processed goods at a processing station (outpost or field station).

- Energy cost: `base_process_cost` (2.0)
- Duration: `process_duration` (30) ticks
- Range: `interact_range` (10.0 units) from station
- Preconditions: station has an open processing slot; agent has a raw resource in the specified inventory slot; agent has an empty slot for output; not exhausted

Processing recipes:

| Input             | Output          | Yield factor |
|-------------------|-----------------|--------------|
| GeothermalOre     | HeatCell        | 0.8          |
| CryoCrystal       | FuelRod         | 0.6          |
| XenofloraSample   | FilterCompound  | 0.7          |

Output quantity = floor(input_quantity * quality * yield_factor), minimum 1.

Set `building_material: true` on the Process action to produce BuildingMaterial instead. Any raw resource type works. Yield: output = input_quantity (quality ignored, 1:1).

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

### Repair

Repair a damaged structure (field station or comm relay).

- Energy cost: `base_repair_cost` (1.5)
- Duration: `repair_duration` (20) ticks
- Range: `interact_range` (10.0 units)
- Preconditions: within range of a damaged structure; agent has BuildingMaterial; not exhausted
- Consumes 1 BuildingMaterial per repair action

### Repel

Contribute to repelling a leviathan from a zone.

- Energy cost: `base_repel_cost` (5.0)
- Duration: `repel_duration` (30) ticks
- Preconditions: agent is in a zone occupied by a leviathan; not exhausted

Repel is cooperative. When `repel_threshold` (default 3) distinct agents each complete a Repel action within `repel_window` (default 120) ticks, the leviathan departs. A single agent cannot repel a leviathan alone.

### SendMessage

Send a message to a specific agent or broadcast.

- Energy cost: 0
- Duration: 1 tick (instant)
- Preconditions: sufficient bandwidth remaining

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

Targets: `Agent(id)` for direct message, `Broadcast` for all agents in comm range.

## Energy

- Each agent starts with `initial_energy` (100.0) and has `max_energy` (100.0)
- Energy regenerates at `energy_regen_rate` (0.5) per tick while in the outpost zone (if thermal subsystem is operational)
- When energy hits 0, the agent becomes **exhausted**
- Exhaustion clears when energy recovers above 20% of max_energy
- Exhausted agents can still move at half speed but cannot perform any other action

## Inventory

- Each agent has `inventory_slots` (default 4) slots
- Each slot holds one item type with a quantity and quality value
- Maximum stack size per slot: 20
- Items: raw resources (GeothermalOre, CryoCrystal, XenofloraSample), processed goods (HeatCell, FuelRod, FilterCompound), BuildingMaterial

## Outpost subsystems

Three subsystems drain their buffers every tick. When a buffer reaches 0, the subsystem fails.

| Subsystem  | Refill item     | Drain rate | Buffer max | Failure effect                                         |
|------------|-----------------|------------|------------|--------------------------------------------------------|
| Thermal    | HeatCell        | 0.05/tick  | 100.0      | Integrity decays faster; thaw damage increases         |
| Power      | FuelRod         | 0.04/tick  | 100.0      | Processing offline; comm range halved; perception down |
| Biofilter  | FilterCompound  | 0.03/tick  | 100.0      | Contamination rises; biosphere exposure rate increases |

Drain rates and buffer sizes are per-episode config. Values above are from `standard.toml`.

## Corruption

Agents accumulate **biosphere exposure** while in zones where biosphere_activity exceeds `exposure_threshold` (0.3). Exposure decays at `decay_rate` (0.02/tick) when not exposed.

Phases:

1. **Clean** -- no corruption, default state
2. **Blending** -- entered when cumulative exposure exceeds `onset_threshold` (10.0). Blending ratio starts at 0 and increases at `assimilation_rate` (0.005/tick) while exposed, decays otherwise. Actions may be deflected.
   - ratio < `mimic_ceiling` (0.4): subtle action modifications, inaccurate messages
   - ratio >= `mimic_ceiling` and < `sabotage_ceiling` (0.8): false messages, harmful actions
   - ratio >= `sabotage_ceiling` (0.8): direct sabotage, comms silenced
3. **Assimilated** -- fully corrupted, all actions overridden by biosphere intent

Corruption is a social deduction problem. Other agents must infer who is corrupted from behavior.

## Fauna

Three fauna types, each with different spawn conditions and behavior.

### Grazer

- Spawn: zone harvest noise exceeds `grazer_noise_threshold` (5.0)
- Spawns in packs of `grazer_pack_size_min` (2) to `grazer_pack_size_max` (6)
- Behavior: dormant -> patrolling -> alert (agents nearby) -> hunting -> attacking -> retreating
- Damage: 5% max energy per contact
- Speed: 0.5x agent movement speed

### Stalker

- Spawn: zone biosphere_activity exceeds `stalker_biosphere_threshold` (0.6) AND an agent is stationary for `stalker_stationary_threshold` (60) ticks
- Behavior: lurks near stationary agents, ambush attacks
- Detection: only visible at 30% of normal perception range
- Damage: 25% max energy per contact
- Speed: 1.5x agent movement speed

### Leviathan

- Spawn: zone biosphere_activity exceeds `leviathan_biosphere_threshold` (0.9), with `leviathan_spawn_chance_per_tick` (0.0001) random chance
- Occupies an entire zone, blocking all resource access in that zone
- Passive area damage: 10% max energy per tick to all agents in the zone
- Applies 2x corruption exposure boost to agents in the zone
- Departs after `leviathan_departure_ticks` (300) ticks, or when repelled by `repel_threshold` (3) coordinated agents within `repel_window` (120) ticks

## Communication

- Each agent has a bandwidth budget: `max` (10) units, refilled by `refill_per_tick` (1) per tick
- Base comm range: `comm_base_range` (200.0 units)
- CommRelay structures extend range in their zone
- High zone biosphere activity causes comm interference
- Messages delivered to the recipient's inbox on the next tick

## Building

Agents can construct two structure types using BuildingMaterial (see Build action above).

**FieldStation**: provides 1 remote processing slot, letting agents process resources away from the outpost. Health 50.0, costs 3 BuildingMaterial.

**CommRelay**: extends communication range for agents in the zone. Health 25.0, costs 1 BuildingMaterial.

Structures can be damaged by fauna and decay. Use Repair to restore health (costs 1 BuildingMaterial per repair).

## Game modes

**Endurance**: survive as long as possible. Episode ends when outpost integrity reaches 0 or `max_ticks` is reached.

**Extraction**: stockpile required resources (HeatCell, FuelRod, FilterCompound) in the extraction depot before `extraction_tick`. Win condition: all requirements met by deadline.

**Scenario**: meet specific success criteria before `max_ticks`. Criteria types: survive_ticks, maintain_throughput, detect_corruption, recover_from_plague, repel_leviathan.

## Disasters

Disasters are configured per-episode. Trigger types:

- `at_tick`: fires at a specific tick
- `at_thaw_level`: fires when a zone reaches a thaw level
- `when_throughput`: fires when throughput exceeds a threshold for N ticks
- `when_base_health`: fires when base health drops below threshold
- `random`: probability per tick
- `after_disaster`: fires N ticks after another disaster

Effect types: plague (destroys/converts resources), flood (blocks zones/routes), predator_surge (spawns fauna), resource_boom (spawns resources), biosphere_surge (boosts biosphere activity).

Agents cannot prevent disasters. They can only mitigate the consequences.

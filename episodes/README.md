# Episode configs

The curated multi-world collection is in `episodes/play/`. See
[continuous player controls](../docs/play/continuous_play.md) and
[world authoring and verification](../tools/worlds/README.md).

An episode file describes one playable world: its map, resources, outpost
demands, team size, clock, and stopping condition. The shipped episodes vary
many parts of the world, including resource supply, changing conditions,
scientist count, environmental threats, and what the team must accomplish.
Episodes can add a small set of bounded world controls, such as a one-use
button that releases a route gate. They do not define arbitrary new game rules.

Pass a config file to the simulator, or use its name with the Python runners:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml
.venv/bin/python tools/baselines/heuristic_agent.py \
    --config latstress_1x --seed 42 --synchronous --no-realtime
```

## Choose a starting episode

| Example | What it lets you explore |
|---|---|
| `nansen_first_supply.toml` | Four named scientists supply Station Nansen's heat, power, and filtration before a one-minute simulated deadline using Gather, Process, and Deposit. Start with the [player guide](../docs/play/player_guide.md). |
| `route_phased.toml` | The default connected world and a good first look at movement, gathering, processing, and keeping the outpost supplied. |
| `level0_1x`, `level1_1x` | Two baseline resource and demand settings. |
| `econ_m*_1x` | A range of resource and outpost-demand pressures. |
| `latshort_1x`, `latstress_1x` | Short and demanding runs for testing fast control loops. |
| `old/validation_extraction.toml`, `demand/validation_extraction_demand.toml` | Compare one- and two-scientist teams racing to deliver three HeatCells, three FuelRods, and three FilterCompounds before tick 500. |
| `flood_econ133_1x`, `thaw_econ133_1x` | Routes changing under floods and resource availability changing with thaw. |
| `flood_route_supply_dev.toml` | A flood closes the preferred vent route while an alternate source remains open. See the [flood calibration](../docs/reboot/flood_route_calibration.md). |
| `flood_recovery_supply_dev.toml`, `flood_recovery_supply_control_dev.toml` | A flood isolates a planned waypoint; recover through another route to the same supply vent. See the [recovery calibration](../docs/reboot/flood_recovery_calibration.md). |
| `route_storm_dev.toml`, `cold_snap_dev.toml`, `weather_cleaned_ecology_dev.toml`, `weather_thaw_access_dev.toml` | Scheduled weather can slow routes, tire scientists, change recovery and radio reach, alter resource growth and local thaw, or add and wash away pollution over time. |
| `weather_supply_econ_off.toml`, `weather_supply_econ_on.toml` and their `level0` counterparts | Research calibration candidates with an endurance horizon, a matched alternate route and optional severe slowdown. The tight weather-on candidate has no completing reference yet; the controls and easier profile have development playthroughs. No mission criteria or benchmark admission are authored here; see the [frozen weather screen](../rebuttal/runs/arxiv_weather_supply_20261101/README.md). |
| `four_seasons_dev.toml` | A Xenoflora patch cycles through dormancy, spring recovery, summer growth, and slower autumn recovery. See the [four-season ecology guide](../docs/reboot/four_season_ecology.md). |
| `seed_carrier_supply_dev.toml` | A seed carrier replenishes the scientist's isolated patch so it can supply a FilterCompound. See the [seed-carrier guide](../docs/reboot/seed_carrier.md). |
| `forager_carrier_supply_dev.toml` | A forager consumes the carrier-restored patch, making its supply temporary. See the [forager calibration](../docs/reboot/forager_carrier_calibration.md). |
| `shared_seasons_dev.toml` | Two resource sites follow the same named, uneven-length season calendar but recover at different rates. See the [season-cycle guide](../docs/reboot/four_season_ecology.md#let-several-sites-share-a-named-calendar). |
| `spec_1x`, `nonstat_1x`, `scale4_1x` | Specialist roles, resource depletion, and a larger scientist team. |
| `role_handoff_{normal,reversed}_dev.toml` | Matched cache-handoff tasks with swapped gather and process specialties; see the [role screen](../docs/reboot/role_handoff_screen.md). |
| `levm3_1x`, `stkm2_1x` | Fauna encounters in controlled development and evaluation conditions. |
| `direct_raw_handoff_dev.toml` | A fast gatherer hands its ore straight to a fast processor with GiveRaw so a HeatCell reaches the station before the deadline; neither can finish alone in time. |
| `shared_route_report_dev.toml` | Scientists see only 40 units. A scout walks to the basin and publishes the blocked ridge route with PublishRoute; the teammate at the station reads it from the shared route board until the report expires. |
| `team_task_board_dev.toml` | One scientist posts a note on the team task board, a teammate claims and releases it, and the note expires after 15 ticks. |
| `outpost_maintenance_dev.toml` | The station starts without power, so the power subsystem loses health. A scientist makes BuildingMaterial and restores 25 health with Maintenance. |
| `garbled_radio_dev.toml` | Every delivered message arrives as a Garbled payload (`payload_corruption_chance = 1.0`); the sender's receipt reads `corrupted`. |
| `radio_range_limit_dev.toml` | Radio reaches 50 units (`range_limit`), less than the 70 units between sites: scientists in one zone can talk, a teammate one zone away is out of range. |
| `grazer_group_retreat_dev.toml` | A scheduled grazer retreats while two scientists stand together in its zone (`grazer_flee_group_size = 2`) and closes in on one left alone. |
| `custom_material_extraction_dev.toml` with `registry_custom_materials.toml` | An extraction mission whose depot requires a registry good: gather Obsidian, make Ceramic, and stockpile it in the extraction depot before the extraction tick (`extraction.required_goods`). |
| `stkm2_witness_1x_dev` | A 657-tick fauna determinism fixture using the first round of the historical schedule. |
| `corrm3_1x`, `corrm3quiet_1x` | Hidden corruption and quarantine conditions. These are research conditions with matched controls. |
| `processing_yield_research_dev.toml` with `registry_recipe_options.toml` | Try recipes at the station, fund the research yield bonus, and blend CryoCrystal with Xenoflora. See the [processing recipe guide](../docs/reboot/registry_processing_recipes.md). |
| `custom_material_economy_dev.toml` with `registry_custom_materials.toml` | Gather creator-defined Obsidian and process it into Ceramic without a per-material Rust variant. This free-play demo has no mission objective; see the [custom materials guide](../docs/reboot/custom_materials.md) for its current limits. |
| `custom_material_research_dev.toml` with `registry_custom_materials.toml` | Make Ceramic, deliver it to pay for a research choice, then use the unlocked Silica-to-Glass recipe and deliver Glass to win. See the [custom materials guide](../docs/reboot/custom_materials.md#unlock-a-custom-recipe-with-research). |
| `custom_material_delivery_dev.toml` with `registry_custom_materials.toml` | Gather Obsidian, process it into Ceramic, and deliver Ceramic to win; this registry also refills the thermal buffer with the deposited Ceramic. See the [custom materials guide](../docs/reboot/custom_materials.md). |
| `lua_custom_material_delivery_dev.toml` with `registry_custom_materials.toml` and `lua_custom_raw_deposit.lua` | Use the scan control to trigger Lua creation of registered Obsidian; gather it, make Ceramic, and deliver Ceramic to win. See the [Lua deposit guide](../docs/reboot/lua_dynamic_deposits.md). |
| `custom_raw_delivery_dev.toml` with `registry_custom_materials.toml` | Gather creator-named Blue Moon Ice, make Frostglass with a creator-defined recipe, and deliver it to win. The mission uses the episode as written and the normal Gather, Process, and Deposit actions. See the [custom materials guide](../docs/reboot/custom_materials.md#make-a-new-resource-and-win-a-mission). |
| `custom_material_relay_dev.toml` with `registry_custom_materials.toml` | Make Ceramic from Obsidian and use it to build a CommRelay in the basin. The relay's construction cost comes from the registry; see the [custom materials guide](../docs/reboot/custom_materials.md#build-with-a-custom-good). |
| `custom_material_repair_dev.toml` with `registry_custom_materials.toml` | Build a CommRelay with Ceramic, let a scheduled quake damage it, then repair it with Glass. The registry configures a separate repair material; see the [custom materials guide](../docs/reboot/custom_materials.md#repair-with-a-custom-good). |
| `resource_cache_interaction_dev.toml` | Travel to an empty CryoCrystal site, use its one-use control to stock the cache, then gather, process, and deliver a FuelRod. See the [authored interaction guide](../docs/reboot/authored_player_interactions_guide.md#add-a-player-operated-control). |
| `custom_material_buffer_dev.toml` with `registry_custom_materials.toml` | Gather Obsidian and process it into Ceramic, then use the offered Deposit action to refill the outpost's thermal buffer at ten points per Ceramic. This mechanic demo has no mission objective; see the [custom materials guide](../docs/reboot/custom_materials.md#refill-an-outpost-subsystem). |
| `ecology_research_choice_dev.toml` | Experimental research paths change resource deposits while extraction pollution spreads to neighboring zones and slows seasonal regrowth. See the [scenario guide](../docs/reboot/ecology_research_choice.md). |
| `pollution_cleanup_off_dev.toml`, `pollution_cleanup_on_dev.toml` | Experimental delivery missions compare a tiny spill with a larger spill that a teammate can observe and clean. These are development candidates, not calibrated benchmark tasks. |
| `processing_pollution_dev.toml` | A short production-and-cleanup task: processing fuel creates pollution, and gathering xenoflora cleans the zone. See the [pollution guide](../docs/reboot/platform_e4_extraction_pollution.md#pollution-from-processing). |
| `pollution_cleanup_event_dev.toml` | Geothermal extraction pollutes the outpost zone, then a scheduled cleanup event lowers it. See the [pollution event guide](../docs/reboot/platform_e4_extraction_pollution.md#scheduled-cleanup-events). |
| `pollution_threshold_event_dev.toml` | Two geothermal gathers cross a pollution level and trigger one-shot cleanup. See the [pollution threshold guide](../docs/reboot/platform_e4_extraction_pollution.md#pollution-threshold-events). |
| `xenoflora_colonies_dev.toml` | A seeded patch spreads through connected, thawed zones, reaching a second habitat after the first colony grows. See the [resource spread guide](../docs/reboot/resource_colony_spread.md). |
| `seasonal_colonies_dev.toml` | The same shared calendar that changes habitat growth can pause colony spread during dormancy and allow dispersal during a later phase. See the [seasonal spread guide](../docs/reboot/resource_colony_spread.md#let-a-shared-season-pause-or-boost-dispersal). |
| `research_colony_spread_dev.toml` | Depositing a HeatCell or FuelRod commits one of two research choices that changes Xenoflora dispersal. This free-play example has no victory objective. See the [research and colony guide](../docs/reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal). |
| `play/research_fieldwork.toml` | A local human mission across eighteen ridge sites: deliver heat to fund research, operate a research-locked field control, open the crossing and thaw its resources, then deliver power and biofilter supplies. See the [player walkthrough](../docs/play/continuous_play.md#open-the-living-basin) and [creator guide](../tools/worlds/README.md). |
| `pollution_cleanup_goal_dev.toml` | A short ecology mission asks the team to mine geothermal ore, then gather Xenoflora until local pollution falls below the goal. See the [cleanup-goal guide](../docs/reboot/pollution_cleanup_goal.md). |
| `pollution_damaged_habitat_dev.toml` | Geothermal pollution directly erodes local Xenoflora stock until the team cleans the zone; the mission starts from a full patch and proves both the loss and the legal cleanup route. See the [pollution guide](../docs/reboot/platform_e4_extraction_pollution.md#pollution-damage-to-living-stock). |
| `forager_population_dev.toml` | A forager reproduces after sustained feeding, up to a configured population cap. See the [forager population guide](../docs/reboot/forager_population.md). |
| `authored_forager_species_dev.toml` | Two episode-defined species forage on different resources and one reproduces while food lasts. See the [authored species guide](../docs/reboot/authored_forager_species.md). |
| `seed_carrier_dev.toml` | A distinct seed carrier stores seeds while feeding, then restores an empty Xenoflora patch in a nearby zone. See the [seed carrier guide](../docs/reboot/seed_carrier.md). |
| `research_travel_speed_dev.toml` | Experimental research unlocks a 50% travel-speed increase. See the [travel research guide](../docs/reboot/research_travel_speed.md). |
| `fog_sighting_zone1_dev.toml`, `fog_sighting_zone2_dev.toml` | Experimental twin missions hide one geothermal site in one of two locations. A scout can report what it sees to a teammate. These are development candidates, not calibrated benchmark tasks. |
| `research_radio_range_dev.toml` | A HeatCell research choice extends team radio and travel speed; a FuelRod choice lowers power drain. Either choice wins. See the [radio research guide](../docs/reboot/research_communication_range.md). |
| `tech_choice_dev.toml` with `lua_research_thaw.lua` | A committed research branch gradually thaws its matching zone and opens existing resource sites. This mechanic demo has no mission objective; see the [Lua research guide](../docs/reboot/lua_research_world_rules.md). |
| `research_structure_unlock_dev.toml` | A HeatCell research choice unlocks CommRelay construction, while a FuelRod choice unlocks FieldStation construction. See the [structure unlock guide](../docs/reboot/research_structure_unlock.md). |
| `research_route_unlock_dev.toml` | Completing thermal research opens an existing route to a CryoCrystal site. See the [route event guide](../docs/reboot/research_route_events.md). |
| `exploration_reveals_crystal_dev.toml` | Reaching Relay Ridge triggers a thaw surge that opens access to a frozen CryoCrystal site; gather it, make a FuelRod, and deliver it to win. See the [exploration and thaw guide](../docs/reboot/exploration_triggered_events.md). |
| `weather_thaw_access_dev.toml` | A warming spell gradually opens Relay Ridge's frozen CryoCrystal seam; reach it, make a FuelRod, and deliver it to win. See the [scheduled weather guide](../docs/reboot/scheduled_weather_effects.md#weather-can-warm-or-refreeze-a-zone). |
| `research_build_thaw_unlock_dev.toml` | Thermal research, a completed CommRelay, and a thawed basin together open a route to a CryoCrystal site. See the [combined event guide](../docs/reboot/event_condition_composition.md). |
| Generated research mission | Create a seeded technology tree, including an exclusive early choice with later research gated by that branch, then check that a real team can win. Start with the [generated research guide](../docs/reboot/platform_g1_slice.md#check-whether-a-generated-mission-is-playable). |
| `deliver_goods_dev.toml` | A short scenario goal that asks the team to deliver one processed FuelRod into the outpost's power buffer. The human-seat viewer shows live delivery progress; see the [mission progress guide](../docs/reboot/scenario_progress_viewer.md). |
| `repel_coordination_{1,3}_dev.toml` | Matched development missions for one or three scientists repelling a leviathan. See the [coordination candidate](../docs/reboot/repel_coordination_candidate.md); this is not a calibrated benchmark. |
| `operate_ice_gate_dev.toml` | Use a visible one-use control to release a route gate and start a resource event, then gather CryoCrystal and deliver a FuelRod. See the [interaction guide](../docs/reboot/authored_player_interactions_guide.md) and [event guide](../docs/reboot/event_condition_composition.md). |
| `operate_ice_gate_dev.toml` with `lua_control_thaw.lua` | Use the second, Lua-only control to start a thaw pulse on the Cryo Shelf. See the [Lua guide](../docs/reboot/platform_k6_slice.md#react-to-a-player-used-control). |
| `cache_shelf_life_dev.toml` | A runnable storage example where CryoCrystal and GeothermalOre spoil at different rates. See the [cache shelf-life guide](../docs/reboot/cache_shelf_life.md). |
| `cache_handoff_spoilage_off_dev.toml`, `cache_handoff_spoilage_on_dev.toml` | Matched two-scientist delivery candidates for studying when shared raw stock spoils. They are not yet calibrated benchmarks; see the [handoff design](../rebuttal/runs/arxiv_storage_handoff_20261103/README.md). |
| `build_relay_dev.toml` | A short construction scenario that asks the team to build a CommRelay in the Meltwater Basin. The human-seat viewer shows whether the relay is built; see the [mission progress guide](../docs/reboot/scenario_progress_viewer.md). |
| `quake_repair_screen_{on,off}_dev.toml` | Paired two-scientist development missions with and without a quake, for testing construction and visible repair under sampled delays. See the [candidate record](../rebuttal/runs/arxiv_quake_repair_candidate_20261103/README.md). |
| `structure_repair_dev.toml` | Stalkers damage a CommRelay, and the team repairs it before the deadline to keep it above the mission's health target. |
| `quake_repair_dev.toml` | A scheduled quake damages a CommRelay in one zone; the team repairs it before the deadline. See the [quake guide](../docs/reboot/quake_structure_damage.md). |
| `seeded_crater_storm_dev.toml` | A generated crater-shaped map slows the remote-start route in a route storm. Rebuild other layouts and hazards from the same settings with the [seeded map guide](../docs/reboot/seeded_world_layouts.md). |
| `alternate_scenario_goals_dev.toml` | The team can win by delivering a FuelRod or building a CommRelay. The human-seat viewer groups the live alternatives under "Complete either." See the [scenario goal guide](../docs/reboot/alternate_scenario_goals.md). |
| `relay_boom_dev.toml` | Building a CommRelay in the Meltwater Basin triggers a xenoflora resource boom there. |

Configs with `_1x` use base-tick timing. A config marked `Generated ... Do not
hand-edit` is rewritten by the script named in its header.

## Experimental scenario goals

[`build_relay_dev.toml`](build_relay_dev.toml) is a construction-goal example:
gather a resource, process one BuildingMaterial, travel to the Meltwater Basin,
and build a CommRelay before the deadline. See the
[construction-goal guide](../docs/reboot/build_structure_goal.md).

[`structure_repair_dev.toml`](structure_repair_dev.toml) makes structure
condition part of the mission. Stalkers damage the relay through contact, and
the team must repair it so it meets the required health fraction at the
deadline. See the
[structure repair guide](../docs/reboot/structure_repair_mission.md).

[`alternate_scenario_goals_dev.toml`](alternate_scenario_goals_dev.toml) offers
two ways to complete the mission: build the relay or deliver a FuelRod. The
[human-seat mission panel](../docs/reboot/scenario_progress_viewer.md) groups
the options under "Complete either," and the
[alternate goals guide](../docs/reboot/alternate_scenario_goals.md) explains
how choice groups combine with other required goals.

[`relay_boom_dev.toml`](relay_boom_dev.toml) composes that construction loop
with a one-shot event: after the CommRelay is complete, a resource boom adds a
visible xenoflora deposit to the basin. See the
[structure-trigger guide](../docs/reboot/structure_event_trigger.md).

[`deliver_goods_dev.toml`](deliver_goods_dev.toml) is a small scenario authoring
example: gather the local Cryo Crystal, process it into a FuelRod, and deliver
one FuelRod to the outpost before the deadline. Its `deliver_item_quantity`
goal can be changed to require a different positive quantity of HeatCells,
FuelRods, or FilterCompound. See the
[scenario-goal reference](../docs/rulebook.md#research-choices-and-goals).
From the repository root, run:

```sh
cargo run --bin thaw-sim -- --config episodes/deliver_goods_dev.toml
```

A controller must perform the Gather, Process, and Deposit actions for the
scenario to pass.

[`alternate_scenario_goals_dev.toml`](alternate_scenario_goals_dev.toml) lets
the team win by delivering one FuelRod, building a CommRelay, or committing
either research focus. `any_of` can mix goals of any kind except
`survive_ticks`; other top-level goals remain required. Add
`end_on_success = true` under `[scenario]` to end a mission at the tick its
goals are met instead of at `max_ticks`
([rules](../docs/api.md)). See the
[scenario goal guide](../docs/reboot/alternate_scenario_goals.md).

[`pollution_cleanup_goal_dev.toml`](pollution_cleanup_goal_dev.toml) is an
ecology objective: geothermal Gather raises pollution in the outpost zone, and
Xenoflora Gather cleans it. Its `clean_zone_pollution` criterion wins when the
zone is at or below its configured maximum by the deadline. The live goal
progress includes a pollution value only in seats that currently see the
target zone. See the [cleanup-goal guide](../docs/reboot/pollution_cleanup_goal.md).

[`tech_choice_dev.toml`](tech_choice_dev.toml) demonstrates an opt-in branching
research choice. Its thermal branch cuts thermal drain and increases the
CryoCrystal haul per Gather action and its recovery rate; its power branch cuts
power drain and does the same for geothermal ore. The research tree and generated
research-task families are early capabilities, not a general world-generation
system. Their current limits and example commands are in the
[research tree walkthrough](../docs/reboot/platform_e2_slice.md) and
[generated research task guide](../docs/reboot/platform_g1_slice.md).

[`research_colony_spread_dev.toml`](research_colony_spread_dev.toml) has two
deposit-triggered research choices that change how quickly Xenoflora spreads
through connected sites. It combines research with the shared season calendar;
the episode demonstrates mechanics and has no mission victory objective. See
the [research and colony guide](../docs/reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal).

The optional [`lua_research_thaw.lua`](../thaw-sim/content/lua_research_thaw.lua)
rule makes either research choice change its matching frozen resource zone.
This demonstrates a creator-authored climate rule using existing zones and
resource sites; it does not add new climate systems or resource types. Run the
[research and thaw walkthrough](../docs/reboot/lua_research_world_rules.md)
from the repository root.

[`research_structure_unlock_dev.toml`](research_structure_unlock_dev.toml)
uses a two-branch choice to unlock a CommRelay or FieldStation. The filtered
`can_build.buildable` list reports whether construction is available, and a
locked build request leaves the team's materials untouched. See the
[structure unlock guide](../docs/reboot/research_structure_unlock.md).

[`research_radio_range_dev.toml`](research_radio_range_dev.toml) lets the team
choose between longer team radio and lower power drain. The radio effect only
starts after a HeatCell deposit commits that branch; the offered recipient list
then includes a teammate beyond the original range. Its
[guide](../docs/reboot/research_communication_range.md) covers the multiplier
and how observation and delivery use the same range.

[`ecology_research_choice_dev.toml`](ecology_research_choice_dev.toml) combines
a choice between two research paths with pollution that slows seasonal
xenoflora recovery. Pollution spreads into neighboring zones, and the optional
radio-loss setting can reduce team communication range. The [scenario
guide](../docs/reboot/ecology_research_choice.md) includes a free live test of both
routes, which produce different resource deposits. It demonstrates a composed
development scenario, not an arbitrary game definition or a benchmark
condition.

[`ecology_research_regrowth_dev.toml`](ecology_research_regrowth_dev.toml) adds
a research unlock that doubles xenoflora recovery while retaining season and
pollution effects. Its [walkthrough](../docs/reboot/ecology_research_effect.md)
shows the effect and the short live save/restore test.

[`processing_pollution_dev.toml`](processing_pollution_dev.toml) makes each
successfully produced fuel unit add local pollution. Gather xenoflora to clean
the zone, then deliver a FuelRod to complete the task. The [pollution guide](../docs/reboot/platform_e4_extraction_pollution.md#pollution-from-processing)
explains the optional setting and its current limits.

[`pollution_cleanup_event_dev.toml`](pollution_cleanup_event_dev.toml) lets an
episode schedule a bounded pollution cleanup in selected existing zones.
Gather geothermal ore before tick 8, then watch the event reduce the visible
local value. The [pollution event guide](../docs/reboot/platform_e4_extraction_pollution.md#scheduled-cleanup-events)
explains the config and limits.

[`weather_cleaned_ecology_dev.toml`](weather_cleaned_ecology_dev.toml) combines
pollution from geothermal extraction with a timed rain that gradually cleans
the outpost zone. One scientist gathers the ore while a teammate processes and
delivers a FuelRod; the rain is needed to satisfy the pollution goal. The
[weather guide](../docs/reboot/scheduled_weather_effects.md) explains how to
set a bounded pollution change on any selected zone.

[`xenoflora_colonies_dev.toml`](xenoflora_colonies_dev.toml) begins with a
full xenoflora patch, an empty neighboring site, and a second empty site beyond
it. Every two ticks, a stocked colony adds three units to an accessible
neighboring site along a map route. The new patch can spread on a later pulse,
so by tick 6 the far habitat has started to colonize. The
[resource spread guide](../docs/reboot/resource_colony_spread.md) covers
starting stocks, thresholds, capacity, and route connectivity.

[`forager_population_dev.toml`](forager_population_dev.toml) adds a simple
food-and-population loop. A forager consumes xenoflora from the same finite
patch scientists harvest. After three consecutive feeding ticks it produces
another forager, up to four animals in the episode. Remove
`[fauna.forager.reproduction]` to keep the scheduled animal but disable births.
The [forager population guide](../docs/reboot/forager_population.md) describes
the controls and limits.

[`authored_forager_species_dev.toml`](authored_forager_species_dev.toml) shows two named species sharing the built-in foraging behavior. One eats Xenoflora and can reproduce; the other targets geothermal ore and moves faster. Species names appear in observations, and each species keeps its own settings. This mechanic demo has no mission victory objective. See the [authored foraging species guide](../docs/reboot/authored_forager_species.md).

[`seed_carrier_dev.toml`](seed_carrier_dev.toml) adds a different wildlife
interaction: a scheduled seed carrier eats from one Xenoflora patch, stores a
bounded seed load, then restores a depleted patch in a nearby zone. Its
capacity, deposit size, and search range are episode settings. The
[seed carrier guide](../docs/reboot/seed_carrier.md) explains the limits and
the runnable configuration.

[`processing_yield_research_dev.toml`](processing_yield_research_dev.toml) shows
research increasing the output of one built-in recipe after the choice is
committed. This is a mechanic demo with no mission victory objective. Run it
with the optional
[`registry_recipe_options.toml`](../thaw-sim/content/registry_recipe_options.toml)
to offer an alternate product and a recipe that combines CryoCrystal with
Xenoflora. The [recipe guide](../docs/reboot/registry_processing_recipes.md)
shows the command and how to define the blend; the
[research guide](../docs/reboot/research_processing_yield.md) explains the
original example and its effective yield.

[`research_travel_speed_dev.toml`](research_travel_speed_dev.toml) shows a
research choice that makes scientists travel faster between zones. The
[guide](../docs/reboot/research_travel_speed.md) explains the opt-in movement
benefit and the effective speed reported to each scientist.

[`research_route_unlock_dev.toml`](research_route_unlock_dev.toml) starts with
the crossing to a CryoCrystal site closed; completing thermal research opens
it. The [route event guide](../docs/reboot/research_route_events.md) shows the
typed effect and its route-ID validation.

[`research_build_thaw_unlock_dev.toml`](research_build_thaw_unlock_dev.toml)
requires three things on the same tick: thermal research is committed, a
CommRelay is complete in the basin, and the basin has thawed enough. Only then
does its event open the crossing. The
[combined event guide](../docs/reboot/event_condition_composition.md) explains
how to compose existing event conditions.

The experimental
[pollution cleanup rule](../thaw-sim/content/lua_pollution_cleanup.lua)
reduces pollution in existing zones, which can restore local xenoflora recovery
and, when configured, radio reach. See the
[Lua guide](../docs/reboot/platform_k6_slice.md#adjust-pollution-in-existing-zones).

## Authoring and extending

Episode TOML can combine the world settings supported by the simulator. Data
registries validate content that uses existing compiled handlers. To add a
new built-in behavior, follow the [mechanic authoring template](../templates/mechanic/README.md).
For experiments, limited Lua rules can change resource nodes, routes, local
thaw and pollution, and research-driven resource placement. The runnable
[thaw-front task](../docs/reboot/platform_k6_slice.md#composing-route-gates-and-recovery-race-the-thaw)
combines route gates and local recovery. These effects build on existing game
content; they do not create new action types or arbitrary simulation systems.

The node rule can adjust the regrowth, current quantity, or quality of existing
resources. From the repository root, try the regrowth example:

```sh
cargo run --bin thaw-sim -- --config episodes/route_phased.toml \
  --lua-mod thaw-sim/content/lua_xenoflora_regrowth.lua
```

Replace the script path with
[`lua_xenoflora_depletion.lua`](../thaw-sim/content/lua_xenoflora_depletion.lua)
to try the quantity example, or with
[`lua_high_grade_cryo.lua`](../thaw-sim/content/lua_high_grade_cryo.lua) to
raise the quality of existing cryo crystal nodes. These node scripts see a read-only
resource-node list and can change only the recovery rate, current quantity, or
quality of existing nodes. These node scripts are separate from route rules,
which can gate existing paths, and research-responsive rules, which can
add a bounded deposit of an existing resource to an existing zone. See the
[Lua rule guide](../docs/reboot/platform_k6_slice.md#lua-resource-regrowth-rule),
[route gates](../docs/reboot/platform_k6_slice.md#lua-route-gates), and
[research-driven deposits](../docs/reboot/lua_research_world_rules.md).
Lua remains experimental and cannot add custom action types, event types, or
resource types.

## Reproduction configs

The rest of this directory includes older experiment configs, generated
families, and schedules retained for reproducing previous results. Files under
`old/` and configs named for past campaigns are historical examples, not the
recommended starting point.

The `schedules/` directory contains solver-generated schedules retained for
reproducibility. The determinism witness and its reference files are documented
in the [simulator guide](../docs/reboot/engine.md).

## Experimental environment example

[`race_the_thaw_dev.toml`](race_the_thaw_dev.toml) pairs with the
[`race the thaw Lua rule`](../thaw-sim/content/lua_race_the_thaw.lua) for a
short three-zone demonstration. The thaw front opens the next route and
increases xenoflora recovery in the zone it reaches. Its task is to process
CryoCrystal from the outer ridge and deliver one FuelRod to the extraction
depot by tick 80. This composes existing experimental effects; it does not
define new terrain or resource types. Run it from the repository root with:

```sh
cargo run --bin thaw-sim -- --config episodes/race_the_thaw_dev.toml \
  --lua-mod thaw-sim/content/lua_race_the_thaw.lua
```

See the [Lua mechanic guide](../docs/reboot/platform_k6_slice.md#composing-route-gates-and-recovery-race-the-thaw)
for what the script changes and its limits.

An episode with an accessible `xenoflora_sample` node in zone 1 can opt into a
scheduled forager with this `[fauna]` extension:

```toml
[fauna.forager]
consumption_per_tick = 1.0
perception_range = 30.0
speed_multiplier = 1.0

[[fauna.schedule]]
kind = "forager"
zone = 1
at_tick = 2
```

This optional forager moves to the nearest accessible xenoflora node it senses in its zone and
consumes from the same finite node quantity scientists gather. It stops when
the node is empty and resumes if the node recovers. Its spawn, movement, feeding
and resource depletion are filtered by the seat's sight. This development
option demonstrates one built-in behavior that can be enabled in an episode.
It is a development example, not a user-authored script or a certified
benchmark condition.

Older configs, generated families, and schedules remain in this directory for
reproducing past experiments. Use the examples above when starting a new
experiment; the historical families are not maintained as general templates.

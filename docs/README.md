# Thaw documentation

Thaw gives research teams a real-time multi-agent world they can configure,
run, inspect, and extend. Start with the path that matches your work.

## Explore what Thaw can do

- [Platform overview](../README.md): feature summary and quick-start routes.
- [Episode configs](../episodes/README.md): choose a world, learn which settings
  can be configured, and find example episodes.
- [Game rules](rulebook.md): actions, resources, environmental systems, and
  conditions agents encounter.
- [Watch and replay episodes](../thaw-viewer/README.md): native and browser
  viewer, live streams, recordings, and the human seat.

## Play as a human or host games

Start with the [Station Nansen player guide](play/player_guide.md) for the
fictional crew, basic controls, and a four-scientist introductory mission.
The [world bible](lore/README.md) contains the full approved setting, crew
backstories and relationships, campaign frames, and fiction-to-mechanics ledger.

The [human and hosted play roadmap](play/README.md) is the current plan for a
learnable game and public demo. It distinguishes the local human seat available
today from proposed continuous commander and hosted play.

- [Thaw gameplay and client work](play/thaw.md): realtime sessions, commander
  knowledge, standing orders, difficulty, tutorials, and human affordances.
- [Byplay 2.0 game server](play/byplay2.md): guest and account flows, public and
  private rooms, player APIs for humans and bots, supervision, and source reuse.
- [Hosting cost reference](play/hosting_costs.md): portable deployment and AWS
  infrastructure, capacity, and traffic estimates.
- [LLM-player cost reference](play/llm_costs.md): historical Bedrock usage per
  scientist, failed attempts, and current small-to-frontier model projections.

## Try, train, or evaluate agents

- [Python environments and adapters](../openreward/PYTHON_API.md): local
  synchronous experiments, snapshots, Gymnasium, PettingZoo, Inspect, and
  verifiers interfaces.
- [ZMQ protocol reference](api.md): connect a client directly to the simulator.
- [Model storage and recipes](reboot/model_economy_tools.md) and
  [construction controls](reboot/model_infrastructure_tools.md): run advanced
  episodes through model-facing tools, including custom materials and replay.
- [Feasibility tools](feasibility_tools_overview.md): inspect whether resource
  and timing requirements can be met in an episode.
- [Research motivation](research-motivation.md): the coordination questions
  Thaw is designed to support.

## Make a world play differently

Start with an [episode config](../episodes/README.md). Thaw already lets you
compose different goals, research paths, supply chains, and environmental
changes from supported game pieces. Each example below is runnable.

- **Give the team alternate ways to win.** A mission can accept either a
  delivery or a structure built at a chosen site. Try the
  [`alternate_scenario_goals_dev.toml`](../episodes/alternate_scenario_goals_dev.toml)
  episode and the [scenario goal guide](reboot/alternate_scenario_goals.md).
- **Repair a structure under attack.** Grazers and stalkers can damage
  structures they touch, and a scenario can require the team to repair one
  above a chosen health threshold. Try the
  [`structure_repair_dev.toml`](../episodes/structure_repair_dev.toml) episode
  and the [structure-repair guide](reboot/structure_repair_mission.md). A
  scheduled quake can also damage structures in a selected zone; try the
  [quake-repair mission](../episodes/quake_repair_dev.toml) and its
  [creator guide](reboot/quake_structure_damage.md).
- **Make exploration change the world.** Reaching a zone can trigger a
  supported world event. In this [ridge mission](../episodes/exploration_reveals_crystal_dev.toml),
  reaching Relay Ridge triggers a thaw surge that opens access to the existing
  crystal supply. See the
  [exploration-trigger guide](reboot/exploration_triggered_events.md).
- **Make research reshape the world.** Branching choices can unlock structures
  and recipes, change travel speed or production and gathering yield, extend
  team radio, add resource deposits, improve ecosystem recovery, or thaw a
  resource zone with an authored Lua rule. Try the
  [`research_radio_range_dev.toml`](../episodes/research_radio_range_dev.toml)
  episode and its [radio guide](reboot/research_communication_range.md). Start
  with
  the [research-driven thaw example](../thaw-sim/content/lua_research_thaw.lua)
  and its [guide](reboot/lua_research_world_rules.md), or use
  [`research_structure_unlock_dev.toml`](../episodes/research_structure_unlock_dev.toml)
  and the [research tree walkthrough](reboot/platform_e2_slice.md), which also
  shows two research branches that improve different raw-resource hauls.
- **Create generated science missions.** Seeded technology graphs can be
  checked in the live simulator with a legal-action playthrough and a passive
  control. See the [generated research guide](reboot/platform_g1_slice.md#check-whether-a-generated-mission-is-playable).
- **Generate different maps and route hazards.** Choose a crater or ridge
  layout, then add a resource plague or a route storm from a named seed. Start
  with the [runnable crater and storm example](../episodes/seeded_crater_storm_dev.toml)
  and the [seeded map guide](reboot/seeded_world_layouts.md).
- **Add player-operated controls to a mission.** Episode authors can offer a
  one-use control that opens a route gate or adds a small amount to an existing
  resource node, and use it to start a world event. Try the [ice-gate mission](../episodes/operate_ice_gate_dev.toml)
  and read the [interaction guide](reboot/authored_player_interactions_guide.md)
  and [event guide](reboot/event_condition_composition.md).
- **Shape an ecosystem.** Combine pollution, seasonal growth, weather, and
  resource colonies. Pollution can slow Xenoflora recovery or erode the stock
  already growing in a polluted zone. Try the
  [polluted habitat mission](../episodes/pollution_damaged_habitat_dev.toml)
  and its [creator guide](reboot/platform_e4_extraction_pollution.md#pollution-damage-to-living-stock).
  Run
  [`ecology_research_choice_dev.toml`](../episodes/ecology_research_choice_dev.toml)
  with the [ecology guide](reboot/ecology_research_choice.md), or try the
  [spreading colony episode](../episodes/xenoflora_colonies_dev.toml) and its
  [guide](reboot/resource_colony_spread.md). For a four-season growth cycle,
  try [`four_seasons_dev.toml`](../episodes/four_seasons_dev.toml) and its
  [guide](reboot/four_season_ecology.md).
- **Configure wildlife.** Scheduled foragers share food with scientists and
  reproduce while their patch lasts. Episode authors can define named species
  with different supported diets, movement, feeding rates, and population caps.
  Try the [population example](../episodes/forager_population_dev.toml), the
  [two-species example](../episodes/authored_forager_species_dev.toml), and the
  [species guide](reboot/authored_forager_species.md). A seed carrier can move
  seed cargo from a stocked patch to replenish a nearby empty one; see the
  [seed carrier example](../episodes/seed_carrier_dev.toml) and its
  [guide](reboot/seed_carrier.md).
- **Design supply chains.** Registry recipes can offer alternate products and
  require several raw ingredients. Raw goods can also have different storage
  lifetimes. Try the
  [recipe registry](../thaw-sim/content/registry_recipe_options.toml) and its
  [creator guide](reboot/registry_processing_recipes.md), or read the
  [cache shelf-life guide](reboot/cache_shelf_life.md).
- **Add custom materials.** A registry can declare a new raw good, its
  processed product, and a recipe, then use the existing Gather and Process
  actions to make it. Try the [Obsidian-to-Ceramic example](../episodes/custom_material_economy_dev.toml)
  with its [registry](../thaw-sim/content/registry_custom_materials.toml) and
  [guide](reboot/custom_materials.md). A research-gated example shows a team
  delivering Ceramic to commit a research choice, unlock a Glass recipe, and
  win by delivering Glass. A separate delivery example needs no research tree:
  the [Blue Moon Ice to Frostglass mission](../episodes/custom_raw_delivery_dev.toml).
  Another episode uses Ceramic to build a CommRelay, so a custom supply chain
  can produce both mission cargo and infrastructure. Another uses Ceramic to
  refill the thermal buffer. Set `outpost_buffer` and `outpost_buffer_amount`
  on a processed item to target thermal, power, or biofilter; see the
  [custom materials guide](reboot/custom_materials.md).
- **Change the world during a run.** Scheduled weather can drain scientists'
  energy while they work in a storm, as well as change energy recovery,
  selected resource growth, route speed, and team radio range. A storm can add
  pollution to a zone, while rain can wash it from a site over several ticks.
  Other events can start a resource boom or open a route
  after the team picks the right research, builds a relay, and thaws the basin.
  Try the [rain-cleanup mission](../episodes/weather_cleaned_ecology_dev.toml),
  the [weather episode](../episodes/cold_snap_dev.toml), and its
  [creator guide](reboot/scheduled_weather_effects.md), the
  [relay-triggered resource boom](../episodes/relay_boom_dev.toml), or the
  [research, relay, and thaw route](../episodes/research_build_thaw_unlock_dev.toml).
  For a scheduled hazard that damages structures, see the
  [quake-repair mission](../episodes/quake_repair_dev.toml).
  The [environment guide](reboot/platform_e4_extraction_pollution.md) shows
  scheduled and threshold-triggered cleanup.
- **React to pollution pressure.** A chosen pollution level can fire a cleanup
  event. A mission can also ask the team to clean a chosen zone before a
  deadline. Try the
  [`pollution_threshold_event_dev.toml`](../episodes/pollution_threshold_event_dev.toml)
  example or the
  [`pollution_cleanup_goal_dev.toml`](../episodes/pollution_cleanup_goal_dev.toml)
  mission, with the
  [event guide](reboot/platform_e4_extraction_pollution.md#pollution-threshold-events)
  and [mission guide](reboot/pollution_cleanup_goal.md).

These features reuse supported structures, resources, actions, triggers, and
effects. They let creators compose substantially different play. New behavior
outside the supported pieces still requires simulator code.

## Authoring tools and further reading

- [Lua resource rules](reboot/platform_k6_slice.md): change recovery or
  quantity for existing nodes, add built-in resources to existing zones, change
  pollution or local thaw, respond to player-used controls, and compose route
  gates with other supported effects.
  See runnable examples for
  [regrowth](../thaw-sim/content/lua_xenoflora_regrowth.lua),
  [depletion](../thaw-sim/content/lua_xenoflora_depletion.lua),
  [research-driven deposits](reboot/lua_research_world_rules.md), and the
  [scripted thaw front](../episodes/race_the_thaw_dev.toml) and
  [research-driven local thaw](../thaw-sim/content/lua_research_thaw.lua). A
  [control-triggered thaw rule](../thaw-sim/content/lua_control_thaw.lua) works
  with the [ice-gate episode](../episodes/operate_ice_gate_dev.toml).
  The [custom-material mission](../episodes/lua_custom_material_delivery_dev.toml)
  combines a Lua trigger with a player control to reveal a registered resource
  during play.
- [Content registry](reboot/platform_k3_slice.md), [scenario manifests](reboot/platform_k4_slice.md),
  and [condition modifiers](reboot/platform_k5_slice.md): configuration
  building blocks and their current boundaries.
- [Mechanic authoring template](../templates/mechanic/README.md) and [first
  authoring walkthrough](reboot/platform_a1_slice.md): describe and validate
  supported content.
- [Gameplay authoring skill](../docs/gameplay_authoring.md): a short
  agent workflow for finding examples, choosing an extension point, and
  documenting a playable change.
- [Platform roadmap](reboot/platform_roadmap.md): proposed ways to broaden
  world systems, scenario generation, and extension tools.
- [Pixel replay and dataset export](../tools/pixel/README.md): offline,
  seat-filtered frames and LeRobot data for research workflows.

## Research program and implementation records

These documents track the benchmark study and engineering. They are useful for
understanding evidence and design decisions, but are not required to run Thaw.

- [Current research status](reboot/STATUS.md): active work, completed results,
  and open decisions.
- [Research program overview](reboot/MANIFESTO.md): the mechanics study, its
  evidence rules, and program boundaries.
- [Mechanic cards](reboot/mechanics.md): evidence requirements and records for
  benchmark mechanics.
- [Agent architectures](reboot/agents.md): evaluated controller setups and
  agent-facing interfaces.
- [Simulator and replay design](reboot/engine.md): determinism, snapshots,
  transports, and the spectator stream.
- [Human play and client design](reboot/client.md): browser client and human
  seat implementation.
- [Running experiments](reboot/running.md): local runs, concurrent sims, and
  paid campaign procedure.
- [Model construction controls](reboot/model_infrastructure_tools.md): optional
  construction, repair and maintenance actions for headless research.
- [Model roster and pricing](reboot/model_roster.md): research model and cost
  assumptions.
- [Pixel research plan](reboot/pixel_dataset_roadmap.md): recorded-image data
  scope and future dataset work.

The rest of `docs/reboot/` contains study specifications, implementation
notes, screenshots, and run records. The [archive index](archive/README.md)
links documentation from earlier project stages.

## Paper record

The following support the ICLR 2027 paper. Reboot work reads them but does not
change them; [paper/CONTRIBUTING.md](../paper/CONTRIBUTING.md) governs edits.

- [Submission handoff](ICLR_2027_HANDOFF.md)
- [Plan of record](plan_of_record_iclr_2027.md)
- [Retired claims](retired_claims.md)
- `experiments/`, `../paper/`, `../paper/docs/`, `../tools/paper/`, and
  `../rebuttal/`

## Contributor reference

[CONTRIBUTING.md](../CONTRIBUTING.md) and [CONTRIBUTING.md](../CONTRIBUTING.md) describe repository
workflows and contributor rules.

# Thaw

![Station Nansen on Arrhenius b: the frozen outpost and the advancing thaw front](docs/thaw-banner.jpg)

Thaw is a configurable, real-time world for studying how teams of AI agents
coordinate. Scientists explore a changing planet, gather and process resources,
keep an outpost running, and respond to environmental threats. The simulation
keeps moving while an agent decides, so slow decisions have a visible cost.

To try the same world as a player, start with the
[offline desktop preview](thaw-viewer/README.md#play-an-offline-expedition).
For a browser session with other controllers, see the
[Station Nansen player guide](docs/play/player_guide.md).

The [world bible](docs/lore/README.md) develops Arrhenius b, Station Nansen,
the crew's histories and relationships, the changing basin, and campaign frames.

## What research teams can do

### Available

- **Study coordination under pressure.** Run teams with separate observations,
  changing resources, limited communication, real-time clocks, and shared goals.
- **Shape an episode.** Configure the map, team, resources, station demands,
  time limit, and scenario goals in TOML. Change what the team can see and how
  the world changes with fog, thaw, floods, resource depletion, fauna, and
  hidden corruption. Episodes can also place one-use controls that open a
  gated route or add a bounded amount to an existing resource node. Events can
  react to play: for example, reaching a ridge can warm a frozen resource site,
  as in the [ridge mission](episodes/exploration_reveals_crystal_dev.toml).
- **Train and evaluate agents.** Use the direct ZMQ interface or local Python
  environments, including Gymnasium and PettingZoo adapters. Compare exact-tick
  results and task outcomes.
- **Play alongside agents.** Connect a person through the browser seat and
  combine human and AI controlled scientists.
- **Inspect the world.** Watch a live episode, compare what different scientists
  can see, and replay a recording in the native or browser viewer.
- **Branch an experiment.** Save a simulator snapshot, try an intervention, and
  resume from the same state to compare outcomes.
- **Add a player-operated world control.** The [ice-gate mission](episodes/operate_ice_gate_dev.toml)
  puts a visible control in the base. Scientists open a gated crossing, reach a
  CryoCrystal site, and start an event that adds another deposit. The team can
  then make a FuelRod. The [interaction guide](docs/reboot/authored_player_interactions_guide.md)
  explains control setup and limits; the [event guide](docs/reboot/event_condition_composition.md)
  shows how a used control can start a world event.
  A second, Lua-only control can change local thaw; run the same episode with
  [`lua_control_thaw.lua`](thaw-sim/content/lua_control_thaw.lua)
  and read the [Lua guide](docs/reboot/platform_k6_slice.md#react-to-a-player-used-control).
  A control can also require committed research, so a new branch of the tech
  tree can unlock a route switch or another authored world intervention.
- **Open frozen resource sites as the world warms.** In the [Relay Ridge
  mission](episodes/exploration_reveals_crystal_dev.toml), arrival triggers a
  thaw surge that makes an existing crystal site gatherable. See the
  [exploration event guide](docs/reboot/exploration_triggered_events.md).
- **Add materials to a supply chain.** The content registry can define a new
  raw good, processed product, and recipe that use existing Gather and Process
  actions. Try the [Obsidian-to-Ceramic free-play episode](episodes/custom_material_economy_dev.toml),
  the [Ceramic delivery mission](episodes/custom_material_delivery_dev.toml), or
  [Blue Moon Ice to Frostglass delivery mission](episodes/custom_raw_delivery_dev.toml),
  all using the [creator guide](docs/reboot/custom_materials.md). In the
  [research mission](episodes/custom_material_research_dev.toml), delivering
  Ceramic commits a research choice that unlocks a Glass recipe. Another
  mission uses Ceramic to build a relay at the basin
  ([custom-cost relay mission](episodes/custom_material_relay_dev.toml)).
  A [repair mission](episodes/custom_material_repair_dev.toml) uses Glass to
  restore a quake-damaged relay, with repair material set separately from its
  construction cost.
  The [buffer example](episodes/custom_material_buffer_dev.toml) shows Ceramic
  refilling the outpost's thermal buffer through the regular deposit action.
  In the [scripted Ceramic mission](episodes/lua_custom_material_delivery_dev.toml),
  a player scan triggers Lua to reveal registered Obsidian that is not listed
  in the episode resources. The team can then make and deliver Ceramic.

### Experimental

- **Give the team alternate ways to win.** A mission can accept either a
  delivery, a structure built at a chosen site, or specific research choices.
  The human seat shows the progress for each path. Try the
  [alternate-goals episode](episodes/alternate_scenario_goals_dev.toml), then
  see the [scenario goal guide](docs/reboot/alternate_scenario_goals.md). The
  human-seat mission panel marks required goals and groups the alternatives
  under "Complete either."
- **Repair a structure under attack.** Grazers and stalkers can damage
  structures they touch, and a mission can require a team to repair one above
  a chosen health threshold. Try the
  [structure-repair episode](episodes/structure_repair_dev.toml) and read the
  [structure-repair guide](docs/reboot/structure_repair_mission.md). A
  scheduled quake can also damage a structure in a selected zone; try the
  [quake-repair mission](episodes/quake_repair_dev.toml) and its
  [creator guide](docs/reboot/quake_structure_damage.md).
- **Make research change the plan.** Branching and hidden research can unlock
  structures and recipes, speed up travel, change production, add resource
  deposits, open routes, or improve ecosystem recovery. A tech choice can
  speed recovery of a selected raw resource while the episode's seasons,
  pollution, and weather still apply. Start with
  [`tech_choice_dev.toml`](episodes/tech_choice_dev.toml), then try the
  [structure unlock](episodes/research_structure_unlock_dev.toml) and
  [research-triggered route](episodes/research_route_unlock_dev.toml) examples
  with the [structure unlock guide](docs/reboot/research_structure_unlock.md)
  and [route-event guide](docs/reboot/research_route_events.md). A single
  research node can combine several benefits, as shown in the
  [research tree walkthrough](docs/reboot/platform_e2_slice.md#combine-benefits-on-a-research-branch).
  A committed research choice can also change how quickly a resource colony
  spreads; see the
  [research colony example](episodes/research_colony_spread_dev.toml) and its
  [guide](docs/reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal).
  A radio branch can also extend how far scientists can message each other;
  try the [radio research mission](episodes/research_radio_range_dev.toml) and
  its [guide](docs/reboot/research_communication_range.md).
  Research can also unlock player-operated controls, connecting a tech choice
  directly to an intervention in the world; see the
  [interaction guide](docs/reboot/authored_player_interactions_guide.md#add-a-player-operated-control).
  Seeded research missions can also be checked in the live simulator with
  legal actions; see the
  [generated mission guide](docs/reboot/platform_g1_slice.md#check-whether-a-generated-mission-is-playable).
- **Shape an ecosystem.** Pollution can spread between zones, affect
  communication and regrowth, and directly erode living Xenoflora stock. Teams
  can clean it by harvesting Xenoflora. Try the
  [polluted habitat mission](episodes/pollution_damaged_habitat_dev.toml) and
  its [creator guide](docs/reboot/platform_e4_extraction_pollution.md#pollution-damage-to-living-stock).
  Resource colonies can also spread into connected habitats. Run
  [`ecology_research_choice_dev.toml`](episodes/ecology_research_choice_dev.toml)
  or [`xenoflora_colonies_dev.toml`](episodes/xenoflora_colonies_dev.toml),
  and see the [ecology guide](docs/reboot/ecology_research_choice.md) and
  [colony guide](docs/reboot/resource_colony_spread.md). A committed research
  choice can speed up that spread; try
  [`research_colony_spread_dev.toml`](episodes/research_colony_spread_dev.toml).
  Cleanup can also be the mission: lower pollution in a chosen zone before the
  deadline. Try the
  [cleanup-goal episode](episodes/pollution_cleanup_goal_dev.toml) and its
  [guide](docs/reboot/pollution_cleanup_goal.md). Scheduled foragers
  also eat from the same Xenoflora patches as scientists and reproduce while
  food lasts; try the
  [population example](episodes/forager_population_dev.toml) and its
  [guide](docs/reboot/forager_population.md). A distinct seed carrier can
  carry seeds from a stocked patch and replenish an empty patch in a nearby
  zone;
  try [the example](episodes/seed_carrier_dev.toml) and its
  [guide](docs/reboot/seed_carrier.md).
- **Configure distinct wildlife species.** Episode authors can define named
  foragers with different diets, movement, feeding rates, and population caps.
  Try [`authored_forager_species_dev.toml`](episodes/authored_forager_species_dev.toml)
  and see the [species guide](docs/reboot/authored_forager_species.md).
- **Schedule weather across zones and routes.** Timed effects can change local
  energy recovery, drain scientists working in a storm, change weather-sensitive
  resource growth, slow travel, reduce radio reach, and clean or spread
  pollution over time. Warming or cold spells can also change local thaw and
  open or refreeze resource sites; see the
  [thawing ridge mission](episodes/weather_thaw_access_dev.toml). Try
  [`weather_cleaned_ecology_dev.toml`](episodes/weather_cleaned_ecology_dev.toml),
  [`cold_snap_dev.toml`](episodes/cold_snap_dev.toml), and the
  [scheduled weather guide](docs/reboot/scheduled_weather_effects.md).
- **Generate different zone layouts and route hazards.** A named seed can
  build a crater or ridge map and place a resource plague or route storm. Run
  the [crater and storm example](episodes/seeded_crater_storm_dev.toml), or
  create another layout with the [seeded map guide](docs/reboot/seeded_world_layouts.md).
- **Make habitat growth and colonization seasonal.** Sites can use their own
  repeating growth cycles, or share one named calendar with uneven phases,
  different recovery patterns, and seasonal colony spread. Try the
  [four-season example](episodes/four_seasons_dev.toml) or the
  [shared-calendar growth example](episodes/shared_seasons_dev.toml) and the
  [seasonal colony example](episodes/seasonal_colonies_dev.toml), then read the
  [season-cycle guide](docs/reboot/four_season_ecology.md) and
  [colony-spread guide](docs/reboot/resource_colony_spread.md).
- **Build a supply chain.** Content data can add alternate processing routes
  and recipes that need several ingredients. Raw goods can spoil at different
  rates while stored. Try the
  [recipe registry](thaw-sim/content/registry_recipe_options.toml) and its
  [creator guide](docs/reboot/registry_processing_recipes.md), or read the
  [cache shelf-life guide](docs/reboot/cache_shelf_life.md).
- **Trigger world events during play.** Completing a relay can start a resource
  boom. A research choice, a built relay, and a thawed basin can work together
  to open a route. Pollution can trigger cleanup when it crosses a threshold,
  or an episode can schedule cleanup for a chosen zone. Try the
  [relay-triggered resource boom](episodes/relay_boom_dev.toml) and read its
  [creator guide](docs/reboot/structure_event_trigger.md), try the
  [research, relay, and thaw route](episodes/research_build_thaw_unlock_dev.toml),
  the [pollution-threshold event](episodes/pollution_threshold_event_dev.toml),
  or the [scheduled cleanup event](episodes/pollution_cleanup_event_dev.toml).
- **Script changes to existing world pieces.** Lua rules can alter resource
  nodes, adjust pollution and local thaw, react to research, add registered raw
  deposits, gate routes, and respond to player-used controls. See the
  [Lua guide](docs/reboot/platform_k6_slice.md), its
  [research-driven deposit and thaw examples](docs/reboot/lua_research_world_rules.md),
  and the [scripted thaw front](episodes/race_the_thaw_dev.toml). Use the
  [mechanic authoring template](templates/mechanic/README.md) when adding a
  supported built-in mechanic.
- **Use recorded pixels as research data.** Per-scientist replay views and
  LeRobot export are available for controlled offline experiments. Pixel-based
  agent evaluation is a separate capability and is not provided by export.
- **Play a local expedition.** Command the crew or one scientist in isometric
  and first-person views, with standing orders and delivered radio. Start with
  [the player guide](docs/play/continuous_play.md), view
  [the multi-world gallery and reel](docs/play/richer_worlds.md#recorded-demonstrations),
  or [author a level and appearance pack](tools/worlds/README.md).

### Planned

- **Learn and play a hosted game.** The [human and hosted play roadmap](docs/play/README.md)
  separates Thaw's continuous commander play, standing orders, and tutorial work
  from Byplay 2.0's accounts, rooms, and hosting. It includes infrastructure and
  historical LLM-player cost references.
- **Create wholly new mechanics and world pieces.** Current content and script
  hooks compose supported actions, structures, resources, event triggers, and
  effects. New action types, resource types, and open-ended simulation systems
  still need code. The [creator roadmap](docs/reboot/platform_roadmap.md) tracks
  the work toward broader authored games.

## Choose a starting point

### Play an offline expedition

The Linux and Apple silicon Mac preview includes eight story missions and six challenge layouts.
Fetch the [game art with Git LFS](thaw-viewer/README.md#start-here), then build
from the repository root with Rust and the [native dependencies](thaw-viewer/README.md#play-an-offline-expedition).

```sh
cargo run --release --manifest-path thaw-viewer/Cargo.toml --features expedition -- --expedition
```

Start with **First supply**. Keep the three companions and the Learning pace.
Press Enter to enter the station, then Enter to start the clock. Press O,
then 1 to send Fourier for heat. Kepler and Margulis supply power and filters.
For a longer route, choose **The far shore** and take a second scientist to the lake.
The simulation runs inside the game. No server, account or model API is needed.

### Try a complete episode

The one-command quick start builds the simulator, runs a scripted team, saves a
recording, and prints commands for watching it:

```sh
pip install pyzmq msgpack toml
scripts/quickstart.py
```

For a shorter run without recording or the viewer bridge:

```sh
scripts/quickstart.py --smoke
```

See [episode configs](episodes/README.md) to choose or customize a world.

### Run or evaluate an agent

The local Python API provides synchronous reset, step, snapshot, and restore
operations for agent experiments. Its guide also covers the Gymnasium,
PettingZoo, Inspect, and verifiers adapters:

- [Python environments and adapters](openreward/PYTHON_API.md)
- [ZMQ protocol reference](docs/api.md)
- [Game rules](docs/rulebook.md)

The direct scripted baseline is a useful end-to-end example:

```sh
.venv/bin/python tools/baselines/heuristic_agent.py \
    --config latstress_1x --seed 42 --synchronous --no-realtime
```

For model controllers, `tools/baselines/llm_agent.py` supports centralized or
separate scientist control. Enable `--world-details` for mission goals, weather,
structures and research feedback; add `--economy-tools` for shared storage and
recipe choices, or `--infrastructure-tools` for construction and repair.
Custom registries and Lua rules passed through `THAW_SIM_EXTRA_ARGS` are saved
with the trace and restored by command replay. Start with the
[storage and recipe guide](docs/reboot/model_economy_tools.md),
[construction guide](docs/reboot/model_infrastructure_tools.md), and
[custom-material examples](docs/reboot/custom_materials.md). Select the
[clock policy](docs/reboot/agents.md) before calibrating an experiment.

### Watch or replay an episode

The quick start above records an episode and prints replay instructions. For a
live demo, run:

```sh
tools/viewer/live_demo.py
```

The [viewer guide](thaw-viewer/README.md) explains live play, recordings,
replays, the browser build, and the human seat.

Try [Commander mode](thaw-viewer/README.md#crew-pace-and-progression)
to control the team locally. The [human and hosted play roadmap](docs/play/README.md)
covers plans for shared sessions.

### Create an experiment

Start with the [episode config guide](episodes/README.md). It summarizes the
available world settings and points to example configs. The [rulebook](docs/rulebook.md)
describes what scientists can do and how the world responds. For a new mechanic,
see the [creator extension guide](docs/README.md#customize-or-extend-an-experiment)
for practical paths using episode settings, recipes between existing goods,
and limited Lua rules. The [thaw-front walkthrough](docs/reboot/platform_k6_slice.md#composing-route-gates-and-recovery-race-the-thaw)
shows how route access, local recovery, and a delivery goal make one playable
scenario. For a new built-in mechanic, action, or resource type, use the
[mechanic authoring template](templates/mechanic/README.md).

## Build and test

Requirements are Rust stable 1.95 or later, CMake, and Python 3.11 or later.
Create the repository virtual environment for Python tools:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cargo build --release
cargo test --workspace
.venv/bin/python tools/smoke_test.py
```

## Documentation and project map

- [Documentation index](docs/README.md): guided paths for users and links to
  research and implementation records.
- [Human and hosted play](docs/play/README.md): Thaw gameplay, Byplay 2.0, and
  hosting and LLM-player cost references.
- [Contributor instructions](CONTRIBUTING.md) and [project overview](CONTRIBUTING.md).
- `thaw-sim/` and `thaw-protocol/`: simulator and client types.
- `openreward/`: local Python environments and agent adapters.
- `thaw-viewer/` and `thaw-bridge/`: native and browser visualization.
- `episodes/` and `tools/levels/`: example worlds and generators.
- `docs/reboot/`: research program status, platform roadmap, and technical
  implementation records.
- `paper/`: the ICLR 2027 paper.

## Releases

The release process for the simulator and protocol crate is documented in
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT

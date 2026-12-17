# Changing Thaw gameplay

This guide is for changes that affect what a team can do or how the world
responds during an episode.

## Find the right extension point

1. Read [CONTRIBUTING.md](../CONTRIBUTING.md) for the build, the checks and the
   determinism rules.
2. Look through `episodes/README.md` for a nearby runnable example and its
   user guide.
3. For a new episode or a combination of supported settings, add or adapt a
   TOML config. Do not add a script when the config already expresses the rule.
4. For a world change at a moment in play (a route opening or closing, a
   thaw surge, a resource boom, a pollution cleanup), compose an event from a
   trigger such as `at_tick`, `when_research_complete`, `when_interaction_used`
   or a zone arrival and an existing effect. See the
   [event guide](reboot/event_condition_composition.md) and
   the `[[disasters]]` blocks in `episodes/operate_ice_gate_dev.toml` and
   `episodes/race_the_thaw_dev.toml`.
5. For a new action, built-in resource type, event type, scenario goal, or
   general simulation behavior, follow section 9 of
   [the engine notes](reboot/engine.md#9-adding-a-compiled-mechanic);
   those changes need compiled simulator code. A creator-named raw resource can be
   added through the content registry without a new simulator item variant;
   see the [custom materials guide](reboot/custom_materials.md)
   and [runnable delivery mission](../episodes/custom_raw_delivery_dev.toml).
6. For seasonal resource recovery, set `seasonal_regrowth` on the resource
   node. Its two to eight multipliers repeat at equal tick intervals from the
   global episode tick; this is a per-site cycle, not a world-wide calendar.
7. For pollution that erodes living Xenoflora stock, see the
   [extraction pollution guide](reboot/platform_e4_extraction_pollution.md#pollution-damage-to-living-stock)
   and its [runnable example](../episodes/pollution_damaged_habitat_dev.toml).
   This is a separate opt-in effect from the existing growth penalty.
8. A creator-authored processed good can refill one built-in outpost subsystem
   buffer by setting its registry item's `outpost_buffer` to `thermal`, `power`,
   or `biofilter` and setting `outpost_buffer_amount` to buffer points per item.
   The regular `can_deposit` offer includes the item when its subsystem can
   accept it; power goods require positive power health. A deposit cannot raise
   a buffer above its maximum. See the
   [custom materials guide](reboot/custom_materials.md#refill-an-outpost-subsystem).
9. A creator-authored processed good can also be a `deliver_item_quantity`
   mission target when the episode is launched with its content registry. If it
   has no `outpost_buffer`, its delivery is a mission handoff only.
10. A research node can unlock a creator-authored recipe by its registry recipe
   ID. A custom processed good can pay for research when the same good is named
   in a delivery goal; see the
   [research mission](../episodes/custom_material_research_dev.toml).
11. A content registry can set processed goods as the construction and repair
    materials for an existing FieldStation or CommRelay. Repairs default to
    BuildingMaterial. See the [custom-cost relay example](../episodes/custom_material_relay_dev.toml)
    and [custom repair example](../episodes/custom_material_repair_dev.toml).
12. Scheduled weather can add or remove up to 0.25 pollution per active tick
    in one selected zone with `weather.events[].pollution_delta_per_tick`.
    It requires extraction pollution to be enabled. See the
    [rain-cleanup mission](../episodes/weather_cleaned_ecology_dev.toml)
    and [weather guide](reboot/scheduled_weather_effects.md).
13. A research node can extend team radio after its configured deposit commits.
    Set `effect.type = "communication_range_multiplier"` with a multiplier
    greater than 1 and at most 2. The observation reports the active
    `own_comm_range`, and `can_send_message.agents_in_comm_range` remains the
    authority for message targets. See the
    [radio research guide](reboot/research_communication_range.md)
    and its [runnable episode](../episodes/research_radio_range_dev.toml).
14. An episode can place one-use player controls with `[[interactions]]`.
    Controls can release one authored gate on an existing route or add a
    bounded amount to one existing resource node, and a `when_interaction_used`
    event can make any control start a world event. All scientists must advertise `interact` at
    registration; clients that do not cannot use these controls.
    See the [ice-gate mission](../episodes/operate_ice_gate_dev.toml) and
    [interaction authoring guide](reboot/authored_player_interactions_guide.md)
    for config and limits.
15. To generate the current seven-zone world in a crater or ridge shape with a
    resource plague or route storm, use
    [`seeded_world_generator.py`](../tools/seeded_world_generator.py) and
    read the [seeded map guide](reboot/seeded_world_layouts.md).
    It does not add zones or new hazard behavior. To make reaching a zone
    change the world, see the [ridge mission](../episodes/exploration_reveals_crystal_dev.toml)
    and [zone-event guide](reboot/exploration_triggered_events.md).
16. For generated research missions, use the
    [simulator playthrough check](reboot/platform_g1_slice.md#check-whether-a-generated-mission-is-playable).
    Graph reachability alone does not prove that the resources and deadline
    allow a team to win.
17. A committed tech node can scale spread from a configured resource colony
    with `resource_spread_multiplier`. The named resource must have at least
    one site with `[resources.spread]`; effects stack up to four, and a zero
    multiplier pauses spread. The effect still follows season, interval,
    source-stock, route, access, and capacity rules. See the
    [research colony example](../episodes/research_colony_spread_dev.toml)
    and [guide](reboot/resource_colony_spread.md#let-a-research-choice-change-dispersal).

## Make the feature usable

- Give a new gameplay feature a short runnable episode and a guide that says
  what it changes, how to configure it, and what it cannot do yet.
- Add the example to `episodes/README.md` and link it from `README.md` or
  `docs/README.md` when it is a useful capability for new users to discover.
- Test an episode from the repository root, for example:
  `cargo run --bin thaw-sim -- --config episodes/route_phased.toml`.
- When adding authored wildlife, check for an existing species behavior
  surface before creating a new species branch. Add a runnable episode with at
  least two configurations when the feature is meant to show extensibility,
  and make sure observations identify authored species without exposing hidden
  state. Document which behaviors and traits episode data can select; do not
  describe supported settings as user-programmable animal logic.
- Keep random behavior on its own named stream. Preserve snapshot and restore
  behavior and do not expose hidden state through a seat's observations.
- Interactions use `Interact { interaction_id }`. Reuse the seat-filtered
  `can_interact` offers; do not infer IDs or effects from episode config in a
  client. The Python runner exposes its `interact`
  tool only on those episodes and checks the ID against the acting
  scientist's latest available offer before sending the command. A human seat
  can submit `interact` only when the current turn offers that tool.
- For simulator changes, run the relevant checks listed in `CONTRIBUTING.md`,
  including the determinism witness.
- If an episode declares a mission or victory objective, add a deterministic
  test that wins from its unmodified initial config using legal offered
  actions. Use dynamic programming when the action schedule calls for it, or a
  short scripted path for a focused mission. Do not treat tests that inject
  inventory, teleport agents, or alter the world as proof that the episode is
  winnable. If an example only demonstrates a mechanic, say that it has no
  mission victory objective and test the visible effect it is meant to show.
- For generated missions, a graph or resource-count witness is only a
  structural check. Also run the generated episode in the simulator with a
  deterministic policy that uses current action offers. Name the profiles
  and seeds covered, and keep the claim limited to those samples; do not
  imply every seed or profile is physically playable unless each is checked.
- For scheduled disaster effects, use existing trigger and event-filtering
  behavior, validate affected zones and effect bounds, and cover snapshot
  continuation after the event. The quake repair episode is the current
  structure-damage example; it does not establish benchmark certification.
- Describe the feature in plain language. Keep development examples clearly
  labeled and avoid recording extra hashes or status entries unless a real
  user, test, or benchmark needs them.

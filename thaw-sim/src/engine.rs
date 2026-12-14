//! The episode resources and ordered tick shared by the CLI and local play.
use bevy_app::{App, FixedUpdate, Startup};
use bevy_ecs::prelude::*;

use crate::ecs::resources::*;
use crate::systems::{communication, corruption, input, output, simulation};

#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct ObservationExportSet;

pub fn can_run_sim_tick(manual: Res<ManualStepController>) -> bool {
    !manual.enabled || manual.pending_ticks > 0
}

fn advance_sim_clock(mut clock: ResMut<SimClock>) {
    clock.tick += 1;
    clock.sim_time += clock.dt;
    clock.wall_time = std::time::Instant::now();
}

fn finish_manual_step_tick(mut manual: ResMut<ManualStepController>) {
    manual.finish_tick();
}

#[allow(clippy::too_many_arguments)]
fn check_max_ticks(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    counters: Res<LifetimeCounters>,
    corruption_tracker: Res<crate::ecs::resources::CorruptionTracker>,
    adaptation_trackers: Res<crate::ecs::resources::AdaptationTrackers>,
    agents: Query<&crate::ecs::components::ActionTimestamp, With<crate::ecs::components::AgentId>>,
    mut running: ResMut<EpisodeRunning>,
    mut commands: Commands,
    existing_outcome: Option<Res<crate::scoring::EpisodeOutcome>>,
) {
    if existing_outcome.is_some() && !running.0 {
        // Outcome already determined by check_episode_end (scenario/extraction)
        return;
    }
    if let Some(max_ticks) = config.0.max_ticks
        && clock.tick >= max_ticks
        && running.0
    {
        running.0 = false;
        // Only insert outcome if not already set
        if existing_outcome.is_none() {
            // Endurance: reaching max_ticks without an integrity collapse is a win.
            // Extraction/Scenario have their own win paths in check_episode_end;
            // hitting max_ticks there means the deadline passed without success.
            let outcome = match config.0.game_mode {
                crate::config::GameMode::Endurance => "win",
                _ => "timeout",
            };
            println!("thaw: episode ended -- max_ticks reached ({})", outcome);
            let score = crate::scoring::build_episode_score(
                outcome,
                clock.tick,
                config.0.tick_rate,
                &config.0.game_mode,
                &tracker,
                &counters,
                &adaptation_trackers,
                &corruption_tracker,
                agents.iter().map(|ts| ts.0).collect(),
                None,
                None,
            );
            commands.insert_resource(crate::scoring::EpisodeOutcome {
                score,
                published: false,
                republishes: 0,
            });
        }
    }
}

/// Insert the world-independent resources of an episode: clock, random
/// streams, config and the trackers the systems update.
pub fn insert_sim_resources(
    app: &mut App,
    config: crate::config::EpisodeConfig,
    realtime: bool,
    manual_step: bool,
) {
    app.insert_resource(SimClock::new(config.tick_rate, realtime));
    // The fauna schedule is realized before tick 1, on the fauna stream. It
    // draws only when the config has a `schedule_draw` block.
    let mut rngs = SimRngs::new(config.seed);
    app.insert_resource(crate::fauna_schedule::realize(&config.fauna, rngs.fauna()));
    // The corruption schedule likewise, on the corruption stream: two draws
    // per drawn onset, none without a `schedule_draw` block.
    app.insert_resource(crate::corruption_program::CorruptionProgram::new(
        &config.corruption,
        rngs.corruption(),
    ));
    app.insert_resource(rngs);
    app.insert_resource(GameParamsRes(config.params.clone()));
    if config.params.extraction_pollution_per_gather.is_some()
        || config.params.processing_pollution_per_unit.is_some()
    {
        app.insert_resource(ExtractionPollution::default());
    }
    if let Some(tree) = &config.tech_tree {
        app.insert_resource(crate::tech_tree::TechState::new(tree));
    }
    if let Some(markers) = &config.team_markers {
        app.insert_resource(TeamMarkers::new(markers.ttl_ticks));
    }
    if let Some(routes) = &config.shared_routes {
        app.insert_resource(SharedRoutes::new(routes.ttl_ticks, routes.max_entries));
    }
    app.insert_resource(InteractionState::default());
    if config.outpost.raw_cache_slots > 0 {
        app.insert_resource(RawCache::new(config.outpost.raw_cache_slots));
    }
    app.insert_resource(EpisodeConfigRes(config));
    app.insert_resource(EpisodeRunning(true));
    app.insert_resource(NextEntityId(0));
    app.insert_resource(ManualStepController::new(manual_step));
    app.init_resource::<crate::scoring::TerminalScoreDelivery>();
    app.insert_resource(PowerStatus::default());
    app.insert_resource(DisasterTracker::default());
    app.insert_resource(DisasterEvents::default());
    app.insert_resource(ThroughputTracker::default());
    app.insert_resource(LifetimeCounters::default());
    app.insert_resource(MessageReceipts::default());
    app.insert_resource(DelayedMessages::default());
    app.insert_resource(EventLog::default());
    app.insert_resource(CorruptionTracker::default());
    app.insert_resource(AdaptationTrackers::default());
    app.insert_resource(LeviathanRepelTracker::default());
}

/// Register the world spawn at Startup and the tick pipeline in FixedUpdate.
///
/// The FixedUpdate systems run in one explicit total order. Bevy 0.18 used to
/// derive the order from per-system `.after` edges, and 55 pairs of systems
/// with conflicting data access had no edge between them, so their relative
/// order came from the topological sort's tie-break. Adding one edge anywhere
/// could reorder unrelated systems, and a Bevy upgrade could too. The list
/// below is the order the 0.18 schedule actually ran, including its four
/// command sync points, written down. The edges it replaced are kept in
/// `tests::DECLARED_DEPENDENCIES`, and the tests check that the order
/// satisfies them and that the schedule has no ambiguous pairs.
///
/// The systems that draw random numbers run in this order:
///   consume_actions (corruption) -> tick_fauna (fauna)
///   -> tick_disasters (disasters) -> inject_corrupt_messages (corruption)
///   -> collect_staleness_samples (telemetry)
///   -> export_observations (perception)
///
/// A new system goes at the position where its inputs are ready. Adding a
/// system here does not move any other.
pub fn add_sim_systems(app: &mut App) {
    crate::mechanics::validate_builtin_access()
        .expect("built-in mechanic ECS access must match its declaration");
    app.insert_resource(output::RouteSnapshotCache::default());
    // Read by consume_actions, filled ahead by handle_control_messages.
    #[cfg(feature = "native-net")]
    app.init_resource::<crate::net::ActionInbox>();

    // Startup: spawn world entities
    app.add_systems(Startup, simulation::spawn_world);

    // The chains ignore deferred buffers, so the only command sync points are
    // the explicit ApplyDeferred entries, at the positions 0.18 put them.
    //
    // apply_movement, apply_gather and apply_process all mutate the same
    // agent's ActionOutcome. When a freshly dispatched action cancels an
    // in-flight action of a different type, the system owning the cancelled
    // action writes an Interrupted outcome while the system owning the newly
    // dispatched action writes its own Started/Pending/failure outcome. Which
    // write is observed last decides which ActionResult the agent sees, so the
    // order is movement, then gather, then process (issue #185).
    app.add_systems(
        FixedUpdate,
        (
            // Input, world update, fauna and disasters.
            (
                (
                    advance_sim_clock,
                    simulation::reset_per_tick_counters,
                    corruption::advance_corruption_program,
                    crate::lua_mod::tick_lua_mod,
                )
                    .chain_ignore_deferred(),
                simulation::tick_resources,
                (
                    crate::mechanics::recovery::tick_recovery,
                    crate::mechanics::shedding::tick_shedding,
                )
                    .chain_ignore_deferred(),
                simulation::clamp_resource_quantities,
                simulation::decay_harvest_noise,
                simulation::update_routes,
                output::snapshot_routes,
                simulation::advance_thaw,
                simulation::apply_build,
                simulation::apply_movement,
                simulation::update_stationarity,
                simulation::apply_gather,
                simulation::tick_carried_raw_decay,
                simulation::tick_fauna,
                simulation::tick_corruption,
                simulation::tick_disasters,
                ApplyDeferred,
            )
                .chain_ignore_deferred(),
            // Remaining actions.
            (
                simulation::revert_temporary_disasters,
                simulation::apply_repel,
                simulation::apply_process,
                corruption::apply_quarantine,
                simulation::apply_repair,
                simulation::apply_maintenance,
                ApplyDeferred,
            )
                .chain_ignore_deferred(),
            // Deposits, base, energy, messages, episode end, bookkeeping.
            (
                simulation::apply_deposit,
                simulation::tick_raw_cache_spoilage,
                simulation::apply_raw_cache,
                simulation::apply_direct_raw_handoff,
                simulation::tick_base,
                crate::wasm_mod::tick_wasm_mod,
                simulation::tick_energy,
                communication::refill_bandwidth,
                communication::consume_messages,
                communication::deliver_messages,
                communication::inject_corrupt_messages,
                simulation::check_episode_end,
                simulation::update_throughput_tracker,
                simulation::track_adaptation,
                simulation::collect_staleness_samples,
                simulation::resolve_constraints,
                ApplyDeferred,
            )
                .chain_ignore_deferred(),
            // Output.
            (
                check_max_ticks,
                output::record_metrics,
                #[cfg(feature = "native-net")]
                output::export_global_state,
                output::export_observations.in_set(ObservationExportSet),
                ApplyDeferred,
                #[cfg(feature = "native-net")]
                output::publish_final_score,
                finish_manual_step_tick,
            )
                .chain_ignore_deferred(),
        )
            .chain_ignore_deferred()
            .run_if(can_run_sim_tick),
    );

    app.add_systems(
        FixedUpdate,
        input::consume_actions
            .after(crate::lua_mod::tick_lua_mod)
            .before(simulation::tick_resources)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        crate::systems::interactions::apply_interactions
            .after(input::consume_actions)
            .before(simulation::tick_resources)
            .run_if(can_run_sim_tick),
    );
}

pub fn validate_lua_trigger_controls(
    config: &crate::config::EpisodeConfig,
    has_lua_mod: bool,
) -> Result<(), &'static str> {
    if !has_lua_mod
        && config
            .map
            .interactions
            .iter()
            .any(|control| matches!(control.effect, crate::config::InteractionEffect::LuaTrigger))
    {
        return Err("episodes with lua_trigger controls require --lua-mod");
    }
    Ok(())
}

use bevy_app::{App, AppExit, FixedUpdate, ScheduleRunnerPlugin, Startup, Update};
use bevy_ecs::prelude::*;
use bevy_time::{Fixed, Time, TimePlugin, Virtual};
use clap::Parser;
use std::path::PathBuf;
use std::time::Duration;

use thaw_sim::config::loader::load_episode_config;
use thaw_sim::ecs::resources::*;
use thaw_sim::net;
use thaw_sim::systems::{communication, input, output, simulation};

#[derive(Parser, Debug)]
#[command(
    name = "thaw",
    about = "Continuous-time cooperative multi-agent benchmark"
)]
struct Cli {
    /// Path to episode config file (TOML)
    #[arg(short, long, default_value = "episodes/route_phased.toml")]
    config: PathBuf,

    /// Lock simulation to real-time (default: run as fast as possible)
    #[arg(long)]
    realtime: bool,

    /// Advance the simulation only when explicitly requested over the control socket
    #[arg(long)]
    manual_step: bool,

    /// Use TCP transport instead of IPC for ZMQ sockets
    #[arg(long)]
    tcp: bool,

    /// Use JSON serialization instead of MessagePack (for debugging)
    #[arg(long)]
    json_mode: bool,

    /// Path for the binary metrics log file
    #[arg(long, default_value = "thaw-metrics.bin")]
    metrics_path: PathBuf,

    /// Override ZMQ observation PUB endpoint (e.g. ipc:///tmp/my-obs)
    #[arg(long)]
    zmq_obs: Option<String>,

    /// Override ZMQ action PULL endpoint (e.g. ipc:///tmp/my-act)
    #[arg(long)]
    zmq_act: Option<String>,

    /// Override ZMQ state PUB endpoint (e.g. ipc:///tmp/my-state)
    #[arg(long)]
    zmq_state: Option<String>,

    /// Override ZMQ control REP endpoint (e.g. ipc:///tmp/my-ctrl)
    #[arg(long)]
    zmq_ctrl: Option<String>,

    /// Expected thaw-protocol version (exits with error if mismatched)
    #[arg(long)]
    protocol_version: Option<String>,

    /// Seconds to wait for all agents to register and ready (default: 120)
    #[arg(long, default_value = "120")]
    handshake_timeout: u64,
}

fn can_run_sim_tick(manual: Res<ManualStepController>) -> bool {
    !manual.enabled || manual.pending_ticks > 0
}

fn advance_sim_clock(mut clock: ResMut<SimClock>) {
    clock.tick += 1;
    clock.sim_time += clock.dt;
    clock.wall_time = std::time::Instant::now();
}

fn finish_manual_step_tick(mut manual: ResMut<ManualStepController>) {
    if manual.enabled && manual.pending_ticks > 0 {
        manual.pending_ticks -= 1;
    }
}

#[allow(clippy::too_many_arguments)]
fn check_max_ticks(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    counters: Res<LifetimeCounters>,
    corruption_tracker: Res<thaw_sim::ecs::resources::CorruptionTracker>,
    adaptation_trackers: Res<thaw_sim::ecs::resources::AdaptationTrackers>,
    agents: Query<
        &thaw_sim::ecs::components::ActionTimestamp,
        With<thaw_sim::ecs::components::AgentId>,
    >,
    mut running: ResMut<EpisodeRunning>,
    mut commands: Commands,
    existing_outcome: Option<Res<thaw_sim::scoring::EpisodeOutcome>>,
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
                thaw_sim::config::GameMode::Endurance => "win",
                _ => "timeout",
            };
            println!("thaw: episode ended -- max_ticks reached ({})", outcome);
            let score = thaw_sim::scoring::build_episode_score(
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
            commands.insert_resource(thaw_sim::scoring::EpisodeOutcome {
                score,
                published: false,
                republishes: 0,
            });
        }
    }
}

fn exit_when_done(
    running: Res<EpisodeRunning>,
    manual: Res<ManualStepController>,
    outcome: Option<Res<thaw_sim::scoring::EpisodeOutcome>>,
    mut exit: MessageWriter<AppExit>,
) {
    if running.0 {
        return;
    }
    // Continuous mode: exit immediately once the episode ends (unchanged).
    if !manual.enabled {
        exit.write(AppExit::Success);
        return;
    }
    // Manual-step mode: stay alive briefly so republish_terminal_score can
    // re-deliver the terminal EpisodeScore on the lossy state-SUB socket before
    // the process exits (A1/#181). Exit once the re-publish grace is spent (or
    // if no outcome resource exists, which should not happen post-finalization).
    let grace_done = outcome
        .as_ref()
        .map(|o| o.republishes >= output::TERMINAL_REPUBLISH_FRAMES)
        .unwrap_or(true);
    if grace_done {
        exit.write(AppExit::Success);
    }
}

fn main() {
    let cli = Cli::parse();

    if let Some(ref expected) = cli.protocol_version {
        let compiled = thaw_protocol::VERSION;
        if expected != compiled {
            eprintln!(
                "thaw: protocol version mismatch: NIF expects {}, sim compiled with {}",
                expected, compiled
            );
            std::process::exit(2);
        }
    }

    let config = match load_episode_config(&cli.config) {
        Ok(c) => c,
        Err(e) => {
            eprintln!("thaw: {}", e);
            std::process::exit(1);
        }
    };

    let tick_rate = config.tick_rate;
    let tick_duration = Duration::from_secs_f64(1.0 / f64::from(tick_rate));
    let realtime = cli.realtime || config.realtime_lock;

    let sim_clock = SimClock::new(tick_rate, realtime);
    let rng = SimRng::new(config.seed);
    let params = config.params.clone();

    println!(
        "thaw: seed={} tick_rate={}Hz mode={} agents={}",
        config.seed,
        tick_rate,
        match &config.game_mode {
            thaw_sim::config::GameMode::Extraction(_) => "extraction",
            thaw_sim::config::GameMode::Endurance => "endurance",
            thaw_sim::config::GameMode::Scenario(_) => "scenario",
        },
        config.agents.count
    );

    // Create ZMQ sockets
    let endpoint_overrides = net::EndpointOverrides {
        obs: cli.zmq_obs,
        act: cli.zmq_act,
        state: cli.zmq_state,
        ctrl: cli.zmq_ctrl,
    };
    let (sockets, endpoints) =
        match net::create_zmq_sockets(cli.tcp, cli.json_mode, &endpoint_overrides) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("thaw: {}", e);
                std::process::exit(1);
            }
        };

    let mut agent_registry = net::AgentRegistry::new(config.agents.count);

    // Block until all agents register and ready BEFORE starting the Bevy app.
    // In fast-forward mode, the sim completes all ticks in milliseconds. The
    // handshake must happen here so agents are connected when ticks start.
    let handshake_timeout = Duration::from_secs(cli.handshake_timeout);
    let handshake_start = std::time::Instant::now();
    while !agent_registry.all_ready() {
        if handshake_start.elapsed() > handshake_timeout {
            eprintln!(
                "thaw: timeout waiting for agents: {}/{} registered, {}/{} ready after {}s",
                agent_registry.registered.len(),
                config.agents.count,
                agent_registry.ready.len(),
                config.agents.count,
                handshake_timeout.as_secs()
            );
            std::process::exit(1);
        }
        net::process_control_messages(
            &sockets,
            &mut agent_registry,
            &config,
            &endpoints,
            None,
            None,
        );
        std::thread::sleep(Duration::from_millis(10));
    }

    let mut app = App::new();
    app.add_plugins(TimePlugin);

    if realtime {
        // Realtime: main loop paces at tick rate, FixedUpdate runs 1 tick per frame
        app.add_plugins(ScheduleRunnerPlugin::run_loop(tick_duration));
        app.insert_resource(Time::<Fixed>::from_duration(tick_duration));
        // Bump Time<Virtual>::max_delta so slow tick rates aren't truncated.
        // Bevy's default cap is 250 ms; below 4 Hz our per-frame delta exceeds
        // that and the FixedUpdate accumulator only grows by max_delta per
        // frame, which makes FixedUpdate fire once every (tick_duration /
        // 250 ms) frames -- e.g. 1 Hz fires once every 4 frames = 0.25 Hz
        // effective.
        let virtual_max_delta = compute_realtime_virtual_max_delta(tick_duration);
        app.insert_resource(Time::<Virtual>::from_max_delta(virtual_max_delta));
    } else if cli.manual_step {
        // Manual-step mode still needs Update to stay responsive so the control
        // socket can accept the next AdvanceTicks request. Use one FixedUpdate
        // slice per frame instead of the ultra-small fast-forward timestep.
        //
        // SimClock::dt still controls the in-sim duration of each tick, so this
        // does not change game mechanics; it only avoids FixedUpdate catch-up
        // churn starving control handling between explicit step requests.
        app.add_plugins(ScheduleRunnerPlugin::run_loop(Duration::from_millis(1)));
        app.insert_resource(Time::<Fixed>::from_duration(Duration::from_millis(1)));
    } else {
        // Fast-forward: main loop runs at 1kHz. FixedUpdate uses a 1us timestep
        // so the accumulator grants ~1000 ticks per frame. 3600 ticks completes
        // in a few milliseconds. The 1ms loop delay keeps CPU usage reasonable
        // and gives the Update schedule (ZMQ action polling) time to process.
        app.add_plugins(ScheduleRunnerPlugin::run_loop(Duration::from_millis(1)));
        app.insert_resource(Time::<Fixed>::from_duration(Duration::from_micros(1)));
    };

    app.insert_resource(sim_clock);
    app.insert_resource(rng);
    app.insert_resource(GameParamsRes(params));
    app.insert_resource(EpisodeConfigRes(config));
    app.insert_resource(EpisodeRunning(true));
    app.insert_resource(NextEntityId(0));
    app.insert_resource(ManualStepController::new(cli.manual_step));
    app.insert_resource(sockets);
    app.insert_resource(agent_registry);
    app.insert_resource(endpoints);
    app.insert_resource(PowerStatus::default());
    app.insert_resource(DisasterTracker::default());
    app.insert_resource(DisasterEvents::default());
    app.insert_resource(ThroughputTracker::default());
    app.insert_resource(LifetimeCounters::default());
    app.insert_resource(EventLog::default());
    app.insert_resource(CorruptionTracker::default());
    app.insert_resource(AdaptationTrackers::default());
    app.insert_resource(LeviathanRepelTracker::default());

    // Metrics log
    match thaw_sim::scoring::MetricsLog::new(&cli.metrics_path) {
        Ok(log) => {
            app.insert_resource(log);
        }
        Err(e) => {
            eprintln!("thaw: warning: {}", e);
        }
    }

    // Startup: spawn world entities
    app.add_systems(Startup, simulation::spawn_world);

    // FixedUpdate: simulation tick pipeline
    // Stage: input
    app.add_systems(
        FixedUpdate,
        (
            advance_sim_clock,
            input::consume_actions.after(advance_sim_clock),
        )
            .run_if(can_run_sim_tick),
    );

    // Reset per-tick counters at the start of each tick
    app.add_systems(
        FixedUpdate,
        simulation::reset_per_tick_counters
            .after(advance_sim_clock)
            .run_if(can_run_sim_tick),
    );

    // Stage: simulation
    app.add_systems(
        FixedUpdate,
        (
            simulation::advance_thaw,
            simulation::update_routes,
            simulation::decay_harvest_noise,
            simulation::tick_resources,
        )
            .after(input::consume_actions)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_disasters
            .after(simulation::advance_thaw)
            .after(input::consume_actions)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::revert_temporary_disasters
            .after(simulation::tick_disasters)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_corruption
            .after(simulation::advance_thaw)
            .after(input::consume_actions)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_fauna
            .after(simulation::advance_thaw)
            .after(input::consume_actions)
            .run_if(can_run_sim_tick),
    );
    // apply_movement, apply_gather and apply_process all mutate the same
    // agent's ActionOutcome. When a freshly dispatched action cancels an
    // in-flight action of a different type, the system owning the cancelled
    // action writes an Interrupted outcome while the system owning the newly
    // dispatched action writes its own Started/Pending/failure outcome. Which
    // write is observed last -- and therefore which ActionResult the agent
    // sees -- must not depend on Bevy's topological tie-break, which is
    // unstable across builds. We pin a total order (movement, then gather,
    // then process: the natural progression from locomotion to resource
    // acquisition to on-base refinement) with .chain() so the resulting
    // ActionOutcome is a deterministic function of the ongoing and newly
    // dispatched action types. See issue #185.
    app.add_systems(
        FixedUpdate,
        (
            simulation::apply_movement,
            simulation::apply_gather,
            simulation::apply_process,
        )
            .chain()
            .after(input::consume_actions)
            .after(simulation::advance_thaw)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_deposit
            .after(input::consume_actions)
            .after(simulation::apply_process)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::update_throughput_tracker
            .after(simulation::apply_deposit)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        (
            simulation::collect_staleness_samples,
            simulation::track_adaptation,
        )
            .after(simulation::update_throughput_tracker)
            .after(simulation::tick_disasters)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_build
            .after(input::consume_actions)
            .after(simulation::advance_thaw)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_repair
            .after(input::consume_actions)
            .after(simulation::advance_thaw)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_repel
            .after(input::consume_actions)
            .after(simulation::tick_fauna)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_base
            .after(simulation::advance_thaw)
            .after(simulation::apply_deposit)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::check_episode_end
            .after(simulation::tick_base)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::update_stationarity
            .after(simulation::apply_movement)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_energy
            .after(simulation::apply_movement)
            .after(simulation::apply_gather)
            .after(simulation::apply_process)
            .after(simulation::apply_deposit)
            .after(simulation::apply_build)
            .after(simulation::apply_repair)
            .after(simulation::apply_repel)
            .after(simulation::tick_fauna)
            .after(simulation::tick_base)
            .run_if(can_run_sim_tick),
    );

    // Post-simulation constraint resolution
    app.add_systems(
        FixedUpdate,
        simulation::resolve_constraints
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .after(simulation::tick_corruption)
            .after(simulation::tick_fauna)
            .after(simulation::apply_movement)
            .after(simulation::apply_gather)
            .after(simulation::apply_process)
            .after(simulation::apply_deposit)
            .after(simulation::apply_build)
            .after(simulation::apply_repair)
            .after(simulation::apply_repel)
            .run_if(can_run_sim_tick),
    );

    // Stage: communication (after input, handle SendMessage action)
    app.add_systems(
        FixedUpdate,
        communication::handle_send_message
            .after(input::consume_actions)
            .after(simulation::apply_movement)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        communication::refill_bandwidth
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        communication::consume_messages
            .after(communication::refill_bandwidth)
            .after(communication::handle_send_message)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        communication::deliver_messages
            .after(communication::consume_messages)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        communication::inject_corrupt_messages
            .after(communication::deliver_messages)
            .run_if(can_run_sim_tick),
    );

    // Stage: output
    app.insert_resource(output::RouteSnapshotCache::default());
    app.add_systems(
        FixedUpdate,
        output::snapshot_routes
            .after(simulation::update_routes)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        output::export_observations
            .after(communication::inject_corrupt_messages)
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .after(simulation::check_episode_end)
            .after(simulation::resolve_constraints)
            .after(output::snapshot_routes)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        (
            output::export_global_state,
            output::record_metrics,
            check_max_ticks,
        )
            .after(communication::inject_corrupt_messages)
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .after(simulation::check_episode_end)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        output::publish_final_score
            .after(check_max_ticks)
            .after(simulation::check_episode_end)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        finish_manual_step_tick
            .after(output::publish_final_score)
            .after(output::record_metrics)
            .after(output::export_global_state)
            .after(output::export_observations)
            .run_if(can_run_sim_tick),
    );

    // Update (runs every app loop iteration): control socket + exit check
    app.add_systems(
        Update,
        (
            output::handle_control_messages,
            output::republish_terminal_score,
            exit_when_done,
        )
            .chain(),
    );

    app.run();
}

/// Compute the `Time<Virtual>::max_delta` cap to use in realtime mode.
///
/// Bevy's default cap is 250 ms. Anything below 4 Hz has a per-frame delta
/// larger than that, so the FixedUpdate accumulator grows by max_delta per
/// frame instead of frame_duration -- starving the schedule. We pick a cap
/// that's a generous multiple of the frame duration so the sim always has
/// headroom for transient frame stalls without blowing up the
/// "death-spiral protection" the cap was originally there to provide.
///
/// The invariant `result >= tick_duration` is asserted via debug_assert
/// (defense in depth: if anyone tweaks the formula and accidentally drops
/// below the tick duration, dev builds catch it immediately).
fn compute_realtime_virtual_max_delta(tick_duration: Duration) -> Duration {
    let cap = std::cmp::max(tick_duration.saturating_mul(4), Duration::from_millis(250));
    debug_assert!(
        cap >= tick_duration,
        "compute_realtime_virtual_max_delta produced cap={:?} < tick_duration={:?}",
        cap,
        tick_duration,
    );
    cap
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The cap must be >= tick_duration across every tick rate we expect to
    /// support, including the sub-Hz regime that prompted this fix and an
    /// extra-low rate to future-proof. If any of these regress to truncation
    /// the sim runs slower than nominal in realtime mode (closes #162).
    #[test]
    fn virtual_max_delta_covers_tick_duration_at_all_supported_rates() {
        let rates = [
            // Standard / fast
            60.0_f64,
            30.0,
            10.0,
            4.0,
            // Sub-4Hz: where the bug originally bit
            2.0,
            1.0,
            0.5,
            0.25,
            0.125,
            0.0625,
            // Extreme: 1 tick per minute
            1.0 / 60.0,
        ];
        for rate in rates {
            let tick_duration = Duration::from_secs_f64(1.0 / rate);
            let cap = compute_realtime_virtual_max_delta(tick_duration);
            assert!(
                cap >= tick_duration,
                "rate={} Hz: cap {:?} < tick_duration {:?}",
                rate,
                cap,
                tick_duration,
            );
        }
    }

    /// The 4x slack and the 250 ms floor cross over at 16 Hz
    /// (4 * 1/16 s = 250 ms). At rates >= 16 Hz the floor wins, so the cap
    /// matches Bevy's default and we don't accidentally relax the
    /// death-spiral protection for normal-speed gameplay.
    #[test]
    fn virtual_max_delta_preserves_default_at_high_rates() {
        for rate in [60.0_f64, 30.0, 16.0] {
            let tick_duration = Duration::from_secs_f64(1.0 / rate);
            let cap = compute_realtime_virtual_max_delta(tick_duration);
            assert_eq!(
                cap,
                Duration::from_millis(250),
                "rate={} Hz: cap should be 250 ms (Bevy default) but got {:?}",
                rate,
                cap,
            );
        }
    }

    /// At rates < 16 Hz the cap should grow with tick_duration, with at
    /// least 4x slack so transient frame stalls don't drop below the
    /// fixed-step interval. This pins the 4x factor explicitly so a future
    /// reduction is a deliberate decision, not silent drift.
    #[test]
    fn virtual_max_delta_grows_with_tick_duration_below_16hz() {
        for rate in [10.0_f64, 4.0, 2.0, 1.0, 0.5, 0.25, 0.125] {
            let tick_duration = Duration::from_secs_f64(1.0 / rate);
            let cap = compute_realtime_virtual_max_delta(tick_duration);
            assert_eq!(
                cap,
                tick_duration * 4,
                "rate={} Hz: expected 4x tick_duration, got {:?}",
                rate,
                cap,
            );
        }
    }
}

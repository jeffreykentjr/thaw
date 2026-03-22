use bevy_app::{App, AppExit, FixedUpdate, ScheduleRunnerPlugin, Startup, Update};
use bevy_ecs::prelude::*;
use bevy_time::{Fixed, Time, TimePlugin};
use clap::Parser;
use std::path::PathBuf;
use std::time::Duration;

use thaw::config::loader::load_episode_config;
use thaw::ecs::resources::*;
use thaw::net;
use thaw::systems::{communication, input, output, simulation};

#[derive(Parser, Debug)]
#[command(
    name = "thaw",
    about = "Continuous-time cooperative multi-agent benchmark"
)]
struct Cli {
    /// Path to episode config file (TOML)
    #[arg(short, long, default_value = "episodes/standard.toml")]
    config: PathBuf,

    /// Lock simulation to real-time (default: run as fast as possible)
    #[arg(long)]
    realtime: bool,

    /// Use TCP transport instead of IPC for ZMQ sockets
    #[arg(long)]
    tcp: bool,

    /// Use JSON serialization instead of MessagePack (for debugging)
    #[arg(long)]
    json_mode: bool,

    /// Path for the binary metrics log file
    #[arg(long, default_value = "thaw-metrics.bin")]
    metrics_path: PathBuf,
}

fn advance_sim_clock(mut clock: ResMut<SimClock>) {
    clock.tick += 1;
    clock.sim_time += clock.dt;
    clock.wall_time = std::time::Instant::now();
}

#[allow(clippy::too_many_arguments)]
fn check_max_ticks(
    clock: Res<SimClock>,
    config: Res<EpisodeConfigRes>,
    tracker: Res<ThroughputTracker>,
    counters: Res<LifetimeCounters>,
    agents: Query<&thaw::ecs::components::ActionTimestamp, With<thaw::ecs::components::AgentId>>,
    mut running: ResMut<EpisodeRunning>,
    mut commands: Commands,
    existing_outcome: Option<Res<thaw::scoring::EpisodeOutcome>>,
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
            let peak_throughput = tracker.peak_throughput;
            let mean_throughput = if clock.tick > 0 {
                tracker.total_lifetime_deliveries / (clock.tick as f32 / config.0.tick_rate as f32)
            } else {
                0.0
            };
            let mode_str = match &config.0.game_mode {
                thaw::config::GameMode::Extraction(_) => "extraction",
                thaw::config::GameMode::Endurance => "endurance",
                thaw::config::GameMode::Scenario(_) => "scenario",
            };
            let throughput_stability =
                thaw::scoring::compute_throughput_stability(&tracker.throughput_history);
            let total_msgs = counters.total_messages_sent;
            let total_energy = counters.total_energy_spent;
            let comm_eff = if total_msgs > 0 {
                tracker.total_lifetime_deliveries / total_msgs as f32
            } else {
                0.0
            };
            let energy_eff = if total_energy > 0.0 {
                tracker.total_lifetime_deliveries / total_energy
            } else {
                0.0
            };
            let staleness_mean = thaw::scoring::compute_action_staleness_mean(
                clock.tick,
                agents.iter().map(|ts| ts.0).collect(),
            );
            println!("thaw: episode ended -- max_ticks reached (timeout)");
            commands.insert_resource(thaw::scoring::EpisodeOutcome {
                score: thaw::scoring::EpisodeScore {
                    outcome: "timeout".to_string(),
                    mode: mode_str.to_string(),
                    survival_ticks: clock.tick,
                    extraction_completion: None,
                    peak_throughput,
                    mean_throughput,
                    throughput_stability,
                    total_messages_sent: total_msgs,
                    total_energy_spent: total_energy,
                    communication_efficiency: comm_eff,
                    energy_efficiency: energy_eff,
                    action_staleness_mean: staleness_mean,
                    scenario_results: None,
                },
                published: false,
            });
        }
    }
}

fn exit_when_done(running: Res<EpisodeRunning>, mut exit: MessageWriter<AppExit>) {
    if !running.0 {
        exit.write(AppExit::Success);
    }
}

fn main() {
    let cli = Cli::parse();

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
            thaw::config::GameMode::Extraction(_) => "extraction",
            thaw::config::GameMode::Endurance => "endurance",
            thaw::config::GameMode::Scenario(_) => "scenario",
        },
        config.agents.count
    );

    // Create ZMQ sockets
    let sockets = match net::create_zmq_sockets(cli.tcp, cli.json_mode) {
        Ok(s) => s,
        Err(e) => {
            eprintln!("thaw: {}", e);
            std::process::exit(1);
        }
    };

    let agent_registry = net::AgentRegistry::new(config.agents.count);

    let loop_delay = if realtime {
        tick_duration
    } else {
        Duration::ZERO
    };

    let mut app = App::new();
    app.add_plugins(TimePlugin);
    app.add_plugins(ScheduleRunnerPlugin::run_loop(loop_delay));
    app.insert_resource(Time::<Fixed>::from_duration(tick_duration));

    app.insert_resource(sim_clock);
    app.insert_resource(rng);
    app.insert_resource(GameParamsRes(params));
    app.insert_resource(EpisodeConfigRes(config));
    app.insert_resource(EpisodeRunning(true));
    app.insert_resource(NextEntityId(0));
    app.insert_resource(sockets);
    app.insert_resource(agent_registry);
    app.insert_resource(UseTcp(cli.tcp));
    app.insert_resource(PowerStatus::default());
    app.insert_resource(DisasterTracker::default());
    app.insert_resource(DisasterEvents::default());
    app.insert_resource(ThroughputTracker::default());
    app.insert_resource(LifetimeCounters::default());
    app.insert_resource(EventLog::default());

    // Metrics log
    match thaw::scoring::MetricsLog::new(&cli.metrics_path) {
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
        ),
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
            .after(input::consume_actions),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_disasters
            .after(simulation::advance_thaw)
            .after(input::consume_actions),
    );
    app.add_systems(
        FixedUpdate,
        simulation::revert_temporary_disasters.after(simulation::tick_disasters),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_corruption
            .after(simulation::advance_thaw)
            .after(input::consume_actions),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_fauna
            .after(simulation::advance_thaw)
            .after(input::consume_actions),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_movement
            .after(input::consume_actions)
            .after(simulation::advance_thaw),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_gather
            .after(input::consume_actions)
            .after(simulation::advance_thaw),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_process
            .after(input::consume_actions)
            .after(simulation::advance_thaw),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_deposit
            .after(input::consume_actions)
            .after(simulation::apply_process),
    );
    app.add_systems(
        FixedUpdate,
        simulation::update_throughput_tracker.after(simulation::apply_deposit),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_build
            .after(input::consume_actions)
            .after(simulation::advance_thaw),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_repair
            .after(input::consume_actions)
            .after(simulation::advance_thaw),
    );
    app.add_systems(
        FixedUpdate,
        simulation::apply_repel
            .after(input::consume_actions)
            .after(simulation::tick_fauna),
    );
    app.add_systems(
        FixedUpdate,
        simulation::tick_base
            .after(simulation::advance_thaw)
            .after(simulation::apply_deposit),
    );
    app.add_systems(
        FixedUpdate,
        simulation::check_episode_end.after(simulation::tick_base),
    );
    app.add_systems(
        FixedUpdate,
        simulation::update_stationarity.after(simulation::apply_movement),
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
            .after(simulation::tick_fauna),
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
            .after(simulation::apply_repel),
    );

    // Stage: communication (after input, handle SendMessage action)
    app.add_systems(
        FixedUpdate,
        communication::handle_send_message
            .after(input::consume_actions)
            .after(simulation::apply_movement),
    );
    app.add_systems(
        FixedUpdate,
        communication::refill_bandwidth
            .after(simulation::tick_energy)
            .after(simulation::tick_base),
    );
    app.add_systems(
        FixedUpdate,
        communication::consume_messages
            .after(communication::refill_bandwidth)
            .after(communication::handle_send_message),
    );
    app.add_systems(
        FixedUpdate,
        communication::deliver_messages.after(communication::consume_messages),
    );
    app.add_systems(
        FixedUpdate,
        communication::inject_corrupt_messages.after(communication::deliver_messages),
    );

    // Stage: output
    app.add_systems(
        FixedUpdate,
        output::export_observations
            .after(communication::inject_corrupt_messages)
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .after(simulation::check_episode_end)
            .after(simulation::resolve_constraints),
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
            .after(simulation::check_episode_end),
    );
    app.add_systems(
        FixedUpdate,
        output::publish_final_score
            .after(check_max_ticks)
            .after(simulation::check_episode_end),
    );

    // Update (runs every app loop iteration): control socket + exit check
    app.add_systems(Update, (output::handle_control_messages, exit_when_done));

    app.run();
}

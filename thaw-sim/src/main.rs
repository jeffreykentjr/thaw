use bevy_app::{
    App, AppExit, FixedMain, FixedUpdate, MainScheduleOrder, PluginsState, RunFixedMainLoop,
    ScheduleRunnerPlugin, Startup, Update,
};
use bevy_ecs::prelude::*;
use bevy_ecs::schedule::ScheduleLabel;
use bevy_time::{Fixed, Time, TimePlugin, Virtual};
use clap::Parser;
use std::path::PathBuf;
use std::time::Duration;

use thaw_sim::config::loader::load_episode_config;
use thaw_sim::ecs::resources::*;
use thaw_sim::net;
use thaw_sim::systems::{communication, corruption, input, output, simulation, spectator};

#[derive(SystemSet, Debug, Clone, Copy, PartialEq, Eq, Hash)]
struct ObservationExportSet;

#[derive(Parser, Debug)]
#[command(
    name = "thaw",
    about = "Continuous-time cooperative multi-agent benchmark",
    group(
        clap::ArgGroup::new("print_schedule")
            .args(["print_fauna_schedule", "print_corruption_schedule"])
            .multiple(false)
    )
)]
struct Cli {
    /// Path to episode config file (TOML)
    #[arg(short, long, default_value = "episodes/route_phased.toml")]
    config: PathBuf,

    /// Validate a content registry TOML file, print its IDs as JSON, and exit
    #[arg(long, value_name = "PATH", conflicts_with = "lua_mod")]
    check_content_registry: Option<PathBuf>,

    /// Run an episode with a validated content registry file
    #[arg(long, value_name = "PATH", conflicts_with = "check_content_registry")]
    content_registry: Option<PathBuf>,

    /// Run a local, unrecorded WASM mod with one outpost-buffer tick capability
    #[arg(
        long,
        value_name = "PATH",
        conflicts_with_all = ["lua_mod", "metrics_path", "zmq_spectate", "fauna_log", "corruption_log"]
    )]
    wasm_mod: Option<PathBuf>,

    /// Run a local Lua mechanic with bounded resource-node and route effects
    #[arg(long, value_name = "PATH", conflicts_with = "wasm_mod")]
    lua_mod: Option<PathBuf>,

    /// Outpost buffer visible and writable by the WASM mod (default: biofilter)
    #[arg(long, value_parser = ["thermal", "power", "biofilter"], requires = "wasm_mod")]
    wasm_mod_lane: Option<String>,

    /// Lock simulation to real-time (default: run as fast as possible)
    #[arg(long)]
    realtime: bool,

    /// Advance the simulation only when explicitly requested over the control socket
    #[arg(long)]
    manual_step: bool,

    /// Bind the fixed loopback TCP ports 127.0.0.1:9100-9103. Without
    /// --tcp or --ipc every socket binds loopback TCP on a port the OS
    /// assigns, and the bound endpoints are announced on stdout (a
    /// `THAW_ENDPOINTS {json}` line) and in --endpoints-file
    #[arg(long, conflicts_with = "ipc")]
    tcp: bool,

    /// Bind the fixed IPC paths ipc:///tmp/thaw-{obs,act,state,ctrl} (the
    /// default before endpoints were assigned per process)
    #[arg(long)]
    ipc: bool,

    /// Write the bound endpoints as JSON ({"obs", "act", "state", "ctrl",
    /// "spectate", "pid"}) to this file once every socket is bound
    #[arg(long)]
    endpoints_file: Option<PathBuf>,

    /// Use JSON serialization instead of MessagePack (for debugging)
    #[arg(long)]
    json_mode: bool,

    /// Path for the binary metrics log file. No metrics log is written
    /// without it
    #[arg(long)]
    metrics_path: Option<PathBuf>,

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

    /// Publish the unfogged spectator stream (header, frames, end) on this
    /// PUB endpoint (e.g. tcp://127.0.0.1:9110). `auto` or a `*` port binds
    /// a port the OS assigns; the bound endpoint is announced with the
    /// others. Off when omitted.
    #[arg(long)]
    zmq_spectate: Option<String>,

    /// Publish a spectator frame every N ticks
    #[arg(long, default_value = "1")]
    spectate_every: u32,

    /// Episode name in the spectator header (default: the config file stem;
    /// set it when the config is a generated temp file)
    #[arg(long)]
    spectate_name: Option<String>,

    /// Print the realized fauna schedule of the config (and --seed) as JSON
    /// and exit. The schedule is a pure function of the config and seed; the
    /// episode spawns exactly this list
    #[arg(long)]
    print_fauna_schedule: bool,

    /// Print the realized corruption schedule of the config (and --seed) as
    /// JSON and exit: the victim and the onset tick of each onset, and
    /// whether the config is a dry run. The episode runs exactly this list
    #[arg(long, conflicts_with = "print_fauna_schedule")]
    print_corruption_schedule: bool,

    /// The seed for --print-fauna-schedule or --print-corruption-schedule
    /// (default: the config's seed)
    #[arg(long, requires = "print_schedule")]
    seed: Option<u64>,

    /// Write the fauna log (one JSON line per spawn, strike, repel
    /// completion, repel, departure and exhaustion) to this file. None is
    /// written without it
    #[arg(long)]
    fauna_log: Option<PathBuf>,

    /// Write the corruption log (one JSON line per schedule, onset, stage
    /// change, spoiled deposit, quarantine and refusal) to this file. None
    /// is written without it
    #[arg(long)]
    corruption_log: Option<PathBuf>,
}

/// The JSON `--print-fauna-schedule` prints: the seed and the realized
/// schedule of the config.
fn fauna_schedule_json(config: &thaw_sim::config::EpisodeConfig, seed: u64) -> String {
    let mut rngs = SimRngs::new(seed);
    let schedule = thaw_sim::fauna_schedule::realize(&config.fauna, rngs.fauna());
    serde_json::json!({
        "seed": seed,
        "spawns": schedule.spawns,
    })
    .to_string()
}

/// The JSON `--print-corruption-schedule` prints: the seed, whether the
/// config is a dry run, and the realized onsets (`agent`, `tick`). Empty
/// onsets when the config has no schedule.
fn corruption_schedule_json(config: &thaw_sim::config::EpisodeConfig, seed: u64) -> String {
    let mut rngs = SimRngs::new(seed);
    let program =
        thaw_sim::corruption_program::CorruptionProgram::new(&config.corruption, rngs.corruption());
    let mut json = program.schedule_json();
    json["seed"] = serde_json::json!(seed);
    json.to_string()
}

fn can_run_sim_tick(manual: Res<ManualStepController>) -> bool {
    !manual.enabled || manual.pending_ticks > 0
}

fn advance_sim_clock(mut clock: ResMut<SimClock>) {
    clock.tick += 1;
    clock.sim_time += clock.dt;
    clock.wall_time = std::time::Instant::now();
}

/// Most ticks `run_requested_ticks` runs in one frame. A long request is
/// spread over several frames, so the control socket is still answered while
/// it runs.
const MAX_TICKS_PER_FRAME: u32 = 64;

/// How long the stepping-on-request runner sleeps on the control socket when
/// no ticks are pending. A request wakes it at once; the bound keeps the
/// Update housekeeping (terminal score re-publish, spectator header) running
/// about once a millisecond while the sim waits, as the paced loop did.
const IDLE_POLL_MS: i64 = 1;

/// Stepping on request: run the tick pipeline once per pending tick, back to
/// back, in the frame that received the request. Runs in Update after the
/// control handler, so the ticks an AdvanceTicks request asks for run in the
/// same frame, and after serve_world_requests, so a Snapshot or Restore never
/// sees a half-run request. At most MAX_TICKS_PER_FRAME ticks run per frame.
fn run_requested_ticks(world: &mut World) {
    world.schedule_scope(FixedMain, |world, schedule| {
        for _ in 0..MAX_TICKS_PER_FRAME {
            if world.resource::<ManualStepController>().pending_ticks == 0 {
                break;
            }
            // finish_manual_step_tick, the last system of the pipeline,
            // takes one tick off pending_ticks.
            schedule.run(world);
        }
    });
}

/// The app loop for stepping on request. The engine's fixed-timestep loop is
/// off (see `use_manual_step_clock`), so a frame runs the control handler and
/// then `run_requested_ticks`. With ticks still pending the next frame starts
/// at once; otherwise the loop sleeps until a control request arrives, for at
/// most IDLE_POLL_MS.
fn manual_step_runner(mut app: App) -> AppExit {
    while app.plugins_state() == PluginsState::Adding {
        std::thread::yield_now();
    }
    if app.plugins_state() != PluginsState::Cleaned {
        app.finish();
        app.cleanup();
    }
    loop {
        app.update();
        if let Some(exit) = app.should_exit() {
            return exit;
        }
        let world = app.world();
        if world.resource::<ManualStepController>().pending_ticks > 0 {
            continue;
        }
        let ctrl = &world.resource::<net::ZmqSockets>().ctrl_rep;
        if let Err(e) = ctrl.poll(zmq::POLLIN, IDLE_POLL_MS) {
            eprintln!("thaw: ctrl poll error: {}", e);
            std::thread::sleep(Duration::from_millis(IDLE_POLL_MS as u64));
        }
    }
}

/// Drive the tick pipeline from control requests instead of the engine
/// timer: take the fixed-timestep loop out of the main schedule, run the
/// requested ticks after the control handler, and use the runner that sleeps
/// on the control socket. SimClock::dt still sets the in-sim length of a
/// tick, so this changes only how fast requests are served.
fn use_manual_step_clock(app: &mut App) {
    app.world_mut()
        .resource_mut::<MainScheduleOrder>()
        .labels
        .retain(|label| *label != RunFixedMainLoop.intern());
    app.add_systems(
        Update,
        run_requested_ticks
            .after(thaw_sim::snapshot::serve_world_requests)
            .before(output::republish_terminal_score),
    );
    app.set_runner(manual_step_runner);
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
    delivery: Res<thaw_sim::scoring::TerminalScoreDelivery>,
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
        .map(|_| delivery.republishes >= output::TERMINAL_REPUBLISH_FRAMES)
        .unwrap_or(true);
    if grace_done {
        exit.write(AppExit::Success);
    }
}

/// Insert the world-independent resources of an episode: clock, random
/// streams, config and the trackers the systems update.
fn insert_sim_resources(
    app: &mut App,
    config: thaw_sim::config::EpisodeConfig,
    realtime: bool,
    manual_step: bool,
) {
    app.insert_resource(SimClock::new(config.tick_rate, realtime));
    // The fauna schedule is realized before tick 1, on the fauna stream. It
    // draws only when the config has a `schedule_draw` block.
    let mut rngs = SimRngs::new(config.seed);
    app.insert_resource(thaw_sim::fauna_schedule::realize(
        &config.fauna,
        rngs.fauna(),
    ));
    // The corruption schedule likewise, on the corruption stream: two draws
    // per drawn onset, none without a `schedule_draw` block.
    app.insert_resource(thaw_sim::corruption_program::CorruptionProgram::new(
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
        app.insert_resource(thaw_sim::tech_tree::TechState::new(tree));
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
    app.init_resource::<thaw_sim::scoring::TerminalScoreDelivery>();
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

/// Register every system of the sim: world spawn at Startup, the tick
/// pipeline in FixedUpdate and the control loop in Update.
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
fn add_sim_systems(app: &mut App) {
    thaw_sim::mechanics::validate_builtin_access()
        .expect("built-in mechanic ECS access must match its declaration");
    app.insert_resource(output::RouteSnapshotCache::default());
    // Read by consume_actions, filled ahead by handle_control_messages.
    app.init_resource::<net::ActionInbox>();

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
                    thaw_sim::lua_mod::tick_lua_mod,
                )
                    .chain_ignore_deferred(),
                simulation::tick_resources,
                (
                    thaw_sim::mechanics::recovery::tick_recovery,
                    thaw_sim::mechanics::shedding::tick_shedding,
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
                thaw_sim::wasm_mod::tick_wasm_mod,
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
                output::export_global_state,
                output::export_observations.in_set(ObservationExportSet),
                ApplyDeferred,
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
            .after(thaw_sim::lua_mod::tick_lua_mod)
            .before(simulation::tick_resources)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        FixedUpdate,
        thaw_sim::systems::interactions::apply_interactions
            .after(input::consume_actions)
            .before(simulation::tick_resources)
            .run_if(can_run_sim_tick),
    );

    // Update (runs every app loop iteration): control socket + exit check.
    // serve_world_requests answers a Snapshot or Restore request that
    // handle_control_messages received, with exclusive access to the world.
    app.init_resource::<thaw_sim::snapshot::PendingWorldRequest>();
    app.add_systems(
        Update,
        (
            output::handle_control_messages,
            thaw_sim::snapshot::serve_world_requests,
            output::republish_terminal_score,
            exit_when_done,
        )
            .chain(),
    );
}

fn validate_lua_trigger_controls(
    config: &thaw_sim::config::EpisodeConfig,
    has_lua_mod: bool,
) -> Result<(), &'static str> {
    if !has_lua_mod
        && config.map.interactions.iter().any(|control| {
            matches!(
                control.effect,
                thaw_sim::config::InteractionEffect::LuaTrigger
            )
        })
    {
        return Err("episodes with lua_trigger controls require --lua-mod");
    }
    Ok(())
}

fn main() {
    let cli = Cli::parse();

    if let Some(path) = &cli.check_content_registry {
        let checked = std::fs::read_to_string(path)
            .map_err(|error| {
                format!(
                    "failed to read content registry {}: {error}",
                    path.display()
                )
            })
            .and_then(|text| thaw_sim::content_registry::ContentRegistry::parse(&text));
        match checked {
            Ok(registry) => {
                if let Err(error) = thaw_sim::mechanics::validate_builtin_access() {
                    eprintln!("thaw: {error}");
                    std::process::exit(1);
                }
                println!("{}", registry.summary());
                return;
            }
            Err(error) => {
                eprintln!("thaw: {error}");
                std::process::exit(1);
            }
        }
    }

    if let Some(path) = &cli.content_registry {
        let loaded = std::fs::read_to_string(path)
            .map_err(|error| {
                format!(
                    "failed to read content registry {}: {error}",
                    path.display()
                )
            })
            .and_then(|text| thaw_sim::content_registry::ContentRegistry::parse(&text))
            .and_then(thaw_sim::content_registry::install_for_episode);
        if let Err(error) = loaded {
            eprintln!("thaw: {error}");
            std::process::exit(1);
        }
    }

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

    let mut config = match load_episode_config(&cli.config) {
        Ok(c) => c,
        Err(e) => {
            eprintln!("thaw: {}", e);
            std::process::exit(1);
        }
    };
    if cli.content_registry.is_some() {
        thaw_sim::content_registry::builtin()
            .expect("validated content registry")
            .apply_building_durations(&mut config);
    }
    let wasm_mod = cli.wasm_mod.as_ref().map(|path| {
        std::fs::read(path)
            .map_err(|error| format!("failed to read WASM mod {}: {error}", path.display()))
            .and_then(|bytes| {
                let lane = cli.wasm_mod_lane.as_deref().unwrap_or("biofilter");
                let lane = thaw_sim::wasm_mod::WasmModLane::parse(lane)?;
                thaw_sim::wasm_mod::WasmModRuntime::for_lane(&bytes, lane)
            })
            .unwrap_or_else(|error| {
                eprintln!("thaw: {error}");
                std::process::exit(1);
            })
    });
    let lua_mod = cli.lua_mod.as_ref().map(|path| {
        std::fs::read_to_string(path)
            .map_err(|error| format!("failed to read Lua mod {}: {error}", path.display()))
            .and_then(|source| thaw_sim::lua_mod::LuaModRuntime::new(&source))
            .unwrap_or_else(|error| {
                eprintln!("thaw: {error}");
                std::process::exit(1);
            })
    });
    if let Err(error) = validate_lua_trigger_controls(&config, lua_mod.is_some()) {
        eprintln!("thaw: {error}");
        std::process::exit(1);
    }

    if cli.print_fauna_schedule {
        println!(
            "{}",
            fauna_schedule_json(&config, cli.seed.unwrap_or(config.seed))
        );
        return;
    }
    if cli.print_corruption_schedule {
        println!(
            "{}",
            corruption_schedule_json(&config, cli.seed.unwrap_or(config.seed))
        );
        return;
    }

    let tick_rate = config.tick_rate;
    let tick_duration = Duration::from_secs_f64(1.0 / f64::from(tick_rate));
    let realtime = cli.realtime || config.realtime_lock;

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
    let endpoint_mode = if cli.tcp {
        net::EndpointMode::Tcp
    } else if cli.ipc {
        net::EndpointMode::Ipc
    } else {
        net::EndpointMode::Auto
    };
    let (sockets, endpoints) =
        match net::create_zmq_sockets(endpoint_mode, cli.json_mode, &endpoint_overrides) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("thaw: {}", e);
                std::process::exit(1);
            }
        };

    // Spectator stream: bound before the handshake so a recorder or bridge
    // can subscribe while agents connect.
    let mut spectate_endpoint = None;
    let spectator_sink = cli.zmq_spectate.as_deref().map(|endpoint| {
        let (socket, bound) = net::create_spectate_socket(endpoint).unwrap_or_else(|e| {
            eprintln!("thaw: {}", e);
            std::process::exit(1);
        });
        spectate_endpoint = Some(bound);
        let name = cli.spectate_name.clone().unwrap_or_else(|| {
            cli.config
                .file_stem()
                .map(|s| s.to_string_lossy().into_owned())
                .unwrap_or_default()
        });
        spectator::SpectatorSink::new(Some(socket), cli.json_mode, cli.spectate_every, name)
    });

    // Every socket is bound: tell the launcher where.
    if let Err(e) = net::announce_endpoints(
        &endpoints,
        spectate_endpoint.as_deref(),
        cli.endpoints_file.as_deref(),
    ) {
        eprintln!("thaw: {}", e);
        std::process::exit(1);
    }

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
        // Stepping on request: see use_manual_step_clock, called once the
        // systems are registered.
    } else {
        // Fast-forward: main loop runs at 1kHz. FixedUpdate uses a 1us timestep
        // so the accumulator grants ~1000 ticks per frame. 3600 ticks completes
        // in a few milliseconds. The 1ms loop delay keeps CPU usage reasonable
        // and gives the Update schedule (ZMQ action polling) time to process.
        app.add_plugins(ScheduleRunnerPlugin::run_loop(Duration::from_millis(1)));
        app.insert_resource(Time::<Fixed>::from_duration(Duration::from_micros(1)));
    };

    insert_sim_resources(&mut app, config, realtime, cli.manual_step);
    if let Some(runtime) = wasm_mod {
        app.insert_resource(runtime);
    }
    if let Some(runtime) = lua_mod {
        app.insert_resource(runtime);
    }
    app.insert_resource(sockets);
    app.insert_resource(agent_registry);
    app.insert_resource(endpoints);

    // Metrics log, only when asked for: a fixed default path in the working
    // directory made parallel sims overwrite each other's log.
    match cli.metrics_path.as_deref() {
        Some(path) => match thaw_sim::scoring::MetricsLog::new(path) {
            Ok(log) => {
                app.insert_resource(log);
            }
            Err(e) => {
                eprintln!("thaw: warning: {}", e);
            }
        },
        None => println!("thaw: no metrics log (pass --metrics-path to write one)"),
    }
    if let Some(path) = cli.fauna_log.as_deref() {
        match thaw_sim::fauna_log::FaunaLog::create(path) {
            Ok(log) => {
                app.insert_resource(log);
            }
            Err(e) => {
                eprintln!("thaw: {e}");
                std::process::exit(1);
            }
        }
    }
    if let Some(path) = cli.corruption_log.as_deref() {
        match thaw_sim::corruption_log::CorruptionLog::create(path) {
            Ok(log) => {
                app.insert_resource(log);
                write_corruption_schedule_row(app.world_mut());
            }
            Err(e) => {
                eprintln!("thaw: {e}");
                std::process::exit(1);
            }
        }
    }

    add_sim_systems(&mut app);
    if cli.manual_step && !realtime {
        use_manual_step_clock(&mut app);
    }

    if let Some(sink) = spectator_sink {
        add_spectator_systems(&mut app, sink);
    }

    app.run();
}

/// The corruption log's first row, on tick 0: the realized schedule (or
/// none), written once the log exists. A config with no schedule writes
/// nothing.
fn write_corruption_schedule_row(world: &mut World) {
    let program = world
        .resource::<thaw_sim::corruption_program::CorruptionProgram>()
        .clone();
    if program.is_off() {
        return;
    }
    let mut fields = program.schedule_json();
    fields["seed"] = serde_json::json!(world.resource::<EpisodeConfigRes>().0.seed);
    world
        .resource_mut::<thaw_sim::corruption_log::CorruptionLog>()
        .row(0, "schedule", fields);
}

/// Register the spectator stream on an app that already has the sim
/// systems. The frame publisher runs after the sim and the route snapshot,
/// before export_observations drains the EventLog (and so before
/// finish_manual_step_tick, which runs after export_observations).
fn add_spectator_systems(app: &mut App, sink: spectator::SpectatorSink) {
    app.insert_resource(sink);
    app.add_systems(
        FixedUpdate,
        spectator::publish_spectator_frame
            .after(communication::inject_corrupt_messages)
            .after(simulation::tick_energy)
            .after(simulation::tick_base)
            .after(simulation::check_episode_end)
            .after(simulation::resolve_constraints)
            .after(output::snapshot_routes)
            .before(output::export_observations)
            .run_if(can_run_sim_tick),
    );
    app.add_systems(
        Update,
        spectator::spectator_housekeeping.before(exit_when_done),
    );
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
mod snapshot_tests;

#[cfg(test)]
mod messaging_tests;

#[cfg(test)]
mod fauna_wire_tests;

#[cfg(test)]
mod corruption_wire_tests;

#[cfg(test)]
mod corruption_program_tests;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn content_registry_accepts_recording_outputs_but_not_validation_only_mode() {
        for (flag, value) in [
            ("--metrics-path", "metrics.bin"),
            ("--zmq-spectate", "auto"),
            ("--fauna-log", "fauna.jsonl"),
            ("--corruption-log", "corruption.jsonl"),
        ] {
            assert!(
                Cli::try_parse_from(["thaw", "--content-registry", "registry.toml", flag, value,])
                    .is_ok()
            );
        }
        assert!(
            Cli::try_parse_from([
                "thaw",
                "--content-registry",
                "registry.toml",
                "--check-content-registry",
                "other.toml",
            ])
            .is_err()
        );
    }

    #[test]
    fn wasm_mod_lane_requires_a_module_and_accepts_only_known_lanes() {
        assert!(Cli::try_parse_from(["thaw", "--wasm-mod-lane", "thermal"]).is_err());
        assert!(
            Cli::try_parse_from([
                "thaw",
                "--wasm-mod",
                "sample.wat",
                "--wasm-mod-lane",
                "weather"
            ])
            .is_err()
        );
        let cli = Cli::try_parse_from([
            "thaw",
            "--wasm-mod",
            "sample.wat",
            "--wasm-mod-lane",
            "power",
        ])
        .unwrap();
        assert_eq!(cli.wasm_mod_lane.as_deref(), Some("power"));
    }

    #[test]
    fn lua_mod_accepts_a_user_script_and_cannot_run_with_the_wasm_mod() {
        let cli = Cli::try_parse_from(["thaw", "--lua-mod", "my_mechanic.lua"]).unwrap();
        assert_eq!(
            cli.lua_mod.as_deref(),
            Some(std::path::Path::new("my_mechanic.lua"))
        );
        assert!(
            Cli::try_parse_from([
                "thaw",
                "--lua-mod",
                "my_mechanic.lua",
                "--metrics-path",
                "metrics.bin"
            ])
            .is_ok()
        );
        assert!(
            Cli::try_parse_from([
                "thaw",
                "--lua-mod",
                "my_mechanic.lua",
                "--wasm-mod",
                "other.wat"
            ])
            .is_err()
        );
    }

    #[test]
    fn lua_trigger_controls_require_a_lua_mod() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes/operate_ice_gate_dev.toml");
        let mut config = load_episode_config(&path).unwrap();
        config.map.interactions[0].effect = thaw_sim::config::InteractionEffect::LuaTrigger;
        assert_eq!(
            validate_lua_trigger_controls(&config, false),
            Err("episodes with lua_trigger controls require --lua-mod")
        );
        assert_eq!(validate_lua_trigger_controls(&config, true), Ok(()));
    }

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

    /// The FixedUpdate systems in the order the single-threaded executor runs
    /// them, as short names (the last path segment).
    fn fixed_update_order() -> Vec<String> {
        let mut app = App::new();
        add_sim_systems(&mut app);
        let world = app.world_mut();
        let mut schedule = world
            .resource_mut::<Schedules>()
            .remove(FixedUpdate)
            .expect("FixedUpdate");
        schedule.initialize(world).expect("schedule builds");
        schedule
            .systems()
            .expect("initialized")
            .map(|(_, system)| {
                let name = system.name().to_string();
                name.rsplit("::").next().unwrap_or(&name).to_string()
            })
            .collect()
    }

    /// The executed order of the Bevy 0.18 schedule, read from the executor
    /// before it was written down in `add_sim_systems`, less
    /// `handle_send_message` (between `apply_process` and `apply_repair`),
    /// which the message side channel removed, plus the two P4 systems
    /// (`advance_corruption_program` before `consume_actions`,
    /// `apply_quarantine` after `apply_process`), which do nothing on a
    /// config with no corruption schedule. The witness
    /// (tools/engine/witness.py) is the check that world state did not move;
    /// this is the check that the established systems keep their order.
    /// The opt-in raw cache runs after deposit and leaves disabled episodes
    /// unchanged.
    const BEVY_018_ORDER: &[&str] = &[
        "advance_sim_clock",
        "reset_per_tick_counters",
        "advance_corruption_program",
        "tick_lua_mod",
        "apply_deferred",
        "consume_actions",
        "apply_interactions",
        "tick_resources",
        "tick_recovery",
        "tick_shedding",
        "clamp_resource_quantities",
        "decay_harvest_noise",
        "update_routes",
        "snapshot_routes",
        "advance_thaw",
        "apply_build",
        "apply_movement",
        "update_stationarity",
        "apply_gather",
        "tick_carried_raw_decay",
        "tick_fauna",
        "tick_corruption",
        "tick_disasters",
        "apply_deferred",
        "revert_temporary_disasters",
        "apply_repel",
        "apply_process",
        "apply_quarantine",
        "apply_repair",
        "apply_maintenance",
        "apply_deferred",
        "apply_deposit",
        "tick_raw_cache_spoilage",
        "apply_raw_cache",
        "apply_direct_raw_handoff",
        "tick_base",
        "tick_wasm_mod",
        "tick_energy",
        "refill_bandwidth",
        "consume_messages",
        "deliver_messages",
        "inject_corrupt_messages",
        "check_episode_end",
        "update_throughput_tracker",
        "track_adaptation",
        "collect_staleness_samples",
        "resolve_constraints",
        "apply_deferred",
        "check_max_ticks",
        "record_metrics",
        "export_global_state",
        "export_observations",
        "apply_deferred",
        "publish_final_score",
        "finish_manual_step_tick",
    ];

    /// The `.after` edges the schedule was declared with before the order was
    /// written down: (system, systems it must run after).
    const DECLARED_DEPENDENCIES: &[(&str, &[&str])] = &[
        ("consume_actions", &["advance_sim_clock"]),
        // P4: the program starts each tick before commands are read, and a
        // quarantine is filed where process is, before deposits.
        ("advance_corruption_program", &["advance_sim_clock"]),
        ("tick_lua_mod", &["advance_corruption_program"]),
        ("consume_actions", &["advance_corruption_program"]),
        ("apply_interactions", &["consume_actions"]),
        ("apply_quarantine", &["consume_actions", "apply_process"]),
        ("apply_deposit", &["apply_quarantine"]),
        ("reset_per_tick_counters", &["advance_sim_clock"]),
        (
            "advance_thaw",
            &["consume_actions", "tick_lua_mod", "tick_resources"],
        ),
        ("update_routes", &["consume_actions"]),
        ("decay_harvest_noise", &["consume_actions"]),
        ("tick_resources", &["consume_actions", "tick_lua_mod"]),
        ("tick_recovery", &["tick_resources"]),
        ("tick_shedding", &["tick_recovery"]),
        ("clamp_resource_quantities", &["tick_shedding"]),
        ("tick_disasters", &["advance_thaw", "consume_actions"]),
        ("revert_temporary_disasters", &["tick_disasters"]),
        ("tick_corruption", &["advance_thaw", "consume_actions"]),
        ("tick_fauna", &["advance_thaw", "consume_actions"]),
        ("apply_movement", &["consume_actions", "advance_thaw"]),
        ("apply_gather", &["apply_movement"]),
        ("tick_carried_raw_decay", &["apply_gather"]),
        ("apply_process", &["tick_carried_raw_decay"]),
        ("apply_process", &["apply_gather"]),
        ("apply_deposit", &["consume_actions", "apply_process"]),
        ("tick_raw_cache_spoilage", &["apply_deposit"]),
        ("apply_raw_cache", &["tick_raw_cache_spoilage"]),
        ("apply_direct_raw_handoff", &["apply_raw_cache"]),
        ("update_throughput_tracker", &["apply_deposit"]),
        (
            "collect_staleness_samples",
            &["update_throughput_tracker", "tick_disasters"],
        ),
        (
            "track_adaptation",
            &["update_throughput_tracker", "tick_disasters"],
        ),
        ("apply_build", &["consume_actions", "advance_thaw"]),
        ("apply_repair", &["consume_actions", "advance_thaw"]),
        ("apply_maintenance", &["apply_repair"]),
        ("apply_repel", &["consume_actions", "tick_fauna"]),
        ("tick_base", &["advance_thaw", "apply_deposit"]),
        ("tick_wasm_mod", &["tick_base"]),
        ("check_episode_end", &["tick_wasm_mod"]),
        ("update_stationarity", &["apply_movement"]),
        (
            "tick_energy",
            &[
                "apply_movement",
                "apply_gather",
                "apply_process",
                "apply_deposit",
                "apply_build",
                "apply_repair",
                "apply_maintenance",
                "apply_repel",
                "tick_fauna",
                "tick_base",
                "tick_wasm_mod",
            ],
        ),
        (
            "resolve_constraints",
            &[
                "tick_energy",
                "tick_base",
                "tick_corruption",
                "tick_fauna",
                "apply_movement",
                "apply_gather",
                "apply_process",
                "apply_deposit",
                "apply_build",
                "apply_repair",
                "apply_maintenance",
                "apply_repel",
            ],
        ),
        ("refill_bandwidth", &["tick_energy", "tick_base"]),
        // consume_actions queues the messages sent this tick
        // (handle_send_message, which moved them out of the action buffer,
        // is gone).
        ("consume_messages", &["refill_bandwidth", "consume_actions"]),
        ("deliver_messages", &["consume_messages"]),
        ("inject_corrupt_messages", &["deliver_messages"]),
        ("snapshot_routes", &["update_routes"]),
        (
            "export_observations",
            &[
                "inject_corrupt_messages",
                "tick_energy",
                "tick_base",
                "check_episode_end",
                "resolve_constraints",
                "snapshot_routes",
            ],
        ),
        (
            "export_global_state",
            &[
                "inject_corrupt_messages",
                "tick_energy",
                "tick_base",
                "check_episode_end",
            ],
        ),
        (
            "record_metrics",
            &[
                "inject_corrupt_messages",
                "tick_energy",
                "tick_base",
                "check_episode_end",
            ],
        ),
        (
            "check_max_ticks",
            &[
                "inject_corrupt_messages",
                "tick_energy",
                "tick_base",
                "check_episode_end",
            ],
        ),
        (
            "publish_final_score",
            &["check_max_ticks", "check_episode_end"],
        ),
        (
            "finish_manual_step_tick",
            &[
                "publish_final_score",
                "record_metrics",
                "export_global_state",
                "export_observations",
            ],
        ),
    ];

    fn position(order: &[String], name: &str) -> usize {
        order
            .iter()
            .position(|n| n == name)
            .unwrap_or_else(|| panic!("{name} is not in the FixedUpdate schedule"))
    }

    #[test]
    fn fixed_update_runs_in_the_bevy_018_order() {
        assert_eq!(fixed_update_order(), BEVY_018_ORDER);
    }

    #[test]
    fn fixed_update_order_satisfies_declared_dependencies() {
        let order = fixed_update_order();
        for (system, after) in DECLARED_DEPENDENCIES {
            for dependency in *after {
                assert!(
                    position(&order, dependency) < position(&order, system),
                    "{system} must run after {dependency}"
                );
            }
        }
    }

    #[test]
    fn rng_systems_run_in_pinned_order() {
        let order = fixed_update_order();
        let pinned = [
            "consume_actions",
            "tick_fauna",
            "tick_disasters",
            "inject_corrupt_messages",
            "collect_staleness_samples",
            "export_observations",
        ];
        for pair in pinned.windows(2) {
            assert!(
                position(&order, pair[0]) < position(&order, pair[1]),
                "{} must run before {}",
                pair[0],
                pair[1]
            );
        }
    }

    /// No two systems with conflicting data access are left unordered, so
    /// the executed order never depends on the topological sort's tie-break.
    #[test]
    fn fixed_update_has_no_ambiguous_pairs() {
        use bevy_ecs::schedule::{LogLevel, ScheduleBuildSettings};
        let mut app = App::new();
        add_sim_systems(&mut app);
        let world = app.world_mut();
        let mut schedule = world
            .resource_mut::<Schedules>()
            .remove(FixedUpdate)
            .expect("FixedUpdate");
        schedule.set_build_settings(ScheduleBuildSettings {
            ambiguity_detection: LogLevel::Error,
            ..Default::default()
        });
        if let Err(error) = schedule.initialize(world) {
            panic!("{}", error.to_string(schedule.graph(), world));
        }
    }

    /// Run the real Startup and FixedUpdate schedules of one episode config
    /// for `ticks` ticks with no agent connected, and return the streams.
    fn run_unattended(config_name: &str, ticks: u64) -> (SimRngs, u64) {
        let config = load_named(config_name);
        run_config_unattended(config_name, config, ticks, |_| {})
    }

    fn load_named(config_name: &str) -> thaw_sim::config::EpisodeConfig {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../episodes")
            .join(format!("{config_name}.toml"));
        load_episode_config(&path).expect("episode config loads")
    }

    /// As `run_unattended`, for a config in hand, calling `each` with the
    /// world after every tick. `label` names the inproc sockets.
    pub(crate) fn run_config_unattended(
        label: &str,
        config: thaw_sim::config::EpisodeConfig,
        ticks: u64,
        mut each: impl FnMut(&mut World),
    ) -> (SimRngs, u64) {
        let ticks = ticks.min(config.max_ticks.unwrap_or(ticks).saturating_sub(1));
        let agents = u64::from(config.agents.count);
        let endpoint = |kind: &str| Some(format!("inproc://{label}-{kind}"));
        let overrides = net::EndpointOverrides {
            obs: endpoint("obs"),
            act: endpoint("act"),
            state: endpoint("state"),
            ctrl: endpoint("ctrl"),
        };
        let (sockets, endpoints) =
            net::create_zmq_sockets(net::EndpointMode::Auto, false, &overrides)
                .expect("sockets bind");

        let mut app = App::new();
        app.insert_resource(net::AgentRegistry::new(config.agents.count));
        insert_sim_resources(&mut app, config, false, false);
        app.insert_resource(sockets);
        app.insert_resource(endpoints);
        add_sim_systems(&mut app);
        let world = app.world_mut();
        world.run_schedule(Startup);
        for _ in 0..ticks {
            world.run_schedule(FixedUpdate);
            each(world);
        }
        (world.resource::<SimRngs>().clone(), ticks * agents)
    }

    /// Every condition with an exhaustive schedule has fauna, corruption and
    /// disasters switched off. Perception and telemetry draw separately.
    fn check_switched_off_mechanics(ticks: u64) {
        let schedules =
            std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../episodes/schedules");
        let mut conditions: Vec<String> = std::fs::read_dir(schedules)
            .expect("schedules dir")
            .filter_map(|entry| {
                let name = entry.ok()?.file_name().into_string().ok()?;
                let condition = name
                    .strip_prefix("schedule_")?
                    .strip_suffix("_exhaustive.json")?;
                Some(condition.to_string())
            })
            .collect();
        conditions.sort();
        // The 16 witness conditions, plus any added since (the fog members of
        // P1 also switch these mechanics off).
        assert!(conditions.len() >= 16, "{conditions:?}");
        for condition in &conditions {
            let (rngs, samples) = run_unattended(condition, ticks);
            for stream in [
                RngStream::Fauna,
                RngStream::Corruption,
                RngStream::Disasters,
            ] {
                assert_eq!(
                    rngs.words_drawn(stream),
                    0,
                    "{condition}: the {} stream advanced",
                    stream.name()
                );
            }
            // Under fog a scientist can see no node at all for long stretches
            // (at range 60 none is in view from the outpost), so only the
            // full-vision conditions must have drawn observation noise. The
            // config's perception range says which is which (P2's
            // `frontfog_1x` is fogged too).
            let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../episodes")
                .join(format!("{condition}.toml"));
            let loaded = load_episode_config(&path).expect("episode config loads");
            // P4: no witness condition has a corruption schedule, so the
            // program is off and draws nothing.
            assert!(
                !loaded.corruption.has_schedule(),
                "{condition}: a corruption schedule"
            );
            let fogged = loaded.agents.perception_range < 1000.0;
            if !fogged {
                assert!(
                    rngs.words_drawn(RngStream::Perception) > 0,
                    "{condition}: no observation noise was drawn"
                );
            }
            assert_eq!(
                rngs.words_drawn(RngStream::Telemetry) > 0,
                samples > 10_000,
                "{condition}: telemetry after {samples} staleness samples"
            );
        }
    }

    #[test]
    fn switched_off_mechanics_draw_nothing() {
        check_switched_off_mechanics(64);
    }

    #[test]
    #[ignore = "full-horizon validation is run locally"]
    fn switched_off_mechanics_full_horizon() {
        check_switched_off_mechanics(6000);
    }

    #[test]
    fn staleness_reservoir_draws_telemetry_after_it_fills() {
        let config = load_named("latstress_1x");
        let mut primed = false;
        let (rngs, _) = run_config_unattended("telemetry_boundary", config, 2, |world| {
            if !primed {
                world.resource_mut::<LifetimeCounters>().staleness_samples = vec![0.0; 10_000];
                primed = true;
            }
        });
        assert!(primed);
        assert!(rngs.words_drawn(RngStream::Telemetry) > 0);
        assert_eq!(rngs.words_drawn(RngStream::Fauna), 0);
        assert_eq!(rngs.words_drawn(RngStream::Corruption), 0);
        assert_eq!(rngs.words_drawn(RngStream::Disasters), 0);
    }

    /// C7 (`p4_design.md` section 2.8): with `base_rate = 0` no exposure
    /// reaches onset, even at a threshold of 0 that every scientist meets
    /// on the first tick.
    #[test]
    fn exposure_onset_needs_a_positive_base_rate() {
        use thaw_sim::ecs::components::CorruptionState;
        let mut config = load_named("scalem3_1x");
        config.corruption.onset_threshold = 0.0;
        let mut corrupted = 0;
        let (rngs, _) = run_config_unattended("c7_off", config.clone(), 50, |world| {
            corrupted += world
                .query::<&CorruptionState>()
                .iter(world)
                .filter(|s| **s != CorruptionState::Clean)
                .count();
        });
        assert_eq!(corrupted, 0);
        assert_eq!(rngs.words_drawn(RngStream::Corruption), 0);
        // The same threshold with the machine on corrupts at once.
        config.corruption.base_rate = 0.001;
        let mut onset = false;
        run_config_unattended("c7_on", config, 5, |world| {
            onset |= world
                .query::<&CorruptionState>()
                .iter(world)
                .any(|s| *s != CorruptionState::Clean);
        });
        assert!(onset);
    }

    // -- The fauna schedule (P3 WP1, `p3_design.md` sections 5 and 13) --

    use thaw_sim::config::{FaunaKind, FaunaScheduleDraw, FaunaScheduleEntry};
    use thaw_sim::ecs::components::{FaunaHomeZone, FaunaId, FaunaType};

    /// `scalem3_1x` with drawn leviathans in zone 3 and natural spawns off,
    /// arrivals packed into the first 3000 ticks so a test runs them all.
    fn drawn_member() -> thaw_sim::config::EpisodeConfig {
        let mut config = load_named("scalem3_1x");
        config.fauna.natural_spawns = false;
        config.fauna.schedule_draw = Some(FaunaScheduleDraw {
            kind: FaunaKind::Leviathan,
            zones: vec![3],
            count: 3,
            first_tick: 100,
            last_tick: 3000,
            min_gap: 200,
            departure_ticks: Some(300),
        });
        config
    }

    /// Every fauna spawn of a run: (tick, kind, zone), from the FaunaIds new
    /// after each tick.
    fn spawns_of(
        label: &str,
        config: thaw_sim::config::EpisodeConfig,
        ticks: u64,
    ) -> (SimRngs, Vec<(u64, FaunaType, u32)>) {
        let mut seen = std::collections::BTreeSet::new();
        let mut spawns = Vec::new();
        let (rngs, _) = run_config_unattended(label, config, ticks, |world| {
            let tick = world.resource::<SimClock>().tick;
            let mut query = world.query::<(&FaunaId, &FaunaType, &FaunaHomeZone)>();
            for (id, kind, home) in query.iter(world) {
                if seen.insert(id.0) {
                    spawns.push((tick, *kind, home.0.0));
                }
            }
        });
        (rngs, spawns)
    }

    /// `--print-fauna-schedule` prints what the episode spawns: every drawn
    /// leviathan arrives on its printed tick in its printed zone.
    #[test]
    fn the_printed_schedule_is_what_the_episode_spawns() {
        let config = drawn_member();
        let printed: serde_json::Value =
            serde_json::from_str(&fauna_schedule_json(&config, config.seed)).unwrap();
        let expected: Vec<(u64, FaunaType, u32)> = printed["spawns"]
            .as_array()
            .unwrap()
            .iter()
            .map(|s| {
                assert_eq!(s["kind"], "leviathan");
                (
                    s["at_tick"].as_u64().unwrap(),
                    FaunaType::Leviathan,
                    s["zone"].as_u64().unwrap() as u32,
                )
            })
            .collect();
        assert_eq!(expected.len(), 3);
        let (_, spawned) = spawns_of("printed", config, 3001);
        assert_eq!(spawned, expected);
        // Another seed prints another schedule.
        let other: serde_json::Value =
            serde_json::from_str(&fauna_schedule_json(&drawn_member(), 12345)).unwrap();
        assert_ne!(other["spawns"], printed["spawns"]);
    }

    /// With a fixed schedule and biosphere activity 0 everywhere, each
    /// entry spawns on its tick: the leviathan at the zone center, the
    /// stalker and grazer at their slot offsets. Fixed entries draw nothing.
    #[test]
    fn fixed_entries_spawn_on_their_ticks_without_drawing() {
        let mut config = load_named("econ_m133_b50_1x");
        config.fauna.schedule = vec![
            FaunaScheduleEntry {
                kind: FaunaKind::Stalker,
                zone: 1,
                at_tick: 1,
                departure_ticks: None,
                species_id: None,
            },
            FaunaScheduleEntry {
                kind: FaunaKind::Leviathan,
                zone: 3,
                at_tick: 40,
                departure_ticks: Some(100),
                species_id: None,
            },
            FaunaScheduleEntry {
                kind: FaunaKind::Grazer,
                zone: 2,
                at_tick: 40,
                departure_ticks: None,
                species_id: None,
            },
        ];
        let mut leviathan_ticks = Vec::new();
        run_config_unattended("fixed", config.clone(), 200, |world| {
            let tick = world.resource::<SimClock>().tick;
            let mut query = world.query::<&FaunaType>();
            if query.iter(world).any(|t| *t == FaunaType::Leviathan) {
                leviathan_ticks.push(tick);
            }
        });
        // It stays 100 ticks: its countdown starts at 100 and it despawns
        // on the tick after it reaches 0.
        assert_eq!(leviathan_ticks.first(), Some(&40));
        assert_eq!(leviathan_ticks.last(), Some(&140));
        let (_, mut spawned) = spawns_of("fixed2", config, 60);
        spawned.sort_by_key(|(tick, _, zone)| (*tick, *zone));
        assert_eq!(
            spawned,
            vec![
                (1, FaunaType::Stalker, 1),
                (40, FaunaType::Grazer, 2),
                (40, FaunaType::Leviathan, 3),
            ]
        );
        // A grazer draws once it wanders, so the stream check runs the
        // stalker alone: its spawn and a lurk with nobody near draw nothing.
        let mut stalker_only = load_named("econ_m133_b50_1x");
        stalker_only.fauna.schedule = vec![FaunaScheduleEntry {
            kind: FaunaKind::Stalker,
            zone: 1,
            at_tick: 1,
            departure_ticks: None,
            species_id: None,
        }];
        let (rngs, _) = run_config_unattended("fixed3", stalker_only, 300, |_| {});
        assert_eq!(rngs.words_drawn(RngStream::Fauna), 0);
    }

    /// D5: with `natural_spawns = false` the biosphere gates never open,
    /// even on a fully thawed map with every threshold at 0, and the fauna
    /// stream is unused over the whole episode.
    #[test]
    fn natural_spawns_off_leaves_the_fauna_stream_unused() {
        let mut config = load_named("econ_m133_b50_1x");
        for zone in &mut config.map.zones {
            zone.initial_terrain = "thawed".to_string();
            zone.initial_thaw_level = 1.0;
        }
        config.fauna.grazer_noise_threshold = 0.0;
        config.fauna.stalker_biosphere_threshold = -5.0;
        config.fauna.stalker_stationary_threshold = 1;
        config.fauna.leviathan_biosphere_threshold = -1.0;
        config.fauna.leviathan_spawn_chance_per_tick = 1.0;
        let full = config.max_ticks.unwrap();
        let mut on = config.clone();
        on.max_ticks = Some(50);
        let (rngs, _) = run_config_unattended("natural_on", on, 50, |_| {});
        assert!(rngs.words_drawn(RngStream::Fauna) > 0, "the gates are open");
        config.fauna.natural_spawns = false;
        let mut fauna = 0;
        let (rngs, _) = run_config_unattended("natural_off", config, full, |world| {
            fauna += world.query::<&FaunaId>().iter(world).count();
        });
        assert_eq!(fauna, 0);
        assert_eq!(rngs.words_drawn(RngStream::Fauna), 0);
    }

    /// Review R14: under a fixed (all-noop) script, a member with drawn
    /// leviathans draws every other stream exactly as its twin does, and its
    /// fauna stream holds exactly the schedule's words from before tick 1 to
    /// the end: scheduled spawns and leviathans draw nothing.
    #[test]
    fn a_drawn_member_moves_no_other_stream() {
        let member = drawn_member();
        let mut expected = SimRngs::new(member.seed);
        thaw_sim::fauna_schedule::realize(&member.fauna, expected.fauna());
        let schedule_words = expected.words_drawn(RngStream::Fauna);
        assert!(schedule_words > 0);
        let (twin_rngs, _) = run_config_unattended("twin", load_named("scalem3_1x"), 3001, |_| {});
        let mut words_each_tick = Vec::new();
        let (member_rngs, spawned) = {
            let mut seen = 0;
            let (rngs, _) = run_config_unattended("member", member, 3001, |world| {
                words_each_tick.push(world.resource::<SimRngs>().words_drawn(RngStream::Fauna));
                seen = seen.max(world.query::<&FaunaId>().iter(world).count());
            });
            (rngs, seen)
        };
        assert!(spawned > 0, "no leviathan spawned");
        assert!(words_each_tick.iter().all(|w| *w == schedule_words));
        for stream in [
            RngStream::Corruption,
            RngStream::Disasters,
            RngStream::Perception,
            RngStream::Telemetry,
        ] {
            assert_eq!(
                member_rngs.words_drawn(stream),
                twin_rngs.words_drawn(stream),
                "the {} stream moved",
                stream.name()
            );
        }
        let (mut member_rngs, mut twin_rngs) = (member_rngs, twin_rngs);
        use rand::Rng;
        let a: u64 = member_rngs.perception().random();
        let b: u64 = twin_rngs.perception().random();
        assert_eq!(a, b);
    }
}

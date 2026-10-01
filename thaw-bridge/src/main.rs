//! thaw-bridge: subscribe to a thaw-sim spectator stream and serve it over
//! WebSocket, and optionally relay human seats to the per-agent runner.
//!
//!   thaw-bridge --spectate tcp://127.0.0.1:9110 --listen 127.0.0.1:9111
//!
//! Then point thaw-viewer at it: `thaw-viewer --live ws://127.0.0.1:9111`
//! natively, or `?live=ws://127.0.0.1:9111` on the web build.
//!
//! With a human seat (`llm_agent.py --human-seat`, docs/reboot/human_seat_design.md):
//!
//!   thaw-bridge --spectate tcp://127.0.0.1:9110 --listen 127.0.0.1:9111 \
//!       --seat-tokens tokens.json --seat-endpoints run.jsonl.seat.json
//!
//! serves seat 0 at `ws://127.0.0.1:9111/seat/0?token=<token>` (see the
//! `seat` module for the route, the tokens file and the relay).

use std::net::TcpListener;
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::time::Duration;

use clap::Parser;
use thaw_bridge::seat::RunnerEndpoints;
use thaw_bridge::{
    CLIENT_QUEUE, Hub, Limits, SeatConfig, SeatRelay, SharedHub, run_listener_with, run_subscriber,
};

#[derive(Parser, Debug)]
#[command(
    name = "thaw-bridge",
    about = "Relay the thaw-sim spectator stream, and human seats, to WebSocket clients"
)]
struct Cli {
    /// Spectate PUB endpoint of the sim (its --zmq-spectate)
    #[arg(long, default_value = "tcp://127.0.0.1:9110")]
    spectate: String,

    /// Address to serve WebSocket clients on
    #[arg(long, default_value = "127.0.0.1:9111")]
    listen: String,

    /// Most WebSocket connections served at once, seats included; more get
    /// an HTTP 503
    #[arg(long, default_value = "64")]
    max_clients: usize,

    /// Messages queued per client; a slow client loses its oldest frames
    /// (a seat only its superseded views)
    #[arg(long, default_value_t = CLIENT_QUEUE)]
    client_queue: usize,

    /// Seconds a client may take to finish the handshake or take one write
    #[arg(long, default_value = "5")]
    client_timeout: u64,

    /// Print relay counters every N seconds (0 turns it off)
    #[arg(long, default_value = "10")]
    stats_every: u64,

    /// Seat and observer tokens, JSON: {"seats": {"0": "<token>"},
    /// "observer": "<token>"}. Turns on the seat route (/seat/<id>) and the
    /// token rules of the spectator route, which then refuses a request with
    /// no token. Keep it owner-only.
    #[arg(long)]
    seat_tokens: Option<PathBuf>,

    /// The runner's seat endpoints file (--seat-endpoints-file of
    /// llm_agent.py): its ROUTER and relay key. The bridge waits for it.
    #[arg(long, requires = "seat_tokens")]
    seat_endpoints: Option<PathBuf>,

    /// Seconds to wait for the seat endpoints file
    #[arg(long, default_value = "600")]
    seat_wait_s: u64,

    /// Milliseconds a seat client may stay silent before the bridge pings
    /// the runner for it
    #[arg(long, default_value = "5000")]
    seat_ping_ms: u64,
}

fn main() {
    let cli = Cli::parse();
    let hub: SharedHub = Arc::new(Mutex::new(Hub::default()));

    let listener = TcpListener::bind(&cli.listen).unwrap_or_else(|e| {
        eprintln!("thaw-bridge: cannot listen on {}: {e}", cli.listen);
        std::process::exit(1);
    });
    let seats = cli.seat_tokens.as_ref().map(|path| {
        let text = std::fs::read_to_string(path).unwrap_or_else(|e| {
            eprintln!("thaw-bridge: cannot read {}: {e}", path.display());
            std::process::exit(1);
        });
        let mut config = SeatConfig::from_tokens_json(&text).unwrap_or_else(|e| {
            eprintln!("thaw-bridge: {e}");
            std::process::exit(1);
        });
        config.ping_every = Duration::from_millis(cli.seat_ping_ms.max(1));
        SeatRelay::new(config)
    });
    let addr = listener
        .local_addr()
        .map(|a| a.to_string())
        .unwrap_or(cli.listen.clone());
    println!("thaw-bridge: {} -> ws://{addr}", cli.spectate);
    if let Some(relay) = &seats {
        let listed: Vec<String> = relay.seats().iter().map(|s| s.to_string()).collect();
        println!(
            "thaw-bridge: seats [{}] at ws://{addr}/seat/<id>",
            listed.join(", ")
        );
    }
    let limits = Limits {
        client_queue: cli.client_queue,
        max_clients: cli.max_clients,
        handshake_timeout: Duration::from_secs(cli.client_timeout.max(1)),
        write_timeout: Duration::from_secs(cli.client_timeout.max(1)),
    };

    if let (Some(relay), Some(path)) = (&seats, cli.seat_endpoints.clone()) {
        let relay = relay.clone();
        let wait = Duration::from_secs(cli.seat_wait_s);
        std::thread::spawn(move || {
            let result = RunnerEndpoints::wait_for(&path, wait).and_then(|endpoints| {
                println!("thaw-bridge: seat relay -> {}", endpoints.seat_router);
                relay.run(&endpoints)
            });
            if let Err(e) = result {
                eprintln!("thaw-bridge: seat relay: {e}");
                std::process::exit(1);
            }
        });
    }

    let listen_hub = hub.clone();
    let listen_seats = seats.clone();
    std::thread::spawn(move || run_listener_with(listener, listen_hub, limits, listen_seats));

    if cli.stats_every > 0 {
        let stats_hub = hub.clone();
        let every = Duration::from_secs(cli.stats_every);
        std::thread::spawn(move || {
            loop {
                std::thread::sleep(every);
                let h = stats_hub.lock().expect("hub lock poisoned");
                println!(
                    "thaw-bridge: clients={} relayed={} dropped={} ignored={} refused={}",
                    h.client_count(),
                    h.relayed,
                    h.dropped,
                    h.ignored,
                    h.refused
                );
                drop(h);
                if let Some(relay) = &seats {
                    let s = relay.stats();
                    println!(
                        "thaw-bridge: seat to_runner={} from_runner={} dropped={} \
                         refused={} takeovers={}",
                        s.to_runner, s.from_runner, s.dropped, s.refused, s.takeovers
                    );
                }
            }
        });
    }

    if let Err(e) = run_subscriber(&cli.spectate, hub) {
        eprintln!("thaw-bridge: {e}");
        std::process::exit(1);
    }
}

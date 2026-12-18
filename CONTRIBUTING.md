# Contributing to Thaw

Thaw is a continuous-time cooperative multi-agent benchmark: a Bevy ECS
simulator in Rust with a ZMQ agent interface, a Python harness, and a native
and browser viewer. This file covers building, the project layout, the rules
that keep the protocol and the simulation stable, the checks CI runs, and the
release process.

For gameplay work, start with the runnable examples in `episodes/README.md`
and the [gameplay authoring guide](docs/gameplay_authoring.md). Compose world
changes from the existing events in
`docs/reboot/event_condition_composition.md`, and follow section 9 of
`docs/reboot/engine.md` when adding a compiled mechanic.

The current direction and status are in `docs/reboot/STATUS.md`, and the docs
index is `docs/README.md`.

## Build and run

```
cargo build --release
cargo run --bin thaw-sim -- --config episodes/route_phased.toml
cargo run --bin thaw-sim -- --help
cargo build --workspace
cargo test --workspace
```

`rust-toolchain.toml` pins the Rust toolchain for both workspaces and CI
(rustup installs it on first use). You also need CMake for the vendored
libzmq build; no system libzmq development package is needed. The viewer's
native dependencies are listed in `thaw-viewer/README.md`.

`default-members` is thaw-sim and thaw-protocol, so plain `cargo build` and
`cargo run` stay on the sim. Use `--workspace` to include thaw-bridge. The
viewer is a separate workspace: `cd thaw-viewer && cargo run --release`.

Use the repository's virtual environment for every Python command:

```
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
```

The Python runners start the sim through `openreward/sim_manager.py`. It uses
the binary named by `THAW_SIM_BINARY`, else `target/debug/thaw-sim`, else
`target/release/thaw-sim`, else `thaw-sim` on `PATH`, and it warns when the
binary is older than the Rust sources. When both builds exist, set
`THAW_SIM_BINARY` so you know which one ran.

The sim answers a `rules` request from the running episode's config. The prose
comes from `thaw-rules.json`, which is compiled into the binary; rebuild after
editing it.

## Project structure

```
Cargo.toml              -- workspace root (members: thaw-sim, thaw-protocol, thaw-bridge)
thaw-protocol/          -- wire-visible types (lib crate, zero Bevy deps)
  src/
    types.rs            -- Action, Position2D, ResourceType, ItemType, Message, etc.
    wire.rs             -- Observation, ControlRequest, EpisodeInfo, GlobalState, Snapshot/Restore replies
    spectator.rs        -- SpectatorMessage (header, frame, end) and the .thawrec record format
    seat.rs             -- SeatServerMessage and SeatClientMessage, the human seat protocol (JSON)
thaw-sim/               -- Bevy ECS simulation library and CLI
  src/
    main.rs             -- CLI entry, control loop and schedule tests
    engine.rs           -- shared episode setup and add_sim_systems (the FixedUpdate order)
    local.rs            -- in-process LocalGame for native single-player missions
    config/             -- EpisodeConfig, TOML loading
    ecs/                -- components, Bevy resources (incl. the named RNG streams), entity bundles
    systems/            -- ECS systems (input, simulation, communication, output, spectator)
    net/                -- protocol mapping and rules, plus optional ZMQ transport
    scoring/            -- EpisodeScore, derived metrics
    snapshot.rs         -- world snapshot and restore
thaw-bridge/            -- relays the spectator stream and the human seat route to WebSocket clients
thaw-viewer/            -- Bevy viewer, native and wasm (separate cargo workspace, full Bevy)
episodes/               -- TOML episode configs and DP schedules (episodes/README.md)
openreward/             -- Python harness: sim process manager, ZMQ bridge, tool surface
tools/                  -- smoke test, baselines and LLM runner, experiment runner, witness, viewer tools
docs/                   -- rulebook, API reference, design specs and records
rebuttal/               -- experiment run records and spend ledgers (rebuttal/README.md)
```

The sim uses Bevy 0.20 sub-crates directly (bevy_app, bevy_ecs, bevy_time,
bevy_log), with no rendering dependencies. The default `native-net` feature
builds the CLI and the ZMQ transport. The native viewer depends on the
simulation library with `default-features = false` and steps a `LocalGame`
without opening sockets.

Serialization is MessagePack (rmp-serde) on the wire, TOML for configs, and
JSON in debug mode (`--json-mode`, which the Python harness always uses).

## The thaw-protocol boundary rule

Only types that appear in the serialized form of Observation, Action,
ControlRequest/Response, SpectatorMessage, the seat messages
(SeatServerMessage, SeatClientMessage), or EpisodeConfig belong in
thaw-protocol. Sim-internal types (ActionOutcome, ProcessingState, ECS
components) stay in thaw-sim even if they share structure with wire types. If
a sim-internal type overlaps with a wire type, duplicate the wire
representation in thaw-protocol and convert at the serialization boundary.

thaw-protocol has zero Bevy dependencies: no Component, no Bundle, no Bevy
derives.

## Determinism

The sim is deterministic given its config, seed and the tick each action lands
on, and the recorded experiments depend on that staying true.

- Any change to the sim must keep every witness reference in
  `docs/reboot/witness/` passing (`docs/reboot/engine.md` section 1.1 says what
  each pins). This pair is the fast local check:

  ```
  cargo build
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/baseline_bevy018.json \
      --conditions latstress_1x,latshort_1x --sim-binary target/debug/thaw-sim
  .venv/bin/python tools/engine/witness.py --check docs/reboot/witness/bevy019_full.json \
      --conditions latstress_1x,latshort_1x --sim-binary target/debug/thaw-sim
  ```

  Leave out `--conditions` to replay all 16 exhaustive schedules; use the
  release binary for that. CI runs the two-condition form.
- The CLI and the local game share the FixedUpdate order in `add_sim_systems`
  (`thaw-sim/src/engine.rs`). Put a new system where its inputs are ready. The
  tests in `thaw-sim/src/main.rs` check the order against the declared
  dependencies.
- Each random mechanic draws from its own ChaCha8 stream (`SimRngs` in
  `thaw-sim/src/ecs/resources.rs`), keyed from the episode seed and selected by
  a fixed hash of its name. A new random mechanic gets a new stream and must
  not change any other stream's draws. See `docs/reboot/engine.md` and
  `docs/reboot/determinism_audit_2026_09_23.md`.
- A new witness reference that only adds conditions may be recorded with every
  existing reference still passing. Re-recording an existing reference means
  accepting a new build; say why in the pull request.

## Smoke test

`tools/smoke_test.py` is the baseline ZMQ integration test: an info request
returns episode info; connect, register, receive an observation, send an
action and verify the round trip; send Move and verify the position updates.
Every change must keep it passing.

The smoke test does not check fauna or corruption, and some episode configs
switch them on (for example `levm3_1x`, the `foglev` configs and
`play/field_emergency` for fauna, and the `corrm3` and `corrm4` configs for the
corruption program). The determinism witness is the check for world-state
changes.

## Checks before a pull request

Match the CI jobs for what you touched:

```
cargo fmt --check
cargo clippy --workspace -- -D warnings
cargo test --workspace
.venv/bin/python tools/smoke_test.py
.venv/bin/python tools/validation_suite.py        # end-to-end protocol checks, ~25 s
.venv/bin/python -m pytest -q <test file>         # one file per process, as CI does
python3 tools/ci/check_doc_links.py                # relative Markdown links and anchors
(cd thaw-viewer && cargo fmt --check && cargo clippy -- -D warnings && cargo test)
```

Several Python suites have import side effects, so run them one file per
process. The lists CI runs are in the `python-fast` and `python-sim` jobs of
`.github/workflows/ci.yml`, and
`.venv/bin/python tools/ci/run_pytest_files.py <file>...` runs a list the way
CI does (one process per file, as many at a time as there are cores). The
sim-backed suites skip when no sim binary is built, so build one first.

## Test tiers

CI compares the commit under test with a green ancestor and runs only what
the changed files need (`tools/ci/changes.py`):

- Documentation only (Markdown anywhere, `docs/` apart from
  `docs/reboot/witness/`, `docs/rulebook.md` and `docs/api.md`, and run records
  under `rebuttal/runs/`) runs no test tier.
- Every ready pull request, documentation only or not, runs the Markdown link
  check (`tools/ci/check_doc_links.py`), which fails on a relative link or
  anchor that does not resolve in the tracked tree.
- Other code adds the fast Python tier. The Rust check runs for Rust, build or
  episode inputs; the viewer runs for viewer, shared-protocol or build inputs.
- A change to sim, runner or controller code (`thaw-sim/`, `thaw-protocol/`,
  `thaw-bridge/`, `tools/baselines/`, `tools/seat/`, `tools/engine/`,
  `openreward/`, `episodes/`, `tools/experiments/run_level_matrix.py`, the
  Cargo and requirements files, and CI itself) adds the sim tier: the heavy
  sim-backed suites, the validation suite and the determinism witness.
- The smoke test runs at the end of the fast tier job.

A new Python test file goes on one of the lists in `ci.yml`; a file on no list
does not run in CI.

- The fast tier takes files that finish in under 30 s on the debug binary
  (`time .venv/bin/python -m pytest -q <file>`), sim-backed or not.
- A sim-backed file that takes longer goes in the sim tier, listed slowest
  first. Trim it first: run the fewest ticks its assertions need, let one
  recorded episode serve several assertions (a module-scoped fixture), and run
  independent subprocess episodes side by side (`_run_all` in
  `tools/baselines/test_fauna_policy.py`). Aim for under 60 s.
- Files run concurrently, so a sim-backed test starts its sim through
  `openreward/sim_manager.py` (ports the OS assigns) and writes anything
  outside `tmp_path` under a unique name, as the
  `episodes/zz_test_*_<uuid>.toml` configs do.

Full-horizon playthroughs, calibration sweeps and research proof runs are
local, not CI. Mark such modules or cases `local_validation` and run them
explicitly:

```
.venv/bin/python -m pytest -q -m local_validation <test file>
```

## Running sims in parallel

`docs/reboot/running.md` is the runbook for parallel sims and probe runs. The
Python runners give each sim its own free TCP ports, and the spectator stream
takes `{spectate_port}` in `THAW_SIM_EXTRA_ARGS` for the same reason. A sim
started by hand binds loopback TCP on ports the OS assigns and announces them
on stdout (a `THAW_ENDPOINTS {json}` line) and in `--endpoints-file`, which is
how the smoke test finds them. `--tcp` binds the fixed ports
127.0.0.1:9100-9103, and `--ipc` uses fixed `ipc:///tmp/thaw-*` paths; a
second sim on the machine would collide with either.

## Model runs

Test a model-controller path at no cost first: `--llm-provider fake` (or
`--provider fake` on `llm_agent.py`), and `run_level_matrix.py --plan-only` to
print every cell. Paid runs go through `tools/experiments/run_level_matrix.py`
with a batch id, a hard spend cap and a spend ledger; see
`docs/reboot/running.md`.

## Records and evidence

- Preserve what is needed to reproduce or audit a benchmark result, a paid
  run or a dataset: the exact build and configuration, seed, controller and
  action schedule, artifacts and checksums, costs, failed or aborted runs that
  affect a reported denominator, and witness or loader results.
- Before adding a persistent manifest, registry field, source hash, report or
  CI gate, name the claim or workflow it protects and the failure it detects.
  If neither is concrete, use a local check or generated output instead.

## Pull requests and style

- `main` is the integration branch. Cut a branch from the latest `main`, open
  a pull request, and keep CI green; pull requests are squash-merged.
- Write in plain American English, in code, comments, docs and commit
  messages. No emojis or em dashes.
- New scripts are Python, not shell.

## Release process

Three artifacts live in one repository, with prefixed tags:

- `protocol-X.Y.Z` for thaw-protocol, the library crate downstream consumers
  depend on
- `sim-X.Y.Z` for thaw-sim, the binary, tagged when the sim's CLI or ZMQ
  interface changes; the tag triggers `.github/workflows/release-sim.yml`
- `viewer-X.Y.Z` for the desktop game; the tag triggers
  `.github/workflows/release-viewer.yml` (see `docs/release/desktop.md`)

For a protocol change:

1. Edit the thaw-protocol types.
2. `cargo build --workspace && cargo test --workspace`
3. Commit, and bump the crate version.
4. `git tag protocol-X.Y.Z && git push && git push --tags`
5. Downstream consumers bump the tag pin in their `Cargo.toml`.

Build the runner, bridge and viewer from the same revision: strict seat
decoders reject goal variants they do not know.

Downstream consumers reference thaw-protocol as a git dependency pinned to a
tag:

```toml
thaw-protocol = { git = "https://github.com/jeffreykentjr/thaw", tag = "protocol-X.Y.Z" }
```

Cargo finds the crate among the workspace members.

## Deviations from the original spec

- GameMode in TOML uses a separate `mode = "endurance"` string field plus
  optional `[extraction]` and `[scenario]` sub-tables, rather than a
  serde-flattened tagged enum, because the `toml` crate does not support
  `#[serde(flatten)]` with internally tagged enums. The resolved EpisodeConfig
  has a proper `GameMode` enum.
- Bevy 0.18 and later use `MessageWriter<AppExit>` instead of
  `EventWriter<AppExit>` for app exit.
- Deposit `target_type` uses "outpost" and "extraction_depot" instead of the
  spec's "outpost" and "field_station". The extraction depot is a separate
  entity that stockpiles goods for the extraction deadline, distinct from
  field stations, which are player-built processing structures.

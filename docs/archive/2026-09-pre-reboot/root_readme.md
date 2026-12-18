# Thaw

> SUPERSEDED. Archived 2026-09-23. The root README as it stood at the ICLR 2027 freeze, with the OpenReward, Tinker, feasibility-tooling and cloud-VM sections that the reboot rewrite removed. Relative links below point at the old locations. The current README is `README.md` at the repository root.

![Station Nansen on Arrhenius b: the frozen outpost and the advancing thaw front](../../thaw-banner.jpg)

Continuous-time cooperative multi-agent benchmark. A Bevy ECS simulation runs the world; agents connect over ZMQ sockets (MessagePack or JSON) or through [OpenReward](https://openreward.ai) for LLM tool-calling agents.

The setting: a research outpost on a thawing alien planet. A team of agents gathers resources, maintains failing subsystems, and contends with hostile fauna, environmental disasters, and a corruption mechanic that can turn teammates against the group. The benchmark tests coordination under real-time pressure, resource logistics, communication under uncertainty, and social deduction.

## Project status

This repo is the benchmark/core-sim documentation home. It contains the Rust simulation, protocol crate, episode configs, agent-facing docs, and the current paper draft.

**Paper**: the ICLR 2027 submission is on branch `iclr-2027`. Start at
docs/ICLR_2027_HANDOFF.md, which says what state it
is in, what is decided, what is open, what runs from a clone and what needs the
machine the campaign ran on.

Two related efforts now live elsewhere:

- **Public web platform**: the human-play deployment at `byplay.ai` is implemented in the sibling `thaw-2d` repo.
- **Active experiment execution**: the latest campaign definitions, orchestration scripts, and evolving result corpora live in the sibling `thaw` repo.

## Two ways to connect

**ZMQ (direct)**: Build the sim, connect over ZMQ sockets, receive observations every tick, send actions. Full control, zero latency. For custom agent architectures and research that needs tick-level access.

**OpenReward (tool-calling)**: Connect via the OR HTTP API using standard LLM tool-calling. The sim runs on OR's infrastructure. For LLM agents, RL training with Tinker, and researchers who don't want to build Rust. See [openreward/README.md](../../../openreward/README.md) for the OR-specific environment card.

## Quick start (one command)

Build the sim and run the scripted heuristic controller over the whole team for
a short bounded episode (gather -> process -> deposit, then a RESULT_JSON
summary):

```
pip install pyzmq msgpack
scripts/quickstart.sh
```

This is the fastest way to confirm the benchmark runs end to end. The
lower-level multi-client ZMQ interface below remains available for writing your
own agents.

## Custom agents (ZMQ)

Build and start the sim:

```
cargo build --release
cargo run -- --json-mode --realtime
```

In another terminal, run a minimal Python agent (`pip install pyzmq msgpack`):

```python
import json, struct, zmq

AGENT_ID = 0
ctx = zmq.Context()

# Register
ctrl = ctx.socket(zmq.REQ)
ctrl.connect("ipc:///tmp/thaw-ctrl")
ctrl.send(json.dumps({"type": "register", "agent_id": AGENT_ID}).encode())
resp = json.loads(ctrl.recv())
assert resp["status"] == "ok"

# Subscribe to observations
obs = ctx.socket(zmq.SUB)
obs.connect("ipc:///tmp/thaw-obs")
obs.setsockopt(zmq.SUBSCRIBE, struct.pack("<I", AGENT_ID))
obs.setsockopt(zmq.RCVTIMEO, 5000)

# Action socket
act = ctx.socket(zmq.PUSH)
act.connect("ipc:///tmp/thaw-act")

# Ready
ctrl.send(json.dumps({"type": "ready", "agent_id": AGENT_ID}).encode())
assert json.loads(ctrl.recv())["status"] == "ok"

# Main loop: gather whenever possible
while True:
    msg = obs.recv()
    observation = json.loads(msg[12:])

    action = "Noop"
    if observation["available_actions"]["can_gather"]:
        node = observation["available_actions"]["can_gather"][0]
        action = {"Gather": {"resource_node": node["node_id"]}}

    act.send(struct.pack("<I", AGENT_ID) + json.dumps(action).encode())
```

The default config expects 4 agents. The sim blocks until all registered agents send `ready`. For single-agent testing, use a config with `agents.count = 1`.

For production agents, use MessagePack instead of JSON (drop the `--json-mode` flag):

```python
import msgpack
payload = msgpack.packb(action)
observation = msgpack.unpackb(msg[12:], raw=False)
```

## Quick start (OpenReward)

```
pip install openreward
```

```python
import asyncio
from openreward import AsyncOpenReward

async def main():
    client = AsyncOpenReward(api_key="YOUR_API_KEY")
    env = client.environments.get("neoteny-ai/thaw")
    async with env.session(split="train", index=1) as session:
        result = await session.call_tool("observe", {"agent_id": 0})
        print(result.blocks[0].text)

asyncio.run(main())
```

See [openreward/README.md](../../../openreward/README.md) for full docs, baselines, and Tinker RL training config.

## Building and running

```
cargo build --release
cargo run --bin thaw-sim -- --config episodes/route_phased.toml
cargo test --workspace
```

Requirements: Rust stable (1.94+), cmake. ZMQ vendors libzmq from source -- no system package needed.

### CLI flags

| Flag | Effect |
|------|--------|
| `--config <path>` | Episode config file (default: `episodes/route_phased.toml`) |
| `--tcp` | Use TCP transport instead of IPC |
| `--json-mode` | JSON serialization instead of MessagePack |
| `--realtime` | Lock sim to real-time tick rate |
| `--metrics-path <path>` | Binary metrics log file (default: `thaw-metrics.bin`) |
| `--zmq-obs <endpoint>` | Override ZMQ observation PUB endpoint |
| `--zmq-act <endpoint>` | Override ZMQ action PULL endpoint |
| `--zmq-state <endpoint>` | Override ZMQ state PUB endpoint |
| `--zmq-ctrl <endpoint>` | Override ZMQ control REP endpoint |
| `--protocol-version <ver>` | Expected thaw-protocol version (exits on mismatch) |
| `--handshake-timeout <sec>` | Seconds to wait for all agents to register (default: 120) |

Run `cargo test` once after cloning to install git hooks (via cargo-husky). In git worktrees, run `git config core.hooksPath .cargo-husky/hooks` manually.

## Project structure

```
Cargo.toml              -- workspace root
thaw-protocol/          -- wire-visible types (lib crate, zero Bevy deps)
thaw-sim/               -- Bevy ECS benchmark sim (bin crate)
openreward/             -- OpenReward environment wrapper (Python)
episodes/               -- TOML episode configs
tools/                  -- smoke tests and baseline agents
docs/                   -- agent author documentation
paper/                  -- arXiv + NeurIPS paper drafts
```

## Episode configs

Configs across three categories, plus a horizon ladder and `*_demand` siblings.

### ZMQ configs (original maps, designed for tick-level agents)

| Config | Mode | Agents | Focus |
|--------|------|--------|-------|
| `standard` | Endurance | 4 | Balanced defaults, 5 zones, scheduled disasters |
| `baseline` | Endurance | 4 | No disasters, no corruption (controlled testing) |
| `corruption_onset` | Scenario | 4 | High biosphere, tests corruption detection |
| `trust_inference` | Scenario | 4 | Fast corruption, tests behavioral divergence detection |
| `flood_cascade` | Endurance | 4 | Progressive route severance |
| `single_plague` | Endurance | 4 | Resource plague mid-episode |
| `full_gauntlet` | Endurance | 4 | Stress test with many disaster types |
| `late_game_crisis` | Endurance | 4 | High initial thaw, immediate late-game pressure |

### OR config (compact map, designed for tool-calling agents)

| Config | Mode | Agents | Focus |
|--------|------|--------|-------|
| `or_standard` | Endurance | 4 | Compact map (zones 30-45 units from outpost), 800 energy, retuned resource supply, and scheduled disasters. The canonical OpenReward benchmark config. |

### Validation configs (held-out, for generalization testing)

| Config | Mode | Agents | Focus |
|--------|------|--------|-------|
| `validation` | Endurance | 2 | Basic endurance |
| `validation_corruption` | Endurance | 2 | Corruption scenario |
| `validation_drain` | Endurance | 2 | Subsystem drain |
| `validation_energy` | Endurance | 2 | Energy management |
| `validation_extraction` | Extraction | 2 | Extraction mode with deadline |

Note: validation configs use 2 agents, not 4.

## Documentation

- [docs/README.md](../../../docs/README.md) -- docs index and source-of-truth boundaries
- [docs/rulebook.md](../../../docs/rulebook.md) -- game mechanics: actions, energy, inventory, fauna, corruption, communication, subsystems, scoring, disasters
- [docs/api.md](../../../docs/api.md) -- ZMQ protocol: socket topology, wire format, handshake sequence, observation/action/state schemas
- [openreward/README.md](../../../openreward/README.md) -- OpenReward environment card: tool definitions, baselines, reward structure, Tinker RL training
- [thaw-rules.json](../../../thaw-rules.json) -- machine-readable rulebook served via the control socket (`{"type": "rules"}`)

## Related repos

- `../thaw-2d` -- live public platform, browser play, spectator flows, leaderboard, and deployment to `byplay.ai`
- `../thaw` -- active experiment repo with campaign definitions, orchestration tools, and current result files

## Baseline agents

Three reference agents in `tools/baselines/`:

| Agent | Interface | Description |
|-------|-----------|-------------|
| `random_agent.py` | OR (in-process) | Uniformly random valid actions. Performance floor. |
| `heuristic_agent.py` | OR (in-process) | Scripted priority queue: gather, process, deposit. Zero latency, zero intelligence. |
| `llm_agent.py` | OR (in-process) | Qwen 3.5 via local LM Studio. Vanilla tool-calling loop. |

Run: `python tools/baselines/heuristic_agent.py --config or_standard --tick-rate 60`

## Feasibility & optimization tooling

Four Python tools in `tools/` analyze and plan against episode configs, ordered
from coarsest to most detailed. All require only Python 3.11+ (uses stdlib
`tomllib`); no external dependencies.

| Tool | Question it answers | Cost |
|------|--------------------|------|
| `config_feasibility.py` | "Given infinitely fine fractional agents, can the lane-throughput math sustain drain over the horizon?" | ~ms per config |
| `feasibility_functions.py` | "Given multi-agent allocation across lanes (still continuous), is the buffer trajectory survivable?" Also serves as the trip-math library for the DP. | ~seconds per config |
| `dp_schedule_optimizer.py` (the DP) | "What's the best per-round assignment of integer agents to lanes that maximizes `min(buffer)` across the entire horizon?" | ~ms to hours |
| `verify_schedule()` (in dp_schedule_optimizer.py) | "Given a specific schedule (DP output, manual, or external), does it survive the horizon under the DP's modeling assumptions?" | tick-by-tick simulation |

See [docs/feasibility_tools_overview.md](../../../docs/feasibility_tools_overview.md) for
the pipeline diagram, common confusions, and per-tool issues catalog. Known
approximations and gaps are tracked as GitHub issues
[#105–#112](https://github.com/jeffreykentjr/thaw-full/issues/105) (parents + 58
sub-issues).

### Schedule optimizer

`tools/dp_schedule_optimizer.py` is the round-based DP. It is single-threaded and
the action space grows exponentially with agents per round, so large configs
are CPU-expensive. Optimizations available: alpha-beta pruning, round-0 ceiling
early-termination, dynamic per-round assignment ordering, cross-horizon seeding
via `--seed-from`, and progress checkpointing via `--progress-trace`.

Local run:

```
python tools/dp_schedule_optimizer.py episodes/route_phased.toml -v
```

Verify an externally-provided schedule:

```
python tools/dp_schedule_optimizer.py episodes/route_phased.toml --verify-only schedule.json
```

### Demand configs

Each existing config has a `*_demand.toml` sibling with `agents.count` reduced
to `max(1, ceil(peak_demand))` from the analyzer. These let you ask "is the
config still feasible at the analyzer-suggested minimum agent count?" — a useful
cross-check between the analyzer, the DP, and the heuristic baseline. Results
in docs/runs/demand_test_summary.md.

### Test horizon ladder

`test_3000.toml` through `test_30000.toml` are clones of `or_standard` varying
only `max_ticks`. They exist to test the DP's cross-horizon seeding and
horizon-monotonicity property (`dp_min_longer ≤ dp_min_shorter`).

### Running off-laptop on a cloud VM

For heavier configs, provisioning scripts live in the neoteny repo under
`scripts/utils/`. Each has `up` / `ssh` / `status` / `down` subcommands and
syncs `~/thaw/tools` and `~/thaw/episodes` to the VM before returning.

AWS (c7i.2xlarge in us-east-1; requires `aws sso login` first):

```
~/neoteny/scripts/utils/thaw_optimizer_ec2.sh up
~/neoteny/scripts/utils/thaw_optimizer_ec2.sh ssh
tmux new -s opt
cd ~/thaw/tools
python3.11 dp_schedule_optimizer.py ../episodes/route_phased.toml -v 2>&1 | tee run.log
# detach: Ctrl-b d; reattach: tmux attach -t opt
~/neoteny/scripts/utils/thaw_optimizer_ec2.sh down
```

GCP (c4-highcpu-8 in us-central1-a) is available as
`~/neoteny/scripts/utils/thaw_optimizer_vm.sh` with the same subcommands,
provided the active gcloud principal has `Compute Instance Admin` on the
target project.

Billing continues while the VM is up. Run `down` when the job finishes.

## Release process

Two artifacts, separate tags:

- `protocol-X.Y.Z` for thaw-protocol (library crate consumed by downstream agents)
- `sim-X.Y.Z` for thaw-sim (binary + OR wrapper)

Current versions: thaw-protocol 0.2.0, thaw-sim 0.1.0.

Downstream consumers reference thaw-protocol as a git dep:
```toml
thaw-protocol = { git = "ssh://git@github.com/jeffreykentjr/thaw.git", tag = "protocol-0.2.0" }
```

## License

MIT

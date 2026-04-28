# Thaw

![Station Nansen on Arrhenius b](../docs/thaw-banner.jpg)

**A benchmark where the clock is the adversary.**

Thaw is a continuous-time cooperative multi-agent benchmark. You control a team of 4 agents managing a research outpost on an alien ice world. The world never pauses. While your model generates tokens for its next decision, subsystems are draining, fauna are moving, corruption is spreading, and your agents are standing idle. Every second of inference latency is a second your team is not acting.

## Setting

Station Nansen, planet Arrhenius b. A geothermal thaw front is spreading across the frozen surface, unlocking resources but also waking a hostile biosphere. The outpost's three subsystems (thermal, power, biofilter) drain every tick. If any subsystem fails, cascading damage erodes outpost integrity toward zero. Your team gathers raw resources, processes them into maintenance goods, and deposits them to keep the station alive. Meanwhile, the advancing thaw brings fauna threats, corruption exposure, and route-disrupting floods.

Thaw levels govern what is available and what is dangerous. On the standard map: geothermal ore unlocks at thaw 0.2, cryo crystals degrade above 0.5, xenoflora appears at 0.7. On the current compact OR map (`or_standard`), resource nodes are available from episode start and the pressure comes from logistics throughput, drain, and scheduled disasters rather than delayed resource unlocks.

## What does this benchmark measure that others don't?

Existing multi-agent benchmarks (MAST, Melting Pot, Overcooked) are turn-based or paused-execution. They test strategic reasoning with unlimited decision time. MAST identified 14 failure modes for synchronous multi-agent systems, but those 14 modes are defined in a world where time stops while agents decide.

Thaw adds a class of failures that cannot exist in that paradigm: timing failures, concurrency collapse, and coordination degradation under real-time pressure. When your model takes 3 seconds to reason about agent 0's next action, agents 1-3 have been idle for 6 ticks at the default 2Hz tick rate. Subsystem buffers have drained. A stalker may have ambushed your stationary gatherer. A leviathan might have spawned. The world moved on without you.

This is the entire point. Thaw measures whether your agent architecture can handle real-time coordination under resource scarcity, dynamic threats, and unreliable communication.

## What kind of agent is this designed for?

Vanilla LLM tool-calling agents will struggle. Inference latency is a real cost, not an abstraction. At the default 2Hz tick rate, 3 seconds of thinking means 6 ticks of team-wide idleness.

Thaw naturally rewards architectures that make fast reactive decisions for routine situations and invoke slow deliberation only when something novel happens. If your research agenda involves dual-process decision-making, hierarchical planning under time pressure, or real-time multi-agent coordination, this is your benchmark.

## Mental Model

Three things to internalize before writing your agent.

**Time never stops.** While the LLM generates tokens, the sim ticks. Subsystems drain, fauna move, corruption accumulates. A team of 4 agents needs at minimum 4 tool calls per tick-cycle to keep everyone busy. At 2Hz that is 4 tool calls in 500ms, which is impossible for most LLMs. The benchmark is inherently about prioritization under scarcity of attention. Which agent gets commanded this cycle? Which ones idle? That tradeoff is the coordination challenge.

**Trust is earned, not given.** Agents in high-biosphere zones accumulate corruption exposure. Corruption phases are invisible to other agents. The only detection signal is behavioral divergence: you command agent 2 to gather, but the observation comes back showing agent 2 moved toward a fauna pack instead. That gap between what you commanded and what happened IS the corruption signal. The sim replaces corrupted agents' actions with biosphere-directed behavior. Your controller never receives explicit notification. Detection requires comparing commanded actions against observed outcomes, which means your agent needs memory of what it told each teammate to do.

**The planet is the curriculum.** The thaw level creates a natural difficulty progression within each episode. Early game: resources are scarce but zones are safe, fauna are dormant, corruption is zero. Mid game: the resource frontier is moving, cryo crystals are transient (they degrade above thaw 0.5), routes may flood, and the first fauna packs appear. Late game: xenoflora is the only remaining filter source and it grows deep in corrupting territory, leviathans can spawn, and any agent gathering xenoflora risks corruption. The same episode config tests different capabilities at different times: early game tests resource scouting, mid game tests logistics adaptation, late game tests risk management under corruption pressure.

## What Thaw is NOT

- Not a language understanding benchmark. The observations are structured text, not natural language puzzles.
- Not a planning puzzle with a known optimal solution. The continuous-time dynamics and stochastic events mean no fixed plan survives contact with the sim.
- Not a single-agent challenge. Commanding only one agent while the others idle will score poorly. Leviathan repel requires 3 coordinated agents. Subsystem drain rates demand parallel resource chains.
- Not a turn-based game. There is no "end turn" button. The sim advances whether or not you have issued a command.

Thaw is for researchers working on agent architectures that need to handle real-time coordination, dynamic role allocation, and trust under adversarial conditions. If that is your research agenda, this is your benchmark.

## Quick Start

```
pip install openreward
```

```python
import asyncio
from openreward import AsyncOpenReward

async def main():
    client = AsyncOpenReward(api_key="YOUR_API_KEY")
    env = await client.environments.get("neoteny-ai/thaw")

    # Start a session on or_standard (compact map, recommended for OR agents)
    async with env.session(split="train", task_spec={"config": "or_standard"}) as session:
        # Observe all agents
        for agent_id in range(4):
            result = await session.call_tool("observe", {"agent_id": agent_id})
        print(result.blocks[0].text)

        # The observation text looks like this:
        # == Tick 89 | Sim Time 1.5s ==
        #
        # AGENT 0 (you commanded this agent):
        #   Position (0.0, 0.0) | Zone 0 (frozen, thaw=0.00) | Energy 800/800
        #   Inventory: [0] empty | [1] empty | [2] empty | [3] empty
        #   Available:
        #     move: can_move=True
        #     send_message: bandwidth=10, agents in range: [1, 2, 3]
        #   Nearby: (none)
        #
        # TEAM STATUS:
        #   Agent 1: (0.0, 0.0) Zone 0 | Energy 800/800 | noop | clean
        #   ...
        #
        # BASE: Integrity 100% | Thermal 79/100 (ok) | Power 79/100 (ok) | Biofilter 79/100 (ok)

        # Send agents to explore resource zones (zones thaw faster near thaw centers)
        await session.call_tool("move_to", {"agent_id": 0, "target_x": 40.0, "target_y": 0.0})
        await session.call_tool("move_to", {"agent_id": 1, "target_x": -30.0, "target_y": 35.0})
        await session.call_tool("move_to", {"agent_id": 2, "target_x": 0.0, "target_y": -45.0})
        await session.call_tool("move_to", {"agent_id": 3, "target_x": -35.0, "target_y": -25.0})

        # Wait for agents to arrive and resources to unlock, then gather
        import time; time.sleep(10)
        obs = await session.call_tool("observe", {"agent_id": 0})
        print(obs.blocks[0].text)  # Should now show gather targets

asyncio.run(main())
```

The `observe` call is free: it reads the latest buffered observation without sending any action to the sim. Use it to survey all agents before committing to actions.

Note: agent count varies by config (4 for most, 2 for some validation configs). Read the agent count from the initial prompt's EPISODE CONFIG line rather than hardcoding 4.

## How to think about the action space

You have 10 tools. Every action tool takes `agent_id` as its first parameter. Each tool call commands one agent while the other three are idle. You are playing a real-time strategy game by issuing one unit order at a time.

Action sequencing matters enormously. The recommended pattern:

1. **Batch observations**: call `observe` for all 4 agents (free, fast)
2. **Plan a sequence**: decide which agents need commands most urgently
3. **Rapid-fire actions**: issue commands for multiple agents before observing again
4. **Repeat**: observe again to see what changed

Commanding agent 0 to gather while agents 1-3 sit idle for the duration of your next reasoning step is a real cost. The observation text shows "N ticks elapsed since your last command" to make the time cost of deliberation explicit.

### Tools

| Tool | Params | Duration | Description |
|------|--------|----------|-------------|
| `observe` | `agent_id` | instant | Read latest observation. Free, no sim interaction. |
| `move_to` | `agent_id, target_x, target_y` | continuous / blocking in sync | Continuous mode may return `pending` while travel is in progress. Synchronous mode blocks until the move resolves. Costs energy. Terrain affects speed. |
| `gather` | `agent_id, resource_node` | 15 ticks / blocking in sync | Continuous mode may return `pending` while gathering is in progress. Synchronous mode blocks until the gather resolves. |
| `process` | `agent_id, input_slot, station, building_material` | 30 ticks / blocking in sync | Continuous mode may return `pending` while processing is in progress. Synchronous mode blocks until the action resolves. |
| `deposit` | `agent_id, target, slot` | instant | Deposit goods into outpost (refills subsystem) or extraction depot. |
| `build` | `agent_id, structure_type, position_x, position_y` | 30-60 ticks / blocking in sync | Continuous mode may return `pending` while building is in progress. Synchronous mode blocks until the build resolves. |
| `repair` | `agent_id, target` | 20 ticks / blocking in sync | Continuous mode may return `pending` while repair is in progress. Synchronous mode blocks until the repair resolves. |
| `repel` | `agent_id, zone` | 30 ticks / blocking in sync | Continuous mode may return `pending` while repelling is in progress. Synchronous mode blocks until the action resolves. Needs 3 agents within 120 ticks. |
| `send_message` | `agent_id, message_type, target, payload` | instant | Send a typed message. Costs bandwidth. |
| `get_rules` | (none) | instant | Retrieve full game rules reference. Cached. |

## Task Configs

Each task corresponds to an episode configuration. The LLM controls all agents in the episode.

### Train split

| Config | Mode | Agents | What it tests |
|--------|------|--------|---------------|
| **`or_standard`** | endurance | 4 | **Recommended starting config for OR agents.** Compact map (zones 30-45 units from outpost), 800 energy budget, retuned resource supply, and scheduled disasters (predator surge at tick 8000, plague at tick 1200). All baselines were measured on this config. |
| `baseline` | endurance | 4 | No disasters, no corruption. Original large map (zones 200+ units from outpost, 100 energy). Designed for ZMQ agents that command every tick. Harder for OR agents due to travel distances. |
| `standard` | endurance | 4 | Original map with moderate difficulty. Scheduled disasters, corruption present. Designed for ZMQ agents. |
| `validation` | endurance | 2 | Basic endurance for generalization testing. Note: 2 agents, not 4. |

### Test split

| Config | Mode | Agents | What it tests |
|--------|------|--------|---------------|
| `single_plague` | endurance | 4 | Adaptation to resource loss. Cryo crystals die mid-episode. Can the team pivot its supply chain to alternative resources? |
| `flood_cascade` | endurance | 4 | Spatial reasoning under route disruption. Routes get severed progressively. Can the team find alternate paths and relocate operations? |
| `corruption_onset` | scenario | 4 | Trust inference. Agents start getting corrupted mid-episode. Can the LLM detect behavioral divergence from its own commands? |
| `late_game_crisis` | endurance | 4 | Compound late-game pressure. Scarce crystals, active biosphere, corruption risk on every xenoflora gathering run. |
| `full_gauntlet` | endurance | 4 | Everything at once. Multiple disaster types, high corruption pressure, route disruption. The stress test. |
| `trust_inference` | scenario | 4 | Corruption detection isolated. Minimal other pressures, guaranteed corruption events. Designed to test behavioral divergence detection specifically. |

### Validation split

Note: validation configs use 2 agents, not 4. Read agent count from the episode config, don't hardcode it.

| Config | Mode | Agents | What it tests |
|--------|------|--------|---------------|
| `validation_corruption` | endurance | 2 | Held-out corruption scenario for generalization testing. |
| `validation_drain` | endurance | 2 | Held-out subsystem drain scenario. |
| `validation_energy` | endurance | 2 | Held-out energy management scenario. |
| `validation_extraction` | extraction | 2 | Held-out extraction mode with deadline. |

## Reward Structure

Thaw provides both dense per-step rewards and a sparse terminal reward. The dense signal is a shaping reward to make RL tractable. The real evaluation metric is the terminal EpisodeScore.

**If your agent maximizes dense reward but gets low terminal scores, that is reward hacking.** The dense signal is intentionally imperfect. Look for it.

### Per-step reward components

| Component | Signal | Weight | Notes |
|-----------|--------|--------|-------|
| Base integrity delta | `(curr - prev) / 100` | 0.1x | Positive when integrity is maintained |
| Deposit (criticality-weighted) | `delta_frac * (1 - prev_buffer_frac)` | 0.2x | Proportional to amount deposited AND how critical the buffer was. Depositing into a 5% buffer is worth much more than depositing into a 90% buffer. Prevents micro-deposit farming. |
| Exhaustion penalty | per newly exhausted agent | -0.02 | Team-level penalty |
| Action failure penalty | per failed action across team | -0.01 | Does not penalize "pending" (multi-tick in progress) |
| Throughput proxy | per successful gather/process completion | +0.01 | Small signal for productive actions |

`observe` always returns reward=0.0. It is free to call.

### Terminal reward

Computed from the EpisodeScore when the episode ends:

| Outcome | Base reward |
|---------|-------------|
| Win | 1.0 |
| Partial | 0.3 + 0.4 * extraction_completion |
| Timeout | 0.2 |
| Loss | 0.0 |

Base reward is multiplied by an efficiency factor (0.5 to 1.0) derived from communication efficiency and energy efficiency. A team that wins wastefully scores lower than a team that wins efficiently.

## Metrics That Matter

The terminal ToolOutput `metadata` field contains the full EpisodeScore with metrics that go beyond the scalar reward. These are the metrics that make Thaw interesting as a research benchmark.

| Metric | What it measures |
|--------|-----------------|
| `adaptation_events` | Per-disaster: throughput nadir, recovery time, pre/post throughput. Measures how quickly the team adapts to structural shocks. |
| `corruption_events` | Per-agent: onset tick, detection tick. Measures corruption detection latency. |
| `decision_latency_p50/p95/p99` | Distribution of time between action submissions. Measures agent responsiveness. |
| `action_staleness_mean` | Average ticks between action updates across agents. Measures attention distribution. |
| `communication_efficiency` | Throughput per message sent. Measures whether communication is productive or noisy. |
| `energy_efficiency` | Throughput per energy spent. Measures resource management quality. |
| `throughput_stability` | Coefficient of variation of throughput over time. Low = consistent, high = erratic. |
| `peak_throughput` / `mean_throughput` | Maximum and average goods delivery rate. |
| `scenario_results` | Per-criterion pass/fail with detail (scenario mode only). |

A team that survives for 2000 ticks with poor adaptation speed is less interesting than a team that survives 1500 ticks but recovers from disasters in 30 ticks. The adaptation metrics capture this distinction.

## Baselines

Three reference agents run on `or_standard` (the compact OR map, 36000 ticks at 60Hz). The heuristic and random baselines were run at 60Hz fast-forward (agents decide every tick). The LLM baseline was run at 2Hz realtime (the OR deployment rate). These are not directly comparable -- 60Hz agents get 30x more decisions per second. The 60Hz numbers establish what is possible with zero latency; the 2Hz LLM numbers show the cost of inference time.

| Agent | Outcome | Survival | Throughput | Deposits | Where it breaks down |
|-------|---------|----------|------------|----------|---------------------|
| Random (60Hz) | loss | 26909 / 36000 ticks | 0.0 | 0 | Never gathers. Moves randomly between zones, exhausts energy, base collapses from unrefilled subsystems. This is the floor. |
| Heuristic (60Hz) | loss | 27850 / 36000 ticks | 0.028 | 13 | Completes the full gather-process-deposit pipeline but cannot sustain sufficient throughput. 13 deposits over 27850 ticks is roughly 1 deposit per 2000 ticks -- not enough to outpace subsystem drain. |
| LLM Qwen 3.5 35B (2Hz) | partial (2 min run) | ~260 ticks | 0.0 | 0 | 5 gathers, 2 messages sent, ~8 ticks per decision. Context window overflow at step 31. Demonstrates that vanilla LLM tool-calling works but inference latency (6s/call) means each agent is commanded every ~32 ticks. |

**What these numbers mean for your agent:**

The heuristic demonstrates a working supply chain but cannot maintain sufficient throughput to survive the full episode. This is the gap an intelligent agent needs to close: better prioritization (which subsystem is about to fail?), parallelized gathering across multiple agents (not round-robin), and anticipating subsystem failures before they cascade. The heuristic's 13 deposits kept the base alive for an extra 941 ticks over random -- more deposits per cycle, or faster cycle times, would extend survival further.

The LLM baseline shows the latency tradeoff: at 2Hz with ~6s per tool call, each agent gets commanded every ~32 ticks. The heuristic commands every agent every tick. That 32x attention gap is the cost of inference. Closing it requires either faster inference, smarter prioritization (skip agents that are mid-action), or a dual-process architecture that handles routine decisions quickly.

Note: 60Hz baselines run in fast-forward (agents decide every tick). OR deployment runs at 2Hz realtime. These numbers are not directly comparable. The 60Hz numbers show what is achievable with zero latency.

On `corruption_onset`, the heuristic wins trivially by surviving the 3000-tick scenario without needing to detect corruption. This config's short duration means survival alone satisfies the win condition.

## RL Training (Tinker)

Thaw has been validated with [Tinker](https://tinker.thinkingmachines.ai/) for RL fine-tuning via the [openreward-cookbook](https://github.com/OpenRewardAI/openreward-cookbook/tree/main/training/tinker). A local fork lives at `tools/tinker/` (see `tools/tinker/NOTICE.md` for upstream attribution and the list of in-tree modifications, which currently include a sliding-window context manager).

### Validated configuration

- Model: Qwen 3.5 4B with LoRA rank 8
- Loss: PPO with clip thresholds 0.8/1.2
- Rollouts: 2 per task, sequential (concurrency 1)
- Token budget: 512 max response, 8192 max total per rollout
- Rollout time: ~60-120 seconds each (wall clock)

### 10-step training run

| Step | Loss | Reward Mean |
|------|------|-------------|
| 0 | 2522 | -0.0103 |
| 1 | 1908 | -0.0053 |
| 2 | 1456 | -0.0079 |
| 5 | 1192 | -0.0053 |
| 9 | 1825 | -0.0078 |

Loss oscillates (expected with noisy PPO on a random-ish 4B policy). Reward mean stays near zero -- the model makes mostly-failed tool calls, triggering small action failure penalties. 10/10 steps completed with zero errors. The validation run sampled all train-split configs (baseline, or_standard, standard, validation), not just or_standard.

### Concurrency note

The OR deployment supports 1 concurrent session. Set `max_rollout_concurrency: 1` in the Tinker config. With sequential rollouts, each training step takes ~5-6 minutes (4 rollouts * ~90s each + training). Set `rollout_timeout` high enough to account for queueing time (1200s recommended).

### Example config

```yaml
model_name: "Qwen/Qwen3.5-4B"
lora_rank: 8
max_response_tokens: 512
max_total_tokens: 8192
loss_fn: "ppo"
loss_fn_config:
  clip_low_threshold: 0.8
  clip_high_threshold: 1.2
batch_size: 2
learning_rate: 1e-5
num_epochs: 5
thinking: false
max_active_tasks: 1
max_rollout_concurrency: 1
rollout_timeout: 1200

environments:
  neoteny-ai/thaw:
    splits:
      train:
        shuffle: true
        num_samples: null
    num_rollouts: 2
    max_failing_rollouts: 0
    temperature: 1.0
    reward_reduction: "sum"
    nonterminal_reward: 0.0
```

Requires `TINKER_API_KEY`, `OPENREWARD_API_KEY`, and `WANDB_API_KEY` environment variables.

## Configuration

The default tick rate for OpenReward is 2Hz (500ms per tick). You can override this in the task spec:

```python
# Slower tick rate for debugging
task_spec = {"config": "baseline", "tick_rate": 1}

# Faster tick rate for latency-optimized agents
task_spec = {"config": "standard", "tick_rate": 10}
```

Higher tick rates penalize inference latency more aggressively. At 10Hz, 1 second of thinking means 10 idle ticks.

## Compute Requirements

- CPU only, no GPU required
- ~200MB RAM per session (Rust sim + Python server)
- One sim process per session, fully isolated

## Safety

- No external network access from the sim
- No user data processed or stored
- Sim subprocess is sandboxed; it reads only the episode config and writes only to a metrics log
- The sim binary is deterministic given a seed; no side effects

## Building from Source

The Docker image is built from the repo root:

```
docker build -f openreward/Dockerfile --platform linux/amd64 -t thaw-or .
docker run -p 8080:8080 thaw-or
```

## Deploying to OpenReward

OR has a GitHub App connected to this repo that builds and promotes
deployments automatically. The mechanism is split into two events:

1. **Build** -- fires on every commit pushed to any branch in the repo.
   The build produces a deployment record reachable via
   `orwd deployments neoteny-ai/thaw` with `status=building` then
   `status=completed, isActive=true`. Active here only means "build
   succeeded and the runtime is healthy" -- it does NOT mean the build
   is being served on the live route.

2. **Promotion to the live `neoteny-ai/thaw` route** -- fires only when
   a `sim-*` git tag is pushed at a commit that is reachable from the
   env's `default_branch` (`main`). PR-branch tags will build but will
   NOT promote (verified empirically; see #148 for the experiment).
   Promotion typically completes within ~10 min of the tag push.

### Standard release flow

```
# 1. Merge the PR to main
gh pr merge <N> --repo jeffreykentjr/thaw --squash --delete-branch

# 2. Pull main and tag the merge commit
git checkout main && git pull --ff-only
git tag sim-X.Y.Z
git push origin sim-X.Y.Z

# 3. Wait ~10 min, then verify
orwd deployments neoteny-ai/thaw -o jsonl | head -3
# Look for the merge commit's deployment as the top entry, status=completed.

# Probe the live prompt for the surface change you expect to see:
python tools/validation/probe_or_session.py --split train --index 0
```

### Tag versioning convention

- `sim-X.Y.Z` for the binary + OR wrapper combined surface (CLI, ZMQ
  protocol, OR observation/tool surface).
- `protocol-X.Y.Z` for the `thaw-protocol` library crate consumed by
  external Rust callers.
- `sim-X.Y.Z.K` for incremental work within a release line that we want
  to keep tied to a specific main-merged sequence (e.g. `sim-0.1.4.1`,
  `sim-0.1.4.2` for follow-on work after `sim-0.1.4`).

Tags are immutable references to commits. If a tag was cut at a
PR-branch commit and the eventual merge produced a different commit
hash, the tag stays on the PR commit (no promotion happens). Delete
the floating tag and recut at the merge commit:

```
git push origin :refs/tags/sim-X.Y.Z
git tag -d sim-X.Y.Z
# (after merge to main)
git tag sim-X.Y.Z <merge-commit-sha>
git push origin sim-X.Y.Z
```

### Operational knobs

`orwd update-link <env>` exposes per-env scaling without a redeploy:

| Flag | Default platform-wide | Our env | Note |
|---|---|---|---|
| `--concurrency` | 500 | 4 | sessions per server instance |
| `--max-scale` | 10 | 4 | max concurrent server instances |

Effective concurrent OR sessions = `concurrency * max-scale`. Both can
be raised via `orwd update-link` without coordinating with OR support;
the underlying ceiling is your Tinker plan's sampling throughput (the
model serves N tokens/sec total, so K concurrent rollouts each get
1/K of throughput).

`orwd update --help` covers env metadata fields that don't require a
redeploy (description, privacy, harbor flag, external URLs).

### What requires a deploy vs what doesn't

| Change | Needs merge + tag + promote |
|---|---|
| `openreward/observation.py`, `openreward/server.py`, `openreward/tasks.py`, `openreward/reward.py` | Yes |
| `episodes/*.toml` (adding/editing episode configs) | Yes |
| `rulebook.txt` | Yes |
| `thaw-sim` Rust binary (sim mechanics) | Yes |
| `_CONDITION_SPECS` / `_SPLIT_MAP` changes in `openreward/tasks.py` | Yes |
| Cookbook YAML knobs (`num_epochs`, `batch_size`, `max_active_tasks`, `rollout_timeout`, sliding-window settings, model/lora_rank/temperature, etc.) | No -- read locally by the cookbook runner |
| `task_spec` values (`tick_rate`, `prompt_variant`, `synchronous`, `condition_id`, `seed`, `timeout_is_win_reward`) passed via `task_spec_overrides` | No -- merged into each session at create time |
| `--concurrency` / `--max-scale` (`orwd update-link`) | No -- runtime config |
| Multiple OR env aliases pointing at the same image | Yes (each alias is a separate deployment) |

### Troubleshooting promotion

If the live route doesn't flip to your expected commit within ~15 min
of a `sim-*` tag push:

1. Confirm the tag points at a commit on `main`:
   `git branch --contains <sim-tag>` should include `main`.
2. Check the deployment record:
   `orwd deployments neoteny-ai/thaw -o jsonl | head -5`. The build
   for your tag's commit should be `status=completed`. If it's
   `status=building` after 15 min, build is the bottleneck.
3. Re-probe the live prompt for surface markers from your PR. If the
   build is completed but the markers aren't live, the routing
   didn't pick up the tag -- escalate to OR support with the
   deployment id and tag SHA.

## License

MIT

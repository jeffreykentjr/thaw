## Research Motivation

### The synchronous assumption in multi-agent benchmarks

Every major multi-agent benchmark assumes agents have unlimited decision time. MAST, Melting Pot, Overcooked, Hanabi -- all are turn-based or paused-execution. The sim waits for every agent to submit an action before advancing. This means the 14 failure modes MAST identified (coordination failures, communication breakdowns, role confusion, etc.) are all defined in a world where time pressure doesn't exist. An agent can spend 30 seconds reasoning about whether to pass the onion in Overcooked and the kitchen doesn't burn down while it thinks.

This is not how deployed multi-agent systems work. In robotics, logistics, emergency response, and any real-world coordination problem, the environment doesn't pause. Decisions have to be made under time pressure, with incomplete information, while the world changes underneath you. The gap between "can coordinate given infinite time" and "can coordinate at the speed the world demands" is enormous, and no existing benchmark measures it.

### What Thaw adds: timing as a first-class variable

Thaw's sim ticks continuously. At 2Hz, every 500ms a tick passes. Subsystems drain. Fauna move. Corruption accumulates. If an LLM takes 6 seconds to decide what agent 0 should do, 12 ticks have passed and agents 1-3 have been idle the entire time. The outpost is 12 ticks closer to subsystem failure. A stalker may have locked onto a stationary gatherer. The thaw front has advanced.

This creates a class of failures that literally cannot exist in synchronous benchmarks:

**Attention scarcity collapse.** With 4 agents and ~6 seconds per tool call, each agent gets commanded roughly every 24 seconds. At 2Hz that's 48 ticks of idle time per agent per cycle. The team's effective action rate is 1/12th of what a zero-latency heuristic achieves. The benchmark forces the controller to make triage decisions: which agent gets my attention this cycle? Which ones can coast on their current action? This is fundamentally a scheduling problem layered on top of a coordination problem, and it doesn't arise when the sim waits for you.

**Coordination degradation under latency.** Cooperative actions like leviathan repel require 3 agents to act within a 120-tick window. At 6 seconds per call, coordinating 3 agents takes at minimum 18 seconds (36 ticks). If the first agent's repel action started at tick 100, the third agent's action must land by tick 220. This is achievable but tight. At higher latency or with more agents to coordinate, the window shrinks relative to decision time. The benchmark naturally scales difficulty with inference latency.

**Stale-observation cascades.** By the time the controller receives an observation, reasons about it, and issues a command, the world has moved. The observation showed a resource node with 30 units; by the time the gather command executes, another agent (or fauna) may have depleted it. The observation showed a route as traversable; a flood may have blocked it. This observation-action gap is proportional to inference latency and creates a feedback loop: slow agents make worse decisions because their observations are stale, leading to more action failures, leading to more wasted cycles.

### The dual-process hypothesis

Thaw is designed to reward what cognitive science calls dual-process architectures: fast, automatic responses for routine situations (System 1) and slow, deliberative reasoning for novel situations (System 2).

In Thaw terms: a System 1 process handles the steady-state resource pipeline (gather the nearest ore, process at outpost, deposit into the most critical buffer) with near-zero latency. A System 2 process activates when something changes: a disaster fires, corruption is detected, a leviathan spawns, a route floods. The S2 process takes time to reason but makes better decisions for novel situations.

A pure S1 agent (the heuristic baseline) is fast but can't adapt -- it follows the same priority queue regardless of context and can't detect corruption or anticipate cascading failures. A pure S2 agent (vanilla LLM tool-calling) is smart but slow -- it reasons well but commands each agent every ~32 ticks, wasting most of the episode on idle time.

The benchmark's structure naturally reveals where each architecture breaks:
- **Early game** (resource scouting) is mostly S1: move to zones, gather when available, no threats yet.
- **Mid game** (logistics under pressure) requires S1 for throughput with S2 for adaptation when disasters hit.
- **Late game** (corruption, scarcity, hostile biosphere) is S2-dominant: behavioral monitoring, risk assessment, dynamic role reallocation.

The thaw progression creates this curriculum within a single episode, so a researcher doesn't need to design separate tasks for each capability -- the planet does it for them.

### Corruption as social deduction under compute constraints

Most multi-agent trust benchmarks (Werewolf, Avalon, etc.) are communication games where deception is linguistic. Thaw's corruption mechanic is behavioral, not linguistic. A corrupted agent's messages may be false, but the primary detection signal is that the agent's actions diverge from commands: you tell agent 2 to gather ore, the observation shows agent 2 walked toward a fauna pack instead.

This requires the controller to maintain a model of "what I told each agent to do" and compare it against "what each agent actually did." With 4 agents and ~6 seconds between observations, the controller needs working memory spanning dozens of turns. The corruption onset is gradual (clean -> blending -> assimilated) with probabilistic action deflection, so detection is a statistical inference problem, not a binary signal.

This is hard even for capable LLMs because: (1) the context window fills with observation history, (2) the detection signal is weak early (low blending ratio means most actions still execute correctly), and (3) the controller has to maintain per-agent command history while simultaneously managing the resource pipeline. The cognitive load is the point.

### Why continuous time matters for RL training

In synchronous environments, RL training samples complete episodes and computes gradients over action sequences. The action space is well-defined: at each turn, the agent picks from available actions.

In Thaw, the "action" at the RL level is a tool call, but the reward depends on when that tool call lands relative to the sim's tick clock. The same action (gather node 42) has different reward depending on whether it arrives at tick 100 (subsystems healthy, no urgency) or tick 8000 (thermal buffer at 5%, every tick matters). The policy must learn not just what to do but when to do it and to whom -- which agent to command in this cycle vs. deferring to the next cycle.

This makes Thaw's reward landscape fundamentally different from turn-based environments. The dense reward signal (criticality-weighted deposits, integrity deltas) provides gradient information about timing decisions. An agent that deposits when the buffer is at 5% gets 20x more reward than one that deposits when the buffer is at 90%. An agent that commands the right agent at the right time (the one near a critical resource) gets more reward than one that round-robins. The reward function encodes temporal priority without requiring an explicit curriculum.

### What the baselines show

The baseline hierarchy validates the benchmark's design intent:

- **Random agent** (floor): zero throughput, dies at tick 26909. Proves that passive survival is impossible -- the drain rates force active maintenance.
- **Heuristic agent** (fast/dumb): 0.028 throughput, 13 deposits, dies at tick 27850. Proves that a working supply chain exists but brute-force round-robin can't sustain it. The 941-tick survival gap over random is the value of deliberate strategy.
- **LLM agent** (slow/smart): 5 gathers in ~260 ticks, context overflow at step 31. Proves that vanilla LLM tool-calling works mechanically but inference latency dominates. The 32x attention gap between heuristic (commands every tick) and LLM (commands every ~32 ticks) is the cost the benchmark is designed to measure.
- **Tinker RL** (validated): 10-step PPO training completed with gradients flowing. Loss decreased from 2522 to 1456 over first 3 steps. Proves the reward signal supports RL training through the OR interface.

The research question the baselines leave open: what architecture closes the gap between the heuristic's throughput (fast, dumb) and the LLM's decision quality (smart, slow)? That's the benchmark's target.

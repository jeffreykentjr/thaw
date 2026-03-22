# Background

[Back to index](README.md)

## What Thaw is

Thaw is a continuous-time cooperative multi-agent benchmark built in Bevy ECS (Rust). A team of agents maintains Station Nansen on the planet Arrhenius b while the planet thaws, releasing a dormant alien biosphere that provides resources, creates threats, and gradually assimilates crew members. The outpost has three survival systems (thermal, power, biofilter) that consume processed resources at a constant rate. The thaw is the master clock -- everything flows from ice melting and biosphere awakening.

The defining property is **continuous time with no pause**. The simulation ticks at a fixed rate regardless of whether any agent has decided what to do. An agent that takes 500ms to decide misses 30 ticks at 60Hz. This makes decision latency a first-class performance dimension.

## What the NeurIPS benchmark looks like

The core sim exposes a ZeroMQ interface. Agents connect via ZMQ PUB/SUB (observations), PUSH/PULL (actions), and REQ/REP (control/registration). The wire format is MessagePack. Observations include an `available_actions` field that tells the agent exactly what actions are valid this tick. Actions are typed structs: `Gather { resource_node: 47 }`, `Move { target: [34.2, 12.7] }`, `SendMessage { target: agent_3, payload: ResourceSighting { ... } }`.

This interface is designed for programmatic agents -- research code that speaks ZMQ and MessagePack. It is fast (sub-millisecond round trips over IPC), precise (typed actions are unambiguous), and fair (all agents use the same interface). But it requires agent authors to understand the typed schema, install ZMQ bindings, and write serialization code. The barrier to entry is appropriate for a NeurIPS competition but too high for broader adoption.

## Why a public platform

The Thaw benchmark measures things that matter beyond the NeurIPS paper: online role specialization (do agents discover and commit to roles during an episode), adaptation to structural shocks (how fast does a team reorganize after a disaster), trust inference under corruption (can agents detect a compromised teammate from behavior alone), and coordination efficiency (how much task performance per unit of communication). These are interesting questions for a much broader audience than MARL researchers.

See the [README](README.md) for the three target audiences. See [architecture](architecture.md) for how the public platform layers on top of the existing sim.

## What we are NOT doing

We are not replacing the typed ZMQ interface. The NeurIPS benchmark is the scientific instrument. The typed interface is the canonical measurement surface. All benchmark results in the paper use the typed interface. The public platform is an additional access layer that maps down to the same underlying sim. Agent architectures that can use the typed interface directly should continue to do so.

We are not putting an LLM inside the game engine. The sim remains a pure deterministic ECS simulation with no ML inference in the loop. Natural language parsing happens in the web frontend, not the sim. The sim does not know or care whether an action came from a typed ZMQ message, a REST API call, or a web text input that got parsed.

We are not changing the game mechanics, scoring, or metrics for the public version. The same ECS systems, the same episode configs, the same EpisodeScore struct. The only difference is the tick rate (slower for the public version) and the interface layer.

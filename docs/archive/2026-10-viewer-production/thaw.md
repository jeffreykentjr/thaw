# Thaw gameplay and client work

This is the Thaw-owned track of the [human and hosted play roadmap](play_roadmap.md).
Everything here must be runnable locally. Byplay 2.0 supplies identities,
controller assignments, and launch settings, but game behavior lives in Thaw.

## Starting point

| Capability | Current state | Required extension |
| --- | --- | --- |
| Realtime simulator | Available | A continuous human and bot session around it |
| Single-scientist browser seat | Available through the research runner | Continuous transport and several independent players |
| Restricted observations and memory | Available | Explicit commander union and consistent freshness |
| Direct commands and short queue | Available | Persistent orders, assignment, progress, and interruption |
| Python macros and standing actions | Available to adapters | Shared session execution and human controls |
| Native and browser viewer | Available | Novice onboarding, commander HUD, and delivery checks |
| Configurable worlds and goals | Available | Curated, human-tested difficulty and tutorial episodes |

The current human launcher accepts one human scientist and research clocks;
see the [implementation record](../../reboot/human_seat_design.md). Existing sim
realtime support does not make that runner a public continuous game session.

## Continuous session runtime

Build the shared session runtime in Thaw, initially reusing the Python
multi-seat adapter, observation projection, and macro machinery. Keep it
callable from a local launcher and from a supervised hosted worker. Do not
rewrite the Python gameplay projection in the server merely to make the server
all Rust. The simulator and viewer remain Rust.

Use one monotonic scheduler per game. It advances the simulation independently
of human input, scripted decisions, network connections, and LLM responses.
Drain ready commands at tick boundaries, preserving the order in which the
session accepted them. Record acceptance and landing ticks and return the
landed result. A reconnect or duplicate request must not execute an action
twice. An unavailable client cannot stop the other players' game.

The manual-step simulator interface is a useful way to retain the existing
projection and exact-tick replay. Wall pacing must be separate from simulation
time: changing the simulated `tick_rate` also changes time-dependent mechanics.
Keep the preset's simulation semantics fixed and specify its wall ticks per
second separately. Compare a session's recorded action schedule against the
same offline episode before treating the new runtime as ready.

There is no player pause, speed adjustment, or waiting for every player to
submit. A worker that falls behind reports scheduler lag; it does not silently
change the game's difficulty. Bound catch-up work and end an unhealthy session
with a clear service-error result if it cannot recover. On disconnect, accepted
orders keep running until Byplay applies its documented controller replacement
policy. Replays and research clock arms retain their existing controls.

## Commander and control roles

Commander is the default local role. The player can select scientists, inspect
their work and inventory, assign orders, and see several active jobs without
holding one key per atomic action. Single-scientist play uses the same command
and order interface with a smaller control grant.

Separate control ownership from knowledge. Thaw accepts explicit controller
grants for scientist subsets and validates every command against the active
grant. Byplay binds a guest, account, or bot identity to that controller. A
handoff changes the grant at a tick boundary and reports the new ownership;
commands from an expired owner are rejected. There is one active owner per
scientist, regardless of how many browser tabs a player opens.

Commander projection combines team members' allowed observations and memory.
Keep observed-now facts, remembered facts, and uncertainty distinguishable.
Information unseen by the entire team, hidden future events, privileged
research headers, and secret corruption state never enter the projection.
Combining team knowledge is a deliberate commander capability; it does not
remove radio costs or delivery rules from single-scientist messages. Tutorial
hints must follow the same boundary.

Show controllable scientists, teammate roles, active jobs, station health,
mission progress, threats, and meaningful alerts. Preserve selection across
updates, support scientist hotkeys and camera follow, and make off-screen jobs
easy to find. A rejected command needs a visible reason and a usable next
choice rather than an opaque tool error.

Controller labels must not expose secret roles or research policy names.
Curated public presets must avoid controller-kind assignments that identify a
hidden corruption victim. This is a content and disclosure constraint as well
as an observation-filtering constraint.

## Standing orders and macros

The [Python API](../../../openreward/PYTHON_API.md) and
[macro implementation](../../../openreward/macro_actions.py) already provide
supply trips, relay building, subsystem maintenance, and repeated resource
actions. Reuse their legal-action behavior in a shared Thaw session order
engine. The existing [supply-trip record](../../reboot/platform_i2_supply_trip.md)
explains the visibility and atomic-action constraints.

The first player order set is move, gather and return, process and deliver,
maintain a selected station subsystem, and build at a visible legal site.
Expose one-shot jobs and standing jobs explicitly. The order engine expands
them into the same offered actions available to other players; it cannot choose
an unseen resource node or manufacture a privileged action.

Every job has a target, executing scientist, current stage, and clear status:
queued, running, blocked, completed, canceled, or failed. Show why it is blocked
and what it is waiting for. Revalidate eligibility and resources before each
atomic dispatch. Bound retries and do not spin indefinitely on a rejected
command. A direct replacement command cancels the previous plan; an explicit
queue gesture appends work. Cancel prevents future dispatch but follows the
simulator's existing interruption rules for an action already underway.

Standing jobs persist in the session when the browser disconnects. A controller
handoff cancels the previous owner's queued and standing jobs unless the new
owner explicitly adopts them. The job state belongs to Thaw; durable account
history belongs to Byplay. Record atomic landing ticks so a completed game can
be replayed without rerunning nondeterministic decisions or LLM calls.

## Full human feature set

| Player need | Minimum demo | Fuller public release |
| --- | --- | --- |
| Understand the objective | Mission briefing, win/loss conditions, visible progress | Scenario-specific help and alternate objective explanation |
| Learn controls | Guided playable introduction, camera and scientist selection, action examples | Replay introduction, contextual hints, control reference |
| Delegate work | Visible jobs, replacement, queue, cancel, and blocked reason | Several standing jobs and clearer prioritization |
| Read the world | Fog distinction, site affordances, work progress, station reserve trends | Better threat, weather, research, and team-message explanations |
| Recover from mistakes | Legal-action feedback and a fresh tutorial restart | Better debrief advice and practice scenarios |
| Communicate | Existing structured and short text game messages | Accessible composer, delivery feedback, role identification |
| Use different hardware | Desktop keyboard/mouse, WebGL2 fallback, supported-browser notice | Tested laptop performance and responsive panels |
| Access the game | Keyboard-operable controls, legible text, contrast, non-color-only state cues | Remapping, reduced motion, adjustable text, broader accessibility review |
| Finish and return | Clear end state, contributions, retry or return to lobby | Account-linked history and progress supplied by Byplay |

Desktop browser is the first supported target. Mobile play, voice, and a native
account client are later work. The introduction must remain playable under its
fixed continuous clock; it does not introduce a tutorial-only pause mechanic.

## Tutorial, rules, and difficulty

Author a short sequence of tutorial objectives: select and move, gather,
process, deliver to a station subsystem, assign a second scientist, set and
cancel a standing order, and respond to a visible threat. Use ordinary episode
goals, offers, and state transitions. A scripted player must be able to
complete it through the same interface, which also provides a practical
agent-facing tutorial. Restart creates a new tutorial instance.

Ship a concise quick-start guide, control reference, rules glossary, order
reference, and troubleshooting guide alongside the viewer. Explain what a
scientist can observe, what commander combines, and why an action may be
unavailable. Keep research setup and simulator installation in their existing
documentation, with links for readers who want them. Structured help and order
descriptions must also be available to player clients; do not require scraping
screen coordinates to discover basic actions.

Curate Easy, Medium, and Hard as complete presets. Each selects a fixed wall
pace, world pressure, fauna and disaster settings, and mission length. Use
supported [episode configuration](../../../episodes/README.md) first; new behavior
requires the normal simulator extension and determinism checks. Validate each
preset with a legal-action win from its initial state and then human playtests.
Balance values are chosen from those playtests, not copied from research arms.
Training is a separate, gentle introduction. Measure actual completion time
before claiming a 15- to 25-minute standard game.

## Interfaces and acceptance

Extend the versioned player transport with continuous clock status, controller
grants, multi-scientist views, job submission/cancellation/status, atomic action
results, and terminal summaries. Wire-visible gameplay types belong in
`thaw-protocol`, with zero Bevy dependencies. Account, room database, and AWS
types do not. Use the same capabilities for the viewer and API players.

Acceptance scenarios cover an idle human beside an active bot, simultaneous
players, slow inference, duplicate commands, tab takeover, disconnect during a
job, a role handoff, blocked resources, early loss, and normal victory. Include
an unseen-state negative control for commander projection and each hosted
scripted policy. Preserve existing research-clock behavior and all required
determinism witnesses for simulator changes.

Before calling the demo human-ready, observe five fresh players. At least four
should finish the introduction without coaching, understand the mission, and
start useful work in a standard game. Record confusion, completion time, and
dropout points once. This is a product release check, not a research study or
proof that the full game is balanced.

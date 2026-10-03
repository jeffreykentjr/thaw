# Thaw platform roadmap

Status: implementation order amended 2026-09-29; disclosure rule for the
arXiv platform paper amended 2026-09-28 (see the last section). This document records the
platform program, not approval for paid campaigns. Read it with
`MANIFESTO.md`, which defines the per-mechanic discipline, and
`pixel_dataset_roadmap.md`, which owns the next milestone.

## Program boundary and order

Thaw is currently a Bevy 0.19 cooperative survival simulator with named
random streams, snapshot and restore, witness replays, concurrent scientist
controllers, a native and browser viewer, limited sight and messaging,
certified mechanics, and a human seat. See `STATUS.md` for what has actually
landed and what is still in flight. The proposed platform would generalize
that specific benchmark into a pluggable research environment while keeping
the existing survival world as its flagship. Nothing in this document changes
the P1 to P5 evidence or its conditions retroactively.

Update 2026-09-28: the foundation items now exist as first slices, not only
as proposals. The plugin contract (one mechanic migrated), certification
cards, content registry, scenario manifests, condition modifiers, map, graph
and task generators, the Python binding and standard adapters, headless
batches and run manifests have landed; `STATUS.md` records each one and its
limits. The tiers and gates below still define when an item is complete.

The owner amended the order on 2026-09-27. The following lanes overlap where
their dependencies allow:

1. Start the plugin contract and certification library. Migrate one existing
   mechanic end to end before moving every mechanic. Preserve original
   witnesses and result manifests during the migration. This foundation gets
   first integration priority when independent lanes compete for review or CI.
2. Start P6 replay engineering at the same time, as specified in
   `pixel_dataset_roadmap.md`: offline per-seat
   pixels, aligned LeRobot export, and null-first counterfactual pairs from
   reproducible recordings. P6 is a **vertical slice** of V1, I1, R2, R4,
   and R5 below. It does not wait for a general plugin kernel and does not
   implement a pixel-observation model arm without separate owner approval.
3. Advance independent clock-mode and cost-provenance work alongside those
   lanes. Finish the novice Training playtest and presentation review before
   claiming the current playable milestone complete; neither blocks the
   engineering start.
4. Make the world visibly extensible and easier to explore. Prioritize
   creator-facing mechanics, distinct playable examples, and a user-facing
   feature guide alongside the flagship onramp. A setting-only variant does
   not count as a new game mechanic, and a small script hook must be labeled
   as a first slice rather than a general mod engine.
5. Ship a fast flagship onramp and standard interfaces with cost and
   throughput measurements. Then add generated, held-out scenario families.
6. Expand world systems, social mechanics, human research tooling, and
   speculative interfaces only after their dependencies and certification
   gates hold. The older Tier C mechanics, Commander Mode, hosting, and other
   manifesto backlog are candidates within these later waves, subject to
   their listed dependencies and certification gates.

Core, High, and Exploratory below are strategic priority tiers, not permission
to start an item ahead of its dependencies. Each wave has a small, cheap mode;
new visual or world complexity must not make the headless benchmark expensive
by default. No new model run is authorized by this roadmap. A campaign needs
its own predeclared cells, cap, ledger, and owner authorization under
`MANIFESTO.md` section 9 and `CONTRIBUTING.md`.

### Milestone map

| Wave | Deliverable and gate | Leading IDs |
|---|---|---|
| Current | P4 evidence, QA repair, broader arXiv paper, commercial viewer art, mixed-seat play reach clean milestones | existing P4/P5 work |
| Creator-visible breadth | Scripted world rules, clearly distinct playable scenarios, and a guide that says what users can build today | K6 first slice, E1/E4-E6, G2 |
| P6 | Existing recordings reproduce or fail with reasons; seat-safe frames and aligned official LeRobot data; identical null pairs | V1/I1/R2/R4/R5 slices |
| Platform foundation | One certified mechanic runs through declared plugin, event, content, scenario, and condition contracts; old witnesses still pass | K2, K1, R1, K3, K4, K5 |
| Flagship adoption | Certified cheap-to-hard ladder, maintained reference controllers, Python and standard evaluation adapters, measured throughput and cost | B1, B2, I3, I5, I6, I9, R7 |
| Generated research | Held-out maps and rule graphs with solvability and calibrated verifier pass rates | E2, G1, G2, G3, R3, R8 |
| Breadth | Certified supply chains, ecology, events, denizens, communication, corruption, and richer action/team architectures | E1, E4-E6, I2, I4, S1-S5 |
| Humans and distribution | Reliable public/study play, protected human data, reproducible segmented results, contributor path | H1-H4, R6, A1, A2 |
| Research options | Sandboxed mods, hot reload, JAX parity, computer use, rendering variation and embodiment | K6, K7, I7, I8, V2, V3 |

The P6 and foundation rows are concurrent engineering lanes, not sequential
release gates. P6 renderer integration waits for a stable art base; replay and
schema work do not.

## Users and design constraints

Academic users include open-ended environment design, multi-agent RL,
language and vision agent evaluation, human-AI teaming, world models,
AI control, social science, and cognitive science. Industrial users include
verifiable RL training, trajectory data, operations and logistics evaluation,
and harness comparisons. Their common need is an inspectable task with
known information boundaries and a result that can be reproduced.

Every extension must satisfy these rules:

1. **Determinism:** all randomness comes from declared named streams; state,
   configuration, controller schedule, and intervention are sufficient to
   replay. Snapshot and restore cover plugin-owned state.
2. **Certification before benchmark admission:** a new mechanic or generated
   scenario has a solvability argument, scripted oracle and blind controls,
   negative or null twins where applicable, legibility evidence, and a
   predeclared minimum-effect gate. A failed gate remains visible.
3. **Separate axes:** model, team architecture, action affordance, observation
   interface, per-seat information, clock, cost, scenario hash, and replay
   provenance are carried with every result. No single leaderboard rank mixes
   them.
4. **Layered cost:** a small fast configuration and a full configuration share
   semantics and interfaces. Track build time, sim steps per second, memory,
   viewer delivery, and experiment dollars as performance budgets.
5. **One state, many projections:** text, structured, pixel, and ground-truth
   views are tick-aligned, with seat views checked for leakage. Ground truth
   never becomes a seat observation accidentally.
6. **Generated and held out:** generator families expose train and held-out
   distributions and their versioned parameters. Do not call a fixed map or
   hand-authored recipe graph contamination resistant.
7. **Shared extension surface:** core mechanics eventually use the same
   declared contract as third-party mechanics, with an agent-readable schema,
   validator, and upgrade path.

The phrase **open-core** describes a possible distribution strategy, not a
license decision. Before publishing a platform API, the owner must decide the
license, the boundary (if any) between open and hosted components, contributor
terms, data and asset rights, and who governs benchmark versions and held-out
sets. Keep the core reproducible and usable locally while that decision is
open. Do not assume an exclusive hosted service, private verifier, or a
particular license in code or paper claims.

## Comparison and interoperability targets

These are design references, not claims that Thaw already has their scale or
their interfaces. Recheck versions and APIs when implementing an adapter.

| Reference | Verified lesson and Thaw decision |
|---|---|
| [Factorio Learning Environment](https://github.com/JackHopkins/factorio-learning-environment) | A game-grounded automation and LLM-agent environment with an MCP extra and evaluation tooling. Study its task packaging and code-action interface; Thaw's planned distinction is controlled clocks, generated rules, ecology, matched human seats, and mechanic certification. This is a design hypothesis, not a measured superiority claim. |
| [Craftax](https://arxiv.org/abs/2402.16801) and [Craftax-MA](https://arxiv.org/abs/2511.04904) | The JAX speed and Classic-to-full difficulty pattern motivates B1 and I6. Publish Thaw throughput against specified hardware and workloads before claiming comparable speed. |
| [ALEM](https://arxiv.org/abs/2606.08340) | JAX-based open-ended language-agent coordination with procedural tasks, soft specialization, communication, and separate coordination outcomes. Report Thaw's survival and coordination metrics separately; compare experimental design and failure modes without comparing unlike scores numerically. |
| [BALROG](https://arxiv.org/abs/2411.13543) | Its text/vision findings motivate a controlled interface axis. P6 exports frames but does not by itself establish pixel-agent performance. |
| [OvercookedV2](https://arxiv.org/abs/2503.17821) and [Melting Pot 2.0](https://arxiv.org/abs/2211.13746) | The former analyzes why original Overcooked can under-test zero-shot coordination and introduces asymmetric information; the latter evaluates social generalization with background populations. These motivate certified coordination gates and held-out partners. |
| [PettingZoo](https://pettingzoo.farama.org/), [Gymnasium](https://gymnasium.farama.org/), [Inspect](https://inspect.aisi.org.uk/), and [verifiers v1](https://github.com/PrimeIntellect-ai/verifiers/blob/main/docs/overview.md) | Adapter and distribution targets. Inspect current contracts at implementation time; verifiers v1 supersedes its legacy v0 authoring API in current upstream docs. |
| [LeRobot](https://github.com/huggingface/lerobot) and [RLDS](https://github.com/google-research/rlds) | Dataset format targets. P6 pins and validates the official LeRobot loader; Hugging Face trajectory and RLDS export have since shipped with their own loader checks (`tools/pixel/README.md`). |

Other relevant reference families from the owner's wishlist are
[NLE](https://github.com/facebookresearch/nle),
[MiniHack](https://github.com/facebookresearch/minihack),
[Crafter](https://github.com/danijar/crafter),
[Overcooked-AI](https://github.com/HumanCompatibleAI/overcooked_ai),
[Overcooked Generalisation Challenge](https://arxiv.org/abs/2406.17949),
[GVGAI](https://www.gvgai.net/),
[Griddly](https://github.com/Bam4d/Griddly), and
[JaxMARL](https://github.com/FLAIROx/JaxMARL). They are leads for the
respective design sprint, not verified competitive claims in this roadmap.

Update 2026-09-28: the PettingZoo, Gymnasium, Inspect and verifiers v1 rows
are no longer only targets. Local adapters for all four have shipped (PRs
#327, #367 and #381, and the `thaw_verifiers` taskset), as has a local stdio
MCP adapter (PR #377); recheck upstream contracts when versions change.
LeRobot 0.6.1 export has shipped with the official loader check, and so have
the Hugging Face trajectory and RLDS conversions of a seat-safe episode
(`tools/pixel/README.md`). None of this is a claim of the references' scale.

## Platform kernel and certified flagship

IDs remain stable across amendments. "Gate" describes evidence needed to
call an item done; the short form here does not waive the full certification
card of K1.

| ID | Tier | Work and gate | Dependencies |
|---|---|---|---|
| **K2 Plugin contract** | Core | Declare plugin-owned/read state, streams, observations, actions, events, snapshot version, and certification hook. Migrate one mechanic, then all existing mechanics, with unchanged witness hashes or owner-approved witness amendments; validator catches undeclared access and disabling by config works. Static and runtime checks may be needed because Rust ECS access cannot be inferred perfectly from declarations. | none |
| **K1 Certification library** | Core | Provide a single command and machine-readable card for oracle, blind, null, solvability, legibility, sweep and minimum-effect gates; benchmark loader rejects uncertified scenarios unless explicitly overridden. Express existing cards through it without altering their registered thresholds. | K2 contract |
| **K3 Data registries** | Core | Versioned schemas for items, recipes, buildings, denizens, events, conditions and scoring; data-only additions validate or fail with useful errors. Migrate by vertical slice to avoid a simultaneous rewrite. | K2 |
| **K4 Scenario DSL** | Core | Hashable files compose generator, economy, ecology, events, teams, clocks, interfaces, conditions and scoring; same schema version, hash, seed and build reproduce a state trace. Inheritance and overrides have deterministic precedence. | K2, K3 |
| **K5 Composable modifiers** | Core | Generalize fog, channel limits, clock gap, corruption, embodiment and noise as ordered, stackable condition modifiers; test combinations on scenarios outside their original card. A modifier's certified effect remains scenario-specific. | K2, K4 |
| **K6 Deterministic mod sandbox** | High | First local hooks now let WASM change an outpost buffer and Lua change resource-node regrowth under execution limits; both have replay coverage. K6 remains open until mods use the shared plugin contract, with declared state and random streams, broader actions/events/observations, and a creator-authored mechanic can be validated through certification. | K2, K3 |
| **K7 Development hot reload** | Exploratory | Reload content and scenarios in a dev viewer. Mark recordings as non-benchmark and suspend replay claims after a live reload unless the exact change stream is recorded. | K3, K4 |
| **B1 Difficulty ladder** | Core | A certified cheap Thaw-Classic, intermediate family, and hard full Thaw share APIs. Publish oracle solvability, baseline distributions, episode time, memory and cost; do not promise that frontier systems will remain unsaturated. | K1, K4, K5 |
| **B2 Evaluation protocol** | High | Versioned held-out scenarios, seeds and partner populations, with axis-separated confidence intervals and full provenance. A reference evaluator emits a reproducible report. Human partners require H2 safeguards. | B1, K4 |
| **G1 Rule/recipe/tech generation** | Core | Parameterized graph depth, branching, prerequisites and optional mid-episode shifts. Every generated task has a solvability witness; held-out generator configurations are published without leaking their samples into examples. Verify difficulty trends empirically; monotonicity is a target, not assumed. | K1, K3, E2 |
| **G2 Map/hazard generation** | High | Pluggable maps and hazards, authored or generated, with held-out distributions and statistical certification over seeds. | K1, K2 |
| **G3 Calibrated tasks/verifiers** | Core | Compose generated goals with sound verifiers, adversarial exploit probes and a spread of reference pass rates rather than all-pass or all-fail tasks. Report where calibration fails. | G1, G2, K1, R1 |

The first foundation sprint should prove K2/K1/K3/K4 on one existing
condition and publish the migration cost. If the plugin validator cannot
enforce an advertised rule, narrow its guarantee explicitly. A general DSL
should follow a working hand-built scenario, not precede one.

## World, interface, and coordination systems

| ID | Tier | Work and gate | Dependencies |
|---|---|---|---|
| **E1 Economy/supply chains** | High | Processing, quality, waste, storage, transport, routing, spoilage, power, construction, maintenance and repair in certified slices; oracle planners solve generated chains. | K2, K3 |
| **E2 Research/tech trees** | High | Branching prerequisites and irreversible commitments, with optional hidden rules and belief-scoring ground truth; generator-ready schema. Research branches can change gathering, recovery, and colony spread for selected configured resources, alongside station, travel, recipe, and communication benefits. | K3 |
| **E3 Markets/exchange** | Exploratory | Faction/outpost trade, prices, contracts and routes, with scripted-trader controls and certified mixed-motive conditions. | E1, S3 |
| **E4 Ecology** | High | Generalize fauna, flora, weather, seasons, climate, extraction and pollution as interacting population dynamics. Scheduled weather can warm or refreeze selected zones; shared season calendars now change site recovery and can pause or boost resource spread; fuller climate and ecology dynamics, stable and collapse regimes, and the old fauna card remain to be characterized. | K2, K3 |
| **E5 Events/directors** | High | Scheduled, stochastic, triggered and adversarial events with declared effects and streams; deterministic director hooks. A branchable event interface precedes the full R2 API, avoiding a circular dependency. | K2, R1 |
| **E6 Denizens** | High | One behavior/perception/memory/needs contract for fauna, NPCs, rivals and automatons; existing fauna replay, a data-configured new type. | K2, K3 |
| **I1 Unified projections** | Core | Structured JSON, text, isometric/seat pixels and privileged truth from one ticked state; automate information-leak checks. P6 supplies an offline seat-pixel slice, then live policy projections generalize. | V1 for pixels; K2 for plugin contributions |
| **I2 Action hierarchy** | High | Configurable discrete commands, primitives, macros, standing orders and in-world programs. Preserve the existing categorical command vocabulary as its own tier; budget, sandbox and replay program execution. | K2; K6 for programs |
| **I3 Clock modes** | Core | Formalize turn-based, lockstep, real-time and asynchronous per-seat clocks and the latency instrument; all modes replay exactly and carry clock parameters in results. | none |
| **I4 Team architectures** | High | Configured central commander, independent seats, planner/executor, hierarchical and heterogeneous teams; provenance separates architecture from model. | I3, K4 |
| **I5 Bindings/protocols** | Core | Versioned Python binding and Gymnasium/PettingZoo adapters first; then MCP, Inspect and verifiers adapters against their pinned current contracts. A few Python lines run a small episode; MCP alone can play one. Clarify whether "ACP" means Agent Client Protocol or Agent Communication Protocol before scheduling it. | I1, K4; R2 full API uses I5 |
| **I6 High-throughput headless mode** | Core | Render-free stepping, deterministic per-instance batching and later distributed runner. Publish steps/s, memory and startup time versus team size and scenario tier on specified hardware; set regression budgets in CI without making CI expensive. Landed 2026-09-28: stepping on request without pacing, multi-tick steps (`ticks_per_step`) and last-tick observations, about 45 times faster per simulator copy ([fast_step_experiment.md](fast_step_experiment.md)). The remaining steps, by payoff, are in [Throughput plan](#throughput-plan-i6). | I5 Python surface; headless core can begin earlier |
| **I7 JAX subset** | Exploratory | Jittable Thaw-Classic parity on defined semantics, scenarios and seeds; publish performance only after cross-core parity. | B1 |
| **I8 Computer use** | Exploratory | Keyboard/mouse/screen control of the browser with the same seat information and registered conditions. | H1 |
| **I9 Cost/budget accounting** | High | Per-seat calls, tokens, images, latency, dollars and enforced budget in every result. Keep prices as dated inputs and cost as measured or explicitly estimated. | none |
| **S1 Communication space** | High | Directed/broadcast channels, bandwidth, latency, cost, noise, range, persistence, jamming and spoofing as modifiers. Certify a positive scripted value condition and report model null effects honestly. | K5 |
| **S2 Shared artifacts** | High | Team map, blackboard, task board and plan objects with age, error and tamper states; every projection and replay respects their visibility. | K2, I1 |
| **S3 Institutions** | Exploratory | Roles, delegation, votes, contracts, reputation and authority as certified plugins. | K2 |
| **S4 Adversarial corruption** | High | Extend sabotage, deception, compromised automatons, oversight and quarantine; preserve oracle/blind/detector/null controls and distinguish behavior-based visual detection from log-only detection. | K2, I1 for pixel variants |
| **S5 Scale** | High | Pairs to populations and multiple teams; certify representative settings and publish throughput curves. | I6 |

## Human, research, rendering, and contributor tooling

| ID | Tier | Work and gate | Dependencies |
|---|---|---|---|
| **H1 Browser play** | High | Extend the P5 human seat into reliable, polished play in any certified seat/scenario, with matched actions/view and deterministic session recording. P5's pilot does not by itself satisfy H1. | I1 |
| **H2 Study tooling** | High | Configurable consent, assignment, recording, questionnaires and anonymization; one study runs end to end with an approved data policy. | H1 |
| **H3 Released human data** | High | Human-human and human-AI trajectories with consent, provenance and dataset loader checks; publish only data covered by H2. | H1, H2, R4 |
| **H4 Spectator/tournament** | Exploratory | Recorded and live spectating with optional analysis overlays and tournament brackets. Keep spectator truth distinct from seat views. | H1 |
| **R1 Typed event log** | Core | Complete typed state-change, command and decision stream with causal attribution and episode diff in the viewer; versioned and replay aligned. | K2 |
| **R2 Counterfactual API** | Core | P6 first proves a bounded snapshot/restore pair with existing controls and identical nulls. The later general API forks any supported event, records intervention and unrelated stream checks, and exposes Python entry points. | P6 slice first; E5, I5 for general API |
| **R3 Environment-design API** | High | Generator and curriculum hooks plus a reference unsupervised-environment-design loop over certified difficulty dials. | G1, G2, I6 |
| **R4 Dataset export** | High | P6 first delivers official LeRobot for eligible existing replays. Hugging Face trajectory and RLDS exports with loader checks have shipped (`tools/pixel/README.md`); event logs and complete condition/provenance labels in every export remain. | P6 slice first; I1, R1 for general export |
| **R5 Seat pixel replay** | High | Shipped: seat-safe captures and counterfactual pairs over eligible recordings from two cameras, the isometric follow camera and the first-person eye ([first_person_camera.md](first_person_camera.md)), exported to LeRobot, Hugging Face and RLDS with the camera recorded and checked. Generated scenarios remain. No leakage, alignment and null-pair gates remain mandatory. | P6 V1/I1/R2/R4 slices |
| **R6 Manifests/leaderboard** | High | Versioned run manifest and public results segmented by model, interface, clock, team architecture and cost; entries reproduce from manifests. | B2, I9 |
| **R7 Baselines** | Core | Scripted oracle, RL and language-agent references on each flagship tier, with one-command runs and cheap CI regression sentinels; report full training budgets for RL. | B1, I5, I6 |
| **R8 Contamination resistance** | High | Versioned held-out generator configurations/seeds, governance and examples policy; audit leakage into released data. | G1, G2 |
| **V1 Renderer projection** | Core | Shipped: deterministic offline state-plus-seat-visibility capture on one pinned machine, in isometric and first-person (egocentric) projections; first person is also playable live in the human seat ([first_person_camera.md](first_person_camera.md)). Headless CI rendering and hardware-specific frame tolerance remain. | none |
| **V2 Render randomization** | Exploratory | Named-stream lighting, texture, camera and noise variation with complete visual provenance and no information leak. | V1 |
| **V3 Embodiment variation** | Exploratory | Speed, carrying, sensing and actuation as per-seat modifiers with independent certification. | K5 |
| **A1 Agent-readable extension** | High | Published schemas, template, validator and certification harness; an independent coding agent adds one certified mechanic using only the public docs. | K1, K2, K3 |
| **A2 Contributor path** | High | Mechanic/scenario/generator guide, certification CI gate and versioned community registry with review ownership. | K1, K4 |

## Dependency and delivery corrections

The owner's draft graph treated E5 and R2 as mutually dependent. The actual
sequence is **P6 bounded branch primitive -> E5 declared event injection ->
R2 general branching API**. Event directors need K2 and R1, not the complete
R2 API. Likewise, P6's camera/export is an early V1/I1/R4/R5 slice; those
items are not fully satisfied by P6 and their later full forms do not block
it. K1 follows a minimal K2 contract, while one vertical mechanic migration
can co-design K1 and K2 before the full migration. R1 and K3 can then advance
in parallel. I3 and I9 can start independently. H1 extends the existing P5
seat rather than rebuilding it.

At each milestone, keep a compatibility matrix for existing conditions,
snapshots, recordings and protocol versions. A schema or plugin migration
that breaks a committed witness needs an explicit owner decision and a new
reference; do not silently re-record. Certification cost should be staged:
fast deterministic unit checks on every PR, representative scripted cards
periodically, and paid model comparisons only for predeclared questions.
Publish benchmark throughput as measured data rather than an untested
"fast" claim. Keep independent sim and viewer builds so art does not slow
headless research workflows.

### Throughput plan (I6)

Measured on 2026-09-28 (Apple M3, loaded machine, `tools/bench_headless.py`,
details in [fast_step_experiment.md](fast_step_experiment.md)): one simulator
copy went from about 260 to about 11,800 world ticks per second at 16 ticks
per step, and 16 copies reach about 23,000 together. With 16 copies, the one
Python process that drives them over sockets is now the limit, and inside the
simulator the largest cost is polling the action socket every tick. A
re-measurement on 2026-09-29 with five repetitions per cell and no other
experiments on the machine (`rebuttal/runs/arxiv_throughput_20260929`, arXiv
appendix "Simulator throughput") gives about 1,200 to 1,600 ticks per second
at one tick per step and up to about 45,000 at 64 ticks per step with four
copies. The next steps, in order of expected payoff:

1. **Many worlds in one process.** Step many worlds from a single native
   library called directly from Python, writing observations, masks and
   rewards into preallocated NumPy buffers, with no sockets and no JSON. This
   removes the Python-side bottleneck the 16-copy runs hit and is the path to
   tens of thousands of steps per second per machine. It must keep one
   deterministic stream set per world and pass the witness.
2. **Read the action socket once per request, not once per tick.** About 40
   to 45 percent of the simulator's tick time is the per-tick poll. Reading
   once per multi-tick request changes which tick a command that arrives
   mid-request lands on, so it needs its own determinism argument and a
   witness run before it becomes the default.
3. **Compact binary observations in the Python bridge.** The bridge parses
   every observation's JSON in a thread that competes with the controller;
   the MessagePack encoding the protocol already defines would cut that
   cost.
4. **A distributed runner** for many machines, once one machine is fast.
5. **An accelerator-native subset** (I7, JAX) for GPU-scale training, with
   performance published only after parity on defined semantics and seeds.

Steps 1 to 3 are planned, not built; the orders of magnitude above are
estimates from the profile, to be replaced by measurements as each lands.

## Completion standard

A platform item is complete only when its acceptance gate has a public
reproduction command, source/config/schema versions, witness or loader
result, measured runtime and cost where relevant, and a failure report for
conditions that did not pass. A benchmark family additionally needs a
machine-readable certification card and held-out evaluation policy. A paper
claim needs evidence from the exact shipped version. Design proposals,
prototypes, P6 vertical slices, and future work should be labeled as such.

When describing the eventual platform, lead with the combination that the
roadmap is trying to establish: certified mechanics; generated, held-out
rules; clocks that measure decision cost; matched human seats; projections
of one state into text, tools and pixels; and a fast onramp beside a demanding
full world. State only the pieces that are supported by the released version
and its certification cards. The pluggable kernel is the maintenance strategy;
the flagship benchmark and its evidence are the adoption path.
For the arXiv platform paper, the 2026-09-28 amendment below overrides the
"released pieces only" wording of this section.

## Amendment 2026-09-28: arXiv platform paper

The owner decided that, for the arXiv platform paper milestone
(`paper/arxiv/`, written then on branch `arxiv/platform-paper` and now on
`main`), core features that have
landed or land in the week of 2026-09-28 are described as existing
capabilities. This overrides "State only the pieces that are supported by the
released version and its certification cards" and the labeling rule for
prototypes and vertical slices above, for this paper only. Three limits still
hold: a sentence about a first slice must not claim more than the slice does;
benchmark admission, certification status and calibration claims still follow
this section; and roadmap items that have not landed are named only as future
work. The per-feature status and evidence are in
`paper/arxiv/docs/feature_inventory.md`.

The table records how the paper, as revised on 2026-09-30, treats each
roadmap item. "Existing" quotes the scope the paper describes, in its own
terms; "future work" is the paper's future-work paragraph
(`sections/conclusion.tex`). "Not named" means the paper does not mention
the item. Update this table when the paper changes.

| Item | The paper describes as existing | The paper lists as future work |
|---|---|---|
| K2 Plugin contract | A mechanic declares state read and written, random streams, observations, actions, events and snapshot version; access is checked at startup; every mechanic can be disabled from configuration | All mechanics moving to the plugin interface |
| K1 Certification library | Validation evidence kept in a machine-readable record that can be rechecked automatically | Not named (the uncertified-scenario loader is not mentioned) |
| K3 Data registries | Content registry of events, conditions, items, recipes, building costs and scoring thresholds as validated data | Not named |
| K4 Scenario DSL | Declarative scenario files with inheritance, ordered overrides and a content hash | Not named |
| K5 Composable modifiers | Limited sight, message budget, disabled channel and decision delay modifiers; a matched control differs by one modifier | Not named |
| K6 Mod sandbox | Two sandboxed run-time hooks: a WebAssembly module that adjusts one outpost buffer, and an experimental Lua script that changes existing sites, routes and zone pollution and adds deposits; both deterministic, saved in snapshots and refused on restore if they differ | Admitting contributed run-time scripts with the same evidence as plugins |
| K7 Hot reload | Not named | Not named |
| B1 Difficulty ladder | Short, intermediate and full tiers on one interface, marked by scripted and passive references | Not named |
| B2 Evaluation protocol | Not named | Held-out partners, as part of generalization tests |
| G1 Rule/recipe/tech generation | Research-tree generator with training and held-out profiles | Generalization to unseen rules |
| G2 Map/hazard generation | Map and hazard generator (route graphs, remote starts, hazards) with training and held-out profiles | Generalization to unseen maps |
| G3 Calibrated tasks/verifiers | Supply-delivery task generator and a replay verifier | Not named (calibration is not claimed) |
| R8 Contamination resistance | Partition check that rejects seed or configuration overlap | Not named |
| R3 Environment-design API | An environment-design loop over the training profile | Not named |
| E1 Economy/supply chains | Shared raw cache with optional spoilage, station maintenance, alternative recipes including registry recipes and multi-input blends, carried decay, buildable stations and relays, repairs; delivered-goods and structure-building scenario goals | Not named |
| E2 Research/tech trees | Research trees with irreversible choices that change drains, unlock recipes or built-in structures, raise travel speed or recipe yield, combine several benefits, and can hide their effect until commitment | Not named |
| E3 Markets/exchange | Not named | Multiple teams and trade between outposts |
| E4 Ecology | Depletion, regrowth and recovery pulses; thaw front; extraction and processing pollution, spread along routes, radio loss, seasons, forager; route storms and outpost cold snaps | A general weather system and a fuller ecology |
| E5 Events/directors | Scheduled and triggered events, including research-triggered ones (floods, blights, surges, booms, route openings and closures, pollution cleanup) | Not named |
| E6 Denizens | Wildlife (grazers, stalkers, leviathans); a common denizen contract is not claimed | Non-player actors |
| I1 Unified projections | Structured JSON, compact text, numeric arrays with masks, and rendered seat images from one filtered observation, with leak tests | Not named |
| I2 Action hierarchy | Tools, dictionary, discrete and masked-catalog action spaces; a supply-trip macro; standing orders in the Python client | Standing orders run by the simulator at the tick rate |
| I3 Clock modes | Paused, fixed-charge, measured and sampled clocks; real time; lockstep in the standard adapters | Not named |
| I4 Team architectures | One controller for the whole team, or one per scientist | Not named |
| I5 Bindings/protocols | Gymnasium and PettingZoo adapters, MCP server, Inspect and verifiers tasks | Not named (ACP is not mentioned) |
| I6 Headless mode | A batch interface of independent simulator instances with per-instance reset; multi-tick steps and the measured single-copy and 16-copy throughput | In-process vectorized batches; the limitations note throughput below accelerator-native environments; the appendix gives the measurements and the planned steps |
| I7 JAX subset | Not named | An accelerator-native subset of the world |
| I8 Computer use | Not named | Not named |
| I9 Cost/budget accounting | Per-seat tokens, inference time and cost; a per-seat spending cap | Not named |
| S1 Communication space | Typed messages with bandwidth, refill, delay, loss and range | Not named |
| S2 Shared artifacts | Optional shared task board with claims | Not named |
| S3 Institutions | Not named | Votes and delegation |
| S4 Adversarial corruption | Covertly harmful teammate in stages, public evidence, quarantine | Not named |
| S5 Scale | Team size as a parameter (up to 16) | Not named |
| H1 Browser play | Browser seat with the same observation, validation and clock as a model seat; session replay check | Studies of mixed teams |
| H2 Study tooling | Not named | Consented study tooling |
| H3 Released human data | Not named | Released human and mixed-team trajectories |
| H4 Spectator/tournament | Not named (the spectator stream is an analysis channel, not H4) | Not named |
| R1 Typed event log | Typed event log and episode diff | Not named |
| R2 Counterfactual API | Snapshot fork into two branches, null check, message intervention, one Python call | Not named |
| R4 Dataset export | LeRobot export with per-seat video and ground truth, converted to Hugging Face datasets and RLDS episodes | Not named |
| R5 Seat pixel replay | Pixels rendered from recordings; counterfactual pairs exported as matched episodes | Not named |
| R6 Manifests/leaderboard | Run manifest and self-checking portable bundle | Not named |
| R7 Baselines | Scripted reference controllers for validation and for each ladder tier | Not named |
| V1 Renderer projection | Rendered seat images for datasets and the human seat | Not named |
| V2, V3 | Not named | Not named |
| A1 Agent-readable extension | Mechanic authoring template | Not named |
| A2 Contributor path | Versioned community registry of scenarios, pinned by hash and checked automatically | Not named |

The future-work paragraph also names study of standing orders as a second
measure of the price of deliberation; that is the T2 tier of `agents.md`
section 4.

### Terminology in the paper

The paper uses plain terms for ideas that the reboot docs name differently.
The internal docs keep their names; read them with this mapping.

| Internal docs | Paper |
|---|---|
| mechanic | task modifier |
| mechanic card, certification, certified mechanic | admission evidence: a matched control, a completing trace, reference controllers and a minimum effect (Section "Admitting a task modifier") |
| arm | condition |
| null twin, null member | matched control |
| oracle seat | reference controller given hidden information |
| blind seat | reference controller that ignores the modifier |
| legibility gate | rule check |
| mistaken scripted seat | teammate check (scripted teammate with seeded mistakes) |
| stopped clock, assigned latency, own latency at charge rate R, injected latency | paused, fixed delay, measured delay and sampled delay clock modes (the paper never says the clock "charges" time) |
| corruption, corrupted scientist | harmful teammate |

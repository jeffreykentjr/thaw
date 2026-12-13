# Agents: play styles, affordances, fast models

This spec turns section 5 of the manifesto into work items. Section 2 describes
the per-agent runner as built, and section 8 the instrument that the P1 to P4
model runs use (roster, context budget, condition header, prompt switches,
wakes, scripted and human seats, and measured cost). Section 3's messaging
surface is built (P1). Sections 4, 5 and 7 are plans: nothing in them exists
yet beyond the T0 tools. (Update 2026-09-28: first slices of each now exist;
see the dated notes in sections 4, 5 and 7.) Every result row in the rebooted benchmark names
four things:

| axis | values |
|---|---|
| model | the served model id, pinned, as today |
| architecture | `centralized`, `per-agent`, `hybrid` |
| affordance tier | `T0`, `T1`, `T2`, each with a version |
| clock | stopped, own-latency at charge rate R, assigned-latency |

The realized command gap is reported with survival in every row.

## 1. Start from the current runner

Extend `tools/baselines/llm_agent.py` and `tools/experiments/run_level_matrix.py`;
do not rewrite them. They hold the clock handling, latency charging, spend
accounting, manifests and the integrity fixes of #274 and #285. The runner
already understands conditions, clocks and seeds. Architecture and tier become two
more dimensions of the condition id, recorded in the manifest.

## 2. Per-agent architecture

The centralized runner has one controller loop issue one action per call for every
scientist in turn. The per-agent architecture runs one loop per scientist, each
with its own model client and conversation, on one shared clock. The design rules:

- **Clock accounting under the own-latency clock.** Each agent's thinking time is
  charged to that agent only: its next command lands `floor(t_think * R)` ticks
  after the observation it answered. The sim keeps running for everyone else.
  Under the stopped clock the runner advances only when every agent has committed,
  which reproduces a turn-based round and is the reference.
- **Fairness check (P0 gate).** With messaging off and full vision, the per-agent
  architecture on the stopped clock should reproduce the centralized result on one
  certified condition within its interval. If it does not, find out why before
  anything else uses it. The manifesto's P0 status (section 9) says where the
  gate stands.
- **Spend.** Per-agent runs multiply calls by team size. RESULT_JSON carries a
  per-scientist block, so the spend ledger can price each conversation.

### 2.1 What was built

`llm_agent.py --architecture per-agent` (default `centralized`). It needs the
paused non-blocking clock (`--synchronous --no-realtime --sync-tool-mode
nonblocking`), because the runner owns the shared clock. The replay and
injected arms add `--latency-replay-rate` and `--injected-latency-file` as
before.

**One loop per scientist.** `AgentLoop` holds one controller's provider,
conversation (`ContextManager`), step counter, latency carry, dispatch ticks
and token totals. Both architectures use it. `decide()` is one model turn:
request, retries, output-cap retry, compaction row, latency billing and the
served-model checks. The centralized runner then runs the tool call at once,
as before. The per-agent runner builds one loop per scientist, each with:

- its own provider instance from a factory, and its own prompt cache key
  (`<run key>/agent-<k>`). The Responses API rejects keys over 64 characters,
  so when the run key is too long it is cut to a prefix plus a 16-hex-digit
  hash of the full key. The key stays stable across infrastructure retries
  and distinct across episodes (`per_agent_prompt_cache_key` in
  `llm_agent.py`);
- a system prompt that opens "You control scientist k only. Your teammates
  are controlled independently";
- the same tool set with `agent_id` removed. The runner pins every call to
  the loop's scientist, even when the model names another one.

**The scheduler** (`tools/baselines/agent_scheduler.py`) is pure logic with an
injected hooks interface. At the current tick t it does three things in order:

1. **Decide.** Every scientist whose ready tick is at or before t takes a turn
   against the state at t. These model calls run in threads, or one at a
   time with `--per-agent-serial`; the tick accounting is the same either
   way. Each decision carries a charge c, which is billed to that scientist
   only and lands the decision at t + c.
2. **Land.** Every decision due at t lands, in agent-id order. The commands are
   sent in one dispatch batch against t, and the sim advances exactly one tick
   if at least one command was sent. A scientist whose decision was a command
   is ready again on the tick after its landing.
3. **Advance.** If nobody is ready and nothing lands at t, the clock jumps to
   the next event: the earliest ready tick, landing tick or wait cap. While a
   scientist waits for its action to resolve, the clock moves one tick at a
   time.

The remaining rules:

- A decision that sends no command is a pass: an observe, get_rules, an
  error, a server-side rejection, or a reply with no tool call. It makes the
  scientist ready again at max(landing tick, decision tick + 1), so nobody
  takes two turns on one tick.
- `advance_ticks(n)` makes the scientist ready at landing + max(1, n).
- `wait_for(cap)` makes it ready on the first tick at or after max(landing,
  decision + 1) on which its action is no longer in flight, and at the
  latest at landing + cap.
- Observe and the clock tools are answered on the tick the scientist wakes,
  so the observation it reads is the one it decides on.
- Decisions made on the same tick all see the same state. Deciding them as a
  batch is therefore the same as repeatedly picking the earliest-ready
  scientist, with ties broken by agent id.

**The two clocks.** The stopped clock is the case c = 0. A round is every
ready scientist committing one decision against the same tick. The commands
go out in agent-id order and the clock advances one tick.

On the own-latency clock, c = floor(carry + t_think * R), and each scientist
keeps its own fractional carry. The injected arm replaces t_think with a draw
from the pool. Each scientist has its own draw stream: seed
`<injected seed>:<agent id>`. The centralized runner keeps its single stream.

Measured latency depends on how many calls ran at once, but the tick
accounting is deterministic given the latency values.

**Environment support.** `ThawEnvironment` gains
`begin_dispatch_batch` / `commit_dispatch_batch`:

- The action tools queue their command instead of sending it.
- Commit sends the queued commands in order, advances one tick, and resolves
  each one as a single dispatch would, except for deposit credit.
- Deposit credit is computed once over every successful deposit in the batch
  and apportioned by quantity. The sim clamps a full buffer without reporting
  per-agent amounts, so scoring each deposit on its own would credit two
  scientists with the same rise.
- The single-dispatch path calls the same resolution code, so it is
  unchanged.

`clock_observation` answers a woken scientist's clock call with the usual
advance_ticks / wait_for result shape. `dispatch_tool_call` runs environment
coroutines on a dedicated loop thread when an event loop is already running,
and uses `asyncio.run` otherwise, as before.

**Trace and results.**

- Every row carries the real scientist id, including control rows
  (compaction, truncation, provider failure) and get_rules calls. The one
  exception is the episode's final terminal or final-state row, which is
  team-level and keeps -1.
- A decision is billed when it is made and written when it lands. When the
  episode ends first (death, halt, stall), the scientist gets a
  `decision_not_landed` row with the decision's tokens, latency and the tick
  it would have landed, so the trace sums match RESULT_JSON.
- `step` counts per scientist, and `--max-steps` is a per-scientist budget.
- `latency_advanced_ticks` on a per-agent row is the charge for that call.
- The header records `architecture`, `agent_count`, and one entry per
  scientist with its prompt and schema hashes and cache key.
- RESULT_JSON records `architecture` and a `per_agent` block per scientist:
  steps, tokens, compactions, charged ticks, dispatch count and cache key.
  The spend ledger can price each conversation from it.
- The `gate` dict keeps the team aggregate in its top-level `realized_*`
  fields, which are the gaps between successive dispatches of any
  scientist. It adds `gate.per_agent` with each scientist's own realized
  cadence.
- Centralized runs are unchanged except for the new `architecture` and
  `agent_count` keys. Their traces were compared row by row before and after
  the refactor.

**Offline controllers.** `--fake-policy heuristic`
(`tools/baselines/heuristic_fake_policy.py`) plays `heuristic_agent.pick_action`
through the tool surface with the real argument names:

- Per agent, it decides for one scientist.
- Centralized, it round-robins over the team.
- It lets time pass with `wait_for` or `advance_ticks(1)` on the paused
  clock, and with observe on the latency clocks.

It reads the sim directly, so it is a test controller, not a model. On
latstress_1x (seed 1, stopped clock, no step cap) it survives:

| controller | survival (ticks) |
|---|---|
| heuristic, per-agent | 2997 |
| heuristic, centralized | 3056 |
| RoundRobinPolicy, per-agent | 950 (never dispatches; the base dies when its buffers drain) |
| RoundRobinPolicy, centralized | reaches tick 1 in 2000 steps (only accepted dispatches move its clock) |

The fake scripted policy accepts `{"agents": {"<id>": [...]}}` for per-scientist
scripts. Jev's `first` and `uniform` controls (`--jev-policy`) run per agent
unchanged.

A zero-cost run of the whole per-agent path against the real sim:

```
.venv/bin/python tools/baselines/llm_agent.py --provider fake --fake-policy heuristic \
    --architecture per-agent --synchronous --no-realtime --sync-tool-mode nonblocking \
    --config latstress_1x --seed 1
```

**Matrix runner.** `run_level_matrix.py --architecture centralized,per-agent`
adds per-agent LLM cells:

- Condition id `<controller>_<level>_<arm>_peragent`. Centralized ids and
  command lines are unchanged.
- The cell and summary-row field `architecture`, which is also recorded in
  the manifest.
- Reservation floors scaled by the config's agent count.

The analyzer groups per-agent rows under `<controller>_peragent`, so they
never pool with centralized rows.

**Known differences from the centralized runner.**

- On the stopped clock, a round's commands share one tick. Centralized
  dispatch spends one tick per command in sequence.
- Observe costs a per-agent scientist its turn. In the centralized runner it
  is free.

Both follow from the turn-based-round reference above. The fairness gate
measures whether they matter.

## 3. Messaging surface

Built in P1 (`p1_design.md` sections 4.1 to 4.5): `--messaging on`,
`send_message` with receipts, the runner's inbox, and wake on message
(section 8.5). P3 added the typed `threat` and `rally` kinds (protocol 0.8.0's
`FaunaAlert` and `Rally`). The text below is the original plan.

The P1 spec (`docs/reboot/p1_design.md`, section 4) fixes the details: messages
become a side channel that does not cancel the sender's action, every send gets a
receipt, the runner keeps an inbox so no message is lost between turns, and P1
offers three kinds (sighting, claim, note). The outline below is the original
plan.

- `send_message(to, kind, fields, note)`:
  - `to` is an agent id or `all`.
  - `kind` is one of the typed payloads in `thaw-protocol`.
  - `fields` are that payload's fields.
  - `note` is optional free text, capped in length and charged against bandwidth
    by length.
- Incoming messages appear in the observation with sender, tick and payload, as the
  sim already delivers them.
- The runner logs every message both ways for the readouts.

## 4. Affordance tiers

Only T0 exists. T1 and T2 are planned.

Update 2026-09-28: T0 and the first T1 macro exist. `SupplyTrip(lane)`, a
versioned client-side macro in `openreward/macro_actions.py`, expands into
ordinary atomic commands for Python controllers on the manual clock and
reports interruption (PR #382, `platform_i2_supply_trip.md`). It is not yet a
tool in the LLM runner and is not a result for the macro tier. The other T1
macros below and T2 are still planned.

**T0, atomic.** The current tools: `move_to`, `gather`, `process`, `deposit` and
`repel`, with `observe`, `advance_ticks`, `wait_for` and `get_rules`, and
`send_message` where messaging is on (section 3). P4 adds `quarantine` (filed
at the station) and a typed `suspect` message kind in place of the planned
`accuse` (`p4_design.md` sections 5.3 and 5.4).

**T1, macro (planned).** A fixed, versioned set expanded by the runner into T0
actions. The first set:
- `supply_trip(lane)`: go to the nearest node for the lane's resource, gather to
  capacity, return, process, deposit.
- `gather_until_full(resource)`.
- `return_and_deposit()`.
- `hold(zone)`.

The expander is deterministic code with tests. A macro can be interrupted by a new
command, and the interruption is reported in the next observation.

**T2, standing orders (planned).** The model submits a policy in a small language
that the runner evaluates at every observation for that agent. The language,
first draft:

```
when base.power < 40 and not carrying: supply_trip(power)
when threat in zone(self): move_to(outpost)
when idle: supply_trip(lowest_buffer_lane)
```

- Rules are checked in order and the first match fires.
- The vocabulary is a fixed set of observation fields and the T1 macros.
- The language has no loops, no arithmetic beyond comparisons, and no I/O, so
  every program terminates in bounded time and cannot reach outside the
  observation.
- The model can replace its program at any time. Each replacement costs thinking
  time under the latency clocks like any other command.
- Parse errors are returned as observations, never silently dropped.

Brill's compiled policies are the same idea with a learned table in place of the
rules. The rule language is simpler to audit and easy for a model to write.

## 5. Hybrid architecture

A fast executor acts on every observation. A slow planner sets its goals or its T2
program.

The first free local reference is `openreward/hybrid_team.py`. A planner sets
per-scientist hold or resource-harvest goals every configured number of manual
ticks; each scientist's scripted executor uses only its own filtered view to
choose an atomic action on every tick. A changed goal redirects work in a
seeded paired control, and the harvest goal completes a deposit. Planner calls
pause the manual clock, so this does not measure model latency, model quality,
or the matched command-gap comparison below. See `openreward/PYTHON_API.md`.

Two planned extensions:

1. **Scripted executor plus slow model.** The reactive baseline receives lane
   priorities from the model. Cheap, and isolates the planner's contribution.
2. **Brill.** `jeffreykentjr/brill_agent` has a Thaw integration
   (`lib/brill_agent/benchmarks/thaw_bench.ex`, `benchmarks/thaw/*`). It connects
   over the same ZMQ sockets, runs its fast system on every observation, and runs
   the slow model as an interruptible task.
   - Conditions and a state encoder exist.
   - It was never run for results.
   - Byplay's bots used only its scaffolding with a mock model.

   Running it on the certified conditions is a small, well-scoped project, and
   Thaw becomes Brill's second domain.

## 6. Fast models

The Jev work merged to `main` in #287:
- `rebuttal/fast_models_speed_spectrum.md`
- `rebuttal/jev_red_team.md`
- the adapter in `tools/baselines/llm_providers.py` (`JevProvider`), run with
  `llm_agent.py --provider jev` or `run_level_matrix.py --llm-provider jev`
- the passive baseline (`tools/baselines/passive_agent.py`) and the zero-cost
  `first` and `uniform` controls (`--jev-policy`)

Status:
- The first sweep suggested Jev's survival stays level across a wide band of
  charge rates.
- The branch's red team found adapter behaviors that could have produced that
  shape: silent fallback to the first action, a 12-action cap, a stall guard, and
  mid-route retargeting.
- All four were fixed in `e8ad7061` and after.
- The clean rerun ran on 2026-09-22 (`rebuttal/runs/jev_clean_v1/`, commits
  `26f1f492` and `9fe21d15`): 130 accepted episodes, USD 0.86, served model
  `jev-1.13.0`. Survival sits above the passive baseline and level from charge
  rate 32 to 128. A first-offered-action control matches Jev at 32 and 64. Jev
  leads it only at 128, after the control collapses.

Order of work:
1. Merge `jev` to `main`. Done (#287).
2. Add one small hosted fast model beside Jev, so the fast end of the roster is not
   a single vendor.
3. Run the hybrid with a fast executor and a slow planner at matched command gap
   against each alone. This is the experiment that tests the design claim in
   `docs/research-motivation.md` ("keep routine control loops cheap while reserving
   slower reasoning for shocks").

## 7. Tool-native agents (planned)

Update 2026-09-28: a local MCP adapter is built (PR #377,
`openreward/mcp_server.py`, `openreward/PYTHON_API.md`). One stdio server
process owns one team episode; an MCP client observes each seat's filtered
view and steps all seats one tick at a time. It supports the manual clock
only. The rest of this section is still planned: one seat per agent, tier
filtering of the exposed actions, the runner's clock accounting under the
latency clocks, and the manifest fields.

An MCP server exposes one agent's observation and action surface as tools. The
exposed actions are those allowed by the tier. Any agent framework that speaks MCP
can then join a seat. This is also how a hosted coding agent could play. It sits
behind the same clock accounting as the runner, and it records the same manifest
fields.

## 8. The instrument as run, P1 to P4

Recorded 2026-09-25. The switches below are runner options; the default of
each keeps every earlier prompt and command unchanged, so a phase's instrument
is the set of flags its batches pass. The specs cited decide which flags a
phase uses.

### 8.1 The roster

| label | model | endpoint | status |
|---|---|---|---|
| `luna` | `openai.gpt-5.6-luna` | Mantle Responses, us-east-2 | the weak model for P2 to P4 (effort low) |
| `terra` | `openai.gpt-5.6-terra` | Mantle Responses, us-east-2 | the strong model for P2 only; further Terra testing stopped by the owner (2026-09-25) |
| `luna6` | `global.openai.gpt-6-luna` | Converse, global profile | measured, not adopted |
| `sol` | `global.openai.gpt-6-sol` | Converse, global profile | measured; a P3 or P4 card only under `p3_design.md` section 10's rule |
| `opus55` | `global.anthropic.claude-opus-5-5` | Converse, global profile | measured, not adopted |
| `luna6m` | `openai.gpt-6-luna` | Mantle Responses, us-east-1 | the strong model from P3 on, effort medium (`p3_design.md` Amendment 4); never effort low |
| `solm` | `openai.gpt-6-sol` | Mantle Responses, us-east-1 | descriptive third model where GPT-6 Luna falls below 0.95 (P3); level with GPT-6 Luna at 16 times the cost |

`run_level_matrix.py --llm-controllers luna,terra,...` picks the labels
(default `terra,luna`). The Converse labels run on the Converse instrument
with caching on. Sources: `model_roster.md` and `p2_design.md` Amendment 1.

- **Decision.** P2 ran on GPT-5.6 Luna and Terra (`p2_design.md` Amendment 1).
  From P3 on the pair is GPT-5.6 Luna (weak, effort low) and GPT-6 Luna
  (strong, effort medium, Mantle us-east-1), chosen by a roster check on
  `levm3_1x` (`p3_design.md` Amendment 4). The owner stopped further Terra
  testing on 2026-09-25 and expected GPT-6 to be the better models once
  debugged, which `gpt6_debug.md` confirmed. GPT-6 prices are the published
  OpenAI list plus the 10 percent regional uplift (`model_roster.md`).
- **GPT-6 Luna** at effort low is far weaker than GPT-5.6 Luna (0.354 fogged,
  0.395 under full vision, no wins, on the P1 gate arm). At effort high it
  reaches 0.881 (n = 5), level with GPT-5.6 Luna and below Terra, at 0.59 USD
  and 81 minutes per episode. The 2026-09-25 debug (`gpt6_debug.md`) found the
  cause is effort, not the route: GPT-6 at low hardly reasons. At 40k with the
  header off, GPT-6 Luna at medium won 8 of 8 at 0.36 USD per episode and Sol
  at low 5 of 5 at 5.98 USD, both on Mantle us-east-1. The Converse path now
  replays GPT-6's encrypted reasoning and sends whole tool descriptions.
- **Reliability.** GPT-6 on Converse stalled often (180-second read timeouts,
  5xx). The Converse provider now retries timeouts, connection faults and the
  transient 5xx classes up to `request_retries` times and records what it
  retried (`model_roster.md`, "Harness fixes").
- **Cost-accounting fixes** from the roster check: Converse cache counts had
  read as zero, and parallel tool calls were billed twice.
- The roster question in `MANIFESTO.md` section 10 stays the owner's.

### 8.2 The context budget

Every P2 phase B cell compacts at 40,000 tokens
(`run_level_matrix.py --llm-context-budget 40000`; `llm_agent.py
--mantle-context-budget`) instead of the code default of 120,000
(`p2_design.md` Amendment 1, item 2). On the P1 gate arm, 40k minus 120k is
-0.021 [-0.094, +0.056] over 20 seeds, paired by seed, at 44 percent lower
cost per episode (`p2_phaseB.md`, B0). The 40k arm compacts about 18 times an
episode instead of 4 (`model_roster.md`). P3 and P4 plan their model runs at
40k (`STATUS.md` "Next", `p4_design.md` section 8). Every comparison inside a
phase is made at one budget.

### 8.3 The condition header (#298)

`llm_agent.py --condition-header on|off`, `run_level_matrix.py
--llm-condition-header on|off`. The default `on` keeps the line `EXPERIMENT
CONDITION: <condition id>` that every run through P2 carried; the ids name the
manipulation, so member and twin differed by it. `off` drops exactly that
line; the id stays in the trace header, rows and summaries, and the cell id
takes the suffix `nocond` (`p2_design.md` Amendment 3). The header bridge
found no detectable change in either gap it measured (fog +0.018 [-0.100,
+0.129], thaw front -0.015 [-0.047, +0.003]; `p2_phaseB.md`). **From P3 on,
model runs pass `off`.** The P4 `corruption` family refuses `on`, and the
human seat launcher passes `off`. The code default stays `on` so that
recorded runs replay unchanged; a new batch passes the flag.

### 8.4 Prompt switches

- **Division hint.** `llm_agent.py --division-hint on|off`
  (`run_level_matrix.py --llm-division-hint`). `on` (default) is the P1 prompt
  byte for byte, strategy variant `p1`, with its line telling the team to
  divide labor. `off` drops that line (variant `p2-nodivhint`, cell suffix
  `nohint`). The P2, P3 and P4 gate arms run with it off (`p2_design.md`
  decision 3); the hint-on arm is descriptive. Its hash is pinned against
  three paid P1 runs.
- **Node regrowth rule.** `llm_agent.py --node-regrowth-rule auto|on`
  (`run_level_matrix.py --llm-node-regrowth-rule`). `auto` (default) renders
  the line "A resource node regrows by its regen_rate each tick ... A node that
  shows regen_rate 0 does not regrow" only on configs with a plague; `on`
  renders it on any config, which is B1a's twin variant (suffix `regrow`)
  (`p2_design.md` Amendment 2).
- **Processing slots.** On teams of more than two scientists the prompt states
  the outpost's slot count and that a process is refused while every slot is
  busy (Amendment 2). No flag: it is rendered from the config.
- **Rules rendered from the config.** Fauna text is rendered from the config
  where fauna are on, and fauna-off prompts stay byte-identical for every P1
  and P2 arm (`p3_design.md` D10). P4 renders its rules paragraph the same way,
  and a member and its `dry_run` null twin render the same prompt
  (`p4_design.md` section 7.5).

### 8.5 Wakes

A scientist waiting in `wait_for` or `advance_ticks` can be woken early:
- **on message**, `--wake-on-message on|off` (default on with messaging; the
  runner's `--messaging on-nowake` turns it off, suffix `msgnowake`). In P1 it
  woke Luna 7.5 times an episode; 71 percent of wakes ended with the model
  waiting again, and 3 of 151 replaced an action in flight
  (`p1_readouts.md`);
- **on threat**, `--wake-on-threat on|off` (default on when the episode has
  fauna on, off otherwise): when a fauna in view starts targeting the
  scientist, a leviathan first comes into view, or a repel completes in its
  zone (`p3_design.md` section 8);
- **on quarantine** (planned in P4, `p4_design.md` section 8): when a
  quarantine names the scientist or a teammate files one. No wake on a
  spoiled deposit, since noticing it is the skill under test. The P4 arm
  passes `--wake-on-threat off`.

### 8.6 Seat kinds

Under `--architecture per-agent` each scientist is one of:

- **A model seat**: one `AgentLoop` per scientist (section 2.1).
- **A scripted seat**: `--scripted-seat SEAT:POLICY`
  (`run_level_matrix.py --llm-scripted-seat`). Policies: `heuristic`,
  `heuristic-mem`, `heuristic-comms` (the fog policies may end in `-mis`), and
  the fauna policies `heuristic-avoid`, `heuristic-rally`,
  `heuristic-rally-oracle`, `heuristic-threat` and `heuristic-threat-oracle`,
  each optionally with `-mem` or `-comms`. `--scripted-seat-mistake-rate` and
  `--scripted-seat-mistake-schedule tick` make it a seeded-mistake teammate
  for the error-survival checks. Scripted seats bypass compaction and keep a
  one-turn window. P4 plans a scripted victim seated from the printed
  corruption schedule (`p4_design.md` section 8).
- **A human seat**: `--human-seat SEAT`, a `HumanSeatPolicy` behind the fake
  provider at zero tokens, reached from the browser through `thaw-bridge`'s
  seat route (`human_seat_design.md` sections 6 and 15). It needs the per-agent
  architecture and the paused non-blocking clocks. Its rows carry the seat
  fields, its controller id is `human:<pseudonym>`, and its rows are never
  pooled with model rows (D14). `--seat-bot` plays the seat headlessly
  (`bot:<brain>`). `--final-snapshot` is on by default with a human seat, so
  the replay check (`tools/seat/replay_session.py`) can compare the final
  world. `scripts/play.py` launches a whole session (`running.md`).
- **A fake seat** for zero-cost tests: `--provider fake` with
  `--fake-policy` (the heuristic, fog and fauna policies above).

### 8.7 Measured cost per episode

Cost is judged per episode, from tokens per turn, cache hit rate and turns per
episode, not list price (`running.md`, "Credentials and prices"). In P1, cache reads were
about 80 percent of the cost and output about 3 percent, so context size per
turn is the main lever. Rates (USD per million tokens, Cost Explorer): GPT-5.6
Terra input 2.20, cache read 0.22, cache write 2.75, output 13.20; GPT-5.6
Luna one tenth of that. The GPT-6 rates are provisional (`model_roster.md`).

Measured on 18,000-tick episodes (`p2_phaseB.md`, "Cost per episode,
measured"):

| arm | USD per episode | turns per 1000 ticks | cache hit |
|---|---:|---:|---:|
| Luna, P2 gate arm, two scientists, 40k | 0.73 to 0.80 | 39 to 43 | 0.94 |
| Luna, fogged P1 instrument, 40k | 0.54 to 0.58 | 41 to 43 | 0.955 |
| Luna, fogged P1 instrument, 120k | 1.03 | 39 | 0.983 |
| one Luna seat beside a scripted seat, 40k | 0.31 to 0.39 | | 0.94 |
| Luna at `assigned64`, 40k | 0.28 to 0.31 | 30 | 0.94 |

At 120k, two scientists (`model_roster.md`): GPT-5.6 Luna 1.18, GPT-6 Luna
0.35 to 0.53, GPT-6 Sol 11.3 to 12.0, GPT-5.6 Terra 13.28 (13.30 measured in
P1), Opus 5.5 14.7 to 15.0. Terra at 40k has not been measured: the roster
projects 8.64, and `p4_design.md` section 10 scales that to 11.17 for
full-length episodes. A scientist's model costs about the same per episode at
any team size, so a team's cost scales with its model seats.

### Instrument note, 2026-09-25: same-tick teammate observations

On the paused and assigned clocks the sim answers an advance request before
it runs the ticks, then publishes one observation per scientist per tick.
The runner used to return from a clock step or a dispatch once the calling
scientist's observation of the tick had arrived, polling every 10 ms; the
`wip/ci-slim` merge of 2026-09-25 then gave the other scientists' observations
at most 50 ms more. Neither waited for the whole team. With the machine idle
the gap was a few milliseconds and rarely showed, but under CPU load (CI ran
four sim suites at once) a runner could read a teammate one tick stale or
more, and a command could land on a different tick than a replay of the same
decisions gives it: the replay check (`tools/seat/replay_session.py`) caught
this in CI.

From `wip/ci-settle` (merged 2026-09-25) the wait is deterministic.
`ZmqBridge` tracks the tick the sim reaches once every requested tick has
run, and `wait_for_requested_tick` returns only when every scientist's latest
observation is at that tick or the episode has ended. It has no short
wall-clock cutoff: after a second without progress it asks the control socket
whether the episode ended, and after 10 s it raises, which ends the run as an
`infrastructure_error` in the trace and in RESULT_JSON rather than continue
on a stale view. The setup, the dispatch paths, the clock tools, the
per-agent scheduler and `heuristic_agent`'s synchronous waits all use it.
The realtime clock is unchanged.

Paused-clock and assigned-clock runs before the change (P1, P2, the roster,
the GPT-6 batches and P3 phase B, which was held on the older runner so it
runs on one instrument throughout) could, under CPU load on the machine that
ran them, read a stale teammate. On an unloaded machine the effect was rare
and usually one tick. Runs made between the two merges used the 50 ms bound
and carry the same caveat. No comparison inside a phase mixes the
instruments.

### Instrument note, 2026-09-25: scripted seats on the replay clock

On the latency-replay clock a scripted seat used to be billed its own
measured compute time (a few milliseconds a decision, carried as a fraction
of a tick until it added up), so a replay-clock run with a scripted seat
could depend on machine load. From 2026-09-25 a scripted seat is billed 0
there. Injected-latency draws, which are seeded, still apply to it. Model
seats and human seats are billed as before.

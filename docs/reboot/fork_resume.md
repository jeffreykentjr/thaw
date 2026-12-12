# Fork and resume for model teams

Status: built on branch `arxiv/fork-resume` for experiment E1 of
`paper/arxiv/docs/supplementary_experiments.md` (the fork-and-inject alert
experiment). Free checks pass with the fake provider. No paid run has used it
yet; the launch commands for E1 are at the end of this page.

## What it does

A researcher can take a model-team episode, save it at a chosen tick, and
continue it as several branches. Each branch runs in its own fresh sim
process, and the same model controllers keep acting with their contexts
intact: every scientist's conversation window, rolling summary, compaction
index, replayed reasoning items, pending tool outputs and cache key come back
exactly as they were. A null branch gets no intervention. A treated branch
first sends one typed message in a scientist's name, built by the same
planning code as the models' own `send_message` tool, so the recipient reads
it exactly as it would read a teammate's.

The pieces:

- `tools/baselines/fork_resume.py`: the checkpoint format, the fork trigger,
  the injection and the runner hook.
- `tools/baselines/llm_agent.py`: new options `--checkpoint-dir`,
  `--checkpoint-at-tick`, `--fork-trigger`, `--resume-checkpoint`,
  `--end-tick`, `--inject-alert`, `--inject-alert-to`, `--inject-alert-zone`,
  `--inject-message` and `--inject-receipt` (per-agent architecture only).
- `tools/experiments/run_level_matrix.py`: `--llm-fork-trigger` and
  `--llm-checkpoint-at-tick` make every LLM episode of a block a fork source.
  The command line of every other run is unchanged.
- `tools/experiments/fork_probe.py`: the driver. It runs the sources, starts
  each fork point's branches, reserves and settles spend, checks the
  continuations, computes the readouts and writes the report.
- `tools/experiments/fork_readouts.py`: the checks and readouts, pure
  functions over the files a run leaves.
- `tools/seat/counterfactual_api.py`: `SendThreatAlert` beside `SendNote` for
  the fixed-schedule counterfactual API, with the same wire form as a model's
  threat.

## How a checkpoint is taken

A source is an ordinary per-agent run with `--checkpoint-dir` and either
`--checkpoint-at-tick T` (repeatable) or `--fork-trigger
leviathan-sole-sighting`. The scheduler calls a hook at the top of every loop
iteration, before any wake check, decision or landing. On the first visit of
a fork tick the hook saves:

- the sim's world snapshot (the control socket's `snapshot` request);
- the whole runner state, pickled: every `AgentLoop` with its provider and
  `ContextManager`, the `EpisodeContext`, the `AgentScheduler` (ready,
  thinking, waiting and sleeping scientists, pending decisions with their
  landing ticks), the `FogTracker` memory, inbox and receipts, the threat and
  quarantine watches, the environment's own state (command log, commanded
  targets) and, for the fake provider, the scripted policy with its memory;
- the bridge's observation buffers, since a restored sim publishes nothing
  until it runs a tick;
- `manifest.json`: the tick, the reasons, the trigger event, the source's
  options, the sim binary's hash, the canonical world hash, the hashes of the
  three files, the number of trace lines written so far and the decisions
  made before the fork that land after it.

Objects that belong to a process (the environment, the bridge, the sim
manager, the trace writer, the parsed options, locks) are pickled as named
references and bound to the branch's own objects on load. Everything else in
the graph is saved whole, so no state is left behind by omission. A live
model client is not saved: the branch builds a new one on its first call. An
object the pickler cannot save stops that checkpoint with the path to it in
the message; a failed checkpoint is recorded in the source's `RESULT_JSON`
and the source episode continues. Checkpoints are this runner's own output
and are pickles: never load one from an untrusted source.

To stop on the fork tick exactly, the hook caps each clock advance at the
next checkpoint tick, and at one tick while the trigger is armed. The loop
then visits ticks at which nobody is due, which changes nothing. A test runs
the same seed with and without checkpoints and compares every metrics record
and every trace row.

### The trigger

`leviathan-sole-sighting` fires for a leviathan on the first tick any
scientist's own observation shows it, when exactly one scientist does. A
leviathan first seen by two or more scientists at once never fires, and each
leviathan fires at most once. The event records the sighting scientist, its
teammates, the leviathan's zone and the sighter's remaining bandwidth. This
is stricter than the plan's wording ("the first tick of each stay at which
exactly one scientist sees it and no teammate has an alert about it"): after
a joint first sighting the teammates already know, so a later sole sighting
is not a fork point. On the first sighting tick no alert about the leviathan
can exist yet; the rule keeps an alert guard anyway, counting only alerts
delivered after the leviathan was first seen, so an alert from an earlier
stay in the same zone does not block the next one.

`leviathan-partial-sighting` fires on the same first sighting tick when at
least one scientist does not see the leviathan. The lowest-numbered seer is
the sender, and the scientists who do not see it are the alert's recipients
(`teammates` in the event; `seers` lists the rest). A sole sighting is the
case with one seer. The paid alert experiment added it on 2026-09-29: with
the sole rule, seeds 11 to 13 and 19 gave two fork points in eight leviathan
stays, because the team is often at the outpost together when a leviathan
arrives, so the top-up seeds 21 to 30 use the partial rule. Its fork points
are reported alongside the sole-sighting ones and as a separate subset.

The [pooled alert report](../../rebuttal/runs/arxiv_supp_v1/e1_all/report.md)
contains 22 fork points, of which seven are in the
[sole-sighting subset](../../rebuttal/runs/arxiv_supp_v1/e1_sole/report.md).
True alerts changed recipient uptake by +0.023 with a 95% interval from
-0.015 to +0.061, so movement uptake was not resolved. The pooled repel
contrast was +0.121 [0.030, 0.227]; the reported subgroup comparison does
not establish which scientist caused those extra repels. The survival
contrast was also unresolved.

## How a branch resumes

`--resume-checkpoint DIR` starts a fresh sim with the same config, seed and
tick rate, lets it run its first tick as every episode does, and replaces its
world with the checkpoint's (the sim refuses a snapshot it could not restore
exactly) and the bridge's observation buffers with the saved ones. The
runner then:

1. checks the checkpoint files against their manifest hashes;
2. refuses to start if any instrument option differs from the source's (only
   the trace path, run id, wall and step budgets, seat spend cap, request
   timeouts, AWS profile and region, the fork options, and a switch of
   reasoning replay to `none` may differ), or if the sim binary differs;
3. snapshots the restored sim and requires the same tick and canonical world
   hash as the checkpoint;
4. loads the runner state and refuses if a scientist's freshly built tool
   schema differs from the restored one;
5. plans the injection, if any, and refuses before any model call when it
   fails the tool's checks (for example a sender without the bandwidth); the
   branch then exits with code 3 and outcome `injection_refused`;
6. runs the scheduler from the saved loop position. With `--end-tick E` it
   stops at tick E with outcome `end_tick_reached` and `alive_at_end_tick`.

Decisions already made in the source land in the branch unchanged: a
scientist that was thinking at the fork lands its saved decision on its
saved tick.

### The injected message

`--inject-alert trigger` sends a threat (the `FaunaAlert` payload, kind
`threat`, fauna type `leviathan`) from the trigger's sighting scientist to
each teammate, one message each, about the zone it saw the leviathan in.
`--inject-alert-to` picks the recipients (ids or `all` for one broadcast) and
`--inject-alert-zone` names another zone (the placebo arm). `--inject-message`
sends any `send_message` call, plus its sender, for forks without a trigger.

The plan names the `ThreatAlert` payload, but the models' own threat tool
sends `FaunaAlert` (zone and fauna type), so that is what the branch sends.

The messages go to the sim at the first loop iteration of the fork tick T,
before any decision, so the sim takes them before tick T + 1 runs, as it takes
a landing's commands. They are delivered on T + 1 (plus any delivery delay),
the recipients' inboxes show them, and wake on message wakes a waiting
recipient. The scheduler's timing is untouched: the only difference from a
null branch is the message.

The sender is charged the bandwidth, as it would be for its own message, and
its `available_actions` shows the lower budget. By default
(`--inject-receipt hidden`) the receipts of injected messages are left out of
the sender's render and message counts, so its model never reads that it
sent something it did not send. The hidden receipts are listed in the
branch's `RESULT_JSON` under `fork.hidden_receipts`, with their delivery
status.

## What is guaranteed

Model calls are not deterministic: GPT-6 accepts no temperature, and two
calls with the same input may return different decisions. So the guarantee
is about what happens before a model's resampled decision can act.

- **The world at the fork.** Every branch starts from the source's world at
  tick T, byte for byte in canonical form (checked in the branch before any
  model call).
- **The contexts at the fork.** Every scientist's first model request in a
  null branch has the same input hash as the source's request at the same
  point (the provider hashes the whole wire input: instructions, the saved
  window, reasoning items and the new tool output). The check reports it per
  scientist; with a real model this shows the model saw the same context,
  even though its answer may differ.
- **The world until the first new decision acts.** Until the first command
  decided in the branch lands (a decision made after T), only the sim and
  the decisions saved in the checkpoint act, so a null branch's per-tick
  metrics must equal the source's, and two null branches must equal each
  other, through that landing tick. The check computes that tick per branch
  and fails the fork point on any earlier difference.
- **After that, nothing.** Branches may diverge as soon as a resampled
  decision lands. The check reports the first differing tick without calling
  it a failure; it is the measure of the models' own variance at a fixed
  state, which is why E1 runs three replicates per arm.
- **A treated branch** equals its null branches through T and first differs
  at T + 1 at the earliest.
- **With a deterministic controller** (the fake provider), a null branch
  must reproduce the source to the end: every metrics record, every trace
  row except wall-clock fields, the outcome and the survival tick. This is
  the test that the checkpoint holds all the runner state. It passes in CI.

The per-tick metrics record holds base health, fauna count, routes,
deliveries and each scientist's action, position, energy, exposure and
corruption state; it does not hold node quantities or inventories. Where a
null branch and the source agree on every metrics record and every trace row
(the deterministic check), their worlds agree in everything the controllers
could observe.

Two known limits of the comparison, neither a fork effect: rows written as
the episode ends read the bridge while the terminal message races the last
observation, so the trace comparison stops before the survival tick; and the
source's last metrics record may be missing if its sim exits before flushing,
so metrics are compared over the ticks both logged.

## Readouts

`fork_readouts.branch_readout` stitches the source's metrics and fauna logs
through T to the branch's after T, and reads, for each recipient of the alert
(the sighter's teammates):

- **uptake**: a `move_to` decision toward the alerted zone within
  `--uptake-window` ticks (default 120, P3's `UPTAKE_WINDOW_TICKS`) of the
  delivery tick T + 1. The window starts at the delivery tick in every arm,
  so a null branch gives the base rate at the same state; the tick the
  recipient's model first read the alert is reported beside it;
- **repel start**: a repel started by the recipient within the same window
  (the fauna log's repel starts, else the trace's repel decisions);
- moved and repelled, both.

And for the team, over the branch window (T to T + `--branch-ticks`): repel
starts, whether the leviathan was repelled (a team repel needs three
scientists inside the repel window), energy lost by scientists standing in the
held zone during the stay, scientist-ticks exhausted, whether the sighter's
own model sent a threat about the zone, and survival (alive at the end tick,
and the final outcome of the horizon replicates).

`fork_readouts.paired_analysis` takes T minus N per fork point (arm means over
replicates), with a 95 percent percentile bootstrap over fork points and one
clustered by source episode (10,000 resamples, RNG seed 0). The report gives
it with and without the branches in which the sighter's own model also sent
an alert within the window. Survival uses only the horizon replicates.

## Spend

Each branch reserves its estimate on the spend ledger before it starts,
under the same `--max-spend-usd` cap as the sources, and settles its actual
cost afterwards. The key is
`<batch>:<condition>~<fork>~<arm>~r<replicate>~a<attempt>:seed=<seed>:attempt=<source attempt>`,
so every branch has its own key and a branch never raises another cell's
reservation. When the ledger refuses a reservation, no further branch starts.

A branch's cost counts only its own model calls. A decision restored from the
source has its trace row written in the branch trace too, with the source's
tokens; those rows are left out (the header's `fork.restored_decisions`
lists them), and the branch's `RESULT_JSON` token totals are its own. The
source's totals at the fork are under `fork.source_accounting`. The runner's
budget flags work per branch: `--seat-model-budget-usd` caps each seat's
spend in the branch, and `--wall-timeout` and `--max-steps` apply to the
branch (steps continue the source's count).

The default reservation of a short branch is the condition's episode floor
times `--branch-ticks` over `max_ticks`; a horizon branch reserves the ticks it
has left. `--branch-cost-estimate-usd` overrides the short branch's figure.

## Running it

`fork_probe.py` takes every `run_level_matrix.py` option plus:

| option | meaning |
|---|---|
| `--fork-trigger` | same as `--llm-fork-trigger` |
| `--llm-checkpoint-at-tick T` | fork at fixed ticks (null arm only, no sighter) |
| `--arms` | `none`, `true_alert`, `placebo_alert` (default `true_alert,none`) |
| `--replicates` | branches per arm and fork point (default 3) |
| `--branch-ticks` | a short branch stops this many ticks after the fork (2400) |
| `--horizon-replicates` | the first N replicates of each arm run to the end (1) |
| `--placebo-zone` | the zone the placebo alert names |
| `--uptake-window` | readout window after delivery (120) |
| `--branch-workers` | branches running at once per invocation (8) |
| `--branch-max-attempts` | attempts per branch after an infrastructure error (2) |
| `--from-checkpoints` | branch the checkpoints already in the out-dir, run no source |
| `--analyze-only` | recompute the checks and the report |
| `--combine DIRS` | with `--analyze-only`, pool several out-dirs into one report |

`--dry-run` (the same flag as `--plan-only`) prints the source and branch
commands, the number of fork points and branches and the projected spend, and
starts nothing. With `--llm-provider fake` the whole path runs for free.

The out-dir holds `sources/` (a normal `run_level_matrix` out-dir, checkpoints
under `<condition>/checkpoints/<attempt>/fork_tNNNNNN/`), `branches/<attempt>/
<fork>/<arm>_r<k>/` (trace, log, metrics and fauna log per branch),
`branches.jsonl` (lineage: source run id, fork tick, arm, replicate, snapshot
and runner-state hashes, command, outcome, cost), `fork_points.jsonl` (the
checks), `readouts.jsonl` and `report.json` / `report.md`.

Branches start as soon as their checkpoint is complete, while the source
runs on. That keeps branches close in time to the checkpoint, which matters
if replayed reasoning items refer to stored responses with a limited
lifetime. If a resumed call is refused for that reason, rerun the branches
with `--from-checkpoints --llm-reasoning-replay none` on every arm; the
branch drops the saved reasoning items and records the change in
`fork.reasoning_replay_change`.

A single branch by hand:

```
.venv/bin/python tools/baselines/llm_agent.py <the source's options> \
    --step-log BRANCH.jsonl --run-id BRANCH \
    --resume-checkpoint SRC/checkpoints/<attempt>/fork_t009123 \
    --end-tick 11523 --inject-alert trigger
```

## Tests

- `tools/baselines/test_fork_resume.py`: the trigger, the option checks, the
  pickling rules (named references, locks, a live client dropped, lambdas and
  threads refused with a path), the injection planning and refusals, the
  scheduler hook, and, against the sim with the fake provider: armed and
  unarmed sources identical; the checkpoint contents and a tampered file
  refused; a null branch reproducing the source to the end; two null branches
  identical; a treated branch diverging first at T + 1 with its receipts
  hidden from the sender and the alert in both recipients' inboxes; branch
  spend equal to its own calls; a changed option and an unaffordable
  injection refused.
- `tools/experiments/test_fork_probe.py`: the E1 dry run, the ledger keys,
  the readouts and the check on synthetic data, and the whole probe end to
  end with the fake provider (sources, branches, ledger rows, report,
  resuming without rerunning, and pooling out-dirs).
- `tools/seat/test_replay_session.py`: `SendThreatAlert` through the
  counterfactual API against the sim.

The two new files are in CI's fast tier (each under 15 seconds);
`test_replay_session.py` was already in CI.

## Limitations

- No paid call has gone through the resume path. The fake provider runs the
  real `MantleProvider` with an offline client, so the stateless window,
  compaction, reasoning items and cache telemetry are exercised, but a live
  Bedrock branch (a new client and bearer, replayed reasoning items by id)
  is first seen in the paid pilot. The pilot is one source seed for that
  reason.
- A branch sends the source's prompt cache key, so branches of one fork point
  share a cache prefix with each other and the source. That only changes
  billing, not what the model sees.
- The sender's bandwidth shows the injected message's charge even with the
  receipt hidden.
- The latency-replay clock bills measured wall time, so its branches are not
  deterministic even with the fake provider. The paused clock and the
  matched-cadence clock (`--assigned-latency-ticks`, E1's) are; injected
  latency is deterministic too, since each seat's sampler is saved.
- Supported providers: `mantle` (Bedrock and its openai-compatible endpoint)
  and `fake`. The Converse, LM Studio and Jev providers, the centralized
  architecture and the human seat are refused.
- A checkpoint is valid only for the sim binary that wrote it.
- Only one intervention kind is typed for E1 (a message). Other interventions
  would go through `--inject-message` if they are messages, or need new code.

## E1 launch commands

These follow the plan: `foglev_1x` (P3's A1 messaging arm,
`luna6m_FOGLEV_assigned16_peragentmsgnohintnocond`), GPT-6 Luna at medium
effort on all three seats, the A1 runner flags, sources on seeds 11 to 20,
arms true alert and null, 3 replicates per arm, 2,400-tick branches with one
replicate per arm to the 18,000-tick horizon. Up to two fork points per
source, 20 in all; if fewer than 16 fire, add seeds 21 to 25. All blocks use
the supplementary batch's ledger and its ledger-wide cap.

Before the first paid call: record the owner's authorization in the batch
README (`CONTRIBUTING.md`, "Paid model runs"), build the release sim, and run each
block once with `--dry-run` and once with `--llm-provider fake` into a scratch
out-dir.

```
cargo build --release
export THAW_AWS_PROFILE=bedrock THAW_AWS_REGION=us-east-1 AWS_REGION=us-east-1
E1=(--registration none --family fauna --architecture per-agent --messaging on
    --llm-controllers luna6m --llm-reasoning-effort medium
    --llm-context-budget 40000 --llm-assigned-latency-ticks 16
    --llm-division-hint off --llm-condition-header off
    --conditions luna6m_FOGLEV_assigned16_peragentmsgnohintnocond
    --fork-trigger leviathan-sole-sighting --arms true_alert,none
    --replicates 3 --branch-ticks 2400 --horizon-replicates 1
    --max-spend-usd 210 --spend-ledger rebuttal/runs/arxiv_supp_spend.jsonl
    --episode-cost-estimate-usd 0.3 --max-attempts 4
    --sim-binary target/release/thaw-sim --allow-unpushed)
```

1. Free rehearsal of the pilot (no model calls, no spend):

```
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
  --out-dir rebuttal/runs/arxiv_supp_v1/e1_s11 --batch-id arxiv_supp_v1_e1_s11 \
  --seeds 11 --dry-run
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
  --out-dir /tmp/e1_fake --batch-id e1_fake --seeds 11 \
  --llm-provider fake --llm-fake-policy heuristic-rally-comms --spend-ledger /tmp/e1_fake.jsonl
```

The second command ignores the E1 reasoning effort (the fake provider has
none) and runs an 18,000-tick fake source with its branches in a few minutes.

2. The paid pilot, source seed 11 and its fork points:

```
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
  --out-dir rebuttal/runs/arxiv_supp_v1/e1_s11 --batch-id arxiv_supp_v1_e1_s11 \
  --seeds 11 --branch-workers 6 \
  >> rebuttal/runs/arxiv_supp_v1/e1_s11.log 2>&1
```

Read `e1_s11/report.md` and `fork_points.jsonl` before going on: every fork
point must pass its checks, and each seat's first request after the fork must
match the source's (`first_request_matches_source`). A refused reasoning
replay shows as provider errors in the branch logs; then rerun that block's
branches with `--from-checkpoints --llm-reasoning-replay none` and use that
setting on every later block.

3. Seeds 12 to 20, five invocations of two seeds each, side by side:

```
for S in 12-13 14-15 16-17 18-19 20; do
  .venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
    --out-dir rebuttal/runs/arxiv_supp_v1/e1_s$S --batch-id arxiv_supp_v1_e1_s$S \
    --seeds "$S" --branch-workers 3 \
    >> rebuttal/runs/arxiv_supp_v1/e1_s$S.log 2>&1 &
done
wait
```

`--branch-workers 3` keeps the five blocks near the plan's concurrency: five
sources and at most fifteen branches at once. Raise it only on a larger
machine (P4 ran 24 GPT-6 episodes at once on fedora); the paused clock fails
an episode after 10 seconds without a teammate's observation.

4. Count the fork points (`fork_points.jsonl` in each block). If fewer than
16, add seeds 21 to 25 as one more block (`--seeds 21-25`, out-dir and batch
id `e1_s21-25`).

5. Optional placebo arm P, a false threat naming zone 2 (no leviathan ever
holds it on `foglev_1x`), on the checkpoints already written, block by block:

```
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
  --out-dir rebuttal/runs/arxiv_supp_v1/e1_s11 --batch-id arxiv_supp_v1_e1_s11 \
  --seeds 11 --arms placebo_alert --placebo-zone 2 --horizon-replicates 0 \
  --from-checkpoints --branch-workers 6
```

6. The pooled report:

```
.venv/bin/python tools/experiments/fork_probe.py "${E1[@]}" \
  --out-dir rebuttal/runs/arxiv_supp_v1/e1 --analyze-only \
  --combine rebuttal/runs/arxiv_supp_v1/e1_s11,rebuttal/runs/arxiv_supp_v1/e1_s12-13,rebuttal/runs/arxiv_supp_v1/e1_s14-15,rebuttal/runs/arxiv_supp_v1/e1_s16-17,rebuttal/runs/arxiv_supp_v1/e1_s18-19,rebuttal/runs/arxiv_supp_v1/e1_s20
```

`e1/report.md` gives T minus N for uptake, repel starts, repels, energy lost,
exhausted ticks and survival, with both intervals, with and without the
branches where the sighter alerted on its own. Archive the raw traces and
checkpoints to S3 afterwards (`tools/archive_runs_s3.py`, a new label in
`docs/reboot/run_archive.md`).

The plan's cost (USD 25.8, 33.5 with contingency, about 4 hours of paid wall)
still applies: the sources are ordinary A1 episodes and a branch costs its
own calls only. The reservations are more cautious than that (USD 0.12 per
short branch against the plan's 0.076), so the cap stops a runaway early and
settles to the actual cost afterwards.

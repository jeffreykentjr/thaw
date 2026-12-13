# Running things in parallel

How to run probes and campaigns with `tools/experiments/run_level_matrix.py`
when several runs, or several agents, share one machine. Every command below
runs from the repo root with the project venv (`.venv/bin/python`).

## What the runner guarantees

- **Batch id.** Every row and spend-ledger key carries a batch id. Without
  `--batch-id` the runner uses the id already recorded in the out-dir (the
  `batch_id` file, or `manifest.json` for older runs), else
  `<out-dir name>-<UTC timestamp>`. Two unrelated probes therefore never share
  ledger keys, and a resume keeps its id. Paper campaigns pass their registered
  id explicitly. An explicit id that disagrees with the one recorded in the
  out-dir is refused: start a new out-dir instead.
- **Clean tree.** The launch still refuses uncommitted source changes, but run
  output does not count: anything under `rebuttal/runs/`, the run's own
  `--out-dir` and its `--spend-ledger` may be untracked or modified. The
  manifest's `git.ignored_status` lists what was dirty.
- **Sim binary.** `--sim-binary PATH` picks the thaw-sim for the runner and
  every child (it sets `THAW_SIM_BINARY`). Without it the runner uses
  `THAW_SIM_BINARY`, else `target/release`, else `target/debug` (the rule in
  `openreward/sim_manager.select_thaw_sim_binary`, which every launcher uses;
  a debug build is picked only when there is no release build, with a
  warning).
  The manifest records the path and sha256 (`runtime`) and how it was chosen
  and its build profile (`simulator_selection`). A debug build under paid LLM
  cells prints a warning. Pass `--sim-binary target/release/thaw-sim` for
  anything paid.
- **Shared out-dir.** `manifest.json`, `run_status.json` and `SHA256SUMS` are
  written under an out-dir lock. `manifest.json` is the union over every
  invocation: `conditions` and `levels` are merged, `invocations` lists each
  one (its conditions, command, pid and its copy under `manifests/`), and
  `invocations_differ` names any instrument field that changed between
  invocations. `run_status.json` keeps the latest ending per condition, so one
  runner finishing does not hide another's spend-cap stop.
- **One runner per condition.** A condition and seed is locked while it runs.
  A second runner that reaches the same condition and seed, or a paid key
  reserved by a live runner, stops the second runner with exit 2 and a
  message. Split work by `--conditions`.

## A free scripted probe

Scripted controllers cost nothing and need no registration flags. On a branch
with no upstream, add `--allow-unpushed`.

```
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/probe_heuristic_l0 \
  --conditions heuristic_L0_k8,dp_replay_L0_k1 --seeds 1-3 \
  --scripted-workers 2 \
  --sim-binary target/release/thaw-sim --allow-unpushed
```

`--plan-only` prints the cells and the batch id without running anything or
creating the out-dir. The fake LLM provider runs the whole LLM loop (real sim,
trace, summary, ledger) for USD 0. A full fake episode takes tens of minutes
(tens of thousands of turns on L0), so cap the turns for a smoke check; the capped
episode ends as `action_budget_exhausted`:

```
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/probe_fake_terra \
  --conditions terra_L0_paused --seeds 1 --llm-provider fake \
  --llm-max-steps 300 \
  --sim-binary target/release/thaw-sim --allow-unpushed
```

## A paid probe with a cap

`--registration none` marks the run as a probe: the paper preregistration
check is skipped and recorded as skipped (`registration: none`,
`prereg_check: skipped`, `prereg: null` in the manifest), so the run cannot be
mistaken for paper evidence. Each paid condition needs a cost floor for the
pre-launch spend gate. Under `none` it is the largest measured episode cost of
that condition found in this out-dir's `summary.jsonl`, the ledger's settled
rows, and any `--cost-reference` run dir or summary. With none of those, pass
`--episode-cost-estimate-usd`, or the launch is refused with the list of
unpriced conditions.

```
THAW_AWS_PROFILE=<profile> .venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/probe_luna_e133 \
  --registration none \
  --family econ --conditions luna_E133B50_paused --seeds 1-2 \
  --max-spend-usd 10 --spend-ledger rebuttal/runs/reboot_spend.jsonl \
  --cost-reference rebuttal/runs/reboot_p0_fairness_v1 \
  --sim-binary target/release/thaw-sim --allow-unpushed
```

`--max-spend-usd` with a shared `--spend-ledger` is the hard cap across every
run that uses that ledger, counting spend already settled in it. It is not a cap
per batch. When you split one batch into several parallel runners on one ledger,
give every runner the same cap: the ledger's spend so far plus the whole batch's
budget. Per-block caps that sum to the budget make the later blocks refuse their
launches. `tools/experiments/spend_ledger.py <ledger> open` lists open
reservations, and `release --dead` releases those left by a runner that is gone. A paid launch (provider `mantle`, `converse` or
`jev` with at least one LLM episode) with no `--max-spend-usd` is refused
before anything starts. To run one uncapped on purpose, pass `--no-spend-cap`;
the manifest then records `spend_cap_usd: null`. Passing both flags is
refused. `--plan-only`, the `fake` and `local` providers and scripted-only
runs need neither flag. The default `--registration paper` keeps the old
behavior: the code must match the preregistration (or pass
`--allow-prereg-divergence`, which runs the check and records the
divergences), and conditions the preregistration does not price need
`--episode-cost-estimate-usd`.

## Paid reboot batches: the conventions in use

Recorded 2026-09-25 from the P2 phase B batch
(`rebuttal/runs/reboot_p2_phaseB_v1/`, its `README.md` and `launch_block.sh`)
and the specs it cites.

- **Authorization first.** The owner's authorization is recorded in the
  batch's README before the first paid call (`CONTRIBUTING.md`, "Paid model runs").
  Every command is checked with `--plan-only` and the fake provider first.
- **One ledger per phase, one cap across it.** P2 phase B used
  `rebuttal/runs/reboot_p2_spend.jsonl` with `--max-spend-usd 300`, the whole
  P2 envelope, on every runner and probe; the per-batch caps of the spec were
  replaced by that one ledger-wide cap (`p2_design.md` Amendment 1, item 9).
  Spend already settled counts against it (30.06 USD from the roster work).
  Before each block the projected spend of the rest of the plan is checked
  against the cap, and if it would exceed it, cells are dropped in a declared
  reverse priority and the drop is recorded. The cap is never raised. P3 and
  P4 name their own ledgers (`reboot_p3_spend.jsonl`, `reboot_p4_spend.jsonl`;
  `p3_design.md` section 10, `p4_design.md` section 10).
- **One out-dir per block** under the batch directory, with its own batch id
  (`<batch>_<block>`), `--registration none`, and the launch script committed
  beside the records.
- **The instrument flags** (`agents.md` section 8), passed explicitly because
  the code defaults keep the older instrument: `--architecture per-agent`,
  `--llm-controllers luna` (or `terra`, or a Converse label),
  `--llm-context-budget 40000`, `--llm-assigned-latency-ticks 16`,
  `--llm-division-hint off` on gate arms, `--messaging on` where the arm has
  the channel, and, from P3 on, `--llm-condition-header off` (cell suffix
  `nocond`; `p2_design.md` Amendment 3). The code default of the header is
  `on` so that recorded runs replay unchanged; a new phase passes `off`.
- **Cost floor.** `--episode-cost-estimate-usd` is set from measured episodes
  (`agents.md` section 8.7), or taken from `--cost-reference` or the ledger.
- **Provider failures.** Mantle and Converse attempts sometimes fail
  (`provider_failure`). The Converse provider retries timeouts, connection
  faults and transient 5xx itself (`model_roster.md`); a failed attempt is
  billed, and rerunning the same command resumes it, with `--max-attempts`
  raised if needed (the GPT-6 bridges used 4).
- **Release binary** (`--sim-binary target/release/thaw-sim`) for anything
  paid.
- **Long jobs run detached** (`nohup`), with one waiter per batch and no
  polling shells. The agent that launches such a job reports how to check
  it and ends its turn.

An example block in that shape, the P3 member at the gate arm with the header
off (the cap is the ledger-wide cap of the phase; check the cell list with
`--plan-only` and the fake provider first):

```
THAW_AWS_PROFILE=<profile> THAW_AWS_REGION=us-east-2 AWS_REGION=us-east-2 \
.venv/bin/python tools/experiments/run_level_matrix.py \
  --out-dir rebuttal/runs/<batch>/<block> --batch-id <batch>_<block> \
  --registration none --family fauna --architecture per-agent \
  --llm-controllers luna --llm-context-budget 40000 \
  --llm-assigned-latency-ticks 16 --llm-division-hint off \
  --llm-condition-header off \
  --conditions luna_LEV_assigned16_peragentnohintnocond --seeds 1-10 \
  --max-spend-usd <phase cap> --spend-ledger rebuttal/runs/<phase ledger> \
  --episode-cost-estimate-usd <floor> \
  --sim-binary target/release/thaw-sim --allow-unpushed
```

## The human seat launcher and the replay check

- `scripts/play.py` (`tools/seat/play.py`) runs one human seat session: the
  runner with `--human-seat` and `--condition-header off`, its sim, the
  spectator recorder, `thaw-bridge` with fresh seat and observer tokens, and
  the viewer (the web bundle by default, `--viewer native` for the native
  one). Every port is assigned by the OS, so sessions do not collide with
  other sims on the machine. The defaults are the first playable:
  `fog_r60_1x`, seed 1, `assigned16`, messaging and wake on message on, seat
  0, one `heuristic-comms` teammate. `--teammate model` runs a fake-provider
  model teammate at USD 0; a paid teammate is refused until the owner
  authorizes one (`human_seat_design.md` section 19). `--headless` plays the
  seat with the seat bot, as CI does.
- The session record goes to `target/sessions/<session>/` (mode 0700, not
  committed): manifest, trace, `seat_io.jsonl`, metrics, the `.thawrec`
  recording, `replay.txt` and `summary.md`.
- `tools/seat/replay_session.py TRACE [--result LOG] [--metrics BIN]`
  replays any per-agent or centralized trace in a fresh paused sim, landing
  every command at its recorded tick, and compares each result, the score
  hash, the final snapshot hash and the metrics hash. Seven recorded paid
  traces from P0 and P1 replay exactly (`human_seat_design.md` section 17).

## Conditions in parallel

Either give each runner its own out-dir, or point several runners at one
out-dir with disjoint `--conditions` and otherwise identical flags. They share
the batch id, `summary.jsonl`, the merged manifest and the ledger cap.

```
for c in luna_E133B50_paused luna_E133B50_paused_peragent; do
  .venv/bin/python tools/experiments/run_level_matrix.py \
    --out-dir rebuttal/runs/probe_e133 --registration none \
    --family econ --architecture centralized,per-agent \
    --conditions "$c" --seeds 1-4 \
    --max-spend-usd 20 --spend-ledger rebuttal/runs/reboot_spend.jsonl \
    --episode-cost-estimate-usd 1.5 \
    --sim-binary target/release/thaw-sim --allow-unpushed \
    > "rebuttal/runs/probe_e133_$c.log" 2>&1 &
done
wait
```

Within one runner, `--llm-workers N` runs the LLM conditions of a seed
concurrently (seed-major order is kept) and `--scripted-workers N` does the
same for scripted conditions.

## Resuming

Rerun the same command. Settled (condition, seed) pairs are skipped, infra
failures are retried up to `--max-attempts`, and the batch id comes from the
out-dir.

A runner that was killed can leave an open ledger reservation. The resume
handles it:

- If the reservation's runner is gone (same host, dead pid) and its
  controller is no longer running, the attempt is recorded as an interrupted
  `infrastructure_failure`, the reservation is settled at the cost of the
  attempt's partial trace, and the next attempt launches under a new key. If
  that uses up the attempts, raise `--max-attempts`.
- If the controller of the killed attempt is still running (controllers run
  in their own session, so killing the runner does not stop them), the resume
  stops and prints its pid.
  Stop it with `kill -TERM -<pid>` and rerun.
- Reservations the runner cannot check (written by an older runner, or on
  another host) stop the resume with the command to release them. List and
  release them with:

```
.venv/bin/python tools/experiments/spend_ledger.py rebuttal/runs/reboot_spend.jsonl open
.venv/bin/python tools/experiments/spend_ledger.py rebuttal/runs/reboot_spend.jsonl release '<key>'
.venv/bin/python tools/experiments/spend_ledger.py rebuttal/runs/reboot_spend.jsonl release --dead
```

A released reservation still counts against the cap until a runner resuming
that out-dir settles it.

## After a paid batch

1. Commit the small records (README, summaries, manifests, analysis) with
   `git add -f`.
2. Archive what git does not hold (traces, logs) to S3:
   `AWS_PROFILE=AdminAccess-ACCOUNT_ID python3 tools/archive_runs_s3.py <checkout> <label>`,
   and add a row to `run_archive.md`.
3. Check the CI run after pushing (`CONTRIBUTING.md`, "CI must stay green").

## Setting up another machine

Everything needed is in git or in the S3 run archive; nothing lives only on
one machine.

```
git clone git@github.com:jeffreykentjr/thaw.git && cd thaw
git config core.hooksPath .cargo-husky/hooks
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cargo build --release --workspace
(cd thaw-viewer && cargo build --release)          # for the viewer and play
.venv/bin/python tools/smoke_test.py
```

Then check the build matches: every reference in `docs/reboot/witness/` should
pass with the release binary (`CONTRIBUTING.md`, "Determinism"). Model traces and
logs that git does not hold are fetched from S3 as `run_archive.md` describes.

The full fauna reference includes 18,000-tick episodes and is a local check:

```
.venv/bin/python tools/engine/witness.py --check docs/reboot/witness/p3_fauna.json \
    --conditions stkm2_1x --sim-binary target/release/thaw-sim
```

CI instead checks a 657-tick stalker episode with its own recorded metrics,
score, and two fauna-containing snapshots. It does not replace the full
episode's local evidence.

## Offline process recovery checks

Run the frontier runner's offline suite with the repository environment:

```
.venv/bin/python -m pytest -q tools/rebuttal/test_frontier_runner.py
```

The descendant recovery fixtures explicitly model an exited leader. Their
fake PID must not read a coincident real process in `/proc`: that caused three
failures on a hosted runner and on the local machine. The selective missing
stat fixture leaves the journal reads and descendant identity assertions
intact. The resume fixture uses the same interpreter stand-in for simulator
provenance during manifest creation and execution, so it needs no compiled
release simulator.

On October 6, all 39 tests and 18 subtests passed after these fixture repairs.
A bounded control supplying an unrelated process at the fake PID makes the
three original tests fail; the repaired tests pass without reading that
process. Existing live supervisor and cleanup tests still run. Production
runner code, process identity checks, and historical run records are unchanged.

## Credentials and prices

Only profile names are recorded here; the credentials themselves stay in each
machine's AWS configuration.

- **Paid runs:** `THAW_AWS_PROFILE=bedrock`. GPT-5.6 runs on Mantle
  in us-east-2; GPT-6 runs on Mantle in us-east-1 through the `luna6m` and
  `solm` controllers.
- **Prices, Cost Explorer and S3:** the admin SSO profile,
  `AWS_PROFILE=AdminAccess-ACCOUNT_ID`, after `aws sso login`.
- **Model costs** are judged by measured cost per episode (tokens per turn by
  type, cache hit rate, reasoning tokens and turns per episode), not list
  price alone. The AWS Pricing API (admin SSO profile, service code
  `AmazonBedrockFoundationModels`) lists the Anthropic models. OpenAI models
  are not in that API, so check them against Cost Explorer after a smoke run.

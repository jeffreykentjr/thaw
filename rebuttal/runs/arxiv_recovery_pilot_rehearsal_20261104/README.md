# Recovery campaign launcher rehearsal

This is a zero-cost integration rehearsal, not a model result or a complete
mission evaluation. The first attempt selected `luna6`, the global Converse
model ID, while supplying the regional Mantle Luna delay pool. Both sampled
cells failed before simulator startup because the pool and model identities
differed; the two measured cells reached their deliberately short eight-step
limit. The matrix process returned zero despite the recorded infrastructure
failures, so its exit status alone is not an acceptance check. The original
local outputs remain in `target/flood-runner-luna`.

The intended historical source uses the regional `luna6m` controller and the
matching `openai.gpt-6-luna` pool, not the global `luna6` controller. Sol's
regional counterpart is `solm`. The runner now checks the selected recovery
cells against the full pool schema, model and architecture before launching any
cell. A mismatch stops the run without model calls or an output directory.

The corrected regional short attempts exercised both worlds and both clock
arms for Luna and Sol. All eight prompts had the same SHA-256, and each arm
used its matching regional pool. These attempts stopped after eight decisions
and are censored, so they are only a wiring check. No model calls were made.

The first full-length fake attempts reached tick 600 with legitimate scenario
outcome `partial`, but the endurance-only matrix rejected that outcome before
writing summary rows. Their unaccepted logs remain in
`target/flood-runner-lunafull` and `target/flood-runner-solfull`. The matrix now
preserves scenario `partial` and `timeout` outcomes for this family, carries
the scenario criteria, and marks missing or contradictory terminal evidence
as an infrastructure failure. Historical endurance outcome handling is
unchanged. The full rehearsal must be repeated and replayed before acceptance.

The corrected launcher was then exercised through all eight full-horizon
cells at seed 42: regional Luna and Sol, flood and no-flood worlds, and
measured and sampled clocks. A fixed fake script issued one legal move and
then observed; all eight ended at tick 600 with `partial` and an unmet
HeatCell criterion. Their system-prompt hashes matched, clock diagnostics
reconciled, and fresh replay matched each actual move, terminal score and all
600 metric records. Fake cost was zero. These are active launcher checks, not
model or task-performance results. An earlier full round-robin check also
replayed, but issued no world commands and is not the action-path evidence.

The measured clock used a synthetic 500 ms per fake response; the sampled
clock drew from the frozen per-model, per-agent source pool. For each model,
run the matrix with `--family flood_recovery --llm-provider fake`, its regional
controller (`luna6m` or `solm`), its matching `--llm-injected-latency-file`,
`--architecture per-agent --llm-replay-rates 8 --llm-flood-rules off
--llm-condition-header off --llm-world-details --llm-world-geometry
--llm-reasoning-effort medium --seeds 42 --llm-max-steps 0
--fake-latency-ms 500 --llm-fake-policy scripted:/path/to/script.json
--registration none`. Select only the four measured and injected condition IDs
for the two worlds; the script observes, moves to zone 4 once, then observes
until terminal. Use a matching simulator and preserve the source pool. The
local runs and replay reports are under `target/flood-runner-lunaactive`,
`target/flood-runner-solactive` and `target/recovery-pilot-active-replays`.

The active runner traces also match the earlier scripted screen's system
prompt and tool schema hashes, conversation and cache modes, reasoning replay,
architecture, and agent count for both regional models. The screen used
sampled timing; this input comparison does not establish a measured-clock
scripted gate or a model result.

An additional seed-42 fake rehearsal enabled the proposed 1 USD per-seat
request allowance, usage settlement and SDK request capture for all eight
cells. The four Luna-labeled cells reached tick 600 with `partial`; all four
Sol-labeled cells were censored by the allowance, at tick 210 in both measured
cells and ticks 497 and 507 in the sampled cells. The recovery analyzer reports
the latter as unknown outcomes, with success bounds of zero to one, rather
than losses. The inputs and fake token usage are synthetic, so this is neither
a model result nor a forecast of real cost. It does show that this guard can
prevent the proposed design from reaching its horizon. The local outputs are
under `target/flood-runner-lunaguarded` and `target/flood-runner-solguarded`;
the analysis is `target/recovery-guard-analysis-fake.json`. Replay reproduced
the four terminal scores and metrics and the four stopped snapshots and metrics
using the same debug simulator. No hosted calls were made.

# Public-evidence quarantine detector

The scripted detector uses station observations to decide whether a teammate
should be quarantined. A missing buffer increase or unusual drain can be useful
evidence, but does not always identify a particular scientist.

The quiet-deposit detector now leaves a deficit unattributed when more than one
scientist deposited into the same subsystem between the observations bracketing
the deposits. A pending quarantine does not remove a scientist from consideration
when more than one unquarantined scientist has been at the station during excess
drain, including a scientist who arrived or departed during the window. The
drain cue also leaves that case unattributed. For a nearly full
buffer, the quiet-deposit cue uses the space available at the earlier observation
as its conservative bound; later drain does not prove a deposit fit before it
was capped. These changes avoid accusing a specific teammate on those ambiguous
observations. They can delay or prevent a detection.

For a separate fake-provider seat, the detector now reads teammate station
locations from that seat's current rendered team view. It treats a missing,
stale or different seat's view as unknown instead of inferring station
occupancy from a wire position near the end of a route. Before this change, a
2400-decision probe found 20 route-boundary disagreements in 4734 teammate
comparisons. A subsequent 1000-decision probe matched the rendered station
state in all 1992 applicable detector checks. The fake controller still uses
other live wire fields, so this is not complete model-input parity.

The remaining cues are scripted heuristics, not a proof that a hidden state is
identifiable. In particular, the drain cue depends on its configured drain and
thaw assumptions and on the positions visible to the policy. New calibrated
tasks need observation-only witnesses and ambiguous controls at the actual
controller observation cadence. The earlier fixed-cadence detector screen and
its historical source are unchanged; its result does not validate this revised
policy or admit model confirmation.

## Observation-only reference candidate

`surface-quarantine-detect` and `surface-quarantine-blind` are three-seat
scripted references that read only rendered tool results and instructions, not
the environment or its wire feed. Each seat supplies its assigned subsystem;
one backup can assist a threatened subsystem when its own buffer is safe. The
detector files a quarantine only after a station-log record identifies a
specific deposit that lowered or failed to raise a non-full buffer. The blind
reference uses the same supply policy and does not file. This detector requires
the full station log; a deposits-only log does not identify the effect.

An eight-episode development sample used seed 7302, sampler seed 17302, the
`corrm3_1x` and `corrm3null_1x` worlds, and the two historical separate-seat
delay pools. On each pool the clean detector and blind teams and the corrupted
detector team reached 18000 ticks. The corrupted blind team lost at tick 10002
with the Luna pool and tick 11629 with the Sol pool. In both detector runs the
quarantine followed a visible spoiled deposit and targeted the corrupted
scientist during sabotage; the clean controls had no quarantines. Prompts and
initial views matched within each four-arm pool, sampled clock checks passed, and
all eight recorded schedules reproduced their terminal scores. A separate process
reconstructed all 31680 scripted decisions with the same policy from the saved
instructions and tool outputs. No model calls were made. This one-seed sample
is not a calibration gate or model result, and
the Sol timing source is allowance-censored. The controller retains memory of
observations across compaction; model-memory parity and additional seeds remain
to be tested.

The local sample is at `target/surface-quarantine-fresh-20261103/` in the main
checkout, including the probe command and replay logs. Its runner uses the same
command and pools shown below, with seed 7302, sampler seed 17302,
`--world-details`, the full-log member or null twin, and the two surface policy
names above.

The focused tests in `tools/baselines/test_corruption_policy.py` cover ambiguous
depositors, a capped clean deposit, multiple station occupants and a pending
quarantine, alongside the unambiguous detection cases. Full simulator tests for
the quiet member and assimilation are local-only.

## Sampled-delay development check

One exploratory seed (7101) ran with three separate scripted seats, the quiet
corruption condition and its clean twin, and the two historical per-seat delay
pools before the seat-location correction above. Each row is one episode, not
an estimated success rate. The detector
quarantined the corrupted scientist during sabotage in both member episodes;
neither clean twin produced a quarantine.

| Delay source | World | Detector survival ticks | Blind survival ticks |
| --- | --- | ---: | ---: |
| Luna sample | Corrupted | 14618 | 10756 |
| Luna sample | Clean | 16162 | 16162 |
| Sol sample | Corrupted | 15756 | 10357 |
| Sol sample | Clean | 18000 | 18000 |

The horizon is 18000 ticks. Both clean Luna-sample episodes lost before the
horizon, so this is not a holding baseline for a new experiment. The sampled
clock draws and eight terminal score replays passed their existing checks. The
scripted controller reads the seat's latest bridge observation; matching its
inputs to the model's previous tool response has not been established. This is
not a model result, an identifiability witness, or a passed calibration gate.
The Sol source is an allowance-censored prefix. No model calls were made.

An instrumented 600-decision Luna-sample run compared the live bridge view to
the last tool result. All 591 decisions with a prior structured tool result
matched on tick, station log and subsystem buffer values; nine had no such
result in the current request. The run stopped at tick 2850, before corruption
onset, and did not compare teammate positions or every input field. It is a
partial parity check, not proof of identical model and reference information.

A second development probe used fresh seed 7102 and sampler seed 17102, with
each base subsystem drain reduced by 5% in both worlds. The clean detector and
blind teams reached the horizon under both pools. On the corrupted world the
detector and blind teams survived 18000 and 13486 ticks with the Luna pool, and
16564 and 13236 ticks with the Sol pool. This is a single-seed design probe, not
the allowed calibration sweep or evidence of a reliable holding rate. All eight
sampled clock checks and terminal score replays passed. Its
generated matched configs and traces are in
`target/quarantine-sampled-tuning-20261103/` on the development machine. Other
settings match the command below, with the new seed, sampler seed and generated
config path.

The source is the version merged on 2026-11-03 with the detector fix. The local
binary has SHA-256 `ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`;
it is also in the quake-repair archive. The eight traces, corruption logs and
score replays are under `target/quarantine-sampled-probe-20261103/` on the
development machine. For example, this runs the Luna detector member from the
repository root, with fresh output in a temporary directory:

```sh
out=$(mktemp -d)
THAW_SIM_BINARY=target/quake-action-correctness/debug/thaw-sim \
THAW_SIM_EXTRA_ARGS="--corruption-log $out/corruption.jsonl" \
.venv/bin/python tools/baselines/llm_agent.py --provider fake \
  --model openai.gpt-6-luna --config corrm3quiet_1x --seed 7101 \
  --synchronous --no-realtime --sync-tool-mode nonblocking --architecture per-agent \
  --fake-policy heuristic-detector2 --fake-latency-ms 0 --condition-header off \
  --max-steps 20000 --max-steps-scope team --mantle-conversation-mode stateless \
  --mantle-cache-mode explicit --mantle-context-budget 120000 \
  --mantle-summary-max-output-tokens 4000 --max-output-tokens 1024 \
  --reasoning-effort medium --latency-replay-rate 8 --sample-model-latency-only \
  --injected-latency-file rebuttal/runs/arxiv_clock_source_context_v3/revalidation/luna6m_E133B50_replay_f1_peragentnocond.pool.json \
  --injected-latency-seed 17101 --final-snapshot on --step-log "$out/trace.jsonl" \
  --condition-id q --run-id free-observed-delay/q
```

The blind arm uses `heuristic-blind`; the clean arm uses
`corrm3quietnull_1x`. The Sol cells replace the model with `openai.gpt-6-sol`
and the pool with `rebuttal/runs/arxiv_clock_source_sol_coverage_v1/solm_E133B50_replay_f1_peragentnocond/latency_pool.json`.

## Earlier-reserve development check

A local observation-only variant let a safe backup help an urgent lane sooner.
Using the Luna timing sample, it reached 18000 ticks on both the corrupted and
clean worlds for seed 7501, where the earlier detector team lost at tick 16000.
On corrupted seed 7505 it instead lost at tick 10685 without identifying the
corrupted scientist, compared with detection and loss at tick 16731 before the
change. In that variant the scientist reached assimilation without a spoiled
deposit appearing as a public cue. The check was stopped after these three
episodes, so its clean 7505 and both 7506 episodes are incomplete or unrun.
This is a failed development variant, not a calibrated comparison, and the
change was discarded. It made no model calls. Its command, source change,
input hashes, traces and replays are retained in the private run archive under
`surface-quarantine-20261103/development/quarantine-resilience/`.

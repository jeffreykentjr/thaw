# Proposed model pilot for flood recovery

This is a free planning record. It does not authorize model calls or admit a
model confirmation run. The objective is a small feasibility pilot of whether
a model can notice a refused waypoint and complete the existing same-vent
supply mission. It is not powered to rank models or architectures.

## Cells and readouts

Use regional Mantle GPT-6 Luna (`luna6m`) and GPT-6 Sol (`solm`), medium
reasoning, one scientist per episode,
with the current world-detail and geometry tools. For each model use five new
paired seeds, 7401 through 7405, the flood and matched no-flood worlds, and
both a measured clock and a sampled clock: 40 episodes. Charge eight ticks per
second in both clocks. Sample from the frozen model-specific per-agent pools
used by the scripted screen, with independent recorded draws. Run matched
scripted recovery, fixed and passive controls on the same seeds and timing
conditions before the model cells. Treat the model task as ordinary mission
completion, without telling it the flood schedule or supplying the recovery
policy.

Record mission success, failed moves, later commands, the public observation
preceding each recovery, delivery, billed and landed command counts, command
and observation gaps, actual team tokens and dollars, retries and compaction.
Preserve realized latency traces and replay the actual command schedule and
terminal score. A measured-clock result must be paired with its sampled-clock
control. This one-scientist task is not a commander-versus-team comparison.
Report individual cells and paired outcomes; five seeds cannot support a
precise success rate or a model ranking. A model that never reaches terminal
state, exhausts its allowance or loses a response is censored or invalid as
appropriate, not silently counted as a win, loss or replacement episode.

## Cost and launch prerequisites

A possible launch envelope is 40 USD of additional spend, with a 1 USD
per-seat conservative request allowance and the existing shared ledger. The
allowance reserves for each request before sending and retains unknown usage;
it is modeled accounting, not an invoice cap. The separate seat-cost guard
can be crossed by one completed request and is not the hard allowance. The
cumulative ledger cap must include all settled charges and outstanding holds.
This is a proposed hard ceiling, not a forecast or existing authorization. The
historical Sol separate-controller source cost 26.48 USD for a censored
7,632-tick prefix, and Luna's comparable source cost 2.25 USD for a full
18,000-tick episode. Neither is a reliable cost estimate for this shorter task.
A [free guard rehearsal](../../rebuttal/runs/arxiv_recovery_pilot_rehearsal_20261104/README.md)
stopped all four Sol-labeled fake cells before the mission horizon. Synthetic
usage is not a real cost forecast, but the proposed guard has not established
adequate coverage. Revise the cost and stop plan using relevant measured
evidence before requesting authorization; do not treat these censored cells as
failures or silently replace them.

On November 4, the shared ledger's committed amount including the unrelated
1.50 USD open hold was 65.0075575585 USD. If unchanged, a 40 USD incremental
envelope would mean a cumulative `--max-spend-usd 105.0075575585`, not 40.
Recompute it immediately before any launch; this snapshot is not an
allocation. Plan-only checks using a 1 USD per-episode reservation floor and
`--llm-request-allowance-usd 1 --llm-settle-request-usage
--llm-capture-sdk-requests` enumerated exactly twenty episodes per regional
model, with no paused cells and no provider requests. The paid binary must be a validated release build. The
[release-build compatibility repeat](../../rebuttal/runs/arxiv_recovery_pilot_controls_20261104/RELEASE.md)
passed on the same control seeds; the exact release binary must be preserved.

The matrix launcher now exposes both exact episode configs as the
`flood_recovery` family and requires matched prompt settings. Before
requesting authorization, verify that each model uses its own frozen pool with
matched seeds. A [free launcher rehearsal](../../rebuttal/runs/arxiv_recovery_pilot_rehearsal_20261104/README.md)
found that the global Converse IDs do not match those regional timing pools;
the runner now rejects mismatched pools before launch. The matrix launcher
adds a paused arm by default and accepts
one injected pool per invocation: explicitly select only the measured and
sampled conditions, and run the two model-specific pools in separate
invocations. Pass `--llm-flood-rules off` and `--llm-condition-header off`
for both worlds, matching the scripted calibration. The previous automatic
flood hint selects different prompts for flood and no-flood configs. A plan-only check and an eight-cell full fake-provider rehearsal now pass
the launcher and replay path. Its prompt and tool-schema hashes match the
scripted screen for both models. The [pilot-seed scripted controls](../../rebuttal/runs/arxiv_recovery_pilot_controls_20261104/RESULTS.md)
passed under both sampled pools and a synthetic measured clock; their prompt
and tool hashes match the launcher rehearsal. A change to the task brief or
other input contract requires a new matched calibration before a model pilot. Freeze per-cell request
allowances and conservative reservation floors from measured evidence, resolve
any ledger holds, and specify the batch ID, source identities, launch commands,
archive location and stop rules. Keep the 40 USD envelope independent of the
older 100 USD timing-source authorization.

A separate exploratory commander-versus-separate bridge would use the same two
models, two-scientist weather-on and weather-off worlds, five paired seeds
7501 through 7505, both architectures, measured and matched sampled clocks,
and both practical and controlled-opportunity schedules: 160 episodes. Use
full vision and no messaging, and report total team tokens, dollars and actual
command opportunities in both schedules. The controlled schedule must define
and enforce a shared opportunity budget; matching nominal delays alone does
not equalize realized commands. Five seeds cannot support an architecture
ranking. Record a budget and explicit model authorization separately after a
current-instruction scripted bridge and a no-cost runner rehearsal pass. The
prior Sol sources cost 13.70 USD for the censored commander prefix and 26.48
USD for the censored separate-team prefix; neither provides a reliable cost
forecast or establishes a sufficiently long Sol latency pool. This longer
bridge must not be launched under the proposed 40 USD recovery envelope.
The earlier weather bridge is scripted and used historical inputs; it is not a
model architecture result.

# Reader bake-off (2026-09-10)

Twelve pilot digests stratified over model x arm x outcome (pilot_units.txt),
read by three Bedrock Claude models under one prompt (codebook + rubric +
record schema, cached system block, no temperature). Scored against the
lead's reference codings of four units (reference_codings.json, written from
the digests before any reader output was inspected) and the validator
(quotes must be verbatim digest substrings; every code needs evidence).

## First finding: Bedrock defaults burn the output budget on reasoning

Opus 5 and Sonnet 5 both returned zero or truncated text at maxTokens 8000:
every output token went to reasoning blocks (Converse returns them as
non-text content). Opus 4.8 did not. Fix: `additionalModelRequestFields
{"thinking": {"type": "disabled"}}` (reader flag `--thinking disabled`) and
`--max-tokens 12000`. The failed calls cost USD 9.65 and are in the ledger.
`temperature` is rejected as deprecated by all three models.

## Scores (successful runs; recall against 37 core reference codes over 4 units; rubric verdicts against 31 lead verdicts)

| reader | units | core recall | must-not violations | rubric agree | validation problems | codes/unit | metric ideas/unit | out tokens/call | wall p50 | USD/call (cache warm) |
|---|---|---|---|---|---|---|---|---|---|---|
| Opus 5 (thinking disabled) | 12 | 34/37 | 1 | 29/31 | 0 | 18.8 | 4.1 | 8700 | 92 s | 0.96 |
| Opus 4.8 | 12 | 29/37 | 0 | 27/31 | 1 | 14.4 | 2.3 | 5100 | 54 s | 0.71 |
| Sonnet 5 (thinking disabled) | 12 | 25/37 | 1 | 28/31 | 2 | 12.3 | 2.1 | 4900 | 41 s | 0.14 |

Opus 5 reads best: it found every core code on the terra 16 Hz loss and the
Nemotron loss and missed only two subtle ones (the flood-wait decision being
a mechanics misbelief; the pre-emptive/reactive distinction on luna). Its one
must-not violation was assigning both STRAT.batch1 and STRAT.batch4 to a unit
whose trips decayed from four slots to one, which the codebook's modal rule
forbids but which is a defensible reading. Sonnet 5 misses mostly threshold
codes the digest states numerically (act-heavy, idle share, command
starvation, slot misreads) and is weakest on LAT.* codes; its rubric
verdicts are as good as Opus's. Opus 4.8 sits between them and produced one
false ERR.failed_precondition_loop (three failures with different arguments).

A compact prompt variant (two evidence items per code, three metric ideas)
cut Opus 5 output to about 5700 tokens (about a quarter cheaper) but lost
one core code on four units; not adopted.

## Decision

1. Threshold codes are assigned mechanically for every unit
   (tools/experiments/behavior_codes.py, readings/mechanical_codes.jsonl:
   TURN.observe_heavy/act_heavy/observe_loop/clock_use_*, LAT.idle_while_deliberating,
   COORD.idle_agent/role_split_lane/symmetric, STRAT.batch1/2/4, ERR.stale_dispatch,
   ERR.interrupt_inflight, ERR.energy_stall, DEATH.*, WIN.*, META.summary_*),
   so reader variance on them no longer matters and the reader comparison is
   about judgment codes.
2. Tiered reading, privileging quality where behavior is heterogeneous and
   cost where it is homogeneous:
   - Opus 5, full prompt, thinking disabled: the 200 keeper-cell units outside
     the two powered LATSTRESS replay strata (all terra units, all paused and
     economy/environment cells, effort pairs, injected arm).
   - Sonnet 5, full prompt, thinking disabled: the 150 luna/Nemotron LATSTRESS
     replay_f3/f4 units (N=40/35 cells whose losses share one mechanism) and
     the 102 extra-tier units (seed 0, probes, orphans, infra rows).
   - Cross-check: Opus 5 re-reads 30 Sonnet units and Sonnet 5 re-reads 30
     Opus units; agreement reported per code family.
3. Projected spend: USD 42 spent (bake-off incl. failed calls), Opus 5 tier
   about 170, Sonnet 5 tier about 50, cross-checks about 30, hypothesis pass
   about 70; total about 360 against the 400 cap. The ledger
   (readings/spend_ledger.jsonl) is the record; prices are Bedrock list
   (Opus 15/75, Sonnet 3/15 USD per Mtok; cache read 0.1x, write 1.25x) and
   will be reconciled against Cost Explorer at the final milestone.

## Learning recorded

- On Bedrock Converse, Claude Sonnet 5 and Opus 5 spend output tokens on
  reasoning blocks by default; a JSON-only task must disable thinking or
  budget it explicitly, and the reader must check for empty text.
- Quality ordering Opus 5 > Opus 4.8 > Sonnet 5 held on core-code recall;
  rubric verdicts did not separate the models.
- Output tokens, not input, dominate cost: about 8.7k tokens of JSON per unit
  for Opus 5. Mechanical codes plus the validator's evidence rules keep the
  cheaper reader honest on the homogeneous strata.

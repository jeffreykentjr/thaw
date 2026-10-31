# Free command-budget operating range

Declared October 31, 2026 before running. This diagnostic uses the existing tight
economy world and ratio-priority scripted policy. Shared and per-scientist
command budgets each use nominal intervals 8, 16, 24, 32, 48, 64, 96 and 128, coefficient
of variation 0.5 and paired fresh development seeds 201 through 206. There are 96
free episodes, no model calls or tokens. All-command cadence includes budget-consuming Noops. Productive-action cadence
uses the hosted-source dispatch set (move, gather, process, deposit, repel),
which excludes Noops. Both use recorded dispatch ticks through the scored
terminal tick. Metrics-state cadence is retained separately. The recorded terminal-delivery tail remains available.

The primary readout is survival fraction across this operating range. Two
exploratory paired summaries compare the same nominal interval and the same
nominal total team opportunities (per-scientist interval twice the shared
interval for two scientists). Neither guarantees equal realized command cadence.
The comparison changes budget scope for one scripted decision policy; it does
not compare model architectures, practical model dollars or decision quality.

This is an operating-range diagnostic following the earlier timing reference
screen, not a task redesign or admission gate. There is no new threshold or
model confirmation. Six development seeds do not supply confirmation precision.
The failed messaging, joint-action and stalker gates remain unchanged. The
retained declaration binds the fixed cells, configuration and binary; rechecking
recomputes outcome and both cadence readouts to detect missing cells and false
scope/build/result matches. Raw artifacts are local, not a released dataset.

```
.venv/bin/python tools/experiments/run_timing_operating_range.py \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
  --out-dir rebuttal/runs/arxiv_timing_opportunities_20261031/run --workers 2
```

Run the same command with `--check` to verify the retained record. The exact
commands, policies, seeds, cost and limitations are retained once in this record.


Independent review found that the first readout labeled productive-action gaps
as command gaps without reporting budget-consuming Noops. The repair adds
all-command counts and gaps beside explicitly named productive-action cadence.
`rows.initial.jsonl` and `report.initial.json` retain the initial readouts. The
`--rebuild-readouts` command recomputes only these readouts from unchanged raw
artifacts, settings and episodes. No seed or outcome was replaced.


All 96 episodes completed and passed the retained-evidence checker. The source
code revision is recorded in the declaration. No model was called. The table
reports mean survival fraction and the median across six episode-level median
gaps; it does not pool all commands as independent samples.

| Budget scope | Nominal interval | Mean survival | Wins / 6 | All-command gap | Productive-action gap |
| --- | ---: | ---: | ---: | ---: | ---: |
| global | 8 | 1.0000 | 6 | 13 | 14.5 |
| global | 16 | 1.0000 | 6 | 20 | 20.75 |
| global | 24 | 0.8598 | 0 | 27.5 | 28 |
| global | 32 | 0.6452 | 0 | 34 | 35 |
| global | 48 | 0.3929 | 0 | 51 | 52 |
| global | 64 | 0.3802 | 0 | 66.25 | 68.5 |
| global | 96 | 0.2249 | 0 | 96 | 100 |
| global | 128 | 0.2249 | 0 | 125.5 | 129 |
| per_agent | 8 | 1.0000 | 6 | 13.5 | 15.5 |
| per_agent | 16 | 1.0000 | 6 | 20 | 20.5 |
| per_agent | 24 | 0.9923 | 4 | 22.5 | 23.5 |
| per_agent | 32 | 0.9431 | 3 | 29.5 | 31 |
| per_agent | 48 | 0.7425 | 0 | 35.5 | 37 |
| per_agent | 64 | 0.5594 | 0 | 40.25 | 42.25 |
| per_agent | 96 | 0.3989 | 0 | 56 | 64 |
| per_agent | 128 | 0.3986 | 0 | 72.75 | 75.5 |

Both budget scopes complete all six seeds at nominal interval 16. The shared
budget loses survival sooner as intervals grow. This shows why the separate
budget needs its own operating range; it does not establish an architecture
advantage. Equal nominal team opportunities also leave different realized
command gaps. Budget-consuming Noops remain counted in all-command cadence.

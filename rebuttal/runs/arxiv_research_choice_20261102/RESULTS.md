# Public research choice: scripted reference result

The corrected 240-cell evaluation completed without instrument errors. Both
historical timing pools passed the preregistered reference gate in the generated
report. Every goal-aware team chose and completed its specified branch; the
thermal-first team completed the thermal goal and had a partial outcome on the
power goal. Each of the 30 paired contrasts per pool was 1.0, above the 0.30
minimum. A constant contrast has no nondegenerate bootstrap interval.

| Timing pool | Team | Goal | First deposit | Wins / 30 | Median team gap | Median scientist gaps |
| --- | --- | --- | --- | ---: | ---: | --- |
| Luna | Goal-aware | Thermal | HeatCell, 30 | 30 | 33 | 46.5, 42 |
| Luna | Goal-aware | Power | FuelRod, 30 | 30 | 31.75 | 45, 40 |
| Luna | Thermal-first | Thermal | HeatCell, 30 | 30 | 33 | 46.5, 42 |
| Luna | Thermal-first | Power | HeatCell, 30 | 0 | 33 | 46.5, 42 |
| Sol | Goal-aware | Thermal | HeatCell, 30 | 30 | 28 | 40, 34 |
| Sol | Goal-aware | Power | FuelRod, 30 | 30 | 28 | 40, 34.5 |
| Sol | Thermal-first | Thermal | HeatCell, 30 | 30 | 28 | 40, 34 |
| Sol | Thermal-first | Power | HeatCell, 30 | 0 | 28 | 40, 34 |

The first successful deposit revealed the selected branch as unlocked in every
cell. The power-goal partial outcomes survived to the 3,000-tick horizon.
Command gaps are in ticks and are medians of episode-level medians. All calls
were scripted through the fake provider; actual model calls and cost were zero.

All 240 cells passed immediate exact replay, and a separate local full checker
revalidated the timing sources, reconstructed every decision, and freshly
replayed all 240 sessions. Independent corpus review also passed. The
[excluded attempts](ATTEMPT.md) retain the terminal-response failures that led
to the synchronization repair; their rows are not included here.

This is a public-information witness for one specified two-branch task, not
proof that a model can infer hidden outcomes or a model performance result. The
historical timing pools do not establish latency for the current prompts. Model
confirmation needs a sample-size and precision plan, matched timing controls,
and an authorized budget. The [preregistration](README.md) states the design.

The independent reviewer read every raw result and first-deposit trace and
checked all 480 saved scientist prompts against their goals and public graph.
Fresh command, score and metrics replays passed for both previously failing
seeds and for one power-goal seed from each policy. Removing a cell, censoring
an episode, changing a deposit, or removing the aware power wins caused the
appropriate rejection or gate failure. The exhaustive local checker passed separately.

The producer is `archive/research-choice-barrier-source-20261102`. The 240
raw episodes, per-file SHA-256 list, and simulator are archived under
`s3://thaw-reboot-runs-ACCOUNT_ID/fedora-arxiv-research-choice-barrier-20261102/`.
That archive has 1,211 objects totaling 1,226,405,514 bytes; a downloaded
declaration matched the local SHA-256. The [attempt record](ATTEMPT.md)
identifies the excluded runs, whose raw artifacts are archived separately.

For the full check, restore the run and its generated configurations and both
historical timing batches at the absolute paths recorded in the declaration and
trace headers. At the preserved producer revision, supply those timing batches,
their original simulator and the current simulator to
`tools/experiments/run_research_choice.py --check`. These recorded absolute
paths are a current portability limitation.
The excluded first attempt, first repeat and stopped launch are respectively
under `fedora-arxiv-research-choice-incomplete-20261102`,
`fedora-arxiv-research-choice-incomplete-v3-20261102`, and
`fedora-arxiv-research-choice-stopped-v4-20261102` in the same bucket.

# arXiv supplementary experiments, 2026-09-28

Plan: `paper/arxiv/docs/supplementary_experiments.md` (E3, E4a, E2).
Results: `paper/arxiv/docs/supplementary_results.md`.

## Authorization

The owner approved E1 to E4, and the coordinator relayed that approval on
2026-09-28. This session was asked to run E3, E4a and E2 under a hard cap of
110 USD on this batch's own ledger, `spend.jsonl`. `launch_block.sh` passes
`--max-spend-usd 110` to every runner. The owner's AWS profile for this
batch is `AdminAccess-ACCOUNT_ID`, not the plan's `bedrock`.
The model is GPT-6 Luna (`luna6m`) on Mantle in us-east-1 at medium effort.

Later on 2026-09-28 the owner changed the plan: the laptop was about to be
moved, so no paid E4 or E2 run was to be launched. None was. `spend.jsonl`
does not exist yet, so the spend is 0 USD. The paid blocks are to be
relaunched later with the commands in `supplementary_results.md`.

## Contents

- `e3_throughput/`: E3 headless throughput. `run_e3.sh` is the script that
  ran it. `hardware.txt` holds the sysctl output, `load.log` the timing and
  load average of each cell, and `*_n*_rep*.json` the raw
  `tools/bench_headless.py` records. `summarize.py` writes `summary.json`,
  the median and range over 3 repetitions.
- `launch_block.sh`: the wrapper for the paid E4 and E2 blocks. It follows
  the plan's shared wrapper, with this batch's directory, ledger, cap and
  AWS profile. It has not been run.

## Notes

- The release sim was built from this worktree at `333a46c9`. Its SHA-256 is
  `60c8997661662d1a1523e20ec0b0f90c6f7c3a9b48d358f9725c67c3a3067a13`.
  The plan's scratch build was `b5978796...`, built in a different directory.
  The coordinator committed while E3 was running, so each JSON records the
  HEAD current when it was written (`333a46c9` through `56756c17`).
  `git diff 333a46c9 56756c17` is empty for `thaw-sim`, `thaw-protocol`,
  `openreward`, `episodes`, `Cargo.lock` and `tools/bench_headless.py`, so
  every repetition measured the same code and binary.
- On macOS, `bench_headless.py` reads RSS from `/proc`, so memory is null and
  was not measured.

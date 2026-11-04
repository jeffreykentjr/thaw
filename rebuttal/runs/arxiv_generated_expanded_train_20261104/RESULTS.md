# Expanded public generated-research development check

On November 4, 2026, the filtered-seat scripted reference and a matched
passive team ran 30 fresh public training seeds, 10000 through 10029, for
both the standard and branching profiles. All 60 reference missions met the
authoritative research goal and completed the 3,000-tick scenario; all 60
passive teams remained partial without advancing research. The training graphs
were all distinct; the branching seeds produced 29 distinct graphs. The
reference chose the first-level node `r1_0` in 18 branching runs and `r1_1`
in 12. A separate check explicitly selected each branch on every seed. All
60 selected branches reached their own goal and all 30 matched passive teams
remained partial. Its independent repeat matched the per-arm records apart
from wall time. The [choice records](both_choices.json) retain that check.

A second execution of all 120 episodes produced identical per-arm records
after removing wall time, including generated episode and graph hashes, action
schedules, filtered unlocks, outcomes and simulator energy. The individual
first-run records are [train.json](train.json) and [branches.json](branches.json).
They retain wall time as a local measurement, not a cross-machine speed claim.

The source checkout was `08688e7eebd73e2372bf911d0ccb3155865a6ff3`; its
release simulator SHA-256 was
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
Each profile and the repeat used this command from the repository root, with
`PROFILE` set to `train` or `branches` and a separate output path:

```sh
.venv/bin/python tools/evaluate_generated_research.py \
  --sim-binary target/recovery-pilot-release/release/thaw-sim \
  --profile PROFILE --seeds "$(seq -s, 10000 10029)" --out /path/to/report.json
```

The explicit two-choice check uses the existing branch checker with these
seeds; run its small wrapper twice to repeat it:

```sh
.venv/bin/python rebuttal/runs/arxiv_generated_expanded_train_20261104/both_choices.py \
  --sim-binary target/recovery-pilot-release/release/thaw-sim --out /path/to/choices.json
```

The source world and graph profiles are public and the controller is scripted.
These are development checks, not private held-out generalization, a calibrated
benchmark, or model results. No model calls were made. The full playthroughs
were local and are not CI jobs.

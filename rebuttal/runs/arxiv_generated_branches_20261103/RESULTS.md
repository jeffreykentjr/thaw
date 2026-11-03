# Generated branching research: training samples

Ten branching training missions, seeds 201 through 210, completed with the
existing filtered-seat scripted reference. Each had a matched passive control
and a 3,000-tick horizon. The reference reached a research goal within the
declared 2,000-tick budget in all ten; the passive control reached none. The
ten generated graphs were distinct. The reference first observed its goal
between ticks 461 and 841; observations are sampled every ten ticks, so these
are observation ticks rather than exact completion times.

In each mission the reference unlocked exactly one member of the exclusive
choice group. It selected the first branch in all ten. An independent abstract
check found that in eight of the ten graphs, both branches had the same deposit
trigger, so the simulator's ordered commitment made the second branch
unreachable. The remaining two graphs had a witness for the second branch.
The sample does not establish choice quality. A second execution
matched every non-wall field of the first report, including graph and episode
hashes, action schedules and outcomes. This is a repeat execution, not replay
of a recorded command schedule. The [report](report.json) retains individual
actions and results. No model calls were made.

The generator was subsequently repaired to give exclusive choices distinct
triggers. These results remain tied to the earlier producer and are not
relabelled as results from the repaired generator.

These are development samples from the branching training profile, not a
held-out or model evaluation. They do not admit a benchmark. The exact producer
is retained at tag `archive/generated-branches-check-20261103`; it also fixes
the previous erroneous held-out scope label for this training profile. The
simulator is the archived binary with SHA-256
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
Run the local check from that producer with the matching simulator:

```sh
.venv/bin/python tools/evaluate_generated_research.py \
  --sim-binary /path/to/thaw-sim --out /tmp/generated-branches.json \
  --profile branches --seeds 201,202,203,204,205,206,207,208,209,210 \
  --goal-budget-tick 2000
```

The full-horizon runs are local validation and are not CI jobs.

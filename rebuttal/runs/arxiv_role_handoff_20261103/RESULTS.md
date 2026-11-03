# Role-aware cache handoff reference screen

The free matched screen completed all 240 episodes: 30 seeds, two role
assignments, two reference teams and two historical timing pools. The
role-aware team selected gather versus process from each scientist's own
visible mechanics. The fixed-seat team used the same tools and instructions
but always assigned gathering to scientist 0. Both timing-pool reference gates
passed; this does not admit a model run.

| Timing sample | Role assignment | Role-aware team | Fixed-seat team |
| --- | --- | ---: | ---: |
| Luna | Original | 30/30 | 30/30 |
| Luna | Swapped | 30/30 | 0/30 |
| Sol | Original | 30/30 | 30/30 |
| Sol | Swapped | 30/30 | 0/30 |

The mean paired success interaction was 1.0 under each pool, exceeding the
declared 0.20 threshold. All three required holding arms succeeded in every
seed. The observed paired values were identical, so the empirical bootstrap
interval is [1, 1]; that point interval does not establish precision on unseen
seeds. All 240 episodes passed recorded action, metric and score replay. A
separate fresh replay audit reconstructed the decisions and replayed all 240.
The evidence checker also passed after the data were copied to a different
output directory. A separate check reconstructed both scientists' actual tool
schemas for all 240 episodes.

The task brief states that the specialties are complementary and explains the
handoff; it is a test of applying visible role information to this task, not a
test of discovering the role relationship. The fixed-seat team is a deliberately
naive reference, and the 600-tick deadline makes its reversed assignment
consequential. The task has zero subsystem drain and small action-energy costs.
The Sol timing source is an allowance-censored historical prefix. These are
scripted results, not model performance, and no model calls were made.

The [screen design](../../../docs/reboot/role_handoff_screen.md) records the
matched conditions, admission thresholds and failure exit. Every team waited
until tick 100 while the sampled clock ran; both initial views arrived before
work and matched between teams for each seed and world. Every decision was
reconstructed from the acting scientist's own instructions and tool outputs.
The exact producer is retained at tag `archive/role-handoff-screen-20261103`.

The raw data, timing pools, action logs, replay reports and checksum list are
in the private run archive under
`role-handoff-screen-20261103/rebuttal/runs/arxiv_role_handoff_20261103/`.
The simulator with SHA-256
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`
is retained in the `fedora-arxiv-quake-repair-20261103` archive.
With the archived producer and timing-source batches available, restore the
data and run the full local verification using the matching simulator:

```sh
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir /path/to/arxiv_role_handoff_20261103 \
  --sim-binary /path/to/thaw-sim --check --fresh-replay --workers 8
.venv/bin/python /path/to/arxiv_role_handoff_20261103/schema-check.py \
  /path/to/arxiv_role_handoff_20261103
```

# Repaired generated choices: local results

Both scripted choices completed for every seed 201 through 210, and all ten
matched passive controls remained partial. Each successful run unlocked its
own exclusive branch and observed its goal by tick 841, within the declared
2,000-tick budget. A second execution matched every non-wall field, including
episode and graph hashes, action schedules and outcomes. Each policy samples
observations every ten ticks, so the reported goal ticks are observation
times. These are repeated executions, not recorded-command replay.

Separately, an abstract witness found every final goal selectable in 400
generated graphs spanning two-way and three-way choices at four choice depths
and seeds 0 through 49. Full local simulator playthroughs completed every
option of two-way and three-way choices on seed 201. The prior
[training sample](../arxiv_generated_branches_20261103/RESULTS.md) remains
recorded with its eight unreachable second branches and its original source.

The [declaration](README.md) and [report](report.json) preserve the paired
two-way check. This uses training seeds, repeats the earlier affected sample,
and is not a held-out or model evaluation. No model calls were made. The exact
producer is tag `archive/generated-choices-fixed-20261103`; the simulator is
the archived executable with SHA-256
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
From that producer, run locally with the matching simulator:

```sh
.venv/bin/python rebuttal/runs/arxiv_generated_branches_fixed_20261103/run.py \
  --sim-binary /path/to/thaw-sim --out /tmp/generated-choices.json
```

Full-horizon playthroughs remain local and are not CI jobs.

The separate abstract check was:

```sh
.venv/bin/python - <<'PY'
from tools.generate_tech_graph import load_config, generate_tree, make_witness
from tools.generated_research_policy import BRANCHES
for width in (2, 3):
    for level in range(1, 5):
        config = load_config(BRANCHES)
        config.update(branching=width, choice_level=level, depth=level + 1)
        for seed in range(50):
            tree = generate_tree(config, seed)
            for index in range(width):
                make_witness(tree, [f"r{config['depth']}_{index}"], 'any')
PY
```

# B2 first development evaluation protocol slice

Status: draft implementation, 2026-09-27. The versioned protocol
`scenarios/evaluation_heldout_dev_v1.json` fixes two evaluation-only child
scenario manifests and seeds 207 and 811 before the evaluation runs. The
Classic child uses a 2,400-tick horizon; the combined fog/bandwidth child uses
a 90-tick horizon and a plague at tick 45. The separate versioned
`scenarios/scripted_partner_population_v1.json` fixes two scripted teammate
interventions: the stock partner and a seat-1 partner with a seeded 0.03
per-decision mistake rate. These are scripted policy variations under one
central controller, not independent agents or human partners.

Run the free evaluator from the repository root with a built sim:

```
.venv/bin/python tools/evaluate_protocol.py \
    --sim-binary target/release/thaw-sim \
    --out-dir /tmp/thaw-b2-development
```

`report.json` contains a cell for each scenario and partner member, with
the two seed runs inside it. It never pools the scenario or partner axes into
one score. Every run records the terminal result, survival ticks, effective
config and scenario hashes, ordered modifiers, source-file hashes, command,
materialized TOML SHA-256, and admission status. The report pins the protocol
and population manifests, sim binary SHA-256, controller entrypoint and Python
version, seed set, and interface, clock, architecture, and cost labels. Logs
and materialized TOML files stay beside it. Passing a different protocol
with `--protocol` requires the same schema and repository-contained sources.

Each cell reports a scripted win fraction with a 95 percent Wilson interval
and mean survival ticks with a seeded 5,000-resample percentile bootstrap
interval. These intervals describe this fixed, tiny scripted sample only.
With two seeds, the bootstrap interval is especially coarse and has no
generalization guarantee. The two axes are kept separate; the command makes
no ranking, model-performance, or difficulty claim.

A local path check on the B1/K3 release binary with SHA-256
`0da6956a7e223f2635d5cd96e88a10aab6dedd7b4bd389007fd820eb5ab6ce77`
completed all eight cells: each scripted episode reached its horizon. The
identical outcomes provide no evidence that the partner members differ.

The split name is `held_out_development`. These fixed, published scenarios and
seeds are held out from the B1 smoke record but are public and cannot support
contamination-resistance claims. All scenarios remain unadmitted and are
resolved through K4's explicit development override. This slice does not
provide a private held-out generator, independent partner process, human
partner safeguards, or B1 difficulty certification. Those require later B2,
G1/G2, H2, and B1 work before a benchmark protocol can be admitted.

# Thaw experiment tooling

> HISTORICAL. The sweep scripts described here (`run_sweep.py`, `pull_or_traces.py`, `run_xref.py`) drove OpenReward and Tinker runs in April 2026 and are no longer used. `scripts/quickstart.py` is current and is described in the root `README.md`; `scripts/play.sh` (the human-seat launcher, `tools/seat/play.py`) is current and is described in `thaw-viewer/README.md`. Index of historical docs: `docs/archive/README.md`.

Scripts for running sweeps + analyzing their results, sharing a single
on-disk convention.

## Layout

Every sweep invocation writes to a session directory rooted at the repo:

```
experiments/<YYYYMMDDThhmmssZ>__<label>/
    _driver.log               orchestrator stdout (run_sweep.py only logs final summary; per-combo logs below)
    _summary.txt              final per-combo results table
    _xref.txt                 wandb<->OR mapping (after run_xref.py)
    <config>__<rate>hz/
        config.yaml           materialized Tinker yaml (what main.py was invoked with)
        run.log               cookbook stdout/stderr
        metrics.jsonl         cookbook auto-write
        wandb/                wandb local cache
        traces/               OR rollout JSONs (after pull_or_traces.py)
            <rolloutName>.json
```

The `experiments/` directory is gitignored (sessions grow large) but
preserved as a directory via `experiments/.gitignore`.

## Naming convention

Each invocation gets a UTC timestamp baked into the wandb / OR run names:

```
qwen35_4b__<config>__<rate>hz__<YYYYMMDDThhmmssZ>
```

This makes every campaign run produce a NEW OR run record instead of
appending to a prior run with the same label. Removes the
ambiguity that motivated #160-style cross-referencing.

## Tools

### run_sweep.py: orchestrator

Runs one or more (config, tick_rate) combos in parallel against the
local cookbook (which talks to OR's deployed sim).

```bash
# Quick smoke -- one combo, eval-only, fast tick rate
python scripts/run_sweep.py \
    --label smoke \
    --configs route_phased \
    --tick-rates 60

# Tick-rate sweep -- both maps across multiple rates
python scripts/run_sweep.py \
    --label tick_rate_sweep \
    --configs route_phased,route_interconnected \
    --tick-rates 0.5,1,2,5,10 \
    --rollout-timeout 43200

# Training mode (non-zero learning rate)
python scripts/run_sweep.py \
    --label train_run \
    --configs route_phased --tick-rates 2 \
    --learning-rate 1e-5 --rollouts-per-combo 8

# Pass arbitrary task_spec_overrides
python scripts/run_sweep.py --label foo --configs route_phased --tick-rates 2 \
    --override seed=12345 --override completion_bonus=0.5
```

The driver fans out via `ThreadPoolExecutor`; default is "all combos
in parallel" but `--max-parallel N` caps it.

### pull_or_traces.py: download full rollout transcripts

The orwd CLI surfaces metadata only. This script hits OR's
`/v1/rollouts/<id>` endpoint to download the full `messages` list per
rollout into `<combo>/traces/`.

```bash
# Pull traces for the most recent session (default)
python scripts/pull_or_traces.py

# Pick a specific session
python scripts/pull_or_traces.py --session 20260429T142345Z__tick_rate_sweep
```

### run_xref.py: cross-reference wandb + OR run records

For each combo in a session, parses `run.log` to find the wandb run URL
and per-rollout completion lines, then queries OR for matching run +
rollout records. Writes a per-combo summary to `_xref.txt`.

```bash
python scripts/run_xref.py            # latest session
python scripts/run_xref.py --session 20260429T142345Z__foo
```

## Inspection (single session, no Tinker)

```bash
# Dump the prompt the deployed sim would send the model
python tools/inspect_or_session.py

# Demo the post-PR-158 zone-aware gather error
python tools/inspect_or_session.py --gather-cross-zone
```

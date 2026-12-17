# Experiment records

This directory holds the experiment records behind the Thaw results: run
directories, spend ledgers, preregistrations and audit material. The name
`rebuttal/` is historical, and many run manifests and tools refer to these
paths, so it stays.

- `runs/`: one directory per batch. See `runs/README.md`.
- `analysis/`: derived feature tables and behavior readings over the runs.
- `evidence/`: the trajectory audit, the blind rater samples and their
  agreement records, and topology maps rendered from the episode TOML.
- `data/`: small archived inputs that some analyses read.
- Preregistrations: `frontier_band_v1_preregistration.md`,
  `latstress_injected_latency_prereg.md`,
  `reset8_2hz_rerun_preregistration.md` and `followup_protocol.md`.
- `corrected_campaign_summary.md`: consolidated findings from the corrected
  1x scripted, phase 3 and paid LLM campaigns.

Run records are path-scrubbed: home directories, local worktree names and
cloud account identifiers were rewritten when the repository was published,
and every recorded sha256 of a rewritten file was recomputed, so the
`SHA256SUMS` files and manifests verify against the published bytes. Model
traces and logs too large for git are kept in a private run archive
(`docs/reboot/run_archive.md` lists its labels).

## Reproduce

Build the simulator and run the offline tests:

```bash
cargo build --release --bin thaw-sim
.venv/bin/python -m pytest -q tools/baselines/test_llm_providers.py
.venv/bin/python -m pytest -q tools/baselines/test_latency_gate.py
.venv/bin/python -m pytest -q tools/test_dp_replay.py
```

The scripted sweep is free and local. The frontier matrix calls hosted models
and costs money; test the path with the fake provider first
(`docs/reboot/running.md`).

```bash
.venv/bin/python tools/rebuttal/run_scripted_evidence.py \
  --out-dir rebuttal/runs/scripted_30seed --max-parallel 8 --seed-count 30

for condition in \
  terra_60hz_complete \
  terra_60hz_synchronous_complete \
  luna_60hz_complete \
  qwen4b_60hz_complete
do
  .venv/bin/python tools/rebuttal/run_frontier_matrix.py \
    --out-dir rebuttal/runs/frontier_n10_v1 \
    --condition "$condition"
done
```

The two SOP conditions in `followup_protocol.md` were deferred by its resource
amendment, so these four cells are not the full six-cell matrix.

Interrupted matrices can be completed without replacing valid records:

```bash
.venv/bin/python tools/rebuttal/run_scripted_evidence.py \
  --out-dir rebuttal/runs/scripted_30seed --max-parallel 8 \
  --seed-count 30 --repair-failures

.venv/bin/python tools/rebuttal/run_frontier_matrix.py \
  --out-dir rebuttal/runs/frontier_n10_v1 \
  --condition terra_60hz_complete --resume
```

The frontier runs use Amazon Bedrock with access to `openai.gpt-5.6-terra`
and `openai.gpt-5.6-luna` in `us-east-2`; set `THAW_AWS_PROFILE` to a profile
that has it.

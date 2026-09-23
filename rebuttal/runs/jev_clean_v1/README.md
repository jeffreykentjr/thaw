# Jev clean read v1

Fresh LATSTRESS evidence only. Historical values in
`rebuttal/data/fast_models_probe.csv` are excluded from the clean analysis.

## Result

- Exact served model: `jev-1.13.0`.
- Seeds: 301–310, paired across arms.
- Main route mode: `never`; legacy ablation: `legacy-running`.
- Main curve: stopped and R=8, 16, 32, 64, 128, 256, 512, 1024.
- Accepted API episodes: 90 main, 10 assigned-latency, 30 legacy-retarget.
- Adapter audits: pass. Jev choice/probability semantic anomalies: 17.
- Included API cost from preserved summaries: $0.859.
- Verdict: an above-passive R=32–128 plateau is present. Jev matches the
  deterministic first-offered-action control at R=32 and R=64, then leads it by
  +0.083 [0.071, 0.096] at R=128 after that control collapses.

See [`verdict.md`](verdict.md), [`analysis.json`](analysis.json), and the main
write-up at [`../../fast_models_speed_spectrum.md`](../../fast_models_speed_spectrum.md).

## Preserved evidence

`data/` contains:

- main, assigned-latency, and legacy summaries, manifests, audit reports, and
  gzip-compressed raw traces;
- the exact injected-latency pool;
- passive, first-action, uniform-action, reactive heuristic, and deterministic
  replay control summaries; and
- `SHA256SUMS` covering every staged artifact.

One main R=64 attempt received `HTTP 529 system_overloaded`; one assigned R=8
attempt ended when the remote closed the connection. Both failures are
preserved, marked `infra_excluded`, and followed by one accepted attempt. The
accepted-trace audit separates them from the scored runs. Earlier smoke and
strict-argmax pilots remain outside the accepted dataset.

## Reproduce the audit and figures

```bash
.venv/bin/python tools/experiments/audit_jev_run.py \
  rebuttal/runs/jev_clean_v1/data/main --expected-route-mode never

.venv/bin/python tools/experiments/audit_jev_run.py \
  rebuttal/runs/jev_clean_v1/data/assigned --expected-route-mode never

.venv/bin/python tools/experiments/audit_jev_run.py \
  rebuttal/runs/jev_clean_v1/data/legacy \
  --expected-route-mode legacy-running

.venv/bin/python tools/rebuttal/analyze_jev_clean.py \
  --run-root rebuttal/runs/jev_clean_v1/data
```

The API key was read from `~/Downloads/jev-api-key.txt` into the process
environment. It is not present in commands, manifests, logs, or artifacts.

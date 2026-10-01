# G3 bounded generated-task verifier

Status: provisional first slice, 2026-09-27. This consumes G2's public `train`
profile only. `generators/g3_survival_v1.json` composes one 600-tick survival
goal with the generated route graph and plague, moving the plague to tick 120.
The `control` variant keeps the base buffer drain. The `stress_probe` multiplies
all three drain rates by 10,000 while leaving the route graph connected. The
stress variant is an adversarial check of the verifier, not a proposed
difficulty tier.

`tools/g3_verify_survival.py` accepts a version 1 claim with a variant, named
seed, task and simulator binary hashes, claimed win at tick 600, and at most 64
ordered wire actions. An action's `tick` is the tick after which it is sent;
tick 0 is before the first advance. The verifier regenerates the effective
config from G2, checks the structural invariant and claim hashes, then runs
the action transcript on the named binary in manual-step mode. It accepts a
claim only when the simulator's authoritative terminal score says win at the
goal horizon. It records the actual score, effective config and emitted TOML
hashes, action transcript hash, binary hash, generator and verifier source
hashes, and the public development label in `verification.json`. The claim
file and report together reproduce the bounded check.

For example, after building the simulator, generate a no-op control claim and
verify it from the repository root:

```sh
.venv/bin/python - <<'PY'
import hashlib
import json
from pathlib import Path
from tools.g3_verify_survival import build_task
binary = Path('target/debug/thaw-sim')
_, task = build_task('control', 'public-smoke-g3-01')
claim = {'schema_version': 1, 'variant': 'control',
         'named_seed': 'public-smoke-g3-01',
         'task_sha256': task['task_sha256'],
         'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
         'claimed_outcome': 'win', 'claimed_survival_ticks': 600,
         'actions': [{'tick': 0, 'seat': 0, 'action': 'Noop'}]}
Path('/tmp/thaw-g3-claim.json').write_text(json.dumps(claim))
PY
.venv/bin/python tools/g3_verify_survival.py \
  --claim /tmp/thaw-g3-claim.json --sim-binary target/debug/thaw-sim \
  --out-dir /tmp/thaw-g3-control
```

The free test runs that control claim and a forged `stress_probe` win. Both
maps pass G2's structural check; the control reaches tick 600 and the stress
probe loses at tick 112. The verifier rejects the forged win using the simulator
score. It also rejects changed task or binary hashes before launching a sim.
The portable two-variant record, including source and build hashes, is
`g3_verifier_sample_2026_09_27.json`. Its public smoke seed is a test fixture.
Run the focused tests with:

```sh
THAW_SIM_BINARY=target/debug/thaw-sim \
  .venv/bin/python -m pytest -q tools/test_g3_verify_survival.py
```

This proves only the specified action transcript's result under one pinned
binary and generated config. The public smoke seed is excluded from future
held-out evaluation. There is no general goal DSL, arbitrary-controller
certification, calibrated pass-rate spread, statistical seed study, G1 rule
graph composition, R1 event attribution, or benchmark admission yet. A real
G3 gate needs those pieces and independent exploit testing.

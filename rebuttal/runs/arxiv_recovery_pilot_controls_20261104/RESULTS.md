# Recovery references on the proposed pilot seeds

The [planned controls](README.md) completed on seeds 7401 through 7405:
60 scripted episodes with the historical sampled-delay pools and 60 with a
synthetic measured clock. Both use the same flood and no-flood missions,
filtered model-tool interface, and recovery, fixed-waypoint and passive
policies. Each of the four timing-source/model-label combinations passed:

| Policy | Flood | No flood |
| --- | ---: | ---: |
| Recover after refusal | 5/5 wins | 5/5 wins |
| Keep the planned waypoint | 0/5 wins | 5/5 wins |
| Passive | 0/5 wins | 0/5 wins |

The paired mission-win interaction was 1.0 in each combination. These five
seeds are planned pilot controls, not an independent generalization test,
confidence interval, model result or model admission. Model labels in the
measured fake run use the same synthetic delay; they do not represent either
model's actual inference. All hosted-model calls and costs were zero.

Every episode's command schedule and terminal score passed fresh replay. A
separate relocated replay also passed all 120 episodes. Altering a control
config or removing a trace caused the relocation replay to fail. The sampled
raw audit checked 2,895 timing windows, 230 actions, 20 blocked waypoint
attempts, 10 recovery commands and 50 matched initial views. The measured raw
audit checked 17,681 billed windows, 230 actions, 20 blocked attempts and 10
recovery commands. It matched 50 initial task views within measured groups
and 10 against their sampled counterparts. First measured views were at tick
3. The audit verifies the visible refusal preceded each recovery command.

For the flood-aware policy, median observation calls per episode were 283
with synthetic measured timing, 33 with the Luna-derived pool, and 48 with
the Sol-derived pool; the corresponding median gaps were 2, 14 and 10 ticks.
These are fake-policy cadences under different delay inputs, not estimates of
hosted model cadence. The measured fake provider slept 250 ms per response;
its elapsed time includes local execution, and it has no provider queue or
hidden model reasoning. The historical Sol pool is an allowance-censored
prefix.

The frozen measured-control producer is `archive/recovery-pilot-controls-20261104`;
the sampled controls use `archive/flood-recovery-screen-20261104`. Raw traces,
inputs, simulator, results, audits and replay logs are archived under
`recovery-pilot-controls-20261104` in the private run bucket. Its 450 objects
have a `SHA256SUMS` SHA-256 of
`a60171a62843bc04bf1694a6bc88807d5e049ece7ab8661c3e2adda99349c56b`.
The downloaded manifest and 82 sampled files matched; all 24 seed-7401
episodes replayed from the restored files.

The traces name original absolute episode paths. The archive includes a
hash-checked relocation replay that preserves and verifies the recorded
config fingerprint. After restoring the archive and checking `SHA256SUMS`, run
from the repository root at the measured-control producer tag:

```sh
chmod +x /path/to/restored/data/thaw-sim
.venv/bin/python /path/to/restored/data/source/audit_sampled.py \
    --out-dir /path/to/restored/data/sampled --sources /path/to/restored/data/sources
.venv/bin/python /path/to/restored/data/source/audit_measured.py \
    --out-dir /path/to/restored/data/measured --sampled-dir /path/to/restored/data/sampled
.venv/bin/python /path/to/restored/data/source/replay_restored.py \
    --data /path/to/restored/data --sim-binary /path/to/restored/data/thaw-sim --workers 6
```

A separate [release-build compatibility repeat](RELEASE.md) passed on the
same seeds; it is not independent generalization evidence.

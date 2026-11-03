# Role handoff with corrected resource-estimate instructions

The role-handoff reference was repeated after correcting the model's
resource-estimate guidance. The repeat used the same 30 seeds, two role
assignments, two scripted teams and two sampled timing pools as the earlier
[screen](../arxiv_role_handoff_20261103/RESULTS.md). All 240 episodes and an
independent fresh replay of each episode completed. The scripted gate passed
under each timing pool. Both scientists' tool schemas were separately
reconstructed for every episode:

| Role assignment | Role-aware team | Fixed-seat team |
| --- | ---: | ---: |
| Original | 30/30 | 30/30 |
| Swapped | 30/30 | 0/30 |

The table applies separately to each pool. The paired success interaction was
1.0 in each. The empirical bootstrap interval was [1, 1] because every paired
value was identical; it does not estimate uncertainty on unseen seeds. These
are the original evaluation seeds, so this is a current-input compatibility
repeat, not an independent held-out study. The shared brief states that the
scientists have complementary specialties. The Sol timing pool is an
allowance-censored historical prefix. No model calls were made, and this
result does not admit model confirmation.

The exact producer is retained at tag `archive/role-noise-screen-20261103`.
The simulator was the same executable as the earlier screen, SHA-256
`ae181887c56226dc9538688b8a7fb84066bc6643a97171365da5cc2f7aab60ec`.
The [private run archive](../../../docs/reboot/run_archive.md) holds the
declaration, timing pools, traces, metrics, replay outputs, log and checksums
under `role-noise-current-20261103`. Recheck from the tagged source with the
matching simulator and restored timing sources:

```sh
.venv/bin/python tools/experiments/role_handoff_screen.py \
  --out-dir /path/to/arxiv_role_noise_current_20261103 \
  --sim-binary /path/to/thaw-sim --check --fresh-replay --workers 8
```

An initial repeat accidentally used an older simulator executable, SHA-256
`bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.
Although its 240 episodes and replay completed, it is excluded because that
executable predates the current simulator repairs. Its artifacts remain in the
private archive under `role-noise-screen-20261103`. It contributes no episodes
to the accepted result above.

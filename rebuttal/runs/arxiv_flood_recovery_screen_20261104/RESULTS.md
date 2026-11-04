# Flooded-waypoint recovery: scripted screen

The [preregistered screen](../../../docs/reboot/flood_recovery_calibration.md)
completed all 360 episodes on fresh development seeds 7301 through 7330.
Each of the two historical sampled-delay pools passed the scripted gate:

| Policy | Flood | No flood |
| --- | ---: | ---: |
| Recover after a refused move | 30/30 wins | 30/30 wins |
| Stop at the planned waypoint | 0/30 wins | 30/30 wins |
| Passive | 0/30 wins | 0/30 wins |

The paired success interaction was 1.0 in each pool. All effects were
identical, so the empirical 95% interval is [1, 1]; this point interval does
not quantify uncertainty on unseen seeds. The fixed policy deliberately stops
after refusal. The controller changes its destination; the simulator finds
the alternate route. This does not establish model behavior or recovery when a
route closes while occupied. Model confirmation remains closed.

Every action schedule and non-timing terminal score passed fresh replay. A
separate raw audit checked 18,227 sampled timing windows, 1,380 actions, and
300 matched initial views and prompts. It found 120 blocked waypoint attempts
and confirmed all 60 recovery commands followed a refusal visible to the
scientist, with the alternate routes visible as open. No hosted model calls
were made. The pools were collected under earlier inputs; the Sol pool is an
allowance-censored prefix, and neither pool separates provider, network and
reasoning time.

The frozen producer is `archive/flood-recovery-screen-20261104`. The private
archive `flood-recovery-screen-20261104` contains the simulator, inputs, raw
traces, results, audit and replay logs. Its 1,157 objects have a `SHA256SUMS`
SHA-256 of `6f6274730f6bb69fe9a600d2f60d66ca5d8aaaff593a7ae1ae31fd0791a30b35`.
The downloaded manifest and 46 sampled files matched their hashes; all 12
seed-7301 episodes replayed from the restored files.

The traces name absolute episode paths from the original checkout. A
hash-checked relocation replay preserves each original configuration fingerprint
while pointing to the archived config. All 360 episodes passed this second
replay; negative controls with an altered config and a missing episode were
rejected. Restore the archive, check `SHA256SUMS`, and run from the repository
root at the producer tag. The helpers are included in the archive:

```sh
chmod +x /path/to/restored/data/thaw-sim
.venv/bin/python /path/to/restored/data/source/audit.py \
    --out-dir /path/to/restored/data --sources /path/to/restored/data/sources
.venv/bin/python /path/to/restored/data/source/replay_restored.py \
    --data /path/to/restored/data --sim-binary /path/to/restored/data/thaw-sim --workers 6
```

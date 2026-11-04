# Forager pressure on carrier-restored supply: scripted screen

The [preregistered screen](../../../docs/reboot/forager_carrier_calibration.md)
completed all 240 episodes on fresh development seeds 7101 through 7130. Both
historical sampled-delay pools passed the scripted gate. Each pool supplied 30
matched seeds for both worlds and both policies:

| Policy | Forager present | Forager absent |
| --- | ---: | ---: |
| Gather promptly when offered | 30/30 wins | 30/30 wins |
| Wait until tick 400 | 0/30 wins | 30/30 wins |

The table applies to each timing pool. The mean paired success interaction was
1.0 in each. All paired effects were identical, so the empirical 95% interval
is [1, 1]; this point interval does not quantify uncertainty on unseen seeds.
The delayed policy is a simple fixed-timing control. This screen shows a
consequential supply window for these scripted policies, not that a model can
infer or reason about the forager. Model confirmation remains closed.

All action schedules and non-timing terminal score fields passed fresh replay.
A separate raw audit reconstructed the decisions from the preceding public
observation, checked 12,196 sampled timing windows and 540 offered actions,
and compared the four initial views and prompts within each seed and pool
(180 comparisons). At the first observation at or after tick 400, all 60
forager cases showed the target patch empty, while all 60 no-forager controls
showed stock remaining. A bounded simulator test separately checks consumption
in the reachable patch.

The table below gives medians across the 30 episodes in each arm. Observations
are dispatched observation calls; their gap is the median within each episode,
then across episodes. Actions count gather, process and deposit commands.
There is one controlled scientist, so team and scientist counts coincide.

| Timing pool | World | Policy | Observations | Observation gap, ticks | Actions |
| --- | --- | --- | ---: | ---: | ---: |
| Luna-derived | Forager | Prompt | 37 | 12 | 3 |
| Luna-derived | Forager | Delayed | 40.5 | 12 | 0 |
| Luna-derived | No forager | Prompt | 37 | 12 | 3 |
| Luna-derived | No forager | Delayed | 37 | 12.5 | 3 |
| Sol-derived | Forager | Prompt | 57 | 9 | 3 |
| Sol-derived | Forager | Delayed | 60 | 9 | 0 |
| Sol-derived | No forager | Prompt | 57 | 9 | 3 |
| Sol-derived | No forager | Delayed | 57 | 9 | 3 |

The provider was fake, with no hosted model calls or model cost. Its synthetic
token counts are not model cost estimates. The timing pools were collected
under earlier inputs; the Sol pool is an allowance-censored prefix, and neither
pool distinguishes provider, network and reasoning time.

The frozen producer is `archive/forager-carrier-screen-20261104`. Raw traces,
results, source pools, simulator, producer files, audit output and replay logs
are archived under `forager-carrier-screen-20261104` in the private run bucket.
The archive contains 798 objects. The SHA-256 of `SHA256SUMS` is
`1ab622e225ae0b786c8d4fff58ea323c194ffecd24a7b0be5876d96427c9b7ee`.
The downloaded manifest matched, and a 33-file sample restored from S3 passed
its checksums and all eight seed-7101 replays.

The traces name absolute episode paths from the original checkout. A separate
hash-checked relocation replay points each trace to its archived config while
retaining the original config fingerprint. All 240 episodes passed this second
replay. Negative controls with an altered config or a missing episode were
rejected. After
restoring the archive and checking `SHA256SUMS`, run from the repository root
at the producer tag. The audit and replay helpers are in the archive because
they were written after the screen:

```sh
chmod +x /path/to/restored/data/thaw-sim
.venv/bin/python /path/to/restored/data/source/audit.py \
    --out-dir /path/to/restored/data --sources /path/to/restored/data/sources
.venv/bin/python /path/to/restored/data/source/replay_restored.py \
    --data /path/to/restored/data --sim-binary /path/to/restored/data/thaw-sim --workers 6
```

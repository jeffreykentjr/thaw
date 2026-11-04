# Flooded-route source selection: scripted screen

The [preregistered screen](../../../docs/reboot/flood_route_calibration.md)
completed all 240 episodes on fresh development seeds 7201 through 7230.
Each of the two historical sampled-delay pools passed the scripted gate:

| Policy | Flood | No flood |
| --- | ---: | ---: |
| Choose an open source | 30/30 wins | 30/30 wins |
| Choose the preferred source without replanning | 0/30 wins | 30/30 wins |

The mean paired success interaction was 1.0 in each pool. All paired effects
were identical, so the empirical 95% interval is [1, 1]; this point interval
does not quantify uncertainty on unseen seeds. The fixed policy is deliberately
simple and does not replan after a refusal. This result tests selecting an
alternate source from a visible route closure, not recovery, a detour to the
same destination or model reasoning. Model confirmation remains closed.

Every action schedule and non-timing terminal score passed fresh replay. A
separate raw audit reconstructed decisions from preceding public observations,
checked 12,020 sampled timing windows and 960 actions, and compared the four
initial views and prompts within each seed and timing pool (180 comparisons).
All 60 fixed-policy flood cases made a blocked move. The route-aware policy
selected an open route in each case.

The median observation counts, observation gaps and action counts per episode
were respectively 36, 13.5 ticks and 5 for the Luna-derived pool and 54, 9 ticks
and 5 for the Sol-derived pool in each completing arm. The fixed flood arms
had medians 40, 12.5 ticks and 1, and 58.5, 9 ticks and 1, respectively.
The provider was fake, with no hosted model calls or model cost. The timing
pools were collected under earlier inputs; the Sol pool is an allowance-censored
prefix, and neither pool separates provider, network and reasoning time.

The frozen producer is `archive/flood-route-screen-20261104`. Raw traces,
results, source pools, simulator, producer files, audit output and replay logs
are archived under `flood-route-screen-20261104` in the private run bucket.
The archive contains 797 objects. The SHA-256 of `SHA256SUMS` is
`069417f69688cee08a7b0d7b06f963e9f2c3cb8f28019c6df7f4ef21722d85d4`.
The downloaded manifest and 34 sampled files matched their checksums; all eight
seed-7201 episodes replayed after restoring the executable permission, which
S3 does not preserve. The first attempt before `chmod` could not start the sim.

The traces name absolute episode paths from the original checkout. A separate
hash-checked relocation replay points each trace to its archived config while
retaining the original config fingerprint. All 240 episodes passed this second
replay. Negative controls with an altered config or a missing episode were
rejected. After restoring the archive and checking `SHA256SUMS`, run from the
repository root at the producer tag. The audit and replay helpers are in the
archive because they were written after the screen:

```sh
chmod +x /path/to/restored/data/thaw-sim
.venv/bin/python /path/to/restored/data/source/audit.py \
    --out-dir /path/to/restored/data --sources /path/to/restored/data/sources
.venv/bin/python /path/to/restored/data/source/replay_restored.py \
    --data /path/to/restored/data --sim-binary /path/to/restored/data/thaw-sim --workers 6
```

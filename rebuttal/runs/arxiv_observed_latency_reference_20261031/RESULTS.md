# Observed-delay scripted reference diagnostic

All 72 declared episodes completed with saved command replays matching their
final scores and every scored metric record. The accepted denominator is 72 episodes on six world seeds,
not the 216 simulator attempts. Two earlier 72-cell instrument attempts remain
excluded, incomplete and unaggregated, with five and one replay failures.
The diagnostic makes zero model calls, costs zero model dollars, and admits no
model confirmation or task modifier. Full fresh verification and independent
corpus acceptance are recorded alongside this report.

One existing full-vision scripted supply policy uses four separately frozen
hosted timing pools. These are timing-source labels, not the controllers making
decisions in these free episodes. Scheduling differs between centralized and
separate-controller setups; the table cannot isolate an architecture effect.

| Timing source | Scripted scheduler | Charged ticks per second | Episodes | Wins | Median survival fraction | Median team command gap, ticks |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Luna | Centralized | 8 | 6 | 0 | 0.8339 | 26.5 |
| Luna | Centralized | 16 | 6 | 0 | 0.4344 | 43.5 |
| Luna | Centralized | 32 | 6 | 0 | 0.2249 | 79.5 |
| Luna | Separate | 8 | 6 | 4 | 1.0000 | 26.75 |
| Luna | Separate | 16 | 6 | 0 | 0.6450 | 34.5 |
| Luna | Separate | 32 | 6 | 0 | 0.3802 | 54.75 |
| Sol | Centralized | 8 | 6 | 6 | 1.0000 | 23 |
| Sol | Centralized | 16 | 6 | 0 | 0.7555 | 30.5 |
| Sol | Centralized | 32 | 6 | 0 | 0.4263 | 43.75 |
| Sol | Separate | 8 | 6 | 3 | 0.9783 | 25.75 |
| Sol | Separate | 16 | 6 | 0 | 0.7880 | 30 |
| Sol | Separate | 32 | 6 | 0 | 0.5010 | 38.75 |

Every reference episode ends with a scored win or loss; none is censored.
All 48 episodes at sixteen or thirty-two charged ticks per sampled second
lose under this one reference. At eight, holding depends on the timing source
and scheduler. This is a six-seed development diagnostic, not a significance
test, model ranking, or difficulty calibration for every mechanic. The command-gap column is the median of the six episode median team gaps.
Per-scientist cadence, all command counts and billed windows remain in the rows.
Complete synthetic token totals remain in the raw runner results and traces. Hosted timing-source costs are separate.

Luna pools span their original scored horizons; both Sol pools are allowance-
censored source prefixes. Independent draws reproduce these finite marginal
samples, including summaries, rather than an episode-wide or chronological
latency distribution, seat correlation, cache history or provider queueing.
Queueing, network and hidden reasoning remain unattributed. Each pool has only
one source episode. Delay windows are not additional independent world seeds.

Terminal recording repairs retain genuine submitted commands and explicitly
mark undelivered acknowledgements. Replay permits the documented narrow final
pending-move/terminal-wrapper projection and retains its details. Actual charged
ticks, clipping, response counts, synthetic tokens, reward totals and unscored
physical tails can vary with terminal delivery. Equality of those whole-trace
counters is not claimed. `attempt_comparison.json` preserves differences while
checking scored worlds, scored submitted commands, common sampled delays,
requested ticks and fractional carries against both excluded attempts.
Score/metric equality here uses the established witness projections: metric
hashes omit wall_time_ms and decision_latency_us; score hashes omit
action_staleness_mean and the three decision_latency percentile fields.
This does not assert terminal full-snapshot equality or equality of the omitted
fields.

Reproduce the full fresh source/draw/readout/replay audit from the recorded
runner checkout, with the archived raw files restored at their recorded paths:

```sh
.venv/bin/python tools/experiments/run_observed_latency_reference.py \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir ~/Documents/scratch/thaw-observed-latency-reference/rebuttal/runs/arxiv_observed_latency_reference_20261031/run_verified \
  --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --check
```

The recorded runner is `5f84f1469d38a324a7c7d896d1b4fe57710e0249`.
The command reader binds absolute paths, so this is a recoverable internal
artifact audit, not a path-independent public dataset release. From any checkout
with the retained three attempts and dependencies, the separate comparison is:

```sh
.venv/bin/python rebuttal/runs/arxiv_observed_latency_reference_20261031/compare_attempts.py \
  --batch-dir /path/to/restored/arxiv_observed_latency_reference_20261031 --check
```

The raw archive includes 1080 artifact payloads from all three attempts and
the pinned executable: 1081 objects, 2232693530 bytes. The twenty-one small
declaration, row, report and source-pool files are committed in Git. Recovery
requires both Git metadata and the raw archive.
`archive_verification.json` records object versions and downloaded size/hash
checks. It preserves failed replay outputs without rewriting their status.

Next, establish a holding baseline with matched competent and naive scripts
under the observed delays, starting the free work at the historical eight-tick
charge rate. No rate is selected for a paid model campaign here. Mechanic-specific
minimum-effect, attribution and identifiability gates still apply; the failed
resource/thaw redesign is not reopened. The approved hosted-source work remains
closed at 44.0127158735 USD of 100 USD, with no further paid call in this diagnostic.

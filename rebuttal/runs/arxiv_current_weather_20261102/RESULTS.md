# Current-interface route weather: scripted reference result

The 240-cell free evaluation completed without instrument errors. Both
historical timing pools passed the preregistered scripted reference gate. In
each pool, the weather-aware team won all 30 seeds with and without weather;
the static team won all 30 without weather and lost all 30 with it. The paired
survival interaction was 12,934 ticks for every seed, above the 1,800-tick
minimum. Each required holding arm survived all 18,000 ticks; static-on lost
at tick 5,066. The constant paired contrast has no nondegenerate bootstrap
interval.

| Timing pool | Team | Weather | First power route | Slow-route observations | Median power deposits | Median team gap | Median scientist gaps |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| Luna | Aware | Off | zone 3, 30/30 | 0 | 59 | 28 | 42, 41 |
| Luna | Aware | On | zone 4, 30/30 | 0 | 36.5 | 31 | 42, 44.5 |
| Luna | Static | Off | zone 3, 30/30 | 0 | 59 | 28 | 42, 41 |
| Luna | Static | On | zone 3, 30/30 | 10,411 | 0 | 42 | 42.5, unavailable |
| Sol | Aware | Off | zone 3, 30/30 | 0 | 63 | 25 | 34.5, 34 |
| Sol | Aware | On | zone 4, 30/30 | 0 | 41 | 27 | 35, 39 |
| Sol | Static | Off | zone 3, 30/30 | 0 | 63 | 25 | 34.5, 34 |
| Sol | Static | On | zone 3, 30/30 | 14,789 | 0 | 34 | 34.5, unavailable |

Slow-route observations are summed across the 30 episodes and both scientists.
Deposits and command gaps are medians of episode-level values; gaps are in ticks.
The unavailable scientist gap means that scientist did not have enough landed
commands to calculate one. All decisions were scripted fake-provider calls:
actual model calls and cost were zero, and synthetic token counts are not costs.

The independent review recomputed all outcomes and contrasts from the raw
runs, inspected eight route traces, rejected altered policy and timing inputs,
and reproduced one aware win and one static loss with fresh replays. All 240
sessions passed their immediate exact replay. The separate local full checker
also revalidated the historical timing sources and freshly replayed every cell,
with matching action schedules, terminal scores and metric hashes.

These results establish a contrast for this specific route and the two scripts.
The repeated contrasts were identical across all world seeds. The timing pools
came from earlier model contexts and do not measure latency under the revised
instructions. Neither this result nor the earlier weather screen admits model
confirmation; that needs its own matched timing, sample-size and budget plan.

The exact producer is `archive/weather-current-source-20261102`. The raw corpus,
its per-file SHA-256 list, and the current simulator are archived under
`s3://thaw-reboot-runs-ACCOUNT_ID/fedora-arxiv-weather-current-20261102/`.
The archive has 1,209 objects totaling 5,861,691,306 bytes. A downloaded
configuration declaration and simulator matched their original SHA-256 values.
The original timing-source batches and their simulator are separate inputs.
The [preregistration](README.md) states the complete design and thresholds.

To reproduce the full check, restore the archived run directory, the archived
current simulator, and the two historical source batches and their original
simulator. The source batches must currently be restored at the absolute paths
recorded in `declaration.json`; the checker reads those paths from the record.
At the preserved producer revision, run from the repository root:

```sh
.venv/bin/python tools/experiments/run_weather_supply.py --check \
  --out-dir /path/to/arxiv_current_weather_20261102 \
  --source-batch /path/to/arxiv_clock_source_context_v3 \
  --source-batch /path/to/arxiv_clock_source_sol_coverage_v1 \
  --source-sim-binary /path/to/original-thaw-sim \
  --sim-binary /path/to/current-thaw-sim
```

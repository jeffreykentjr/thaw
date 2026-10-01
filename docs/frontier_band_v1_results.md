# Frontier band results: frontier_band_v1

> HISTORICAL. Rescue-era frontier band output (August 2026). It stays at this path because `tools/rebuttal/analyze_frontier_band.py` and the paper record link to it. Index of historical docs: `docs/archive/README.md`.

Win-rate is over VALID runs (win|loss); provider_failure is reported but excluded from the denominator (preregistration). `median_call_gap` is the measured K-equivalent dispatch gap (ticks) for the D1 overlay -- place it on the scripted sweep's realized-cadence axis (plain heuristic wins at realized ~25-28 ticks; max viable dispatch gap ~40).

| condition | n | win | loss | prov_fail | win_rate(valid) | median_call_gap | mean_survival | mean_deposits | mean_calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_16hz | 10 | 0 | 10 | 0 | 0.00 | 50.0 | 4433 | 4.5 | 61 |
| luna_24hz | 10 | 0 | 10 | 0 | 0.00 | 60.0 | 4452 | 3.4 | 43 |
| luna_32hz | 10 | 0 | 10 | 0 | 0.00 | 102.0 | 4377 | 2.0 | 29 |
| luna_40hz | 10 | 0 | 10 | 0 | 0.00 | 105.0 | 4238 | 1.6 | 25 |
| terra_16hz | 10 | 0 | 10 | 0 | 0.00 | 27.0 | 5606 | 13.2 | 176 |
| terra_24hz | 10 | 0 | 10 | 0 | 0.00 | 39.5 | 5151 | 9.4 | 112 |
| terra_32hz | 10 | 0 | 10 | 0 | 0.00 | 52.0 | 4940 | 7.1 | 81 |
| terra_40hz | 10 | 0 | 10 | 0 | 0.00 | 63.0 | 4528 | 5.8 | 61 |

Band totals: 0/80 wins over valid runs, 0 provider failures excluded.

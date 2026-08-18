# Frontier band results: frontier_band_paused_v1

Win-rate is over VALID runs (win|loss); provider_failure is reported but excluded from the denominator (preregistration). `median_call_gap` is the measured K-equivalent dispatch gap (ticks) for the D1 overlay -- place it on the scripted sweep's realized-cadence axis (plain heuristic wins at realized ~25-28 ticks; max viable dispatch gap ~40).

| condition | n | win | loss | prov_fail | win_rate(valid) | median_call_gap | mean_survival | mean_deposits | mean_calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| luna_24hz | 10 | 0 | 10 | 0 | 0.00 | 16.0 | 4519 | 8.6 | 53 |
| luna_32hz | 10 | 0 | 10 | 0 | 0.00 | 16.0 | 4731 | 10.4 | 59 |
| terra_24hz | 10 | 0 | 10 | 0 | 0.00 | 16.0 | 5944 | 17.5 | 92 |
| terra_32hz | 10 | 0 | 10 | 0 | 0.00 | 16.0 | 5842 | 16.3 | 87 |

Band totals: 0/40 wins over valid runs, 0 provider failures excluded.

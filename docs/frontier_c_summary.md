# Workstream C - LLM latency arm: consolidated results

Free frontier models (Terra/Luna) on route_phased, n=10. All numbers are over valid runs; 0 provider failures anywhere.

## C2 - matched paused vs continuous (#192)

Same models, rates, seeds. Continuous = C1 realtime cells; paused = synchronous + no-realtime.

| cell | continuous W/L | cont. survival | cont. deposits | paused W/L | paused survival | paused deposits | survival delta |
|---|---|---:|---:|---|---:|---:|---:|
| terra_24hz | 0/10 | 5151 | 9.4 | 0/10 | 5944 | 17.5 | +793 |
| terra_32hz | 0/10 | 4940 | 7.1 | 0/10 | 5842 | 16.3 | +902 |
| luna_24hz | 0/10 | 4452 | 3.4 | 0/10 | 4519 | 8.6 | +67 |
| luna_32hz | 0/10 | 4377 | 2.0 | 0/10 | 4731 | 10.4 | +354 |

**Finding:** pausing the clock raises survival and deposits but yields 0/40 wins. Latency is necessary but not sufficient; removing it does not make frontier control succeed.

## C3 - paired latency injection (clean causal test)

One model (Terra) at 24 Hz, same seeds; native vs +0.854 s injected delay (targets Luna's ~60-tick gap).

| arm | W/L | median call gap | survival | deposits |
|---|---|---:|---:|---:|
| terra native | 0/10 | 39.5 | 5151 | 9.4 |
| terra +0.854s | 0/10 | 58.0 | 4729 | 6.5 |
| (luna native, ref) | 0/10 | 60.0 | 4452 | 3.4 |

**Finding:** injecting latency at fixed model quality (gap 40->58 ticks) lowers survival (5151->4729) and deposits. Terra-with-Luna's-latency (4729) approaches but stays above Luna native (4452), so latency explains most of the Terra-Luna gap with a small residual capability difference.


# Seasonal supply development follow-up

Two free development probes varied the earlier seasonal cache-handoff task.
Each used seeds 9010 and 9011, both recorded per-scientist timing pools, a
quantity-waiting policy and an immediate-gather policy, and a flat-growth
control with the same long-run average growth rate. The task asks two
scientists to deliver four FilterCompound units. A policy described here as
waiting waits until its visible resource estimate reaches 4.5 units; it does
not infer the season or predict future growth.

| Season length and deadline | Timing pool | Seasonal waiting | Seasonal immediate | Flat waiting | Flat immediate |
| --- | --- | --- | --- | --- | --- |
| 80 and 220 ticks | Luna | 0/2 | 0/2 | 2/2 | 2/2 |
| 80 and 220 ticks | Sol | 2/2 | 2/2 | 2/2 | 2/2 |
| 120 and 260 ticks | Luna | 1/2 | 1/2 | 2/2 | 2/2 |
| 120 and 260 ticks | Sol | 2/2 | 1/2 | 2/2 | 2/2 |

All 32 episodes reached the deadline and passed action, score and metrics
replay. The records are [period80.jsonl](period80.jsonl) and
[period120.jsonl](period120.jsonl). This is a small exploratory sample, not a
predeclared calibration, held-out evaluation or model result. It does not show
a stable benefit from waiting or establish seasonal reasoning. The Sol timing
pool is an allowance-censored historical prefix. No hosted model calls were
made. The [earlier probes](../arxiv_season_supply_dev_20261103/RESULTS.md)
remain separate.

The source checkout was `b77088b1f`; the release simulator SHA-256 was
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
The [two producer scripts](season-supply-dev-80-220-20261104.py) and
[second schedule](season-supply-dev-120-260-20261104.py) adapt the earlier
probe and inject [this scripted fake-provider policy](season-supply-probe-agent.py).
In a fresh checkout with the same simulator built at the path named by the
scripts, copy those three files into `target/` and run each producer with
`PYTHONPATH=. .venv/bin/python target/<producer>.py`. The producers require
new output directories, write raw traces locally, and replay every episode.
The matched configs differ in the seasonal schedule and corresponding flat
rate; scripts retain the exact generated inputs and the two source-pool paths.

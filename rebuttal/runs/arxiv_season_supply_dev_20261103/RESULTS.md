# Seasonal supply development probes

These free probes explored a two-scientist cache handoff using a visible
Xenoflora node with an alternating dormant and fast-regrowth cycle. One
reference waited for at least 4.5 units before gathering; the other gathered
as soon as offered. The flat control used the same long-run average growth
rate. The first four-cell probe used seed 9001, the Luna timing sample, a
three-unit delivery goal and a 350-tick deadline. Both references met the goal
in both worlds, so it showed no success contrast.

A development redesign used a four-unit goal and a 290-tick deadline. On
seed 9002 with the Luna sample, both flat controls and the seasonal waiting
team succeeded; the seasonal immediate team did not. The same settings on
fresh seeds 9003 and 9004 did not show a stable advantage:

| Timing sample | Seasonal waiting | Seasonal immediate | Flat waiting | Flat immediate |
| --- | --- | --- | --- | --- |
| Luna | 1/2 | 1/2 | 2/2 | 2/2 |
| Sol | 2/2 | 1/2 | 2/2 | 2/2 |

All 24 episodes reached a terminal outcome and replayed their recorded actions,
metrics and scores. These are small development samples, not a predeclared
calibration or model result. The reference policy was injected into the fake
provider for the probe; trace policy labels name that injection point rather
than a registered production policy. The seasonal setup is not admitted as a
benchmark from these results. No model calls were made.

The configs, scripts, traces, replay reports and input hashes are in the
private [run archive](../../../docs/reboot/run_archive.md) under
`season-supply-dev-20261103`. The exact checkout is retained at tag
`archive/season-supply-dev-20261103`; the small probe scripts are archived with
the data. The generated episode paths in these development traces are absolute,
so replay after relocation needs those paths restored. The Sol pool is an
allowance-censored historical prefix.

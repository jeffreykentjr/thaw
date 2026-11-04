# Fog source reporting versus independent exploration

The fresh-seed diagnostic completed all 240 scripted episodes. Both the
reporting team and the silent exploring team won every case in each recorded
timing pool. On pairs where both teams won, the median delivery-time difference
(explorer minus reporter) was -111 ticks under Luna timing and -97 ticks under
Sol timing. Results by source location and team are in [report.json](report.json).

The explorer used its own visible sighting before gathering and sent no
messages. Every reporting win had a sighting, delivered report and receiver
uptake. The two source locations had matched prompts and policy-specific initial
views; the receiver's initial view matched across all four arms. All 240 action
schedules, terminal scores and metrics passed a separate fresh replay and raw
trace reconstruction. No hosted model calls were made.

The receiver starts exploring immediately, while the reporting receiver waits
for the scout. The explorer returns through the outpost when switching sites,
despite a direct route. This compares complete strategies with different action
timing; it does not isolate the value or cost of a message. It does not explain
past model results, establish general fog performance or admit model confirmation.
The Sol timing pool is an allowance-censored historical prefix. The screen
used the [predeclared design](../../../docs/reboot/fog_exploration_control.md).

The exact producer is `archive/fog-exploration-control-20261104`; simulator
SHA-256 was `be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
The raw bundle and development probes are in the private
`fog-exploration-control-20261104` [archive](../../../docs/reboot/run_archive.md).
All downloaded screen and development files match their recorded hashes. With a
checkout of the source tag, matching simulator and restored raw bundle, run:

```sh
.venv/bin/python rebuttal/runs/arxiv_fog_exploration_screen_20261104/audit.py \
  --checkout /path/to/tagged/checkout --out-dir /path/to/bundle \
  --sim-binary /path/to/thaw-sim
```

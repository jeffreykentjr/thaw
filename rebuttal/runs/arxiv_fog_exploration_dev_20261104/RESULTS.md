# Fog exploration development probe

This free development probe compared the existing reporting team with a silent
team whose receiver immediately explores zone 1 and then zone 2. Seeds 42 and
43, both source locations, and both historical separate-controller timing
pools produced 16 episodes. Both teams completed every mission and all 16
action schedules, scores and metrics passed replay. The exploration team sent
no messages and gathered after its own visible sighting. Its delivery preceded
the reporting team in all eight paired cases, by 41 to 171 ticks. The same
model-facing prompt and receiver's initial view matched within each four-arm
seed and timing source; each policy also had matching initial views across the
two hidden layouts.

The two policies differ in when the receiver starts moving, so this is a
comparison of complete strategies, not an isolated message-cost experiment.
These are development seeds and scripted policies, not a model result or
benchmark admission. The Sol latency pool is an allowance-censored prefix.

The local outputs and producer command remain under
`target/fog-exploration-dev-20261104` and `target/fog-exploration-dev.py`.
The simulator SHA-256 was
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
A separately declared fresh-seed diagnostic is described in the
[design](../../../docs/reboot/fog_exploration_control.md). Raw development
outputs are in the private `fog-exploration-control-20261104`
[archive](../../../docs/reboot/run_archive.md); all downloaded files match their
recorded hashes.

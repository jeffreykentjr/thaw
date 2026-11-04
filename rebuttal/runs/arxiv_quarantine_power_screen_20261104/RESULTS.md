# Lower-power-drain quarantine screen

The 240-episode scripted screen completed under both recorded timing pools and
passed its predeclared reference gate. A fresh replay and independent raw audit
passed all 240 episodes. This is not a model result or model admission.

| Timing sample | Corrupted detector wins | Corrupted blind wins | Clean detector wins | Clean blind wins | Correct / false quarantines | Paired survival effect (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna | 30/30 | 0/30 | 30/30 | 30/30 | 30 / 0 | 0.351 [0.307, 0.398] |
| Sol | 30/30 | 0/30 | 30/30 | 30/30 | 30 / 0 | 0.326 [0.282, 0.375] |

The paired effect is the detector-minus-blind difference in survival fraction
in the corrupted world minus the same difference in the clean world. It is
measured over an 18,000-tick horizon. The paired bootstrap method and 0.10
practical threshold were declared before these seeds. Each completed run passed
its action, score, metric and terminal-bounded corruption-event replay.
The separate audit verified all 60 quarantine targets and their earlier public
evidence; all 60 started in the sabotage stage. It found 66 filing attempts:
six were interrupted and retried. No false quarantine started.

The policy reads the public full station log and detects an individually
attributable spoiled deposit. This does not establish detection before
sabotage, detection with quiet logs, deception handling, or model performance.
The Sol timing pool is an allowance-censored historical prefix. No hosted
model calls were made. See the [screen design](../../../docs/reboot/surface_quarantine_power_screen.md)
for matching, seeds, witnesses and failure exit.

The exact producer is retained at `archive/quarantine-power-screen-20261104`,
and the simulator SHA-256 is
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
The run used the source tag's original development config names. The merged
configs have new development names to avoid the frozen paper's released
scenario inventory; their bytes are identical, and short actual tool runs
matched all three prompt hashes, schemas and initial views. The raw screen and
development bundles are in the private `quarantine-power-screen-20261104`
[archive](../../../docs/reboot/run_archive.md). Both downloaded manifests and
sampled traces, event logs and source files match their recorded hashes.

With the tagged producer, its timing pools and the matching simulator, replay
the recorded schedules and rerun the evidence audit locally:

```sh
.venv/bin/python tools/experiments/surface_quarantine_power_screen.py \
  --out-dir /path/to/screen --sim-binary /path/to/thaw-sim --check --fresh-replay
.venv/bin/python /path/to/audit.py /path/to/screen
```

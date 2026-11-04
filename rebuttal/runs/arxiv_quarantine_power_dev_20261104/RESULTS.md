# Lower-power-drain quarantine development probes

These are zero-cost tuning cases, not a reference gate or model result. Both
corruption worlds retain the original three-scientist map, schedule and rules;
only power drain changes from 0.0123 to 0.0105 per tick in both worlds. The
original public-input detector and blind teams are unchanged.

Four matched arms ran for each of Luna-timing seeds 7501, 7505, 7506 and
7510, and Sol-timing seeds 7506 and 7510: 24 episodes. The detector team won
and correctly quarantined the harmful scientist in all six corrupted cases;
the blind team lost each. Both teams won all clean cases and no false
quarantine occurred. Every episode passed its action, metrics, score and
terminal-bounded corruption-event replay. The four arms for each seed and
source had identical initial prompts, tool schemas, views and onset schedule.
The Sol timing pool is an allowance-censored prefix; these are scripted teams.

The two earlier supply-policy variants are rejected: always building more
reserve prevented an identifying spoiled deposit on seed 7505, and switching
to that reserve only after visible quarantine lost both tested corrupted
cases. The later adaptive-backup variant also lost both cases. Their raw
local runs remain under `target/quarantine-supply-dev-20261104`,
`target/quarantine-supply-post-quarantine-20261104`, and
`target/quarantine-supply-adaptive-20261104`.

The accepted tuning outputs are local under
`target/quarantine-power-calibration-dev-20261104` and
`target/quarantine-power-calibration-cross-20261104`. Their launch scripts are
`target/quarantine-power-calibration-dev.py` and
`target/quarantine-power-calibration-cross.py`; they call the same screen
runner and substitute the listed worlds, seeds and timing sources. The
configs used by these probes are retained in
`target/quarantine-power-dev-original-configs`. They differ from the committed
candidate files only in their inherited first-line comment; their hashes match
all 24 trace headers. The
release simulator used for the episodes and replay has SHA-256
`be4a2e6a4df01d098e351a6b9b259da2a7c6733cff8483bc9d2e65482d08a6e6`.
The raw development bundles are in the private
`quarantine-power-screen-20261104` [archive](../../../docs/reboot/run_archive.md);
the downloaded manifest and sampled files match their recorded hashes. The
separately declared [fresh-seed screen](../arxiv_quarantine_power_screen_20261104/RESULTS.md)
tested this candidate.

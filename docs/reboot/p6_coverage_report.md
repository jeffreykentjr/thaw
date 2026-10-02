# P6.5 source coverage report

Status: bounded read-only report, 2026-09-27, merged in PR #357 and on `main`.
This is a source and export accounting tool, not a new replay or dataset.

Generate a catalog with the current `tools/seat/source_catalog.py`, then pass
the reports from P6.1 and the official LeRobot verifier:

```
.venv/bin/python tools/seat/source_catalog.py rebuttal/runs \
  --out /tmp/p6_catalog.json
.venv/bin/python tools/pixel/coverage_report.py \
  --catalog /tmp/p6_catalog.json \
  --replay-report /path/to/replay/report.json \
  --export /path/to/dataset/thaw_export_manifest.json=/path/to/verification.json \
  --out /tmp/p6_coverage.json
```

`verification.json` is the saved JSON output of
`tools/pixel/verify_lerobot.py` run with the pinned official loader. Repeat
`--replay-report` and `--export` for additional inputs. The report never
starts a sim, loads a model, opens LeRobot or changes an archive. It refuses to
write its output over an input or inside the source catalog's run root.

Each `episodes` row identifies an indexed trace by batch and relative path.
The catalog now records the checksum-index digest, manifest batch ID and
simulator digest so a P6.1 report can join through its archive-index manifest,
index, trace and companion hashes, runner commit, binary digest, condition and
seed. No condition or seed is guessed from a filename. A seed remains `null`
until a verified local trace or exactly joined replay report supplies it.
If the catalog indexes the trace's matching log or metrics file, the replay
report must claim each one at that exact relative path and digest; an omitted
companion cannot clear reproduction coverage.
Reports without that source identity appear under `unmatched_replay_reports`
and do not add to source counts. An export joins through the exact replay
report hash, then checks its trace, condition, seed, source branch, source run
ID against the trace-backed P6.1 `source.run_id`, source tick rate against
both manifest rate fields, frame schedule and saved official-verifier report.
Older replay reports without `source.run_id` can still count as reproduced,
but their exports remain blocked until the replay report is regenerated.
An unmatched export appears separately and does not count as exported.

`by_condition_seed` and `totals` count indexed paths and booleans for
`attempted`, `reproduced`, `exported`, `blocked` and
`full_episode_exported`. `attempted` means an exactly joined replay report
was supplied. `reproduced` requires its two-run P6.1 gate to pass.
`exported` requires a matching manifest and a saved verifier result marked
`verified` with the same encoded artifact hashes, frame count and team size.
The verifier's `manifest_sha256` must match the exact export manifest supplied
to this report; rerun the current verifier for older results without this
field.
These stage counts can overlap: a reproduced source with a failed export is
both reproduced and blocked. Catalog block reasons remain separately visible
after a later exact replay succeeds. A missing replay or export is a `gap`,
not evidence that one was attempted and failed. `full_episode_exported`
requires capture ticks from the first to last snapshotable source tick at
the declared frame interval; a two-frame terminal sample counts as exported
but not full-episode exported.

This tool trusts the supplied replay and saved official-verifier reports as
local records. It parses and hashes each input from one read of its bytes, then
preserves source, renderer and export digests for audit. It does not rerun the
simulator, inspect MP4 bytes or independently prove that a historical run used
the asserted binary.
No historical coverage is inferred from a static catalog eligibility row.
The currently verified P4 `quiet_luna` source has one full exact replay and a
two-frame terminal export. P1-P3 original simulator bytes are still absent in
the searched locations, and broad P1-P4 full-episode and message-rich export
coverage remain open.

An earlier read-only local check joined the P4 source's replay and two-frame
dataset after rerunning the official loader verifier. It reported 496 indexed
paths, one attempted, one reproduced, one exported, zero full-episode exports,
and 495 catalog-blocked paths. The current exact run-ID gate requires a new
P6.1 report containing trace-backed `source.run_id` before that export can be
counted again. The earlier numbers are historical test evidence, not a current
coverage result or a claim that 496 model episodes were attempted.

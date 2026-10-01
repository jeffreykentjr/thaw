# R6 local run manifest slice

Status: provisional development slice, 2026-09-27. This extends the free B2
scripted evaluation report. It does not publish a leaderboard or admit a
benchmark result.

After the B2 command in `platform_b2_slice.md` writes `report.json`, build and
verify a manifest from the repository root:

```
.venv/bin/python tools/run_manifest.py \
    --report /tmp/thaw-b2-development/report.json \
    --out /tmp/thaw-b2-development/run_manifest.json
.venv/bin/python tools/run_manifest.py \
    --verify /tmp/thaw-b2-development/run_manifest.json
```

Schema version 1 holds one entry per scenario, partner, and seed. Each entry
keeps the model/controller, team architecture, interface, clock,
scenario/config, partner, and cost provenance fields separate. It records the
terminal outcome and survival ticks. The source B2 report, sim binary,
controller files, protocol, population, scenario sources, materialized configs,
and logs are pinned by SHA-256. A verifier checks local files and derives the
manifest again from the report, including its fixed ordering. Its canonical
manifest digest detects edited fields. Paths to the sim, report, configs, and
logs are local absolute paths, so this first verifier requires the original
run directory. Each entry retains the B2 execution command and the manifest
retains the Python version. Verification does not rerun the simulator.

The scripted run reports no metered model cost. Its `reported_cost_usd`,
`pricing_basis`, and `seat_usage` values are therefore null, including when
the local process used resources. Metered model usage is rejected until a
separate cost condition and schema can represent I9's current seat records
without labeling them as free. The manifest never estimates a price from
tokens.

The report is a fixed, public held-out-development sample. Entries remain
unadmitted and cannot establish model quality, relative difficulty, partner
robustness, or contamination resistance. Public publication and a portable
reproduction bundle require later R6 work.

## Portable evidence bundle follow-up

`tools/run_bundle.py` copies the verified local R6 manifest and every file it
pins into a content-addressed directory. Create it after the local manifest
command above, then move the directory and verify it without the original run
directory or repository checkout:

```
.venv/bin/python tools/run_bundle.py \
    --manifest /tmp/thaw-b2-development/run_manifest.json \
    --out-dir /tmp/thaw-b2-evidence
.venv/bin/python tools/run_bundle.py --verify /tmp/thaw-b2-evidence
```

`bundle.json` pins the run manifest's exact bytes and a sorted, deduplicated
inventory of the report, executable, controller and scenario sources,
materialized configs, and logs. Verification checks the run manifest digest,
every referenced artifact, copied file size and SHA-256, inventory order, and
the absence of extra or linked artifact files. Creation verifies the original
R6 manifest before and after copying and publishes the directory only after
the copied bundle passes verification. A failed copy leaves no published
bundle. The original absolute paths remain in the copied run manifest as
provenance, but verification resolves only the bundled content hashes.

This is portable byte provenance for an unadmitted free scripted development
result. It does not execute the bundled binary, rederive the B2 report after
relocation, establish an external authenticity signature, publish a
leaderboard, or qualify the result as benchmark evidence. Those remain later
R6 work.

A local free check on 2026-09-27 completed all eight B2 scripted episodes in
about 22 seconds with debug sim SHA-256
`1914ae63f7379a06ba04086bf695b549f10a372dac2a325021b6244128504f0d`.
The manifest verifier reloaded eight entries with digest
`e9622477704f3a3bdd0daf01080a8a7bfd17ec4048457a54f378ae6433fb483f`.
These temporary run files were not committed; reruns should use the commands
above and their own pinned binary.

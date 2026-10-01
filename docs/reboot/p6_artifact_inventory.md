# P6 source artifact inventory

Status: initial inventory and one verified historical source, 2026-09-27.
This is an eligibility record, not a dataset export or P1 to P4 coverage claim.
The checkout was at `d796f7a5` for the initial scan.
The owner ruled out recovering or running the original P1 to P3 Mac simulator
builds on 2026-09-28. Their indexed traces remain archival evidence, not an
active replay target.

The local checkout has committed run manifests, summaries and many `SHA256SUMS`
lists for P1 to P4. Their trace entries index 154 P1, 196 P2, 105 P3 and 41
P4 candidate file paths. None of these 496 trace files or any `.thawrec` file
was present in that checkout. These are file counts from checksum lists, not
completed episode counts; repeated or aborted runs may be included. Minimal
P3 and P4 samples were subsequently downloaded to separate `/tmp` directories.
The trace, log, metrics and recording objects are described in
`run_archive.md`. Read-only S3 listing and downloads with the reauthenticated
`AdminAccess` profile succeeded on 2026-09-27. The inspected labels contain
216 trace objects in `mac1-p1-armcheck`, 196 in `mac1-p2-phaseB`, 105 in
`mac1-p3-phaseB`, and 42 in `fedora-p4-phaseb` (one P4 object is a free fake
smoke). These object counts are not verified episode counts; `mac1-thaw-alt`
also holds 168 traces across older and mixed batches.

The committed run manifests contain `runtime.simulator_sha256`, contrary to
the initial inventory's statement that source binary digests were absent.
All 62 P1, 74 P2, 35 P3, and 37 P4 `manifest.json` files found under the
reboot run directories carry that field. Those are manifest-file counts, not
unique episodes. The digest is source-run evidence; a claim of exact
historical replay would need independently matched executable bytes.

| Source family | Local evidence | Archive label | Archive assessment |
|---|---|---|---|
| P1 fog, messaging and full-vision controls | Arm-check and phase records, manifests and checksum lists; one messaging trace was fetched and hash-checked after the initial scan | `mac1-p1-armcheck`, `mac1-p1-phaseA`, `mac1-thaw-alt` | The indexed messaging trace is available, but no matching simulator bytes were found in the searched locations. The `s1_a2` attempt has indexed trace, log and metrics. These traces remain archival. |
| P2 depletion, thaw-front, specialization and scale | Phase A and B records with runner commits and checksums; no trace fetched for this check | `mac1-p2-wp2-phaseA`, `mac1-p2-phaseB`, `mac1-thaw-alt` | Manifest digests exist. Phase B records say non-seed-1 metrics were pruned. These traces remain archival. |
| P3 fauna and joint action | Phase B manifests and `SHA256SUMS`; one gzipped trace, log and metrics sample verified outside the checkout | `mac1-p3-phaseB` | The seed-1 sample's three decoded artifacts match `SHA256SUMS`, and its 678 commands have no landing mismatch. Its manifest names simulator digest `423b4b3fd059ce307675dfb763cceaac17e1ea9e9c3172ac95d75eeb7bd8c6d9`; no matching executable was found locally. These traces remain archival. |
| P4 corruption | Phase B manifests, summaries and `SHA256SUMS`; one model source sample verified outside the checkout | `fedora-p4-phaseb` | The `quiet_luna` seed-1 sample matches its checksum index and the local release simulator matches the manifest digest. Two full replays agreed on 10,792 snapshotable ticks and captured ticks 1 and 60. Other P4 conditions remain unverified. |

## Historical simulator binary inventory

A read-only search on 2026-09-27 found three distinct simulator digests across
the 62 committed P1 manifests, five across 74 P2 manifests, one across 35 P3
manifests, and one across 37 P4 manifests. The S3 run bucket's listed keys are
all under `<label>/rebuttal/runs/`; none names `thaw-sim`, `target/release`, a
simulator binary or a binary bundle. The archive uploader copies untracked run
files from `rebuttal/runs/`, not the worktree's `target/` directory. A scan of
files named `thaw-sim` or `thaw-*sim` under the local scratch checkouts and
`/tmp` found the P4 release executable matching
`963651eb9cb775aeb9b1946e0bd0fe5a245bdbe711ee421f52e0c9e032f77a70`,
but no executable matching a P1, P2 or P3 manifest digest. The original Mac
build directory was not available on this machine.

For the P1 messaging batch `reboot_p1_B1_open_a`, the committed
`manifest.json` hashes to
`cba1293a391bc9305f038c7bc9c192a4f4305c90c177e65fd30c5ceb1b5fff14`
and is itself indexed in the committed `SHA256SUMS`, whose hash is
`3a2dfe62683d4ffdfe88ddec0ee8a4cb37f87aadf4e1b90c0d6399267f5acc9b`.
The manifest records runner commit
`c940c772e2b0d45a1bc2900dd0f2cdfbc2deffb1`, original executable path
`~/code/thaw-alt/target/release/thaw-sim`, and executable SHA-256
`f9132195d9904c086337bf017b6c315062efffdfeb9bbf9b52341f4c54057c73`.
The archive has the seed-1 attempt-1 trace at
`s3://thaw-reboot-runs-ACCOUNT_ID/mac1-thaw-alt/rebuttal/runs/reboot_p1_B1_open_a/luna_FOGOPEN_assigned16_peragentmsg/traces/luna_FOGOPEN_assigned16_peragentmsg_s1_a1.jsonl`.
The previously fetched copy hashes to the indexed
`15088c168607424a178923ceb96f7d190b623b080c940f1ea74449e9cdfc2bb8`.
That attempt has no indexed runner log. The same batch's `s1_a2` attempt has
trace, log and metrics entries in `SHA256SUMS` and corresponding S3 objects;
its indexed trace hash is
`434d180b1c2edd4d89285565bb9cc686f33e55b2263b6be1ca5f376f9476680c`.
Those `s1_a2` bytes have not been downloaded or hash-checked here. A matching
executable would be required to claim exact historical replay; recovery is
not planned.

Only the P4 sample below is counted as a verified replay source. No family is
counted as fully reproduced or exported. An archive label is a fetch location,
not proof that every seed has a complete replay source. The original binary
digest is a hard P6.1 provenance gate. `tools/seat/replay_timeline.py` enforces the supplied source
binary SHA-256 and compares two independent canonical snapshot timelines.
`--source-sim-sha256` is a caller provenance assertion: matching it to the
local executable checks the assertion against that file, but does not prove
that the original run used it. Establish that identity from independent run
records before claiming a historical export.
It records source artifact hashes, config hash, seed, runner commit when the
manifest is present, controller assignment, clock and binary hash. The sim
cannot supply a snapshot after its terminal tick, so the terminal score is
checked separately; the timeline covers every snapshotable tick.

Free `--provider fake` sessions generated with a locally hashed binary are
eligible test fixtures. They do not stand in for missing historical model
artifacts or count toward P6.5 condition coverage.

## Verified historical sample

The smallest archived P4 model trace checked was
`reboot_p4_phaseB_v1/quiet_luna`, condition
`luna6m_CORRQ_assigned24_peragentnohintnocond_seatvictimheuristic`, seed 1.
Its committed `manifest.json` is itself indexed and matches `SHA256SUMS`
(`3d746f9c...`). It records runner commit `e3a563d79ffd17071372aa53010ed08366a9b34b`
and `runtime.simulator_sha256` `963651eb9cb775aeb9b1946e0bd0fe5a245bdbe711ee421f52e0c9e032f77a70`.
The local `target/release/thaw-sim` independently hashes to exactly that
digest. The manifest's recorded simulator path names the P4 worktree's
release binary, not this current checkout path.

The trace, runner log and metrics were downloaded read-only from
`fedora-p4-phaseb` into `/tmp/thaw-p6-eligible-yrrt9i9x/`. They match their
committed `SHA256SUMS` entries, respectively
`d02582db88c485018d1d34a8ba8073f4e8dc2e9f6d221a86c6571578c20e8282`,
`548a944f92630458c626fe64ae64eab5f4e3ee8c05a8c80121a396f2965cef9e`, and
`e88fd542ade1ec8f0645b992691230cb3d41d36cdd0a260eb5e527016712a6c7`.
The trace header names `corrm3quiet_1x` at 2 ticks per second and matches the
current config hash `401e6c739f475ec30761b5dac83477c36025edae8eb9bd8d246ebf783d1fa225`.
It has 508 landed commands and no landing-field disagreements.

P6.1 replay with the matching release binary and recorded result/metrics
passed: two independent runs agreed for all 10,792 snapshotable ticks,
captured ticks 1 and 60, and found no missing capture tick. The local report
also verifies the committed manifest and each fetched artifact against
`SHA256SUMS`. Its `source.archive_index` pins manifest hash `3d746f9c...`
and index hash `3fc89bb1...`. The local report is
`/tmp/thaw-p6-eligible-yrrt9i9x/replay_indexed/report.json` with SHA-256
`78b2d4023dd651097a5fe50e9910b22674b79492e2ec4048a1f73d89b17f3762`.
This is source eligibility for one episode. Subsequent P6 WIP branches have
produced filtered views, six native frames and a two-row terminal LeRobot
sample from this source; broader condition coverage remains open.

## Machine-readable source catalog

`tools/seat/source_catalog.py` scans P1 to P4 `SHA256SUMS` files and adjacent
manifests without fetching or modifying run artifacts:

```
.venv/bin/python tools/seat/source_catalog.py rebuttal/runs --out /tmp/p6_sources.json
```

The report has one row per indexed trace path, per-condition counts, and each
indexed artifact's local hash status. `indexed_trace_paths` counts files, not
completed episodes or replays. A condition comes from the verified manifest's
`conditions` list and the trace's directory. A missing trace remains blocked
even when its expected hash is indexed. Local traces are checked against
`SHA256SUMS` before the seed is read.

The optional `--source-binary-records` JSON maps each batch path relative to
`rebuttal/runs` to `binary_path`, `sha256`, and `evidence_path`. The evidence
file is a separate JSON run record with matching `batch_id` and
`sim_binary_sha256`. The catalog also checks that digest against the verified
manifest's `runtime.simulator_sha256` and hashes the local executable. This
record is a caller-supplied provenance assertion; an archival source record
must independently establish that the historical run used the executable.
Eligibility means only that source artifacts are ready for P6.1 replay; the
catalog does not run a sim or claim exact reproduction.

To check one fetched or free trace, establish its source runner commit and sim
binary SHA-256 from the run record, then run:

```
.venv/bin/python tools/seat/replay_timeline.py TRACE.jsonl \
  --sim-binary BINARY --source-sim-sha256 SHA256 \
  --source-runner-commit COMMIT --capture-ticks 1,60 \
  --out-dir OUTPUT
```

The runner commit flag is unnecessary when the trace has an ancestor
`manifest.json` with `git.commit`. `report.json` records a blocked reason even
when the replay cannot start. A successful bundle contains `timeline.jsonl`
with every snapshotable tick's canonical and raw hashes, plus raw and canonical
Msgpack snapshots for requested capture ticks. The canonical snapshots are
full world state for downstream data export and must stay separate from a
seat's visible input. The output directory must not already exist.

For flat files fetched from an archive, also pass `--source-manifest`,
`--source-checksums`, and `--source-artifact-prefix` (the condition directory
as listed in `SHA256SUMS`). These three flags are paired. The replay refuses a
manifest, runner commit, simulator digest, batch/condition, trace, log or
metrics mismatch before it starts the sim. Its report pins the exact manifest
and checksum-index bytes and the verified relative artifact paths. The flags
identify local files supplied by the caller; pinning their hashes does not
prove that the checksum index is the Git-committed one. For an archived run,
use the committed manifest and `SHA256SUMS` path or independently establish
those files' Git blob identity before making a source-provenance claim. Free
fixtures can omit these flags and retain the explicit caller provenance
assertion.

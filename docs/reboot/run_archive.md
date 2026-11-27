# Run archive (S3)

Git holds each batch's small records (README, summaries, manifests,
analysis). The files it does not hold (model traces, runner logs, metrics
logs of model runs, recordings) are archived to S3 so another machine can
read them.

- Bucket: `s3://thaw-reboot-runs-ACCOUNT_ID` (us-east-2; private, public
  access blocked, SSE-S3 encryption, versioning on, tagged `project=thaw`).
- Access: the admin SSO profile, `AWS_PROFILE=AdminAccess-ACCOUNT_ID`
  (`aws sso login --profile AdminAccess-ACCOUNT_ID` first).
  The Fedora P4 checkout used its configured `AdminAccess` profile.
- Layout: `s3://thaw-reboot-runs-ACCOUNT_ID/<label>/rebuttal/runs/<batch>/...`,
  the same relative paths as in a checkout.
- Tool: `tools/archive_runs_s3.sh CHECKOUT LABEL [--dry-run]` uploads every
  file under `rebuttal/runs` that git does not track, except metrics logs of
  scripted cells (`heuristic*` and `dp_*` condition directories), which
  regenerate exactly from the committed code.

Fetch a batch:

```
aws s3 sync s3://thaw-reboot-runs-ACCOUNT_ID/<label>/rebuttal/runs/<batch> rebuttal/runs/<batch>
```

## What is archived

Labels start with the machine (`mac1`, the machine the reboot ran on until
2026-09-26) and name the checkout the batches ran in. A batch can appear
under two labels when it ran from two checkouts; the committed records say
which cells ran where.

| label | checkout | what it holds | objects | GB |
|---|---|---|---:|---:|
| `fedora-arxiv-matched-topups-20261127` | arXiv matched top-ups | 24 matched extensions with raw traces, metrics, launch and spend records, replay outputs and rebuilt simulators. Restored summaries match the recorded digests. | 390 | 0.410 |
| `quarantine-power-screen-20261104` | quarantine development checkout | 240-episode quarantine screen and development probes, source pools, traces, event logs and replay audit; both downloaded manifests and sampled files match | 1961 | 12.8151 |
| `fog-exploration-control-20261104` | fog exploration checkout | 240-episode fog exploration screen and development probes, inputs, traces and replay audit; all downloaded files match their recorded checksums | 1292 | 0.3494 |
| `recovery-pilot-controls-release-20261104` | main checkout | Release-build repeat of pilot controls, simulator, traces, audits and relocated replay; restored sample hashes and 24 replays pass | 451 | 0.1731 |
| `recovery-pilot-controls-20261104` | main checkout | Pilot-seed sampled and synthetic measured recovery controls, simulator, traces, audits and relocated replay; restored sample hashes and 24 replays pass | 450 | 0.4653 |
| `weather-current-20261104` | main checkout | Current-instruction weather repeat, both simulators, raw traces and full replay verification; downloaded manifest and trace match | 1211 | 6.1787 |
| `flood-recovery-screen-20261104` | main checkout | Fresh-seed flood recovery screen, source pools, simulator, traces, raw audit and relocated replay; restored sample hashes and 12 replays pass | 1157 | 0.4565 |
| `flood-route-screen-20261104` | main checkout | Fresh-seed flood route-choice screen, source pools, simulator, traces, raw audit and relocated replay | 797 | 0.4044 |
| `forager-carrier-screen-20261104` | main checkout | Fresh-seed forager supply-window screen, source pools, simulator, traces, raw audit and relocated replay; downloaded sample checksums and eight replays pass | 798 | 0.4037 |
| `repel-current-20261104` | main checkout | Current-instruction coordinated-repel repeat, simulator, fauna logs, verification log and checksums; downloaded manifest and fauna log match | 1450 | 0.7768 |
| `fog-current-20261104` | main checkout | Current-instruction fog source-reporting repeat, simulator, verification log and checksums; downloaded manifest and trace match | 1210 | 0.6478 |
| `pollution-current-20261104` | main checkout | Current-instruction pollution cleanup repeat, simulator, verification log and checksums; downloaded manifest and trace match | 1210 | 0.7150 |
| `quake-current-20261103` | main checkout | Current-instruction quake repair repeat, simulator, verification log and checksums; downloaded manifest and trace match | 1210 | 0.5912 |
| `surface-quarantine-20261103` | quarantine screen and main checkouts | incomplete eight-episode event-boundary attempt and stopped three-episode reserve-policy development check; the latter is under `development/quarantine-resilience/`; sampled rows restore matches | 97 | 0.52510 |
| `surface-quarantine-screen-20261103` | quarantine screen checkout | 80 completed scripted episodes, sources, logs, checksums and fresh replay result from the early-stopped screen; sampled rows and trace restore match | 569 | 3.65418 |
| `role-handoff-dev-20261103` | main checkout | 16 matched role-handoff development episodes, the unmatched pre-start sample and failed config-path rehearsal, with commands and traces; sampled rows restore matches | 188 | 0.03190 |
| `role-handoff-screen-20261103` | main checkout | 240 matched scripted role episodes, inputs, checksums and fresh replay; sampled rows and trace restore match | 1213 | 0.25681 |
| `role-noise-screen-20261103` | main checkout | excluded repeat using an older simulator binary; 240 episodes, inputs and checksums; sampled rows and trace restore match | 1208 | 0.25692 |
| `role-noise-current-20261103` | main checkout | 240 matched scripted role episodes with corrected instructions and current simulator, inputs, checksums, fresh replay and tool-schema check; sampled rows and trace restore match | 1210 | 0.25695 |
| `season-supply-dev-20261103` | main checkout | 24 seasonal supply development episodes, generated configs, scripts and replays; sampled rows restore matches | 144 | 0.01088 |
| `geometry-compat-20261103` | main checkout | eight matched role episodes before and after the geometry option, inputs and comparison; sampled rows restore matches | 97 | 0.01777 |
| `mac1-thaw-alt` | the coordinator's checkout | paper-era runs (guided, frontier, compaction and cost-floor probes, jev), P0 fairness, P1 phase A (A6, A7), P2 phase A step A4 | 1045 | 2.15 |
| `fedora-arxiv-research-choice-incomplete-20261102` | research-choice checkout | first incomplete 240-cell attempt, raw evidence and simulator | 1211 | 1.22626 |
| `fedora-arxiv-research-choice-incomplete-v3-20261102` | research-choice checkout | second incomplete 240-cell attempt, raw evidence and simulator | 1211 | 1.22669 |
| `fedora-arxiv-research-choice-stopped-v4-20261102` | research-choice checkout | stopped 24-cell attempt, raw evidence and simulator | 138 | 0.14060 |
| `fedora-arxiv-research-choice-barrier-20261102` | research-choice checkout | accepted 240-cell scripted screen, raw evidence, SHA-256 list and simulator; sampled download matches | 1211 | 1.22641 |
| `mac1-thaw-integrate` | the integration checkout | P1 and P2 phase A scripted runs (logs), the DEP batches | 3812 | 0.92 |
| `mac1-p1-armcheck` | P1 arm-check agent | `reboot_p1_armcheck_v1` (Luna and fake runs behind `p1_arm_check.md`) | 1273 | 6.03 |
| `mac1-p1-phaseA` | P1 phase A agent | `reboot_p1_phaseA_*_v2` logs | 4086 | 0.52 |
| `mac1-p2-wp2-phaseA` | P2 WP2 agent | `reboot_p2_phaseA_*_v1` logs | 10368 | 1.46 |
| `mac1-p2-phaseB` | P2 phase B agent | `reboot_p2_phaseB_v1`, `reboot_p2_terra_v1`: Luna and Terra traces | 448 | 0.21 |
| `mac1-roster` | roster agent | `reboot_roster_check_v1`, `reboot_roster_bridges_v1`: GPT-5.6, GPT-6 and Opus 5.5 traces | 242 | 0.25 |
| `mac1-gpt6-debug` | GPT-6 debugging agent | `reboot_gpt6_debug_v1`: GPT-6 traces on Converse and Mantle | 107 | 0.18 |
| `mac1-p3-phaseB` | P3 phase B agent | `reboot_p3_phaseB_v1`: GPT-5.6 Luna, GPT-6 Luna medium and GPT-6 Sol traces (gzipped), runner and sim logs, fauna logs, seed-1 metrics logs | 333 | 0.14 |
| `fedora-p4-phaseb` | P4 isolated worktree | `reboot_p4_phaseA_free_v1` A7 fake traces and `reboot_p4_phaseB_v1` GPT-6 raw traces, sim and runner logs, metrics, local fake smoke | 457 | 2.04 |
| `mac-thaw-runs-arxiv-supp` | `thaw-runs` (`arxiv/supplementary-runs`) | summary-length test and GPT-6 Luna on every modifier: traces, sim and runner logs, metrics, fauna logs | 1176 | 1.54 |
| `mac-thaw-4sci-arxiv-supp` | `thaw-4sci` (`arxiv/four-scientist-setup`) | four-scientist GPT-6 Luna runs: traces, logs, metrics, fauna and corruption logs | 1338 | 1.82 |
| `mac-thaw-fork-arxiv-supp` | `thaw-fork` (`arxiv/fork-resume`) | fork-and-inject alert experiment: source traces, branch traces and logs (checkpoints included) | 754 | 0.71 |
| `fedora-arxiv-clock-source-v1-20261031` | main checkout, batch-only archive staging | four allowance-censored measured-clock sources: GPT-6 Luna and Sol, central and separate controllers; traces, logs, metrics and replay logs, with all four trace hashes verified after fetch | 20 | 0.00446 |
| `fedora-arxiv-clock-source-context-v3-stopped-20261031` | main checkout, batch-only archive staging | original stopped Luna batch, both raw sources, original failed replay log, new revalidation replay logs and pinned simulator; all objects verified by versioned download | 13 | 1.28371 |
| `fedora-arxiv-clock-source-sol-coverage-v1-20261031` | main checkout, batch-only archive staging | two allowance-censored Sol sources, traces, logs, metrics, replay logs and pinned simulator; all objects verified by versioned download | 11 | 0.63168 |
| `fedora-arxiv-observed-latency-reference-20261101` | observed-delay diagnostic checkout, batch-only archive staging | final 72 free reference episodes, two excluded 72-cell instrument attempts and pinned simulator; all objects verified by versioned download | 1081 | 2.23269 |
| `fedora-arxiv-observation-holding-20261101` | main checkout, batch-only archive staging | 120 free observation-only supply episodes, three excluded four-cell rehearsals and pinned simulator; all objects verified by versioned download | 661 | 3.42604 |
| `fedora-arxiv-weather-supply-initial-20261101` | weather supply checkout, batch-only archive staging | accepted 240-cell initial weather screen, excluded 240-cell instrument attempt, eight rehearsal and eight failed-test development episodes with exact sources, diagnostic evidence and both pinned simulators; all objects verified by versioned download | 2602 | 10.41285 |
| `fedora-arxiv-weather-supply-easier-20261101` | frozen weather checkout, batch-only archive staging | accepted 240-cell preset, excluded 240-cell instrument attempt, receipt diagnostics, independent raw audit and fresh replay reports, exact commands and both pinned simulators; all objects verified by versioned download | 2768 | 12.03235 |
| `fedora-arxiv-storage-handoff-20261103` | storage calibration checkout | 240 free cache-handoff episodes, original and corrected reports, full replay audit, checksum list and simulator; sampled download matches | 1212 | 0.441 |
| `fedora-arxiv-commander-weather-20261103` | commander weather checkout | 720 free reference episodes, original and repaired reports, audit logs, checksum list and simulator; sampled restore matches | 3621 | 11.728 |
| `fedora-arxiv-storage-inference-20261103` | storage inference checkout | 240 free scripted inference episodes, exact replay audit, checksum list and simulator; sampled restore matches | 1211 | 0.267 |
| `fedora-arxiv-fog-sighting-20261103` | fog sighting checkout | 240 free scripted communication episodes, independent raw and replay audits, checksum list and simulator; sampled restore matches | 1213 | 0.355 |
| `fedora-arxiv-weather-current-20261102` | current-interface weather checkout | 240 free scripted episodes, raw evidence, SHA-256 list and current simulator; sampled download matches | 1209 | 5.86169 |
| `fedora-arxiv-pollution-cleanup-failed-20261103` | pollution calibration staging | rejected 240-episode attempt, inputs, logs, checksums and simulator; sampled download matches | 1214 | 0.40181 |
| `fedora-arxiv-pollution-cleanup-redesign-20261103` | pollution calibration staging | accepted 240-episode screen, independent audit, replay, checksums and simulator; sampled download matches | 1216 | 0.42246 |
| `fedora-arxiv-repel-coordination-20261103` | wildlife calibration staging | 240-episode screen, independent audit, replay, checksums and simulator; sampled download matches | 1454 | 0.48406 |
| `fedora-arxiv-quake-repair-20261103` | repair calibration staging | 240-episode screen, independent audit, replay, checksums and simulator; sampled download matches | 1218 | 0.59090 |

Uploaded 2026-09-25. The P4 calibration is scripted only; its rows are committed under `docs/reboot/p4_wp2/` and it has nothing to archive.

The `fedora-p4-phaseb` upload completed 2026-09-26. Remote recursive listing
reported 457 objects and 2,041,713,996 bytes. A `HeadObject` check found
the Sol quiet-member seed-8 trace at its expected key. Small summaries,
manifests, checksums, analysis and the spend ledger are committed in git.

The three `arxiv-supp` uploads completed 2026-09-29, one per checkout, with
the object counts and sizes the script reported. Summaries, manifests,
reports, analysis and the spend ledgers of these batches are committed in git
on `arxiv/platform-paper`.

## Media

Large media (videos and full-resolution renders) are kept out of git and
backed up here at milestones, under `media/<label>/`.

| label | what it holds | objects | GB |
|---|---|---:|---:|
| `promo-2026-10-01` | the game-look promo set: the sizzle reel (`reel/`), twelve 1080p clips (`clips/`), the 4K hero PNGs and HUD frames (`stills/`), and the studio renders with their Blender scripts (`showcase/`). JPEG copies are committed in `docs/promo/`. | 85 | 0.61 |

Uploaded 2026-10-01 with `aws s3 sync` (profile `AdminAccess`); the recursive
listing reported 85 objects and 605,670,833 bytes, matching the local file
count. Fetch with
`aws s3 sync s3://thaw-reboot-runs-ACCOUNT_ID/media/promo-2026-10-01 thaw-promo`.

The October 31 latency-source upload contains 20 objects and 4,459,496 bytes.
All four source traces were fetched back and matched the hashes in their frozen
pools. The [batch record](../../rebuttal/runs/arxiv_clock_source_v1/README.md) and
[verification](../../rebuttal/runs/arxiv_clock_source_v1/archive_verification.json)
retain the exact keys and version IDs. All sources are allowance-censored and
remain development timing samples.

The failed longer-source raw receipt, logs and metrics are archived as
`fedora-arxiv-clock-source-context-v2-failed-20261031`: four objects, 99333 bytes.
The trace download SHA-256 matches the local original; see the verification
record in `rebuttal/runs/arxiv_clock_source_context_v2/archive_verification.json`.

The October 31 longer clock sources preserve the stopped launch history and
its separate Luna revalidation. The Sol coverage batch launches only the two
settings that never ran in that stopped batch. Every raw archive object,
including both copies of the pinned simulator, was downloaded at its recorded
S3 version and matched by full SHA-256 and size. The batch records retain
`archive_verification.json` and independent source/cost reviews. These are
latency-source records, not new model-performance or architecture results.


The observed-delay reference archive holds 1080 cell payloads and the pinned
executable, totaling 2232693530 bytes. Its twenty-one small declaration, row,
report and frozen-pool files are committed in Git. Every payload was downloaded
at its recorded object version and matched its original byte count and SHA-256;
[the verification record](../../rebuttal/runs/arxiv_observed_latency_reference_20261031/archive_verification.json)
contains the restore identities. The accepted diagnostic denominator is 72,
with 144 retained excluded instrument attempts, not 216 independent episodes.
The [result and limits](../../rebuttal/runs/arxiv_observed_latency_reference_20261031/RESULTS.md)
retain zero model calls and the private archive and absolute-path recovery limits.

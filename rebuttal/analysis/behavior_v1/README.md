# Behavior analysis v1: provenance

Exploratory, complete-coverage characterization of agent behavior in the
archived Thaw episodes, with a pre-registered rubric and a supplementary
metric harvest. Plan of record: the milestone list in the first commit
message of this directory; final report in
docs/experiments/behavior_characterization.md.

## Corpus

- Source: s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/ (us-east-2).
- Listing snapshot: 2026-09-10T11:48:29Z (index/s3_listing_snapshot.txt, 17758 objects,
  12.1 GB). S3 LastModified is the upload date, not the run date; run dates
  come from manifest.created.
- Local mirror: corpus/ (gitignored) holds every manifest.json,
  manifests/*.json, summary.jsonl, run_status.json, SHA256SUMS and
  injected_latency_pool.json in the bucket, plus the bulk logs, traces and
  metrics bins of the keeper_all, scripted_ref and corrected_llm
  selections (tools/experiments/behavior_corpus.py sync-plan lists them).
- Index: index/episodes.csv (one row per batch x condition x seed x attempt,
  including orphan traces without a summary row), index/batches.csv,
  index/files.csv, index/inconsistencies.md, index/coverage.md. Built by
  tools/experiments/behavior_corpus.py index.

## Era rules

- keeper: manifest.runtime.simulator_sha256 starts with d39c71f491bf (the
  archived binary of record). A keeper cell row additionally has seed != 0,
  an outcome not in {provider_failure, infrastructure_failure,
  action_budget_exhausted} and infra_excluded false. This rule reproduces
  the 34 cells of rebuttal/runs/stats_v1/keeper_cell_cis.txt except the four
  luna/Nemotron LATSTRESS replay cells that were powered to N=40/35 after
  that file was written (their means match docs/experiments/experimental_program.md).
- corrected: the 2026-08-29 to 08-31 corrected 1x campaign (phase corrected/).
- probe: calibration and probe batches (econ-probe-*, env-*, converse-probe-*,
  compaction-probe-*, audit, smoke) not on the keeper binary.
- prefix: phase1/phase2/phase3/exploratory batches on pre-correction physics.
- other: rebuttal-era runners with their own layouts (frontier band, factorial, guided).

The reading set (guaranteed complete qualitative reading) is every LLM unit
with a trace in the keeper_all selection: 452 units in 67 batches (keeper
376, probe 65, other 11), listed with read_set = True in index/episodes.csv.

## Pre-registration

rubric.md was written before any reading record or feature table existed.
Its sha256 at registration: f4f1e240c2d719940698d04655f7f4e0c9e020ba6ba6d0b5a29874a824975fe3.
codebook.md v1 was written at the same time; later versions are appended
with dates.

## Directory map

- rubric.md, codebook.md: pre-registered rubric and behavior codes.
- index/: corpus index and reports.
- features/: back-filled per-episode and per-cell metrics, matched-cadence
  tables, verification report (tools/experiments/behavior_metrics.py).
- digests/: one deterministic digest (.md and .json) per reading unit
  (tools/experiments/behavior_digest.py).
- readings/: reader bake-off, reading records, pass-2 records, agreement,
  spend ledger (tools/experiments/behavior_reader.py).
- metrics/: metric candidate harvest and triage, hypotheses.
- synthesis/: cell summaries, cross-cell memo, hypothesis query results.

## Reading protocol (decided 2026-09-10 after the bake-off)

- Digests: version 1.1 (tools/experiments/behavior_digest.py), QA'd against
  raw traces on six units (readings/qa_digests.md).
- Mechanical codes: threshold codes assigned by tools/experiments/behavior_codes.py
  for every unit (readings/mechanical_codes.jsonl).
- Readers (readings/bakeoff/bakeoff.md): Opus 5 (thinking disabled) on the
  200 heterogeneous keeper-cell units (readings/tier_opus5_units.txt);
  Sonnet 5 (thinking disabled) on the 150 powered luna/Nemotron LATSTRESS
  replay units and the 102 extra-tier units (readings/tier_sonnet5_units.txt);
  Sonnet 5 on scripted cell digests (readings/tier_scripted_units.txt).
  Records in readings/records/ and readings/records_scripted/; every call in
  readings/spend_ledger.jsonl (cap USD 400).
- Validation: tools/experiments/behavior_validate.py coverage (every
  read-set unit has a digest and a record; quotes are digest substrings;
  ticks inside the horizon; attestation covers all segment ids; outcome
  matches the index) and agreement (pass-2 kappa).
- Synthesis: tools/experiments/behavior_synth.py (cell tables, idea harvest,
  rubric CSV); hypothesis numbers from tools/experiments/behavior_query.py.

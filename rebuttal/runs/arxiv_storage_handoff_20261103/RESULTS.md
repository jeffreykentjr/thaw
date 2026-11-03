# Timed shared-cache reference result

The free matched screen completed 240 episodes: seeds 4001 through 4030,
two separate-controller historical timing pools, both public-input teams and
both cache worlds. All episodes ended normally and passed recorded replay. A
separate audit rebuilt the timing pools, reconstructed every visible decision
and replayed all 240 episodes again. No hosted model calls were made.

| Timing pool | Watching, no spoilage | Watching, spoilage | Delayed, no spoilage | Delayed, spoilage |
| --- | ---: | ---: | ---: | ---: |
| Luna source | 30/30 delivered | 30/30 delivered | 30/30 delivered | 0/30 delivered |
| Sol source | 30/30 delivered | 30/30 delivered | 30/30 delivered | 0/30 delivered |

All 120 spoilage-on episodes included an observed cache loss before the
receiving scientist's withdrawal or the terminal outcome. No spoilage-off
episode did. The mean paired success interaction was 1.0 in each pool, above
the declared 0.20 threshold. The three required holding arms each delivered in
all 30 seeds. Both reference gates pass; model confirmation remains closed.
The watching team issued a median of five team commands in each world; the
delayed team issued five without spoilage and two with spoilage. Observations
also consumed clock time and are not included in those command counts.

Every paired contrast was identical. The corrected empirical percentile
bootstrap interval is [1, 1] in both pools. This degenerate interval describes
the observed sample; it does not quantify uncertainty about unseen seeds.
The matched control shows the effect of this task's delayed handoff, not that
models understand spoilage or that observing the cache is necessary for every
successful strategy. The Sol pool is an allowance-censored historical prefix,
not an established full-episode model-latency distribution. The screen does not
measure models or distinguish provider queueing from inference.

The original producer report left both constant bootstrap intervals null while
using the same constant values for the gate. The corrected report is kept
separately from the original; it changes only those interval values and leaves
all outcomes and gate decisions intact. The cache-loss witness was also
strengthened to require a successful prior store, ordered public observations
and a loss before withdrawal, including an explicitly empty cache. A fresh
independent review recomputed the gate, checked all raw traces and saved
replays, and verified the witness and report correction with negative cases.
Its review does not replace the separate fresh replay of all episodes.

One earlier short rehearsal's source recheck returned a nonzero status without
retaining its subprocess output. A diagnostic rerun and the later rehearsal
passed; neither belongs to the 240-episode denominator. The audit now retains
and narrowly retries an initial simulator information-handshake timeout without
retrying outcome or replay mismatches.

## Reproduction material

The exact producer is preserved as `archive/storage-handoff-source-20261103`;
the portable verification code is preserved as
`archive/storage-handoff-verifier-20261103`.
The 240 raw traces, metrics, episode logs, original and corrected reports,
independent replay output, checksum list and simulator are in the private run
archive under `fedora-arxiv-storage-handoff-20261103`, at
`rebuttal/runs/arxiv_storage_handoff_20261103/data/`. The archive has 1,212
objects totaling 440,613,036 bytes; a fetched trace and checksum list matched
the local copies. The original timing source batches and their separate
simulator are archived under the labels in the [run archive](../../../docs/reboot/run_archive.md).

`rows.jsonl` SHA-256: `d91890c79e13d6a4119a5a7ead500550dbc58a6630612d2f14ab0e01f382eb07`.
Original `report.json`: `18b51fe2afed0834cd2442840d4d645da143047868ad39007160b7d598f2cf04`.
`corrected/report.json`: `aefd68e40b384e6e0fd9f0820b58ef62871f436246f8c67a962b6521825fb39c`.
The fresh replay audit is included in the data directory. A short rehearsal
was also checked after relocating the output, both source batches, both
simulator binaries and the checkout. After fetching the archived source
batches, run the full verification locally with paths for this machine:

```sh
.venv/bin/python tools/experiments/storage_handoff_screen.py \
  --source-batch /path/to/clock_source_context_v3 \
  --source-batch /path/to/clock_source_sol_coverage_v1 \
  --out-dir /path/to/storage_handoff_data \
  --sim-binary /path/to/storage_handoff_data/simulator \
  --source-sim-binary /path/to/historical_source_simulator \
  --check --corrected --workers 2
```

The full replay is local execution, not CI.

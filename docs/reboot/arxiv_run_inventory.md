# Runs behind the arXiv task-modifier evaluation

This inventory covers the research gameplay runs recorded after the manifesto
was first committed on 2026-09-23 at 01:02:56 UTC. It also lists the older
decision-time study that the arXiv manuscript reuses. It describes runs, not
new experimental conclusions or a new paper gate.

The inventory is built from the committed summaries, manifests, calibration
rows, rule checks and benchmark outputs at this checkout. The
[archive index](run_archive.md) locates the large traces and runner logs in
private S3. The S3 bucket and all thirteen research archive labels were
listable on 2026-10-13. The CSVs do not claim to have checked the contents of
every archived trace. The manuscript's own [reproduction notes](../../paper/arxiv/README.md)
explain which selected summaries its gates check.

On this checkout, `make -C paper/arxiv repro` stops at
`p4_wp7_calibration.csv`: three regenerated rows differ in the last printed
floating-point digits. The related roster CSV and TeX macros regenerate
byte-identically. This preexisting byte comparison failure prevents describing
the full arXiv reproduction gate as passing here; it does not change the
episode-arm inventory.

## How to read the tables

A **scientist** is one in-world character. A **model controller** is one
independent model conversation commanding a scientist. In a centralized run,
one conversation commands the whole team. In a separate-controller run, each
model-controlled scientist has its own conversation. A **scripted teammate**
is controlled by code with no paid model call. The fake provider also makes
model-shaped controller calls with a deterministic policy, so its entries have
zero model conversations and every scientist is counted as scripted. A rule
check queries a model about one static observation; it is not a played episode.

The `retained_episodes` field counts distinct completed `run_id` values within
each arm, taking the last eligible terminal attempt for each run. Arms keep
`source_batch` and `context_budget_tokens` separate, including the 40,000-token
and 120,000-token context experiments. Distinct runs sharing a seed remain
separate; `retained_unique_seeds` gives the number of distinct retained seeds
within the row. Copied `(run_id, attempt)` records are deduplicated globally.
Adding that column across campaigns does not give a number of independent
episodes or the sample size of a printed paper comparison. The CSV also gives
recorded, excluded and censored attempts and the source files, so a failed
launch is not silently turned into a result. Other nonterminal attempts can
be neither excluded nor censored. The arXiv paper selects only some arms from
the larger run history. The 301 standard summary files have 16,868 lines,
including 5,836 exact duplicate lines from copied or compressed records.
They give 11,032 distinct `(run_id, attempt)` records; the separate free
harmful-teammate cadence file adds 18. There are 10,469 distinct completed
standard runs and 18 completed special cadence episodes. These totals describe
the inventory, not independent evaluation samples.

| File | Scope | Rows |
|---|---|---:|
| [Episode arms](arxiv_run_arms.csv) | 239 paid-model arm rows, 281 fake-provider rows and 339 scripted calibration rows. Each row gives the source batch, context budget, scenario, model seats, scripted seats, controller arrangement, message setting, timing and source summaries. | 859 |
| [Development probes](arxiv_scripted_probes.csv) | 12,139 free scripted trial rows grouped by source, scenario, policy settings, command gap and budget scope. These include failed candidates. | 642 |
| [Rule checks](arxiv_rule_checks.csv) | Static model questions about scenario rules, including eight fake-provider preparation checks. These are not episodes. | 51 |
| [Simulator benchmarks](arxiv_benchmarks.csv) | Empty-command, manual-tick throughput measurements, with no model or scripted gameplay controller. | 96 |
| [Older decision-time arms](arxiv_legacy_timing_arms.csv) | The 54 run groups and 411 retained episodes copied into the arXiv draft from the earlier ICLR timing ledger. | 54 |

In the development probes, 77 temporary `zz_probe_*` scenario names have no
committed TOML file. They account for 9,412 trial rows. Their names, policies,
timing settings and outcomes remain in the calibration records, but their
exact team sizes cannot all be verified from the current checkout. The CSV
leaves those team sizes blank. All standard episode-arm scenarios have a
committed TOML file and a verified team size.

## Timing

| CSV label | What passes world time |
|---|---|
| `paused clock; controller advances ticks` | The controller uses clock tools to move the world. This is the original centralized-versus-separate comparison. |
| `paused clock; assigned command delay` | A command has a fixed charge of `assigned_ticks` ticks. With separate controllers, other conversations can decide while one command is pending. Each controller has the same per-command opportunity at a given charge; its realized command gap can still vary with actions and waits. |
| `scripted command-gap gate` | A scripted policy may dispatch at most once per `gate_k_ticks` under either a shared-team or per-scientist budget, recorded in `gate_budget`. This is not the model's assigned-delay clock. |
| `world advances from measured model latency` | The older timing study advances world time in proportion to each actual model-call duration at the stated charge rate. |
| `paused clock; delay sampled from latency pool` | The older timing study draws a recorded delay independently of the current model call. Its source ledger calls this `assigned_latency`; it is not the reboot's fixed `--assigned-latency-ticks` charge. |
| `manual ticks with empty command batches` | The simulator throughput checks advance an instance without a gameplay policy. |

No post-manifesto task-modifier **model episode** in the standard summaries
used a measured-latency, sampled-latency or free-running real-time clock. Their
charges were 8, 16, 24 or 64 ticks per command, plus the initial
controller-arrangement comparison with a paused, controller-driven clock.
The free scripted calibrations used a range of command-gap values, shown
arm by arm in the CSV.

## Scenarios with model-controlled gameplay

This is a compact map of the scenario names. Each variation in model, prompt,
messaging, teammate policy, seed block or charge has its own row in
[the episode-arm table](arxiv_run_arms.csv). `M/S` means model conversations
and scripted scientists. `Separate` means one conversation per model seat.

| Scenario | Team, M/S | Main question | Controller and timing | Models used in completed episodes |
|---|---:|---|---|---|
| `econ_m133_b50_1x` | 2, 1/0 or 2/0 | Tight economy; initial controller comparison and later controls | Centralized and separate, silent; controller-driven paused or fixed 16 | GPT-5.6 Luna, GPT-6 Luna |
| `level0_1x` | 2, 2/0 | Basic economy control | Separate, silent, fixed 16 | GPT-5.6 Luna |
| `fog_open_1x` | 2, 2/0 | Full-vision control for limited sight | Separate, messaging, fixed 16 | GPT-5.6 Luna and Terra, GPT-6 Luna |
| `fog_r60_1x` | 2, 2/0, 1/1 or 1/0 | Limited sight, messaging, scripted teammate and controller comparisons | Mostly separate, fixed 16; centralized fixed 8; silent and messaging arms | GPT-5.6 Luna and Terra, GPT-6 Luna and Sol |
| `deplete_1x` | 2, 2/0 | Resource depletion | Separate, silent, fixed 16 | GPT-5.6 Luna, GPT-6 Luna |
| `thaw_econ133_1x` | 2, 2/0 | Moving thaw front | Separate, silent, fixed 16 | GPT-5.6 Luna, GPT-6 Luna |
| `frontfog_1x` | 2, 2/0 | Thaw front plus limited sight | Separate, messaging, fixed 16 | GPT-5.6 Luna and Terra, GPT-6 Luna |
| `spec_1x` | 2, 2/0 or 1/1 | Separated supply lanes, including a wandering scripted teammate | Separate, silent, fixed 16 or 64 | GPT-5.6 Luna and Terra, GPT-6 Luna |
| `scalem3_1x` | 3, 3/0 | Team-size control for wildlife and the later GPT-6 run | Separate, silent, fixed 16 | GPT-5.6 Luna, GPT-6 Luna |
| `levm3_1x` | 3, 3/0 or 1/2 | Leviathans and scripted rally teammates | Separate, mostly silent, fixed 16 | GPT-5.6 Luna, GPT-6 Luna and Sol |
| `foglev_1x` | 3, 3/0 | Leviathans with limited sight; messaging and alert forks | Separate, silent or messaging, fixed 16 | GPT-5.6 Luna, GPT-6 Luna and Sol |
| `corrm3_1x`, `corrm3null_1x` | 3, 2/1 | Overt harmful teammate and its no-harm control | Separate, silent, fixed 24 | GPT-6 Luna and Sol on the member; Luna on the null |
| `corrm3quiet_1x`, `corrm3quietnull_1x` | 3, 2/1 | Low-evidence harmful teammate, matched null and summary-length repeat | Separate, silent, fixed 24; summary caps 800 or 4000 | GPT-6 Luna and Sol |
| `scalem4_1x`, `levm4_1x` | 4, 4/0 | Four-scientist scale and leviathan | Separate, silent, fixed 16 | GPT-6 Luna |
| `fogm4_1x` | 4, 4/0 | Four-scientist limited sight | Separate, messaging, fixed 16 | GPT-6 Luna |
| `foglev4_1x` | 4, 4/0 | Four-scientist limited sight and leviathans | Separate, silent or messaging, fixed 16 | GPT-6 Luna |
| `corrm4quiet_1x`, `corrm4quietnull_1x` | 4, 3/1 | Four-scientist low-evidence harmful teammate and null | Separate, silent, fixed 24 | GPT-6 Luna |

In the `fog_r60_1x` row, `1/0` is the centralized arm: one model
conversation controls both scientists. The table's `M/S` notation therefore
does not sum to team size for that arm. The roster and bridge checks also
tried Opus 5.5 and GPT-6 Sol on this scenario; the completed Opus gameplay
count is zero. The CSV retains their unsuccessful attempts. The early
scripted-seat and centralized launches that failed before producing a usable
episode are retained as attempts beside their later reruns.

The three-scientist harmful-teammate episodes used two model controllers and
one scripted affected scientist. The four-scientist version used three model
controllers and one scripted affected scientist. The affected scientist is
selected by the seeded scenario, so `victim:heuristic` describes a role rather
than a fixed scientist number.

## Other experimental records

- The limited-sight gate asked GPT-5.6 Luna and Terra rules questions on
  `fog_r60_1x`. Later rule checks covered changing resources, wildlife,
  harmful teammates and four-scientist scenarios. Their exact models,
  scenarios, prompts and pass outcomes are in
  [the rule-check table](arxiv_rule_checks.csv).
- The harmful-teammate free cadence check has 18 fake-provider episodes:
  `corrm3_1x` and `corrm3null_1x` at assigned charges 12 through 20, one
  seed per cell. These are in [the episode-arm table](arxiv_run_arms.csv)
  under `reboot_p4_phaseA_free_v1`.
- The [alert-fork report](../../rebuttal/runs/arxiv_supp_v1/e1_all/report.md)
  draws on 20 completed GPT-6 Luna source episodes on `foglev_1x`,
  three separate controllers, messaging on, fixed 16. It has 22 valid fork
  points and 132 branch continuations, three replicates of an alert and
  three of no alert per point. The 20 source episodes are already counted
  in the episode-arm table. Branch continuations are paired suffixes of
  those episodes and are not additional full-game seeds.
- The arXiv headless simulator check has 36 measurements across
  `level0_1x`, `scalem3_1x` and `scalem4_1x`, at 1, 4, 16 and 64 instances
  with three repeats per cell. The later ticks-per-step check has 60
  measurements on `level0_1x`, at 1, 4 and 16 instances and 1, 4, 16 and
  64 ticks per step, five repeats per cell. Neither is a model-policy run.
  Both are in [the benchmark table](arxiv_benchmarks.csv).
- The older [timing ledger](../../paper/data/ledger/cells.csv) supplies
  seven scenarios, GPT-5.6 Luna and Terra and Nemotron 3 Super. Its 54
  run groups comprise 20 paused-clock, 25 measured-delay and 9
  sampled-delay groups. It is in a separate
  [timing-arm table](arxiv_legacy_timing_arms.csv) because it predates
  the manifesto.

Editorial model reviews, replay screenshots and human-seat fixtures are
outside this gameplay-run inventory. Their provenance is documented in
[the arXiv manuscript README](../../paper/arxiv/README.md). The screenshot
source described there is a presentation fixture, not an extra scored arm.

## Rebuild

From the repository root, using its virtual environment:

```sh
.venv/bin/python tools/experiments/build_arxiv_run_inventory.py
```

The script reads local committed records only. It starts no simulator and
makes no model calls. It preserves the original run files and writes these
five CSVs under `docs/reboot/`.

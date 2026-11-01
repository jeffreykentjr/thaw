# Independent completed-corpus review

Decision: APPROVE the integrity, replay, and readout of the completed 120-episode initial corpus. The scientific feedback-effect screen is GATED OUT. This approval does not admit a model run or an easier-profile repeat.

This is a fresh built-in reviewer audit under the redteam-exec skill. I executed it directly without delegation, did not launch another evaluation or a hosted call, and wrote review files only beneath this temporary review directory. Earlier review conclusions were not used as evidence. The earlier independent action-oracle script was read as code and reused with a complete-corpus harness; its former review conclusions were not used.

## Findings

No blocking corpus or readout defect was found.

A nonblocking numerical limitation affects possible future reuse of the driver: a synthetic nominal effect of 0.10 computed as 1.0 minus 0.90 is represented as 0.09999999999999998 and fails the raw floating-point comparison against 0.10. This conservatively rejects an exact-boundary effect. It has no effect on this corpus, whose paired effects are exactly zero. The producer remains frozen for this closed screen. `gate-details.json` records this isolated probe alongside the 0.05 and 0.11 cases.

## Exact target and bindings

Producer revision: `1a524a8e6bbf41617d4a2b657900b113c1d7fc6c`, verified present on the pushed source branch before the audit. Simulator: `target/headless-research/release/thaw-sim`, SHA-256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`. Configuration: `econ_m133_b50_1x`, SHA-256 `4ce3d8ac15f757c3e00e1395b8aa276184d515bd2281e67f3ab17eaabfe5e451`.

- `initial/declaration.json`: SHA-256 `9ecc65d36222db894bc8ee6673251946f49047f5d54fe685cd5ccf6b9bc670c2`.
- `initial/rows.jsonl`: SHA-256 `54b29e5d360d02a8577be92213856dc47177bbc2dc3cf6f8cc6e6cf2ffdb38f7`.
- `initial/report.json`: SHA-256 `d844794b8d10a81a9631954eb3dfffa10132c8c074086520418ce9d49d08908e`.
- `corpus-sha256.json`: all 607 required initial-corpus files, SHA-256 `9f4ec437ed26e3256fbf6ea488bdf1ded9b5b98cf47ea5ba0752aa94637c6b47`.

`producer-hashes.json` binds 121 producer, policy, request/rendering, helper, configuration, and binary files. All remain unchanged at closure. `stable-before.json` originally bound 174 files; 173 stable prior-source, source-archive metadata, excluded-rehearsal, failed-review, and ledger files remain unchanged. The main thread intentionally updated README closeout prose after completion. I inspected the exact diff: only past-tense development history and completion/results links changed, with no frozen design, gate, policy, source, or seed change. Its original/current hashes and exact diff are retained in `contract-closeout.json` and `contract-closeout.diff`. All three four-cell rehearsals remain excluded from the evaluation denominator. The old source batch remains stopped; its explicit sampling revalidation is not promoted into a completed model experiment.

The source-pool identities are fully retained in the declaration and the file manifests. Luna source seed 8003 remains distinct from Sol source seed 8004. Centralized pools are source-validation metadata only; the evaluation draws solely from the separate-controller pools.

## Coverage and independent results

The raw corpus contains exactly two timing pools by two policies by thirty world seeds 701 through 730. Each sampler seed equals world seed plus 2000. There are no duplicate, missing, substituted, earlier evaluation, or easier-profile cells. All 120 episodes win at tick 18000. There are no evaluation caps or instrument failures. Every row records a fake-provider command and zero model calls/cost, with synthetic token labels.

I independently reconstructed all 357162 billed responses: 353454 ordinary decisions and 3708 summaries. This includes all 234 undelivered `decision_not_landed` decisions; there are no unvalidated skipped undelivered selections. Every actual selected action and arguments agrees with the latest public JSON and that scientist's actual prompt. All 3708 compaction boundaries reset factual JSON input and are followed by Observe with its sampled time charge. All draws, independent scientist RNG streams, fractional carries, requested charges and terminal clipping reconcile. Both scientists' actual prompt hashes are constant across all 120 cells; no condition header or source-seed/model-policy label enters the decision function. Policy construction supplies neither an environment nor a simulator observation feed.

Both timing groups have feedback 30/30 wins, rotation 30/30 wins, competent median survival 1.0, no censoring, and paired survival effect 0.0. Independent 2000-resample bootstrap calculations with seed 7301 produce only zero means; the frozen constant-effect rule correctly prints no interval. Baseline holding passes under both sources. The 0.10 effect and positive-lower-bound requirements fail. Overall reference gates therefore fail. The driver guard rejects an easier repeat because both competent conditions hold. I exercised that guard in isolation using the independently recomputed completed report at the `check` return boundary; the full raw `--check` was run separately. No easier evaluation was launched.

Independent cadence recomputation gives 51126 submitted world commands: 7605 moves, 14800 gathers, 14375 processes, and 14346 deposits. Observe and summary windows remain billed and are excluded from command counts. There are no Noops. The RESULTS table agrees in every group: billed/commands are 73774/12431, 73797/12206, 104779/13343, and 104812/13146. Its gap values are correctly labeled medians of thirty episode-level median command gaps, not pooled-gap estimates. `independent-cadence.json` contains the independent numbers.

Four raw SDK-source usage reconstructions yield Luna centralized 0.8548033065 USD for 911 billed windows, Luna separate 2.2530815835 USD for 2463, Sol centralized 13.69739536 USD for 751, and Sol separate 26.47595720 USD for 1477. Raw usage and summary/result totals reconcile under the frozen historical price table, including cache reads/writes. Both Sol sources remain allowance-censored prefixes (ticks 8504 and 7632); they are finite empirical pools, not full-episode latency distributions. The older aggregate grant figure in RESULTS is consistent with the preexisting source allocation record; this audit independently recomputes the four consumed raw sources, not all nine historical attempts or provider invoices.

## Executed validation

The actual positive CLI command, from the repository root, was:

```sh
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-observation-holding-corpus-review-20261101/tmp \
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
.venv/bin/python tools/experiments/run_observation_holding.py \
  --source-batch rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_observation_holding_20261101/initial \
  --sim-binary target/headless-research/release/thaw-sim --check
```

It returned success and reproduced the original report. It revalidated all four raw sources, receipts, identities, pools, censored snapshots where required, and fresh source replays, then inspected and freshly replayed all 120 actual evaluation cells. All 120 fresh reports are retained in `fresh-replays/`; the full-check temporary directory was deleted before the polling capture could copy its final report, so that last cell also received a separate fresh replay with the exact command recorded in `last-replay-command.json` and the required saved/fresh witness comparison. In total, every command/result/landing comparison passes, every terminal score witness passes, and every metric witness agrees for all 18000 scored ticks. Their command counts total 51126. `full-check.log`, `full-check.exit`, and `final-verification.json` preserve closure evidence. The first systemd launch could not access the reviewer-private `/tmp` mount and failed before Python ran; the successful command used the managed execution session. This infrastructure launch failure did not modify corpus artifacts.

Additional executed commands were `.venv/bin/python` with each of `prepare.py`, `source_audit.py`, `audit.py`, `negative.py`, `final_bindings.py`, `cadence.py`, `gates.py`, and `close_review.py` in this review directory. Each script retains the exact independently executed operations. Python bytecode writes were disabled and temporary output stayed in scope.

Focused existing tests ran one file per process, with `PYTHONDONTWRITEBYTECODE=1`, the scoped TMPDIR, `-p no:cacheprovider`, and a scoped `--basetemp`:

```sh
.venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-observation-holding-corpus-review-20261101/pytest-clock tools/experiments/test_headless_clock.py -k 'observation_holding and not short_real_cell'
.venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-observation-holding-corpus-review-20261101/pytest-policy tools/baselines/test_llm_agent_per_agent.py -k 'surface_supply and not actual_json_tools or terminal_response_keeps_surface_selection'
```

Each process passed 12 tests. Simulator-launching integration development tests were excluded because this review was explicitly forbidden to launch another evaluation.

Negative probes use copies or isolated in-memory copies. The actual full `--check` CLI rejects changed binary identity and model-admission declaration labels before source replay. Direct trace/row/readout probes reject altered undelivered actions, malformed arguments, wrong output caps, validity/dispatch lies, hidden billed responses, failed summaries, substituted second-scientist prompts, coherently changed sampled draws, changed pool values, outcome/survival/censor lies, fake passed/model-admission readout labels, and a cap hidden as uncensored. An honest cap prevents the reference gate from passing. Full results and CLI commands are in `negative-results.json` and `full-negative-results.json`. The positive full check performs historical source replay once; direct mutations do not wastefully repeat every source replay.

The pushed preservation tag `archive/observation-holding-source-20261101` was independently verified by `git ls-remote` to point to the exact audited producer revision.

## Scope and limits

Approval covers the exact 607-file corpus, audited producer hashes, reproduced numerical readout, and inspected RESULTS factual limits. It is a valid negative scientific screen. It is not evidence for model performance, a difficult feedback task, an architecture effect, a mechanic interaction, or a model-run authorization. No paid call, new evaluation, producer edit, raw-artifact edit, commit, or push was made by this reviewer.

Terminal replay checks compare the declared score projection and wall-field-free metric witness through the scored horizon. They do not establish equality of all unscored tail rows, delivery counters, whole traces, or a terminal full-world snapshot. Capped source prefixes use their required snapshot/metric checks. Raw rendered observations and normalized SDK receipts are unsigned, so these checks are consistency/replay checks, not independent authentication of observations, transport captures, or provider billing invoices.

Private S3 archive upload/download verification is outside this review and is not independently validated by me. The corpus retains absolute checkout paths and external historical source dependencies; it is internal evidence, not a released portable dataset. Any later main-thread archive verification must be attributed to that separate verification.

Later documentation, status, review, or archive-metadata commits are identity-compatible with this approval if they preserve the bound raw files, declared producer revision, configuration/binary, and audited producer source bytes. A changed Git HEAD by itself does not change which producer generated the report. Changes to those substantive inputs or raw report bytes invalidate this approval and require a new bounded audit.

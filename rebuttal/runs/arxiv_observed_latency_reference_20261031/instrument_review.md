# Observed-delay instrument review

Decision: REJECT the reviewed instrument before the 72-episode free campaign.

Reviewed target: `~/Documents/scratch/thaw-observed-latency-reference`, branch `research/observed-latency-reference`, clean pushed HEAD `41e6bceb2497aacfd6299c936000762f73bf0b91`, base `b13670caf`. Target script SHA256: `6908570e062f282cf76124f27f82582b2a20e01b26df0d8494f01290c0115c8a`. Matching release simulator SHA256: `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

This is the fresh independent instrument review under the redteam-exec skill. I read that skill, repository CONTRIBUTING.md, STATUS.md, the new predeclaration, the target implementation and relevant source/replay validators. No implementation or original source artifacts were edited. All retained review artifacts are in this directory. No paid calls or 72-cell campaign were launched, and the live Sol batch was not modified.

## Findings

1. High: the reported survival and censoring are not bound to the replayed end (`inspect_cell`, lines 130-143; checker lines 292-296). The real centralized short fixture stops at tick 93 with a matching full snapshot and metrics. Replacing raw RESULT_JSON `survival_ticks` with 18000, then recomputing the row/report through the actual inspector/summarizer, produces a complete accepted check with survival_fraction 1.0 while replay still ends at 93. Relabeling the same capped raw result as loss likewise passes and removes censoring. These are false readouts, not valid negative experimental outcomes. `more.log` probes `coherent-inflate-censored-survival` and `coherent-relabel-cap-as-loss` reproduce both. Bind result survival/outcome to the trace final row and replay end, and require the appropriate terminal/stopped reference.

   The required replay reference can also silently disappear. Removing final_snapshot from both capped trace and result still passes with metrics only (`checker-capped-snapshot-removed`). A real terminal fixture loses at 4012 with score and all 4012 metrics matching. Changing total_energy_spent to 9999999 fails score as expected, but additionally removing result mode makes the replay pass using metrics only (`score-replay-3.json`). Require a matching full snapshot for caps, a matching score for terminal attempts, matching metrics and command-result comparison, rather than only `passed`.

2. High: source admission accepts unaudited fake sources and a forbidden source profile (`prepare_sources`, lines 184-234). A scratch completed-source fixture contains only source_plan, report, pools, manifests explicitly saying provider fake, and summaries explicitly saying provider/pricing_basis fake with zero source cost. It contains no source traces, SDK receipts, logs or saved replays. Giving its top report provider mantle and passed statuses makes `prepare_sources` accept all four cells. The same context-repair profile supplies Sol seed 8003, although the declaration requires Luna 8003 and separate Sol coverage 8004. See `probes.log` probe `fake-source-no-trace-or-replay` and `fake-completed-source/`. Pool source_condition_id substitution also passes. Top provider fake and admission true reject; pool model, architecture, seed and git-commit mismatches reject. The gate needs the actual admitted-source provenance and fixed model/profile mapping, not a top-level label and self-declared pool hash.

3. High: raw instrument settings are not bound to the declared command (`validate_draws`, lines 63-89; `inspect_cell`; checker lines 288-296). On the actual two-run checker fixture, raw context_budget_tokens 999, result architecture per-agent for a centralized trace, and raw dispatch_mode blocking all pass. Combining blocking with an incorrect dispatched action_result also passes because it disables replay result comparison. The ordinary incorrect action_result rejects. The header inspector separately accepts changed decision/summary limits, max_steps/scope, clock_mode and header rate. See `probes.log` and `more.log` probe `checker-blocking-plus-wrong-action-result`. Validate the actual header/result settings that implement the declared fake heuristic policy, budgets, architecture, clock, dispatch and bounds.

4. Medium: saved failure flags are ignored by the complete checker. Setting original replay.json passed false or row replay_passed false still returns a complete accepted result after a fresh successful replay (`checker-saved-replay-false`, `checker-row-replay-false`). This contradicts an audit of all retained artifacts and hides disagreement in saved evidence. Validate the original saved replay and row flags and compare its material checks with the fresh replay; do not rewrite raw history.

All material findings were promptly sent to the implementing agent. Repairs were underway when this report was written. This report applies only to the exact reviewed commit above.

## Executed evidence

Commands ran from the target checkout unless noted. Python was always the repository virtual environment at `~/Documents/scratch/thaw/.venv/bin/python`.

```
git status --short
git rev-parse HEAD
git log -1 --format='%H %D'
git diff b13670caf..HEAD --stat
sha256sum tools/experiments/run_observed_latency_reference.py ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python -m pytest -q tools/experiments/test_headless_clock.py
~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/audit.py
~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/probes.py
~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/more.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/final_probes.py
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python tools/experiments/run_observed_latency_reference.py --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 --out-dir /tmp/thaw-observed-latency-instrument-review-20261031/should-not-publish --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim --plan-only
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python tools/experiments/run_observed_latency_reference.py --source-batch ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3 --out-dir /tmp/thaw-observed-latency-instrument-review-20261031/should-not-publish --sim-binary ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim
```

Four existing tests passed in 19.17 seconds. `audit.py` ran the actual fake heuristic runner and actual simulator with the same generated command except an explicit fixture-only team cap of 12. Pools `[500.125,1250.25]` exercise fractional carry. Centralized and per-agent fixtures each billed 12 windows and dispatched two commands. They stopped at ticks 93 and 56 respectively; both replayed exact command results, every metric and full snapshots. Pool, commands, trace, metrics, original result, saved replay and logs are retained in `fixtures/`. The terminal pool `[1000000.125]` produces a natural loss at 4012 and validates terminal clipping/score/metrics without a paid call. Its artifacts are in `terminal/`.

`probes.py`, `more.py` and `final_probes.py` exercise negative cases against these actual raw files, restore bytes after every mutation, and retain results in corresponding JSON/log files. For the bounded checker fixtures only, planned_cells/cells/rates and the command cap were explicitly restricted in memory to the two actual runs. No production plan file was changed and no two-run result is represented as the 72-cell corpus. Full-plan cardinality checks separately use all 72 synthetic rows, with missing and duplicate cells rejected, censored values retained and any instrument error suppressing all groups. Initial iterations of the scratch harness failed on an empty group and recursive in-memory fixture setup; those harness mistakes were repaired before collecting the final probe logs.

Applied draw, fractional carry, charge, sequence, provider and pool-hash mutations reject. Missing/duplicate cells reject. Row command provider substitution and synthetic-token false reject. Truncated metrics and an incorrect ordinary command result reject. An ordinary changed terminal score rejects. Source profile mismatch rejects. The real stopped Luna catalog and every declared artifact hash were read and checked; actual Luna-only input reaches the all-four-source rejection before any public output directory is created. `plan.json` has 72 cells; `should-not-publish` does not exist. A fresh positive check preserves the SHA256 of every saved fixture file exactly (`READONLY_MATCH True`, `fixture_hashes.json`). Model confirmation remains false and synthetic cost remains zero throughout generated summaries.

## Limits and state

This is an instrument review, not corpus acceptance, task admission or model confirmation. No full 72-cell campaign, completed Sol source or historical paid-source replay was claimed. The terminal score fixture uses the centralized architecture; both architectures have real active-command capped fixtures. Sources are single-episode marginals and cannot establish latency correlation or model behavior. The full corpus requires its separate review after both Sol sources complete. The exact target checkout remained clean at the reviewed pushed commit after the probes. No review commit or push was made because the assigned write scope is scratch only.

## First repair review, October 31

Decision: REJECT revision `b6a134165f006f510159ef59597e1d3432024e2f` pending the remaining billed-response source check. This review preserves the original rejection above. The repaired target remained clean and pushed; script SHA256 is `8ca553be11a47f9f9788ab2301beddab813fb4866d0a96075795d522da8ec361`.

The four original findings are repaired in the exercised paths. A two-run checker fixture uses the two original actual free traces, in-memory MAX_STEPS=12, restricted cells/rates and an explicitly stubbed prepare_sources return solely to isolate reference checking. It performs real fresh simulator replays. Survival inflation, relabeling caps, architecture substitution, missing snapshots, context and dispatch/clock/budget substitutions, false saved replay, false row replay, missing references and false metric matches all reject. Header blocking plus wrong command result rejects. Draw/carry/charge, provider and model mutations reject. The unchanged positive checker succeeds and preserves every fixture file's SHA256. The original actual terminal reference also passes inspection and strict replay validation; removed mode, altered terminal survival/outcome and both weakened score reports reject.

Separately, the actual full source validator (without a stub) accepts both closed Luna sources and the newly closed Sol centralized source using saved and fresh exact replay. It rejects the original fabricated source, correct-profile fake provider, correct-profile relabeling without raw trace, and actual Luna-only input before all-four-source publication. The live Sol separate-scientist source was not accessed or modified. Five repository tests pass in 15.76 seconds.

A remaining high-severity fake-source admission bypass was executed. `repair_fake_bypass.py` first runs a real free Sol-labeled centralized fake fixture at world seed 8004, with 12 billed windows, two active commands, a capped full snapshot at tick 87 and exact metric/command replay. It then derives an explicitly forged scratch source: the header claims the declared hosted instrument and measured clock; every billed row retains provider fake but changes model_response to false; sampled clock inputs become measured with the same applied durations; result/summary totals and final request allowance are zero. The actual build_pool reconstructs the measured pool from those raw rows. Saved and fresh replays both reproduce the actual world and metrics. `validate_source` accepts it (`FORGED_FAKE_UNISSUED_SOURCE_ACCEPTED` in `repair_fake_bypass.log`). Its provider/SDK/cost checks all skip the billed rows because they condition on model_response, so zero issued SDK requests and zero real source cost vacuously reconcile with a nonempty timing pool. This is an invalid hosted timing source, not legitimate zero-cost source evidence. Require every billed row to be a strict successful model response with the declared provider and an issued reconstructed SDK receipt, and require the billed/response denominator to agree. This finding was promptly sent for repair.

Additional exact commands, all using the repository virtual environment:

```
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python -m pytest -q tools/experiments/test_headless_clock.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/repair_probes.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/repair_sources.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/repair_fake_bypass.py
~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/repair_terminal.py
```

Commands, raw fixtures and results are retained beside this report. The header reasoning_effort substitution is still accepted by the reference checker, but has no policy effect on a fake heuristic and is not an additional blocker. No full four-source checker/corpus acceptance or 72-episode sweep was claimed. No paid request or source/repository edit occurred.

## Final instrument repair decision, October 31

Decision: APPROVE the bounded free observed-delay instrument at pushed commit `9c1910c187a5f1ea7700f0ff68813a0fa16ffdec`. The original and first-repair rejection records above remain unchanged. This is instrument approval before the proposed campaign, not approval of a 72-episode corpus, a full latency distribution, benchmark admission or model confirmation.

Verified clean target HEAD equals `origin/research/observed-latency-reference`. Final instrument script SHA256 is `0e03f44ff2f9e62633f0aeea1fbfbd5f36daa3408c7c28721c7442e247ad0737`. Simulator SHA256 remains `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

The intermediate denominator repair `4d95c7a296faaf83c3f0b39d1ef1894b14149c6b` rejected the exact fake/unissued bypass and passed ten focused tests. Independent source-prefix probes then caught a remaining mismatch: altering only the copied Sol summary survival tick from 8504 to 1 or its outcome to win still passed validation and would enter the newly retained declaration metadata. `final_prefix_probes.log` preserves those accepted failures. The final repair binds typed summary survival, outcome and censoring to the raw result, retaining only the existing action-cap naming normalization. Both mutations now reject before their false metadata can be emitted.

Every identified blocker is resolved in the exercised paths:

- Original raw survival inflation, cap-to-loss relabeling, missing cap snapshot, result architecture substitution, header context/dispatch/clock/budget changes, saved replay false flags and row replay false flags reject. Blocking plus a false command result rejects. Positive capped runs in both architectures still replay their active commands, all metrics and full snapshots.
- Original terminal score failure and the missing-mode score bypass now reject. The natural terminal loss at 4012 retains its valid score and metric references.
- The exact forged fake/unissued source rejects. I also temporarily supplied that scratch forgery with valid prefix metadata to get past the new early prefix checks; it rejects specifically at the issued successful hosted-response guard. The original forgery's bytes were restored afterwards. False/integer response flags, fake provider, unissued requests and unbilled output are covered by the focused tests.
- Source cost, censoring, stopping tick, outcome, billed-window count, pool values and saved replay/reference mutations reject. Fixed Luna/Sol profile mapping and the requirement for actual raw source evidence continue to reject the earlier fabricated sources.
- All fourteen focused repository tests pass in 16.32 seconds. The bounded two-run reference checker succeeds, reruns real simulator replay and leaves every retained fixture file byte-identical.
- Unstubbed full raw validation and fresh replay succeed for both closed Luna sources and the closed Sol centralized source. Actual Luna-only input still rejects at the all-four-source requirement. The live separate-scientist Sol source was not accessed or modified.
- A separate bounded metadata-emission check restricts only expected source cardinality to the two actual closed Luna sources in memory; parsing, SDK accounting, pool rebuilding, artifact hashing and fresh replay remain real. The emitted cost, censoring, outcome, stopping tick and window counts match their verified raw summaries. `approved_luna_metadata.json` retains this check. It is not an all-four-source publication check.

I independently reconstructed source cost from every captured SDK usage object using Decimal price arithmetic, without calling the new validator's cost helper. The source counts and values reconcile as follows: Luna centralized has 911 responses/windows, 0.8548033065 USD and an uncensored win at 18000; Luna separate has 2463 responses/windows, 2.2530815835 USD and an uncensored win at 18000; Sol centralized has 751 responses/windows, 13.69739536 USD and a censored stop at 8504. These historical hosted-source costs remain separate from the zero-cost synthetic reference. The final predeclaration explicitly limits samples to the observed source prefixes rather than a full-episode latency distribution.

Final exact execution commands:

```
git rev-parse HEAD
git log -1 --format='%H %D'
git status --short
git rev-parse origin/research/observed-latency-reference
git diff 4d95c7a29..HEAD -- tools/experiments/run_observed_latency_reference.py tools/experiments/test_headless_clock.py
sha256sum tools/experiments/run_observed_latency_reference.py ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim ~/Documents/scratch/thaw/.venv/bin/python -m pytest -q tools/experiments/test_headless_clock.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/approved_probes_rerun.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/approved_sources_rerun.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/final_prefix_probes.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/approved_bindings.py
TMPDIR=/tmp/thaw-observed-latency-instrument-review-20261031 ~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/repair_terminal.py
~/Documents/scratch/thaw/.venv/bin/python /tmp/thaw-observed-latency-instrument-review-20261031/source_readouts.py
```

The corresponding `approved_*` logs, scripts and bounded fixtures retain final-head evidence; the original scripts and failing logs retain the rejected behavior. The reference checker test explicitly restricts cells/rates and MAX_STEPS to the two existing real 12-window fixtures and stubs only source binding, because all four genuine sources are not closed. Full raw source validation is exercised separately without that stub. Reusing those actual saved fixtures does not claim that the full free campaign ran.

Remaining limits: no 72-cell corpus, live separate-scientist Sol source, completed four-source publication or full-corpus read-only checker has been accepted. Those require the separate post-run corpus review. No paid call was made by this review. No original source or repository file was edited, and no review commit or push was made. The assigned review write scope remains scratch only. Model confirmation stays false.

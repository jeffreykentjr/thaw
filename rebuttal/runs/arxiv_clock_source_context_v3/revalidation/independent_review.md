# Closed source batch and terminal replay review

Decision: APPROVE the bounded terminal-score replay repair at 147819b62489f8b29a11362c294c16ca709755d4, the two separately recorded Luna latency-source revalidations, and the Sol-only profile and free rehearsal. No unresolved blocking finding remains within this review scope. Paid launch retains the repository requirement for green integration CI. The two paid attempts independently reconcile, and both original command schedules replay to exact scored-world references with the pinned simulator. The retained separate-controller failure is a terminal observation delivery failure, not evidence of a changed world in these replays. The raw stopped campaign remains stopped. This review does not admit task performance, model ranking, architecture comparisons, or model confirmation.

## Scope and identity

Fresh independent reviewer under the redteam-exec skill. Read the repository CONTRIBUTING.md, status board, and active latency-source contract in docs/reboot/headless_clock_probe.md. No paid provider calls were made. No implementation or original artifact was edited.

Source checkout: 89e83c78ef49eaec96e8145b7a60434d0c91bb01. Both manifests identify that exact clean pushed revision, their declared config hash is independently verified against episodes/econ_m133_b50_1x.toml, and manifest copies match their committed cell checksums. Simulator SHA-256 independently verified as cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657.

Original raw batch: ~/Documents/scratch/thaw/rebuttal/runs/arxiv_clock_source_context_v3. All 30 original batch files, including ignored logs and analysis bytecode, plus the shared spend ledger were hashed before review. original_hashes.json retains those 31 hashes. Cell SHA256SUMS independently verifies each named file. First cell is marked passed, second failed, campaign stopped, and both Sol cells were never launched. The second cell has no latency_pool.json or source_replay.json. No pool was created by this reviewer.

## Findings and bounded interpretation

1. The separate-controller original source_replay.log records unavailable observations at tick 18000 for both scientists after 30 seconds. The root replayer unconditionally waits for those views even after recognizing the reliable terminal score. Independent execution of that unchanged replayer subsequently passed both original traces. Thus the failed validation was intermittent terminal PUB delivery for this trace, with no demonstrated scored-world divergence. Original failed log and stopped status are preserved.
2. Terminal score/metrics references end at 18000 while raw metrics retain physical tails to 18001 centrally and 18002 separately. This is exact scored-horizon validation, not an exact terminal full-world snapshot or seat-view guarantee. The final central five-tick clock charge is not marked clipped and physically crosses the score horizon; its recorded accounting must not be retrospectively rewritten.
3. Review found and resolved two repair gaps. A first scratch repair recognized only win/loss instead of all four supported outcomes. The first pushed repair also intermittently waited for a physical terminal-tail target (tick 18499) when the score had not yet reached PUB. The final pushed repair independently resolves the reliable final_score RPC before waiting and has a bounded late-score fallback after a failed view wait. Both findings were reported before any paid Sol launch. The failed earlier positive replay is retained in fixed-replay-probes.log, and final positive and negative results are retained separately.
4. Gross conservative request bounds exceed the net conversation limits because verified responses release unused reservations. Those gross totals are not modeled actual spend or outstanding holds. All returned usages reconstruct; none is unresolved in these two attempts. The unrelated historical 1.50 USD shared-ledger hold remains open.

## Independent receipt and clock reconstruction

The scratch audit.py streams every raw response and independently recomputes serialized sorted-key UTF-8 request bytes plus 4096 framing and prior generated output tokens, reasoning ID/unchanged encrypted payload bindings, complete unique SDK response identities, exact SDK spans, provider usage and row counts, worst-case reservations, per-response settled costs, final allowances, precise clock floors and fractional carries, and per-controller cumulative ticks. It uses the declared modeled prices of 0.11 input, 0.55 output, 0.011 cache read, and 0.1375 cache write USD per million tokens. It makes no current-price or external-invoice claim.

| Controller | Responses | Summaries | Prompt | Output | Cache read | Cache write | Exact modeled USD | Gross bounds USD | Peak net USD | Charged ticks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Central | 911 | 11 | 58683845 | 73883 | 57350284 | 1331739 | 0.8548033065 | 54.8889537625 | 0.9599407015 | 17628 |
| Scientist 0 | 1221 | 14 | 78629802 | 55911 | 76898240 | 1729120 | 1.1146543100 | 63.1994451000 | 1.1906192265 | 17762 |
| Scientist 1 | 1242 | 14 | 80559357 | 55702 | 78806736 | 1750137 | 1.1384272735 | 63.1146950500 | 1.2282087400 | 17774 |

Separate-controller totals: 2463 responses, 28 summaries, 159189159 prompt, 111613 output, 155704976 cache read, 3479257 cache write tokens, 2.2530815835 USD, and 35536 seat-summed charged ticks. Those seat-summed ticks are not world elapsed time. Every conversation is under its 15 USD net allowance with zero outstanding request holds. Both team summaries and RESULT_JSON reconcile. The first existing pool exactly equals all 911 sorted billed windows and its compact JSON values checksum.

Ledger floors were 15 USD central and 30 USD separate, then settled at their reconstructed costs. Exact batch modeled cost is 3.1078848900 USD. Including the first pilot 0.730869216 and failed earlier attempt 0.0006092075 gives 3.8393633135 USD used from the original 100 USD additional grant, leaving 96.1606366865 USD. Global commitment is 24.8342049985 USD including the old 1.50 USD unresolved hold. Peak global commitment during this batch was 52.581123415 USD, below the fixed 120.994841685 ceiling. Ledger float spellings differ only at floating-point representation precision. The reviewer wrote no ledger entry.

## Exact world replay and independent metric decoding

Unchanged root replayer commands used the exact original traces, pinned simulator, and --out paths under this review directory. Both passed:

| Source | Commands | Landing ticks | Last command tick | Scored metric records | Score hash | Metrics hash |
|---|---:|---:|---:|---:|---|---|
| Central | 372 | 372 | 17364 | 18000 | 76d1aab09a13c373775fe05c79c441b197eeca9ee13e763d8a5aec32b895c8b1 | a9c3188c8024949372b595450c09bc10544889965af265751ceebdc130095514 |
| Separate | 442 | 439 | 17919 | 18000 | e05ea676c39152e2cf383cb10486901bebce99485a13f4c287aa88395283c438 | 689231b78bb18c0ff538c2673bf32bd34ef2e3cdab3d96a39d3baf6bed814484 |

Every command outcome and landing matched, terminal outcome was win, and survival was 18000 in both. The separate trace contains three shared landing ticks. No world command lands after termination. metrics_audit.py independently decodes every little-endian length-prefixed MessagePack record, asserts complete frames and continuous tick sequences, and reconstructs the canonical scored-horizon hash without the repository metric decoder. It confirms 18001 total central and 18002 total separate records, with the exact hashes above for ticks 1 through 18000.

## Negative probes and commands

negative_receipts.py deliberately corrupts captured receipt/row objects in memory. All eight corruptions reject: missing SDK issue, zero prompt usage, different served model, duplicate response ID, altered encrypted reasoning, invalid SDK span, false settlement, and broken clock carry. Original artifacts remain untouched.

code_probes.py independently fault-injects missing PUB views. The candidate bypasses that missing unreferenced view for all four recognized terminal outcomes, both metadata and bridge score paths, and advanced_ticks 0 or 1. Capture callbacks still require observations. Infrastructure error, unknown outcomes, nonterminal score-shaped notices, and noninteger survival ticks retain the wait. This is a bounded replay fix, not permission to omit view references from dataset or frame-capture validation.

Eight repeated real positive replays passed, four per original source, in addition to the two positives in the mutation suite. The last separate-controller diagnostic actually exercised the repaired race: a control chunk requested tick 17920 to 18920, returned finished=false with no outcome/survival metadata, and had neither a PUB finished flag nor terminal_data. Reliable control-score resolution still produced the exact scored horizon 18000 and matching metrics. The diagnostic evidence is final-last-diagnostics.json.

The final pushed code additionally passes independent RPC probes for direct and late terminal scores across all four outcomes. A physical chunk ending at tick 1023 with scored horizon 24 resolves to 24. Capture callbacks never invoke that bypass. Pending/absent/infrastructure scores and boolean, float, string or negative survival ticks cannot recover missing views. The final replay suite passes 76 tests with 4 skips, and the profile suite passes 25 tests. Skips are retained as skips, not completed paid or viewer validation.

Real mutated replay controls all reject: a changed move produces 14 command mismatches and different score plus metrics; changing only the recorded total energy score fails only the score check; changing a metric's base-health value while preserving its valid MessagePack frame fails only the metrics check. The original source bytes are never changed.

The Sol-only dry run selects exactly the two previously unlaunched Sol settings, fresh seed 8004, one attempt each, the existing guarded parameters, unchanged ledger ceiling, and 15/30 USD shared team floors. Three 15 USD conversation limits cap its total at 45 USD, below the remaining 96.1606366865 USD grant. The authorization explicitly retains the stopped Luna batch, old hold, source-only interpretation, serial validation and stop on any failure. The tests exercise runner failure, accounting failure and interruption for this profile, with no next launch and no reuse of the failed output directory.

The closed free rehearsal was independently audited from target/terminal-replay-sol-active-rehearsal. Its exact saved commands add a heuristic fake policy, a synthetic 20 ms delay and eight team decisions. Both cells contain eight billed windows and two real moves to zone 2. Receipts, clock continuity and rebuilt pools agree, and fresh command/metric/final-snapshot replays pass at ticks 4 and 5. Real cost is zero; nonzero per-request shadow allowance prices are guard exercise data. This tests active instrumentation, not a finished gameplay episode or hosted Sol latency.

Executable evidence lives entirely here:

- audit.py and audit.log; independent-audit.json.
- metrics_audit.py and metrics-audit.json.
- negative_receipts.py and negative-receipts.json.
- original-replay-first.log/.json and original-replay-second.log/.json.
- code_probes.py and code-probes.json; rpc_code_probes.py and rpc-code-probes.json; final-code-probes.log.
- replay_probes.py, final-replay-probes.log and fixed-replay-probes.json; final-replay-pytest.log and profile-pytest.log.
- free_audit.py, free-rehearsal-audit.log/.json; sol-dryrun.json.
- final_diagnostic_replay.py and final-diagnostic-replay.log; frozen final_replay.py binds the tested source. Earlier e7_replay.py and failed run logs retain the rejected candidate evidence.

Commands run from the repository root use .venv/bin/python for audit.py, metrics_audit.py, negative_receipts.py, code_probes.py REPAIR_CHECKOUT, and replay_probes.py REPAIR_CHECKOUT. Direct original replay invocations were .venv/bin/python tools/seat/replay_session.py TRACE --sim-binary target/headless-research/release/thaw-sim --out REVIEW/original-replay-{first,second}.json. Git revision/status, SHA-256, raw logs, manifests, source and test diffs were inspected. No paid launcher was invoked.

## Limits and completion state

The source captures are normalized SDK requests/replies rather than transport captures or independent provider billing evidence. Provider queueing, network and hidden reasoning durations remain unattributed; local host scheduling is included in observed windows. This is two source episodes at one seed under Luna, not four completed cells, an episode-wide latency distribution, a model ranking, an architecture result, or task/model confirmation. Original analyzer correctly refuses to treat this failed/stopped campaign as a fully accepted source batch; a later scratch revalidation must remain distinct from its raw failed validation.

Final pushed repair identity is 147819b62489f8b29a11362c294c16ca709755d4 on origin/research/terminal-score-replay; the remote branch SHA was verified and the checkout is clean. No commit/push was made by the reviewer. This approval does not substitute for green integration CI. All 31 original snapshotted files match their initial SHA-256 at review end, including the shared ledger and analyze.py; preservation-final.json records this check. Only scratch review files were written by the reviewer. Nine new revalidation files were independently hashed in reviewed_revalidation_hashes.json.


## Separate accepted-source artifact decision

The new revalidation/accepted_sources.json preserves original_batch_status=stopped and original_attempt_status=failed for the separate-controller source, while explicitly accepting each only for latency sampling. It binds the original report, unchanged spend snapshot, exact source trace/log/summary/manifest, new replay and new pool, original simulator, and reviewed validator revision. The original source_replay.log and original failed status remain unchanged, and the second original cell still has no in-place pool or replay JSON.

record_audit.py independently verifies every one of those bindings, exact header model/architecture/seed/config identity, both source-pool reconstructions from raw measured windows, and the new replay comparisons against this review's independently executed original replays. Pool counts are 911 central and 2463 separate and retain every billed summary and zero-tick window. The new analysis matches the independently reconstructed receipt counts, exact costs, per-controller totals, grant balance, original failed/passed statuses, and two unlaunched Sol cells. Ledger summation independently confirms the first pilot's four settled attempts total 0.7308692160 USD and the failed compatibility attempt settles at 0.0006092075 USD.

During review, the new analyzer initially ignored descriptive identity/admission fields in the catalog. That was reported and corrected. revalidation_negative.py now executes the unchanged analyzer successfully and independently rejects nine in-memory corruptions: validator revision, top admission, per-source admission, architecture, model, trace path, artifact checksum, pool window and replay pass flag. No original or revalidation file is modified by these probes. This is a local artifact check and does not add a CI registry or fingerprint gate.

The new record audit evidence is record_audit.py, record-audit.log/.json, revalidation_negative.py, revalidation-negative.log, revalidation-negatives.json, reviewed_revalidation_hashes.json and preservation-final.json. The review approves these exact bounded source records. It does not make the stopped launch campaign successful, create two unrun Sol episodes, approve model confirmation, or replace the distinct seed/context interpretation in later sampled comparisons.

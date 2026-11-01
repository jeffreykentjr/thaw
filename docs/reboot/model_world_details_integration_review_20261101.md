# Integration follow-up: opt-in world details and supply instrumentation

Decision: APPROVE the bounded integration at exact pushed HEAD 586661ce238b7efb50dd6423b29c877a906efdde. The previous low-priority plan-output finding is resolved. No blocking findings or new in-scope findings.

## Identity and source separation

Reviewed checkout: ~/Documents/scratch/thaw-advanced-tool-surface, research/advanced-tool-surface. HEAD, origin tracking ref, live remote branch, and PR 840 head all match 586661ce238b7efb50dd6423b29c877a906efdde. The final checkout status is clean. The other checkout remains at 1a524a8e6bbf41617d4a2b657900b113c1d7fc6c. Its scientific run was not changed.

The pinned release simulator still hashes to cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657. No simulator rebuild was needed.

I inspected the full diff from the previously reviewed 3a4639ff4e176b9ba4f4484938b05167bba3c01c and separately the feature diff against integrated supply baseline 1a524a8e6bbf41617d4a2b657900b113c1d7fc6c. These are retained as integration/integration.diff and integration/feature-against-supply.diff.

The observation implementation, action-offer tests, fork tests, live fake-loop tests, and world-details specification are byte-identical to the previously approved revision. The supply policy, its per-agent tests, holding-screen producer, observed-latency producer, and headless-clock tests are byte-identical to the reviewed integrated supply baseline. Their additions in the old-to-new diff are inherited supply work, not changes to this feature. In llm_agent.py the merged header keeps both independent conditionals: explicit world_details adds world_details=true, and the fake Surface policies add reference_policy. The other llm_agent changes relative to the earlier review are inherited supply instrumentation. The world-details feature delta against the supply baseline remains its original plumbing. The only additional executable feature change is an enabled-only marker in print_plan, with one new test. The added review record and short status text are documentation.

## Commands and executed evidence

All Python commands used ~/Documents/scratch/thaw/.venv/bin/python with PYTHONDONTWRITEBYTECODE=1 and THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim, from the reviewed checkout.

Independent suite reruns:

```
python -m pytest -q -p no:cacheprovider tools/baselines/test_llm_agent_per_agent.py
python -m pytest -q -p no:cacheprovider tools/experiments/test_run_level_matrix.py
```

Results: 65 per-agent tests passed; 277 matrix tests passed, 3 existing skips. Logs: integration/per-agent-tests.log and integration/matrix-tests.log.

Three executable probe files and their logs are retained in integration/:

- probe.py reruns the default/rich cold-snap checks using development seed 9002. Live tool observations at ticks 1, 4, 7, 7 preserve default compatibility. The enabled active tick includes weather drain 0.5, route speed 0.5, and slowdown end tick 6. Inactive ticks omit active fields. It also reruns default CLI/renderer parity, hidden teammate and future-config decoys, structural truncation, and fork mismatch checks. All pass. Output and exact live commands are retained alongside the traces.
- integration_probe.py verifies source-byte bindings above and compares actual full printed plans against the previously reviewed implementation. The entire default plan is byte-identical. The enabled plan contains exactly one world_details=True and differs only by that marker. This exercises run(args) with --plan-only, fake provider, one selected condition, and development seed 9001; it launches no model calls. See plan-default.log and plan-enabled.log.
- The same integration_probe.py then launches actual surface-feedback and surface-rotation runs on econ_m133_b50_1x, development seed 9004, two separate scientists, three turns per scientist, fake provider, stateless explicit-cache mode, medium reasoning, and no --world-details. Both headers correctly retain reference_policy and omit world_details. Actual tool JSON retains the legacy surface, including no agent position or construction block. Each of the twelve actual model responses independently reconstructs from the corresponding scientist's recorded system prompt and preceding actual tool JSON. Both policies select Observe, Move, Observe for each scientist in this short check. This is a wiring check, not a supply success claim. Exact commands, six-decision records per policy, raw traces, and logs are retained.
- combined_header_probe.py launches one explicitly rich Surface feedback smoke using the same development seed 9004. The actual header contains both world_details=true and reference_policy=surface-feedback, and actual tool JSON contains own position. This directly checks the merged conflict resolution without changing any default producer. See combined-header-probe.log and surface-feedback-rich.jsonl.

The executable probe commands were:

```
python /tmp/thaw-model-world-details-review-20261101/integration/probe.py
python /tmp/thaw-model-world-details-review-20261101/integration/integration_probe.py
python /tmp/thaw-model-world-details-review-20261101/integration/combined_header_probe.py
```

Use the full venv path and environment stated above. Each launched simulator command is recorded as JSON in the same integration directory. One initial probe invocation used the nonexistent --mantle-reasoning-effort option; it was refused by argparse before any run. The probe was corrected to the actual --reasoning-effort option and all retained final probes pass. A parallel log-directory creation race prevented one first test process from starting; the affected suite was rerun in full and passed.

## Limits and final state

This is a bounded integration addendum to REVIEW.md, not a repeat or extension of the supply-screen scientific audit. No historical run was replayed or rewritten. No evaluation seeds 701 through 830, new evaluation cells, paid calls, or paid campaign changes were used. The only live runs are short fake-provider checks on already-used development seeds. The explicit rich Surface smoke is a separate temporary diagnostic and does not change the default supply producer or its frozen historical source identity.

The earlier limits remain: enabling the option does not establish information sufficiency or task admission, and any new mechanic calibration must witness its required fields at its decision points under the unchanged 6000-character budget. No broad Rust build, full witness replay, or all historical suites were repeated. CI for this exact head was still running when sampled, with no failure visible; integration/pr-status.json records that state. Approval here does not assert completion of the pending CI merge gate.

All reviewer-written artifacts are within /tmp/thaw-model-world-details-review-20261101. No repository/source modifications, commits, pushes, or merges were performed by this reviewer.

# Independent review: REJECT

Decision: REJECT the pinned revision. The normal storage and alternate-recipe paths work, but centralized actor errors corrupt the public result and command trace, and the new fixture does not establish its documented snapshot/score claim.

## Verified target and scope

Reviewed `~/Documents/scratch/thaw-model-economy-tools` at `5e1f4909b8f8a6ab2165031158ab69d17fa48664` against `700f6ee4e86cbfdc8eaa51b1aa5d3cfe9e9c9e22`. The latter is the merge base, local `origin/main`, and the live remote main. The live `research/model-economy-tools` branch and its local upstream both equal the reviewed revision. The working tree was clean before and after review. Eight changed files match `changed-files.txt`; simulator/protocol sources are unchanged. Author/committer contain no assistant attribution.

I read CONTRIBUTING.md, the active status and `docs/reboot/model_economy_tools.md` directly. I followed the fresh-reviewer procedure in a local review checklist. Execution used clean `git archive` exports at `tree/` and `base/` under this review directory, the repository virtual environment, and the pinned existing debug simulator. No source edits, builds, scientific proofs, paid requests or model admission occurred. Every review write is under this directory. `artifacts.sha256` binds the eight changed files, the short fixture and simulator; simulator SHA-256 is `bc396a9f82ced3990e53a858dfea9a2a7aaf641a0db739d2dfe664574e02abc9`.

## Findings, in severity order

1. **P1: A refused centralized storage call is reported as successful, exposed as an invented observation, and replayed as a world command.** New dispatch registrations at `tools/baselines/llm_agent.py:1129` and observation-tool membership bring `store_raw` and `take_raw` through `record_tool_result`. With `agent_id: 999`, the server correctly returns `error: agent_id_out_of_range`, and assigned charge is zero. However, `record_tool_result` at lines 5949-5957 defaults to `action_result: ok`, sets `dispatched: true`, and invents tick metadata. The step also has `action_valid: true`. Its model-visible content is a synthetic tick-0 observation for scientist 999 rather than the error. The replay loader then selects the call and fails when it is refused before the sim. This occurs for both new storage tools. A malformed actor does not mutate the world, but it invalidates replay and misleads the controller.

   Reproducer: `invalid_actor_repro.py`, a four-decision actual fake-provider run in centralized mode with `--economy-tools --assigned-latency-ticks 2 --final-snapshot on`. It observes, calls each storage tool with actor 999, then observes again. Both `invalid-store_raw/replay.json` and `invalid-take_raw/replay.json` fail on the refused command; their metrics and final snapshots still match. The broader `centralized-enabled/replay.json` separately shows the same defect amid legal commands. Required repair: preserve a structured preflight refusal without dispatch or fabricated observation/tick metadata. Keep real sim-rejected commands charged and replayable. Add actual-request regressions for both tools.

2. **P2: The committed live tests do not verify the final snapshot or score that their documentation claims.** `tools/baselines/test_model_economy_tools.py:142` omits `--final-snapshot on`, and lines 167-170 accept any replay with `passed: true`. Fresh replay of both resulting traces yields `references: ["metrics"]`, with stopped end ticks 70 and 38. Neither report has a snapshot or score check. `docs/reboot/model_economy_tools.md:44` nevertheless says commands, score, metrics and final snapshot replay exactly. Enable and assert final-snapshot comparison for the capped fixtures. Describe stopped-run checks accurately instead of claiming a terminal score comparison. Independent reports are `semantic-0.json` and `semantic-1.json`.

## Passing evidence and coverage

- Actual fake requests exercise all five legal operations. In both provided fixtures, the alternate recipe produces exactly one FuelRod at tick 19 and deposits it at tick 22. Power rises from 24.883163 to 25.864716 across those observations, including intervening drain. The centralized actor is scientist 0; the separate-controller handoff stores with scientist 0 and withdraws/processes/deposits with scientist 1. Each of the five commands is charged two sampled ticks. `semantic-readout.log` includes receipts, inventories, command arguments and independent replay reports.
- Independent four-case probes confirm malformed typed arguments cost zero assigned ticks, disabled storage tools are refused as undeclared with no dispatch/charge, empty-cache withdrawals reach the sim and cost two assigned ticks, and separate-controller calls override a spoofed model actor 999 with the controlled scientist. Their legal command replay passes. Centralized actor refusal is the exception above. See `interface_probe.py`, `interface-probe.log` and each case's `summary.json`/`replay.json`.
- Default schemas compare equal to main for 24 combinations of actor, synchronous mode, tool blocking mode and infrastructure option. Parsed default arguments are identical. Actual default request instructions and schemas are equal in both architectures, comparing concurrent request order as a multiset. Header keys and values are equal except fresh randomized cache keys. See `default_compare.py`, `compare_results.py` and `default-comparison.json`.
- Source inspection and matrix/fork tests confirm enabled header/manifest declaration, command forwarding, prelaunch plan disclosure, historical-registration divergence, and generic parsed-argument fork binding. Both directions of fork option changes are rejected. Ordinary observation JSON already carries shared cache contents and acting-seat offers; this diff changes no observation producer or hidden information boundary and requires no world-details flag. Economy and infrastructure options compose in schemas.

## Exact execution commands

From the target checkout, created exports with:

```sh
mkdir -p /tmp/thaw-model-economy-tools-review-20261102/tree /tmp/thaw-model-economy-tools-review-20261102/base
git archive 5e1f4909b8f8a6ab2165031158ab69d17fa48664 | tar -x -C /tmp/thaw-model-economy-tools-review-20261102/tree
git archive 700f6ee4e86cbfdc8eaa51b1aa5d3cfe9e9c9e22 | tar -x -C /tmp/thaw-model-economy-tools-review-20261102/base
```

Each export has `.venv` linked to `~/Documents/scratch/thaw/.venv`. Every Python command used `PYTHONDONTWRITEBYTECODE=1`; sim commands also used `THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/debug/thaw-sim`.

From `tree/`, each row below ran in a separate process with the exact command prefix `.venv/bin/python -m pytest -q -p no:cacheprovider -m 'not local_validation'`, followed by the listed file and `--basetemp=/tmp/thaw-model-economy-tools-review-20261102/<temporary directory>`:

| File | Temporary directory | Result | Log |
| --- | --- | --- | --- |
| tools/baselines/test_model_economy_tools.py | pytest-0 | 7 passed | test-0.log |
| tools/baselines/test_fork_resume.py | pytest-1 | 23 passed | test-1.log |
| tools/experiments/test_run_level_matrix.py | pytest-2 | 281 passed, 3 skipped | test-2.log |
| tools/baselines/test_model_infrastructure_tools.py | pytest-3 | 7 passed | test-3.log |
| tools/baselines/test_llm_agent_per_agent.py | extra-0 | 72 passed, 1 local proof deselected | extra-0.log |
| tools/baselines/test_prompt_identity_p3.py | extra-1 | 32 passed | extra-1.log |
| tools/seat/test_replay_session.py | extra-2 | 260 passed, 4 skipped | extra-2.log |

Additional actual commands, with the same Python environment above:

```sh
# From tree:
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/interface_probe.py
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/invalid_actor_repro.py
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/semantic_readout.py
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/default_compare.py /tmp/thaw-model-economy-tools-review-20261102/default-new
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/compare_results.py
# From base:
.venv/bin/python /tmp/thaw-model-economy-tools-review-20261102/default_compare.py /tmp/thaw-model-economy-tools-review-20261102/default-base
```

The exploratory interface script needed reviewer-only corrections to handle fake response dictionaries, concurrent control rows, and its assigned-clock waiting policy. Its first strict replay assertion exposed finding 1. The initial semantic script explicitly required snapshot/score references and exposed finding 2. The retained final scripts record those outcomes rather than claiming acceptance. These were audit-harness corrections, not target changes.

Identity checks: `git rev-parse HEAD`, `git rev-parse origin/main`, `git merge-base HEAD origin/main`, `git status --porcelain`, `git rev-parse '@{upstream}'`, `git ls-remote origin refs/heads/research/model-economy-tools refs/heads/main`, `git log -1 --format=fuller`, and `sha256sum` over `artifacts.sha256`'s files. A read-only `gh pr view --json number,headRefOid,baseRefName,statusCheckRollup,mergeStateStatus` is saved as `ci.json`; the fast tier was still running at that observation, while sim tiers and completed selected jobs passed. I do not claim final CI completion.

## Limits and state

No arbitrary-registry, multi-ingredient planning, consequential spoilage, hidden-rule inference, full mission, held-out task, measured-inference or paid-model claim was audited or admitted. Exact stopped snapshot equality for the committed new fixtures remains unvalidated because the snapshots were not captured. The temporary absolute-path fixture's existing config hash header behavior is not used as provenance; `artifacts.sha256` binds the actual review config. Repository source files remain unchanged and pushed at the pinned target. The report and local evidence are intentionally uncommitted under `/tmp`.

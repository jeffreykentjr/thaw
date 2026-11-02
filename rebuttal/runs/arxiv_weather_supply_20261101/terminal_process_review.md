# Independent terminal processing repair review

Decision: APPROVE

This approves the replay instrument repair for an unchanged full easier weather calibration repeat in a new directory. It does not admit the excluded easier corpus, a new tuning preset, model confirmation, or paid calls.

## Target identity and scope

Reviewed `~/Documents/scratch/thaw-weather-supply` at exact revision `6c7f84a9ba6f3dccc2754d2cff5a64d1367cfee7`. HEAD and `origin/research/weather-supply` resolve to that revision. The checkout is clean. No implementation edits, commits, or pushes were made by this reviewer. Review scripts and retained evidence are under `/tmp/thaw-weather-terminal-process-review-20261101/`.

I read the red-team skill as the fresh independent reviewer, repository CONTRIBUTING.md, status board, active run README, processing-failure contract, frozen original failure report, declarations, results, and code/test changes directly. I did not use implementation diagnostics or their scripts as execution evidence.

The frozen original producer is `5e859586cabe9c9d57702e8b77a86d124ca6b0d4`. The pinned simulator is `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`, SHA256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

## Findings

No blocking findings.

1. The new projection is limited to final `process` replies with the exact `started`/`finished` pair. The common receipt helper preserves the deposit evidence requirements: terminal score and one-tick advance, source dispatch/metadata/arguments, current public receipt, reliable snapshot tick, exactly one matching actor, complete receipt equality, and current action timestamp. The deposit-specific empty-slot and location checks remain. Pending-move logic is unchanged. The complete existing deposit and pending-move regression tests passed.
2. Processing additionally requires the exact Process arguments in both saved command buffer and ongoing action, including material mode and optional recipe ID. It requires the current integer start tick, positive integer remaining duration equal to the public receipt detail, and matching nonempty input item and positive quantity. Explicit failures remain mismatches.
3. All 1,207 original easier files matched the supplied manifest before and after fresh replay/probes. The manifest SHA256 is `321b2c3b48dd971c29b4d35e57b26bbf3aa79e6c4629a6cab3ba63a749764a58`. The directory file set also exactly matches its entries. The original report still reconstructs as incomplete, 240 episodes, one failure, no scientific groups, no reference acceptance, and no model admission.
4. I independently read all 240 original runner/replay pairs. Their recorded score, survival, outcome, metric, and landing references match; exactly one original command-result mismatch remains, in the specified seed-1117 cell. This is an instrument failure, not a scientific negative result. No original replay/report was overwritten.
5. The diff against the frozen producer contains no policy, config, clock, simulator, live harness, experimental runner, gate, or CI changes. The easier declaration exactly matches the current frozen 240-cell plan/settings/config hashes and simulator hash, world seeds 1101 through 1130, and unchanged timing-pool file hashes. Its accepted `initial_repaired` report binding is SHA256 `fbf0130554a479233edea3ab35b072b4a2e7af22c14ea9dbf17d4cece02aa1f3`. That report is complete and uncensored, fails the required holding condition, and has identical timing-source identities. The repair preserves the sole predeclared preset and finite exit.

## Independent execution evidence

The full replay suite passed: **260 passed, 4 skipped in 31.98 seconds**. The four existing skips concern viewer-dependent checks and unavailable recorded paid per-agent traces. The pinned simulator was explicitly selected, so sim-backed tests executed. The full weather suite passed: **14 passed in 11.50 seconds**.

My own `audit.py` loads the actual retained cell `easier/artifacts/solm_E133B50_replay_f1_peragentnocond_surface-weather_on_s1117`. It replays all 378 commands at 375 landing ticks in a fresh pinned simulator and requests the terminal snapshot through its reliable control socket. Natural replay passes with zero command or landing mismatches, matching outcome, score, survival, and all 18,000 metric records. The natural replay happened to use the same wrapper as the source, so it does not by itself exercise the new projection.

To exercise it, I then ran four additional complete fresh replays of that same retained command schedule, forcing only the final transport wrapper after the actual dispatch. Both ordinary-source/terminal-replay and terminal-source/ordinary-replay cases pass with exactly one `terminal_process_receipt` proof. In each direction, changing the source's public receipt detail causes exactly one command mismatch and fails replay while score/metric/world readout comparisons still pass. The negatives show score/metric equality cannot bypass the receipt requirement.

Against the independently captured real terminal snapshot, I executed **104 direct probes**, covering two positive directions and 102 negative cases. Negatives alter failures, terminal flags/outcomes/ticks, dispatch/name/result/action/actor metadata, source and replay ticks, public actor/tick, submitted and executed receipt targets/results/details, public inventory, snapshot status/ticks/actor/duplicate actor/receipt/timestamp, missing ongoing action, Process buffer slot/station/material/recipe, ongoing action/start/duration, noninteger duration, snapshot item/quantity, and changed command slot/station/material/recipe even when the source argument JSON is changed with it. Every negative rejects; both positives accept. These operate on my freshly captured real snapshot, not an implementation-supplied snapshot or helper script.

Relevant retained evidence:

- `audit.py`, `audit.log`, `natural-replay.json`
- `forced-False-negative-False.json`, `forced-True-negative-False.json`, and corresponding negative-True reports
- `fresh-terminal.msgpack`, decoded `fresh-terminal.json`, `real-snapshot-probes.json`
- `corpus.py`, `corpus.log`, `original-corpus-readout.json`
- `bindings.json`, `originals-before.json`, `originals-after.json`
- `replay-tests.log`, `weather-tests.log`, `code.diff`, empty `frozen-inputs.diff`, empty `git-status.txt`

## Commands

All commands ran from `~/Documents/scratch/thaw-weather-supply`; Python used the repository `.venv` symlink. The exact executable verification commands were:

```sh
git rev-parse HEAD origin/research/weather-supply
sha256sum ~/Documents/scratch/thaw/target/headless-research/release/thaw-sim target/weather-supply/process-repair/original-sha256.json
git diff 5e859586cabe9c9d57702e8b77a86d124ca6b0d4 HEAD -- tools/seat/replay_session.py tools/seat/test_replay_session.py
git diff --exit-code 5e859586cabe9c9d57702e8b77a86d124ca6b0d4 HEAD -- tools/baselines openreward episodes tools/experiments .github thaw-sim thaw-protocol thaw-rules.json
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-weather-terminal-process-review-20261101/pytest tools/seat/test_replay_session.py
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-weather-terminal-process-review-20261101/weather-pytest tools/experiments/test_weather_supply.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-weather-terminal-process-review-20261101/audit.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/thaw-weather-terminal-process-review-20261101/corpus.py
git status --porcelain=v1
```

An additional skip-detail query used `-k 'recorded or rendered or camera'` and `-rs`. The first invocation omitted `THAW_SIM_BINARY` and therefore additionally skipped a simulator test. Repeating that small selection with the pinned simulator yielded one passed wrong-snapshot negative and one expected unavailable-paid-trace skip (`skip-confirm.log`). This did not affect the full 260-test result, which had the pinned simulator throughout.

## Limits and next permitted action

This is a bounded pre-run repair review. I did not rerun the full scientific design, all historical initial episodes, or hosted timing-source acquisition; their accepted records remain bound and their producing inputs are unchanged. I checked all original easier artifact references, but freshly replayed only the actual failed cell and its forced-wrapper variants, alongside the complete replay/weather test suites. No paid calls were made. Viewer checks and unavailable paid-trace checks remain unvalidated here. Score/metric equality and a receipt-bound terminal projection do not claim full terminal-snapshot equality with the original run or whole-trace observation equality.

The unchanged full easier 240-cell design may now repeat in a fresh directory, using the same accepted initial report, pools, settings, policies, and declared seeds. Preserve the original incomplete corpus and require the separate completed-corpus review before any scientific acceptance.

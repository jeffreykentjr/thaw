Decision: REJECT the pre-run observation-only instrument at source revision `b7ba3f85af33f2e54ae716d8062dfb4e4600e1f0`.

This is a bounded, independent review of the input boundary and instrumentation before evaluation. It is not a verdict on baseline holding or the policy contrast. No subsequent source changes are covered.

Blocking finding

`validate_visible_decisions` in `tools/experiments/run_observation_holding.py` skips reconstruction when an ordinary billed response has `action_result` equal to `decision_not_landed` or `response_after_terminal`. The early branch precedes the output-cap check, JSON argument parsing, policy action reconstruction, and ordinary validity checks. Fresh command replay cannot fill this gap because these responses dispatch no command. The frozen README claims reconstruction of every ordinary decision.

The retained natural-terminal development trace provides a concrete counterexample. In a copy of the seed 9007 feedback probe, the first billed `decision_not_landed` response was changed to:

- `action_name = "not_a_tool"`
- `tool_args_json = "malformed JSON"`
- `max_output_tokens = 1`

The row retained its billed-response identity and no-dispatch status. `holding.inspect` accepted the corrupted trace. A fresh simulator replay returned exit code zero, `passed: true`, exact score and metric matches, eight commands, and zero command or landing mismatches. This establishes a missing consistency check, not a disputed simulator projection.

Proof: `undelivered-response-probe/probe-result.json`, the mutated `trace.jsonl` below that directory, `mutated-replay.json`, and `mutated-replay.log`. The reproducible mutation and checks are in `undelivered_probe.py`; its output is `undelivered-probe.log`.

Required repair coverage

Reconstruct all ordinary billed responses before branching on delivery status. Check the frozen output cap, parse and compare arguments, and validate the appropriate validity and dispatch labels. Preserve the difference between a selected action and an executed command. A `response_after_terminal` record must retain enough of the actual response to reconstruct its selected action, or the checker must reject it as unreconstructible. An opaque response marker cannot support the current completeness claim.

Add positive and adversarial coverage for both undelivered result forms, each scientist, malformed and changed arguments, a changed tool name and output cap, false validity/dispatch metadata, and compaction followed by an undelivered response. Keep their billed windows and token totals. Repeat the unchanged four-cell rehearsal in a new directory after the repair; retain this producer's records as excluded instrument evidence. A fresh independent review must cover the repaired source and new rehearsal before evaluation.

Verified identity and boundaries

- Local HEAD, the local remote-tracking ref, and live `git ls-remote origin refs/heads/research/observation-holding` all resolved to the reviewed revision above.
- Tracked files were clean. The two expected untracked rehearsal directories were present. This review changed no repository source, old raw record, or spend ledger.
- Simulator SHA-256: `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657` at `target/headless-research/release/thaw-sim`.
- Policy SHA-256: `297f3e0c385bac8cdee04b218ae9dff64d950688f2079d28eba2480edc697fc1`.
- Holding driver SHA-256: `a397c01a1e3d79f42e0bbdafdbfe2c3130ca267deb039f0e023172f861d05664`.
- LLM runner SHA-256: `4ea6b0c3e7934a8aaa804f566767b149ad1db42aeae1cb39ddfaffe862d55093`.
- Shared reference driver SHA-256: `3c7dbf0ce8e99e3aa979e4c7c7027fc133b7c9829e8d5c4c3655a61668b02c17`.
- Frozen README SHA-256: `3c5750ccd14846af50dc23dbf33a2b1b6b181c17a1e43a8ecb1eca571aeade75`.

`target-hashes.json` binds the inspected source, instructions, simulator, and every file in the four-cell verified rehearsal. All review writes, temporary directories, Python test outputs, and development episodes were confined to this review directory. Python bytecode and pytest cache were disabled. No hosted provider request was made.

Executed positive checks

Read `CONTRIBUTING.md`, `docs/reboot/STATUS.md`, the frozen run README, the red-team skill, and the changed producer and tests directly. The unavailable prior `repair2` path was not used as evidence. Fresh development cases were generated instead of relying on prior reviewer conclusions.

The complete `--check` of `rehearsal_verified` passed. It revalidated all four historical source pools and their raw hosted receipts, original source outcomes and costs, billed-window denominators, clock schedules, source replays, frozen source identities, per-cell draws, commands, snapshots, and fresh replays. It returned four rehearsal-only cells, zero instrument failures, zero model calls, zero dollars, and no passed reference gate.

The policy factory supplies only scientist identity and policy choice to these policies. The policy reads the public instructions and latest rendered tool JSON, has no environment, bridge, file, or observation-feed access, and ignores the textual initial observation and state-snapshot prose. Source/model choice and its turn/summary counters do not enter action selection. Feedback and rotation share inventory, energy, pending-action, route, and offered-action handling; rotation uses the frozen 1000-tick intervals.

Both focused test files were independently rerun against the pinned simulator: 62 agent tests and 28 clock tests passed, with no skips.

Two new 300-team-decision development cases used constant 5000 ms draws and seeds 9005 and 9006. Each reached tick 6123, retained 302 billed windows including two successful summaries, and passed capped snapshot and metric replay. Each had 33 gather, 28 process, and 28 deposit responses. Each scientist's first ordinary response after its summary was Observe.

Two new natural-terminal development cases used the existing `level0_12x`, two scientists, seeds 9007 and 9008, constant 5000 ms draws, and a 200-decision cap. Each ended in loss at tick 401 with 20 billed responses, including two undelivered responses. Each passed fresh score and metric replay with no terminal-reply projection waiver. These probes are not screen-profile gate evidence.

`independent_oracle.py` does not import the policy or its checker. Using each actual per-scientist prompt, a separate Floyd-Warshall route calculation, latest JSON, and summary resets, it reconstructed all 880 ordinary responses across the four rehearsal and four new development cases, including the actual undelivered terminal selections. It independently checked 884 billed windows, seeded draws, clock carries, summary counts, summary token totals, and all four response token totals. Results are in `independent-reconstruction.json`. The unmodified bounded traces passed another fresh replay, recorded in `fresh-bounded-replay-results.json`.

`source_recompute.py` independently recovered the sorted measured-window values and hashes from raw source traces. The four pools contained 911, 2463, 751, and 1477 windows, including 11, 28, 8, and 16 summaries respectively. Luna source seed 8003 and Sol source seed 8004 remained distinct. Both Sol sources remained allowance-censored prefixes. Results and token totals are in `independent-source-recompute.json`.

`gates.py` passed 22 synthetic checks: finite bounded fractions, paired bootstrap arithmetic, the practical effect threshold, completion plus competent median, a negative lower confidence bound, censoring, incomplete instrument reports with no groups, no model promotion, and the sole conditional redesign guard. Conditional redesign success branches were unit-isolated with a mocked complete report; they are not acceptance of a real initial evaluation corpus.

Adversarial checks and completeness

`negative_checks.py` created individual relocated copies and invoked the complete, unmocked `holding.check` on each. A relocated positive copy passed, proving the command-path rebasing. Rejection evidence was retained for unavailable and incompatible producer revisions; low reasoning effort; changed observation cap or tool schema; changed top-level prompt or hash; malformed JSON; invalid decision validity; hidden billed responses; hiding both response and billing flags while retaining the command/result; missing, changed, or incorrectly hashed prompts for both scientists; failed, error, empty, or fallback summaries; summary counts, failure counts, and prompt/completion totals; and aggregate response token totals. Per-copy results and the actual error messages are retained under `negative/` and in `negative.log`.

The original batch script's final snapshot mutation used the wrong snapshot shape and ended with a harness `KeyError`; that is not a product rejection. `snapshot_negative.py` independently corrected the mutation to the actual snapshot hash, changing both the final trace reference and result reference consistently. The complete check rejected it. A separately retained fresh replay (`snapshot-corruption-replay.json`) showed the snapshot hash mismatch while commands, landing ticks, end tick, and metrics matched.

The malformed ordinary undelivered response described above was accepted. That accepted negative case is the blocking finding regardless of the other rejection results. A later attempted full-screen relabel probe is not required for this verdict and is not relied upon here.

Commands and reproduction

Run from `~/Documents/scratch/thaw` using `.venv/bin/python`, with `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR=/tmp/thaw-observation-holding-final-instrument-review-20261101/tmp`.

The principal original-corpus command was:

```sh
.venv/bin/python tools/experiments/run_observation_holding.py \
  --source-batch rebuttal/runs/arxiv_clock_source_context_v3 \
  --source-batch rebuttal/runs/arxiv_clock_source_sol_coverage_v1 \
  --out-dir rebuttal/runs/arxiv_observation_holding_20261101/rehearsal_verified \
  --sim-binary target/headless-research/release/thaw-sim --check
```

The focused test commands were:

```sh
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
  .venv/bin/python -m pytest -p no:cacheprovider -q tools/baselines/test_llm_agent_per_agent.py \
  --basetemp /tmp/thaw-observation-holding-final-instrument-review-20261101/pytest-agent
THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim \
  .venv/bin/python -m pytest -p no:cacheprovider -q tools/experiments/test_headless_clock.py \
  --basetemp /tmp/thaw-observation-holding-final-instrument-review-20261101/pytest-clock
```

Additional exact harness commands were `.venv/bin/python` followed by the absolute path in this directory to `bounded.py`, `negative_checks.py`, `snapshot_negative.py`, `independent_oracle.py`, `source_recompute.py`, `gates.py`, `fresh_bounded_replay.py`, and `undelivered_probe.py`. The scripts retain the exact subprocess commands and inputs. Logs with corresponding names retain outcomes; `bounded-rows.json` and `fresh-bounded-replay-results.json` retain complete runner and replay argument lists.

Unvalidated scope

No actual evaluation episode for seeds 701 through 730 or conditional seeds 801 through 830 was run or inspected. Only planned metadata appeared in synthetic unit fixtures. The full 120-episode initial screen and any permitted repeat remain unrun and require separate independent corpus acceptance after a repaired instrument passes pre-run review. This review establishes no baseline-holding, feedback-effect, mechanic, architecture, model, or dataset claim. Synthetic token totals are not measured model usage. Unsigned public JSON consistency is not authentication of observations.

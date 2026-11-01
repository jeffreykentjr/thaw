# Independent terminal-dispatch repair review

Decision: APPROVE the bounded repair at pushed revision `5df700cfb011a281947aac6fafb3ec5057245444`, subject to the repository's CI/merge gate. The original submitted revision `fbe572be32dabe0947334dd81314fe053c4e9f50` had a blocking timestamp comparison gap found and repaired during this review. This approval covers repeating the complete, unchanged 72-cell free design in a new directory. It does not approve selective cell replacement, task redesign, an aggregate from the original sweep, a paid call, model admission, or the forthcoming full corpus.

Reviewed as a fresh built-in reviewer under a local review checklist, after reading the target checkout's CONTRIBUTING.md, status board, and `docs/reboot/observed_latency_terminal_trace.md`. The base revision is `227ceef7b`. Target checkout: `~/Documents/scratch/thaw-terminal-dispatch-trace`; remote branch: `research/terminal-dispatch-trace`. HEAD and the remote branch both resolve to the approved full revision. The reviewer made no repository edits or commits.

## Findings

1. Resolved blocking finding: the original repair accepted an incorrect final command completion tick. In a copy of the original per-scientist Luna seed-504 failed trace, changing only the genuine final command's row `tick_after` from 6844 to 6845 produced exit 0, zero command mismatches and passing score/metrics. The raw terminal ToolOutput omits action fields, so the original normalization restored `finished` but left completion time uncompared. Evidence is retained in `old-head-negative-controls/wrong_final_tick/`. The approved revision's `tool_result_reference` fills an absent completion tick from a validated terminal score and preserves explicit fields. The same tampered trace now exits 1 with `tick_after 6844, the run had 6845`. The original genuine final command remains replayable.

2. No unresolved blocking finding within this repair scope. Wrong world arguments, an unrelated final action result, a wrong score and substituted metrics all fail the actual-trace controls. Capture callbacks still fail when required seat views are unavailable and do not use terminal score fallback. Missing/nonterminal/invalid scores do not rescue a missing final view; wrong scored ticks cannot rescue a command batch.

3. Scope limit: complete fresh raw traces and total bookkeeping counters are not invariant to terminal delivery timing. The fresh five-case rehearsal has identical scored worlds, but three centralized cases record `response_after_terminal` instead of the original terminal tool acknowledgement. The per-scientist case can bill one additional final response. Consequently, synthetic total tokens, final response count, summed tool reward and physical metric tail length can differ. `five-comparison.json` records the differences explicitly. This is not evidence that all whole-trace counters are identical. The repair diff changes no timing sampler, charge algorithm, pricing code, SDK source or reward calculation. Each common per-seat billed draw/carry prefix is identical, and each fresh result passes the existing clock accounting and complete-response checks. These differences are retained rather than hidden.

## Execution and acceptance coverage

The original source run has exactly 72 rows and five error rows; its report remains incomplete. All raw files under `~/Documents/scratch/thaw-observed-latency-reference/rebuttal/runs/arxiv_observed_latency_reference_20261031/run` were hashed before artifact validation and checked unchanged afterward. The complete raw binding is `original-hashes.json`. The four source pool files copied for rehearsal are byte-identical to the original pools.

The decisive isolated check uses copies of all five original failed traces. `repair_originals.py` applies the production producer predicate to those copies, changing exactly four `dispatched` booleans and nothing else. It then invokes the approved replay implementation against each original, unchanged runner log and metrics file. All five pass command, scored tick, outcome, score hash and metric hash checks. The fifth trace's genuine final command at 6843 to 6844 is unchanged and remains one of its 96 submitted commands. The command counts across the five traces are 40, 69, 96, 105 and 120. Every original token, charged clock input, tool argument, terminal reward and terminal metadata field remains present in these copied traces; the original raw traces and failed replay reports were never rewritten. Evidence: `repaired-original-comparison.json`, `repaired-originals/*/replay.json` and `.log`.

A fresh free rehearsal also runs all five affected declared policy/world/seed/sampler/rate cases with the production command generator and the pinned simulator. All five fresh runs pass exact replay and match each original score hash and every metric record through the original scored ending tick. The ending ticks are 4049, 6844, 6844, 7007 and 7563. Applied sampled delays, charge ticks and fractional carries match every common per-seat prefix. Source pool bytes, zero model-call counts and zero dollar costs are retained. Raw measured fake-provider milliseconds and unscored physical metric tails are not equality oracles. Evidence: `fresh-five/`, `five-comparison.json`, `repair-originals.log`. Fresh runs were generated on the initial reviewed source; the follow-up changes only replay normalization. All copied-original positive and negative replay controls were rerun using the approved replay source.

The repository suites were run one file per process with bytecode writing and pytest caching disabled, and temporary paths under this review directory:

- Agent suite: 51 passed with the pinned simulator. An initial invocation without the simulator environment produced 20 passed and 31 skipped, so it was rerun with the explicit pinned binary.
- Behavior metrics suite: 42 passed.
- Original replay suite: 79 passed, 4 skipped.
- Final replay suite: 88 passed, 4 skipped, recorded in `final-replay-tests.log`.
- Independent focused probes: 48 passed, in `test_probes.py` and `probes.log`.

The independent probes exercise all four recognized terminal outcomes; zero tick acknowledgements before/at the ending tick; true next-tick ending actions; terminal score beyond the attempted dispatch; invalid score types/outcomes; regressing ticks; nonterminal action labels; retained prompt/completion/cache tokens, billed clocks and terminal reward; explicit-false cadence exclusion; absent versus explicit result fields; nonterminal `finished` labels; reliable final score timing; and capture callback refusal. The final revision also has nine additional repository tests for scored-tick normalization and malformed terminal references.

Five additional real-trace tamper controls are saved in `negative-controls.json`: wrong world command arguments, wrong final action result, wrong final completion tick, wrong score and wrong metrics. All five must fail and do fail. Existing replay integration tests also verify that moved command ticks, altered arguments and wrong final snapshots fail. This review does not waive snapshot or seat-view references.

## Reproduction commands and identities

All commands were run from the target checkout with its `.venv/bin/python`. The exact Python commands and subprocess arguments are retained in the scripts and generated rows. Core invocations:

```sh
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/agent-sim-tmp tools/baselines/test_llm_agent_per_agent.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/metrics-tmp tools/experiments/test_behavior_metrics.py
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/final-replay-tmp tools/seat/test_replay_session.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/probes-tmp3 /tmp/thaw-terminal-dispatch-trace-review-20261031/test_probes.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/repair_originals.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/negative_controls.py
```

`rerun.py` generated the fresh five cases through `run_observed_latency_reference.run_cell`; the final comparison is performed by `repair_originals.py`. Early exploratory whole-trace equality assertions in `rerun.py` failed because they incorrectly included unsampled measured wall time, physical post-score metric tails, and terminal-delivery bookkeeping. These investigative failures are not omitted product test failures; the report above states the narrower demonstrated equality.

The simulator is `~/Documents/scratch/thaw/target/headless-research/release/thaw-sim`, SHA-256 `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

Production file SHA-256 bindings:

- `tools/baselines/llm_agent.py`: `5eb54133173477eb2a16d4129cbcf3abf00e7216e08b261e49c7c07fec07ab11`
- `tools/experiments/behavior_metrics.py`: `e3a151c825529fcbab64fe82b7dc156e968f9b1cd0151f8ff66dbdba9a7e6e12`
- `tools/seat/replay_session.py`: `b5b534d2efd53c7749853feafc007e41e991eef3f0f066eeee3465e6e1920a6f`

`final-source-hashes.txt` binds all three production files, all three changed test files, the acceptance spec and status board.

No paid call was made. The previously closed four timing-source reviews, SDK receipts and paid spend ledger were not reopened or changed. The 44.0127158735 USD already used from the 100 USD allocation is background supplied for this review, not independently re-audited here. Full hosted CI, the complete repaired 72-cell corpus, wider simulator determinism and model/task admission remain outside this bounded approval. The original failed sweep stays excluded and unaggregated. Repository CI and merge requirements still apply.

A supplementary real simulator probe uses the existing `deliver_goods_dev` scenario without editing its config: Gather at tick 1, Process at tick 4, then Deposit at tick 9. The deposit lands at tick 10 and satisfies the delivery goal; the terminal score is `win` at tick 10. Recording that actual output through AgentLoop retains `dispatched=True`. `goal_win.py` and `goal-win.log` retain the exact sequence. This real goal-winning final command complements the synthetic terminal-ToolOutput and original loss-ending-command checks.

# Independent follow-up: terminal pending move projection

Decision: APPROVE the bounded follow-up at pushed revision `4b596b86ddc186ce086000423d59a2586539c2a7`, subject to repository CI and merge requirements. HEAD and `origin`'s `research/terminal-dispatch-trace` branch resolve to this exact revision; the checkout is clean. This permits another complete same-design 72-cell free repeat in a new directory. It does not admit either excluded sweep, selective replacement, pooled duplicate seeds, task redesign, paid calls, model confirmation, or the future full corpus.

This is a continuation of the fresh independent code/artifact review documented in `../REPORT.md`, with writes confined to `/tmp/thaw-terminal-dispatch-trace-review-20261031`. The acceptance spec is `docs/reboot/observed_latency_terminal_trace.md`. The production follow-up relative to `5df700cfb011a281947aac6fafb3ec5057245444` changes replay only; it changes no producer dispatch classification, token accounting, reward, sampler, source pool, SDK input, pricing or spend ledger.

## Finding and bound

The second full 72-case attempt has one genuine replay failure. The per-scientist Luna seed-504 case records a submitted `move_to` at 6843 to 6844 with action result `finished`. Its saved failed replay reports explicit `pending` instead. All 96 submitted commands are present; the score and all 6844 metric ticks match exactly.

Independent observation of five unmodified replays at the prior reviewed revision returned terminal ToolOutput wrappers and passed. In every replay, the final seat observation independently contained a submitted move, executed move, result `pending`, and `outcome_tick` 6844. Thus a terminal wrapper can omit the normal pending action result for this same world state. The evidence supports an exact terminal transport projection, not a waiver of action results. Evidence: `raw-final-replies.json`, `observed-replay-*.json`, and the unchanged original failed replay bound by `source-hashes.json`.

The new helper accepts only a recorded finished `move_to` against an explicit pending move reply. The reply must be unfinished, identify action type `move`, and have integer before/after ticks. Its before tick must equal the submitted tick. The reply completion tick, recorded command completion tick, reliable recognized terminal score tick, episode ending tick, and submitted tick plus one must all agree. The call site requires a terminal session and the precise pending-versus-finished disagreement. Projection details are recorded in `terminal_reply_projections`. It does not assert that the move reached its destination before the episode ended.

No unresolved blocking finding remains in this bounded change. Rejected, failed-precondition, invalid-target, started, success, wrong-tick, nonterminal, wrong-command and malformed-score cases are not eligible. The final score and metric comparisons remain mandatory for these source cases. Snapshot comparisons and required seat-view capture behavior are unchanged. The earlier incorrect-final-tick finding remains fixed.

## Executed evidence

- Final replay suite on the exact pushed revision: 100 passed, 4 skipped in 32.22 seconds (`replay-suite.log`). The existing integration tests include wrong arguments, displaced commands, wrong snapshots and callback/view guards.
- Forty-two independent focused helper probes passed (`test_projection_probes.py`, `projection-probes.log`). They cover the four terminal outcomes, metadata and recorded command types/results/ticks, missing or invalid terminal score, and wrong episode ending ticks.
- Seven deterministic real-source replay controls (`force_replays.py`, `repaired-forced-summary.json`) replace only the final transport reply presented to the comparison code, while replaying the complete actual command schedule and comparing original scores/metrics. Exact pending at terminal passes with one explicit projection and all 96 commands retained. Failed precondition, rejected, invalid target, arbitrary success, pending at the wrong raw tick, and an altered recorded completion tick all fail. Negative controls have identical scored worlds, proving that world equality alone does not waive their result disagreement.
- The passing forced case preserves score hash `9722dc663194a7938565c83756717c13553da566c42c48f78ff9c80b215240ef`, metric hash `10e7a3a6e55e2e03dd8d9da1499d0d5cc4e90ff4f95f2fa6ebbc4b4425bd7af9`, and 6844 versus 6844 metric records. Its projection is step 117, dispatch 6843, completion 6844, recorded finished versus replay pending.
- All five copied original failed traces were replayed again against the current repair and their original runner logs/metrics. All pass; four copied dispatch flags are changed by the production predicate, while the genuine final submitted command is retained. The original world-command, final-result, final-tick, score and metric tamper controls were also rerun and all reject. See `original-five-recheck.log`, `original-negative-recheck.log`, `../repaired-original-comparison.json` and `../negative-controls.json`. These reruns refresh reviewer output copies only.

Both excluded original runs were counted and hashed independently. Each has 72 rows and 367 files. The first has five errors and the second one error. Both saved reports remain `incomplete`, with empty aggregate groups, zero model calls/cost, and model confirmation false. The first run still matches the hashes recorded before the prior review. All 734 raw files match the new `both-excluded-sweeps-hashes.json` after this follow-up. Neither raw traces nor original failed replay reports were modified. The 144 excluded attempts remain in their original denominators; none becomes a replacement accepted episode.

## Commands and bindings

Commands ran from `~/Documents/scratch/thaw-terminal-dispatch-trace`, using its virtual environment. Bytecode/cache writes were disabled and temporary paths placed under this review scope.

```sh
PYTHONDONTWRITEBYTECODE=1 THAW_SIM_BINARY=~/Documents/scratch/thaw/target/headless-research/release/thaw-sim .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/terminal-projection/replay-suite-tmp tools/seat/test_replay_session.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/tmp/thaw-terminal-dispatch-trace-review-20261031/terminal-projection/probes-tmp /tmp/thaw-terminal-dispatch-trace-review-20261031/terminal-projection/test_projection_probes.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/terminal-projection/observe_replays.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/terminal-projection/force_replays.py --tag repaired
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/repair_originals.py
PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/thaw-terminal-dispatch-trace-review-20261031 .venv/bin/python /tmp/thaw-terminal-dispatch-trace-review-20261031/negative_controls.py
```

`observe_replays.py` and the before-fix forced controls establish the prior-revision behavior. Final forced controls, helper probes, all five original repairs, negative controls and the complete replay suite use the follow-up repair. Raw terminal timing is variable, so forced reply controls make the exact transport path reproducible instead of relying on favorable delivery timing.

Pinned simulator SHA-256: `cd5668be9d986a52e5c4df89d30370bfd5d6a8242c5dde6ad43b17599a080657`.

Final changed file SHA-256:

- `tools/seat/replay_session.py`: `d61b84cc768dda7856951d22472400107875b2948a51f30f2e1234d4b9ee0355`
- `tools/seat/test_replay_session.py`: `01b2df3a7882304d0835ecc6588a26206a0483dff6f7f06d86caeec9778ab62e`
- Acceptance spec: `8a7e1e677eb404c24073b6fa2eecf0f8a034da09fccfbff60092ee1bf77b86b0`
- Status board: `6c24f35806b74a21e9f3b07feeeab2256230f0bba0a2758a2a0581db3f358ba9`

The source code bindings are also in `final-source-hashes.txt`; reviewer artifact bindings are in `artifact-bindings.json`.

The prior review's terminal-delivery counter limits still apply: exact scored world equality does not establish whole-trace token/reward equality across newly generated episodes. No new paid source audit or paid calls were performed. Hosted CI, the complete third 72-case corpus and its independent artifact/replay acceptance are not validated by this report. The original and second raw failed sweeps remain excluded and unaggregated.

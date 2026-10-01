# GPT-6 debug probes v1

Why GPT-6 Luna and Sol scored low in our harness, and whether the harness fixes
change that. Findings and results: `docs/reboot/gpt6_debug.md`.

Authorization: the owner has authorized AWS runs when they are the logical next
step, and this investigation is the owner's own request (relayed by the
coordinator on 2026-09-25: find why GPT-6 underperforms, fix what is ours,
validate with small paid probes). Hard cap: 40 USD, one ledger-wide cap on the
new ledger `rebuttal/runs/reboot_gpt6_debug_spend.jsonl` (`--max-spend-usd 40`
on every runner).

Arm: the P1 gate arm, `fog_r60_1x`, per-agent, two scientists, messaging on with
wake on message, `assigned16`, the paused clock, division hint on (as in the P1
and roster-bridge references), compaction at 40,000 tokens, condition header
off (cell suffix `nocond`). Effort low unless marked.

| block | controller | route | purpose | seeds | planned USD |
|---|---|---|---|---|---|
| `smoke_luna6m` | `luna6m` | Mantle us-east-1 | 8 turns per scientist: the path works end to end | 1 | under 0.05 |
| `smoke_luna6c` | `luna6` | Converse, reasoning replay on | 8 turns per scientist: replay accepted through the whole stack | 1 | under 0.05 |
| `luna6m_lo` | `luna6m` | Mantle us-east-1 | GPT-6 Luna on the GPT-5.6 instrument, effort low | 1-3 | about 1 |
| `luna6m_med` | `luna6m` | Mantle us-east-1 | the same at effort medium | 1-3 | about 1.5 |
| `luna6c_lo` | `luna6` | Converse, replay and full tool descriptions | the Converse fixes alone, effort low | 1-3 | about 1 |
| `solm_lo_a`, `_b`, `_c` | `solm` | Mantle us-east-1 | GPT-6 Sol on the GPT-5.6 instrument, effort low, one seed per out-dir | 1, 2, 3 | about 25 |

More seeds only if the fixes change the picture, within the cap.

## What happened

- `smoke_luna6m` failed all four attempts before any model call: `llm_agent`
  refused non-GPT-5.6 models on the Mantle path (fixed in `llm_agent`, no
  spend). The smoke was rerun as `smoke_luna6m_b`.
- Added after the first results, within the cap: `luna6m_hi` (effort high,
  seeds 1-3, estimate 0.4), since effort decided the low and medium arms;
  `solm_lo_d` and `solm_lo_e` (Sol seeds 4 and 5, one per out-dir so they ran
  in parallel), after Sol won seeds 1-3; `luna6m_med_s4` to `luna6m_med_s8`
  (effort medium, seeds 4 to 8, one per out-dir), after medium won seed 1;
  `luna6c_med_s1` to `_s3` (GPT-6 Luna on the fixed Converse path at effort
  medium, seeds 1 to 3), to tell the route from the effort at medium.
- The runner took the cost floor of the Luna blocks from the smoke's capped
  episode on the ledger (0.0043 USD) rather than the estimate, so those
  reservations were small; the ledger-wide cap still held.
- A launch refuses uncommitted source changes, so the draft record was moved
  out of the tree while blocks were launched.

Command, per block: `launch_block.sh BLOCK CONTROLLER SEEDS ESTIMATE [flags]`,
checked with `--plan-only` and the fake provider first. The blocks run detached,
with one waiting shell.

The traces stay on the machine that ran them. Only summaries, manifests and
derived records are committed.

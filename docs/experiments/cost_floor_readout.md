# Cost floor readout: prompt caching and per-model pricing

Status: measured readout, 2026-09-02. Branch of record: experimental-bugs.
Evidence: rebuttal/runs/cost_floor_smoke_v1 (probe outputs, four settled
paid episodes, spend ledger). All figures below are [M] measured from those
committed artifacts unless tagged [D] derived or [P] proxy.

This document records what the cost-reduction engineering batch measured on
real, running, validated code. It decides nothing about scope or design. It
supersedes two premises of docs/experiments/cost_reduction_options.md: that
no caching existed anywhere in the stack (server-side caching was already in
effect and simply never read), and that both models bill at 2.5/10.0 USD per
Mtok (they do not).

## 1. What changed in the code

- The harness now reads `usage.input_tokens_details.cached_tokens` and
  `cache_write_tokens` on every call and records them per call
  (`tokens_cached`, `tokens_cache_write`) and per episode (summary schema 5).
- Cost is priced per model from `tools/baselines/llm_pricing.py` (Bedrock
  list, effective 2026-07-30: terra 2.20 in / 13.20 out / 0.22 cache read /
  2.75 cache write; luna 0.22 / 1.32 / 0.022 / 0.275 USD per Mtok) with the
  cache-aware identity (uncached input at the input rate, cache reads at
  0.1x, cache writes at 1.25x). Every summary row also carries
  `cost_usd_legacy_flat` (the old 2.5/10.0 model) for comparability.
- `MantleProvider` gained `conversation_mode=stateless` (explicit input
  array: developer instructions, local history since the last reset, new
  turn items; reset-8 window preserved exactly) and
  `cache_mode={off,implicit,explicit}` (explicit adds breakpoint markers and
  a `prompt_cache_key`). The chained mode is unchanged on the wire.
- One bearer token and one HTTP client per episode instead of per call.
- A fake Responses-API provider (`--provider fake`, `--llm-provider fake`)
  runs the whole loop, trace, summary row, and ledger for USD 0 with a
  prefix-hash cache simulation.
- The byte-identical `mechanics` JSON block moved out of every per-turn
  observation into the system prompt (once per episode).
- The runner reserves per condition instead of by campaign-wide running max,
  prints a cost projection after every settle, and aborts when observed
  per-condition costs project past the cap. The runner now requires
  THAW_AWS_PROFILE and preflights the credentials; llm_agent.py's own
  --aws-profile default was aligned on 2026-09-02 after the equivalence probe
  (default from THAW_AWS_PROFILE, required for --provider mantle).
- `tools/experiments/reconcile_spend.py` reconciles traces, summary rows, and
  ledger under three pricing bases; `tools/experiments/probe_billing.py` is
  the standalone billing probe.

## 2. Billing probe (rebuttal/runs/cost_floor_smoke_v1/probe)

36 direct Responses API calls, both models, a 12000-char static block
(2951 tokens), reasoning effort low. Cost 0.16 USD at list prices (0.32
under the old flat model) [M].

| Question | Answer [M] |
|---|---|
| Does Bedrock report cache usage? | Yes. `cached_tokens` and `cache_write_tokens` arrive on every response, both models. |
| Is caching on without any request change? | Yes. An identical stateless request repeated: 2949 of 2951 input tokens cached, 0 written. Implicit mode is the default. |
| Explicit breakpoints and `prompt_cache_key`? | Accepted; same hit pattern as implicit (2949 cached on repeat and on a new tail). |
| Does the `previous_response_id` chain re-bill the instructions each turn? | Yes. Chained turns billed 2947, 5805, 8652 input tokens; each turn wrote about 2850 new tokens (the instructions block again) and read the rest from cache. This confirms the W3 inference in cost_reduction_options.md Section 2. |
| Is `instructions=` the same as a developer message? | Yes. Both bill 2951 tokens and share the same cache entry (2949 cached across the two forms). |
| Are replayed reasoning items accepted (stateless by id)? | Yes, both models, three turns; turn 2 and 3 wrote only 48 tokens each. The encrypted fallback (`store=false`, `include=reasoning.encrypted_content`) also works. |
| Are replayed text message items accepted? | Yes (turn 2 completed on both models). That variant missed the cache on turn 2 (`tool_choice` differed between turns, which changes the prefix). |
| Latency | First call 2.1 to 3.6 s (token mint plus cold cache); subsequent calls 0.5 to 0.9 s. |

## 3. Paid smoke episodes (rebuttal/runs/cost_floor_smoke_v1/{chained,stateless})

Four episodes through the real runner (`run_level_matrix.py`), level1_1x,
seed 0, 40 steps each (40 provider calls; 41 trace rows including the
final-state row; 4 resets at interval 8),
max_output_tokens 1024, reasoning effort low, mechanics block in the system
prompt, 2 Hz replay clock for the replay arm. Summary rows, traces, manifest,
SHA256SUMS, and the spend ledger are committed; `reconcile_spend.py` matches
traces, rows, and ledger to the cent under all three bases. Total settled
spend 1.14 USD [M].

| Cell | Mode | Prompt tok | Cached frac | Write tok / call | Cost USD (list, cache-aware) | Cost USD (legacy flat) | Cost / call | Latency p50 ms |
|---|---|---|---|---|---|---|---|---|
| terra_L1_paused | chained / off | 724474 | 0.784 | 3817 | 0.5885 | 1.8362 | 0.0144 | 1041 |
| terra_L1_paused | stateless / explicit | 377087 | 0.852 | 1363 | 0.2582 | 0.9682 | 0.0063 | 984 |
| terra_L1_replay_f1 | stateless / explicit | 368267 | 0.850 | 1341 | 0.2679 | 0.9568 | 0.0065 | 1299 |
| luna_L1_paused | stateless / explicit | 373267 | 0.852 | 1345 | 0.0245 | 0.9505 | 0.0006 | 868 |

Per-turn structure [M, from the traces]:

- Chained: billed input grows about 3700 tokens per turn within a window
  (the instructions block re-inserted plus the new observation), and every
  checkpoint reset starts cold (0 cached on the reset call). The chain
  accumulates repeated instruction copies, so the window-8 peak is 31.9k
  tokens.
- Stateless: billed input grows about 1250 tokens per turn (only the new
  observation and outputs), the developer block stays cached across resets
  (3468 cached on the reset call), and the window-8 peak is 14.7k tokens.
- Latency p50 is unchanged between modes in the paused arm (1041 vs 984 ms).
  The replay arm's 1299 ms is within the day-to-day provider variation
  already documented; the treatment variable is not visibly moved by the
  caching change on this sample (n = 41 calls per arm), but this is one
  episode and should be re-checked in any replay-arm probe.

Cost multipliers relative to the old chained flat model, per call, same
calls (terra chained legacy = 0.0448 USD per call) [D]:

| Instrument | terra | luna |
|---|---|---|
| chained, priced with cache truth and list prices | 0.321 | 0.032 [P: terra token structure at luna prices] |
| stateless / explicit, list prices | 0.141 | 0.013 |

## 4. Revised cost floor [D]

Applying the multipliers above to the corrected family projections of
cost_reduction_options.md (W5: full 4-contrast family at n=10 = 5251.91,
of which terra cells 3400.43 and luna cells 1851.48; terra_L1 alone 1508.49
at n=10 and 1206.79 at n=8), all in USD:

| Design | Old projection (flat model) | Chained at true billing | Stateless / explicit |
|---|---|---|---|
| Full 4-contrast family, n=10 | 5251.91 | about 1150 | about 505 |
| terra_L1 primary only, n=10 | 1508.49 | about 485 | about 215 |
| terra_L1 primary only, n=8 | 1206.79 | about 385 | about 170 |
| Stack 1 (cost_reduction_options.md Section 6) | 2528.28 | about 700 | about 320 |

Under the stateless instrument the full family fits inside the current USD
1500 envelope roughly three times over. These are per-call multipliers
measured on 40-step episodes; the cached fraction settles into the same
window-8 cycle from turn 1, so longer episodes should track it, but the
replay-arm call counts and the day-scale luna latency variation are
unchanged risks from the option catalogue.

## 5. Historical spend, reconciled against Cost Explorer [M]

Pulled 2026-09-02 via the Cost Explorer API (account ACCOUNT_ID, credits
excluded; the account runs on credits, so the default net view shows zero).
The models bill as separate marketplace services ("OpenAI GPT-5.6 Terra
(Amazon Bedrock Edition)", same for Luna), with usage types per region for
input, output, cache_read, and cache_write_30m, quantities in Mtok. Unit
prices observed on every line: terra 2.20 / 13.20 / 0.22 / 2.75, luna 0.22 /
1.32 / 0.022 / 0.275 USD per Mtok, identical to `llm_pricing.py`. Plain
input is negligible (0.25 Mtok of terra across the whole month): on this
endpoint every input token is billed as either a cache read or a cache
write, so the cached fraction is the whole cost story and cache writes carry
the 1.25x premium.

| UTC day | What ran (ledger) | Ledger USD (flat) | Invoice USD | Ratio | Terra read share of input |
|---|---|---|---|---|---|
| 2026-08-18 | rescue C arms | 306.75 | 80.89 | 0.26 | 0.78 |
| 2026-08-28 to 30 | phase 1, 2, 3 fast families and the corrected campaign | 2365.05 | 1287.66 | 0.54 | 0.37 (reset-2 families dominate) |
| 2026-08-31 | reset-8 / 2 Hz pilot | 313.76 | 73.41 | 0.23 | 0.79 |

Token volumes reconcile: Aug 28 to 30 carry 953 Mtok of terra plus luna input
against 946 Mtok implied by the flat ledger, and Aug 31 carries 132 Mtok
against 125. The day-level split does not separate the corrected campaign
from the fast-family phases that ran on the same days, so the campaign's own
invoice figure is bounded by the three-day aggregate, not isolated.

The pilot day validates the smoke multipliers directly: terra 223.81 flat
to 70.60 invoiced (0.315, predicted 0.321); luna 89.96 to 2.82 (0.031,
predicted 0.032). The reset-2 fast families were write-heavy (37 percent
read share), which is why the three-day ratio is 0.54 rather than 0.32:
at reset-2 nearly every token is a fresh cache write at 1.25x.

Attribution caveat: Cost Explorer splits by model and region, not by
workload. Other jobs in this account use the same models in the same region
(for example 2026-08-27 carries 30.99 USD of luna, including long-context
usage types thaw never produces, on a day with no thaw run). The invoice
therefore validates unit prices and cache-billing semantics, and the
token-volume match bounds any contamination of the thaw days at a few
percent, but it is not a workload-specific spend figure. Thaw's own spend
is the trace-derived, cache-aware `cost_usd` (schema 5 onward), which
reconcile_spend.py ties to per-call usage fields; the invoice is a check on
it, not a replacement. Exact attribution would need a dedicated member
account or region for thaw traffic.

Marketplace lines lag about two days; the 2026-09-02 probe and smoke were
not yet visible at pull time.

## 6. Unverified and out of scope

- The 2026-09-02 probe and smoke lines (not yet posted at pull time).
- Behavioral equivalence of the stateless instrument to the chained one on
  full episodes; the window is identical by construction and pinned by
  tests, and the probe shows identical rendering of the instructions, but
  play quality was not compared (40-step smoke episodes are not an outcome
  measurement).
  The paired full-episode probe that measured this is
  docs/experiments/instrument_equivalence.md (complete 2026-09-02: B PASS,
  C PASS, replay latency p50 -12.3 percent under the 15 percent rule; the
  stateless instrument is in force under Amendment 1 Part A).
- Switching the campaign instrument (chained to stateless, mechanics block
  in the system prompt) requires an amendment to
  rebuttal/reset8_2hz_rerun_preregistration.md before any campaign spend.
  The runner defaults now match Amendment 1 (stateless, explicit cache,
  reasoning replay by id, mechanics block on, seeds 1 to 12), pinned by
  tools/experiments/prereg.py; every manifest and summary row records the
  values actually used.

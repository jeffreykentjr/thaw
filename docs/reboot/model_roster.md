# Model roster check, 2026-09-24

What the new Bedrock models cost per Thaw episode, measured on the P1 gate arm, and
which of them P2 should use. Records: `rebuttal/runs/reboot_roster_check_v1`. Spend:
7.53 USD settled on `rebuttal/runs/reboot_p2_spend.jsonl` under a 10 USD cap, plus
about 0.2 USD of unmetered routing probes (a few calls each). The ledger overstates
the Opus 5.5 episode by 0.40 USD (see "Harness fixes").

The follow-up bridges (section "Bridges" below) ran the same day on the P1 gate
arm: records `rebuttal/runs/reboot_roster_bridges_v1`, 22.52 USD settled on the
same ledger under a ledger-wide cap of 42.53 USD. The recommendation below is the
revised one.

## How the models are reached

| controller | model id the runner calls | endpoint | caching | effort field |
|---|---|---|---|---|
| `terra`, `luna` | `openai.gpt-5.6-terra`, `openai.gpt-5.6-luna` | Mantle Responses, us-east-2 | explicit breakpoints | `reasoning.effort` |
| `sol`, `luna6` | `global.openai.gpt-6-sol`, `global.openai.gpt-6-luna` | Converse, global profile | automatic; a `cachePoint` is refused (AccessDeniedException) | `reasoning.effort` in `additionalModelRequestFields` |
| `opus55` | `global.anthropic.claude-opus-5-5` | Converse, global profile | only at a `cachePoint` (the provider sends two) | `output_config.effort` |
| `solm`, `luna6m` (added 2026-09-25) | `openai.gpt-6-sol`, `openai.gpt-6-luna` | Mantle Responses, us-east-1 | explicit breakpoints | `reasoning.effort` |

- Update 2026-09-25 (`gpt6_debug.md`): Mantle serves GPT-6 in us-east-1 under
  the bare ids, on the same Responses instrument as GPT-5.6; us-east-2 and
  us-west-2 still return 404. The line below held for us-east-2.
- GPT-6 and Opus 5.5 are not on the Mantle gateway (404 for every id form), and
  Converse refuses the bare ids for on-demand use; only the `global.` and `us.`
  inference profiles work.
- Neither family accepts `temperature`. Opus 5.5 refuses `toolChoice` "any";
  the runner uses "auto". Opus 5.5 thinking cannot be turned off; at effort low
  it returned visible text on 17 of 117 turns and never hit the 1024-token
  output cap.
- Converse reports `inputTokens` without the cache counts, which arrive as
  `cacheReadInputTokens` and `cacheWriteInputTokens`. It reports no separate
  reasoning count; reasoning is inside `outputTokens`.
- GPT-6 on Converse is slow: about 10.7 s per call at the median (8 to 12 s even
  for a one-line prompt, on both the global and the us profile), against 1.6 s
  for GPT-5.6 Luna on Mantle and 1.9 s for Opus 5.5. The per-agent scheduler
  issues calls one at a time on the paused clock, so a 700-turn GPT-6 episode
  takes about 2 hours of wall time. It fits the 4-hour wall cap.
- The Claude tokenizer counts about 1.57 times as many tokens as GPT-6 on the same
  text (legibility prompts: 63,829 against 40,623 tokens).

## Prices

`tools/baselines/llm_pricing.py` carries each rate with its source.

| model | input | cache read | cache write | output | source |
|---|---|---|---|---|---|
| GPT-5.6 Terra, regional | 2.20 | 0.22 | 2.75 | 13.20 | Cost Explorer, us-east-2 (confirmed again 2026-09-24) |
| GPT-5.6 Luna, regional | 0.22 | 0.022 | 0.275 | 1.32 | Cost Explorer, us-east-2 (confirmed again 2026-09-24) |
| GPT-5.6 Sol, regional (reference, not in the table) | 4.40 | 0.44 | 5.50 | 22.00 | Cost Explorer, us-east-1 |
| GPT-6 Sol, global | 2.00 | 0.20 | 2.50 | 10.00 | published OpenAI list price (checked 2026-09-25) |
| GPT-6 Sol, regional | 2.20 | 0.22 | 2.75 | 11.00 | published list x 1.1 regional uplift |
| GPT-6 Luna, global | 0.10 | 0.010 | 0.125 | 0.50 | published OpenAI list price (checked 2026-09-25) |
| GPT-6 Luna, regional | 0.11 | 0.011 | 0.1375 | 0.55 | published list x 1.1 regional uplift |
| GPT-6 Astra, global | 10.00 | 1.00 | 12.50 | 50.00 | published OpenAI list price (checked 2026-09-25) |
| GPT-6 Astra, regional | 11.00 | 1.10 | 13.75 | 55.00 | published list x 1.1 regional uplift |
| Claude Opus 5.5, global | 4.00 | 0.20 | 5.00 | 20.00 | AWS Pricing API |
| Claude Opus 5.5, regional | 4.40 | 0.22 | 5.50 | 22.00 | AWS Pricing API; matches Cost Explorer us-east-1 |
| Claude Sonnet 5, global | 2.00 | 0.20 | 2.50 | 10.00 | AWS Pricing API |
| Claude Sonnet 5, regional | 2.20 | 0.22 | 2.75 | 11.00 | AWS Pricing API |

USD per million tokens. The GPT-6 rates are not in the AWS Pricing API. Cost
Explorer, checked at 14:13 UTC on 2026-09-24, had no GPT-6 or us-east-2 Opus 5.5
rows yet: it lags up to a day (snapshot: `cost_explorer_2026-09-24T1413Z.json`,
usage records only, credits excluded). Recheck with the query in the record
README before any campaign relies on the GPT-6 rates. We run on credits: the
credit burn equals these usage figures.

## Where the money goes

A P1 per-agent episode resends each scientist's whole conversation every turn.
The compaction budget (120,000 tokens) sets the average prompt at about 60,500
tokens per turn, and 98 percent of it is a cache read. Cost is roughly the
turn count times (context size times the cache-read rate, plus the new tokens
times the cache-write rate). Output is 1 to 6 percent. This model reproduces
the P1 measurements to within 1 percent per turn (Luna 0.00165 against 0.00163
measured, Terra 0.01685 against 0.01686).

## Measurements

One seed of `sol`, `luna6` and `opus55` on `fog_r60_1x`: per-agent, 2 scientists,
messaging off, `assigned16`, effort low, compaction at 120,000 tokens. Step caps
per scientist: Sol 150, Luna 6 120, Opus 5.5 60. One extra Luna 6 run used
compaction at 40,000 tokens. The GPT-5.6 rows are P1 means (`FOGR60_assigned16`,
per-agent, 8 Luna and 9 Terra episodes).

| model | turns | ticks reached | prompt per turn | cache hit | cache write per turn | output per turn | turns per 1000 ticks | USD per turn, measured | USD per turn, steady state |
|---|---|---|---|---|---|---|---|---|---|
| GPT-5.6 Luna (P1) | 646 per episode | 16,198 | 60,502 | 0.983 | 1,008 | 32.1 | 39.9 | 0.00163 | 0.00165 |
| GPT-5.6 Terra (P1) | 789 per episode | 18,000 | 61,405 | 0.982 | 1,107 | 41.2 | 43.8 | 0.01686 | 0.01685 |
| GPT-6 Sol | 300 | 7,977 | 53,988 | 0.966 | 1,811 | 23.4 | 37.6 | 0.0152 | 0.0167 |
| GPT-6 Luna | 164 | 6,245 (team lost) | 42,518 | 0.977 | 959 | 19.6 | 26.3 | 0.00055 | 0.00073 |
| GPT-6 Luna, 40k budget | 240 | 9,011 | 23,323 | 0.920 | 1,867 | 30.7 | 26.6 | 0.00046 | 0.00047 |
| Claude Opus 5.5 | 117 | 2,881 | 45,025 | 0.967 | 1,468 | 57.4 | 40.6 | 0.0172 | 0.0205 |

- Tokens are each model's own. Reasoning tokens are not reported separately on
  Converse; they are inside the output count, which stays at 20 to 60 tokens
  per turn at effort low.
- "Measured" is the smoke's own mean. Its contexts had not yet grown to the
  compaction sawtooth (Sol compacted twice, Luna 6 and Opus never).
  "Steady state" puts the model's measured write and output counts on P1's
  60,502-token average prompt (23,323 for the 40,000 budget, with that run's
  3.6 percent compaction share). Steady state is the figure to plan with.
- Sol writes more to the cache per turn than Luna 6 does (1,811 against 959).
  Its hit rate is lower too. The smoke does not say why.
- Turns per 1000 ticks come from the first 3,000 to 9,000 ticks and are not yet
  stable. GPT-6 Luna takes fewer turns per tick than GPT-5.6 Luna (26 against
  40): it waits longer between commands.
- Capability, all anecdotal: every model answered the P1 legibility set 8 of 8
  in one repetition (Luna 6 0.005 USD, Sol 0.09, Opus 5.5 0.26). The pass rule
  needs 2 repetitions, which this check did not run. Over the smoke horizons,
  Sol, Opus 5.5 and the 40k Luna 6 were alive when their step caps ended. The
  120k Luna 6 team lost at tick 6,245. That is one seed with a different
  context budget, not evidence about either budget.

## Projected cost per 18,000-tick episode

Two scientists at the full horizon, steady-state cost per turn, compaction at
120,000 unless marked. "Own rate" uses the model's measured turns per 1000 ticks;
"Luna rate" uses P1 Luna's 39.9 for comparison.

| model | USD per episode, own rate | USD per episode, Luna rate | at a 40k budget, own rate | relative to Terra |
|---|---|---|---|---|
| GPT-5.6 Luna | 1.18 | 1.18 | 0.76 | 0.09 |
| GPT-6 Luna | 0.35 | 0.53 | 0.22 | 0.03 to 0.04 |
| GPT-5.6 Terra | 13.28 | 12.10 | 8.64 | 1 |
| GPT-6 Sol | 11.28 | 11.97 | 7.66 | 0.85 to 0.99 |
| Claude Opus 5.5 | 14.96 | 14.70 | 12.71 | 1.13 to 1.21 |
| Claude Sonnet 5 (estimate: Opus 5.5's token shape) | about 11.9 | about 11.6 | | about 0.9 |
| GPT-5.6 Sol (Terra's shape) | 26.42 | 24.07 | 17.14 | 2.0 |
| GPT-6 Astra, regional (Terra's shape, predicted) | 66 | 60 | 43 | 5.0 |

Per episode, a model's cost scales with the scientist count (four scientists:
double these). Terra measured 13.30 in P1 against 13.28 projected.

P2's planned batches (`p2_design.md` section 7), scaled by these per-episode
ratios at 120k (at 40k in brackets):

| batch (planned USD) | GPT-5.6 Luna | GPT-6 Luna | GPT-5.6 Terra | GPT-6 Sol | Opus 5.5 |
|---|---|---|---|---|---|
| B1, weak slot (87) | 87 (56) | 26 (16) | | | |
| B3, weak slot (25) | 25 (16) | 7 (5) | | | |
| B2, strong slot (about 115; cap 128) | | | 115 (75) | 98 (66) | 130 (110) |

## Bridges

All on the P1 gate arm: per-agent, two scientists, messaging on with wake on
message, `assigned16`, paused clock; `fog_r60_1x` unless marked full vision.
Survival fraction over 18,000 ticks, 95 percent percentile bootstrap over seeds
(10,000 resamples, RNG seed 0), wins with Clopper-Pearson intervals. Comparisons
across models and runs are unpaired, as in `p2_design.md` section 7 (these
conditions have no seed-dependent world randomness). The budget pair is also
shown paired by seed. Records: `rebuttal/runs/reboot_roster_bridges_v1`
(`analysis.json`).

| arm | n | mean survival [95% CI] | wins [CP 95%] | USD per episode | turns per 1000 ticks | wall per episode |
|---|---|---|---|---|---|---|
| GPT-5.6 Luna, 120k, P1 B1 (reference) | 20 | 0.854 [0.796, 0.912] | 9 [0.23, 0.69] | 0.98 | 39.0 | 20 min |
| GPT-5.6 Luna, 120k, this batch | 10 | 0.883 [0.797, 0.963] | 5 [0.19, 0.81] | 1.03 | 39.6 | 24 min |
| GPT-5.6 Luna, 40k | 10 | 0.882 [0.806, 0.955] | 5 [0.19, 0.81] | 0.58 | 40.8 | 18 min |
| GPT-6 Luna, effort low | 10 | 0.354 [0.309, 0.411] | 0 [0, 0.31] | 0.11 | 30.2 | 54 min |
| GPT-6 Luna, effort low, full vision | 4 | 0.395 [0.339, 0.452] | 0 [0, 0.60] | 0.18 | 27.8 | 50 min |
| GPT-6 Luna, effort high | 5 | 0.881 [0.760, 1.000] | 3 [0.15, 0.95] | 0.59 | 41.0 | 81 min |
| GPT-5.6 Terra, P1 B2 (reference) | 9 | 1.000 | 9 | 13.30 | 43.8 | |

Per turn (tokens from the traces, the method above):

| arm | prompt per turn | cache hit | cache write per turn | output per turn | USD per turn |
|---|---|---|---|---|---|
| GPT-5.6 Luna, 120k | 60,373 | 0.983 | 1,045 | 32.8 | 0.00164 |
| GPT-5.6 Luna, 40k | 25,187 | 0.955 | 1,132 | 44.4 | 0.00090 |
| GPT-6 Luna, effort low | 41,115 | 0.977 | 947 | 20.6 | 0.00053 |
| GPT-6 Luna, effort high | 57,261 | 0.961 | 2,234 | 59.5 | 0.00086 |

**Context budget (GPT-5.6 Luna, 10 seeds each).** 40k against 120k: survival
0.882 against 0.883, difference -0.001, unpaired [-0.114, +0.112], paired by
seed [-0.082, +0.090]. Five wins each. The 40k arm costs 43 percent less per
episode (0.58 against 1.03 USD) and 45 percent less per turn. It compacts 18.5
times per episode instead of 4.3; its output per turn rises from 33 to 44
tokens; its turn rate is the same. The 120k arm of this batch also matches P1
(+0.029, [-0.074, +0.126]), so the build has not moved the reference. At this
sample size the test can rule out a loss of more than about 0.08 in survival,
not a smaller one.

**GPT-6 Luna at effort low is far weaker than GPT-5.6 Luna.** Fogged 0.354
against 0.854 (difference -0.50, [-0.58, -0.42]); full vision 0.395 against 1.000
(-0.61, [-0.66, -0.55]). Every episode was lost, most before tick 7,500. It takes
about 30 turns per 1000 ticks against GPT-5.6 Luna's 40, observes and advances
the clock more, and gathers and deposits much less (seed 1 at full vision: 13
deposits in 181 turns). It fails at full vision too, so this is not a fog
effect. The instrument differs as well: GPT-6 runs on Converse, which does not
replay reasoning between turns, while GPT-5.6 on Mantle replays its reasoning
items. That confound is not separated here.

**GPT-6 Luna at effort high recovers.** Fogged 0.881 [0.760, 1.000], 3 wins in 5
(seeds 1, 3 and 4 to the horizon; 2 and 5 lost near 0.70, like GPT-5.6 Luna's
losses). Paired by seed against effort low: +0.48 [+0.27, +0.66]. It does not
reach Terra's fogged 1.000: two of five seeds lost. Its survival is in line with
GPT-5.6 Luna at effort low (0.854 in P1, 0.883 here). It costs 0.59 USD per
fogged episode, 58 percent of GPT-5.6 Luna in this batch, but takes 81 minutes
of wall time against 24. A duplicate seed-4 run also reached the horizon.

**Reliability.** GPT-6 Luna on Converse stalled for minutes at a time during the
batch: 180-second read timeouts on both the global and the us profile, plus one
InternalServerException. Converse had no retry for these, so each stall ended its
episode as `provider_failure`. 30 of 50 GPT-6 attempts failed that way, and the
runners were resumed with `--max-attempts 4`. The Converse provider now retries
timeouts and the transient 5xx classes (commit `03437e54`, used by the attempts
launched after 17:12 UTC; it rescued 10 requests). One full-vision seed (2) failed
all four attempts and is missing. The failed attempts are billed and counted in
the spend. A second effort-high attempt of seed 5 was stopped by hand after seed
5 had settled in another block; its partial cost (0.02 USD) is settled on the
ledger.

Cost Explorer still showed no GPT-6 rows at 21:29 UTC. The rates were then
confirmed from published sources on 2026-09-25: OpenAI's price list
(developers.openai.com/api/docs/pricing) gives Sol 2.00 / 0.20 / 10.00, Luna
0.10 / 0.01 / 0.50 and Astra 10.00 / 1.00 / 50.00 per Mtok (input, cached
input, output); AWS states Bedrock pricing in commercial regions matches
OpenAI direct pricing; OpenAI documents a 10 percent uplift for regional
processing of models released on or after 2026-03-05, the x1.1 seen for
GPT-5.6. Cache writes are not listed and keep the 1.25x-input Bedrock
pattern. Cost Explorer still had no GPT-6 rows on 2026-09-25.

## GPT-6 debug, 2026-09-25

`gpt6_debug.md` reads the bridge traces and fixes the harness. In short:

- GPT-6 Luna at effort low hardly reasons (2 percent of turns against 30 for
  GPT-5.6 Luna at low), and that, not the harness, is why it lost: 0.396 with no
  wins even on the GPT-5.6 instrument (Mantle us-east-1, reasoning replayed).
- Two Converse defects, fixed: GPT-6's encrypted reasoning was dropped between
  turns, and tool descriptions were cut at 1,024 characters (the end of the
  `send_message` rules).
- At 40k with the header off: GPT-6 Luna at effort medium won 8 of 8 (0.36 USD
  per episode), at high 3 of 3, and on the fixed Converse path at medium 3 of 3;
  GPT-6 Sol at low won 5 of 5 (5.98 USD). GPT-5.6 Luna on the matched arm: 0.834,
  4 of 10, 0.55 USD.
- No stalls on 2026-09-25 (median call about 0.9 s on both routes).

The recommendation below is superseded where it concerns GPT-6: see
`gpt6_debug.md` section 5 (run GPT-6 on Mantle us-east-1, never at effort low;
Sol can replace Terra after one discriminating P3 card; GPT-6 Luna at medium is
a strong model, not a weak one, on the gate arm).

## Recommendation

Rank by cost per useful data point: an episode on a card where the model is
neither at the ceiling nor at the floor. List price is the wrong measure, and
capability decides usefulness.

1. **Weak slot: keep GPT-5.6 Luna for P2.** GPT-6 Luna at effort low is not a
   substitute. It sits near the floor even at full vision (0.40), so it would give
   floor results on every P2 card; its low price buys no useful data.
2. **GPT-6 Luna at effort high is a possible cheaper weak model, not a strong
   one.** It performs like GPT-5.6 Luna for about 60 percent of the cost, but it
   has no track record, is slow (81 minutes per episode), and its service was
   unreliable on the day. It is not worth switching P2 for a saving of about
   0.4 USD per episode. Reconsider it for a later phase once Cost Explorer confirms
   its rates and the service is stable.
3. **Strong slot: keep Terra.** Nothing cheaper reaches Terra's fogged 1.000.
   GPT-6 Sol costs 0.85 to 0.99 of Terra and is untested on the gate arm; Opus 5.5
   costs more than Terra. The earlier recommendation stands: Sol only if the owner
   wants the newer model for its own sake, and cross-vendor deferred to P3 unless
   funded separately.
4. **Adopt the 40,000-token budget for P2, owner's decision.** The bridge shows no
   survival difference (paired [-0.08, +0.09]) and a 43 percent saving per
   episode. Across P2's plan that is about 49 USD on Terra's B2 and about 48 USD
   on Luna's B1 and B3. The P2 gate arm carries no P1 comparison that depends on
   the budget (its P1 link is the hint-on bridge arm, which would run at the same
   budget as the rest of P2). The risk is a small effect the 10-seed bridge
   cannot see, which is the same risk as any instrument choice at this sample
   size. If adopted, it should be recorded as a P2 spec amendment, with this
   bridge as its evidence.

## Harness fixes found by this check

- Converse usage: the provider read the cache counts under the wrong field names
  (`...TokenCount`), so they came back zero. With GPT-6's automatic caching,
  every cache read would have been billed as uncached input, 10 times too high.
  The provider now reads both spellings and adds them to the billed prompt.
- `llm_agent`: when a response had parallel tool calls (Opus 5.5 does this), the
  `extra_tool_call` rows repeated the response's prompt and completion tokens.
  The runner summed them as uncached input. In this check three such rows
  added 0.40 USD to a 2.01 USD episode. The rows now carry zero tokens. P1's
  ledgers may include a little of this if GPT-5.6 ever issued parallel calls;
  the P1 traces are not in the repository, so this was not checked.
- Converse retries (found by the bridges): `llm_agent` retries a failed request
  only for the Mantle-like providers, and the Converse provider retried only
  throttling, so a single read timeout or 5xx ended a GPT-6 episode. The provider
  now retries timeouts, connection faults and the transient 5xx classes up to
  `request_retries` times and records the classes it retried.
- Existing `anthropic` rows in the price table (`us.` and `global.anthropic.claude-opus-5`
  at 15 / 75, used by auxiliary calls) disagree with the AWS Pricing API
  (Opus 5: 5.00 / 25.00 global, 5.50 / 27.50 regional). They are left alone
  because they belong to the paper tooling.

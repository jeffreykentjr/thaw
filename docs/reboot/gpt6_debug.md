# Why GPT-6 underperformed in our harness

Recorded 2026-09-25. The owner expected GPT-6 Sol and Luna to beat GPT-5.6 Luna
and Terra and suspected the harness. This record reads the GPT-6 traces against
GPT-5.6 Luna's, checks the request path for defects, fixes what was ours, and
measures the fixed paths with small paid probes. Records:
`rebuttal/runs/reboot_gpt6_debug_v1` (README, launcher, `analyze.py`,
`analysis.json`). Spend: 36.11 USD settled on the new ledger
`rebuttal/runs/reboot_gpt6_debug_spend.jsonl` under a 40 USD cap, plus under
0.1 USD of unmetered API probes.

## Short answer

**Mostly not the harness: the effort level.** At effort low GPT-6 Luna almost
never reasons (2 percent of turns, against 30 percent for GPT-5.6 Luna at the
same nominal effort), and without reasoning it plays badly: half-empty trips,
trips started on low energy, zones left without gathering. That happens on every
route we have, including the exact GPT-5.6 instrument (Mantle, reasoning
replayed): 0.396 survival, no wins. At effort medium GPT-6 Luna won 8 of 8 on the
P1 gate arm at 0.36 USD per episode, against GPT-5.6 Luna's 4 of 10 wins (0.834)
at 0.55 USD on the matched arm. GPT-6 Sol at effort low won 5 of 5 at 5.98 USD.

The harness did have two defects on the Converse path, both fixed: it dropped
GPT-6's encrypted reasoning between turns (GPT-5.6 on Mantle keeps its
reasoning), and it cut tool descriptions at 1,024 characters, which cut the end
of the `send_message` rules. GPT-6 is also reachable on Mantle in us-east-1, the
same Responses instrument GPT-5.6 uses; the runner now has `luna6m` and `solm`
for it. The fixes did not rescue effort low; effort did the work, on either
route.

Recommendation (section 5): Sol can replace Terra as the strong model for P3
onward (Mantle us-east-1, effort low) after one discriminating card. GPT-6 Luna
at effort medium is not a weak model on this arm (it sits at Terra's ceiling),
so it replaces GPT-5.6 Luna only if P3 wants a cheap strong model rather than a
weak one.

## 1. What GPT-6 Luna did wrong

Source: the roster-bridge traces (`reboot_roster_bridges_v1`, 231 MB, kept on the
machine that ran them), P1 gate arm (`fog_r60_1x`, per-agent, two scientists,
messaging on, `assigned16`, 120k budget, condition header on). Counts are over
the settled episodes of each arm; a model turn is one tool call by one
scientist. Seed 1, scientist 0 was read turn by turn against GPT-5.6 Luna on the
same seed; the counts below come from `analyze.py` over every settled episode.

**No tool-format failures.** Invalid or rejected calls were 2 in 1,912 GPT-6 Luna
turns (a deposit and a gather refused on a precondition) against 4 in 6,282 for
GPT-5.6 Luna. No garbled tool names, no text-only turns that mattered (2
`no_tool_call` rows against 4), no repeated identical commands (2 against 0), no
truncated turns at effort low. GPT-6 read the observations and the units
correctly; what it chose to do with them was the problem.

**It did not reason.** At effort low, GPT-6 Luna produced more than 30 output
tokens on 2 percent of turns; a bare tool call is 13 to 22 tokens. GPT-5.6 Luna
at the same effort reasons on 30 percent of turns (about 9 reasoning tokens per
turn on average, up to a few hundred on a planning turn). The share is flat
across the episode for both models (GPT-6 Luna 3 percent in its first 25 turns
per scientist), so this is not drift after a compaction. At effort high GPT-6
Luna reasoned on 13 percent of turns and played like GPT-5.6 Luna.

The play that follows, per arm (`analyze.py`, behavior table):

| behavior | GPT-5.6 Luna, 120k (10 episodes) | GPT-6 Luna low (10) | GPT-6 Luna high (5) |
|---|---:|---:|---:|
| turns with reasoning (over 30 output tokens) | 0.30 | 0.02 | 0.13 |
| slots filled when heading home (of 4) | 2.71 | 1.42 | 2.92 |
| trips home with a partial load | 0.56 | 0.93 | 0.52 |
| left a resource zone without gathering, per trip home | 0.10 | 0.32 | 0.18 |
| left the base with raw (unprocessed) items | 0.01 | 0.15 | 0.22 |
| left the base with energy below 40 | 0.03 | 0.25 | 0.04 |
| turns at zero energy | 0.001 | 0.03 | 0.01 |
| advance_ticks share of turns | 0.03 | 0.12 | 0.03 |
| observe share of turns | 0.005 | 0.05 | 0.03 |
| deposits per 1000 ticks (team) | 5.6 | 2.6 | 5.5 |

Read turn by turn (seed 1, scientist 0): GPT-5.6 Luna fills all four slots at a
node, carries them home, processes and deposits each of the four, and leaves
again once its energy has recharged to above 90. GPT-6 Luna gathers three units,
processes two, leaves with the third still raw, travels to zone 2 and turns back
on arrival without gathering, then settles into one gather per round trip. It
starts trips at 34 and 15 energy, reaches zero energy on the road at tick
3,126, and spends the rest of the trip at zero. The same pattern holds under
full vision (1.62 slots per trip, 0.395 survival), so it is not a fog effect.

**Stalls.** 30 of 50 GPT-6 attempts in the bridges ended as `provider_failure`
(180-second read timeouts, one InternalServerException): 10 of 20 fogged low, 9
of 13 full-vision low, 11 of 17 high. Median latency per call was 11.5 s at
effort low and 3.5 s at high, with a p99 near 100 s, against 1.0 s for GPT-5.6
Luna. The clock is paused and every command lands 16 ticks after its
observation, so latency does not change play; the stalls only killed episodes,
which were excluded and rerun. On 2026-09-25 GPT-6 answered in 0.5 to 1 s on
both routes and no probe episode stalled (no provider failures in 27 episodes, median
call about 0.9 s, Converse retries in one trace; the batch's four
infrastructure failures were the Mantle model guard, before any call).

**Compaction.** 3 of 34 GPT-6 compaction summaries hit the 800-token cap and were
used truncated (0 of 228 for GPT-5.6 Luna). Minor: at effort low the 120k arm
compacted twice in ten episodes.

## 2. The request path

| check | finding | ours? |
|---|---|---|
| reasoning between turns | Converse returns GPT-6's reasoning as an encrypted `reasoningContent.redactedContent` block. The provider dropped every reasoning block before resending the history, so GPT-6 never saw its own reasoning again; GPT-5.6 on Mantle has its reasoning items replayed by id. Converse accepts the block back (probe: Sol's second-turn input 185 tokens with it, 138 without). | yes, fixed |
| tool descriptions | The Converse converter cut every description at 1,024 characters. The per-agent `send_message` description is 1,280, so GPT-6 lost its last sentences (a send takes the turn and does not interrupt the action; delivery on tick t+1). GPT-6 accepts a 5,000-character description. | yes, fixed |
| Mantle refused GPT-6 | `llm_agent` accepted only `openai.gpt-5.6-*` on the Mantle path. | yes, fixed |
| a Responses route | Mantle serves GPT-6 in us-east-1 under the bare ids `openai.gpt-6-luna` and `openai.gpt-6-sol` (404 in us-east-2 and us-west-2). There it runs the exact GPT-5.6 instrument: stateless window, explicit cache breakpoints (reads and writes reported), reasoning items replayed by id, reasoning tokens reported, `parallel_tool_calls` false. The bedrock-runtime OpenAI-compatible endpoint (`/openai/v1/responses`) also answers for the `global.` and `us.` profiles in us-east-2; it is not used. | added as `luna6m`, `solm` |
| effort mapping | `reasoning.effort` in `additionalModelRequestFields` reaches the model (low and high differ as expected). GPT-6 and GPT-5.6 take the same scale: none, low, medium, high, xhigh, max. `minimal` and a top-level `reasoning_effort` are refused. The Converse path sends "none" as "low" and cannot send xhigh or max; the runner never asks for those. | no defect |
| max output tokens | 1,024 per turn. At low no GPT-6 turn came near it; at high 4 turns in 4,954 were retried at a doubled cap. | no |
| tool choice | `auto` on both routes. Converse has no parallel-call switch; GPT-6 issued no parallel calls. | no |
| message and tool-result format | Tool results go back as `toolResult` blocks paired by id, followed by the turn's user text, as on Mantle (`function_call_output` then the user item). The system prompt goes in `system` (Mantle: a developer item). | no |
| caching | Converse: automatic, 0.92 to 0.98 hit, and the counts now read correctly (`model_roster.md`). Mantle us-east-1: explicit breakpoints work for GPT-6 as for GPT-5.6. | no |
| compaction at 40k | Same budget, snapshot and summary path as Mantle; the summary drops the replayed reasoning blocks (a text-only call). | no |
| retries | Converse retries timeouts and transient 5xx inside the provider and commits a turn only on success, so a retry neither duplicates nor loses a turn. A timed-out request may still be billed by AWS without appearing in our ledger. | no |
| condition header | The bridges ran with the header on, which put `luna6_...` in the prompt. P3 on runs pass `off`; the probes do. | not a defect |

The fixes (commits on `wip/gpt6-debug`):

- `97e6ebf8` Converse: a model whose profile allows it (GPT-6 only) keeps its
  encrypted reasoning blocks in the history whenever `--mantle-reasoning-replay`
  is not `none` (the runner's default is `by_id`), and receives whole tool
  descriptions. The trace records `reasoning_replay: redacted`. Every other
  Converse model (Nemotron, Opus 5.5, Opus 5) keeps its old
  request byte for byte, and so do Mantle and the default paths.
- `846890bc` Runner: controllers `luna6m` and `solm` run GPT-6 on Mantle in
  us-east-1 with every other flag unchanged; the bare ids are priced at the
  predicted regional rate.
- `af6da615` `llm_agent`: the Mantle path accepts `openai.gpt-6-*`.

Tests: `test_llm_providers.py` (replay order and bytes, replay off, no replay for
other models, plain reasoning text not replayed, the summary drops the blocks,
whole descriptions only for GPT-6), `test_llm_agent_integrity.py` (flag and
label, the Mantle model guard), `test_run_level_matrix.py` (the new controllers'
cells, commands, region and manifest block) and `test_llm_pricing.py`. The fake
Converse client gained an `allow_redacted_reasoning` switch that mirrors GPT-6.
The prompt pins (`test_prompt_identity_p3.py`) pass unchanged.

## 3. Before and after

All on the P1 gate arm at a 40,000-token budget with the condition header off,
except where marked. The matched GPT-5.6 reference is `hdr_off_r60` of P2 phase
B (`luna_FOGR60_assigned16_peragentmsgnocond`: same config, budget, header,
hint and messaging). Survival fraction over 18,000 ticks, 95 percent percentile
bootstrap over seeds (10,000 resamples, RNG seed 0), wins with Clopper-Pearson
intervals, as in `p2_phaseB.md`. Records: `analysis.json`.

| arm | route | n | mean survival [95% CI] | wins [CP 95%] | USD per episode | turns per 1000 ticks | wall per episode |
|---|---|---|---|---|---|---|---|
| GPT-5.6 Luna (reference) | Mantle us-east-2 | 10 | 0.834 [0.752, 0.919] | 4 [0.12, 0.74] | 0.55 | 41.2 | 15 min |
| GPT-5.6 Terra, 120k, header on (P1 B2) | Mantle us-east-2 | 9 | 1.000 | 9 [0.66, 1.00] | 13.30 | 43.8 | 26 min |
| before: GPT-6 Luna low, 120k, header on | Converse, reasoning dropped | 10 | 0.354 [0.309, 0.412] | 0 [0.00, 0.31] | 0.11 | 30.2 | 43 min |
| before: GPT-6 Luna high, 120k, header on | Converse, reasoning dropped | 5 | 0.881 [0.760, 1.000] | 3 [0.15, 0.95] | 0.58 | 40.2 | 68 min |
| after: GPT-6 Luna low | Converse, fixed | 3 | 0.602 [0.469, 0.692] | 0 [0.00, 0.71] | 0.19 | 35.0 | 10 min |
| after: GPT-6 Luna low | Mantle us-east-1 | 3 | 0.396 [0.286, 0.575] | 0 [0.00, 0.71] | 0.10 | 32.2 | 5 min |
| after: GPT-6 Luna medium | Mantle us-east-1 | 8 | 1.000 | 8 [0.63, 1.00] | 0.36 | 42.1 | 20 min |
| after: GPT-6 Luna medium | Converse, fixed | 3 | 1.000 | 3 [0.29, 1.00] | 0.44 | 42.5 | 20 min |
| after: GPT-6 Luna high | Mantle us-east-1 | 3 | 1.000 | 3 [0.29, 1.00] | 0.38 | 42.3 | 22 min |
| after: GPT-6 Sol low | Mantle us-east-1 | 5 | 1.000 | 5 [0.48, 1.00] | 5.98 | 38.2 | 18 min |

Comparisons (unpaired bootstrap of the mean difference; these configs have no
seed-dependent world randomness, as in `p2_design.md` section 7):

- GPT-6 Luna medium (Mantle) minus GPT-5.6 Luna: +0.166 [+0.081, +0.249]. Every
  arm at 1.000 (Luna medium on Converse, Luna high, Sol) gives the same
  interval: with n this small it is set by the reference's spread.
- GPT-6 Luna medium minus low, both on Mantle: +0.604 [+0.425, +0.714].
- GPT-6 Luna low on Mantle minus low on Converse before: +0.042 [-0.089,
  +0.211]. The route alone does not rescue effort low.
- GPT-6 Luna low on the fixed Converse path minus before: +0.248 [+0.119,
  +0.353], n = 3 against 10. This mixes the two fixes with the budget (40k
  against 120k) and the header (off against on), and the arm is still far below
  GPT-5.6 Luna (-0.232 [-0.373, -0.106]) with no win.
- GPT-6 Luna medium, Converse minus Mantle: 0.000 (both 1.000).

Behavior after the fixes (`analyze.py`, the definitions of section 1):

| behavior | GPT-5.6 Luna 40k | GPT-6 Luna low, Mantle | GPT-6 Luna low, Converse fixed | GPT-6 Luna medium, Mantle | GPT-6 Luna high, Mantle | GPT-6 Sol low, Mantle |
|---|---:|---:|---:|---:|---:|---:|
| turns with reasoning | 0.30 | 0.02 | 0.02 | 0.39 | 0.56 | 0.07 |
| reasoning tokens per turn (reported on Mantle only) | 9.0 | 0.1 | n/a | 35.1 | 66.6 | 2.2 |
| slots filled when heading home | 2.83 | 1.29 | 2.10 | 3.34 | 3.44 | 3.86 |
| trips home with a partial load | 0.50 | 0.98 | 0.81 | 0.31 | 0.21 | 0.05 |
| left the base with energy below 40 | 0.05 | 0.11 | 0.13 | 0.02 | 0.01 | 0.01 |
| turns at zero energy | 0.00 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 |

GPT-6 Luna at low reasons on the same 2 percent of turns on both routes, and its
play stays poor. At medium it reasons on 39 percent of turns, about as often as
GPT-5.6 Luna does at low, and it fills its trips better than GPT-5.6 Luna. Sol
reasons rarely at low (7 percent) and still plays the cleanest game of all:
almost every trip home is full.

Limits: 3 to 8 seeds per new arm and one arm (the P1 gate arm). The arm is at
the ceiling for every GPT-6 setting above low, so it cannot rank GPT-6 Luna
medium, GPT-6 Luna high, Sol and Terra against each other.

## 4. Cost per episode

Measured per episode on the arm above (two scientists, 18,000 ticks, 40k):

| arm | turns per episode | prompt per turn | cache hit | cache write per turn | output per turn | USD per turn | USD per episode |
|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-5.6 Luna | 629 | 24,636 | 0.955 | 1,097 | 44.3 | 0.00088 | 0.55 |
| GPT-6 Luna medium, Mantle | 764 | 25,143 | 0.952 | 1,198 | 73.6 | 0.00047 | 0.36 |
| GPT-6 Luna high, Mantle | 772 | 25,030 | 0.952 | 1,208 | 109.5 | 0.00049 | 0.38 |
| GPT-6 Luna medium, Converse | 772 | 24,965 | 0.900 | 2,497 | 78.1 | 0.00058 | 0.44 |
| GPT-6 Sol low, Mantle | 694 | 24,805 | 0.956 | 1,098 | 34.3 | 0.00862 | 5.98 |

- The GPT-6 rates are still unverified: the Mantle rows use the predicted
  regional rate (OpenAI list times 1.1), the Converse rows the provisional
  global rate. Cost Explorer could not be read on 2026-09-25: the admin SSO
  session (`AdminAccess-ACCOUNT_ID`) had expired and needs an interactive
  `aws sso login`, and the Bedrock profile has no `ce:GetCostAndUsage`. Recheck
  with the query in `rebuttal/runs/reboot_roster_check_v1/README.md` before a
  campaign relies on these rates.
- Output is a small share even at effort high; the cost is the cached context,
  as for GPT-5.6. GPT-6 Luna takes about 20 percent more turns per episode than
  GPT-5.6 Luna (it survives to the horizon) at about half the cost per turn.
- Converse costs more than Mantle for the same model and effort, even at the
  cheaper global rate: its automatic cache writes about twice as many tokens per
  turn (2,497 against 1,198) and hits less often (0.900 against 0.952).
- Sol at 5.98 USD is 45 percent of Terra's measured 13.30 at 120k and about 69
  percent of Terra's projected 8.64 at 40k (`model_roster.md`; Terra has not been
  measured at 40k).
- Wall time was 18 to 22 minutes per episode on either route on 2026-09-25,
  against 43 to 81 minutes in the bridges, when the service was slow and
  stalling.

## 5. Recommendation for the roster

The roster decision stays the owner's (`MANIFESTO.md` section 10). What the
evidence supports:

1. **Run GPT-6 on Mantle in us-east-1** (`luna6m`, `solm`), not on Converse. It
   is the instrument GPT-5.6 runs on (reasoning replayed by id, explicit cache,
   reasoning tokens reported), it cost less per episode here, and it had no
   stalls. The fixed Converse path is a working fallback. Budget GPT-6 on
   Mantle at the regional rate until Cost Explorer shows otherwise.
2. **Never run GPT-6 at effort low.** Nominal effort does not carry across the
   two generations: GPT-6 at low does not reason in this game. Medium is the
   GPT-6 Luna setting that reasons about as often as GPT-5.6 Luna at low.
3. **Strong slot: GPT-6 Sol can replace Terra for P3 onward.** It won 5 of 5 on
   the gate arm, as Terra won 9 of 9, at about 70 percent of Terra's projected
   40k cost. The gate arm cannot rank them (both at the ceiling), so confirm on
   one P3 card where Terra is below 1.000 before switching, about 3 seeds each
   (about 18 USD for Sol).
4. **GPT-6 Luna at medium is a strong model at a weak model's price.** It
   matched Terra on the gate arm at 0.36 USD per episode, 3 percent of Terra's
   measured 120k cost. That makes it a poor weak slot: the weak model's job is
   to sit below the ceiling, where cards can move it, and GPT-5.6 Luna (0.83 to
   0.88 here) does that. So keep GPT-5.6 Luna as the weak model unless a P3 card
   shows GPT-6 Luna medium below the ceiling, and consider GPT-6 Luna medium as a
   cheap stand-in for the strong slot where it and Sol both sit at the ceiling.
   Adding GPT-6 Luna medium to the P3 check of item 3 (about 1 USD) answers
   both.
5. **GPT-6 Luna at low is not a useful weak model either:** it loses every
   episode near the floor (0.35 to 0.60), so it would give floor results on
   every card.
6. This record does not change `STATUS.md` or the phase specs; the coordinator
   carries the recommendation there.

# LLM-player cost reference

Recorded Bedrock usage suggests a GPT-6 Luna medium scientist usually cost
about $0.20 per completed research game, with a $0.35 90th percentile in the
recent four-scientist cohort. A corrected one-LLM mixed-play pilot cost about
$0.10. These are token-based modeled costs, not reconciled AWS invoices, and
they are not yet measurements of the proposed continuous public game.

This reference was compiled October 1, 2026. It keeps directly attributed
scientists, averages derived from team totals, and current-price projections
separate. [Infrastructure costs](hosting_costs.md) are additional.

## Directly attributed Bedrock players

The strongest local source is the four-scientist run set under
[arxiv_supp_v1](../../../rebuttal/runs/arxiv_supp_v1/README.md), specifically the
`e5_*/summary.jsonl` files and adjacent manifests. For example, the
[level-pressure summary](../../../rebuttal/runs/arxiv_supp_v1/e5_lev4_b/summary.jsonl)
has per-scientist token and cost counters and episode reconciliation.

Selection retains terminal, non-infrastructure-excluded LLM games, one per
condition and seed, from the two seed blocks for each of seven settings. It
excludes fake smoke, separate fork/replay experiments, and failed attempts from
the completed-game distribution. The corruption pair has three LLM scientists
and one scripted victim; the other settings have four LLM scientists. The
result is 70 games and 260 individually attributed LLM scientist-game records.
These scientists played within multi-LLM teams. Replacing their teammates with
humans or scripts can change their decision frequency and cost; the separate
one-LLM pilot is the direct mixed-team reference.

All used GPT-6 Luna medium through Bedrock Mantle in us-east-1, explicit prompt
caching, a 40,000-token compaction budget, and a paused research clock with
assigned command latency. Most settings assigned 16 ticks; the corruption pair
assigned 24. The summary cap was 4,000 tokens. These are cumulative input totals
over a game, not million-token simultaneous contexts.

| Setting | Games / LLM players | Horizon reached / early loss | Median USD/player | p90 | Range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fog and level pressure, messaging | 10 / 40 | 7 / 3 | $0.2009 | $0.3261 | $0.1566 to $0.4087 |
| Fog and level pressure, silent | 10 / 40 | 7 / 3 | $0.1657 | $0.3166 | $0.1143 to $0.3658 |
| Fog with messaging | 10 / 40 | 10 / 0 | $0.1895 | $0.2310 | $0.1506 to $0.3059 |
| Level pressure | 10 / 40 | 10 / 0 | $0.2106 | $0.3565 | $0.1765 to $0.4058 |
| Four-scientist scale baseline | 10 / 40 | 10 / 0 | $0.2178 | $0.3911 | $0.1810 to $0.4498 |
| Quiet corruption | 10 / 30 | 0 / 10 | $0.1916 | $0.3751 | $0.1417 to $0.4817 |
| Matched corruption-free control | 10 / 30 | 10 / 0 | $0.2212 | $0.2428 | $0.2025 to $0.2671 |

The descriptive pool has median $0.2020, p90 $0.3477, mean $0.2208, and range
$0.1143 to $0.4817 per scientist. The 54 full-horizon games contribute 206 LLM
records with median $0.2072 and p90 $0.3477. The 16 early-loss games contribute
54 records with median $0.1709. A cheap early loss is not evidence of a cheaper
successful teammate. Settings differ, and players within a game are correlated;
this pooled distribution is not a matched capability comparison.

In the full-horizon subset, median cumulative input is 9.77 million tokens,
including 8.99 million cache-read and 0.639 million cache-write tokens; median
output is 32,310 tokens. Independently calculated token medians do not constitute
one actual player workload. Reprice each player first, then aggregate costs.

## Failed attempts and billing limits

The same source scope contains 326 gameplay attempts: 70 terminal games and
256 failed attempts. The [spend ledger](../../../rebuttal/runs/arxiv_supp_v1/e5_spend.jsonl)
has matching settled gameplay attempts. Completed attempts total $57.399775
of modeled usage; failed attempts total $6.393298. There are 208 provider
failures and 48 infrastructure failures. Only 38 failure rows report positive
usage; 218 report zero. Reservations are not charges and are excluded.

Recorded failure usage is 10.02% of the $63.793073 combined spend, or an 11.14%
addition to completed-game spend. This is a reference for operating overhead,
not a prediction of the public service's reliability. Calls that time out may
still be billed without returning usage counters, so zero recorded tokens do
not establish a zero AWS charge.

The existing [pricing implementation](../../../tools/baselines/llm_pricing.py)
calculates cost from token categories. Historical regional Luna rates were
$0.11 input, $0.011 cache read, $0.1375 cache write, and $0.55 output per million
tokens. Do not use `cost_usd_legacy_flat`, which ignores current cache treatment.
An `actual_usd` ledger field is a settled runner estimate, not an invoice join.

The [model roster](../../reboot/model_roster.md) links saved Cost Explorer extracts
that corroborate older regional rates. Those are shared-account/day usage
extracts, not episode-level attribution. Raw call traces live in the
[private run archive](../../reboot/run_archive.md). This audit verified committed
seat/episode reconciliation; expired AWS SSO prevented a fresh archive and
billing pass. After access is restored, fetch only the relevant batches and
usage dimensions to investigate unreported failed-call spend. No new paid
model run is needed to improve this historical reference.

## Earlier comparison records

| Record | Attribution | Finding and limit |
| --- | --- | --- |
| [Corrected mixed-play pilot](../../reboot/qa_2026_09_26.md) and [ledger](../../../rebuttal/runs/reboot_p5_spend.jsonl) | One LLM scientist beside a view-only bot using the human seat route | $0.099734, terminal loss at tick 11,409; functional pilot, no actual human playtest |
| Same pilot's other attempts | Separate attempts | $0.010385 was a 30-step smoke; $0.121095 had a bot station-ID bug and is invalid as competent co-play evidence |
| [Deliberately mistaken scripted-partner runs](../../../rebuttal/runs/reboot_p3_phaseB_v1/README.md), `b3_seatmis/summary.jsonl` | One LLM scientist | Six early-loss games; median $0.2493, range $0.1145 to $0.2622; intentionally misconfigured partners |
| [Quiet-corruption paired runs](../../../rebuttal/runs/reboot_p4_phaseB_v1/README.md) | Two-LLM episode totals divided by two | Luna member, 10 games: average-seat median $0.1755; full-horizon control, 10 games: $0.2232 |
| Same quiet-corruption paired runs | Two-LLM episode totals divided by two | Sol member, eight games: average-seat median $3.9061; full-horizon control, four games: $4.0225 |
| [Repaired model-instrument runs](../../reboot/gpt6_debug.md) | Team totals, two scientists | Luna medium: $0.36 mean/team game, eight horizon wins; Sol low: $5.98 mean/team game, five horizon wins |
| [Older model roster](../../reboot/model_roster.md) | Team totals and explicitly labeled projections | Useful GPT-5.6, GPT-6, and Opus context; older Converse failures and instrument fixes prevent a clean pooled comparison |

The quiet-corruption figures are averages of model seats within each game,
not observed individual-seat medians. Centralized team controllers and
forked experiment branches are also not independent single-player games.
Leave the historical research records and their original prices unchanged.

## Current small-to-frontier price comparison

USD per million tokens, standard interactive short-context pricing, checked
October 1, 2026. No batch, flex, free-credit, or negotiated discount is assumed.

| Model / basis | Input | Cache read | Cache write | Output |
| --- | ---: | ---: | ---: | ---: |
| GPT-6 Luna, OpenAI standard | $0.10 | $0.01 | $0.125 | $0.50 |
| GPT-6.1 Sol, OpenAI standard | $2.00 | $0.10 | $2.50 | $10.00 |
| GPT-6 Astra, OpenAI standard / Bedrock global | $10.00 | $1.00 | $12.50 | $50.00 |
| Nemotron 3 Nano, Bedrock US regions | $0.06 | No assumed discount | No assumed discount | $0.24 |
| Nemotron 3 Super, Bedrock US regions | $0.15 | No assumed discount | No assumed discount | $0.65 |

Sources: [OpenAI pricing](https://developers.openai.com/api/docs/pricing),
[Bedrock NVIDIA pricing](https://aws.amazon.com/bedrock/pricing/), and
[Bedrock Astra model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-astra.html).
Bedrock Astra in-region/geo prices are 10% above the global row; that uplift is
already included in its regional rates. Verify model, region, endpoint, cache
support, and context tier before making a deployment estimate. The GPT-6.1 Sol
row is an OpenAI reference, not a claim of a tested Bedrock route. Its cache-read
rate differs from historical GPT-6 Sol's $0.20 global rate.

For prompt P, cached read C, cache write W, and output O, the formula is
`((P-C-W)*input + C*read + W*write + O*output) / 1,000,000`.
P includes the two cache subclasses; require C + W <= P. No-cache pricing is
`(P*input + O*output) / 1,000,000`. For providers whose input counter excludes
cache classes, normalize before applying this formula, as the research runner
does. Output must include billed reasoning and compaction output.

Reprice each of the 260 observed player rows with these rates:

| Model | Observed-cache median / p90 | No-cache median / p90 | Observed-cache range |
| --- | ---: | ---: | ---: |
| GPT-6 Luna | $0.184 / $0.316 | $0.964 / $1.081 | $0.104 to $0.438 |
| GPT-6.1 Sol | $2.758 / $5.592 | $19.275 / $21.616 | $1.519 to $8.134 |
| GPT-6 Astra | $18.365 / $31.612 | $96.373 / $108.082 | $10.390 to $43.794 |
| Nemotron 3 Nano | $0.576 / $0.646 | Same | $0.359 to $0.762 |
| Nemotron 3 Super | $1.442 / $1.618 | Same | $0.898 to $1.908 |

Nemotron charges all input in this comparison; no cache discount is assumed.
These are identical-token-workload scenarios, not results of playing those
models. Tokenization, reasoning, compaction, decision frequency, latency,
survival, and cache behavior can all change. Small-model list prices alone do
not establish either competence or a lower total bill.

## Monthly reference arithmetic

Monthly inference = games x fraction with LLMs x LLM scientists in those games
x mean cost per scientist-game. For one LLM scientist in 10% of games, the
rebased observed-workload means are $0.2007 for Luna, $3.1609 for GPT-6.1 Sol,
and $20.0699 for Astra:

| Games/month | LLM-player games | Luna reference | GPT-6.1 Sol reference | Astra reference |
| --- | ---: | ---: | ---: | ---: |
| 1,000 | 100 | $20 | $316 | $2,007 |
| 10,000 | 1,000 | $201 | $3,161 | $20,070 |
| 100,000 | 10,000 | $2,007 | $31,609 | $200,699 |

This excludes retries and applicable regional uplift. Applying the measured
11.14% failed-attempt overhead multiplies completed-game spend by 1.1114, but
does not cover unknown failed-call billing. If every room has one LLM, multiply
the table by ten; two LLM scientists doubles it. Do not use a median as the
expected fleet bill. Keep hard site-wide and room caps independent of this
reference, with reserved spend for in-flight requests and scripted fallback.

The public game's continuous clock still needs its own cost and latency sample.
The historical paused instrument charges simulated ticks rather than advancing
while a provider thinks. Converting its 18,000 ticks directly into a 20-minute
hosted game would invent a cost-per-minute measurement. First measure one LLM
scientist with the proposed orders, event-driven decisions, context budget,
fixed pace, and realistic human or scripted teammates. Record completed,
aborted, and failed attempts and server compute for the actual duration.

## Reproduce the recent reference

Run this from the repository root with the project virtual environment. It
reads committed summaries and manifests, prints results, and makes no API calls
or file changes. The manifest identifies the scripted victim. In these terminal
records its unique zero-token entry identifies the corresponding scientist;
the assertions reject an ambiguous role assignment. This is a bounded check
for this cohort, not a general classifier for future zero-usage LLM seats.

```sh
.venv/bin/python - <<'PY'
import json
import math
import statistics
from pathlib import Path

root = Path("rebuttal/runs/arxiv_supp_v1")
games, players, failures = [], [], []
seen, attempts = set(), set()
for path in sorted(root.glob("e5_*/summary.jsonl")):
    manifest = json.loads((path.parent / "manifest.json").read_text())
    scripted = manifest["cadence_grid"].get("llm_scripted_seats", [])
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row["stratum"] != "llm":
            continue
        key = (row["batch_id"], row["condition_id"], row["seed"], row["attempt"])
        assert key not in attempts
        attempts.add(key)
        if row["termination_class"] != "terminal":
            failures.append(row)
            continue
        if row["infra_excluded"]:
            continue
        game = (row["condition_id"], row["seed"])
        assert game not in seen
        seen.add(game)
        check = row["seat_usage_reconciliation"]
        assert check["token_totals_match"] and check["cost_reconciles"]
        seats = row["seat_usage"]
        excluded = set()
        if scripted:
            assert scripted == ["victim:heuristic"]
            excluded = {k for k, s in seats.items()
                        if s["tokens_prompt"] == s["tokens_completion"] == 0}
            assert len(excluded) == 1
        games.append(row)
        players.extend((row, s) for k, s in seats.items() if k not in excluded)

assert len(games) == 70 and len(players) == 260 and len(failures) == 256
fields = ("tokens_prompt", "tokens_cached", "tokens_cache_write", "tokens_completion")
for row, seat in players:
    p, c, w, o = (seat[k] for k in fields)
    assert c + w <= p

def describe(values):
    values = sorted(values)
    return {"n": len(values), "median": statistics.median(values),
            "p90": values[math.ceil(.9 * len(values)) - 1],
            "mean": statistics.mean(values), "min": values[0], "max": values[-1]}

print("recorded", describe([s["cost_usd"] for _, s in players]))
for condition in sorted({r["condition_id"] for r in games}):
    print(condition, describe([s["cost_usd"] for r, s in players
                               if r["condition_id"] == condition]))
for full in (True, False):
    print("full_horizon", full, describe([s["cost_usd"] for r, s in players
          if (r["survival_ticks"] == r["max_ticks"]) == full]))

rates = {"Luna": (.10, .01, .125, .50),
         "GPT-6.1 Sol": (2, .10, 2.5, 10),
         "Astra": (10, 1, 12.5, 50),
         "Nano": (.06, .06, .06, .24),
         "Super": (.15, .15, .15, .65)}
for model, (inp, read, write, out) in rates.items():
    cached, uncached = [], []
    for _, seat in players:
        p, c, w, o = (seat[k] for k in fields)
        cached.append(((p-c-w)*inp + c*read + w*write + o*out) / 1e6)
        uncached.append((p*inp + o*out) / 1e6)
    print(model, "observed_cache", describe(cached), "no_cache", describe(uncached))

complete_spend = sum(r["cost_usd"] for r in games)
failed_spend = sum(r["cost_usd"] for r in failures)
print("completed_usd", complete_spend, "failed_usd", failed_spend,
      "failed_share", failed_spend / (complete_spend + failed_spend))
PY
```

p90 uses nearest rank, `sorted[ceil(0.9*n)-1]`; median uses the arithmetic mean
of the middle two values for an even count. The run manifests preserve the
original build, configuration, seed sets, model instrument, and pricing basis.
This document links that provenance rather than duplicating another registry.

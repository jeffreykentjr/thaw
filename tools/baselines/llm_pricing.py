"""Single source of truth for LLM token prices used by the cost ledger.

Price table basis: Amazon Bedrock on-demand list prices for the OpenAI
GPT-5.6 models after the 2026-07-30 price change (Luna -80 percent, Terra
-20 percent; AWS "What's New" 2026-07). Per-Mtok figures were taken from two
independent secondary sources that agree with each other and with the
published percentage cuts; cache read is 0.1x the input price and cache
write is 1.25x the input price per the AWS explicit-prompt-caching
announcement. These figures have NOT been reconciled against an AWS invoice
or the live pricing page. Until that reconciliation happens the ledger
figures computed from this table are modeled spend, not billed spend.

The legacy basis (2.5 in / 10.0 out, flat, cache-unaware) is retained so the
committed campaign totals can be reproduced exactly.

The local basis prices every token at zero. It is the basis for Phase A runs
against a locally served model (LM Studio), so rows, ledger, reservations, and
preflight run unchanged and every cost column reads 0.0.

The fake basis also prices every token at zero. It is the basis of every run on
the offline fake provider, whose token counts are synthetic: no model is
called, so a fake episode must never carry a list-price cost.

The table also carries one non-Bedrock model, jev-latest (TypeSafe's typed-
judgment model driven as a controller by JevProvider), at its TypeSafe list
rate. It prices under the same bedrock_list basis purely because that basis is
"each model's published list price"; the rate itself is TypeSafe's, not AWS's.
"""

from __future__ import annotations

from dataclasses import dataclass

PRICING_BASES = ("bedrock_list", "legacy_flat", "local", "fake")
# Bases under which every token costs nothing.
ZERO_COST_BASES = frozenset({"local", "fake"})
DEFAULT_PRICING_BASIS = "bedrock_list"


@dataclass(frozen=True)
class Price:
    """USD per million tokens for one model."""

    input_per_mtok: float
    output_per_mtok: float
    cache_read_per_mtok: float
    cache_write_per_mtok: float

    def as_dict(self) -> dict[str, float]:
        return {
            "input_per_mtok": self.input_per_mtok,
            "output_per_mtok": self.output_per_mtok,
            "cache_read_per_mtok": self.cache_read_per_mtok,
            "cache_write_per_mtok": self.cache_write_per_mtok,
        }


PRICES: dict[str, Price] = {
    # GPT-5.6 Terra and Luna: Cost Explorer usage rows for us-east-2 on
    # 2026-09-23 and 2026-09-24 bill exactly these rates (cache write is the
    # 30-minute TTL usage type). docs/reboot/model_roster.md.
    "openai.gpt-5.6-terra": Price(
        input_per_mtok=2.20,
        output_per_mtok=13.20,
        cache_read_per_mtok=0.22,
        cache_write_per_mtok=2.75,
    ),
    "openai.gpt-5.6-luna": Price(
        input_per_mtok=0.22,
        output_per_mtok=1.32,
        cache_read_per_mtok=0.022,
        cache_write_per_mtok=0.275,
    ),
    # nvidia.nemotron-super-3-120b is the open-weights model served natively
    # through the bedrock-runtime Converse API (ConverseProvider). On-demand
    # Standard-tier rate confirmed 2026-09-04 against the AWS Bedrock model card
    # (docs.aws.amazon.com/bedrock/latest/userguide/model-card-nvidia-nemotron-
    # super-3-120b) and multiple pricing aggregators: 0.15 in / 0.65 out per
    # Mtok. The ConverseProvider sends no cachePoint by default, so the cache
    # rates below are never applied on the default instrument; they equal the
    # on-demand input rate (no assumed discount) and must be reconciled before
    # any run that enables --converse-cache-point. The cache rates follow the
    # table's 0.1x read / 1.25x write convention purely for consistency; they
    # are never applied on the default (no-cachePoint) Converse instrument.
    "nvidia.nemotron-super-3-120b": Price(
        input_per_mtok=0.15,
        output_per_mtok=0.65,
        cache_read_per_mtok=0.015,
        cache_write_per_mtok=0.1875,
    ),
    # Qwen3 235B A22B 2507 on-demand rates, read from the Amazon Bedrock
    # pricing page on 2026-09-17. Converse sends no cachePoint for these
    # calls, so cache rates are not applied; they follow the same conservative
    # convention as Nemotron if a future caller enables caching.
    "qwen.qwen3-235b-a22b-2507-v1:0": Price(
        input_per_mtok=0.2266,
        output_per_mtok=0.9064,
        cache_read_per_mtok=0.02266,
        cache_write_per_mtok=0.28325,
    ),
    # Claude Opus 5, a Bedrock inference-profile id served natively through the
    # bedrock-runtime Converse API (ConverseProvider). Not an evaluated
    # controller. On-demand
    # list rate 15.0 in / 75.0 out per Mtok (Anthropic Claude models on Bedrock);
    # cache rates follow the table's 0.1x read / 1.25x write convention and are
    # applied only if a caller enables a cachePoint, which these calls do not.
    "us.anthropic.claude-opus-5": Price(
        input_per_mtok=15.0,
        output_per_mtok=75.0,
        cache_read_per_mtok=1.5,
        cache_write_per_mtok=18.75,
    ),
    "global.anthropic.claude-opus-5": Price(
        input_per_mtok=15.0,
        output_per_mtok=75.0,
        cache_read_per_mtok=1.5,
        cache_write_per_mtok=18.75,
    ),
    # --- The 2026-09 roster (docs/reboot/model_roster.md) -----------------
    # These models answer only on the bedrock-runtime Converse API and only
    # through an inference profile: the bare ids (openai.gpt-6-sol,
    # anthropic.claude-opus-5-5) are refused for on-demand throughput, and
    # the Mantle Responses gateway does not serve them in us-east-2 (404,
    # checked 2026-09-24). Mantle does serve GPT-6 in us-east-1 under the
    # bare ids (checked 2026-09-25; rows below). A "global." profile bills at the global rate and a "us."
    # profile at the regional rate, which is 1.1x the global rate on every
    # model the AWS Pricing API lists. The runner calls the global profiles.
    #
    # Claude Opus 5.5 and Claude Sonnet 5: AWS Pricing API, service code
    # AmazonBedrockFoundationModels, regionCode us-east-2, read 2026-09-24.
    # Cache write is the 5-minute TTL rate (the 1-hour rate is 8.00 / 8.80
    # for Opus 5.5 and 4.00 / 4.40 for Sonnet 5 and is never requested).
    # Cache read is 0.05x input on Opus 5.5 (0.1x on Sonnet 5, as the older
    # rows assume).
    "global.anthropic.claude-opus-5-5": Price(  # AWS Pricing API, global
        input_per_mtok=4.00,
        output_per_mtok=20.00,
        cache_read_per_mtok=0.20,
        cache_write_per_mtok=5.00,
    ),
    "us.anthropic.claude-opus-5-5": Price(  # AWS Pricing API, regional
        input_per_mtok=4.40,
        output_per_mtok=22.00,
        cache_read_per_mtok=0.22,
        cache_write_per_mtok=5.50,
    ),
    "global.anthropic.claude-sonnet-5": Price(  # AWS Pricing API, global
        input_per_mtok=2.00,
        output_per_mtok=10.00,
        cache_read_per_mtok=0.20,
        cache_write_per_mtok=2.50,
    ),
    "us.anthropic.claude-sonnet-5": Price(  # AWS Pricing API, regional
        input_per_mtok=2.20,
        output_per_mtok=11.00,
        cache_read_per_mtok=0.22,
        cache_write_per_mtok=2.75,
    ),
    # GPT-6 Sol, Luna and Astra. Input, cached input and output are OpenAI's
    # published list prices (developers.openai.com/api/docs/pricing, checked
    # 2026-09-25: Sol 2.00 / 0.20 / 10.00, Luna 0.10 / 0.01 / 0.50, Astra
    # 10.00 / 1.00 / 50.00 per Mtok); AWS states Bedrock pricing in
    # commercial regions matches OpenAI direct pricing. The regional rows add
    # OpenAI's documented 10 percent regional-processing uplift for models
    # released on or after 2026-03-05, the same x1.1 Cost Explorer shows for
    # GPT-5.6 in us-east-2. Cache writes are not on OpenAI's list; they follow
    # the 1.25x-input pattern Cost Explorer shows for GPT-5.6 on Bedrock.
    # docs/reboot/model_roster.md records the check.
    "global.openai.gpt-6-sol": Price(  # published: OpenAI list
        input_per_mtok=2.00,
        output_per_mtok=10.00,
        cache_read_per_mtok=0.20,
        cache_write_per_mtok=2.50,
    ),
    "us.openai.gpt-6-sol": Price(  # published list x 1.1 regional uplift
        input_per_mtok=2.20,
        output_per_mtok=11.00,
        cache_read_per_mtok=0.22,
        cache_write_per_mtok=2.75,
    ),
    "global.openai.gpt-6-luna": Price(  # published: OpenAI list
        input_per_mtok=0.10,
        output_per_mtok=0.50,
        cache_read_per_mtok=0.010,
        cache_write_per_mtok=0.125,
    ),
    "us.openai.gpt-6-luna": Price(  # published list x 1.1 regional uplift
        input_per_mtok=0.11,
        output_per_mtok=0.55,
        cache_read_per_mtok=0.011,
        cache_write_per_mtok=0.1375,
    ),
    # GPT-6 on the Mantle Responses gateway, served in us-east-1 under the
    # bare ids (the luna6m and solm controllers; docs/reboot/gpt6_debug.md).
    # A regional endpoint, so the regional rate.
    "openai.gpt-6-sol": Price(  # published list x 1.1 regional uplift
        input_per_mtok=2.20,
        output_per_mtok=11.00,
        cache_read_per_mtok=0.22,
        cache_write_per_mtok=2.75,
    ),
    "openai.gpt-6-luna": Price(  # published list x 1.1 regional uplift
        input_per_mtok=0.11,
        output_per_mtok=0.55,
        cache_read_per_mtok=0.011,
        cache_write_per_mtok=0.1375,
    ),
    "global.openai.gpt-6-astra": Price(  # published: OpenAI list
        input_per_mtok=10.00,
        output_per_mtok=50.00,
        cache_read_per_mtok=1.00,
        cache_write_per_mtok=12.50,
    ),
    "us.openai.gpt-6-astra": Price(  # published list x 1.1 regional uplift
        input_per_mtok=11.00,
        output_per_mtok=55.00,
        cache_read_per_mtok=1.10,
        cache_write_per_mtok=13.75,
    ),
    # GPT-6.3 Astra, the arXiv reader model. OpenAI's published list price
    # (developers.openai.com/api/docs/pricing, checked 2026-12-17): 8.00 input,
    # 0.40 cached input, 40.00 output per Mtok at the standard tier, for
    # requests up to 272K input tokens. Bedrock lists openai.gpt-6.3-astra
    # with global. and us. inference profiles in us-east-1 and us-east-2
    # (list-foundation-models, 2026-12-17). The bare id is the Mantle
    # gateway's in us-east-1, as for GPT-6.1 Sol, so it takes the regional
    # rate. Cache writes follow the 1.25x-input pattern above.
    "global.openai.gpt-6.3-astra": Price(  # published: OpenAI list
        input_per_mtok=8.00,
        output_per_mtok=40.00,
        cache_read_per_mtok=0.40,
        cache_write_per_mtok=10.00,
    ),
    "us.openai.gpt-6.3-astra": Price(  # published list x 1.1 regional uplift
        input_per_mtok=8.80,
        output_per_mtok=44.00,
        cache_read_per_mtok=0.44,
        cache_write_per_mtok=11.00,
    ),
    "openai.gpt-6.3-astra": Price(  # published list x 1.1 regional uplift
        input_per_mtok=8.80,
        output_per_mtok=44.00,
        cache_read_per_mtok=0.44,
        cache_write_per_mtok=11.00,
    ),
    # jev-latest is the TypeSafe "System One" typed-judgment model driven as a
    # controller by JevProvider. It is NOT a Bedrock model; the rate was
    # confirmed by the owner on 2026-09-19: 0.042 USD per Mtok input, output
    # free. TypeSafe returns no cost in its API response and has no prompt
    # caching, so output and both cache rates are zero. Listed here so a Jev
    # campaign's spend is computed from real tokens rather than forced to zero.
    "jev-latest": Price(
        input_per_mtok=0.042,
        output_per_mtok=0.0,
        cache_read_per_mtok=0.0,
        cache_write_per_mtok=0.0,
    ),
}

LEGACY_FLAT = Price(
    input_per_mtok=2.5,
    output_per_mtok=10.0,
    cache_read_per_mtok=2.5,
    cache_write_per_mtok=2.5,
)

# Locally served models and the fake provider cost nothing per token. Any
# model id is accepted.
LOCAL_ZERO = Price(
    input_per_mtok=0.0,
    output_per_mtok=0.0,
    cache_read_per_mtok=0.0,
    cache_write_per_mtok=0.0,
)

# Short controller names used by the level-matrix runner map onto the
# served model ids so either form can be priced.
_ALIASES = {
    "terra": "openai.gpt-5.6-terra",
    "luna": "openai.gpt-5.6-luna",
    "sol": "global.openai.gpt-6-sol",
    "luna6": "global.openai.gpt-6-luna",
    "opus55": "global.anthropic.claude-opus-5-5",
    "solm": "openai.gpt-6-sol",
    "luna6m": "openai.gpt-6-luna",
}

# Where each rate came from, for the rows added with the 2026-09 roster.
# "aws_pricing_api": read from the AWS Pricing API. "published": OpenAI's
# published list price, which Bedrock matches. "published_regional": that
# price with OpenAI's documented 10 percent regional uplift. Rows without an entry predate this field; their basis is in the
# comments above.
PRICE_SOURCES = {
    "global.anthropic.claude-opus-5-5": "aws_pricing_api",
    "us.anthropic.claude-opus-5-5": "aws_pricing_api",
    "global.anthropic.claude-sonnet-5": "aws_pricing_api",
    "us.anthropic.claude-sonnet-5": "aws_pricing_api",
    "global.openai.gpt-6-sol": "published",
    "us.openai.gpt-6-sol": "published_regional",
    "global.openai.gpt-6-luna": "published",
    "us.openai.gpt-6-luna": "published_regional",
    "openai.gpt-6-sol": "published_regional",
    "openai.gpt-6-luna": "published_regional",
    "global.openai.gpt-6-astra": "published",
    "us.openai.gpt-6-astra": "published_regional",
    "global.openai.gpt-6.3-astra": "published",
    "us.openai.gpt-6.3-astra": "published_regional",
    "openai.gpt-6.3-astra": "published_regional",
}


def canonical_model_id(model: str | None) -> str | None:
    if model is None:
        return None
    model = str(model)
    if model in PRICES:
        return model
    return _ALIASES.get(model, model)


def price_for(model: str | None, basis: str = DEFAULT_PRICING_BASIS) -> Price:
    """Return the price row for a model under a pricing basis.

    legacy_flat, local and fake accept any model (including None). bedrock_list
    raises KeyError for a model that is not in the table so a new model can
    never be silently priced at another model's rate.
    """

    if basis not in PRICING_BASES:
        raise ValueError(f"unknown pricing basis: {basis!r}")
    if basis == "legacy_flat":
        return LEGACY_FLAT
    if basis in ZERO_COST_BASES:
        return LOCAL_ZERO
    key = canonical_model_id(model)
    if key not in PRICES:
        raise KeyError(f"no bedrock_list price for model {model!r}")
    return PRICES[key]


def call_cost_usd(
    model: str | None,
    prompt_tokens: int,
    completion_tokens: int,
    cached_tokens: int = 0,
    cache_write_tokens: int = 0,
    basis: str = DEFAULT_PRICING_BASIS,
) -> float:
    """USD cost of one call (or one episode's summed counts).

    prompt_tokens is the provider's total input_tokens; cached_tokens and
    cache_write_tokens are the subsets reported under input_tokens_details.
    The uncached remainder is clamped at zero so an inconsistent provider
    report cannot produce a negative charge; the reconciliation tooling
    flags such rows separately.
    """

    price = price_for(model, basis)
    prompt = max(0, int(prompt_tokens or 0))
    completion = max(0, int(completion_tokens or 0))
    cached = max(0, int(cached_tokens or 0))
    written = max(0, int(cache_write_tokens or 0))
    uncached = max(0, prompt - cached - written)
    return (
        uncached / 1_000_000.0 * price.input_per_mtok
        + cached / 1_000_000.0 * price.cache_read_per_mtok
        + written / 1_000_000.0 * price.cache_write_per_mtok
        + completion / 1_000_000.0 * price.output_per_mtok
    )

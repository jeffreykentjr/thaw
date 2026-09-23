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

The table also carries one non-Bedrock model, jev-latest (TypeSafe's typed-
judgment model driven as a controller by JevProvider), at its TypeSafe list
rate. It prices under the same bedrock_list basis purely because that basis is
"each model's published list price"; the rate itself is TypeSafe's, not AWS's.
"""

from __future__ import annotations

from dataclasses import dataclass

PRICING_BASES = ("bedrock_list", "legacy_flat", "local")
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

# Locally served models cost nothing per token. Any model id is accepted.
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

    legacy_flat and local accept any model (including None). bedrock_list
    raises KeyError for a model that is not in the table so a new model can
    never be silently priced at another model's rate.
    """

    if basis not in PRICING_BASES:
        raise ValueError(f"unknown pricing basis: {basis!r}")
    if basis == "legacy_flat":
        return LEGACY_FLAT
    if basis == "local":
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

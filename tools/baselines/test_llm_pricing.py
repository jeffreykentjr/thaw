"""Tests for the single-source-of-truth price table."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_pricing import (
    LEGACY_FLAT,
    PRICES,
    PRICING_BASES,
    call_cost_usd,
    canonical_model_id,
    price_for,
)


class PricingTableTest(unittest.TestCase):
    def test_table_has_both_campaign_models(self):
        self.assertIn("openai.gpt-5.6-terra", PRICES)
        self.assertIn("openai.gpt-5.6-luna", PRICES)
        for name, price in PRICES.items():
            if name == "jev-latest":
                # TypeSafe has no prompt caching, so its cache rates are zero and
                # do not follow the Bedrock 0.1x read / 1.25x write convention.
                self.assertEqual(price.cache_read_per_mtok, 0.0)
                self.assertEqual(price.cache_write_per_mtok, 0.0)
                continue
            self.assertAlmostEqual(price.cache_read_per_mtok, 0.1 * price.input_per_mtok)
            self.assertAlmostEqual(price.cache_write_per_mtok, 1.25 * price.input_per_mtok)

    def test_legacy_flat_reproduces_committed_formula(self):
        # 1M in + 1M out at 2.5 / 10.0, the committed campaign basis.
        self.assertAlmostEqual(
            call_cost_usd("anything", 1_000_000, 1_000_000, basis="legacy_flat"), 12.5
        )
        # Cache fields are priced at the flat input rate under legacy_flat so
        # cached rows reproduce the old ledger figure exactly.
        self.assertAlmostEqual(
            call_cost_usd("x", 1_000_000, 0, cached_tokens=600_000, cache_write_tokens=100_000, basis="legacy_flat"),
            2.5,
        )
        self.assertIs(price_for(None, "legacy_flat"), LEGACY_FLAT)

    def test_bedrock_list_identity(self):
        cost = call_cost_usd(
            "openai.gpt-5.6-terra",
            prompt_tokens=10_000,
            completion_tokens=1_000,
            cached_tokens=6_000,
            cache_write_tokens=1_000,
        )
        expected = (
            3_000 / 1e6 * 2.20
            + 6_000 / 1e6 * 0.22
            + 1_000 / 1e6 * 2.75
            + 1_000 / 1e6 * 13.20
        )
        self.assertAlmostEqual(cost, expected)

    def test_no_cache_fields_prices_all_input_uncached(self):
        self.assertAlmostEqual(
            call_cost_usd("openai.gpt-5.6-luna", 1_000_000, 0), 0.22
        )

    def test_qwen_reader_has_a_bedrock_list_price(self):
        model = "qwen.qwen3-235b-a22b-2507-v1:0"
        self.assertAlmostEqual(call_cost_usd(model, 1_000_000, 0), 0.2266)
        self.assertAlmostEqual(call_cost_usd(model, 0, 1_000_000), 0.9064)

    def test_opus5_reader_has_a_bedrock_list_price(self):
        # Opus 5 is priced for Converse calls.
        for model in ("us.anthropic.claude-opus-5", "global.anthropic.claude-opus-5"):
            self.assertIn(model, PRICES)
            self.assertAlmostEqual(call_cost_usd(model, 1_000_000, 0), 15.0)
            self.assertAlmostEqual(call_cost_usd(model, 0, 1_000_000), 75.0)

    def test_unknown_model_raises_under_bedrock_list(self):
        with self.assertRaises(KeyError):
            price_for("openai.gpt-7-nova")
        with self.assertRaises(KeyError):
            call_cost_usd(None, 10, 1)
        with self.assertRaises(ValueError):
            price_for("openai.gpt-5.6-terra", "bogus")

    def test_aliases_and_bases(self):
        self.assertEqual(canonical_model_id("terra"), "openai.gpt-5.6-terra")
        self.assertEqual(canonical_model_id("luna"), "openai.gpt-5.6-luna")
        self.assertEqual(price_for("terra"), PRICES["openai.gpt-5.6-terra"])
        self.assertEqual(PRICING_BASES, ("bedrock_list", "legacy_flat", "local"))

    def test_local_basis_prices_everything_at_zero(self):
        from llm_pricing import LOCAL_ZERO
        self.assertIs(price_for("qwen/qwen3-30b", "local"), LOCAL_ZERO)
        self.assertIs(price_for(None, "local"), LOCAL_ZERO)
        self.assertEqual(
            call_cost_usd("qwen/qwen3-30b", 1_000_000, 1_000_000,
                          cached_tokens=500_000, cache_write_tokens=100_000, basis="local"),
            0.0,
        )
        # Unknown local ids pass through canonical_model_id unchanged and are
        # still refused under the Bedrock table.
        self.assertEqual(canonical_model_id("qwen/qwen3-30b"), "qwen/qwen3-30b")
        with self.assertRaises(KeyError):
            price_for("qwen/qwen3-30b")

    def test_inconsistent_report_clamps_instead_of_going_negative(self):
        cost = call_cost_usd("openai.gpt-5.6-luna", 100, 0, cached_tokens=500)
        self.assertAlmostEqual(cost, 500 / 1e6 * 0.022)

    def test_jev_prices_input_only_output_free(self):
        # TypeSafe jev-latest: 0.042/Mtok input, output free, no caching.
        price = price_for("jev-latest")
        self.assertEqual(price, PRICES["jev-latest"])
        self.assertEqual(price.output_per_mtok, 0.0)
        # One Mtok input + half a Mtok output costs only the input side.
        self.assertAlmostEqual(
            call_cost_usd("jev-latest", 1_000_000, 500_000), 0.042)


if __name__ == "__main__":
    unittest.main()

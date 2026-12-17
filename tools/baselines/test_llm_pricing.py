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


CLAUDE_5_API_ROWS = {
    "global.anthropic.claude-opus-5-5",
    "us.anthropic.claude-opus-5-5",
    "global.anthropic.claude-sonnet-5",
    "us.anthropic.claude-sonnet-5",
}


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
            if "opus-5-5" in name or "gpt-6.3-astra" in name:
                # Opus 5.5 comes from the AWS Pricing API and GPT-6.3 Astra
                # from OpenAI's list: cache read is 0.05x input for both,
                # cache write still 1.25x.
                self.assertAlmostEqual(price.cache_read_per_mtok, 0.05 * price.input_per_mtok)
                self.assertAlmostEqual(price.cache_write_per_mtok, 1.25 * price.input_per_mtok)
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
        self.assertEqual(PRICING_BASES, ("bedrock_list", "legacy_flat", "local", "fake"))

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

    def test_fake_basis_prices_everything_at_zero(self):
        from llm_pricing import LOCAL_ZERO, ZERO_COST_BASES
        self.assertEqual(ZERO_COST_BASES, frozenset({"local", "fake"}))
        self.assertIs(price_for("openai.gpt-5.6-luna", "fake"), LOCAL_ZERO)
        self.assertIs(price_for(None, "fake"), LOCAL_ZERO)
        self.assertEqual(
            call_cost_usd("openai.gpt-5.6-luna", 431_026_000, 419_777,
                          cached_tokens=424_019_934, cache_write_tokens=7_006_066,
                          basis="fake"),
            0.0,
        )
        self.assertGreater(
            call_cost_usd("openai.gpt-5.6-luna", 431_026_000, 419_777,
                          cached_tokens=424_019_934, cache_write_tokens=7_006_066),
            11.0,
        )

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

    def test_roster_rows_2026_09(self):
        from llm_pricing import PRICE_SOURCES
        # AWS Pricing API, us-east-2, 2026-09-24: global and regional rows.
        opus = price_for("global.anthropic.claude-opus-5-5")
        self.assertEqual(
            (opus.input_per_mtok, opus.output_per_mtok,
             opus.cache_read_per_mtok, opus.cache_write_per_mtok),
            (4.00, 20.00, 0.20, 5.00),
        )
        opus_us = price_for("us.anthropic.claude-opus-5-5")
        self.assertEqual(
            (opus_us.input_per_mtok, opus_us.output_per_mtok,
             opus_us.cache_read_per_mtok, opus_us.cache_write_per_mtok),
            (4.40, 22.00, 0.22, 5.50),
        )
        sonnet = price_for("global.anthropic.claude-sonnet-5")
        self.assertEqual((sonnet.input_per_mtok, sonnet.output_per_mtok), (2.00, 10.00))
        self.assertEqual(price_for("us.anthropic.claude-sonnet-5").input_per_mtok, 2.20)
        # GPT-6: global at OpenAI list, regional at the published 1.1x uplift.
        for tier, (gin, gout) in {
            "sol": (2.00, 10.00), "luna": (0.10, 0.50), "astra": (10.00, 50.00),
        }.items():
            glob = price_for(f"global.openai.gpt-6-{tier}")
            reg = price_for(f"us.openai.gpt-6-{tier}")
            self.assertAlmostEqual(glob.input_per_mtok, gin)
            self.assertAlmostEqual(glob.output_per_mtok, gout)
            self.assertAlmostEqual(reg.input_per_mtok, 1.1 * gin)
            self.assertAlmostEqual(reg.output_per_mtok, 1.1 * gout)
            self.assertEqual(PRICE_SOURCES[f"global.openai.gpt-6-{tier}"], "published")
            self.assertEqual(PRICE_SOURCES[f"us.openai.gpt-6-{tier}"], "published_regional")
        for model in CLAUDE_5_API_ROWS:
            self.assertEqual(PRICE_SOURCES[model], "aws_pricing_api")
        # Every sourced row is in the table.
        self.assertTrue(set(PRICE_SOURCES) <= set(PRICES))
        # A bare id that is not callable on demand is not priced: a run can
        # never be silently priced under an id it did not call.
        with self.assertRaises(KeyError):
            price_for("anthropic.claude-opus-5-5")
        # The bare GPT-6 ids are Mantle's in us-east-1 (2026-09-25): the
        # regional rate, as the "us." rows.
        for tier in ("sol", "luna"):
            self.assertEqual(
                price_for(f"openai.gpt-6-{tier}"), price_for(f"us.openai.gpt-6-{tier}")
            )
            self.assertEqual(PRICE_SOURCES[f"openai.gpt-6-{tier}"], "published_regional")
            self.assertEqual(
                price_for(f"luna6m" if tier == "luna" else "solm"),
                price_for(f"openai.gpt-6-{tier}"),
            )

    def test_gpt_6_3_astra_rows(self):
        from llm_pricing import PRICE_SOURCES
        glob = price_for("global.openai.gpt-6.3-astra")
        self.assertEqual(
            (glob.input_per_mtok, glob.output_per_mtok,
             glob.cache_read_per_mtok, glob.cache_write_per_mtok),
            (8.00, 40.00, 0.40, 10.00),
        )
        # The Mantle bare id is regional, priced as the us. profile.
        self.assertEqual(price_for("openai.gpt-6.3-astra"),
                         price_for("us.openai.gpt-6.3-astra"))
        self.assertAlmostEqual(price_for("openai.gpt-6.3-astra").output_per_mtok, 44.00)
        self.assertEqual(PRICE_SOURCES["openai.gpt-6.3-astra"], "published_regional")

    def test_roster_aliases(self):
        self.assertEqual(canonical_model_id("sol"), "global.openai.gpt-6-sol")
        self.assertEqual(canonical_model_id("luna6"), "global.openai.gpt-6-luna")
        self.assertEqual(canonical_model_id("opus55"), "global.anthropic.claude-opus-5-5")
        # Luna and Terra still mean GPT-5.6.
        self.assertEqual(canonical_model_id("luna"), "openai.gpt-5.6-luna")
        # A Claude 5.5 turn with a cache hit: 83 uncached, 11485 read, 45 out.
        cost = call_cost_usd(
            "opus55", 83 + 11_485, 45, cached_tokens=11_485, cache_write_tokens=0
        )
        self.assertAlmostEqual(
            cost, 83 / 1e6 * 4.00 + 11_485 / 1e6 * 0.20 + 45 / 1e6 * 20.00
        )


if __name__ == "__main__":
    unittest.main()

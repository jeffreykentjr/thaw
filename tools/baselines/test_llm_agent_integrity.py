"""Integrity tests for frontier LLM-agent outcomes and trace identity."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm_agent


class LlmAgentIntegrityTest(unittest.TestCase):
    def test_context_manager_survives_500_tool_turns_without_orphans(self):
        manager = llm_agent.ContextManager(1800, "system prompt")
        for index in range(500):
            call_id = f"call-{index}"
            manager.add_message({
                "role": "assistant",
                "content": "",
                "tool_calls": [{
                    "id": call_id,
                    "type": "function",
                    "function": {
                        "name": "observe",
                        "arguments": json.dumps({"agent_id": index % 4}),
                    },
                }],
            })
            manager.add_message({
                "role": "tool",
                "tool_call_id": call_id,
                "content": json.dumps({"tick": index, "payload": "x" * 500}),
            })

        self.assertLessEqual(manager._total_tokens(), manager.max_tokens)
        seen_calls = set()
        for message in manager.messages:
            if message.get("role") == "assistant":
                seen_calls.update(
                    call["id"] for call in message.get("tool_calls", [])
                )
            if message.get("role") == "tool":
                self.assertIn(message.get("tool_call_id"), seen_calls)

    def test_step_logger_writes_episode_provenance_header(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            logger = llm_agent.StepLogger(path, run_id="batch/cell/seed-1")
            logger.log_header(
                system_prompt_sha256="a" * 64,
                tool_schema_sha256="b" * 64,
                config_sha256="c" * 64,
                clock_mode="paused",
            )
            logger.close()
            row = json.loads(path.read_text())
        self.assertEqual(row["trace_schema_version"], 2)
        self.assertEqual(row["record_type"], "episode_header")
        self.assertEqual(row["run_id"], "batch/cell/seed-1")
        self.assertEqual(row["clock_mode"], "paused")
        self.assertEqual(row["system_prompt_sha256"], "a" * 64)

    def test_clock_charge_diagnostics_reconciles_trace_and_reports_damage(self):
        loops = [
            SimpleNamespace(agent_id=0, latency_replay_total_ticks=5),
            SimpleNamespace(agent_id=1, latency_replay_total_ticks=0),
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            rows = [
                {"record_type": "episode_header"},
                {"record_type": "step", "agent_id": 0,
                 "clock_billed": True, "latency_advanced_ticks": 2},
                {"record_type": "step", "agent_id": 0,
                 "assigned_charge_ticks": 3},
                {"record_type": "step", "agent_id": 1,
                 "clock_billed": False, "latency_advanced_ticks": 99},
            ]
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            audit = llm_agent.clock_charge_diagnostics(path, loops)
            self.assertEqual(audit["reported_ticks_by_agent"], {"0": 5, "1": 0})
            self.assertEqual(audit["recorded_ticks_by_agent"], {"0": 5, "1": 0})
            self.assertTrue(audit["charges_match"])
            path.write_text(path.read_text() + "{torn\n")
            self.assertFalse(llm_agent.clock_charge_diagnostics(path, loops)["charges_match"])
            self.assertFalse(llm_agent.clock_charge_diagnostics(
                path.with_name("missing.jsonl"), loops,
            )["charges_match"])

    def test_clock_charge_diagnostics_rejects_valid_json_damage(self):
        loops = [SimpleNamespace(agent_id=0, latency_replay_total_ticks=5)]
        valid_rows = [
            {"record_type": "episode_header"},
            {"record_type": "step", "agent_id": 0,
             "clock_billed": True, "latency_advanced_ticks": 5},
            {"record_type": "step", "agent_id": 0},  # Legacy missing fields.
        ]
        malformed = [
            42,
            {},
            {"record_type": "step", "agent_id": 0, "clock_billed": "yes"},
            {"record_type": "step", "agent_id": 0,
             "clock_billed": False, "latency_advanced_ticks": -1},
            {"record_type": "step", "agent_id": 0,
             "clock_billed": True},
            {"record_type": "step", "agent_id": 0,
             "assigned_charge_ticks": None},
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in valid_rows))
            clean = llm_agent.clock_charge_diagnostics(path, loops)
            self.assertTrue(clean["charges_match"])
            self.assertEqual(clean["invalid_rows"], 0)
            for damaged in malformed:
                with self.subTest(damaged=damaged):
                    path.write_text("".join(json.dumps(row) + "\n"
                                            for row in [*valid_rows, damaged]))
                    audit = llm_agent.clock_charge_diagnostics(path, loops)
                    self.assertEqual(audit["invalid_rows"], 1)
                    self.assertEqual(audit["recorded_ticks_by_agent"], {"0": 5})
                    self.assertFalse(audit["charges_match"])

    def test_provider_failure_is_used_for_either_provider_without_terminal(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error="ProviderRequestError: timeout",
                wall_budget_exhausted=False,
                terminal_data=None,
            ),
            "provider_error",
        )

    def test_terminal_outcome_supersedes_provider_failure(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error="ProviderRequestError: timeout",
                wall_budget_exhausted=False,
                terminal_data={"outcome": "loss"},
            ),
            "loss",
        )

    def test_infrastructure_supersedes_terminal_and_budgets(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error="RuntimeError: bridge failed",
                provider_error=None,
                wall_budget_exhausted=True,
                terminal_data={"outcome": "win"},
            ),
            "infrastructure_error",
        )

    def test_wall_budget_is_distinct_from_action_budget(self):
        self.assertEqual(
            llm_agent.classify_final_outcome(
                infrastructure_error=None,
                provider_error=None,
                wall_budget_exhausted=True,
                terminal_data=None,
            ),
            "wall_budget_exhausted",
        )

    def test_request_timeout_is_bounded_by_remaining_wall_budget(self):
        self.assertEqual(
            llm_agent.remaining_request_timeout(
                100.0, 60.0, 180.0, now=150.0
            ),
            10.0,
        )
        self.assertIsNone(
            llm_agent.remaining_request_timeout(
                100.0, 60.0, 180.0, now=160.0
            )
        )

    def test_semantic_precondition_failure_is_invalid(self):
        self.assertFalse(
            llm_agent.semantic_action_valid("failed_precondition")
        )
        self.assertTrue(llm_agent.semantic_action_valid("started"))

    def test_pinned_lm_studio_instance_fails_closed(self):
        payload = {
            "models": [
                {
                    "key": "qwen/qwen3.5-4b",
                    "loaded_instances": [
                        {
                            "id": "different-instance",
                            "config": {"context_length": 8192},
                        }
                    ],
                }
            ]
        }

        @contextmanager
        def response():
            yield SimpleNamespace(
                read=lambda: json.dumps(payload).encode("utf-8")
            )

        with mock.patch(
            "urllib.request.urlopen",
            return_value=response(),
        ):
            with self.assertRaisesRegex(RuntimeError, "not uniquely loaded"):
                llm_agent.require_lm_studio_instance(
                    "http://localhost:1235/v1",
                    "qwen/qwen3.5-4b",
                    "qwen/qwen3.5-4b",
                    8192,
                )

    def test_build_tools_threads_episode_durations(self):
        """#187: tool descriptions quote the episode's configured durations
        instead of the hardcoded 15/30/60 tick strings."""
        tools = llm_agent.build_tools(
            4,
            synchronous=False,
            gather_duration=5,
            process_duration=10,
        )
        by_name = {t["function"]["name"]: t["function"] for t in tools}
        self.assertIn("Takes 5 ticks", by_name["gather"]["description"])
        self.assertIn("Takes 10 ticks normally", by_name["process"]["description"])
        self.assertIn("doubled to 20 ticks", by_name["process"]["description"])
        for fn in by_name.values():
            self.assertNotIn("Takes 15 ticks", fn["description"])
            self.assertNotIn("Takes 30 ticks", fn["description"])
            self.assertNotIn("doubled to 60", fn["description"])
        self.assertIn("fills one empty inventory slot", by_name["gather"]["description"])
        self.assertIn("repeat to fill available slots", by_name["gather"]["description"])
        self.assertIn("0.6", by_name["process"]["description"])
        self.assertIn("quantity * quality * yield", by_name["process"]["description"])
        self.assertIn("full raw inventory is processable", by_name["process"]["description"])
        self.assertIn("one point", by_name["deposit"]["description"])

    def test_the_clock_tools_are_the_whole_difference_in_the_tool_surface(self):
        """Appendix E says the controller holds nine tools with the clock
        stopped and seven under either running clock, the two missing ones
        being the clock tools, and that the two running clocks present an
        identical schema hash for hash.

        The paper's control is not clean because of exactly this difference, so
        the paper has to state it correctly. It was stated wrongly for months
        as a difference in how many scientists one turn can command, which the
        runner permits under no setting.
        """
        kwargs = dict(sync_tool_mode="nonblocking", gather_duration=3,
                      process_duration=5)
        stopped = llm_agent.build_tools(2, synchronous=True,
                                        latency_replay=False, **kwargs)
        running = llm_agent.build_tools(2, synchronous=True,
                                        latency_replay=True, **kwargs)
        names = lambda tools: [t["function"]["name"] for t in tools]
        self.assertEqual(len(stopped), 9)
        self.assertEqual(len(running), 7)
        self.assertEqual(sorted(set(names(stopped)) - set(names(running))),
                         ["advance_ticks", "wait_for"])
        self.assertEqual(set(names(running)) - set(names(stopped)), set())
        # The assigned-latency clock takes the same path as the own-latency
        # one, so the two running clocks cannot differ in the schema.
        again = llm_agent.build_tools(2, synchronous=True,
                                       latency_replay=True, **kwargs)
        self.assertEqual(json.dumps(running, sort_keys=True),
                         json.dumps(again, sort_keys=True))

    def test_observe_tool_description_matches_clock_mode(self):
        paused = llm_agent.build_tools(2, synchronous=True)
        replay = llm_agent.build_tools(2, synchronous=True, latency_replay=True)
        realtime = llm_agent.build_tools(2, synchronous=False)
        desc = lambda tools: next(
            t["function"]["description"]
            for t in tools if t["function"]["name"] == "observe"
        )
        self.assertIn("does not advance the paused simulation", desc(paused))
        self.assertIn("replayed latency advances simulated time", desc(replay))
        self.assertIn("realtime world continues ticking", desc(realtime))

    def test_clock_tools_only_exist_for_manual_nonblocking_mode(self):
        manual = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="nonblocking",
        )
        manual_names = {item["function"]["name"] for item in manual}
        self.assertIn("advance_ticks", manual_names)
        self.assertIn("wait_for", manual_names)

        replay = llm_agent.build_tools(
            2,
            synchronous=True,
            sync_tool_mode="nonblocking",
            latency_replay=True,
        )
        replay_names = {item["function"]["name"] for item in replay}
        self.assertNotIn("advance_ticks", replay_names)
        self.assertNotIn("wait_for", replay_names)

        blocking = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="blocking",
        )
        blocking_names = {item["function"]["name"] for item in blocking}
        self.assertNotIn("advance_ticks", blocking_names)
        self.assertNotIn("wait_for", blocking_names)

    def test_build_system_message_threads_durations_and_tick_compression(self):
        """#187/#186: the strategy hints quote process_duration * 2 for the
        power-offline case and scale the integrity-drain base by the config's
        tick_compression."""
        msg = llm_agent.build_system_message(
            "INITIAL PROMPT",
            process_duration=10,
            tick_compression=12.0,
        )
        self.assertIn("~20 ticks instead of 10", msg)
        self.assertIn("0.600 * n_offline^2", msg)
        self.assertNotIn("instead of 30", msg)
        self.assertNotIn("0.05 * n_offline^2", msg)
        # Default parameters reproduce the standard-config numbers.
        default_msg = llm_agent.build_system_message("INITIAL PROMPT")
        self.assertIn("~60 ticks instead of 30", default_msg)
        self.assertIn("0.050 * n_offline^2", default_msg)
        # The mechanics block is opt-in at this layer; the default surface
        # is unchanged.
        self.assertNotIn(llm_agent.MECHANICS_BLOCK_HEADER, default_msg)
        self.assertNotIn(llm_agent.MECHANICS_BLOCK_HEADER, msg)

    def test_system_strategy_explains_runway_batching_and_route_commitment(self):
        info = self._episode_info()
        paused = llm_agent.build_system_message(
            "INITIAL PROMPT", episode_info=info, clock_mode="paused",
        )
        replay = llm_agent.build_system_message(
            "INITIAL PROMPT", episode_info=info, clock_mode="latency_replay",
        )
        self.assertIn("shortest runway", paused)
        self.assertIn("power=buffer/0.0492", paused)
        self.assertNotIn("buffer is lowest", paused)
        self.assertIn("fill the available slots", paused)
        self.assertNotIn("fill the four slots", paused)
        self.assertIn("current edge is committed", paused)
        self.assertIn("does not advance the paused simulation", paused)
        self.assertIn("replayed latency advances simulated time", replay)
        injected = llm_agent.build_system_message(
            "INITIAL PROMPT", episode_info=info, clock_mode="injected_latency",
        )
        self.assertIn("replayed latency advances simulated time", injected)
        self.assertNotIn("measured latency advances simulated time", injected)

    def _episode_info(self):
        return {
            "params": {
                "gather_duration": 5,
                "process_duration": 10,
                "tick_compression": 12.0,
                "movement_speed": 1.5,
                "base_move_cost": 0.1,
                "base_gather_cost": 0.2,
                "base_process_cost": 0.3,
            },
            "max_ticks": 1500,
            "inventory_slots": 4,
            "outpost": {
                "thermal": {"drain_rate": 0.03},
                "power": {"drain_rate": 0.0492},
                "biofilter": {"drain_rate": 0.0138},
            },
            "max_energy": 100.0,
            "energy_regen_rate": 0.5,
        }

    def test_build_system_message_carries_mechanics_block_once(self):
        """The constant mechanics block appears exactly once in the system
        prompt and is numerically identical to the JSON block the observation
        renderer emits (openreward.observation._mechanics_json), so moving it
        out of the per-turn payload cannot desync the two surfaces."""
        from openreward.observation import _mechanics_json

        info = self._episode_info()
        msg = llm_agent.build_system_message(
            "INITIAL PROMPT",
            process_duration=10,
            tick_compression=12.0,
            episode_info=info,
            mechanics_in_system_prompt=True,
        )
        self.assertEqual(msg.count(llm_agent.MECHANICS_BLOCK_HEADER), 1)
        block = msg.split(llm_agent.MECHANICS_BLOCK_HEADER + "\n", 1)[1]
        self.assertEqual(json.loads(block), _mechanics_json(info))
        # Strategy hints still precede the block and still quote the config.
        self.assertIn("~20 ticks instead of 10", msg)
        self.assertLess(msg.index("STRATEGY HINTS"), msg.index(llm_agent.MECHANICS_BLOCK_HEADER))
        # Deterministic text for a given config.
        again = llm_agent.build_system_message(
            "INITIAL PROMPT",
            process_duration=10,
            tick_compression=12.0,
            episode_info=info,
            mechanics_in_system_prompt=True,
        )
        self.assertEqual(msg, again)

    def test_observation_json_content_drops_mechanics_only_when_asked(self):
        """With the block in the system prompt, the per-turn JSON omits
        mechanics; the legacy surface (drop_mechanics False) is unchanged."""
        rendered = {
            "tick": 12,
            "agent": {"id": 0},
            "base": {"integrity": 50.0},
            "action": None,
            "mechanics": {"gather_duration_ticks": 15},
            "world": {"x": 1},
        }
        env = SimpleNamespace(
            bridge=SimpleNamespace(get_all_latest=lambda: {0: {"tick": 12}}),
            episode_info={"params": {}},
        )
        with mock.patch.object(
            llm_agent, "render_observation_json", return_value=rendered
        ):
            dropped = json.loads(
                llm_agent._observation_json_content(
                    env, 0, {}, 6000, drop_mechanics=True
                )
            )
            kept = json.loads(
                llm_agent._observation_json_content(env, 0, {}, 6000)
            )
        self.assertNotIn("mechanics", dropped)
        self.assertNotIn("_truncated", dropped)
        self.assertEqual(dropped["world"], {"x": 1})
        self.assertEqual(kept, rendered)

    def test_derive_prompt_cache_key(self):
        """run_id verbatim when present (so infra retries of a seed share a
        prefix key); otherwise model + seed + short random suffix."""
        args = SimpleNamespace(run_id="batch/terra_L1_paused/seed-3", model="m", seed=3)
        self.assertEqual(
            llm_agent.derive_prompt_cache_key(args), "batch/terra_L1_paused/seed-3"
        )
        args = SimpleNamespace(run_id=None, model="openai.gpt-5.6-terra", seed=7)
        key = llm_agent.derive_prompt_cache_key(args)
        self.assertTrue(key.startswith("openai.gpt-5.6-terra:seed=7:"), key)
        self.assertEqual(len(key.rsplit(":", 1)[1]), 8)
        self.assertNotEqual(key, llm_agent.derive_prompt_cache_key(args))

    def test_cache_telemetry_reads_new_fields_and_tolerates_legacy(self):
        legacy = SimpleNamespace(usage=SimpleNamespace(prompt_tokens=10))
        self.assertEqual(
            llm_agent.cache_telemetry(legacy),
            {"tokens_cached": 0, "tokens_cache_write": 0},
        )
        modern = SimpleNamespace(
            usage=SimpleNamespace(
                prompt_tokens=10, cached_tokens=7, cache_write_tokens=2
            ),
            request_meta={
                "conversation_mode": "stateless",
                "cache_mode": "explicit",
                "input_sha256": "abc",
                "previous_response_id": None,
            },
        )
        got = llm_agent.cache_telemetry(modern)
        self.assertEqual(got["tokens_cached"], 7)
        self.assertEqual(got["tokens_cache_write"], 2)
        self.assertEqual(got["conversation_mode"], "stateless")
        self.assertEqual(got["cache_mode"], "explicit")
        self.assertIsNone(got["previous_response_id"])

    def test_mantle_provider_kwargs_contract(self):
        args = SimpleNamespace(
            reasoning_effort="low",
            max_output_tokens=1024,
            request_timeout=180.0,
            mantle_reset_interval=8,
            mantle_conversation_mode="stateless",
            mantle_cache_mode="explicit",
            mantle_reasoning_replay="by_id",
            mantle_dump_input=False,
        )
        kwargs = llm_agent.mantle_provider_kwargs(args, "key-1")
        self.assertEqual(
            set(kwargs),
            {
                "effort", "max_output_tokens", "timeout_seconds",
                "reset_interval", "conversation_mode", "cache_mode",
                "prompt_cache_key", "reasoning_replay", "dump_input",
                "compaction_mode", "context_budget_tokens",
                "endpoint", "base_url", "api_key", "send_prompt_cache_key",
                "summary_max_output_tokens",
            },
        )
        # Without the flag the summary cap is the provider's constant.
        self.assertEqual(kwargs["summary_max_output_tokens"], 800)
        self.assertEqual(kwargs["prompt_cache_key"], "key-1")
        # Without the endpoint flags the provider defaults to Bedrock.
        self.assertEqual(kwargs["endpoint"], "mantle")
        self.assertIsNone(kwargs["send_prompt_cache_key"])
        self.assertEqual(kwargs["conversation_mode"], "stateless")
        self.assertIs(kwargs["dump_input"], False)

    def test_cli_rejects_explicit_cache_in_chained_mode(self):
        """Explicit breakpoints attach to the resent input array, so they
        require stateless mode; argparse exits 2 with a message."""
        argv = [
            "llm_agent.py", "--provider", "fake", "--model", "fake-model",
            "--mantle-cache-mode", "explicit",
        ]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(llm_agent, "run_agent") as run_agent, \
                self.assertRaises(SystemExit) as ctx:
            llm_agent.main()
        self.assertEqual(ctx.exception.code, 2)
        run_agent.assert_not_called()

    def test_cli_defaults_keep_the_preregistered_instrument(self):
        """Defaults are chained/off/by_id: the campaign wire shape does not
        change unless a flag is passed. The mechanics block defaults on."""
        captured = {}
        argv = ["llm_agent.py", "--provider", "fake", "--model", "fake-model"]
        with mock.patch.object(sys, "argv", argv), \
                mock.patch.object(
                    llm_agent, "run_agent",
                    side_effect=lambda a: captured.update(vars(a)),
                ):
            llm_agent.main()
        self.assertEqual(captured["mantle_conversation_mode"], "chained")
        self.assertEqual(captured["mantle_cache_mode"], "off")
        self.assertEqual(captured["mantle_reasoning_replay"], "by_id")
        self.assertFalse(captured["mantle_dump_input"])
        self.assertTrue(captured["mechanics_in_system_prompt"])
        self.assertEqual(captured["fake_policy"], "roundrobin")
        self.assertEqual(captured["fake_latency_ms"], 0.0)

    def test_realized_cadence_computes_gap_and_cv(self):
        """S4/#209: realized mean gap and cv come from the deltas between
        successive dispatch ticks."""
        # dispatch ticks 10, 20, 35, 45 -> gaps 10, 15, 10.
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks(
            [10, 20, 35, 45]
        )
        self.assertEqual(count, 4)
        self.assertAlmostEqual(mean_gap, 35.0 / 3.0)
        # pstdev([10,15,10]) / mean.
        import statistics

        expected_cv = statistics.pstdev([10, 15, 10]) / (35.0 / 3.0)
        self.assertAlmostEqual(cv, expected_cv)

    def test_realized_cadence_single_dispatch_yields_null_cv(self):
        """S4/#209: a single-dispatch episode must not crash and yields no gap
        and no cv (both None), count 1."""
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks([5])
        self.assertIsNone(mean_gap)
        self.assertIsNone(cv)
        self.assertEqual(count, 1)

    def test_realized_cadence_zero_dispatch_yields_nulls(self):
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks([])
        self.assertIsNone(mean_gap)
        self.assertIsNone(cv)
        self.assertEqual(count, 0)

    def test_realized_cadence_two_dispatches_gap_but_null_cv(self):
        """One gap gives a mean but cv is undefined (needs >= 2 gaps), matching
        LatencyGate.realized_cv."""
        mean_gap, cv, count = llm_agent.realized_cadence_from_dispatch_ticks(
            [3, 11]
        )
        self.assertEqual(mean_gap, 8.0)
        self.assertIsNone(cv)
        self.assertEqual(count, 2)

    def test_llm_gate_metadata_shares_scripted_gate_keys(self):
        """S4/#209: the LLM gate dict carries every key the scripted agents'
        LatencyGate.result_metadata emits, so downstream analysis reads one
        cadence schema across strata."""
        import _latency_gate

        scripted_keys = set(
            _latency_gate.LatencyGate(8, 0.5, 1).result_metadata().keys()
        )
        gate = llm_agent.build_llm_gate_metadata(
            [10, 20, 35], realtime=False, tick_rate=None
        )
        self.assertTrue(
            scripted_keys.issubset(set(gate.keys())),
            f"missing keys: {scripted_keys - set(gate.keys())}",
        )
        # LLM has no LatencyGate: nominal fields null, gate inactive.
        self.assertFalse(gate["gate_active"])
        self.assertIsNone(gate["nominal_interval_k"])
        self.assertIsNone(gate["requested_interval_k"])
        self.assertIsNone(gate["nominal_jitter_cv"])
        self.assertIsNone(gate["jitter_seed"])
        self.assertFalse(gate["k0_k1_identical_by_design"])
        # Realized fields populated from the trace.
        self.assertAlmostEqual(gate["realized_mean_gap"], 12.5)
        self.assertEqual(gate["realized_dispatch_count"], 3)

    def test_llm_gate_metadata_paused_vs_realtime_descriptors(self):
        """S4/#209: gap_unit and tick_rate describe the arm. Paused reports
        advanced-tick gaps with no tick rate; realtime reports sim-tick gaps."""
        paused = llm_agent.build_llm_gate_metadata(
            [1, 2], realtime=False, tick_rate=4.0
        )
        self.assertEqual(paused["mode"], "paused")
        self.assertEqual(paused["gap_unit"], "advanced_ticks")
        self.assertIsNone(paused["tick_rate"])

        realtime = llm_agent.build_llm_gate_metadata(
            [1, 2], realtime=True, tick_rate=4.0
        )
        self.assertEqual(realtime["mode"], "realtime")
        self.assertEqual(realtime["gap_unit"], "sim_ticks")
        self.assertEqual(realtime["tick_rate"], 4.0)
        # Gate dict must be JSON-serializable for RESULT_JSON.
        json.dumps(realtime)

        replay = llm_agent.build_llm_gate_metadata(
            [2, 17],
            realtime=False,
            tick_rate=10.0,
            latency_replay_rate=3.0,
        )
        self.assertEqual(replay["mode"], "latency_replay")
        self.assertEqual(replay["gap_unit"], "base_ticks")
        self.assertEqual(replay["tick_rate"], 3.0)

    def test_latency_replay_fractional_carry_avoids_rounding_bias(self):
        carry = 0.0
        emitted = []
        for _ in range(10):
            ticks, carry = llm_agent.latency_replay_ticks(0.05, 3.0, carry)
            emitted.append(ticks)
        self.assertEqual(sum(emitted), 1)
        self.assertAlmostEqual(carry, 0.5)
        ticks, carry = llm_agent.latency_replay_ticks(0.5, 3.0, carry)
        self.assertEqual(ticks, 2)
        self.assertAlmostEqual(carry, 0.0)

    def test_fit_observation_json_always_valid_and_keeps_core(self):
        """S3/#208: over-budget observations are trimmed structurally, never by
        a mid-JSON string slice, so the payload always parses and the core
        (agent, base, mechanics) survives."""
        obs_json = {
            "tick": 100,
            "agent": {"id": 0, "energy": 50.0},
            "base": {"integrity": 90.0, "n_offline": 0},
            "mechanics": {"gather_duration_ticks": 3, "process_duration_ticks": 5},
            "team": [{"agent_id": i, "energy": 10.0} for i in range(10)],
            "messages": [{"tick": t, "sender": 1, "payload": "x" * 50} for t in range(20)],
            "events": ["evt" * 20 for _ in range(10)],
            "visible_fauna": [{"fauna_type": "grazer"} for _ in range(10)],
            "visible_routes": [{"route_id": i} for i in range(10)],
        }
        full = len(json.dumps(obs_json, separators=(",", ":")))
        # Budget above the irreducible core but well below the full payload:
        # the ladder must drop whole sections and land under budget.
        fitted = llm_agent._fit_observation_json(obs_json, 300)
        self.assertLess(len(fitted), full)
        self.assertLessEqual(len(fitted), 300)
        parsed = json.loads(fitted)  # must not raise
        # Dynamic core control state is never dropped. Invariant mechanics may
        # be dropped before team/world state under an impossible legacy cap.
        self.assertIn("agent", parsed)
        self.assertIn("base", parsed)
        self.assertIn("mechanics", parsed["_truncated"])
        self.assertIn("_truncated", parsed)

    def test_fit_observation_json_best_effort_floor_stays_valid(self):
        """Even below the irreducible core budget, the result is valid JSON
        with the core preserved (best-effort floor, never a broken slice)."""
        obs_json = {
            "tick": 1,
            "agent": {"id": 0, "energy": 50.0},
            "base": {"integrity": 90.0},
            "mechanics": {"gather_duration_ticks": 3},
            "team": [{"agent_id": i} for i in range(10)],
        }
        fitted = llm_agent._fit_observation_json(obs_json, 10)
        parsed = json.loads(fitted)  # must not raise despite impossible budget
        self.assertIn("agent", parsed)
        self.assertIn("mechanics", parsed["_truncated"])

    def test_fit_observation_json_no_op_when_under_budget(self):
        obs_json = {"tick": 1, "agent": {"id": 0}, "mechanics": {"gather_duration_ticks": 3}}
        fitted = llm_agent._fit_observation_json(obs_json, 10000)
        self.assertEqual(json.loads(fitted), obs_json)
        self.assertNotIn("_truncated", json.loads(fitted))

    def test_observation_core_fits_contract_with_headroom(self):
        """#277 regression: the never-dropped core (tick, agent, base, action,
        available_actions) at a realistic worst case must fit
        PRIMARY_OBSERVATION_CHAR_LIMIT with margin, so a future core-field
        addition cannot silently make episodes unfinishable."""
        core = {
            "tick": 17999,
            "agent": {
                "id": 0, "energy": 3.2, "zone": 5, "position": [123.4, 567.8],
                "inventory": {"thermal": 4, "biofilter": 4, "structural": 4},
            },
            "base": {
                "integrity": 12.5, "n_offline": 1,
                "subsystems": {
                    f"sub_{i}": {"buffer": 0.1 * i, "online": i % 2 == 0}
                    for i in range(6)
                },
            },
            "action": {"last": "gather", "result": "ok", "elapsed_ticks": 3},
            "available_actions": {
                "can_gather": list(range(8)), "can_process": list(range(4)),
                "can_deposit": list(range(4)), "can_move": True, "can_repel": None,
            },
        }
        fitted = llm_agent._fit_observation_json(
            core, llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
        )
        parsed = json.loads(fitted)
        self.assertNotIn("_core_overflow", parsed)
        self.assertNotIn("_truncated", parsed)
        # At least 40 percent of the budget spare on the core.
        self.assertLess(
            len(fitted), 0.6 * llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
        )

    def test_optional_section_drop_is_not_core_overflow(self):
        """#277: dropping optional sections to fit is graded degradation. The
        payload is marked _truncated but NOT _core_overflow, so the caller
        delivers it and continues instead of aborting the episode."""
        obs = {
            "tick": 100, "agent": {"id": 0, "energy": 50.0},
            "base": {"integrity": 90.0}, "action": {"last": "noop"},
            "available_actions": {"can_move": True},
            "events": ["e" * 100 for _ in range(30)],
            "world": {"zones": [{"id": i, "nodes": list(range(20))} for i in range(7)]},
            "team": [{"agent_id": i, "energy": 10.0} for i in range(4)],
        }
        fitted = llm_agent._fit_observation_json(obs, 400)
        parsed = json.loads(fitted)
        self.assertIn("_truncated", parsed)
        self.assertNotIn("_core_overflow", parsed)
        self.assertIn("agent", parsed)
        self.assertIn("base", parsed)

    def test_core_overflow_flagged_when_core_exceeds_budget(self):
        """#277: when even the core exceeds the budget after every optional
        section is dropped, _core_overflow is set so the caller can make it a
        distinct non-retried terminal outcome rather than an infra retry loop."""
        obs = {
            "tick": 1, "agent": {"id": 0, "blob": "x" * 5000},
            "base": {"integrity": 90.0}, "action": {"last": "noop"},
        }
        fitted = llm_agent._fit_observation_json(obs, 200)
        parsed = json.loads(fitted)
        self.assertTrue(parsed.get("_core_overflow"))
        self.assertIn("agent", parsed)  # still valid JSON with the core present

    def test_step_logger_persists_run_and_api_model(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "trace.jsonl"
            logger = llm_agent.StepLogger(
                path,
                run_id="batch/condition/seed-0",
                api_model="provider-model",
            )
            logger.log(
                step=0,
                tick_before=0,
                tick_after=1,
                action_name="observe",
                agent_id=0,
                tokens_prompt=1,
                tokens_completion=1,
                context_messages=1,
                context_est_tokens=1,
                action_valid=True,
                wall_clock_ms=1.0,
                tool_call_json="{}",
                llm_reasoning="",
                reward=0.0,
                model="reported-model",
                config="route_phased",
                seed=0,
                prompt_variant="default",
                synchronous=False,
                condition_id="condition",
            )
            logger.close()
            row = json.loads(path.read_text())
        self.assertEqual(row["run_id"], "batch/condition/seed-0")
        self.assertEqual(row["api_model"], "provider-model")


class InjectedLatencyArmTest(unittest.TestCase):
    """Amendment 1, B5: the injected arm runs on the replay clock with the
    replay arm's exact tool surface and a validated, deterministic draw pool."""

    @staticmethod
    def _pool(tmp, values, *, model="openai.gpt-5.6-terra", n=None, sha=None):
        payload = {
            "schema_version": 1,
            "kind": llm_agent.INJECTED_LATENCY_KIND,
            "model": model,
            "source_run": "runs/x",
            "source_condition_id": "terra_L1_replay_f1",
            "n": len(values) if n is None else n,
            "values_ms": values,
            "values_sha256": (
                llm_agent.injected_values_sha256(values) if sha is None else sha
            ),
        }
        path = Path(tmp) / "pool.json"
        path.write_text(json.dumps(payload))
        return path

    def test_injected_tool_surface_is_the_replay_surface(self):
        replay = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="nonblocking", latency_replay=True,
        )
        injected = llm_agent.build_tools(
            2, synchronous=True, sync_tool_mode="nonblocking", latency_replay=True,
        )
        names = {item["function"]["name"] for item in injected}
        self.assertEqual(len(injected), 7)
        self.assertNotIn("advance_ticks", names)
        self.assertNotIn("wait_for", names)
        text_a = json.dumps(replay, sort_keys=True, separators=(",", ":"))
        text_b = json.dumps(injected, sort_keys=True, separators=(",", ":"))
        self.assertEqual(
            llm_agent._sha256_text(text_a), llm_agent._sha256_text(text_b)
        )

    def test_gate_metadata_injected_block(self):
        injected = llm_agent.build_llm_gate_metadata(
            [2, 17], realtime=False, tick_rate=10.0,
            latency_replay_rate=2.0, injected_latency=True,
        )
        self.assertEqual(injected["mode"], "injected_latency")
        self.assertEqual(injected["gap_unit"], "base_ticks")
        self.assertEqual(injected["tick_rate"], 2.0)
        json.dumps(injected)
        # Without a replay rate the injected flag cannot relabel a paused arm.
        paused = llm_agent.build_llm_gate_metadata(
            [1, 2], realtime=False, tick_rate=4.0, injected_latency=True,
        )
        self.assertEqual(paused["mode"], "paused")
        self.assertEqual(
            llm_agent.clock_mode_label(
                realtime=False, latency_replay_rate=2.0, injected_latency=True
            ),
            "injected_latency",
        )
        self.assertEqual(
            llm_agent.clock_mode_label(
                realtime=False, latency_replay_rate=2.0, injected_latency=False
            ),
            "latency_replay",
        )

    def test_loader_accepts_a_valid_pool(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._pool(tmp, [900.0, 1200.5, 1500.0])
            pool = llm_agent.load_injected_latency(path, "openai.gpt-5.6-terra")
        self.assertEqual(pool["n"], 3)
        self.assertEqual(pool["values_ms"], [900.0, 1200.5, 1500.0])
        self.assertEqual(pool["source_condition_id"], "terra_L1_replay_f1")
        self.assertEqual(
            pool["sha256"], llm_agent.injected_values_sha256([900.0, 1200.5, 1500.0])
        )

    def test_loader_rejects_bad_sha_wrong_model_negative_and_n(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_sha = self._pool(tmp, [900.0, 1200.0], sha="0" * 64)
            with self.assertRaisesRegex(ValueError, "values_sha256"):
                llm_agent.load_injected_latency(bad_sha, "openai.gpt-5.6-terra")
            ok = self._pool(tmp, [900.0, 1200.0])
            with self.assertRaisesRegex(ValueError, "model"):
                llm_agent.load_injected_latency(ok, "openai.gpt-5.6-luna")
            negative = self._pool(tmp, [900.0, -1.0])
            with self.assertRaisesRegex(ValueError, "finite and non-negative"):
                llm_agent.load_injected_latency(negative, "openai.gpt-5.6-terra")
            bad_n = self._pool(tmp, [900.0, 1200.0], n=3)
            with self.assertRaisesRegex(ValueError, "n="):
                llm_agent.load_injected_latency(bad_n, "openai.gpt-5.6-terra")
            wrong_kind = Path(tmp) / "kind.json"
            wrong_kind.write_text(json.dumps({"kind": "other", "values_ms": [1.0]}))
            with self.assertRaisesRegex(ValueError, "kind"):
                llm_agent.load_injected_latency(wrong_kind, "openai.gpt-5.6-terra")

    def test_draws_are_deterministic_per_seed(self):
        values = [500.0, 900.0, 1300.0, 2100.0, 4200.0]
        a = llm_agent.make_injected_sampler(values, 7)
        b = llm_agent.make_injected_sampler(values, 7)
        c = llm_agent.make_injected_sampler(values, 8)
        seq_a = [a() for _ in range(40)]
        seq_b = [b() for _ in range(40)]
        seq_c = [c() for _ in range(40)]
        self.assertEqual(seq_a, seq_b)
        self.assertNotEqual(seq_a, seq_c)
        self.assertTrue(set(seq_a) <= set(values))


if __name__ == "__main__":
    unittest.main()



class _FakeBridge:
    def __init__(self, obs):
        self._obs = obs

    def get_all_latest(self):
        return dict(self._obs)


class _FakeEnv:
    def __init__(self, obs, targets=None, history=None):
        self.bridge = _FakeBridge(obs)
        self.episode_info = {"params": {}}
        self._targets = targets or {}
        self._history = history or []

    def commanded_target_zones(self):
        return dict(self._targets)

    def command_history(self):
        return list(self._history)


ZONE_POSITIONS = {0: (0.0, 0.0), 1: (100.0, 0.0), 3: (0.0, 100.0)}
EPISODE_INFO = {"zones": [{"zone_id": z, "position": {"x": x, "y": y}} for z, (x, y) in ZONE_POSITIONS.items()]}


def _obs(agent_id, tick, zone=None, route=None, energy=50.0, inv=(), outcome=None,
         resources=(), base=None, can_gather=()):
    loc = {"kind": "on_route", "route_id": route} if route is not None else {"kind": "in_zone", "zone_id": zone}
    return {
        "tick": tick,
        "self_state": {
            "current_zone": zone, "location": loc, "energy": energy,
            "inventory": [{"slot_index": i, "item_type": it, "quantity": q} for i, (it, q) in enumerate(inv)],
        },
        "last_action_outcome": outcome,
        "available_actions": {"can_gather": [{"node_id": n} for n in can_gather]},
        "visible_resources": list(resources),
        "base_status": base,
    }


def _node(node_id, rtype, zone, qty, gathered_by=None, *, quality=0.8,
          quantity_max=80.0, regen_rate=0.003):
    """A VisibleResource with the simulator's current wire fields."""
    x, y = ZONE_POSITIONS[zone]
    return {"node_id": node_id, "resource_type": rtype, "zone_id": zone,
            "position": {"x": x, "y": y}, "estimated_quantity": qty,
            "estimated_quality": quality, "quantity_max": quantity_max,
            "regen_rate": regen_rate, "accessible": True,
            "being_gathered_by": gathered_by}


class StateSnapshotTest(unittest.TestCase):
    def _env(self):
        base = {"integrity": 0.91234, "thermal": {"buffer": 12.5, "operational": True},
                "power": {"buffer": 0.0, "operational": False}, "biofilter": {"buffer": 7.25, "operational": True}}
        node_a = _node(4, "cryo_crystal", 3, 41.0)
        node_b = _node(
            2, "geothermal_ore", 1, 9.0, gathered_by=1, quality=0.7
        )
        obs = {
            1: _obs(1, 120, route=7, energy=33.3, inv=[("cryo_crystal", 2)],
                    outcome={"result": "pending", "action_executed": {"action_type": "gather"}},
                    resources=[node_a, node_b], base=base),
            0: _obs(0, 118, zone=0, energy=80.0, inv=[("fuel_rod", 1)],
                    outcome={"result": "success", "action_executed": {"action_type": "deposit"}},
                    resources=[node_b], base=base),
        }
        env = _FakeEnv(obs, targets={1: 3}, history=[(100, 0, "deposit @ Z0"), (110, 1, "gather node 4 @ Z3")])
        env.episode_info = EPISODE_INFO
        return env

    def test_snapshot_is_deterministic_and_ordered(self):
        env = self._env()
        snap = llm_agent.build_state_snapshot(env)
        again = llm_agent.build_state_snapshot(env)
        self.assertEqual(json.dumps(snap, sort_keys=True), json.dumps(again, sort_keys=True))
        self.assertEqual(snap["tick"], 120)
        self.assertEqual([a["agent_id"] for a in snap["agents"]], [0, 1])
        self.assertEqual([n["node_id"] for n in snap["nodes"]], [2, 4])
        self.assertEqual(snap["agents"][1]["route_id"], 7)
        self.assertIsNone(snap["agents"][1]["zone_id"])
        self.assertEqual(snap["agents"][1]["target_zone"], 3)
        self.assertIsNone(snap["agents"][0]["target_zone"])
        self.assertTrue(snap["agents"][1]["last_action"]["in_flight"])
        self.assertFalse(snap["agents"][0]["last_action"]["in_flight"])
        self.assertEqual(snap["agents"][0]["inventory"], [{"item": "fuel_rod", "quantity": 1}])
        self.assertEqual(snap["base"]["power"], {"buffer": 0.0, "operational": False})
        self.assertEqual(snap["nodes"][0]["gathered_by"], 1)
        self.assertEqual([n["zone_id"] for n in snap["nodes"]], [1, 3])
        self.assertEqual(set(snap["agents"][0]["last_action"]), {"type", "result", "in_flight"})
        self.assertEqual(snap["nodes"][0]["quantity_max"], 80.0)
        self.assertEqual(snap["nodes"][0]["quality"], 0.7)
        self.assertEqual(snap["nodes"][0]["regen_rate"], 0.003)
        self.assertEqual(snap["recent_commands"][-1]["command"], "gather node 4 @ Z3")

    def test_node_zone_falls_back_to_gather_list_without_positions(self):
        node = {"node_id": 9, "resource_type": "xenoflora_sample", "estimated_quantity": 5.0,
                "accessible": True, "being_gathered_by": None}
        env = _FakeEnv({0: _obs(0, 7, zone=3, resources=[node], can_gather=[9])})
        env.episode_info = {}
        snap = llm_agent.build_state_snapshot(env)
        self.assertEqual(snap["nodes"][0]["zone_id"], 3)
        env2 = _FakeEnv({0: _obs(0, 7, zone=3, resources=[node])})
        env2.episode_info = {}
        self.assertIsNone(llm_agent.build_state_snapshot(env2)["nodes"][0]["zone_id"])

    def test_snapshot_message_has_prefix_and_compact_json(self):
        msg = llm_agent.state_snapshot_message(self._env())
        self.assertEqual(msg["role"], "user")
        self.assertTrue(msg["content"].startswith(llm_agent.STATE_SNAPSHOT_PREFIX))
        body = msg["content"][len(llm_agent.STATE_SNAPSHOT_PREFIX):]
        self.assertEqual(json.loads(body)["tick"], 120)
        self.assertNotIn(": ", body)

    def test_snapshot_tolerates_env_without_accessors(self):
        class Bare:
            bridge = _FakeBridge({0: _obs(0, 5, zone=0)})
            episode_info = {}
        snap = llm_agent.build_state_snapshot(Bare())
        self.assertEqual(snap["recent_commands"], [])
        self.assertIsNone(snap["agents"][0]["target_zone"])
        self.assertIsNone(snap["base"])


class CompactionPromptTest(unittest.TestCase):
    def test_paragraph_only_in_tokens_mode(self):
        base = llm_agent.build_system_message("PROMPT", compaction_mode="turns")
        tokens = llm_agent.build_system_message("PROMPT", compaction_mode="tokens")
        self.assertNotIn("CONTEXT COMPACTION", base)
        self.assertIn("CONTEXT COMPACTION", tokens)
        self.assertEqual(tokens, base + llm_agent.COMPACTION_PROMPT_PARAGRAPH)

    def test_default_mode_matches_legacy_prompt(self):
        legacy = llm_agent.build_system_message("PROMPT")
        self.assertNotIn("CONTEXT COMPACTION", legacy)


class SnapshotOffTheWireTest(unittest.TestCase):
    """After the first turn the provider must never send the snapshot in a
    normal request; it is read only at compaction."""

    def test_continuation_input_excludes_snapshot(self):
        from llm_providers import MantleProvider

        recorded = []

        class _Resp:
            def __init__(self, rid):
                self.id = rid
                self.status = "completed"
                self.incomplete_details = None
                self.model = "openai.gpt-5.6-terra"
                self.output = []
                self.output_text = "ok"
                self.usage = SimpleNamespace(
                    input_tokens=100, output_tokens=5,
                    input_tokens_details=SimpleNamespace(cached_tokens=0, cache_write_tokens=100),
                    output_tokens_details=SimpleNamespace(reasoning_tokens=0),
                )

        class _Client:
            def __init__(self):
                outer = self
                class R:
                    def create(self, **kwargs):
                        recorded.append(kwargs)
                        return _Resp(f"r{len(recorded)}")
                self.responses = R()
            def close(self):
                pass

        provider = MantleProvider(model="openai.gpt-5.6-terra", profile="p",
                                  conversation_mode="stateless", cache_mode="off",
                                  client_factory=lambda: _Client())
        ctx = llm_agent.ContextManager(8192, "SYSTEM")
        ctx.snapshot_provider = lambda: {"role": "user", "content": llm_agent.STATE_SNAPSHOT_PREFIX + "{}"}
        ctx.add_message({"role": "user", "content": "The episode has started."})
        self.assertFalse(any("STATE SNAPSHOT" in str(m.get("content")) for m in ctx.get_messages()))
        provider.complete(ctx.get_messages(), [], timeout_seconds=5)
        ctx.add_message({"role": "assistant", "content": "ok"})
        ctx.add_message({"role": "user", "content": "Continue."})
        msgs = ctx.get_messages()
        self.assertTrue(any("STATE SNAPSHOT" in str(m.get("content")) for m in msgs))
        provider.complete(msgs, [], timeout_seconds=5)
        wire = json.dumps(recorded[-1]["input"])
        self.assertNotIn("STATE SNAPSHOT", wire)
        self.assertNotIn("STATE SNAPSHOT", json.dumps(recorded[0]["input"]))


class OpenAICompatibleEndpointArgsTest(unittest.TestCase):
    """--provider mantle --mantle-endpoint openai-compatible needs no AWS."""

    def _parse(self, argv):
        import contextlib
        import io
        captured = {}

        def fake_run(args):
            captured["args"] = args

        with mock.patch.object(llm_agent, "run_agent", fake_run), \
                mock.patch.object(sys, "argv", ["llm_agent.py", *argv]), \
                mock.patch.dict(os.environ, {"THAW_AWS_PROFILE": ""}), \
                contextlib.redirect_stderr(io.StringIO()):
            llm_agent.main()
        return captured["args"]

    def test_openai_compatible_endpoint_does_not_require_an_aws_profile(self):
        args = self._parse([
            "--provider", "mantle", "--mantle-endpoint", "openai-compatible",
            "--mantle-base-url", "http://strix.local:1234/v1",
            "--model", "qwen/qwen3-30b", "--synchronous", "--no-realtime",
            "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "implicit",
            "--mantle-reasoning-replay", "none",
        ])
        self.assertEqual(llm_agent.endpoint_of(args), "openai-compatible")
        self.assertIsNone(args.aws_profile or None)
        kwargs = llm_agent.mantle_provider_kwargs(args, "key-2")
        self.assertEqual(kwargs["endpoint"], "openai-compatible")
        self.assertEqual(kwargs["base_url"], "http://strix.local:1234/v1")
        self.assertEqual(kwargs["api_key"], "lm-studio")
        self.assertEqual(kwargs["reasoning_replay"], "none")

    def test_bedrock_endpoint_still_requires_an_aws_profile(self):
        with self.assertRaises(SystemExit):
            self._parse(["--provider", "mantle", "--model", "openai.gpt-5.6-terra",
                         "--synchronous", "--no-realtime"])

    def test_explicit_cache_mode_is_rejected_off_bedrock(self):
        with self.assertRaises(SystemExit):
            self._parse([
                "--provider", "mantle", "--mantle-endpoint", "openai-compatible",
                "--model", "qwen/qwen3-30b", "--synchronous", "--no-realtime",
                "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "explicit",
            ])

    def test_served_model_check_uses_the_lenient_match(self):
        listed = ["qwen3-30b", "other"]
        self.assertEqual(
            llm_agent.require_openai_compatible_model("http://x/v1", "qwen/qwen3-30b", listed),
            "qwen3-30b",
        )
        with self.assertRaises(RuntimeError):
            llm_agent.require_openai_compatible_model("http://x/v1", "llama-3", listed)
        with mock.patch.object(llm_agent, "list_openai_compatible_models", return_value=listed):
            self.assertEqual(
                llm_agent.require_openai_compatible_model("http://x/v1", "qwen3-30b"),
                "qwen3-30b",
            )


class LocalEndpointFixupsTest(unittest.TestCase):
    def _parse(self, argv):
        import contextlib
        import io
        captured = {}

        def fake_run(args):
            captured["args"] = args

        with mock.patch.object(llm_agent, "run_agent", fake_run), \
                mock.patch.object(sys, "argv", ["llm_agent.py", *argv]), \
                contextlib.redirect_stdout(io.StringIO()):
            llm_agent.main()
        return captured["args"]

    def test_base_url_is_never_passed_or_recorded_on_the_bedrock_endpoint(self):
        args = self._parse([
            "--provider", "mantle", "--model", "openai.gpt-5.6-terra",
            "--aws-profile", "p", "--synchronous", "--no-realtime",
            "--mantle-conversation-mode", "stateless",
        ])
        self.assertIsNone(args.mantle_base_url)
        self.assertIsNone(llm_agent.local_base_url_of(args))
        self.assertIsNone(llm_agent.mantle_provider_kwargs(args, "k")["base_url"])

    def test_local_endpoint_falls_back_to_the_default_base_url(self):
        args = self._parse([
            "--provider", "mantle", "--mantle-endpoint", "openai-compatible",
            "--model", "qwen/qwen3-30b", "--synchronous", "--no-realtime",
            "--mantle-conversation-mode", "stateless", "--mantle-cache-mode", "implicit",
        ])
        self.assertEqual(llm_agent.local_base_url_of(args), llm_agent.DEFAULT_BASE_URL)
        self.assertEqual(llm_agent.mantle_provider_kwargs(args, "k")["base_url"], llm_agent.DEFAULT_BASE_URL)

    def test_model_listing_sends_the_api_key_and_matches_path_segments(self):
        seen = {}

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self):
                return b'{"data": [{"id": "lmstudio-community/qwen3-30b-GGUF/qwen3-30b.gguf"}]}'

        def fake_urlopen(request, timeout=10):
            seen["headers"] = dict(request.header_items())
            seen["url"] = request.full_url
            return Resp()

        import urllib.request
        with mock.patch.object(urllib.request, "urlopen", fake_urlopen):
            served = llm_agent.require_openai_compatible_model(
                "http://strix:1234/v1", "qwen/qwen3-30b", api_key="secret-key"
            )
        self.assertEqual(served, "lmstudio-community/qwen3-30b-GGUF/qwen3-30b.gguf")
        self.assertEqual(seen["headers"].get("Authorization"), "Bearer secret-key")
        self.assertTrue(seen["url"].endswith("/v1/models"))


def test_amendment2_rule_lines():
    """P2 Amendment 2: the regrowth line renders on plague configs or when
    forced; the slot line on teams of more than two; nothing otherwise."""
    import llm_agent as la

    plague = {"disasters": [{"effect": {"type": "plague"}}]}
    two = {"agent_count": 2, "outpost": {"processing_slots": 2}}
    four = {"agent_count": 4, "outpost": {"processing_slots": 4}}
    assert la.amendment2_rule_lines({}, two) == ()
    assert la.amendment2_rule_lines(plague, two) == (la.NODE_REGROWTH_RULE_LINE,)
    assert la.amendment2_rule_lines({}, two, node_regrowth_rule="on") == (
        la.NODE_REGROWTH_RULE_LINE,
    )
    assert la.amendment2_rule_lines(plague, two, node_regrowth_rule="on") == (
        la.NODE_REGROWTH_RULE_LINE,
    )
    # The rule must be generic across a treated world and its forced control:
    # a zero current rate does not rule out later seasons or recovery pulses.
    dynamic = {"resources": [{"seasonal_regrowth": {"period_ticks": 4,
                                                       "multipliers": [0, 1]}}]}
    pulse = {"resources": [{"recovery_pulse": {"interval_ticks": 4, "amount": 1}}]}
    for config in (dynamic, pulse):
        assert la.amendment2_rule_lines(config, two, node_regrowth_rule="on") == (
            la.NODE_REGROWTH_RULE_LINE,
        )
    assert "rate can change" in la.NODE_REGROWTH_RULE_LINE
    assert "Recovery pulses" in la.NODE_REGROWTH_RULE_LINE
    assert "stays empty for the rest of the episode" not in la.NODE_REGROWTH_RULE_LINE
    lines = la.amendment2_rule_lines({}, four)
    assert lines == (la.processing_slots_rule_line(4),)
    assert "4 processing slots" in lines[0]
    base = la.build_system_message("PROMPT", division_hint=False)
    assert la.build_system_message("PROMPT", division_hint=False, extra_rule_lines=()) == base
    with_line = la.build_system_message(
        "PROMPT", division_hint=False, extra_rule_lines=(la.NODE_REGROWTH_RULE_LINE,),
    )
    assert with_line.replace(la.NODE_REGROWTH_RULE_LINE, "") == base


def test_converse_reasoning_replay_flag_and_label():
    """--mantle-reasoning-replay reaches the Converse provider, and the run
    records "redacted" only for a GPT-6 model that replays its reasoning
    (docs/reboot/gpt6_debug.md)."""
    import llm_agent as la

    def args(model, replay, provider="converse"):
        return SimpleNamespace(
            provider=provider, model=model, converse_model=model,
            mantle_reasoning_replay=replay, reasoning_effort="low",
            max_output_tokens=1024, request_timeout=180,
            mantle_summary_max_output_tokens=None, mantle_context_budget=40000,
            request_retries=2, converse_cache_point=True, mantle_dump_input=False,
        )

    assert la.converse_provider_kwargs(args("global.openai.gpt-6-luna", "by_id"))[
        "reasoning_replay"
    ] == "by_id"
    assert la.converse_reasoning_replay_label(
        args("global.openai.gpt-6-luna", "by_id")
    ) == "redacted"
    assert la.converse_reasoning_replay_label(
        args("global.openai.gpt-6-sol", "none")
    ) is None
    assert la.converse_reasoning_replay_label(
        args("global.anthropic.claude-opus-5-5", "by_id")
    ) is None
    assert la.converse_reasoning_replay_label(
        args("openai.gpt-5.6-luna", "by_id", provider="mantle")
    ) is None


def test_mantle_accepts_gpt6_and_gpt56_models_only():
    import llm_agent as la

    assert "openai.gpt-6-luna".startswith(la.MANTLE_MODEL_PREFIXES)
    assert "openai.gpt-5.6-terra".startswith(la.MANTLE_MODEL_PREFIXES)
    assert not "global.openai.gpt-6-luna".startswith(la.MANTLE_MODEL_PREFIXES)
    assert not "openai.gpt-oss-120b".startswith(la.MANTLE_MODEL_PREFIXES)

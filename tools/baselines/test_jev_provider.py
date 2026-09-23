"""Offline contract and adversarial tests for the TypeSafe Jev adapter."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from llm_providers import (  # noqa: E402
    JevProvider, ProviderRequestError, Usage, _jev_validate_payload,
)
from openreward.server import (  # noqa: E402
    AdvanceTicksParams, DepositParams, GatherParams, MoveParams, ObserveParams,
    ProcessParams,
)

API_KEY = "test-key-not-real"
OBS = {
    "tick": 216,
    "agent": {
        "id": 1, "zone": 0, "energy": 100.0,
        "location": {"kind": "in_zone", "zone_id": 0},
        "inventory": [
            {"slot": 0, "item": "FuelRod", "quantity": 3, "quality": 0.9},
            {"slot": 1, "item": "CryoCrystal", "quantity": 5, "quality": 0.9},
        ],
        "last_action_outcome": {
            "result": "success", "action_submitted": "Gather",
            "action_executed": "Gather", "is_current": False,
        },
    },
    "available_actions": {
        "can_gather": [{"node_id": 7, "resource_type": "GeothermalOre",
                        "estimated_quantity": 62.76, "estimated_quality": 0.70}],
        "can_process": [{"station_id": 0, "open_slots": 2,
                         "processable_inventory_slots": [1]}],
        "can_deposit": [{"target_id": 0, "target_type": "outpost",
                         "depositable_inventory_slots": [0]}],
        "can_move": True, "can_repel": None,
    },
    "base": {"integrity": 100.0, "subsystems": {
        "thermal": {"buffer": 14.8, "buffer_max": 30.0,
                    "operational": True, "status": "low"},
        "power": {"buffer": 19.5, "buffer_max": 30.0,
                  "operational": True, "status": "ok"},
        "biofilter": {"buffer": 17.6, "buffer_max": 30.0,
                      "operational": True, "status": "ok"},
    }},
    "team": [{"agent_id": 0, "energy": 100.0, "zone": 0,
              "action": "process"}],
    "world": [
        {"zone_id": 0, "resources": []},
        {"zone_id": 1, "resources": [
            {"node_id": 7, "type": "GeothermalOre", "accessible": True}]},
        {"zone_id": 3, "resources": [
            {"node_id": 10, "type": "CryoCrystal", "accessible": True}]},
    ],
}
_PARAMS = {
    "observe": ObserveParams, "advance_ticks": AdvanceTicksParams,
    "move_to": MoveParams, "gather": GatherParams, "process": ProcessParams,
    "deposit": DepositParams,
}


def _tool(name):
    return {"type": "function", "function": {"name": name, "parameters": {}}}


STOPPED_TOOLS = [_tool(n) for n in (
    "observe", "advance_ticks", "wait_for", "move_to", "gather", "process",
    "deposit", "repel", "get_rules",
)]
RUNNING_TOOLS = [_tool(n) for n in (
    "observe", "move_to", "gather", "process", "deposit", "repel", "get_rules",
)]


def _messages_with_obs(obs=OBS):
    return [
        {"role": "system", "content": "You control scientists."},
        {"role": "assistant", "content": "", "tool_calls": []},
        {"role": "tool", "content": json.dumps(obs)},
        {"role": "user", "content": "Continue."},
    ]


class FakeResp:
    def __init__(self, payload, status=200, headers=None):
        self._payload = payload
        self.status_code = status
        self.headers = headers or {"x-typesafe-request-id": "req-123"}
        self.text = json.dumps(payload)

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, choice=None, *, payload=None, models=None, raise_exc=None):
        self.choice = choice
        self.payload = payload
        self.models = list(models or ["jev-1.13.0"])
        self.raise_exc = raise_exc
        self.calls = []

    def post(self, url, headers=None, data=None, timeout=None):
        call = {"url": url, "headers": headers, "data": data, "timeout": timeout}
        self.calls.append(call)
        if self.raise_exc is not None:
            raise self.raise_exc
        if self.payload is not None:
            return FakeResp(self.payload)
        body = json.loads(data)
        labels = list(body["questions"]["action"]["criteria"])
        choice = self.choice(call, labels) if callable(self.choice) else self.choice
        choice = choice or labels[0]
        probabilities = {label: 0.0 for label in labels}
        if choice in probabilities:
            probabilities[choice] = 1.0
        model = self.models[min(len(self.calls) - 1, len(self.models) - 1)]
        return FakeResp({
            "model": model,
            "answers": {"action": {
                "type": "choice", "choice": choice, "confidence": 1.0,
                "probabilities": probabilities,
            }},
            "usage": {"input_tokens": 370, "output_tokens": 54},
        })

    def close(self):
        pass


def _provider(session, **kwargs):
    return JevProvider(api_key=API_KEY, session=session, **kwargs)


def _only_call(response):
    assert len(response.tool_calls) == 1
    call = response.tool_calls[0]
    return call.function.name, json.loads(call.function.arguments)


class JevProviderTest(unittest.TestCase):
    def test_first_turn_bootstraps_without_claiming_a_served_model(self):
        session = FakeSession("gather_n7")
        response = _provider(session).complete(
            [{"role": "user", "content": "no observation"}], STOPPED_TOOLS)
        self.assertEqual(_only_call(response), ("observe", {"agent_id": 0}))
        self.assertIsNone(response.served_model)
        self.assertEqual(response.usage, Usage())
        self.assertEqual(session.calls, [])

    def test_valid_choice_maps_to_one_schema_valid_tool_call(self):
        session = FakeSession("process_s1_st0")
        response = _provider(session).complete(_messages_with_obs(), STOPPED_TOOLS)
        name, args = _only_call(response)
        ProcessParams(**args)
        self.assertEqual((name, args), (
            "process", {"agent_id": 1, "input_slot": 1, "station": 0}))
        self.assertEqual(response.usage, Usage(prompt_tokens=370, completion_tokens=54))
        self.assertEqual(response.served_model, "jev-1.13.0")
        self.assertTrue(response.request_meta["jev_response_valid"])
        self.assertEqual(response.request_meta["jev_requested_model"], "jev-latest")
        self.assertEqual(response.request_meta["jev_served_model"], "jev-1.13.0")

    def test_every_action_mapping_validates_against_real_params(self):
        cases = {
            "gather_n7": ("gather", {"agent_id": 1, "resource_node": 7}),
            "deposit_s0_t0": ("deposit", {"agent_id": 1, "target": 0, "slot": 0}),
            "move_z1": ("move_to", {"agent_id": 1, "target_zone": 1}),
            "observe_a0": ("observe", {"agent_id": 0}),
            "advance_10": ("advance_ticks", {"ticks": 10, "agent_id": 1}),
        }
        for choice, expected in cases.items():
            name, args = _only_call(_provider(FakeSession(choice)).complete(
                _messages_with_obs(), STOPPED_TOOLS))
            self.assertEqual((name, args), expected)
            _PARAMS[name](**args)

    def test_request_state_exposes_route_action_and_item_semantics(self):
        session = FakeSession("gather_n7")
        _provider(session).complete(_messages_with_obs(), STOPPED_TOOLS)
        body = json.loads(session.calls[0]["data"])
        state = json.loads(body["state"])
        scientist = state["scientist"]
        self.assertEqual(scientist["location"]["kind"], "in_zone")
        self.assertEqual(scientist["current_action"]["action_executed"], "Gather")
        self.assertEqual(scientist["inventory"][0]["feeds"], "power")
        criteria = body["questions"]["action"]["criteria"]
        self.assertIn("CryoCrystal -> FuelRod", criteria["process_s1_st0"])
        self.assertIn("feeds power", criteria["deposit_s0_t0"])

    def test_unoffered_choice_fails_closed(self):
        with self.assertRaisesRegex(ProviderRequestError, "not an offered action"):
            _provider(FakeSession("nonexistent")).complete(
                _messages_with_obs(), STOPPED_TOOLS)

    def test_invalid_choice_answer_confidence_and_usage_fail_closed(self):
        invalid_payloads = [
            {"model": "jev-1", "answers": {"action": {"type": "score"}},
             "usage": {}},
            {"model": "jev-1", "answers": {"action": {
                "type": "choice", "choice": "process_s1_st0", "confidence": 1.0,
                "probabilities": {"process_s1_st0": 1.0}}}},
            {"model": "jev-1", "answers": {"action": {
                "type": "choice", "choice": "process_s1_st0", "confidence": 1.2,
                "probabilities": {"process_s1_st0": 1.0}}},
             "usage": {"input_tokens": 1, "output_tokens": 1}},
        ]
        for payload in invalid_payloads:
            with self.assertRaises(ProviderRequestError):
                _provider(FakeSession(payload=payload)).complete(
                    _messages_with_obs(), STOPPED_TOOLS)

    def test_missing_probability_for_any_offered_action_fails_closed(self):
        payload = {
            "model": "jev-1", "answers": {"action": {
                "type": "choice", "choice": "process_s1_st0", "confidence": 1.0,
                "probabilities": {"process_s1_st0": 1.0}}},
            "usage": {"input_tokens": 1, "output_tokens": 1},
        }
        with self.assertRaisesRegex(ProviderRequestError, "cover exactly"):
            _provider(FakeSession(payload=payload)).complete(
                _messages_with_obs(), STOPPED_TOOLS)

    def test_non_argmax_choice_is_executed_and_exposed_as_anomaly(self):
        def payload(choice_probability, other_probability):
            return {
                "model": "jev-1", "answers": {"action": {
                    "type": "choice", "choice": "a", "confidence": 0.5,
                    "probabilities": {"a": choice_probability, "b": other_probability},
                }},
                "usage": {"input_tokens": 1, "output_tokens": 1},
            }
        choice, *_ = _jev_validate_payload(payload(0.49, 0.51), ["a", "b"])
        self.assertEqual(choice, "a")

        class NonArgmaxSession(FakeSession):
            def post(self, url, headers=None, data=None, timeout=None):
                body = json.loads(data)
                labels = list(body["questions"]["action"]["criteria"])
                probabilities = {label: 0.0 for label in labels}
                probabilities[labels[0]] = 0.49
                probabilities[labels[1]] = 0.51
                return FakeResp({
                    "model": "jev-1.13.0",
                    "answers": {"action": {
                        "type": "choice", "choice": labels[0], "confidence": 0.5,
                        "probabilities": probabilities,
                    }},
                    "usage": {"input_tokens": 1, "output_tokens": 1},
                })

        provider = _provider(NonArgmaxSession())
        response = provider.complete(_messages_with_obs(), STOPPED_TOOLS)
        self.assertAlmostEqual(
            response.request_meta["jev_choice_argmax_delta"], 0.02
        )
        self.assertFalse(response.request_meta["jev_choice_matches_argmax"])

    def test_returned_model_version_must_remain_exactly_stable(self):
        provider = _provider(FakeSession(
            "gather_n7", models=["jev-1.13.0", "jev-1.14.0"]))
        provider.complete(_messages_with_obs(), STOPPED_TOOLS)
        with self.assertRaisesRegex(ProviderRequestError, "model changed"):
            provider.complete(_messages_with_obs(), STOPPED_TOOLS)

    def test_action_limit_refuses_to_drop_legal_actions(self):
        with self.assertRaisesRegex(ProviderRequestError, "refusing to drop"):
            _provider(FakeSession("process_s1_st0"), max_options=2).complete(
                _messages_with_obs(), STOPPED_TOOLS)

    def test_on_route_move_is_hidden_unless_retarget_ablation_enabled(self):
        routed = copy.deepcopy(OBS)
        routed["agent"]["location"] = {
            "kind": "on_route", "route_id": 4, "progress": 0.4,
            "heading_to_zone": 1, "commanded_target_zone": 3,
        }
        routed["available_actions"].update({
            "can_gather": [], "can_process": [], "can_deposit": []})
        session = FakeSession("wait_a1")
        _provider(session).complete(_messages_with_obs(routed), STOPPED_TOOLS)
        labels = json.loads(session.calls[0]["data"])["questions"]["action"]["criteria"]
        self.assertFalse(any(label.startswith("move_") for label in labels))

        session2 = FakeSession("wait_a1")
        _provider(
            session2, route_retarget_mode="legacy-running"
        ).complete(
            _messages_with_obs(routed), STOPPED_TOOLS)
        labels2 = json.loads(session2.calls[0]["data"])["questions"]["action"]["criteria"]
        self.assertFalse(any(label.startswith("move_") for label in labels2))

        session3 = FakeSession("move_z1")
        response = _provider(
            session3, route_retarget_mode="legacy-running"
        ).complete(_messages_with_obs(routed), RUNNING_TOOLS)
        self.assertEqual(_only_call(response)[0], "move_to")
        self.assertTrue(response.request_meta["jev_move_retarget"])

    def test_repeated_observe_is_never_rewritten_by_a_stall_guard(self):
        provider = _provider(FakeSession("observe_a0"))
        for _ in range(5):
            response = provider.complete(_messages_with_obs(), STOPPED_TOOLS)
            self.assertEqual(_only_call(response)[0], "observe")
            self.assertNotIn("stallguard", response.content)

    def test_transport_and_http_errors_fail_closed(self):
        with self.assertRaises(ProviderRequestError):
            _provider(FakeSession(raise_exc=ConnectionError("boom"))).complete(
                _messages_with_obs(), STOPPED_TOOLS)
        response = FakeResp({"error": "bad"}, status=429)
        session = FakeSession()
        session.post = lambda *args, **kwargs: response
        with self.assertRaises(ProviderRequestError):
            _provider(session).complete(_messages_with_obs(), STOPPED_TOOLS)

    def test_missing_api_key_and_invalid_limit_raise(self):
        import os
        saved = os.environ.pop("TYPESAFE_API_KEY", None)
        try:
            with self.assertRaises(ProviderRequestError):
                JevProvider(session=FakeSession())
        finally:
            if saved is not None:
                os.environ["TYPESAFE_API_KEY"] = saved
        with self.assertRaises(ProviderRequestError):
            _provider(FakeSession(), max_options=0)

    def test_offline_adapter_controls_need_no_key_or_http_session(self):
        first = JevProvider(policy="first")
        response = first.complete(_messages_with_obs(), STOPPED_TOOLS)
        self.assertEqual(_only_call(response)[0], "process")
        self.assertEqual(response.request_meta["jev_policy"], "first")
        uniform_a = JevProvider(policy="uniform", policy_seed=7)
        uniform_b = JevProvider(policy="uniform", policy_seed=7)
        self.assertEqual(
            _only_call(uniform_a.complete(_messages_with_obs(), STOPPED_TOOLS)),
            _only_call(uniform_b.complete(_messages_with_obs(), STOPPED_TOOLS)),
        )

    def test_clock_actions_only_appear_when_available(self):
        stopped = FakeSession("advance_10")
        _provider(stopped).complete(_messages_with_obs(), STOPPED_TOOLS)
        stopped_labels = json.loads(stopped.calls[0]["data"])["questions"]["action"]["criteria"]
        self.assertIn("advance_10", stopped_labels)
        running = FakeSession("gather_n7")
        _provider(running).complete(_messages_with_obs(), RUNNING_TOOLS)
        running_labels = json.loads(running.calls[0]["data"])["questions"]["action"]["criteria"]
        self.assertFalse(any(label.startswith(("advance_", "wait_"))
                             for label in running_labels))


if __name__ == "__main__":
    unittest.main()

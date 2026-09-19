"""Exact-adherence model adapter for planner-guided DP replay."""

from __future__ import annotations

import json
import math
import time
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

from llm_providers import MantleProvider, ProviderRequestError, ProviderResponse

SYSTEM_INSTRUCTION = (
    "You are a deterministic dispatch adapter. The planner has already selected "
    "one command. Emit exactly one call to the provided function, reproducing "
    "REQUIRED_ARGUMENTS exactly. Do not explain, omit, add, or change fields."
)


class DuplicateKeyError(ValueError):
    """Raised when model-produced JSON contains duplicate object keys."""


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-finite JSON number: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKeyError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_arguments(raw: str) -> dict[str, Any]:
    value = json.loads(
        raw,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
        parse_float=Decimal,
        parse_int=Decimal,
    )
    if not isinstance(value, dict):
        raise ValueError("tool arguments must be a JSON object")
    return value


def canonicalize(value: Any) -> Any:
    if value is None:
        return ("null",)
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, str):
        return ("string", value)
    if isinstance(value, int):
        return ("number", Decimal(value))
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("non-finite numeric argument")
        return ("number", Decimal(str(value)))
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("non-finite decimal argument")
        return ("number", value)
    if isinstance(value, list):
        return ("list", tuple(canonicalize(item) for item in value))
    if isinstance(value, dict):
        return (
            "object",
            tuple(
                (key, canonicalize(value[key]))
                for key in sorted(value)
            ),
        )
    raise TypeError(f"unsupported argument type: {type(value).__name__}")


def arguments_match(expected: dict[str, Any], emitted_raw: str) -> tuple[bool, Any]:
    try:
        emitted = parse_arguments(emitted_raw)
        return canonicalize(expected) == canonicalize(emitted), emitted
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        return False, {"parse_error": f"{type(exc).__name__}: {exc}"}


def exact_schema(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return {
            "type": "object",
            "properties": {
                key: exact_schema(item) for key, item in value.items()
            },
            "required": list(value),
            "additionalProperties": False,
        }
    if isinstance(value, list):
        return {
            "type": "array",
            "prefixItems": [exact_schema(item) for item in value],
            "minItems": len(value),
            "maxItems": len(value),
        }
    return {"enum": [value]}


def guidance_tool(action_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": action_name,
            "description": "Emit the planner-selected action exactly.",
            "parameters": exact_schema(arguments),
        },
    }


def expected_action_arguments(
    agent_id: int,
    action_name: str,
    params: Any,
) -> dict[str, Any]:
    if action_name == "move_to":
        return {
            "agent_id": agent_id,
            "target_x": params.target_x,
            "target_y": params.target_y,
        }
    if action_name == "gather":
        return {"agent_id": agent_id, "resource_node": params.resource_node}
    if action_name == "process":
        return {
            "agent_id": agent_id,
            "input_slot": params.input_slot,
            "station": params.station,
            "building_material": False,
        }
    if action_name == "deposit":
        return {
            "agent_id": agent_id,
            "target": params.target,
            "slot": params.slot,
        }
    raise ValueError(f"unsupported guided action: {action_name}")


@dataclass(frozen=True)
class GuidanceDecision:
    status: str
    expected_action: str
    expected_arguments: dict[str, Any]
    emitted_action: str | None
    emitted_arguments: Any
    adherence: bool
    inference_wall_ms: float
    prompt_tokens: int
    completion_tokens: int
    reasoning_tokens: int
    provider_response_id: str | None
    response_content: str
    response_reasoning: str
    request_retries: int
    conversation_reset: bool
    fresh_request: bool
    previous_response_id_sent: bool
    error: str | None = None


class GuidedMantleAdapter:
    """Authorize one resolved planner action with one fresh Mantle request."""

    def __init__(
        self,
        log_path: Path,
        *,
        model: str = "openai.gpt-5.6-terra",
        profile: str | None = None,
        region: str = "us-east-2",
        provider_factory: Callable[[], MantleProvider] | None = None,
    ):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log = self.log_path.open("w")
        self.model = model
        self.profile = profile
        self.region = region
        self.provider_factory = provider_factory

    def close(self) -> None:
        self._log.close()

    def _provider(self) -> MantleProvider:
        if self.provider_factory is not None:
            return self.provider_factory()
        return MantleProvider(
            model=self.model,
            profile=self.profile,
            region=self.region,
            effort="low",
            max_output_tokens=256,
            timeout_seconds=180.0,
            reset_interval=1,
            tool_choice="required",
        )

    def authorize(
        self,
        *,
        action_name: str,
        arguments: dict[str, Any],
        tick_before: int,
        step: int,
        agent_id: int,
    ) -> GuidanceDecision:
        required = {
            "REQUIRED_ACTION": {
                "arguments": arguments,
                "function": action_name,
            }
        }
        messages = [
            {"role": "system", "content": SYSTEM_INSTRUCTION},
            {
                "role": "user",
                "content": json.dumps(
                    required, sort_keys=True, separators=(",", ":")
                ),
            },
        ]
        started = time.monotonic()
        response: ProviderResponse | None = None
        error = None
        provider = self._provider()
        try:
            response = provider.complete(
                messages,
                [guidance_tool(action_name, arguments)],
            )
        except ProviderRequestError as exc:
            error = f"{type(exc).__name__}: {exc}"
        elapsed_ms = round((time.monotonic() - started) * 1000, 3)
        previous_response_id_sent = getattr(
            provider, "last_previous_response_id_sent", None
        )
        conversation_reset = getattr(
            provider, "last_conversation_reset", None
        )
        if response is not None:
            previous_response_id_sent = response.previous_response_id_sent
            conversation_reset = response.conversation_reset
        if previous_response_id_sent is None:
            previous_response_id_sent = False
        if conversation_reset is None:
            conversation_reset = False

        emitted_action = None
        emitted_arguments: Any = None
        adherence = False
        status = "provider_failure" if error else "planner_adherence_failure"
        if response is not None and len(response.tool_calls) == 1:
            call = response.tool_calls[0]
            emitted_action = call.function.name
            matches, emitted_arguments = arguments_match(
                arguments, call.function.arguments
            )
            adherence = (
                emitted_action == action_name
                and matches
                and not (response.content or "").strip()
                and not (response.reasoning or "").strip()
                and not previous_response_id_sent
                and not conversation_reset
            )
            if adherence:
                status = "adherent"
        elif response is not None:
            emitted_arguments = {
                "tool_call_count": len(response.tool_calls),
                "content": response.content,
            }

        usage = response.usage if response is not None else None
        decision = GuidanceDecision(
            status=status,
            expected_action=action_name,
            expected_arguments=arguments,
            emitted_action=emitted_action,
            emitted_arguments=emitted_arguments,
            adherence=adherence,
            inference_wall_ms=elapsed_ms,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            reasoning_tokens=usage.reasoning_tokens if usage else 0,
            provider_response_id=(
                response.provider_response_id if response is not None else None
            ),
            response_content=response.content if response is not None else "",
            response_reasoning=response.reasoning if response is not None else "",
            request_retries=0,
            conversation_reset=conversation_reset,
            fresh_request=not previous_response_id_sent,
            previous_response_id_sent=previous_response_id_sent,
            error=error,
        )
        return decision

    def record(
        self,
        *,
        decision: GuidanceDecision,
        step: int,
        agent_id: int,
        tick_after: int,
        tick_before: int,
    ) -> None:
        self._log.write(
            json.dumps(
                {
                    "event": "planner_guidance",
                    "step": step,
                    "agent_id": agent_id,
                    "tick_before_inference": tick_before,
                    "tick_after_inference": tick_after,
                    "ticks_consumed": max(0, tick_after - tick_before),
                    **asdict(decision),
                },
                sort_keys=True,
                default=str,
            )
            + "\n"
        )
        self._log.flush()

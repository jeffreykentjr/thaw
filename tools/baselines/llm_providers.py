"""Model-provider adapters for the Thaw LLM baseline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable

MANTLE_BASE_URL = "https://bedrock-mantle.{region}.api.aws/openai/v1"


class ProviderRequestError(RuntimeError):
    """A request reached the model provider but failed before a response."""


@dataclass(frozen=True)
class Usage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0


@dataclass(frozen=True)
class FunctionCall:
    name: str
    arguments: str


@dataclass(frozen=True)
class ToolCall:
    id: str
    function: FunctionCall


@dataclass(frozen=True)
class ProviderResponse:
    content: str
    tool_calls: list[ToolCall]
    usage: Usage
    provider_response_id: str | None = None
    reasoning: str = ""
    conversation_reset: bool = False
    previous_response_id_sent: bool = False
    served_model: str | None = None
    output_status: str = "completed"
    incomplete_reason: str | None = None
    max_output_tokens: int | None = None
    checkpoint_input: str | None = None


def make_mantle_client(
    region: str,
    profile: str,
    *,
    timeout_seconds: float,
) -> Any:
    """Mint a fresh bearer and construct a no-retry Mantle client."""

    import boto3
    from aws_bedrock_token_generator import provide_token
    from openai import OpenAI

    session = boto3.Session(profile_name=profile)

    class _SessionCredentials:
        def load(self) -> Any:
            return session.get_credentials()

    return OpenAI(
        base_url=MANTLE_BASE_URL.format(region=region),
        api_key=provide_token(
            region=region,
            aws_credentials_provider=_SessionCredentials(),
        ),
        max_retries=0,
        timeout=timeout_seconds,
    )


def responses_tools(chat_tools: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convert Chat Completions function tools to Responses API tools."""

    converted = []
    for tool in chat_tools:
        if tool.get("type") != "function" or not isinstance(tool.get("function"), dict):
            raise ValueError(f"unsupported tool schema: {tool!r}")
        function = tool["function"]
        converted.append(
            {
                "type": "function",
                "name": function["name"],
                "description": function.get("description", ""),
                "parameters": function.get(
                    "parameters",
                    {"type": "object", "properties": {}},
                ),
            }
        )
    return converted


def _get(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _reasoning_text(response: Any) -> str:
    parts = []
    for item in _get(response, "output", []) or []:
        if _get(item, "type") != "reasoning":
            continue
        for summary in _get(item, "summary", []) or []:
            text = _get(summary, "text")
            if text:
                parts.append(str(text))
    return "\n".join(parts)


class LmStudioProvider:
    name = "lm-studio"

    def __init__(self, client: Any, model: str):
        self.client = client
        self.model = model

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                timeout=timeout_seconds,
            )
        except (TimeoutError, OSError) as exc:
            raise ProviderRequestError(str(exc)) from exc
        except Exception as exc:
            try:
                from openai import APIError
            except ImportError:
                APIError = ()  # type: ignore[assignment]
            if APIError and isinstance(exc, APIError):
                raise ProviderRequestError(str(exc)) from exc
            raise
        message = response.choices[0].message
        calls = [
            ToolCall(
                id=call.id,
                function=FunctionCall(
                    name=call.function.name,
                    arguments=call.function.arguments,
                ),
            )
            for call in (message.tool_calls or [])
        ]
        raw_usage = response.usage
        usage = Usage(
            prompt_tokens=int(_get(raw_usage, "prompt_tokens", 0) or 0),
            completion_tokens=int(_get(raw_usage, "completion_tokens", 0) or 0),
        )
        return ProviderResponse(
            content=message.content or "",
            tool_calls=calls,
            usage=usage,
            provider_response_id=_get(response, "id"),
            served_model=_get(response, "model"),
        )

    def record_tool_output(self, call_id: str, output: str) -> None:
        del call_id, output


class MantleProvider:
    name = "mantle"

    def __init__(
        self,
        *,
        model: str,
        profile: str,
        region: str = "us-east-2",
        effort: str = "low",
        max_output_tokens: int = 512,
        timeout_seconds: float = 180.0,
        reset_interval: int = 8,
        tool_choice: str = "auto",
        client_factory: Callable[[], Any] | None = None,
    ):
        self.model = model
        self.profile = profile
        self.region = region
        self.effort = effort
        self.max_output_tokens = max_output_tokens
        self.timeout_seconds = timeout_seconds
        self.reset_interval = max(1, int(reset_interval))
        self.tool_choice = tool_choice
        self._client_factory = client_factory
        self._previous_response_id: str | None = None
        self._pending_outputs: list[dict[str, str]] = []
        self._instructions: str | None = None
        self._turns_since_reset = 0
        self._reset_next = False
        self.last_previous_response_id_sent: bool | None = None
        self.last_conversation_reset: bool | None = None

    def _client(self) -> Any:
        if self._client_factory is not None:
            return self._client_factory()
        return make_mantle_client(
            self.region,
            self.profile,
            timeout_seconds=self.timeout_seconds,
        )

    def record_tool_output(self, call_id: str, output: str) -> None:
        self._pending_outputs.append(
            {
                "type": "function_call_output",
                "call_id": call_id,
                "output": output,
            }
        )

    @staticmethod
    def _last_user_text(messages: list[dict[str, Any]]) -> str:
        for message in reversed(messages):
            if message.get("role") == "user":
                return str(message.get("content") or "")
        return ""

    def _initial_input(self, messages: list[dict[str, Any]]) -> list[dict[str, str]]:
        system_parts = [
            str(message.get("content") or "")
            for message in messages
            if message.get("role") == "system"
        ]
        self._instructions = "\n\n".join(part for part in system_parts if part)
        user_parts = [
            {
                "role": "user",
                "content": str(message.get("content") or ""),
            }
            for message in messages
            if message.get("role") == "user"
        ]
        return user_parts or [{"role": "user", "content": "Choose one tool call."}]

    def _continuation_input(
        self,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, str]]:
        items = list(self._pending_outputs)
        user_text = self._last_user_text(messages)
        if user_text:
            items.append({"role": "user", "content": user_text})
        if not items:
            items.append({"role": "user", "content": "Choose one tool call."})
        return items

    def _checkpoint_input(
        self,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, str]]:
        summary = ""
        for message in messages:
            content = str(message.get("content") or "")
            if message.get("role") == "user" and content.startswith("ACTION HISTORY"):
                summary = content
                break
        outputs = "\n\n".join(
            f"LAST TOOL RESULT:\n{item['output']}" for item in self._pending_outputs
        )
        last_user = self._last_user_text(messages)
        content = "\n\n".join(
            part
            for part in (
                "Conversation checkpoint. Continue controlling the same episode.",
                summary,
                outputs,
                last_user,
            )
            if part
        )
        return [{"role": "user", "content": content}]

    def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        timeout_seconds: float | None = None,
        max_output_tokens: int | None = None,
    ) -> ProviderResponse:
        reset_used = self._reset_next
        previous_response_id_sent = (
            self._previous_response_id is not None and not reset_used
        )
        self.last_previous_response_id_sent = previous_response_id_sent
        self.last_conversation_reset = reset_used
        if reset_used:
            input_items = self._checkpoint_input(messages)
        elif self._previous_response_id is None:
            input_items = self._initial_input(messages)
        else:
            input_items = self._continuation_input(messages)

        output_limit = int(max_output_tokens or self.max_output_tokens)
        kwargs: dict[str, Any] = {
            "model": self.model,
            "input": input_items,
            "tools": responses_tools(tools),
            "tool_choice": self.tool_choice,
            "parallel_tool_calls": False,
            "reasoning": {"effort": self.effort, "summary": "auto"},
            "max_output_tokens": output_limit,
        }
        if self._instructions:
            kwargs["instructions"] = self._instructions
        if self._previous_response_id is not None and not reset_used:
            kwargs["previous_response_id"] = self._previous_response_id
        if timeout_seconds is not None:
            kwargs["timeout"] = timeout_seconds

        client = self._client()
        try:
            try:
                response = client.responses.create(**kwargs)
            except (TimeoutError, OSError) as exc:
                raise ProviderRequestError(str(exc)) from exc
            except Exception as exc:
                try:
                    from openai import APIError
                except ImportError:
                    APIError = ()  # type: ignore[assignment]
                if APIError and isinstance(exc, APIError):
                    raise ProviderRequestError(str(exc)) from exc
                raise
        finally:
            close = getattr(client, "close", None)
            if callable(close):
                close()
        calls = [
            ToolCall(
                id=str(_get(item, "call_id")),
                function=FunctionCall(
                    name=str(_get(item, "name")),
                    arguments=str(_get(item, "arguments") or "{}"),
                ),
            )
            for item in (_get(response, "output", []) or [])
            if _get(item, "type") == "function_call"
        ]
        raw_usage = _get(response, "usage")
        output_details = _get(raw_usage, "output_tokens_details")
        usage = Usage(
            prompt_tokens=int(_get(raw_usage, "input_tokens", 0) or 0),
            completion_tokens=int(_get(raw_usage, "output_tokens", 0) or 0),
            reasoning_tokens=int(_get(output_details, "reasoning_tokens", 0) or 0),
        )
        status = str(_get(response, "status") or "completed")
        incomplete_details = _get(response, "incomplete_details")
        incomplete_reason = _get(incomplete_details, "reason")
        response_id = _get(response, "id")
        # An output-cap retry is the same gameplay turn. Do not consume the
        # pending tool output or advance/reset the conversation chain until a
        # complete response is obtained (#250).
        if status != "incomplete":
            self._previous_response_id = str(response_id) if response_id else None
            self._pending_outputs.clear()
            if reset_used:
                self._turns_since_reset = 0
                self._reset_next = False
            self._turns_since_reset += 1
            if self._turns_since_reset >= self.reset_interval:
                self._reset_next = True
        return ProviderResponse(
            content=str(_get(response, "output_text") or ""),
            tool_calls=calls,
            usage=usage,
            provider_response_id=(str(response_id) if response_id else None),
            reasoning=_reasoning_text(response),
            conversation_reset=reset_used,
            previous_response_id_sent=previous_response_id_sent,
            served_model=_get(response, "model"),
            output_status=status,
            incomplete_reason=(
                str(incomplete_reason) if incomplete_reason is not None else None
            ),
            max_output_tokens=output_limit,
            checkpoint_input=(
                json.dumps(input_items, sort_keys=True) if reset_used else None
            ),
        )

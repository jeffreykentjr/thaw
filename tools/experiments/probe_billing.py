#!/usr/bin/env python3
"""Billing-truth probe against the Bedrock Mantle Responses API (paid).

Answers, per model, the questions every cost figure in
docs/experiments/cost_reduction_options.md depends on:

  E1  stateless, identical request twice under implicit (default) caching:
      does usage.input_tokens_details report cached_tokens on the repeat,
      and cache_write_tokens on the first call?
  E2  E1 with explicit breakpoints and a prompt_cache_key.
  E3  chained: instructions + previous_response_id with a tiny delta. Does
      cached_tokens appear, and does input_tokens re-include the
      instructions on every chained turn (the W3 re-billing inference)?
  E4  instructions= versus a developer message at input[0]: are the billed
      input_tokens identical (design risk R1)?
  E5  a three-turn tool loop replaying the response output items (reasoning
      items by id) in a stateless input array, then the encrypted fallback
      (store=false, include reasoning.encrypted_content) (design risk R2);
      plus a message-replay variant: turn 1 forces a text-only assistant
      message (tool_choice none), turn 2 replays that message item verbatim
      with a follow-up user message and tool_choice auto, so replaying a
      message item (with whatever annotations/status fields the service
      returns) is exercised against Mantle, not only reasoning and
      function_call items.

Every call records the raw usage object, wall latency, response id and
status; a failed call is recorded as the experiment's result rather than
aborting the probe. Cost is bounded by --max-calls (default 60) and the
static text is about 3k tokens, so a full run is on the order of USD 1.

This script spends money. Run it deliberately:

    python tools/experiments/probe_billing.py --dry-run
    python tools/experiments/probe_billing.py --out-json probe.json --out-md probe.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.baselines.llm_providers import make_mantle_client  # noqa: E402

DEFAULT_MODELS = ("openai.gpt-5.6-terra", "openai.gpt-5.6-luna")
DEFAULT_PROFILE = os.environ.get("THAW_AWS_PROFILE", "bedrock")
DEFAULT_REGION = os.environ.get("THAW_AWS_REGION", "us-east-2")
DEFAULT_MAX_CALLS = 60
STATIC_SOURCES = ("docs/rulebook.md", "README.md")
STATIC_TARGET_CHARS = 12000  # about 3k tokens at ~4 chars/token
TOOLS = [
    {
        "type": "function",
        "name": "observe",
        "description": "Return the current observation for one agent.",
        "parameters": {
            "type": "object",
            "properties": {"agent_id": {"type": "integer"}},
            "required": ["agent_id"],
        },
    },
    {
        "type": "function",
        "name": "gather",
        "description": "Start gathering at the agent's current node.",
        "parameters": {
            "type": "object",
            "properties": {"agent_id": {"type": "integer"}},
            "required": ["agent_id"],
        },
    },
]
PROBE_INSTRUCTION = (
    "You are a probe. When asked to act, call the observe tool for agent 0 "
    "and nothing else. When asked a question, answer in one short sentence."
)


def static_text() -> str:
    """A fixed, repo-derived block of about 3k tokens. Deterministic so every
    experiment shares one prefix."""
    parts = [PROBE_INSTRUCTION, ""]
    for rel in STATIC_SOURCES:
        path = ROOT / rel
        if path.is_file():
            parts.append(f"REFERENCE ({rel}):")
            parts.append(path.read_text(errors="replace"))
    text = "\n".join(parts)
    if len(text) < STATIC_TARGET_CHARS:
        text = text + ("\n" + text) * (STATIC_TARGET_CHARS // max(1, len(text)))
    return text[:STATIC_TARGET_CHARS]


def _to_plain(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {k: _to_plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_plain(v) for v in value]
    dump = getattr(value, "model_dump", None)
    if callable(dump):
        return dump(exclude_none=True, mode="json")
    if hasattr(value, "__dict__"):
        return {k: _to_plain(v) for k, v in vars(value).items()}
    return str(value)


def usage_summary(usage: Any) -> dict:
    plain = _to_plain(usage) or {}
    details = plain.get("input_tokens_details") or {}
    return {
        "input_tokens": plain.get("input_tokens"),
        "output_tokens": plain.get("output_tokens"),
        "cached_tokens": details.get("cached_tokens"),
        "cache_write_tokens": details.get("cache_write_tokens"),
        "raw": plain,
    }


class Probe:
    def __init__(self, *, client_factory, max_calls: int, dry_run: bool):
        self._client_factory = client_factory
        self._client = None
        self.max_calls = max_calls
        self.dry_run = dry_run
        self.calls: list[dict] = []

    def client(self):
        if self._client is None:
            self._client = self._client_factory()
        return self._client

    def call(self, experiment: str, label: str, **kwargs) -> dict:
        record: dict[str, Any] = {
            "experiment": experiment, "label": label,
            "request": {
                k: (v if k not in {"input", "instructions"} else _digest(v))
                for k, v in kwargs.items()
            },
        }
        if len(self.calls) >= self.max_calls:
            record["skipped"] = f"max_calls {self.max_calls} reached"
            self.calls.append(record)
            return record
        if self.dry_run:
            record["dry_run"] = True
            self.calls.append(record)
            return record
        started = time.monotonic()
        try:
            response = self.client().responses.create(**kwargs)
            record["latency_ms"] = (time.monotonic() - started) * 1000.0
            record["response_id"] = getattr(response, "id", None)
            record["status"] = getattr(response, "status", None)
            record["usage"] = usage_summary(getattr(response, "usage", None))
            record["output"] = _to_plain(getattr(response, "output", None))
            record["output_text"] = getattr(response, "output_text", None)
        except Exception as exc:  # noqa: BLE001 - every failure is a result
            record["latency_ms"] = (time.monotonic() - started) * 1000.0
            record["error"] = f"{type(exc).__name__}: {exc}"
        self.calls.append(record)
        return record


def _digest(value: Any) -> dict:
    text = json.dumps(_to_plain(value), sort_keys=True, ensure_ascii=False)
    return {"sha256": hashlib.sha256(text.encode()).hexdigest(), "chars": len(text)}


def base_kwargs(model: str) -> dict:
    return {
        "model": model,
        "tools": TOOLS,
        "tool_choice": "auto",
        "parallel_tool_calls": False,
        "reasoning": {"effort": "low", "summary": "auto"},
        "max_output_tokens": 64,
    }


def dev_message(text: str, breakpoint: bool = False) -> dict:
    block: dict[str, Any] = {"type": "input_text", "text": text}
    if breakpoint:
        block["prompt_cache_breakpoint"] = {"mode": "explicit"}
    return {"role": "developer", "content": [block]}


def user_message(text: str, breakpoint: bool = False) -> dict:
    block: dict[str, Any] = {"type": "input_text", "text": text}
    if breakpoint:
        block["prompt_cache_breakpoint"] = {"mode": "explicit"}
    return {"role": "user", "content": [block]}


def run_e1(probe: Probe, model: str, static: str) -> None:
    kwargs = base_kwargs(model)
    kwargs["input"] = [dev_message(static), user_message("Answer: what is the objective?")]
    kwargs["store"] = True
    probe.call("E1", f"{model}:stateless_first", **kwargs)
    probe.call("E1", f"{model}:stateless_repeat", **kwargs)


def run_e2(probe: Probe, model: str, static: str) -> None:
    kwargs = base_kwargs(model)
    kwargs["input"] = [
        dev_message(static, breakpoint=True),
        user_message("Answer: what is the objective?", breakpoint=True),
    ]
    kwargs["store"] = True
    kwargs["prompt_cache_key"] = f"thaw-probe:{model}:e2"
    kwargs["extra_body"] = {"prompt_cache_options": {"mode": "explicit", "ttl": "30m"}}
    probe.call("E2", f"{model}:explicit_first", **kwargs)
    probe.call("E2", f"{model}:explicit_repeat", **kwargs)
    # A second user text after the same developer block: only the tail
    # should be uncached.
    kwargs2 = dict(kwargs)
    kwargs2["input"] = [
        dev_message(static, breakpoint=True),
        user_message("Answer: name one resource type.", breakpoint=True),
    ]
    probe.call("E2", f"{model}:explicit_new_tail", **kwargs2)


def run_e3(probe: Probe, model: str, static: str) -> None:
    kwargs = base_kwargs(model)
    kwargs["instructions"] = static
    kwargs["input"] = [{"role": "user", "content": "Please act."}]
    first = probe.call("E3", f"{model}:chained_turn1", **kwargs)
    previous = first.get("response_id")
    if not previous:
        return
    for turn in (2, 3):
        outputs = [
            item for item in (first.get("output") or [])
            if isinstance(item, dict) and item.get("type") == "function_call"
        ]
        delta: list[dict] = [
            {"type": "function_call_output", "call_id": item.get("call_id"),
             "output": json.dumps({"tick": turn, "note": "probe observation"})}
            for item in outputs
        ]
        delta.append({"role": "user", "content": "Please act."})
        chained = base_kwargs(model)
        chained["instructions"] = static
        chained["input"] = delta
        chained["previous_response_id"] = previous
        record = probe.call("E3", f"{model}:chained_turn{turn}", **chained)
        previous = record.get("response_id") or previous
        first = record


def run_e4(probe: Probe, model: str, static: str) -> None:
    via_instructions = base_kwargs(model)
    via_instructions["instructions"] = static
    via_instructions["input"] = [{"role": "user", "content": "Answer: what is the objective?"}]
    via_instructions["store"] = False
    probe.call("E4", f"{model}:instructions_param", **via_instructions)
    via_developer = base_kwargs(model)
    via_developer["input"] = [
        dev_message(static), user_message("Answer: what is the objective?"),
    ]
    via_developer["store"] = False
    probe.call("E4", f"{model}:developer_message", **via_developer)


def run_e5(probe: Probe, model: str, static: str, *, encrypted: bool) -> None:
    label = "encrypted" if encrypted else "by_id"
    history: list[dict] = [dev_message(static), user_message("Please act.")]
    for turn in range(1, 4):
        kwargs = base_kwargs(model)
        kwargs["input"] = list(history)
        kwargs["prompt_cache_key"] = f"thaw-probe:{model}:e5:{label}"
        if encrypted:
            kwargs["store"] = False
            kwargs["include"] = ["reasoning.encrypted_content"]
        else:
            kwargs["store"] = True
        record = probe.call("E5", f"{model}:{label}_turn{turn}", **kwargs)
        output = record.get("output")
        if not isinstance(output, list):
            return
        history.extend(item for item in output if isinstance(item, dict))
        for item in output:
            if isinstance(item, dict) and item.get("type") == "function_call":
                history.append({
                    "type": "function_call_output", "call_id": item.get("call_id"),
                    "output": json.dumps({"tick": turn * 10, "note": "probe observation"}),
                })
        history.append(user_message("Please act."))


def run_e5_message_replay(probe: Probe, model: str, static: str) -> None:
    """Replay a text-only assistant message item across a stateless turn."""
    history: list[dict] = [
        dev_message(static),
        user_message("Answer in one short sentence: what is the objective?"),
    ]
    turn1 = base_kwargs(model)
    turn1["input"] = list(history)
    turn1["tool_choice"] = "none"
    turn1["store"] = True
    turn1["prompt_cache_key"] = f"thaw-probe:{model}:e5:message"
    record = probe.call("E5", f"{model}:message_replay_turn1", **turn1)
    output = record.get("output")
    if not isinstance(output, list):
        return
    history.extend(item for item in output if isinstance(item, dict))
    history.append(user_message("Now please act."))
    turn2 = base_kwargs(model)
    turn2["input"] = list(history)
    turn2["store"] = True
    turn2["prompt_cache_key"] = f"thaw-probe:{model}:e5:message"
    probe.call("E5", f"{model}:message_replay_turn2", **turn2)


def run_all(probe: Probe, models, static: str, experiments) -> None:
    for model in models:
        if "E1" in experiments:
            run_e1(probe, model, static)
        if "E2" in experiments:
            run_e2(probe, model, static)
        if "E3" in experiments:
            run_e3(probe, model, static)
        if "E4" in experiments:
            run_e4(probe, model, static)
        if "E5" in experiments:
            run_e5(probe, model, static, encrypted=False)
            run_e5(probe, model, static, encrypted=True)
            run_e5_message_replay(probe, model, static)


def render_markdown(calls: list[dict], static_chars: int) -> str:
    lines = [
        "# Billing probe",
        "",
        f"Generated {datetime.now(timezone.utc).isoformat()}; static block "
        f"{static_chars} chars.",
        "",
        "| experiment | label | status | input | cached | cache_write | output | latency_ms | error |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for call in calls:
        usage = call.get("usage") or {}
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                call.get("experiment"), call.get("label"),
                call.get("status") or ("dry-run" if call.get("dry_run") else call.get("skipped", "")),
                usage.get("input_tokens", ""), usage.get("cached_tokens", ""),
                usage.get("cache_write_tokens", ""), usage.get("output_tokens", ""),
                f"{call['latency_ms']:.0f}" if "latency_ms" in call else "",
                (call.get("error") or "").replace("|", "/")[:120],
            )
        )
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--models", default=",".join(DEFAULT_MODELS))
    parser.add_argument("--experiments", default="E1,E2,E3,E4,E5")
    parser.add_argument("--aws-profile", default=DEFAULT_PROFILE)
    parser.add_argument("--aws-region", default=DEFAULT_REGION)
    parser.add_argument("--request-timeout", type=float, default=120.0)
    parser.add_argument("--max-calls", type=int, default=DEFAULT_MAX_CALLS)
    parser.add_argument("--out-json", type=Path, default=None)
    parser.add_argument("--out-md", type=Path, default=None)
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Print the planned requests (digests only) without calling the provider.",
    )
    args = parser.parse_args(argv)
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    experiments = {e.strip().upper() for e in args.experiments.split(",") if e.strip()}
    static = static_text()

    def factory():
        return make_mantle_client(
            region=args.aws_region, profile=args.aws_profile,
            timeout_seconds=args.request_timeout,
        )

    probe = Probe(client_factory=factory, max_calls=args.max_calls, dry_run=args.dry_run)
    run_all(probe, models, static, experiments)
    report = {
        "generated": datetime.now(timezone.utc).isoformat(),
        "models": models,
        "experiments": sorted(experiments),
        "static_chars": len(static),
        "static_sha256": hashlib.sha256(static.encode()).hexdigest(),
        "max_calls": args.max_calls,
        "dry_run": args.dry_run,
        "calls": probe.calls,
    }
    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    markdown = render_markdown(probe.calls, len(static))
    if args.out_md is not None:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(markdown)
    print(markdown)
    print(f"calls planned/made: {len(probe.calls)} (dry_run={args.dry_run})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

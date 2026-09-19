"""Parity probe for an OpenAI-compatible Responses server (LM Studio).

Run this on the machine that serves the local model BEFORE any Phase A run
(docs/experiments/local_qwen_runbook.md). It sends the request shapes the
stateless instrument uses (tools/baselines/llm_providers.py, MantleProvider)
and records, for each, whether the server accepts them and what comes back,
so the deviations from Bedrock can be written into
docs/experiments/local_serving_parity.md and the runner flags chosen.

Probes (each records an error instead of aborting):
  a. GET {base}/v1/models: the served ids and whether --model is among them.
  b. A turn call: the real system prompt and tool schema from a committed
     trace, one JSON observation, tool_choice auto. Records status, output
     item types, whether a function_call with a call_id came back, and which
     usage fields are present.
  c. Replay: the first response's output items (reasoning by id if any, the
     function_call, a function_call_output) sent back as history. On
     rejection, retried without the reasoning items. Reports which
     reasoning replay mode works (by_id or none).
  d. prompt_cache_key, and a prompt_cache_breakpoint annotation inside a
     content block: rejected or ignored.
  e. A summary-shaped call: tools, tool_choice, and reasoning as a turn,
     the summary request as the trailing user item; text must come back.
  f. store=False acceptance.
  g. max_output_tokens=16: the incomplete status shape.
  h. A context overflow (skipped with --skip-overflow): the error text, so
     _is_context_overflow can be checked against it.

Usage:
    probe_local_responses.py --base-url http://localhost:1235/v1 \
        --model qwen/qwen3-30b --out-dir rebuttal/runs/local_parity_probe_v1

--base-url defaults to THAW_LM_STUDIO_BASE_URL when set. --reasoning-effort
(default low) is sent on every request that carries reasoning, exactly as
the provider sends it, so a thinking model is probed at the effort the run
will use; --max-output-tokens and --summary-max-output-tokens are the turn
and summary caps of the same run.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from episode_metrics import open_text, resolve_trace  # noqa: E402
from llm_providers import (  # noqa: E402
    SUMMARY_MAX_OUTPUT_TOKENS,
    SUMMARY_REQUEST,
    _is_context_overflow,
    _plain,
    build_openai_compatible_client,
    model_ids_match,
    responses_tools,
)

DEFAULT_TRACE = (
    _HERE.parents[1] / "rebuttal" / "runs" / "instrument_equivalence_v1" / "C"
    / "terra_L1_paused" / "traces" / "terra_L1_paused_s101_a1.jsonl"
)
FALLBACK_TOOLS = [
    {"type": "function", "function": {
        "name": "observe", "description": "Observe one agent.",
        "parameters": {"type": "object", "properties": {"agent_id": {"type": "integer"}},
                       "required": ["agent_id"]}}},
    {"type": "function", "function": {
        "name": "wait_for", "description": "Wait up to max_ticks for an agent.",
        "parameters": {"type": "object", "properties": {"agent_id": {"type": "integer"},
                                                        "max_ticks": {"type": "integer"}},
                       "required": ["agent_id", "max_ticks"]}}},
]
DEFAULT_BASE_URL = "http://localhost:1234/v1"
REASONING_EFFORTS = ("none", "low", "medium", "high")


def default_base_url() -> str:
    """THAW_LM_STUDIO_BASE_URL when set, else the LM Studio localhost default
    (LM Studio 0.4.23 serves on port 1235; set the variable)."""
    return os.environ.get("THAW_LM_STUDIO_BASE_URL") or DEFAULT_BASE_URL


def reasoning_param(effort: str) -> dict:
    """The reasoning parameter exactly as the provider sends it at this
    effort: no summary request at none, summary auto otherwise."""
    if effort not in REASONING_EFFORTS:
        raise ValueError(f"unknown reasoning effort {effort!r}; one of {REASONING_EFFORTS}")
    if effort == "none":
        return {"effort": "none"}
    return {"effort": effort, "summary": "auto"}


def load_turn(trace_path: Path) -> dict:
    """The real system prompt, tool schema and one observation from a
    committed trace, or a small stand-in when the trace is unavailable."""
    try:
        rows = []
        with open_text(resolve_trace(trace_path)) as handle:
            for line in handle:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        header = rows[0]
        obs_rows = [r for r in rows[1:] if r.get("record_type") == "step" and r.get("tool_result_content")]
        step = obs_rows[len(obs_rows) // 2] if obs_rows else {}
        return {
            "system_prompt": header["system_prompt"],
            "tool_schema": header["tool_schema"],
            "observation": step.get("tool_result_content") or json.dumps({"tick": 0}),
            "source": {"trace": str(trace_path), "step": step.get("step")},
        }
    except (OSError, KeyError, ValueError, IndexError) as exc:
        return {
            "system_prompt": "You control two agents. Call exactly one tool per turn.",
            "tool_schema": FALLBACK_TOOLS,
            "observation": json.dumps({"tick": 0, "agents": [{"id": 0}, {"id": 1}]}),
            "source": {"trace": str(trace_path), "error": str(exc)[:200]},
        }


def developer_item(text: str) -> dict:
    return {"role": "developer", "content": [{"type": "input_text", "text": text}]}


def user_item(text: str) -> dict:
    return {"role": "user", "content": [{"type": "input_text", "text": text}]}


def _usage_fields(resp) -> dict:
    usage = _plain(getattr(resp, "usage", None)) or {}
    details_in = usage.get("input_tokens_details") or {}
    details_out = usage.get("output_tokens_details") or {}
    return {
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "cached_tokens": details_in.get("cached_tokens") if isinstance(details_in, dict) else None,
        "cache_write_tokens": details_in.get("cache_write_tokens") if isinstance(details_in, dict) else None,
        "reasoning_tokens": details_out.get("reasoning_tokens") if isinstance(details_out, dict) else None,
        "raw": usage,
    }


def _describe(resp) -> dict:
    items = [i for i in (_plain(getattr(resp, "output", [])) or []) if isinstance(i, dict)]
    calls = [i for i in items if i.get("type") == "function_call"]
    reasoning = [i for i in items if i.get("type") == "reasoning"]
    return {
        "status": getattr(resp, "status", None),
        "model": getattr(resp, "model", None),
        "id": getattr(resp, "id", None),
        "output_types": [i.get("type") for i in items],
        "function_call": bool(calls),
        "function_call_has_call_id": bool(calls and calls[0].get("call_id")),
        "function_call_name": calls[0].get("name") if calls else None,
        "reasoning_items": len(reasoning),
        "reasoning_item_ids": [r.get("id") for r in reasoning],
        "reasoning_has_encrypted_content": any(r.get("encrypted_content") for r in reasoning),
        "incomplete_details": _plain(getattr(resp, "incomplete_details", None)),
        "output_text_chars": len(str(getattr(resp, "output_text", "") or "")),
        "usage": _usage_fields(resp),
        "output_items": items,
    }


def attempt(client, name: str, **kwargs) -> tuple[dict, object | None]:
    """One request; a record of what happened and the response (or None)."""
    started = time.monotonic()
    try:
        resp = client.responses.create(**kwargs)
    except Exception as exc:  # recorded, never fatal
        return {
            "probe": name, "ok": False, "latency_ms": round((time.monotonic() - started) * 1000, 1),
            "error_type": type(exc).__name__, "status_code": getattr(exc, "status_code", None),
            "error": str(exc)[:600], "context_overflow_detected": _is_context_overflow(exc),
        }, None
    record = {"probe": name, "ok": True, "latency_ms": round((time.monotonic() - started) * 1000, 1)}
    record.update(_describe(resp))
    return record, resp


def list_models(base_url: str) -> tuple[dict, list[str]]:
    import urllib.error
    import urllib.request

    url = base_url.rstrip("/")
    if not url.endswith("/v1"):
        url += "/v1"
    url += "/models"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            payload = json.load(response)
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return {"probe": "a_models", "ok": False, "url": url, "error": str(exc)[:300]}, []
    ids = [str(d.get("id")) for d in (payload.get("data") or []) if isinstance(d, dict) and d.get("id")]
    return {"probe": "a_models", "ok": True, "url": url, "ids": ids}, ids


ISOLATION_PARAMS = ("reasoning", "parallel_tool_calls", "store")
# Every parameter in ISOLATION_PARAMS is sent unconditionally by the
# provider today, so a server that rejects one needs a provider change.
OVERFLOW_REPEAT = 40000


def run_probes(
    client, model: str, turn: dict, *, skip_overflow: bool, max_output_tokens: int,
    reasoning_effort: str = "low", summary_max_output_tokens: int = SUMMARY_MAX_OUTPUT_TOKENS,
) -> list[dict]:
    records: list[dict] = []
    tools = responses_tools(turn["tool_schema"])
    developer = developer_item(turn["system_prompt"])
    observation = user_item("Latest observation (JSON):\n" + turn["observation"] + "\n\nChoose your next action. Call one tool.")
    base = dict(model=model, tools=tools, tool_choice="auto", parallel_tool_calls=False,
                max_output_tokens=max_output_tokens, reasoning=reasoning_param(reasoning_effort))

    send_store = True

    def st(value: bool) -> dict:
        """The store parameter, unless the server rejected it in probe b."""
        return {"store": value} if send_store else {}

    # b. turn call
    rec_b, resp_b = attempt(client, "b_turn", input=[developer, observation], store=True, **base)
    records.append(rec_b)
    if resp_b is None:
        # Isolate the parameter the server objects to: retry b without each
        # of the parameters the instrument always sends, one at a time. The
        # first variant that works becomes the base for the later probes so
        # they still run; recommend() names the culprit.
        for param in ISOLATION_PARAMS:
            variant = {k: v for k, v in base.items() if k != param}
            store = {} if param == "store" else {"store": True}
            rec, resp = attempt(client, f"b_turn_without_{param}",
                                input=[developer, observation], **store, **variant)
            rec["dropped_parameter"] = param
            records.append(rec)
            if resp is not None and resp_b is None:
                rec_b, resp_b = rec, resp
                base = variant
                if param == "store":
                    send_store = False

    # c. replay by id, then without reasoning items
    if resp_b is not None and rec_b.get("function_call"):
        outputs = [i for i in rec_b["output_items"] if i.get("type") in ("reasoning", "function_call", "message")]
        call = next(i for i in outputs if i.get("type") == "function_call")
        tool_output = {"type": "function_call_output", "call_id": call.get("call_id"),
                       "output": turn["observation"]}
        history_by_id = [developer, observation] + outputs + [tool_output, user_item("Continue. Choose your next action.")]
        rec_c1, _ = attempt(client, "c_replay_by_id", input=history_by_id, **st(True), **base)
        records.append(rec_c1)
        without = [i for i in outputs if i.get("type") != "reasoning"]
        history_none = [developer, observation] + without + [tool_output, user_item("Continue. Choose your next action.")]
        rec_c2, _ = attempt(client, "c_replay_none", input=history_none, **st(True), **base)
        records.append(rec_c2)
    else:
        records.append({"probe": "c_replay_by_id", "ok": False, "error": "no function call in probe b to replay"})
        records.append({"probe": "c_replay_none", "ok": False, "error": "no function call in probe b to replay"})

    # d. prompt_cache_key and a breakpoint annotation
    rec_d1, _ = attempt(client, "d_prompt_cache_key", input=[developer, observation], **st(True),
                        prompt_cache_key=f"probe:{model}", **base)
    records.append(rec_d1)
    marked = json.loads(json.dumps([developer, observation]))
    marked[0]["content"][0]["prompt_cache_breakpoint"] = {"mode": "explicit"}
    rec_d2, _ = attempt(client, "d_breakpoint_annotation", input=marked, **st(True), **base)
    records.append(rec_d2)
    rec_d3, _ = attempt(client, "d_prompt_cache_options", input=[developer, observation], **st(True),
                        extra_body={"prompt_cache_options": {"mode": "explicit", "ttl": "30m"}}, **base)
    records.append(rec_d3)

    # e. summary-shaped call: the same tools, tool_choice, and reasoning as
    # a turn call (they render into the cached prefix), the summary request
    # as the trailing user item, and a text answer expected, not a tool call.
    summary_kwargs = dict(base)
    summary_kwargs.update(max_output_tokens=int(summary_max_output_tokens))
    rec_e, resp_e = attempt(client, "e_summary_request",
                            input=[developer, observation, user_item(SUMMARY_REQUEST)], **st(False), **summary_kwargs)
    if resp_e is not None:
        e_types = [str(getattr(item, "type", "") or "") for item in (getattr(resp_e, "output", None) or [])]
        e_text = str(getattr(resp_e, "output_text", "") or "").strip()
        rec_e["summary_text_returned"] = bool(e_text)
        rec_e["summary_output_types"] = e_types
    records.append(rec_e)

    # f. store=False
    rec_f, _ = attempt(client, "f_store_false", input=[developer, observation], store=False, **base)
    records.append(rec_f)

    # g. output cap
    capped = dict(base)
    capped["max_output_tokens"] = 16
    rec_g, _ = attempt(client, "g_output_cap_16", input=[developer, observation], **st(True), **capped)
    records.append(rec_g)

    # h. overflow
    if skip_overflow:
        records.append({"probe": "h_context_overflow", "ok": False, "skipped": True})
    else:
        filler = "The quick brown fox jumps over the lazy dog. " * OVERFLOW_REPEAT
        huge = user_item(filler)
        sent_chars = sum(len(json.dumps(i)) for i in (developer, huge, observation))
        rec_h, _ = attempt(client, "h_context_overflow", input=[developer, huge, observation], **st(True), **base)
        rec_h["sent_tokens_estimate"] = sent_chars // 4
        if rec_h.get("ok"):
            # A 200 on an oversize input means the server's overflow policy
            # truncated the prompt (LM Studio: "truncate middle" or a rolling
            # window) instead of rejecting it, which silently drops the
            # developer prompt in a real episode.
            reported = (rec_h.get("usage") or {}).get("input_tokens")
            rec_h["accepted_oversize_input"] = True
            rec_h["reported_input_tokens"] = reported
        records.append(rec_h)
    return records


def recommend(
    records: list[dict], models_rec: dict, model: str, *,
    reasoning_effort: str = "low", max_output_tokens: int | None = None,
    summary_max_output_tokens: int | None = None,
) -> dict:
    by = {r["probe"]: r for r in records}

    def ok(name):
        return bool(by.get(name, {}).get("ok"))

    served = [m for m in models_rec.get("ids", []) if model_ids_match(model, m)]
    turn = by.get("b_turn", {})
    deviations = []
    rejected_parameter = None
    if not ok("b_turn"):
        # The isolation retries name the parameter the server objects to.
        # Every one of them is sent unconditionally by the provider, so a
        # rejection needs a provider change before Phase A can run.
        for param in ISOLATION_PARAMS:
            variant = by.get(f"b_turn_without_{param}", {})
            if variant.get("ok"):
                rejected_parameter = param
                turn = variant
                deviations.append(
                    f"server rejects the {param!r} parameter (turn call succeeds without "
                    f"it); needs a provider change: {param}"
                )
                break
        if rejected_parameter is None:
            deviations.append(
                "turn call rejected and no single parameter (reasoning, "
                "parallel_tool_calls, store) explains it: " + str(turn.get("error"))[:200]
            )
    replay = "by_id" if ok("c_replay_by_id") else ("none" if ok("c_replay_none") else "unknown")
    if ok("c_replay_by_id") and not turn.get("reasoning_items"):
        replay = "none"  # no reasoning items come back; nothing to replay
    ids = turn.get("reasoning_item_ids") or []
    if turn.get("reasoning_items") and any(i is None for i in ids):
        deviations.append("reasoning items come back without ids; replay by id is impossible")
        replay = "none" if ok("c_replay_none") or replay == "by_id" else replay
    usage = turn.get("usage") or {}
    cache_reported = usage.get("cached_tokens") is not None
    if turn.get("ok") and not usage.get("input_tokens"):
        deviations.append(
            "usage.input_tokens absent or zero: the token-budget compaction trigger "
            "cannot run (the provider refuses such responses); the server must "
            "report input usage"
        )
    if not served:
        deviations.append(f"model {model!r} not listed by the server")
    if not turn.get("function_call_has_call_id"):
        deviations.append("turn call returned no function_call with a call_id")
    if not turn.get("reasoning_items"):
        deviations.append("no reasoning items in the output (reasoning replay is moot)")
    elif not ok("c_replay_by_id"):
        deviations.append("reasoning items rejected on replay by id")
    if not ok("d_prompt_cache_key"):
        deviations.append("prompt_cache_key rejected")
    if not ok("d_breakpoint_annotation"):
        deviations.append("prompt_cache_breakpoint annotation rejected (expected; explicit cache mode is Bedrock-only)")
    if not ok("d_prompt_cache_options"):
        deviations.append("prompt_cache_options rejected (expected; explicit cache mode is Bedrock-only)")
    if not ok("e_summary_request"):
        deviations.append("summary request call rejected")
    elif not by["e_summary_request"].get("summary_text_returned"):
        deviations.append("summary request answered without text (a tool call instead); compaction summaries would fail")
    if not ok("f_store_false"):
        deviations.append("store=false rejected")
    if ok("g_output_cap_16") and by["g_output_cap_16"].get("status") != "incomplete":
        deviations.append(f"output cap status is {by['g_output_cap_16'].get('status')!r}, not 'incomplete'")
    if not cache_reported:
        deviations.append("usage.input_tokens_details.cached_tokens absent (cache fields will read 0)")
    if usage.get("reasoning_tokens") is None:
        deviations.append("usage.output_tokens_details.reasoning_tokens absent")
    h = by.get("h_context_overflow", {})
    if h and not h.get("skipped") and not h.get("ok") and not h.get("context_overflow_detected"):
        deviations.append("context overflow error text not recognised by _is_context_overflow: " + str(h.get("error"))[:200])
    if h and h.get("accepted_oversize_input"):
        deviations.append(
            f"server accepted an input of about {h.get('sent_tokens_estimate')} tokens "
            f"(reported input_tokens {h.get('reported_input_tokens')}): the overflow "
            "policy truncates silently; load the model with Context Overflow Policy "
            "set to Stop at Limit"
        )
    flags = [
        "--llm-provider local",
        f"--llm-local-model {served[0] if served else model}",
        f"--llm-reasoning-replay {replay if replay != 'unknown' else 'none'}",
    ]
    if ok("d_prompt_cache_key"):
        flags.append("--llm-send-prompt-cache-key")
    # The effort and caps the probe ran at are the ones the run should use;
    # they are emitted only when they differ from the runner's defaults.
    if reasoning_effort != "low":
        flags.append(f"--llm-reasoning-effort {reasoning_effort}")
    if max_output_tokens is not None and int(max_output_tokens) != 1024:
        flags.append(f"--llm-max-output-tokens {int(max_output_tokens)}")
    if (summary_max_output_tokens is not None
            and int(summary_max_output_tokens) != SUMMARY_MAX_OUTPUT_TOKENS):
        flags.append(f"--llm-summary-max-output-tokens {int(summary_max_output_tokens)}")
    return {
        "served_model_ids": served,
        "reasoning_effort": reasoning_effort,
        "max_output_tokens": max_output_tokens,
        "summary_max_output_tokens": summary_max_output_tokens,
        "reasoning_replay": replay,
        "rejected_parameter": rejected_parameter,
        "input_usage_reported": bool(usage.get("input_tokens")),
        "turn_latency_ms": turn.get("latency_ms"),
        "prompt_cache_key_accepted": ok("d_prompt_cache_key"),
        "cache_fields_reported": cache_reported,
        "store_false_accepted": ok("f_store_false"),
        "summary_call_accepted": ok("e_summary_request") and bool(by["e_summary_request"].get("summary_text_returned")),
        "deviations": deviations,
        "runner_flags": flags,
    }


def render(record: dict) -> str:
    settings = ""
    if record.get("reasoning_effort") is not None:
        settings = (
            f" Reasoning effort: {record['reasoning_effort']}. Output caps: turn "
            f"{record.get('max_output_tokens')}, summary {record.get('summary_max_output_tokens')}."
        )
    lines = ["# Local Responses parity probe", "",
             f"Generated {record['generated_utc']}. Base URL host: {record['base_url_host']}. "
             f"Model: {record['model']}.{settings}", "",
             "| probe | ok | status | latency ms | function_call | reasoning items | cached tokens | note |",
             "|---|---|---|---|---|---|---|---|"]
    for r in record["probes"]:
        usage = r.get("usage") or {}
        note = r.get("error") or ("skipped" if r.get("skipped") else "")
        lines.append(
            f"| {r['probe']} | {r.get('ok')} | {r.get('status', '')} | {r.get('latency_ms', '')} | "
            f"{r.get('function_call_has_call_id', '')} | {r.get('reasoning_items', '')} | "
            f"{usage.get('cached_tokens', '')} | {str(note)[:120].replace('|', '/')} |"
        )
    rec = record["recommendation"]
    lines += ["", "## Deviations from the Bedrock endpoint", ""]
    lines += [f"- {d}" for d in rec["deviations"]] or ["- none observed"]
    lines += ["", "## Recommended runner flags", "", "```", " ".join(rec["runner_flags"]), "```", ""]
    if rec.get("rejected_parameter"):
        lines += [f"Needs a provider change before Phase A: the server rejects "
                  f"`{rec['rejected_parameter']}`.", ""]
    if rec.get("turn_latency_ms") is not None:
        lines += [f"Turn call latency: {rec['turn_latency_ms']} ms (this is the per-turn "
                  "figure to report; the runner's request timeout must exceed the "
                  "slowest turn, a full 120k-token prefill after a compaction).", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default=None,
                    help=f"OpenAI-compatible base URL (default THAW_LM_STUDIO_BASE_URL, else {DEFAULT_BASE_URL})")
    ap.add_argument("--model", required=True, help="the served model id (as LM Studio lists it)")
    ap.add_argument("--api-key", default="lm-studio")
    ap.add_argument("--trace", type=Path, default=DEFAULT_TRACE,
                    help="committed trace supplying the real system prompt and tool schema")
    ap.add_argument("--reasoning-effort", choices=REASONING_EFFORTS, default="low",
                    help="reasoning effort sent on every request that carries reasoning (default low)")
    ap.add_argument("--max-output-tokens", type=int, default=1024,
                    help="turn output cap for the turn-shaped probes (default 1024)")
    ap.add_argument("--summary-max-output-tokens", type=int, default=SUMMARY_MAX_OUTPUT_TOKENS,
                    help=f"output cap of the summary-shaped probe (default {SUMMARY_MAX_OUTPUT_TOKENS})")
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--skip-overflow", action="store_true", help="skip the context overflow probe")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    from llm_providers import base_url_host

    base_url = args.base_url or default_base_url()
    models_rec, _ids = list_models(base_url)
    turn = load_turn(args.trace)
    client = build_openai_compatible_client(base_url, args.api_key, timeout_seconds=args.timeout)
    try:
        probes = run_probes(client, args.model, turn, skip_overflow=args.skip_overflow,
                            max_output_tokens=args.max_output_tokens,
                            reasoning_effort=args.reasoning_effort,
                            summary_max_output_tokens=args.summary_max_output_tokens)
    finally:
        close = getattr(client, "close", None)
        if callable(close):
            close()
    for rec in probes:
        print(json.dumps({k: rec.get(k) for k in ("probe", "ok", "status", "latency_ms", "error")}), flush=True)
    record = {
        "kind": "local_responses_probe",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "base_url_host": base_url_host(base_url),
        "model": args.model,
        "reasoning_effort": args.reasoning_effort,
        "max_output_tokens": args.max_output_tokens,
        "summary_max_output_tokens": args.summary_max_output_tokens,
        "turn_source": turn["source"],
        "models": models_rec,
        "probes": probes,
    }
    record["recommendation"] = recommend(
        probes, models_rec, args.model, reasoning_effort=args.reasoning_effort,
        max_output_tokens=args.max_output_tokens,
        summary_max_output_tokens=args.summary_max_output_tokens,
    )
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "local_responses_probe.json").write_text(json.dumps(record, indent=1, sort_keys=True, default=str))
    (out_dir / "local_responses_probe.md").write_text(render(record))
    print(render(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

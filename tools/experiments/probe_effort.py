"""Sizing probe for the reasoning-effort curve.

Replays one representative controller turn (the real system prompt, tool
schema, and a real JSON observation taken from a committed trace) against
each model at each reasoning effort level, N times, and records per call:
input, cached, cache-write, output, and reasoning tokens; latency; cost at
the endpoint's pricing basis; whether a tool call came back. Output: a JSON
record and a markdown table. About 1 to 2 USD for 4 levels x 2 models x 10
calls on Bedrock; 0 USD locally.

Endpoints. Bedrock (the campaign): --aws-profile mints the bearer and the
cost columns are Bedrock list. Local (Phase A, LM Studio): --base-url
(default THAW_LM_STUDIO_BASE_URL when --aws-profile is absent) builds the
same OpenAI-compatible client the stateless provider uses, with a static
--api-key and nothing AWS; every cost column reads 0 under the local pricing
basis. The per-call record and the table are identical on both, so the same
effort sizing (calls per level, reasoning and output tokens, latency, tool
call rate) runs against a thinking model such as Qwen at high effort.

Usage:
    probe_effort.py --trace rebuttal/runs/<run>/<cond>/traces/<slug>.jsonl.gz \
        --models openai.gpt-5.6-terra,openai.gpt-5.6-luna \
        --efforts none,low,medium,high --calls 10 --out-dir rebuttal/runs/effort_probe_v1 \
        --aws-profile bedrock

    probe_effort.py --trace <same> --base-url http://localhost:1235/v1 \
        --models <served id> --efforts none,low,medium,high --calls 5 \
        --max-output-tokens 4096 --out-dir rebuttal/runs/local_effort_probe_v1

The same turn is sent every time, so the cache behaviour matches the
campaign (the first call per model writes the prefix, later calls read it).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent / "baselines")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from episode_metrics import open_text, resolve_trace  # noqa: E402
from llm_pricing import call_cost_usd  # noqa: E402
from llm_providers import (  # noqa: E402
    DEFAULT_LOCAL_API_KEY,
    _plain,
    base_url_host,
    build_openai_compatible_client,
    make_mantle_client,
    responses_tools,
)

BEDROCK_MODELS = "openai.gpt-5.6-terra,openai.gpt-5.6-luna"
BEDROCK_TIMEOUT_SECONDS = 180.0
# A local GPU decoding thousands of reasoning tokens per call at high effort
# needs far more than the Bedrock figure; matches the runner's local default.
LOCAL_TIMEOUT_SECONDS = 600.0


def load_turn(trace_path: Path) -> dict:
    """The episode header (system prompt, tool schema) plus the last step row
    that carries a tool result, as the observation for the probe turn."""
    rows = []
    with open_text(resolve_trace(trace_path)) as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    header = rows[0]
    obs_rows = [r for r in rows[1:] if r.get("record_type") == "step" and r.get("tool_result_content")]
    if not obs_rows:
        raise SystemExit("trace has no step rows with tool_result_content")
    step = obs_rows[len(obs_rows) // 2]
    return {
        "system_prompt": header["system_prompt"],
        "tool_schema": header["tool_schema"],
        "observation": step["tool_result_content"],
        "source": {"trace": str(trace_path), "step": step.get("step"), "tick": step.get("tick_after")},
    }


def resolve_endpoint(args) -> tuple[str, str | None]:
    """("mantle", None) with --aws-profile; ("openai-compatible", base_url)
    with --base-url, or from THAW_LM_STUDIO_BASE_URL when neither flag is
    given. Both flags together, or neither and no variable, is an error."""
    base_url = getattr(args, "base_url", None)
    profile = getattr(args, "aws_profile", None)
    if base_url and profile:
        raise SystemExit("pass --base-url (local) or --aws-profile (Bedrock), not both")
    if base_url:
        return "openai-compatible", str(base_url)
    if profile:
        return "mantle", None
    env = os.environ.get("THAW_LM_STUDIO_BASE_URL")
    if env:
        return "openai-compatible", env
    raise SystemExit(
        "no endpoint: pass --aws-profile (Bedrock) or --base-url, or set "
        "THAW_LM_STUDIO_BASE_URL (local)"
    )


def pricing_basis_for(endpoint: str) -> str:
    return "local" if endpoint == "openai-compatible" else "bedrock_list"


def make_client(args, endpoint: str, base_url: str | None):
    """The client for one model: the provider's own OpenAI-compatible
    construction (static key, no AWS) locally, the Bedrock mint otherwise."""
    timeout = getattr(args, "timeout", None)
    if timeout is None:
        timeout = LOCAL_TIMEOUT_SECONDS if endpoint == "openai-compatible" else BEDROCK_TIMEOUT_SECONDS
    if endpoint == "openai-compatible":
        return build_openai_compatible_client(
            str(base_url), getattr(args, "api_key", DEFAULT_LOCAL_API_KEY),
            timeout_seconds=float(timeout),
        )
    return make_mantle_client(
        profile=args.aws_profile, region=args.aws_region, timeout_seconds=float(timeout),
    )


def _reasoning_stats(output) -> tuple[int, int]:
    """(reasoning item count, characters of reasoning summary or content):
    a size signal for servers that report no reasoning_tokens in usage."""
    items = [i for i in (_plain(output) or []) if isinstance(i, dict) and i.get("type") == "reasoning"]
    chars = 0
    for item in items:
        for key in ("summary", "content"):
            for block in item.get(key) or []:
                if isinstance(block, dict):
                    chars += len(str(block.get("text") or ""))
                elif isinstance(block, str):
                    chars += len(block)
    return len(items), chars


def one_call(
    client, model: str, effort: str, turn: dict, max_output_tokens: int, *,
    basis: str = "bedrock_list", send_prompt_cache_key: bool = True,
) -> dict:
    developer = {"role": "developer", "content": [{"type": "input_text", "text": turn["system_prompt"]}]}
    user = {"role": "user", "content": [{"type": "input_text", "text": (
        "Latest observation (JSON):\n" + turn["observation"] + "\n\nChoose your next action. Call one tool."
    )}]}
    kwargs = dict(
        model=model,
        input=[developer, user],
        tools=responses_tools(turn["tool_schema"]),
        tool_choice="auto",
        parallel_tool_calls=False,
        max_output_tokens=max_output_tokens,
        store=True,
    )
    if send_prompt_cache_key:
        kwargs["prompt_cache_key"] = f"effort-probe:{model}"
    if effort != "none":
        kwargs["reasoning"] = {"effort": effort, "summary": "auto"}
    else:
        kwargs["reasoning"] = {"effort": "none"}
    t0 = time.monotonic()
    try:
        resp = client.responses.create(**kwargs)
    except Exception as exc:  # recorded, not fatal
        return {"model": model, "effort": effort, "status": "error", "error": str(exc)[:300],
                "latency_ms": round((time.monotonic() - t0) * 1000, 1)}
    latency_ms = (time.monotonic() - t0) * 1000
    usage = resp.usage
    details = getattr(usage, "input_tokens_details", None)
    out_details = getattr(usage, "output_tokens_details", None)
    cached = int(getattr(details, "cached_tokens", 0) or 0)
    cache_write = int(getattr(details, "cache_write_tokens", 0) or 0)
    reasoning_tokens = int(getattr(out_details, "reasoning_tokens", 0) or 0)
    tool_calls = [item.name for item in resp.output if getattr(item, "type", "") == "function_call"]
    reasoning_items, reasoning_chars = _reasoning_stats(resp.output)
    input_tokens = int(usage.input_tokens or 0)
    output_tokens = int(usage.output_tokens or 0)
    return {
        "model": model, "effort": effort, "status": resp.status,
        "input_tokens": input_tokens, "cached_tokens": cached, "cache_write_tokens": cache_write,
        "output_tokens": output_tokens, "reasoning_tokens": reasoning_tokens,
        "reasoning_items": reasoning_items, "reasoning_chars": reasoning_chars,
        "latency_ms": round(latency_ms, 1), "tool_calls": tool_calls,
        "cost_usd": call_cost_usd(model, input_tokens, output_tokens, cached, cache_write, basis=basis),
    }


def summarize(calls: list[dict]) -> list[dict]:
    rows = []
    groups: dict[tuple, list[dict]] = {}
    for c in calls:
        groups.setdefault((c["model"], c["effort"]), []).append(c)
    for (model, effort), items in sorted(groups.items()):
        ok = [c for c in items if c.get("status") == "completed"]
        errors = len(items) - len(ok)
        if not ok:
            rows.append({"model": model, "effort": effort, "n": 0, "errors": errors})
            continue
        lat = sorted(c["latency_ms"] for c in ok)
        rows.append({
            "model": model, "effort": effort, "n": len(ok), "errors": errors,
            "latency_p50_ms": statistics.median(lat), "latency_mean_ms": round(statistics.mean(lat), 1),
            "latency_max_ms": lat[-1],
            "output_tokens_mean": round(statistics.mean(c["output_tokens"] for c in ok), 1),
            "reasoning_tokens_mean": round(statistics.mean(c["reasoning_tokens"] for c in ok), 1),
            "reasoning_chars_mean": round(statistics.mean(c.get("reasoning_chars", 0) for c in ok), 1),
            "input_tokens_mean": round(statistics.mean(c["input_tokens"] for c in ok), 1),
            "cached_fraction": round(sum(c["cached_tokens"] for c in ok) / max(1, sum(c["input_tokens"] for c in ok)), 3),
            "cost_per_call_usd": round(statistics.mean(c["cost_usd"] for c in ok), 5),
            "incomplete": sum(1 for c in items if c.get("status") == "incomplete"),
            "tool_call_rate": round(sum(1 for c in ok if c["tool_calls"]) / len(ok), 2),
        })
    return rows


def render(rows: list[dict], turn_source: dict, total_cost: float, basis: str = "bedrock_list") -> str:
    basis_text = "Bedrock list" if basis == "bedrock_list" else f"the {basis} pricing basis"
    lines = ["# Effort sizing probe", "",
             f"Turn source: {turn_source}. Generated {datetime.now(timezone.utc).isoformat()}.",
             f"Total probe cost {total_cost:.3f} USD at {basis_text}.", "",
             "| model | effort | n | err | p50 ms | mean ms | max ms | out tok | reasoning tok | rsn chars | in tok | cached | USD/call | tool rate |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["n"] == 0:
            lines.append(f"| {r['model']} | {r['effort']} | 0 | {r['errors']} | | | | | | | | | | |")
            continue
        lines.append(
            f"| {r['model']} | {r['effort']} | {r['n']} | {r['errors']} | {r['latency_p50_ms']:.0f} | {r['latency_mean_ms']:.0f} | "
            f"{r['latency_max_ms']:.0f} | {r['output_tokens_mean']:.0f} | {r['reasoning_tokens_mean']:.0f} | "
            f"{r.get('reasoning_chars_mean', 0):.0f} | {r['input_tokens_mean']:.0f} | "
            f"{r['cached_fraction']:.2f} | {r['cost_per_call_usd']:.5f} | {r['tool_call_rate']:.2f} |"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--models", default=None,
                    help=f"comma-separated model ids (Bedrock default {BEDROCK_MODELS}; "
                    "required locally: the served id)")
    ap.add_argument("--efforts", default="none,low,medium,high")
    ap.add_argument("--calls", type=int, default=10)
    ap.add_argument("--max-output-tokens", type=int, default=1024)
    ap.add_argument("--aws-profile", default=None, help="Bedrock: the profile that mints the bearer")
    ap.add_argument("--aws-region", default="us-east-2")
    ap.add_argument("--base-url", default=None,
                    help="local: OpenAI-compatible base URL (default THAW_LM_STUDIO_BASE_URL when "
                    "--aws-profile is absent)")
    ap.add_argument("--api-key", default=DEFAULT_LOCAL_API_KEY, help="local: static API key (never logged)")
    ap.add_argument("--timeout", type=float, default=None,
                    help=f"per-request timeout in seconds (default {BEDROCK_TIMEOUT_SECONDS:.0f} on "
                    f"Bedrock, {LOCAL_TIMEOUT_SECONDS:.0f} locally)")
    ap.add_argument("--send-prompt-cache-key", action="store_true",
                    help="local: also send prompt_cache_key (always sent on Bedrock)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-calls", type=int, default=120)
    args = ap.parse_args()

    endpoint, base_url = resolve_endpoint(args)
    basis = pricing_basis_for(endpoint)
    local = endpoint == "openai-compatible"
    if args.models is None:
        if local:
            raise SystemExit("--models is required locally: the served model id")
        args.models = BEDROCK_MODELS
    send_cache_key = True if not local else bool(args.send_prompt_cache_key)

    turn = load_turn(Path(args.trace))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    calls: list[dict] = []
    made = 0
    for model in args.models.split(","):
        client = make_client(args, endpoint, base_url)
        try:
            for effort in args.efforts.split(","):
                for _ in range(args.calls):
                    if made >= args.max_calls:
                        break
                    calls.append(one_call(client, model, effort, turn, args.max_output_tokens,
                                          basis=basis, send_prompt_cache_key=send_cache_key))
                    made += 1
                    print(json.dumps({k: calls[-1].get(k) for k in ("model", "effort", "status", "latency_ms", "output_tokens", "reasoning_tokens", "cost_usd", "error")}), flush=True)
        finally:
            close = getattr(client, "close", None)
            if callable(close):
                close()
    rows = summarize(calls)
    total = sum(c.get("cost_usd", 0.0) for c in calls)
    record = {
        "kind": "effort_probe", "generated_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": endpoint, "base_url_host": base_url_host(base_url) if local else None,
        "pricing_basis": basis, "models": args.models.split(","), "efforts": args.efforts.split(","),
        "calls_per_level": args.calls, "send_prompt_cache_key": send_cache_key,
        "turn_source": turn["source"], "system_prompt_sha256": hashlib.sha256(turn["system_prompt"].encode()).hexdigest(),
        "max_output_tokens": args.max_output_tokens, "calls": calls, "summary": rows, "total_cost_usd": round(total, 4),
    }
    (out_dir / "effort_probe.json").write_text(json.dumps(record, indent=1, sort_keys=True))
    (out_dir / "effort_probe.md").write_text(render(rows, turn["source"], total, basis))
    print(render(rows, turn["source"], total, basis))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

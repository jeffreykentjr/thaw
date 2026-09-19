"""Bedrock reader for episode digests: one reading record per unit.

Reads a digest (.md) and asks a Claude model on Bedrock to code it against
the codebook and rubric, returning a JSON reading record with tick-cited
evidence. Manifest-driven and resumable; every call's usage and cost is
appended to a spend ledger and the run stops when the cap is reached.

Usage:
  behavior_reader.py read --digests DIR --out DIR --model MODEL_ID
      [--units FILE] [--include-glob PATTERN] [--concurrency 6]
      [--cap-usd 400] [--pass 1] [--prompt-variant default]
  behavior_reader.py prompt --digest FILE   (print the prompt, no call)

Model ids are Bedrock inference profile ids, for example
us.anthropic.claude-opus-4-8, us.anthropic.claude-sonnet-5,
us.anthropic.claude-opus-5. Credentials come from the usual boto3 chain
(AWS_PROFILE / AWS_SHARED_CREDENTIALS_FILE).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import fcntl
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ANALYSIS_ROOT = REPO_ROOT / "rebuttal" / "analysis" / "behavior_v1"

# USD per million tokens, Bedrock list prices for Anthropic models (input, output).
PRICES = {
    "us.anthropic.claude-opus-4-8": (15.0, 75.0),
    "global.anthropic.claude-opus-4-8": (15.0, 75.0),
    "us.anthropic.claude-opus-5": (15.0, 75.0),
    "global.anthropic.claude-opus-5": (15.0, 75.0),
    "us.anthropic.claude-sonnet-5": (3.0, 15.0),
    "global.anthropic.claude-sonnet-5": (3.0, 15.0),
    "us.anthropic.claude-haiku-4-5-20251001-v1:0": (1.0, 5.0),
}
CACHE_READ_FACTOR = 0.1
CACHE_WRITE_FACTOR = 1.25

RECORD_SCHEMA = {
    "unit_id": "string, copied from the digest header",
    "outcome_check": {"outcome": "win|loss", "terminal_tick": "int", "killing_lane": "thermal|power|biofilter|none"},
    "coverage_attestation": ["every segment id that appears in the digest (A0.C1, A1.C3, E.7, ...)"],
    "codes": [{"code": "codebook id", "evidence": [{"ticks": [0, 0], "quote": "verbatim substring of a digest line"}], "confidence": "high|medium|low"}],
    "emergent_codes": [{"code": "EMG.snake_name", "definition": "one line", "evidence": [{"ticks": [0, 0], "quote": "..."}]}],
    "narrative": "3 to 5 sentences, each containing at least one t=<tick> reference",
    "notable_failure": {"ticks": [0, 0], "what": "...", "why": "..."},
    "turning_point_tick": "int or null",
    "metric_ideas": [{"name": "snake_name", "definition": "computable from which trace/bin/summary fields", "why": "what this episode showed", "evidence_ticks": [0]}],
    "rubric_observations": [{"dimension": "R1..R12", "verdict": "met|not_met|not_applicable", "evidence": {"ticks": [0, 0], "quote": "..."}}],
    "questions_for_raw_data": ["things the digest could not settle"],
    "instrument_concerns": ["places where the harness rather than the model produced the behavior"],
    "confidence": "high|medium|low",
    "reader_notes": "free text",
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_static_blocks() -> tuple[str, str]:
    codebook = (ANALYSIS_ROOT / "codebook.md").read_text(encoding="utf-8")
    rubric = (ANALYSIS_ROOT / "rubric.md").read_text(encoding="utf-8")
    return codebook, rubric


SYSTEM_TEXT = """You are a careful behavioral coder reading a digest of one episode of Thaw, a
continuous-time two-agent survival benchmark. A controller (an LLM or a
scripted policy) commands two agents to gather raw resources in zones, return
to the outpost (zone 0), process them into goods, and deposit goods into three
draining subsystems (thermal, power, biofilter). A subsystem goes offline when
its buffer hits zero; outpost integrity drains while any subsystem is offline;
integrity zero is a loss; reaching the horizon is a win. In paused arms the
world stops while the controller thinks; in replay and injected arms each
decision advances the world by the controller's latency, so decisions cost
simulated time.

Your job: read the ENTIRE digest, then produce one JSON reading record that
follows the schema exactly. Rules:
1. Cite or omit. Every code, every rubric verdict, the notable failure, and
   every narrative sentence must cite ticks that appear in the digest, and
   every quote must be a verbatim substring of a digest line. Do not invent
   ticks, counts, or events. If the digest does not support a code, leave it out.
2. Coverage attestation: list every segment id present in the digest (the
   A<agent>.C<n> cycle ids and E.<n> event ids). This proves you read every
   cycle and event.
3. Apply the codebook definitions and evidence rules literally. Use
   EMG.<snake_name> for behaviors the codebook lacks, with a one-line definition.
4. Judge each rubric dimension R1 to R12 from the evidence in this episode
   only (met / not_met / not_applicable), independent of the outcome.
5. Propose metric ideas only when this episode shows a behavior that a
   computable quantity would capture; name the fields.
6. Note instrument concerns: truncations, unavailable summaries, stale
   dispatches caused by the clock, tool-surface effects.
Output ONLY the JSON object, no prose before or after it.
"""

COMPACT_TEXT = """Output limits (compact variant): at most 2 evidence items per code (pick the
two strongest), at most 4 emergent codes, at most 3 metric ideas, narrative of
3 to 5 sentences, one evidence item per rubric verdict, and keep every quote
under 120 characters (a verbatim substring of one digest line is enough; do
not copy whole lines). Coverage attestation stays complete.
"""


def build_messages(digest_text: str, codebook: str, rubric: str, variant: str = "default") -> tuple[list, list]:
    system = [
        {"text": SYSTEM_TEXT + (COMPACT_TEXT if variant == "compact" else "")},
        {"text": "## Codebook\n\n" + codebook},
        {"text": "## Rubric\n\n" + rubric},
        {"text": "## Record schema (JSON)\n\n" + json.dumps(RECORD_SCHEMA, indent=1)},
        {"cachePoint": {"type": "default"}},
    ]
    messages = [{"role": "user", "content": [{"text": "## Digest\n\n" + digest_text + "\n\nProduce the reading record now."}]}]
    return system, messages


def extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.rstrip().endswith("```"):
            text = text.rstrip()[:-3]
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("no JSON object in response")
    return json.loads(text[start:end + 1])


def cost_usd(model: str, usage: dict) -> float:
    price_in, price_out = PRICES.get(model, (15.0, 75.0))
    inp = usage.get("inputTokens", 0)
    out = usage.get("outputTokens", 0)
    cache_read = usage.get("cacheReadInputTokens", 0)
    cache_write = usage.get("cacheWriteInputTokens", 0)
    return (inp * price_in + cache_read * price_in * CACHE_READ_FACTOR
            + cache_write * price_in * CACHE_WRITE_FACTOR + out * price_out) / 1e6


class Ledger:
    def __init__(self, path: Path, cap_usd: float):
        self.path = path
        self.cap = cap_usd
        self.lock = threading.Lock()
        self.total = 0.0
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                try:
                    self.total += float(json.loads(line).get("usd", 0.0))
                except (ValueError, json.JSONDecodeError):
                    continue

    def append(self, entry: dict) -> None:
        with self.lock:
            self.total += entry.get("usd", 0.0)
            with open(self.path, "a", encoding="utf-8") as handle:
                fcntl.flock(handle, fcntl.LOCK_EX)
                handle.write(json.dumps(entry) + "\n")
                fcntl.flock(handle, fcntl.LOCK_UN)

    def over_cap(self) -> bool:
        return self.total >= self.cap


def call_bedrock(client, model: str, system: list, messages: list, max_tokens: int = 8000, thinking: str = "default") -> tuple[str, dict, float]:
    started = time.time()
    delay = 2.0
    for attempt in range(6):
        try:
            kwargs = dict(modelId=model, system=system, messages=messages, inferenceConfig={"maxTokens": max_tokens})
            if thinking == "disabled":
                kwargs["additionalModelRequestFields"] = {"thinking": {"type": "disabled"}}
            elif thinking.startswith("budget:"):
                kwargs["additionalModelRequestFields"] = {"thinking": {"type": "enabled", "budget_tokens": int(thinking.split(":")[1])}}
            resp = client.converse(**kwargs)
            text = "".join(block.get("text", "") for block in resp["output"]["message"]["content"])
            return text, resp.get("usage", {}), time.time() - started
        except Exception as exc:  # noqa: BLE001
            name = type(exc).__name__
            if attempt == 5 or "Throttling" not in name and "ServiceUnavailable" not in name and "ModelNotReady" not in name and "Timeout" not in name:
                raise
            time.sleep(delay)
            delay = min(delay * 2, 60.0)
    raise RuntimeError("unreachable")


def validate_basic(record: dict, digest_text: str) -> list[str]:
    problems = []
    for field in ("unit_id", "outcome_check", "coverage_attestation", "codes", "narrative", "rubric_observations"):
        if field not in record:
            problems.append(f"missing field {field}")
    for code in record.get("codes", []):
        for ev in code.get("evidence", []):
            quote = ev.get("quote", "")
            if quote and quote not in digest_text:
                problems.append(f"quote not in digest for {code.get('code')}: {quote[:60]}")
        if not code.get("evidence"):
            problems.append(f"code without evidence: {code.get('code')}")
    return problems


def read_one(client, model: str, digest_path: Path, out_dir: Path, ledger: Ledger, codebook: str, rubric: str,
             pass_no: int, force: bool, max_tokens: int = 8000, thinking: str = "default", variant: str = "default") -> dict:
    unit_rel = digest_path.relative_to(digest_path.parents[len(digest_path.parts) - digest_path.parts.index("digests") - 2]) if "digests" in digest_path.parts else digest_path.name
    record_path = out_dir / (str(unit_rel).replace(".digest.md", ".record.json"))
    record_path.parent.mkdir(parents=True, exist_ok=True)
    if record_path.exists() and not force:
        return {"unit": str(unit_rel), "status": "exists"}
    if ledger.over_cap():
        return {"unit": str(unit_rel), "status": "cap_reached"}
    digest_text = digest_path.read_text(encoding="utf-8")
    system, messages = build_messages(digest_text, codebook, rubric, variant)
    prompt_sha = sha256_text(SYSTEM_TEXT + (COMPACT_TEXT if variant == "compact" else "") + codebook + rubric + json.dumps(RECORD_SCHEMA))
    text, usage, wall = call_bedrock(client, model, system, messages, max_tokens, thinking)
    usd = cost_usd(model, usage)
    ledger.append({"unit": str(unit_rel), "model": model, "pass": pass_no, "usage": usage, "usd": round(usd, 5),
                   "wall_s": round(wall, 1), "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
    status = "read"
    problems: list[str] = []
    try:
        record = extract_json(text)
        problems = validate_basic(record, digest_text)
    except (ValueError, json.JSONDecodeError) as exc:
        record = {"parse_error": str(exc), "raw": text[:20000]}
        problems = [f"parse error: {exc}"]
        status = "read_failed"
    if problems and status == "read":
        retry_messages = messages + [
            {"role": "assistant", "content": [{"text": text}]},
            {"role": "user", "content": [{"text": "Your record failed validation:\n- " + "\n- ".join(problems[:30])
                                          + "\nFix every problem (quotes must be verbatim substrings of digest lines; every code needs evidence) and output the corrected JSON object only."}]},
        ]
        text2, usage2, wall2 = call_bedrock(client, model, system, retry_messages, max_tokens, thinking)
        usd2 = cost_usd(model, usage2)
        ledger.append({"unit": str(unit_rel), "model": model, "pass": pass_no, "usage": usage2, "usd": round(usd2, 5),
                       "wall_s": round(wall2, 1), "retry": True, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        usd += usd2
        try:
            record2 = extract_json(text2)
            problems2 = validate_basic(record2, digest_text)
            if len(problems2) < len(problems):
                record, problems = record2, problems2
        except (ValueError, json.JSONDecodeError):
            pass
        if problems:
            status = "read_with_problems"
    record["_reader"] = {"model": model, "prompt_sha256": prompt_sha, "pass": pass_no, "max_tokens": max_tokens, "thinking": thinking, "variant": variant, "digest_sha256": sha256_text(digest_text),
                         "usage": usage, "usd": round(usd, 5), "wall_s": round(wall, 1), "status": status,
                         "validation_problems": problems, "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    record_path.write_text(json.dumps(record, indent=1), encoding="utf-8")
    return {"unit": str(unit_rel), "status": status, "usd": round(usd, 4), "problems": len(problems)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_read = sub.add_parser("read")
    p_read.add_argument("--digests", type=Path, required=True)
    p_read.add_argument("--out", type=Path, required=True)
    p_read.add_argument("--model", required=True)
    p_read.add_argument("--units", type=Path, help="file with one digest path per line")
    p_read.add_argument("--include-glob", default="**/*.digest.md")
    p_read.add_argument("--concurrency", type=int, default=6)
    p_read.add_argument("--cap-usd", type=float, default=400.0)
    p_read.add_argument("--ledger", type=Path, default=ANALYSIS_ROOT / "readings" / "spend_ledger.jsonl")
    p_read.add_argument("--pass", dest="pass_no", type=int, default=1)
    p_read.add_argument("--region", default=os.environ.get("AWS_REGION", "us-east-2"))
    p_read.add_argument("--force", action="store_true")
    p_read.add_argument("--max-tokens", type=int, default=8000)
    p_read.add_argument("--thinking", default="default", help="default | disabled | budget:N")
    p_read.add_argument("--variant", default="default", choices=["default", "compact"])
    p_prompt = sub.add_parser("prompt")
    p_prompt.add_argument("--digest", type=Path, required=True)
    args = parser.parse_args()
    codebook, rubric = load_static_blocks()
    if args.cmd == "prompt":
        system, messages = build_messages(args.digest.read_text(encoding="utf-8"), codebook, rubric)
        print(json.dumps({"system": system, "messages": messages}, indent=1))
        return 0
    import boto3  # noqa: PLC0415
    from botocore.config import Config  # noqa: PLC0415
    client = boto3.client("bedrock-runtime", region_name=args.region,
                          config=Config(read_timeout=600, connect_timeout=30, retries={"max_attempts": 2}))
    if args.units:
        paths = [Path(line.strip()) for line in args.units.read_text().splitlines() if line.strip()]
    else:
        paths = sorted(args.digests.glob(args.include_glob))
    args.out.mkdir(parents=True, exist_ok=True)
    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger = Ledger(args.ledger, args.cap_usd)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        futures = [pool.submit(read_one, client, args.model, p, args.out, ledger, codebook, rubric, args.pass_no, args.force, args.max_tokens, args.thinking, args.variant) for p in paths]
        for fut in concurrent.futures.as_completed(futures):
            try:
                res = fut.result()
            except Exception as exc:  # noqa: BLE001
                res = {"status": "error", "error": f"{type(exc).__name__}: {exc}"[:300]}
            results.append(res)
            print(json.dumps(res), flush=True)
    counts = {}
    for res in results:
        counts[res["status"]] = counts.get(res["status"], 0) + 1
    print(json.dumps({"summary": counts, "ledger_total_usd": round(ledger.total, 3)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

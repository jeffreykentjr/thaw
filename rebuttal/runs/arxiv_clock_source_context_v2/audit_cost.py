#!/usr/bin/env python3
"""Reproduce the known cost of the failed pre-SDK compatibility stop.

Protect deliberate settlement of this cell's full reservation: any additional
issued/unknown request, different usage or response, or changed refusal fails.
This does not make the failed cell a valid latency source.
"""
from decimal import Decimal
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.baselines.llm_pricing import price_for
from tools.baselines.llm_providers import model_ids_match
from tools.experiments.run_level_matrix import parse_result

HERE = Path(__file__).resolve().parent

def audit():
    batch = json.loads((HERE/"report.json").read_text())
    assert batch["status"] == "stopped" and len(batch["cells"]) == 1
    assert batch["cells"][0]["status"] == "failed" and not batch["model_confirmation_admitted"]
    traces = list(HERE.glob("**/traces/*.jsonl"))
    assert len(traces) == 1
    rows = [json.loads(line) for line in traces[0].read_text().splitlines()]
    issued = [row for row in rows if row.get("sdk_request_issued") is True]
    model_rows = [row for row in rows if row.get("model_response")]
    refused = [row for row in rows if row.get("request_allowance_error")]
    assert len(issued) == len(model_rows) == len(refused) == 1 and issued[0] == model_rows[0]
    row, stop = issued[0], refused[0]
    assert stop["sdk_request_issued"] is False and stop["sdk_response"] is None and stop["sdk_request_timing"] is None
    assert stop["request_allowance_error"] == "request allowance needs unique by-ID reasoning references"
    raw = row["sdk_response"]
    assert raw["status"] == row["output_status"] == "completed"
    assert raw["id"] == row["provider_response_id"] and raw["id"]
    assert model_ids_match("openai.gpt-6-luna", raw["model"])
    known = {item["id"]: item for item in raw["output"]}
    refs = [item for item in stop["sdk_request"]["input"] if item.get("type") == "reasoning"]
    assert refs and len({item["id"] for item in refs}) == len(refs)
    assert all(item["encrypted_content"] == known[item["id"]]["encrypted_content"] for item in refs)
    usage = raw["usage"]
    prompt, output = usage["input_tokens"], usage["output_tokens"]
    details = usage["input_tokens_details"]
    cached, written = details["cached_tokens"], details["cache_write_tokens"]
    assert all(type(x) is int and x >= 0 for x in (prompt, output, cached, written))
    assert prompt > 0 and cached+written <= prompt
    assert [row[k] for k in ("tokens_prompt", "tokens_completion", "tokens_cached", "tokens_cache_write")] == [prompt, output, cached, written]
    r = row["request_allowance"]
    body = row["sdk_request"]
    inputs = len(json.dumps(body, ensure_ascii=False, allow_nan=False, sort_keys=True).encode("utf-8"))+4096
    assert r["request_index"] == 1 and r["input_token_upper_bound"] == inputs
    assert r["prior_output_tokens"] == 0 and 0 < prompt <= inputs and output <= body["max_output_tokens"]
    price = price_for("openai.gpt-6-luna")
    p, read, write, out = [Decimal(str(v)) for v in (price.input_per_mtok, price.cache_read_per_mtok,
                                                   price.cache_write_per_mtok, price.output_per_mtok)]
    cost = (p*(prompt-cached-written)+read*cached+write*written+out*output)/Decimal(1000000)
    assert Decimal(str(r["settled_request_cost_usd"])) == cost
    log = traces[0].parent.parent/"logs"/(traces[0].stem+".log")
    result, error = parse_result(log.read_text())
    assert error is None and result["outcome"] == "infrastructure_error"
    allowance = result["request_allowance"]["-1"]
    assert allowance["request_attempts"] == 1 and allowance["outstanding_reserved_upper_usd"] == 0
    assert Decimal(str(allowance["settled_cost_usd"])) == cost
    summary = json.loads(next(HERE.glob("*/summary.jsonl")).read_text())
    assert abs(Decimal(str(summary["cost_usd"]))-cost) < Decimal("1e-12")
    return dict(issued_sdk_requests=1, unissued_candidates=1, unlaunched_cells=3,
        known_modeled_cost_usd=str(cost), unknown_model_usage=False,
        source_admitted=False, model_confirmation_admitted=False,
        ledger_key="arxiv-clock-source-context-v2:luna6m_E133B50_replay_f1_nocond:seed=8002:attempt=1")

if __name__ == "__main__":
    result = audit()
    path = HERE/"cost_reconciliation.json"
    if "--check" in sys.argv:
        assert result == json.loads(path.read_text())
        print("Failed-cell cost matches original SDK receipt and unissued candidate")
    else:
        with path.open("x") as handle:
            handle.write(json.dumps(result, indent=2)+"\n")
        print(json.dumps(result, indent=2))

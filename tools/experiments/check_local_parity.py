"""Phase A acceptance check: a local (LM Studio) episode and a fake-provider
episode of the same config and arm must produce the same trace row schema and
the same system-prompt and tool-schema hashes.

The two episodes are compared by their trace files (llm_agent.py --step-log,
or the traces/ directory of a run_level_matrix.py out-dir). The check reads
the episode header of each (system_prompt_sha256, tool_schema_sha256,
config_sha256, config, clock_mode, dispatch_mode, compaction_mode,
context_budget_tokens, conversation_mode) and the union of keys over the step
rows, and reports every difference. Values that legitimately differ between
the two (model ids, endpoint, base_url_host, source, run_id, prompt_cache_key,
token counts, latencies) are excluded from the header comparison by name;
keys are compared as sets regardless of value.

Usage:
    check_local_parity.py --fake path/to/fake_trace.jsonl(.gz) \
        --local path/to/local_trace.jsonl(.gz)
Exit 0 on parity, 1 on any difference.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from episode_metrics import open_text, resolve_trace  # noqa: E402

HEADER_FIELDS = (
    "system_prompt_sha256", "tool_schema_sha256", "config_sha256", "config",
    "clock_mode", "dispatch_mode", "compaction_mode", "context_budget_tokens",
    "conversation_mode", "reasoning_effort", "max_output_tokens",
    "summary_max_output_tokens",
    "observation_char_limit", "mechanics_in_system_prompt", "trace_schema_version",
)


def load_trace(path: Path) -> tuple[dict, list[dict]]:
    rows = []
    with open_text(resolve_trace(path)) as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    if not rows or rows[0].get("record_type") != "episode_header":
        raise SystemExit(f"{path}: first record is not an episode_header")
    return rows[0], [r for r in rows[1:] if r.get("record_type") == "step"]


def compare(fake_path: Path, local_path: Path) -> dict:
    fake_header, fake_steps = load_trace(fake_path)
    local_header, local_steps = load_trace(local_path)
    header_diffs = {
        field: {"fake": fake_header.get(field), "local": local_header.get(field)}
        for field in HEADER_FIELDS
        if fake_header.get(field) != local_header.get(field)
    }
    fake_keys = set().union(*(r.keys() for r in fake_steps)) if fake_steps else set()
    local_keys = set().union(*(r.keys() for r in local_steps)) if local_steps else set()
    header_keys_only_fake = sorted(set(fake_header) - set(local_header))
    header_keys_only_local = sorted(set(local_header) - set(fake_header))
    return {
        "fake": str(fake_path), "local": str(local_path),
        "header_diffs": header_diffs,
        "header_keys_only_in_fake": header_keys_only_fake,
        "header_keys_only_in_local": header_keys_only_local,
        "row_keys_only_in_fake": sorted(fake_keys - local_keys),
        "row_keys_only_in_local": sorted(local_keys - fake_keys),
        "fake_steps": len(fake_steps), "local_steps": len(local_steps),
        "local_endpoint": local_header.get("endpoint"),
        "local_served_model": next(
            (r.get("served_model") for r in local_steps if r.get("served_model")), None
        ),
    }


def parity(report: dict) -> bool:
    return not (
        report["header_diffs"] or report["header_keys_only_in_fake"]
        or report["header_keys_only_in_local"] or report["row_keys_only_in_fake"]
        or report["row_keys_only_in_local"]
    )


def render(report: dict) -> str:
    ok = parity(report)
    lines = [f"parity: {'PASS' if ok else 'FAIL'}",
             f"fake:  {report['fake']} ({report['fake_steps']} step rows)",
             f"local: {report['local']} ({report['local_steps']} step rows, endpoint "
             f"{report['local_endpoint']}, served {report['local_served_model']})"]
    for field, values in report["header_diffs"].items():
        lines.append(f"  header {field}: fake={values['fake']!r} local={values['local']!r}")
    for name in ("header_keys_only_in_fake", "header_keys_only_in_local",
                 "row_keys_only_in_fake", "row_keys_only_in_local"):
        if report[name]:
            lines.append(f"  {name}: {', '.join(report[name])}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fake", type=Path, required=True)
    ap.add_argument("--local", type=Path, required=True)
    ap.add_argument("--json", type=Path, default=None, help="also write the report here")
    args = ap.parse_args(argv)
    report = compare(args.fake, args.local)
    if args.json:
        args.json.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    print(render(report))
    return 0 if parity(report) else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Pinned-judge blind labeling for the trajectory audit (workstream C5, #198).

The 144-run trajectory audit reported an inter-rater kappa but never recorded
the LLM judge's served model version, so the number was not reproducible. This
harness re-runs the deterministic 35-run blind sample with a single pinned
Bedrock judge (an openai.gpt-5.6-* model served through MantleProvider) and
writes provenance-complete rater metadata that records the exact served_model.

Honesty note: the judge is scored against the deterministic rule engine
(audit_trajectories._detect_flags via audit_run). The reported agreement
therefore measures RULE LEGIBILITY -- whether a reader applying the written
taxonomy to the same normalized trajectory reproduces the mechanical rule -- not
the construct validity of the taxonomy itself.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

_HERE = Path(__file__).resolve()
_AUDIT_PATH = _HERE.with_name("audit_trajectories.py")
_SPEC = importlib.util.spec_from_file_location("audit_trajectories", _AUDIT_PATH)
audit = importlib.util.module_from_spec(_SPEC)
assert _SPEC.loader
_SPEC.loader.exec_module(audit)

sys.path.insert(0, str(_HERE.parents[1] / "baselines"))
from llm_providers import MantleProvider, ProviderRequestError  # noqa: E402

ROOT = audit.ROOT
ARCHIVE = audit.ARCHIVE

# Operational definitions mirror the deterministic rule engine, in the exact
# precedence order of audit.LABELS. The judge is asked to apply them.
LABEL_DEFINITIONS = [
    (
        "provider_failure",
        "The terminal outcome is provider_failure: the model provider errored "
        "or the trace ends with no simulator terminal outcome recorded.",
    ),
    (
        "planner_adherence_failure",
        "The terminal outcome is planner_adherence_failure: the agent failed "
        "to follow the required planner protocol.",
    ),
    (
        "success",
        "The terminal outcome is a win: the episode survived to its horizon.",
    ),
    (
        "invalid_precondition_loop",
        "Three or more consecutive INVALID tool calls that share the same "
        "action name AND the same target arguments, each failing a "
        "precondition. observe calls between them do NOT break the run, but any "
        "successful (valid) productive action does.",
    ),
    (
        "observation_loop",
        "Five or more consecutive observe calls with no intervening non-observe "
        "action.",
    ),
    (
        "cancellation",
        "A new command is dispatched for an agent before its prior blocking "
        "action (gather/process/repel) would have completed, interrupting it; "
        "or a result explicitly reports the action was interrupted/cancelled "
        "because the target changed.",
    ),
    (
        "lane_neglect",
        "Terminal loss where the first subsystem lane to deplete to zero "
        "(thermal, power, or biofilter) received zero successful deposits while "
        "at least one other lane received a successful deposit.",
    ),
    (
        "productive_too_slow",
        "Terminal loss with none of the higher-precedence failures above, but "
        "the run still completed at least one valid gather AND one valid "
        "process AND one valid deposit. The agent did the right things, just "
        "too slowly.",
    ),
    (
        "unproductive_other",
        "Residual: not a win, none of the higher-precedence failures, and not "
        "productive_too_slow.",
    ),
]

SYSTEM_PROMPT = (
    "You are a trajectory auditor for a continuous-time cooperative multi-agent "
    "benchmark. You are given the terminal outcome and the full normalized "
    "action log of one episode. Assign exactly ONE primary label from the "
    "taxonomy below.\n\n"
    "Precedence rule: the primary label is the FIRST matching label in this "
    "listed order (top to bottom). Evaluate the labels in order and select the "
    "first one whose definition the trajectory satisfies.\n\n"
    "Taxonomy (in precedence order):\n"
    + "\n".join(
        f"{index + 1}. {name}: {definition}"
        for index, (name, definition) in enumerate(LABEL_DEFINITIONS)
    )
    + "\n\nAction log fields: 'step' index; 't=' simulator tick; action name; "
    "'INVALID' if the call failed its precondition (absent means valid); "
    "'tgt=' the target arguments (excluding agent id); 'rew=' reward when "
    "non-zero; 'lane=' the subsystem lane of a successful deposit; 'buf=' the "
    "thermal/power/biofilter buffer levels when observed; 'res=' a truncated "
    "result string. Count consecutive runs precisely. Call submit_label once "
    "with your chosen label."
)

SUBMIT_TOOL = {
    "type": "function",
    "function": {
        "name": "submit_label",
        "description": (
            "Record the single primary label for this trajectory, applying the "
            "taxonomy in precedence order."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "label": {
                    "type": "string",
                    "enum": list(audit.LABELS),
                    "description": "The single primary label.",
                },
                "rationale": {
                    "type": "string",
                    "description": "One sentence citing the deciding evidence.",
                },
            },
            "required": ["label"],
            "additionalProperties": False,
        },
    },
}


def build_audit_rows() -> list[dict]:
    rows = (
        audit.load_frontier_runs()
        + audit.load_guided_runs()
        + audit.load_archive_runs()
    )
    rows.sort(key=lambda row: row["run_id"])
    return rows


def resolve_trace(row: dict) -> tuple[Path, str]:
    evidence = row["evidence_file"]
    family = row["source_family"]
    if family.startswith("archived"):
        return ARCHIVE / evidence, "archive"
    kind = "guided" if family == "guided" else "frontier"
    return ROOT / evidence, kind


def normalize_for_row(row: dict) -> list[dict]:
    path, kind = resolve_trace(row)
    if kind == "archive":
        return audit.normalize_archive_rollout(path)
    return audit.normalize_structured_trace(path, guided=(kind == "guided"))


def _clip(value: object, limit: int = 160) -> str:
    text = " ".join(str(value or "").split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def render_trajectory(row: dict, actions: list[dict]) -> str:
    lines = [
        f"terminal_outcome: {row['terminal_outcome']}",
        f"source_family: {row['source_family']}",
        f"condition_id: {row['condition_id']}",
        f"action_count: {len(actions)}",
        "",
        "ACTION LOG:",
    ]
    for action in actions:
        parts = [f"step={action.get('step')}"]
        tick = action.get("tick")
        if tick is not None:
            parts.append(f"t={tick}")
        parts.append(str(action.get("name")))
        if not action.get("valid"):
            parts.append("INVALID")
        target = action.get("target")
        if target and target != "{}":
            parts.append(f"tgt={target}")
        reward = action.get("reward") or 0
        if reward:
            parts.append(f"rew={reward}")
        if action.get("deposit_lane"):
            parts.append(f"lane={action['deposit_lane']}")
        if action.get("blocking_pending"):
            parts.append("blocking_pending")
        buffers = action.get("buffers")
        if buffers:
            parts.append(
                "buf="
                + ",".join(f"{lane}:{buffers[lane]}" for lane in audit.LANES)
            )
        result = action.get("result")
        if result and str(action.get("name")) != "observe":
            parts.append(f"res={_clip(result)}")
        elif result and str(action.get("name")) == "observe":
            parts.append(f"res={_clip(result, 60)}")
        lines.append("  " + " ".join(parts))
    return "\n".join(lines)


def judge_one(
    row: dict,
    actions: list[dict],
    *,
    model: str,
    profile: str,
    region: str,
    effort: str,
    max_output_tokens: int,
    timeout_seconds: float,
    attempts: int = 4,
) -> tuple[str, str, str]:
    """Return (label, rationale, served_model) for one trajectory.

    A fresh MantleProvider is minted per trajectory so every label is an
    independent single-turn classification (no response-id chaining).
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": render_trajectory(row, actions)},
    ]
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        provider = MantleProvider(
            model=model,
            profile=profile,
            region=region,
            effort=effort,
            max_output_tokens=max_output_tokens,
            timeout_seconds=timeout_seconds,
            tool_choice={"type": "function", "name": "submit_label"},
        )
        try:
            response = provider.complete(
                messages, [SUBMIT_TOOL], timeout_seconds=timeout_seconds
            )
        except ProviderRequestError as exc:
            last_error = exc
            time.sleep(min(2 ** attempt, 20))
            continue
        served_model = response.served_model or ""
        label = None
        rationale = ""
        for call in response.tool_calls:
            if call.function.name != "submit_label":
                continue
            try:
                payload = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                continue
            candidate = payload.get("label")
            if candidate in audit.LABELS:
                label = candidate
                rationale = str(payload.get("rationale") or "")
                break
        if label is None:
            text = response.content or ""
            hits = [name for name in audit.LABELS if name in text]
            if len(hits) == 1:
                label = hits[0]
        if label is None:
            last_error = RuntimeError(
                f"no valid label in judge response for {row['run_id']}"
            )
            time.sleep(min(2 ** attempt, 20))
            continue
        if not served_model:
            raise RuntimeError(
                f"judge returned no served_model for {row['run_id']}"
            )
        return label, rationale, served_model
    raise RuntimeError(
        f"judge failed for {row['run_id']} after {attempts} attempts: "
        f"{last_error}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="openai.gpt-5.6-terra")
    parser.add_argument(
        "--profile", default=os.environ.get("AWS_PROFILE", "bedrock")
    )
    parser.add_argument("--region", default="us-east-2")
    parser.add_argument("--effort", default="low")
    parser.add_argument("--max-output-tokens", type=int, default=3000)
    parser.add_argument("--timeout-seconds", type=float, default=180.0)
    parser.add_argument(
        "--out-dir", type=Path, default=ROOT / "rebuttal" / "evidence"
    )
    parser.add_argument("--rater-id", default="c5-pinned-bedrock-judge")
    parser.add_argument(
        "--label-stem",
        default="rater_pinned_judge_c5",
        help="basename stem for the labels jsonl and metadata json",
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="debug: judge only first N rows"
    )
    args = parser.parse_args()

    if not args.model.startswith("openai.gpt-5.6-"):
        print("ERROR: pinned judge must be an openai.gpt-5.6-* model")
        return 2

    rows = build_audit_rows()
    by_run = {row["run_id"]: row for row in rows}
    sample = audit.deterministic_blind_sample(rows)
    sample_sha256 = hashlib.sha256(audit._jsonl_bytes(sample)).hexdigest()

    ordered = sample if args.limit is None else sample[: args.limit]
    print(
        f"blind sample: {len(sample)} rows, sha256={sample_sha256}",
        flush=True,
    )

    reviewed_commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=str(ROOT)
    ).decode().strip()

    labels: dict[str, str] = {}
    rationales: dict[str, str] = {}
    served_models: set[str] = set()
    started = datetime.datetime.now(datetime.timezone.utc)
    for index, srow in enumerate(ordered, 1):
        run_id = srow["run_id"]
        full = by_run[run_id]
        actions = normalize_for_row(full)
        label, rationale, served = judge_one(
            srow,
            actions,
            model=args.model,
            profile=args.profile,
            region=args.region,
            effort=args.effort,
            max_output_tokens=args.max_output_tokens,
            timeout_seconds=args.timeout_seconds,
        )
        labels[run_id] = label
        rationales[run_id] = rationale
        served_models.add(served)
        rule_label = full["primary_label"]
        mark = "==" if label == rule_label else "!="
        print(
            f"[{index:2d}/{len(ordered)}] {label:26s} {mark} rule:{rule_label:24s}"
            f" ({served}) {run_id[-48:]}",
            flush=True,
        )

    if len(served_models) != 1:
        raise RuntimeError(
            f"judge served more than one model version: {sorted(served_models)}"
        )
    served_model = served_models.pop()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    label_rows = [
        {"run_id": run_id, "label": labels[run_id], "rationale": rationales[run_id]}
        for run_id in sorted(labels)
    ]
    labels_path = args.out_dir / f"{args.label_stem}.jsonl"
    labels_path.write_bytes(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in label_rows).encode()
    )

    metadata = {
        "rater_id": args.rater_id,
        "session_id": str(uuid.uuid4()),
        "labeled_at": started.isoformat(),
        "reviewed_commit": reviewed_commit,
        "blind_sample_sha256": sample_sha256,
        "independent": True,
        "model": args.model,
        "model_version": served_model,
        "provider": "bedrock-mantle",
        "region": args.region,
        "reasoning_effort": args.effort,
    }
    metadata_path = args.out_dir / f"{args.label_stem}_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")

    # Validate the record round-trips through the audit schema.
    audit._read_rater_metadata(metadata_path, sample_sha256)

    # Agreement against the deterministic rule engine (RULE LEGIBILITY).
    ordered_ids = sorted(labels)
    judge_values = [labels[run_id] for run_id in ordered_ids]
    rule_values = [by_run[run_id]["primary_label"] for run_id in ordered_ids]
    agreements = sum(a == b for a, b in zip(judge_values, rule_values))
    kappa = audit.cohen_kappa(judge_values, rule_values)
    report = {
        "n": len(ordered_ids),
        "raw_agreement": agreements / len(ordered_ids),
        "cohen_kappa_vs_rule_engine": kappa,
        "agreements": agreements,
        "served_model": served_model,
        "model": args.model,
        "blind_sample_sha256": sample_sha256,
        "reviewed_commit": reviewed_commit,
        "disagreements": [
            {
                "run_id": run_id,
                "judge": labels[run_id],
                "rule_engine": by_run[run_id]["primary_label"],
            }
            for run_id in ordered_ids
            if labels[run_id] != by_run[run_id]["primary_label"]
        ],
    }
    report_path = args.out_dir / f"{args.label_stem}_agreement.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    print(
        f"\nserved_model={served_model}\n"
        f"n={report['n']} raw_agreement={report['raw_agreement']:.4f} "
        f"cohen_kappa_vs_rule_engine="
        f"{'None' if kappa is None else f'{kappa:.4f}'}",
        flush=True,
    )
    print(labels_path)
    print(metadata_path)
    print(report_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

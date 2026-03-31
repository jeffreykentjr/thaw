#!/usr/bin/env python3
"""Canonical per-tool-call trace schema helpers."""

import json


def summarize_base_status(base_status: dict | None) -> dict | None:
    if not isinstance(base_status, dict):
        return None
    summary = {}
    for key, value in base_status.items():
        if isinstance(value, dict):
            summary[key] = {}
            for subkey, subvalue in value.items():
                if isinstance(subvalue, float):
                    summary[key][subkey] = round(subvalue, 6)
                else:
                    summary[key][subkey] = subvalue
        elif isinstance(value, float):
            summary[key] = round(value, 6)
        else:
            summary[key] = value
    return summary


def summarize_corruption_state(all_obs: dict | None) -> dict | None:
    if not isinstance(all_obs, dict):
        return None
    states = {}
    for agent_id, obs in sorted(all_obs.items()):
        if not isinstance(obs, dict):
            continue
        self_state = obs.get("self_state") or {}
        states[str(agent_id)] = {
            "corruption_phase": self_state.get("corruption_phase"),
            "biosphere_exposure": round(float(self_state.get("biosphere_exposure", 0.0)), 6),
        }
    return states or None


def _json_string(value):
    if value is None:
        return None
    if isinstance(value, str):
        return value
    return json.dumps(value, sort_keys=True)


def build_trace_entry(
    *,
    source: str,
    run_id=None,
    rollout_id=None,
    model=None,
    config=None,
    seed=None,
    condition_id=None,
    prompt_variant=None,
    synchronous=None,
    step=None,
    tick_before=None,
    tick_after=None,
    agent_id=None,
    action_name=None,
    tool_args=None,
    action_valid=None,
    action_result=None,
    wall_clock_ms=None,
    reward=None,
    terminal=False,
    buffer_snapshot=None,
    final_corruption_state=None,
    llm_reasoning=None,
    extra=None,
):
    entry = {
        "source": source,
        "run_id": run_id,
        "rollout_id": rollout_id,
        "model": model,
        "config": config,
        "seed": seed,
        "condition_id": condition_id,
        "prompt_variant": prompt_variant,
        "synchronous": synchronous,
        "step": step,
        "tick_before": tick_before,
        "tick_after": tick_after,
        "agent_id": agent_id,
        "action_name": action_name,
        "tool_args_json": _json_string(tool_args),
        "action_valid": action_valid,
        "action_result": action_result,
        "wall_clock_ms": wall_clock_ms,
        "reward": reward,
        "terminal": terminal,
        "buffer_snapshot": summarize_base_status(buffer_snapshot),
        "final_corruption_state": final_corruption_state,
        "llm_reasoning": llm_reasoning,
    }
    if final_corruption_state is None:
        entry["final_corruption_state"] = summarize_corruption_state(extra.get("all_obs") if extra else None)
    if extra:
        for key, value in extra.items():
            if key == "all_obs":
                continue
            entry[key] = value
    return entry

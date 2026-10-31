"""Build the dated arXiv run inventory from committed run records.

This is an audit aid, not a paper gate. It never starts a simulator or a model.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import tomllib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "rebuttal" / "runs"
DOCS = ROOT / "docs" / "reboot"
CUTOFF = datetime.fromisoformat("2026-09-23T01:02:56+00:00")

ARM_FIELDS = [
    "campaign", "source_batch", "purpose", "condition_id", "scenario", "team_size",
    "team_size_evidence", "model_conversations", "model_controlled_scientists",
    "scripted_teammates", "scripted_seat_policy", "controller_architecture",
    "message_channel", "clock_structure", "assigned_ticks", "gate_k_ticks",
    "gate_budget", "model", "reasoning_effort", "context_budget_tokens", "context_summary_cap",
    "condition_header", "division_hint", "wake_on_message", "provider",
    "retained_episodes", "retained_unique_seeds", "recorded_attempts", "excluded_attempts",
    "censored_attempts", "seed_set", "first_manifest_created_utc", "source_files",
]
PROBE_FIELDS = [
    "source_file", "purpose", "scenario", "scenario_committed", "team_size",
    "team_size_evidence", "model_conversations", "scripted_teammates",
    "scripted_policy", "probe_settings", "message_channel", "clock_structure",
    "gate_k_ticks", "gate_budget", "recorded_rows", "successful_rows", "seed_set",
]
LEGACY_FIELDS = [
    "run_group_id", "scenario", "team_size", "model_conversations",
    "model_controlled_scientists", "scripted_teammates",
    "controller_architecture", "message_channel", "clock_structure",
    "charge_rate_hz", "model", "reasoning_effort", "retained_episodes",
    "excluded_seed_zero", "excluded_infrastructure", "excluded_budget",
    "excluded_prefix", "source_batches", "source_ledger",
]
RULE_FIELDS = [
    "source_file", "scenario", "team_size", "set", "model", "provider",
    "episode_model_controllers", "models_queried",
    "model_controlled_scientists", "scripted_teammates",
    "clock_structure", "questions_per_repetition", "repetitions",
    "correct_per_repetition", "passed", "prompt_variant",
]
BENCH_FIELDS = [
    "source_file", "purpose", "scenario", "team_size", "instances",
    "model_conversations", "scripted_teammates", "clock_structure",
    "ticks_per_step", "requested_steps_per_instance",
    "completed_steps_per_instance", "aggregate_sim_ticks_per_second", "status",
]


def read_json_lines(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def option(command: list[str], name: str) -> str:
    try:
        i = command.index(name)
    except ValueError:
        return ""
    return command[i + 1] if i + 1 < len(command) else ""


def command_for(manifest: dict, condition_id: str) -> list[str]:
    for invocation in manifest.get("invocations") or []:
        if condition_id in (invocation.get("conditions") or []):
            return invocation.get("runner_command") or []
    return manifest.get("runner_command") or []


def scenario_path(name: str) -> Path:
    name = name.removeprefix("episodes/").removesuffix(".toml")
    return ROOT / "episodes" / f"{name}.toml"


def team_size(name: str) -> tuple[str, str]:
    path = scenario_path(name)
    if not path.is_file():
        return "", "scenario file absent"
    with path.open("rb") as stream:
        count = tomllib.load(stream).get("agents", {}).get("count")
    if type(count) is not int or count < 1:
        raise ValueError(f"Invalid agents.count in {path}")
    return str(count), rel(path)


def purpose(name: str, campaign: str) -> str:
    if campaign.startswith("reboot_p0"):
        return "central versus separate controllers"
    if campaign.startswith("reboot_roster"):
        return "model roster and serving check"
    if campaign.startswith("reboot_gpt6"):
        return "GPT-6 serving and effort check"
    if campaign.startswith("reboot_p1_armcheck"):
        return "limited-sight clock and reference check"
    if campaign.startswith("reboot_p1_phaseA_a6"):
        return "limited-sight delay probe"
    if campaign.startswith("reboot_p1_phaseA_a7"):
        return "limited-sight fake reference"
    if campaign.startswith("reboot_p1_phaseA"):
        return "limited-sight scripted calibration"
    if campaign.startswith("reboot_p1_B0"):
        return "limited-sight model arm selection"
    if campaign.startswith("reboot_p1_B1") or campaign.startswith("reboot_p1_B2"):
        return "limited-sight model gate"
    if campaign.startswith("reboot_p1_B3"):
        return "limited-sight descriptive arms"
    if campaign.startswith("reboot_p2_phaseA"):
        return "changing-world scripted calibration or probe"
    if campaign.startswith("reboot_p2_phaseB") or campaign.startswith("reboot_p2_terra"):
        return "changing-world and separated-lanes model arms"
    if campaign.startswith("reboot_p3"):
        return "wildlife and message model arms"
    if campaign.startswith("reboot_p4"):
        return "harmful-teammate model arms or fake check"
    if campaign.startswith("arxiv_supplementary"):
        return "arXiv summary-length or all-modifier extension"
    if campaign.startswith("arxiv_supp_v1"):
        return "arXiv four-scientist or fork-source run"
    if "fog" in name.lower():
        return "limited sight"
    return "development probe"


def probe_purpose(folder: str) -> str:
    if folder.startswith("p1"):
        return "limited-sight development probe"
    if folder.startswith("p2"):
        return "changing-world and separated-lanes development probe"
    if folder.startswith("p3"):
        return "wildlife development probe"
    if folder.startswith("p4"):
        return "harmful-teammate development probe"
    if folder == "e5_calib":
        return "four-scientist scripted calibration"
    raise ValueError(f"Unexpected probe folder: {folder}")


def clock_from(row: dict, command: list[str]) -> tuple[str, str, str, str]:
    nominal = row.get("cadence_nominal") or {}
    mode = nominal.get("mode") or row.get("clock_mode") or ""
    assigned = nominal.get("ticks") or option(command, "--llm-assigned-latency-ticks")
    cadence = row.get("cadence_arm") or ""
    if mode == "assigned_latency" or (assigned and "assigned" in cadence):
        return "paused clock; assigned command delay", str(assigned), "", ""
    if mode == "paused" or cadence == "paused":
        return "paused clock; controller advances ticks", "", "", ""
    if mode == "injected_latency" or row.get("clock_mode") == "injected_latency":
        return "paused clock; delay sampled from latency pool", "", "", ""
    if mode in ("replay", "own_latency") or row.get("clock_mode") in ("replay", "own_latency"):
        return "world advances from measured model latency", "", "", ""
    if row.get("stratum") == "scripted" or row.get("clock_mode") == "manual":
        k = nominal.get("k")
        if k is None:
            match = re.search(r"(?:^|_)k(\d+)$", cadence)
            k = match.group(1) if match else ""
        scope = row.get("gate_scope") or ("per scientist" if "per_agent" in cadence else "shared team")
        return "scripted command-gap gate", "", str(k), str(scope)
    return str(row.get("clock_mode") or mode or "unrecorded"), "", "", ""


def scripted_seat_spec(command: list[str]) -> str:
    spec = option(command, "--llm-scripted-seat")
    if not spec:
        return ""
    rate = option(command, "--llm-scripted-seat-mistake-rate")
    if rate:
        spec += f"; mistake rate {rate}"
        schedule = option(command, "--llm-scripted-seat-mistake-schedule")
        if schedule:
            spec += f" by {schedule} schedule"
    return spec


def scripted_seat_count(spec: str) -> int:
    if not spec:
        return 0
    return len(spec.split(";", 1)[0].split("+"))


def model_from(row: dict, manifest: dict, provider: str) -> str:
    if row.get("stratum") != "llm" or provider == "fake":
        return ""
    if row.get("served_model"):
        return row["served_model"]
    alias = row.get("controller")
    return (manifest.get("controllers") or {}).get("llm", {}).get(alias, alias or "")


def seed_label(seeds: set[int]) -> str:
    ordered = sorted(seeds)
    if not ordered:
        return ""
    if ordered == list(range(ordered[0], ordered[-1] + 1)):
        return str(ordered[0]) if len(ordered) == 1 else f"{ordered[0]}-{ordered[-1]}"
    return ";".join(str(x) for x in ordered)


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build_arms() -> list[dict]:
    attempts: dict[tuple[str, int], dict] = {}
    sources: dict[tuple[str, int], set[str]] = defaultdict(set)
    manifests: dict[str, dict] = {}
    for path in sorted(RUNS.rglob("summary.jsonl*")):
        if path.name not in ("summary.jsonl", "summary.jsonl.gz"):
            continue
        campaign = path.relative_to(RUNS).parts[0]
        if not (campaign.startswith("reboot_") or campaign.startswith("arxiv_supp")):
            continue
        manifest_path = path.parent / "manifest.json"
        manifest = manifests.setdefault(rel(manifest_path), json.loads(manifest_path.read_text()))
        created = datetime.fromisoformat(manifest["created"])
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        if created < CUTOFF:
            continue
        for row in read_json_lines(path):
            key = (row["run_id"], int(row["attempt"]))
            if key in attempts and attempts[key]["row"] != row:
                raise ValueError(f"Conflicting summary for {key}")
            attempts.setdefault(key, {"row": row, "campaign": campaign, "manifest": manifest})
            sources[key].add(rel(path))
    summary_caps: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for item in attempts.values():
        row, campaign = item["row"], item["campaign"]
        cap = row.get("summary_max_output_tokens")
        if cap:
            summary_caps[(campaign, row["condition_id"], row.get("config") or "")].add(str(cap))
    groups: dict[tuple, dict] = {}
    for key, item in attempts.items():
        row, campaign, manifest = item["row"], item["campaign"], item["manifest"]
        command = command_for(manifest, row["condition_id"])
        provider = (manifest.get("llm_instrument") or {}).get("provider") if row.get("stratum") == "llm" else ""
        provider = provider or (option(command, "--llm-provider") if row.get("stratum") == "llm" else "")
        config = row.get("config") or ""
        count, count_evidence = team_size(config)
        if not count:
            raise ValueError(f"Missing scenario for run summary: {config}")
        n = int(count)
        seat_spec = scripted_seat_spec(command) if row.get("stratum") == "llm" else ""
        scripted = scripted_seat_count(seat_spec)
        if scripted > n:
            raise ValueError(f"Too many scripted seats in {key}: {seat_spec}")
        architecture = row.get("architecture") or ("scripted team" if row.get("stratum") == "scripted" else "")
        if row.get("stratum") == "llm" and not architecture:
            architecture = "per-agent" if "peragent" in row["condition_id"] else "centralized"
        if row.get("stratum") == "scripted":
            scripted = n
            conversations = 0
            model_seats = 0
            messaging = "scripted policy dependent"
        elif provider == "fake":
            scripted = n
            conversations = 0
            model_seats = 0
            messaging = option(command, "--messaging") or ("on" if "peragentmsg" in row["condition_id"] else "off")
            messaging = "on" if messaging == "on-nowake" else messaging
            architecture += " (fake controller)"
        else:
            model_seats = n - scripted
            conversations = 1 if architecture == "centralized" else model_seats
            messaging = option(command, "--messaging") or ("on" if "peragentmsg" in row["condition_id"] else "off")
            messaging = "on" if messaging == "on-nowake" else messaging
        clock, assigned, gate_k, gate_scope = clock_from(row, command)
        model = model_from(row, manifest, provider)
        effort = row.get("reasoning_effort") or (manifest.get("llm_instrument") or {}).get("reasoning_effort") or ""
        summary_cap = row.get("summary_max_output_tokens") or option(command, "--llm-summary-max-output-tokens") or ""
        if not summary_cap:
            possible = summary_caps[(campaign, row["condition_id"], config)]
            if len(possible) == 1:
                summary_cap = next(iter(possible))
        header = option(command, "--llm-condition-header") or ("off" if "nocond" in row["condition_id"] else "on")
        hint = option(command, "--llm-division-hint") or ("off" if "nohint" in row["condition_id"] else "on")
        wake = option(command, "--wake-on-message") or ("off" if "nowake" in row["condition_id"] else "on")
        if provider == "fake":
            fake_policy = option(command, "--llm-fake-policy") or "unrecorded fake policy"
            scripted_policy = fake_policy + (f"; {seat_spec}" if seat_spec else "")
        elif seat_spec:
            scripted_policy = seat_spec
        elif scripted:
            scripted_policy = row.get("controller") or ""
        else:
            scripted_policy = ""
        source_batch = row.get("batch_id") or row["run_id"].rsplit("/seed-", 1)[0]
        context_budget = row.get("context_budget_tokens") or (manifest.get("llm_instrument") or {}).get("context_budget_tokens") or ""
        group_key = (
            campaign, source_batch, row["condition_id"], config, row.get("controller") or "", provider,
            architecture, messaging, clock, assigned, gate_k, gate_scope, model,
            effort, str(context_budget), str(summary_cap), scripted_policy, header, hint, wake,
        )
        group = groups.setdefault(group_key, {
            "campaign": campaign, "source_batch": source_batch, "purpose": purpose(config, campaign),
            "condition_id": row["condition_id"], "scenario": config,
            "team_size": count, "team_size_evidence": count_evidence,
            "model_conversations": conversations, "model_controlled_scientists": model_seats,
            "scripted_teammates": scripted, "scripted_seat_policy": scripted_policy,
            "controller_architecture": architecture, "message_channel": messaging,
            "clock_structure": clock, "assigned_ticks": assigned,
            "gate_k_ticks": gate_k, "gate_budget": gate_scope, "model": model,
            "reasoning_effort": effort, "context_budget_tokens": context_budget, "context_summary_cap": summary_cap,
            "condition_header": header, "division_hint": hint, "wake_on_message": wake,
            "provider": provider, "_attempts": [], "_sources": set(), "_first": manifest.get("created", ""),
        })
        group["_attempts"].append(row)
        group["_sources"].update(sources[key])
        group["_first"] = min(group["_first"], manifest.get("created", ""))
    output = []
    for group in groups.values():
        rows = group.pop("_attempts")
        by_run: dict[str, list[dict]] = defaultdict(list)
        for row in rows:
            by_run[row["run_id"]].append(row)
        retained_seeds = []
        for attempts_for_run in by_run.values():
            completed = [r for r in attempts_for_run
                         if r.get("termination_class") == "terminal"
                         and not r.get("infra_excluded") and not r.get("censor_reason")]
            if completed:
                retained_seeds.append(int(max(completed, key=lambda r: int(r["attempt"]))["seed"]))
        excluded = sum(bool(r.get("infra_excluded") or r.get("censor_reason") in ("provider_failure", "infrastructure_failure")) for r in rows)
        censored = sum(bool(r.get("censored") or r.get("termination_class") == "right_censored") for r in rows)
        group["retained_episodes"] = len(retained_seeds)
        group["retained_unique_seeds"] = len(set(retained_seeds))
        group["recorded_attempts"] = len(rows)
        group["excluded_attempts"] = excluded
        group["censored_attempts"] = censored
        group["seed_set"] = seed_label({int(row["seed"]) for row in rows})
        group["first_manifest_created_utc"] = group.pop("_first")
        group["source_files"] = ";".join(sorted(group.pop("_sources")))
        output.append(group)
    output += build_p4_fake_arms()
    output.sort(key=lambda x: (x["first_manifest_created_utc"] or "9999", x["campaign"], x["condition_id"], x["provider"]))
    return output


def build_p4_fake_arms() -> list[dict]:
    """The free harmful-teammate cadence check predates the matrix manifest format."""
    path = RUNS / "reboot_p4_phaseA_free_v1" / "a7_summary.jsonl"
    output = []
    for row in read_json_lines(path):
        result = row["results"][0]
        config = row["config"]
        count, evidence = team_size(config)
        if count != "3" or result.get("provider") != "fake":
            raise ValueError(f"Unexpected A7 row in {path}: {config}")
        command = row["command"]
        assigned = str(row["assigned_ticks"])
        if assigned != option(command, "--assigned-latency-ticks"):
            raise ValueError(f"A7 charge mismatch in {path}: {config}")
        output.append({
            "campaign": "reboot_p4_phaseA_free_v1", "source_batch": "reboot_p4_phaseA_free_v1",
            "purpose": "harmful-teammate fake-controller cadence check",
            "condition_id": result["condition_id"], "scenario": config,
            "team_size": count, "team_size_evidence": evidence,
            "model_conversations": 0, "model_controlled_scientists": 0,
            "scripted_teammates": 3,
            "scripted_seat_policy": f"{option(command, '--fake-policy')} plus {option(command, '--scripted-seat')}",
            "controller_architecture": "per-agent (fake controller)",
            "message_channel": option(command, "--messaging") or "off",
            "clock_structure": "paused clock; assigned command delay",
            "assigned_ticks": assigned, "gate_k_ticks": "", "gate_budget": "",
            "model": "", "reasoning_effort": "", "context_summary_cap": "",
            "condition_header": option(command, "--condition-header") or "",
            "division_hint": option(command, "--division-hint") or "",
            "wake_on_message": option(command, "--wake-on-message") or "default",
            "provider": "fake",
            "retained_episodes": int(row["returncode"] == 0 and result.get("scheduler_stop") in ("finished", "halted")),
            "retained_unique_seeds": int(row["returncode"] == 0 and result.get("scheduler_stop") in ("finished", "halted")),
            "recorded_attempts": 1, "excluded_attempts": 0, "censored_attempts": 0,
            "seed_set": str(row["seed"]), "first_manifest_created_utc": "",
            "source_files": rel(path),
        })
    return output


def build_probes() -> list[dict]:
    paths = []
    for folder in ("p1_probes", "p2_probes", "p2_wp1", "p3_probes", "p3_wp2", "p4_probes", "p4_wp2", "e5_calib"):
        paths += sorted((DOCS / folder).rglob("*.jsonl"))
    groups: dict[tuple, dict] = {}
    for path in paths:
        for row in read_json_lines(path):
            config = str(row.get("config") or "")
            if not config:
                continue
            count, evidence = team_size(config)
            policy = str(row.get("controller") or row.get("mode") or row.get("drop") or "unrecorded")
            scope = str(row.get("scope") or ("per scientist" if "p1_probes" in rel(path) else "unrecorded"))
            k = row.get("k")
            channel = (row.get("policy") or {}).get("comms") if isinstance(row.get("policy"), dict) else None
            if channel is None:
                channel = "scripted policy dependent"
            else:
                channel = "on" if channel else "off"
            policy_details = row.get("policy") if isinstance(row.get("policy"), dict) else {}
            settings = {
                "extra": row.get("extra"),
                "policy_mode": policy_details.get("mode"),
                "policy_memory": policy_details.get("memory"),
                "sender_filter": policy_details.get("sender_filter"),
                "false_accuser": policy_details.get("false_accuser"),
                "oracle_latency_spec": policy_details.get("oracle_latency_spec"),
            }
            settings = {key: value for key, value in settings.items() if value is not None}
            settings_json = json.dumps(settings, sort_keys=True, separators=(",", ":"))
            group_key = (rel(path), config, policy, scope, str(k), str(channel), settings_json)
            group = groups.setdefault(group_key, {
                "source_file": rel(path), "purpose": probe_purpose(path.relative_to(DOCS).parts[0]),
                "scenario": config, "scenario_committed": "yes" if count else "no",
                "team_size": count, "team_size_evidence": evidence,
                "model_conversations": 0, "scripted_teammates": count,
                "scripted_policy": policy, "probe_settings": settings_json,
                "message_channel": channel,
                "clock_structure": "scripted command-gap gate" if k is not None else "manual scripted probe",
                "gate_k_ticks": "" if k is None else k, "gate_budget": scope,
                "_rows": [],
            })
            group["_rows"].append(row)
    output = []
    for group in groups.values():
        rows = group.pop("_rows")
        group["recorded_rows"] = len(rows)
        group["successful_rows"] = sum(row.get("returncode", row.get("rc", 0)) == 0 for row in rows)
        group["seed_set"] = seed_label({int(row["seed"]) for row in rows if row.get("seed") is not None})
        output.append(group)
    output.sort(key=lambda x: (x["source_file"], x["scenario"], x["scripted_policy"], x["probe_settings"], x["gate_budget"], str(x["gate_k_ticks"])))
    return output


def build_legacy() -> list[dict]:
    cells_path = ROOT / "paper" / "data" / "ledger" / "cells.csv"
    output = []
    with cells_path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            count, _ = team_size(row["condition_id"])
            if not count:
                raise ValueError(f"Missing legacy scenario: {row['condition_id']}")
            clock = {
                "stopped": "paused clock; controller advances ticks",
                "own_latency": "world advances from measured model latency",
                "assigned_latency": "paused clock; delay sampled from latency pool",
            }[row["clock_setting"]]
            output.append({
                "run_group_id": row["run_group_id"], "scenario": row["condition_id"],
                "team_size": count, "model_conversations": 1,
                "model_controlled_scientists": count, "scripted_teammates": 0,
                "controller_architecture": "centralized", "message_channel": "off",
                "clock_structure": clock, "charge_rate_hz": row["charge_rate_hz"],
                "model": row["model_name"], "reasoning_effort": row["effort"],
                "retained_episodes": row["n"], "excluded_seed_zero": row["n_excluded_seed0"],
                "excluded_infrastructure": row["n_excluded_infra"],
                "excluded_budget": row["n_excluded_budget"],
                "excluded_prefix": row["n_excluded_prefix"],
                "source_batches": row["batches"], "source_ledger": rel(cells_path),
            })
    return output


def build_rule_checks() -> list[dict]:
    output = []
    for path in sorted(RUNS.rglob("*.json")):
        if "legibility" not in rel(path):
            continue
        campaign = path.relative_to(RUNS).parts[0]
        if not (campaign.startswith("reboot_") or campaign.startswith("arxiv_supp")):
            continue
        row = json.loads(path.read_text())
        if "questions" not in row or "config" not in row:
            continue
        count, _ = team_size(row["config"])
        if not count:
            raise ValueError(f"Missing rule-check scenario: {row['config']}")
        provider = row.get("provider") or ""
        output.append({
            "source_file": rel(path), "scenario": row["config"],
            "team_size": count, "set": row.get("set") or "",
            "model": "" if provider == "fake" else row.get("model") or "",
            "provider": provider, "episode_model_controllers": 0,
            "models_queried": int(provider != "fake"),
            "model_controlled_scientists": 0, "scripted_teammates": 0,
            "clock_structure": "static observation and questions; no episode",
            "questions_per_repetition": len(row["questions"]),
            "repetitions": row.get("repetitions") or "",
            "correct_per_repetition": ";".join(str(n) for n in row.get("correct_per_repetition") or []),
            "passed": row.get("passed"), "prompt_variant": row.get("strategy_prompt_variant") or "",
        })
    return output


def build_benchmarks() -> list[dict]:
    output = []
    for folder, description in (
        ("arxiv_supplementary_20260928/e3_throughput", "Python-bridge throughput"),
        ("arxiv_throughput_20260929", "ticks-per-step throughput"),
    ):
        for path in sorted((RUNS / folder).glob("*rep*.json")):
            row = json.loads(path.read_text())
            count, _ = team_size(row["config"])
            if not count:
                raise ValueError(f"Missing benchmark scenario: {row['config']}")
            ticks_per_step = row.get("ticks_per_step") or 1
            output.append({
                "source_file": rel(path), "purpose": description, "scenario": row["config"],
                "team_size": count, "instances": row["instances"],
                "model_conversations": 0, "scripted_teammates": 0,
                "clock_structure": "manual ticks with empty command batches",
                "ticks_per_step": ticks_per_step,
                "requested_steps_per_instance": row["requested_steps_per_instance"],
                "completed_steps_per_instance": row["completed_steps_per_instance"],
                "aggregate_sim_ticks_per_second": row["aggregate_sim_ticks_per_second"],
                "status": row["status"],
            })
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=DOCS)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    arms, probes, legacy = build_arms(), build_probes(), build_legacy()
    checks, benchmarks = build_rule_checks(), build_benchmarks()
    write_csv(args.out_dir / "arxiv_run_arms.csv", ARM_FIELDS, arms)
    write_csv(args.out_dir / "arxiv_scripted_probes.csv", PROBE_FIELDS, probes)
    write_csv(args.out_dir / "arxiv_legacy_timing_arms.csv", LEGACY_FIELDS, legacy)
    write_csv(args.out_dir / "arxiv_rule_checks.csv", RULE_FIELDS, checks)
    write_csv(args.out_dir / "arxiv_benchmarks.csv", BENCH_FIELDS, benchmarks)
    print(f"{len(arms)} reboot arm rows, {len(probes)} probe rows, {len(legacy)} legacy timing rows, {len(checks)} rule checks, {len(benchmarks)} benchmarks")


if __name__ == "__main__":
    main()

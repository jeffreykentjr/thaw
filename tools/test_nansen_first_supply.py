"""Nansen supplies are winnable through the human seat and its default teammates."""

from pathlib import Path
import contextlib
import copy
import io
import json
import sys
import tomllib
from unittest import mock

import pytest

pytestmark = [pytest.mark.local_validation]

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tools/baselines"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from openreward import sim_manager
import llm_agent
import seat_bot

EPISODE = ROOT / "episodes/nansen_first_supply.toml"


class _HeatSupplyBrain(seat_bot.ViewBrain):
    """Only seat-filtered messages, using the same tools as the browser."""

    def __init__(self, passive=False):
        super().__init__()
        self.passive = passive
        self.delivered = False
        self.commands = []

    def decide(self, turn, state):
        tools = set(turn["tools"])
        if self.passive or self.delivered:
            assert "advance_ticks" in tools
            command = "advance_ticks", {"ticks": 512}
        else:
            filtered = copy.deepcopy(state)
            offers = filtered["view"]["obs"]["available_actions"]
            offers["can_gather"] = [node for node in offers.get("can_gather", [])
                                    if node["resource_type"] == "GeothermalOre"]
            command = super().decide(turn, filtered)
            tool, arguments = command
            assert tool in tools
            if tool == "deposit":
                self.delivered = True
            assert tool in {"gather", "process", "deposit", "wait_for", "advance_ticks"}
        self.commands.append(command)
        return command


def _play(tmp_path, tag, passive=False):
    # Retain the complete episode and its seed. No inventory injection,
    # teleportation, alternate config, or direct wire actions enter this path.
    config = tomllib.loads(EPISODE.read_text())
    assert config["agents"]["count"] == 4
    assert len(config["scenario"]["success_criteria"]) == 3
    brain = _HeatSupplyBrain(passive)
    trace = tmp_path / f"{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", "nansen_first_supply", "--seed", str(config["seed"]),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic-comms",
        "--messaging", "on", "--wake-on-message", "on", "--condition-header", "off",
        "--human-seat", "0", "--seat-bot", "view",
        "--seat-auto-wait", "off", "--seat-pace-tps", "0",
        "--scripted-seat", "1:heuristic-comms",
        "--scripted-seat", "2:heuristic-comms",
        "--scripted-seat", "3:heuristic-comms",
        "--max-steps", "0", "--step-log", str(trace),
        "--run-id", f"nansen/{tag}",
    ]
    output = io.StringIO()
    with mock.patch.object(sys, "argv", argv), \
            mock.patch.object(seat_bot, "ViewBrain", return_value=brain), \
            contextlib.redirect_stdout(output):
        llm_agent.main()
    result_lines = [line.removeprefix("RESULT_JSON: ")
                    for line in output.getvalue().splitlines()
                    if line.startswith("RESULT_JSON: ")]
    assert len(result_lines) == 1, output.getvalue()[-3000:]
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    return json.loads(result_lines[0]), brain, rows


def test_browser_supply_path_and_default_teammates_win_twice(tmp_path):
    try:
        sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")
    first, human, rows = _play(tmp_path, "first")
    repeated, repeated_human, _ = _play(tmp_path, "repeated")
    passive, passive_human, _ = _play(tmp_path, "no_human_supplies", passive=True)
    assert first["outcome"] == repeated["outcome"] == "win"
    assert first["survival_ticks"] == repeated["survival_ticks"] == 3600
    assert {tool for tool, _ in human.commands} >= {"gather", "process", "deposit"}
    assert human.delivered and repeated_human.delivered
    for seat in (1, 2, 3):
        actions = {row.get("action_name") for row in rows if row.get("agent_id") == seat}
        assert {"gather", "process", "deposit"} <= actions
    # With no human supplies, default teammates maintain power and filtration
    # but never supply the heat goal assigned to the human's policy slot.
    assert passive["outcome"] != "win"
    assert not passive_human.delivered
    assert {tool for tool, _ in passive_human.commands} == {"advance_ticks"}

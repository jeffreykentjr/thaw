"""Distinct source runs and context budgets must survive inventory grouping."""

import importlib.util
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def arms():
    spec = importlib.util.spec_from_file_location(
        "build_arxiv_run_inventory", ROOT / "tools/experiments/build_arxiv_run_inventory.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build_arms()


def test_context_budget_bridge_keeps_both_completed_seed_blocks(arms):
    selected = [row for row in arms
                if row["source_batch"] in {
                    "reboot_p2_phaseB_v1_b0_bridge40", "reboot_p2_phaseB_v1_b0_bridge120"}]
    assert len(selected) == 2
    assert {int(row["context_budget_tokens"]) for row in selected} == {40000, 120000}
    assert sum(row["retained_episodes"] for row in selected) == 20
    assert {row["seed_set"] for row in selected} == {"11-20"}


def test_repeated_roster_seed_in_a_distinct_batch_is_a_separate_run(arms):
    selected = [row for row in arms if row["campaign"] == "reboot_roster_bridges_v1"
                and "luna6hi_r60_" in row["source_batch"]]
    assert sum(row["retained_episodes"] for row in selected) == 6
    assert len(selected) == 4
    assert {row["source_batch"].rsplit("_", 1)[1]: row["retained_episodes"]
            for row in selected} == {"a": 2, "b": 2, "c": 1, "d": 1}


def test_completed_run_total_does_not_collapse_repeated_seeds(arms):
    assert sum(row["retained_episodes"] for row in arms) == 10487
    assert sum(row["recorded_attempts"] for row in arms) == 11050
    assert sum(row["excluded_attempts"] for row in arms) == 554
    assert sum(row["censored_attempts"] for row in arms) == 9
    assert all(row["retained_unique_seeds"] <= row["retained_episodes"] for row in arms)

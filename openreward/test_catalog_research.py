"""The numeric team catalog can finish a generated research objective."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
import toml

from openreward.catalog_actions import CatalogMapper, RESEARCH_NODE_CAPACITY
from openreward.gymnasium_catalog_single import ThawCatalogSeatEnv
from openreward.pettingzoo_catalog_parallel import ThawCatalogParallelEnv
from openreward.sim_manager import _find_thaw_sim_binary
from tools.generate_tech_graph import generate, generate_tree, load_config


def _rows(view, kind, *, item=None, recipe=None, target=None):
    rows = np.flatnonzero((view["candidate_mask"] == 1)
                          & (view["candidate_kinds"] == kind))
    if item is not None:
        rows = [row for row in rows if view["candidate_features"][row, 3] == item]
    if recipe is not None:
        rows = [row for row in rows if view["candidate_recipe_codes"][row] == recipe]
    if target is not None:
        rows = [row for row in rows if view["candidate_target_ids"][row] == target]
    return list(rows)


@pytest.mark.local_validation
def test_generated_research_goal_from_numeric_catalog(tmp_path):
    try:
        _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")
    report = generate(Path("generator_configs/tech_train_v1.json"), 7,
                      tmp_path / "research")
    with ThawCatalogSeatEnv(report["episode"]) as single:
        seat_view, _ = single.reset(seed=7)
        assert single.observation_space.contains(seat_view)
        assert seat_view["research_goal"][:5].tolist() == [0, 1, 1, 1, 1]
    with ThawCatalogParallelEnv(report["episode"]) as env:
        observations, _ = env.reset(seed=7)
        agents = env.possible_agents

        def view():
            return observations[agents[0]]

        def step(row=1):
            nonlocal observations
            observations, rewards, terminated, truncated, infos = env.step({
                agents[0]: int(row), agents[1]: 0,
            })
            assert all(env.observation_space(agent).contains(observations[agent])
                       for agent in agents)
            return rewards, terminated, truncated, infos

        def until(predicate, phase):
            for _ in range(700):
                if predicate():
                    return
                step()
            raise AssertionError(
                f"research catalog stalled during {phase}: zone="
                f"{view()['current_zone_index'][0]}, moves="
                f"{[(int(view()['candidate_target_ids'][row])) for row in _rows(view(), 2)]}, "
                f"process={[(int(view()['candidate_features'][row, 3]), int(view()['candidate_recipe_codes'][row])) for row in _rows(view(), 4)]}, "
                f"inventory={view()['inventory_items'].tolist()}")

        initial = view()
        assert initial["research_node_mask"][:5].tolist() == [1] * 5
        assert initial["research_goal"][:5].tolist() == [0, 1, 1, 1, 1]
        assert initial["research_unlocked"][:5].tolist() == [1, 0, 0, 0, 0]
        assert initial["research_trigger_codes"][:5].tolist() == [1, 2, 3, 2, 3]
        assert initial["research_prerequisites"][1, 0] == 1
        assert int(initial["research_prerequisites"][3, :2].sum()) == 1
        assert "wire_json" not in initial

        # Item codes in the catalog: ore=1, crystal=2, heat cell=4, fuel rod=5.
        for zone, raw, product, recipe in ((1, 1, 4, 0), (3, 2, 5, 0)):
            until(lambda: bool(_rows(view(), 2, target=zone)), f"route to zone {zone}")
            step(_rows(view(), 2, target=zone)[0])
            until(lambda: bool(_rows(view(), 3, item=raw)), f"travel to zone {zone}")
            for count in (1, 2):
                step(_rows(view(), 3, item=raw)[0])
                until(lambda: int(np.sum(view()["inventory_items"][:, 0] == raw)) >= count,
                      f"gather {raw}")
            until(lambda: bool(_rows(view(), 2, target=0)), "route home")
            step(_rows(view(), 2, target=0)[0])
            until(lambda: view()["current_zone_index"][0] == 0 and
                  bool(_rows(view(), 4, item=raw, recipe=recipe)),
                  f"return with {raw}")
            for count in (1, 2):
                step(_rows(view(), 4, item=raw, recipe=recipe)[0])
                until(lambda: int(np.sum(view()["inventory_items"][:, 0] == product)) >= count,
                      f"process {raw}")

        for index, product in enumerate((4, 5, 4, 5), start=1):
            step(_rows(view(), 5, item=product, target=0)[0])
            until(lambda: bool(view()["research_unlocked"][index]),
                  f"commit node {index}")
            for agent in agents:
                assert observations[agent]["research_unlocked"][:5].tolist() == (
                    [1] * (index + 1) + [0] * (4 - index))

        saved = env.save_snapshot()
        step()
        restored, _ = env.restore_snapshot(saved)
        assert all(restored[agent]["research_unlocked"][:5].tolist() == [1] * 5
                   for agent in agents)
        observations = restored
        while env.agents:
            rewards, terminated, truncated, infos = step()
        assert all(rewards[agent] == 1.0 for agent in agents)
        assert all(terminated.values()) and not any(truncated.values())
        assert all(infos[agent]["team_result"]["outcome"] == "win"
                   for agent in agents)


def test_research_catalog_bounds_heldout_graph_without_truncation():
    tree = generate_tree(load_config(Path("generator_configs/tech_heldout_v1.json")), 7)
    episode = {"tech_tree": tree, "scenario_criteria": [{
        "type": "complete_research",
        "node_ids": [node["id"] for node in tree["nodes"][1:]],
    }]}
    research = CatalogMapper._research_registration(episode)
    assert len(tree["nodes"]) == 10
    assert int(research["fields"]["research_node_mask"].sum()) == 10
    assert int(research["fields"]["research_goal"].sum()) == 9
    assert research["node_index"][tree["nodes"][-1]["id"]] == 9

    oversized = deepcopy(episode)
    for index in range(RESEARCH_NODE_CAPACITY + 1 - len(tree["nodes"])):
        oversized["tech_tree"]["nodes"].append({
            "id": f"extra_{index}", "prerequisites": [],
            "trigger": {"type": "start"},
        })
    with pytest.raises(ValueError, match="1 to 16 nodes"):
        CatalogMapper._research_registration(oversized)


def test_numeric_catalog_describes_recipe_yield_research():
    episode = toml.loads(Path("episodes/processing_yield_research_dev.toml").read_text())
    assert "scenario" not in episode
    # Research fields are exported for nodes named by a mission objective.
    # Add a test-only objective to check how the catalog encodes the effect;
    # the runnable episode above remains a mechanic demo without a goal.
    episode["scenario_criteria"] = [{
        "type": "complete_research",
        "node_ids": ["thermal_focus", "power_focus"],
    }]
    for node in episode["tech_tree"]["nodes"]:
        node.setdefault("prerequisites", [])
    research = CatalogMapper._research_registration(episode)
    fields = research["fields"]
    index = research["node_index"]["thermal_focus"]
    assert fields["research_yield_recipe_codes"][index] == 4
    assert fields["research_recipe_yield_multiplier"][index] == pytest.approx(1.5)
    other = research["node_index"]["power_focus"]
    assert fields["research_yield_recipe_codes"][other] == 0
    assert fields["research_recipe_yield_multiplier"][other] == 0

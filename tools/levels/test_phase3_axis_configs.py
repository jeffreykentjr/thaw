from __future__ import annotations

import copy

import pytest

from tools.levels import phase3_axis_configs as axis


def test_committed_axis_configs_match_declared_recipes():
    assert {path.name for path in axis.verify()} == {
        "spec_1x.toml",
        "nonstat_1x.toml",
        "scale4_1x.toml",
    }


def test_all_axes_keep_canonical_timing_and_no_fast_transform():
    primary = axis.load_config(axis.PRIMARY_SOURCE)
    for name in axis.BUILDERS:
        config = axis.expected_config(name)
        assert config["max_ticks"] == 18000
        assert (
            config["params"]["tick_compression"]
            == primary["params"]["tick_compression"]
        )
        assert (
            config["params"]["movement_speed"]
            == primary["params"]["movement_speed"]
        )
        assert (
            config["params"]["gather_duration"]
            == primary["params"]["gather_duration"]
        )


def test_nonstationarity_changes_only_the_declared_node():
    primary = axis.load_config(axis.PRIMARY_SOURCE)
    expected = copy.deepcopy(primary)
    node = next(
        item
        for item in expected["resources"]
        if item["zone_id"] == 3 and item["resource_type"] == "cryo_crystal"
    )
    node["quantity_max"] = 100.0
    node["regen_rate"] = 0.0
    assert axis.expected_config("nonstat_1x") == expected


def test_scale_changes_only_agent_count():
    primary = axis.load_config(axis.PRIMARY_SOURCE)
    expected = copy.deepcopy(primary)
    expected["agents"]["count"] = 4
    assert axis.expected_config("scale4_1x") == expected


def test_verifier_rejects_recipe_drift(tmp_path):
    axis.generate(tmp_path)
    path = tmp_path / "scale4_1x.toml"
    path.write_text(path.read_text().replace("count = 4", "count = 3"))
    with pytest.raises(axis.VerificationError, match="differs from its recipe"):
        axis.verify(tmp_path)

"""Public development partition integrity and contamination checks."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import check_r8_partition as r8  # noqa: E402


@pytest.fixture
def policy_repo(tmp_path):
    files = (
        "episodes/level0_1x.toml",
        "generators/g2_map_hazard_v1.toml",
        "generators/g2_map_hazard_r8_dev_v1.toml",
        "generators/r8_public_partition_v1.json",
        "docs/reboot/g2_gameplay_sample_2026_09_27.json",
        "tools/test_map_hazard_generator.py",
        "tools/test_g3_verify_survival.py",
        "tools/test_environment_design.py",
    )
    for name in files:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    return tmp_path, tmp_path / "generators/r8_public_partition_v1.json"


def _replace_policy(path, change):
    policy = json.loads(path.read_text())
    change(policy)
    path.write_text(json.dumps(policy))


def test_committed_public_partition_reproduces_examples_and_is_disjoint():
    first = r8.audit()
    assert first == r8.audit()
    assert first["status"] == "public_development_partition_clear"
    assert first["benchmark_admitted"] is False
    assert first["private_heldout_evaluation_eligible"] is False
    assert len(first["released_examples"]) == 4
    assert len(first["heldout_development"]) == 2
    assert {row["profile"] for row in first["released_examples"]} == {"train", "heldout"}
    assert all(row["profile"] == "heldout" for row in first["heldout_development"])
    assert not first["overlaps"]
    assert len(first["public_fixture_sources"]) == 3
    assert all(not row["matching_reserved_seeds"]
               for row in first["public_fixture_sources"])


def test_reserved_seed_visible_in_public_fixture_is_reported(policy_repo):
    root, path = policy_repo
    _replace_policy(path, lambda policy: policy["heldout_development"].update(
        named_seeds=["public-smoke-04"]))
    report = r8.audit(path, root=root)
    assert report["status"] == "overlap"
    assert report["overlaps"] == [{
        "released": "public-smoke-04", "heldout": "public-smoke-04",
        "reasons": ["public_fixture_seed"],
        "source": "tools/test_map_hazard_generator.py",
    }]


def test_new_public_fixture_literal_enters_audit_without_catalog_edit(policy_repo):
    root, path = policy_repo
    source = root / "tools/test_map_hazard_generator.py"
    source.write_text(source.read_text() + '\nEXPOSED_SEED = "dev-holdout-01"\n')
    report = r8.audit(path, root=root)
    assert report["status"] == "overlap"
    assert report["overlaps"][0]["reasons"] == ["public_fixture_seed"]


def test_released_seed_reuse_is_reported_even_with_new_generator_config(policy_repo):
    root, path = policy_repo
    _replace_policy(path, lambda policy: policy["heldout_development"].update(
        named_seeds=["public-smoke-train-01"]))
    report = r8.audit(path, root=root)
    assert report["status"] == "overlap"
    assert report["overlaps"] == [{
        "released": "public-smoke-train-01", "heldout": "public-smoke-train-01",
        "reasons": ["named_seed"],
    }]


def test_copied_public_generator_config_is_reported_despite_new_seed(policy_repo):
    root, path = policy_repo

    def reuse(policy):
        name = "generators/g2_map_hazard_v1.toml"
        policy["heldout_development"].update(
            manifest=name, manifest_sha256=r8._sha((root / name).read_bytes()))

    _replace_policy(path, reuse)
    report = r8.audit(path, root=root)
    assert report["status"] == "overlap"
    assert len(report["overlaps"]) == 4
    assert all(item["reasons"] == ["generator_config_sha256"]
               for item in report["overlaps"])


def test_equivalent_integer_route_limit_is_reported_as_reuse(policy_repo):
    root, path = policy_repo
    public = root / "generators/g2_map_hazard_v1.toml"
    equivalent = root / "generators/g2_map_hazard_equivalent.toml"
    equivalent.write_text(public.read_text().replace(
        "max_route_length = 240.0", "max_route_length = 240"))
    assert equivalent.read_bytes() != public.read_bytes()

    def reuse(policy):
        policy["heldout_development"].update(
            manifest="generators/g2_map_hazard_equivalent.toml",
            manifest_sha256=r8._sha(equivalent.read_bytes()))

    _replace_policy(path, reuse)
    report = r8.audit(path, root=root)
    assert report["status"] == "overlap"
    assert len(report["overlaps"]) == 4
    assert all(item["reasons"] == ["generator_config_sha256"]
               for item in report["overlaps"])


def test_exact_effective_config_and_sim_seed_reuse_are_detected():
    example = {"named_seed": "released", "generator_config_sha256": "a",
               "effective_config_sha256": "same", "sim_seed": 12}
    heldout = {"named_seed": "reserved", "generator_config_sha256": "b",
               "effective_config_sha256": "same", "sim_seed": 12}
    assert r8.find_overlaps([example], [heldout]) == [{
        "released": "released", "heldout": "reserved",
        "reasons": ["effective_config_sha256", "sim_seed"],
    }]


def test_catalog_drift_and_false_example_claims_are_rejected(policy_repo):
    root, path = policy_repo
    catalog_path = root / "docs/reboot/g2_gameplay_sample_2026_09_27.json"
    catalog = json.loads(catalog_path.read_text())
    catalog["runs"][0]["config_sha256"] = "0" * 64
    catalog_path.write_text(json.dumps(catalog))
    with pytest.raises(r8.PartitionError, match="released catalog hash differs"):
        r8.audit(path, root=root)
    _replace_policy(path, lambda policy: policy["released_catalog"].update(
        sha256=r8._sha(catalog_path.read_bytes())))
    with pytest.raises(r8.PartitionError, match="does not match its generated episode"):
        r8.audit(path, root=root)


def test_schema_path_and_seed_policy_fail_closed(policy_repo):
    root, path = policy_repo
    original = json.loads(path.read_text())
    invalid = copy.deepcopy(original)
    invalid["schema_version"] = True
    path.write_text(json.dumps(invalid))
    with pytest.raises(r8.PartitionError, match="version 1"):
        r8.audit(path, root=root)
    invalid = copy.deepcopy(original)
    invalid["heldout_development"]["manifest"] = "../../outside.toml"
    path.write_text(json.dumps(invalid))
    with pytest.raises(r8.PartitionError, match="inside the repository"):
        r8.audit(path, root=root)
    invalid = copy.deepcopy(original)
    invalid["heldout_development"]["named_seeds"] = ["same", "same"]
    path.write_text(json.dumps(invalid))
    with pytest.raises(r8.PartitionError, match="distinct valid named seeds"):
        r8.audit(path, root=root)
    invalid["heldout_development"]["named_seeds"] = [["unhashable"]]
    path.write_text(json.dumps(invalid))
    with pytest.raises(r8.PartitionError, match="distinct valid named seeds"):
        r8.audit(path, root=root)

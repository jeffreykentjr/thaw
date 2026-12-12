"""Contributor registry checks at the same K1/K4 edge used by local scenarios."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools.community_registry import RegistryError, validate


ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs/reboot/community_registry_v1.json"


def _altered(tmp_path, **changes):
    registry = json.loads(REGISTRY.read_text())
    registry["entries"][0].update(changes)
    path = tmp_path / "registry.json"
    path.write_text(json.dumps(registry))
    return path


def test_committed_scenario_has_a_pinned_development_record():
    report = validate(REGISTRY)
    assert report["entries"][0]["id"] == "p2_b1a"
    assert report["entries"][0]["benchmark_admitted"] is False
    assert report["entries"][0]["status"] == "development"


def test_changed_manifest_cannot_keep_a_stale_registry_hash(tmp_path):
    path = _altered(tmp_path, sha256="0" * 64)
    with pytest.raises(RegistryError, match="hash differs"):
        validate(path)


def test_registry_path_cannot_escape_its_submission_directory(tmp_path):
    path = _altered(tmp_path, path="scenarios/../docs/reboot/certification/p2_b1a.json")
    with pytest.raises(RegistryError, match="unsafe or missing"):
        validate(path)


def test_failed_card_cannot_be_labeled_benchmark_admitted(tmp_path):
    path = _altered(tmp_path, status="benchmark")
    with pytest.raises(RegistryError, match="cannot claim benchmark admission"):
        validate(path)


def test_duplicate_ids_fail_before_publication(tmp_path):
    registry = json.loads(REGISTRY.read_text())
    registry["entries"].append(dict(registry["entries"][0]))
    path = tmp_path / "registry.json"
    path.write_text(json.dumps(registry))
    with pytest.raises(RegistryError, match="duplicate"):
        validate(path)


@pytest.mark.parametrize("changed_path", [
    "docs/reboot/community_registry_v1.json",
    "docs/reboot/certification/example.json",
])
def test_ci_runs_registry_gate_for_registry_and_card_edits(tmp_path, changed_path):
    def git(*args):
        return subprocess.run(["git", *args], cwd=tmp_path, check=True,
                              capture_output=True, text=True).stdout.strip()

    git("init", "-q")
    git("config", "user.name", "Thaw test")
    git("config", "user.email", "thaw-test@example.invalid")
    git("commit", "--allow-empty", "-qm", "base")
    base = git("rev-parse", "HEAD")
    target = tmp_path / changed_path
    target.parent.mkdir(parents=True)
    target.write_text("{}\n")
    git("add", changed_path)
    git("commit", "-qm", "edit input")
    result = subprocess.run([sys.executable, str(ROOT / "tools/ci/changes.py"), base, "HEAD"],
                            cwd=tmp_path, check=True, capture_output=True, text=True)
    assert "code=true" in result.stdout
    assert "sim=false" in result.stdout

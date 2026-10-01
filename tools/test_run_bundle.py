"""Portable byte-graph checks for the provisional free R6 evidence bundle."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from tools import evaluate_protocol, run_bundle, run_manifest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def source(tmp_path, monkeypatch):
    binary = tmp_path / "sim"
    binary.write_text("#!/bin/sh\nexit 0\n")
    binary.chmod(0o755)

    def fake_run(command, _binary, log_path, _timeout):
        seed = int(command[command.index("--seed") + 1])
        log_path.write_text(f'RESULT_JSON: {{"seed": {seed}}}\n')
        return {"outcome": "win", "survival_ticks": seed,
                "wall_seconds": 0.1, "peak_process_tree_rss_mib": 1.0,
                "log": str(log_path)}

    monkeypatch.setattr(evaluate_protocol, "run_scripted", fake_run)
    evaluate_protocol.evaluate(evaluate_protocol.DEFAULT_PROTOCOL, binary,
                               tmp_path / "out", 10)
    report = tmp_path / "out" / "report.json"
    manifest_path = tmp_path / "run_manifest.json"
    manifest_path.write_text(json.dumps(run_manifest.build(report, ROOT)))
    return binary, report, manifest_path


def test_bundle_survives_relocation_without_original_run(source, tmp_path):
    binary, report, manifest = source
    output = tmp_path / "bundle"
    index = run_bundle.create(manifest, output, ROOT)
    assert index == run_bundle.verify(output)
    assert len(index["artifacts"]) < sum(row["references"] for row in index["artifacts"])
    relocated = tmp_path / "moved_bundle"
    output.rename(relocated)
    report.unlink()
    binary.unlink()
    assert run_bundle.verify(relocated) == index
    assert run_bundle.main(["--verify", str(relocated)]) == 0
    assert not any("/tmp/" in path.name for path in (relocated / "artifacts").iterdir())


def test_bundle_rejects_changed_missing_extra_and_linked_artifacts(source, tmp_path):
    _, _, manifest = source
    output = tmp_path / "bundle"
    index = run_bundle.create(manifest, output, ROOT)
    digest = index["artifacts"][0]["sha256"]
    artifact = output / "artifacts" / digest
    original = artifact.read_bytes()
    artifact.write_bytes(original + b"tampered")
    with pytest.raises(run_bundle.BundleError, match="metadata differs|hash mismatch"):
        run_bundle.verify(output)
    artifact.write_bytes(original)
    artifact.unlink()
    with pytest.raises(run_bundle.BundleError, match="artifact files differ"):
        run_bundle.verify(output)
    artifact.write_bytes(original)
    (output / "artifacts" / "extra").write_text("extra")
    with pytest.raises(run_bundle.BundleError, match="artifact files differ"):
        run_bundle.verify(output)
    (output / "artifacts" / "extra").unlink()
    artifact.unlink()
    artifact.symlink_to(manifest)
    with pytest.raises(run_bundle.BundleError, match="linked"):
        run_bundle.verify(output)


def test_bundle_rejects_forged_schema_and_reference_inventory(source, tmp_path):
    _, _, manifest = source
    output = tmp_path / "bundle"
    run_bundle.create(manifest, output, ROOT)
    index_path = output / run_bundle.INDEX_NAME
    original = json.loads(index_path.read_text())
    changed = copy.deepcopy(original)
    changed["schema_version"] = True
    changed["bundle_sha256"] = run_bundle._digest({
        key: value for key, value in changed.items() if key != "bundle_sha256"})
    index_path.write_text(json.dumps(changed))
    with pytest.raises(run_bundle.BundleError, match="schema"):
        run_bundle.verify(output)
    changed = copy.deepcopy(original)
    changed["artifacts"][0]["references"] += 1
    changed["bundle_sha256"] = run_bundle._digest({
        key: value for key, value in changed.items() if key != "bundle_sha256"})
    index_path.write_text(json.dumps(changed))
    with pytest.raises(run_bundle.BundleError, match="metadata differs"):
        run_bundle.verify(output)
    index_path.write_text(json.dumps(original))
    copied_manifest = output / run_bundle.MANIFEST_NAME
    copied = json.loads(copied_manifest.read_text())
    copied["entries"][0]["result"]["outcome"] = "loss"
    copied_manifest.write_text(json.dumps(copied))
    changed = copy.deepcopy(original)
    changed["run_manifest_sha256"] = run_bundle._sha(copied_manifest)
    changed["bundle_sha256"] = run_bundle._digest({
        key: value for key, value in changed.items() if key != "bundle_sha256"})
    index_path.write_text(json.dumps(changed))
    with pytest.raises(run_bundle.BundleError, match="run manifest digest mismatch"):
        run_bundle.verify(output)


def test_bundle_creation_failure_removes_partial_output(source, tmp_path, monkeypatch):
    _, _, manifest = source
    output = tmp_path / "bundle"

    def fail_copy(*_args, **_kwargs):
        raise OSError("copy stopped")

    monkeypatch.setattr(run_bundle.shutil, "copy2", fail_copy)
    with pytest.raises(OSError, match="copy stopped"):
        run_bundle.create(manifest, output, ROOT)
    assert not output.exists()
    assert not list(tmp_path.glob(".bundle.*"))

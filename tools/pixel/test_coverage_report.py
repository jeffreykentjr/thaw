"""P6.5 source coverage counts require exact report lineage."""

import hashlib
import json
from pathlib import Path

import pytest

from tools.pixel import coverage_report as coverage
from tools.seat import source_catalog


def _write(path, value):
    path.write_text(json.dumps(value, sort_keys=True) + "\n")
    return path


def _file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fixture(tmp_path, *, ticks=(1, 2, 3), catalog_seed=1, schema="thaw-p6-v1"):
    hashes = {name: str(number) * 64 for name, number in (
        ("index", 1), ("manifest", 2), ("trace", 3), ("binary", 4),
        ("view", 5), ("viewer", 6), ("video", 7), ("frame", 8),
        ("config", 9))}
    batch, batch_id, condition = "reboot_p4_fixture/cell", "fixture-batch", "quiet"
    trace = "quiet/traces/quiet_s1.jsonl"
    catalog = {
        "schema_version": 1, "root": str(tmp_path / "runs"),
        "batches": [{"batch": batch, "manifest_batch_id": batch_id,
                     "manifest_sim_binary_sha256": hashes["binary"],
                     "checksum_index_sha256": hashes["index"],
                     "runner_commit": "fixture-commit",
                     "artifacts": {"manifest.json": {"expected_sha256": hashes["manifest"]},
                                   trace: {"expected_sha256": hashes["trace"]}}}],
        "episodes": [{"batch": batch, "phase": "P4", "condition": condition,
                      "seed": catalog_seed, "trace": trace,
                      "status": "replay_source_eligible", "reasons": []}],
    }
    catalog_path = _write(tmp_path / "catalog.json", catalog)
    replay = {
        "schema_version": 1, "status": "reproduced", "passed": True,
        "condition": condition, "seed": 1, "timeline_equal": True,
        "missing_capture_ticks": [], "capture_ticks": list(ticks),
        "timeline": [{"tick": tick} for tick in (1, 2, 3)],
        "replays": [{"passed": True}, {"passed": True}],
        "source": {"runner_commit": "fixture-commit",
                   "run_id": f"{batch_id}/{condition}/seed-1", "tick_rate": 2,
                   "config_sha256": hashes["config"],
                   "sim_binary": {"sha256": hashes["binary"]},
                   "artifacts": {"trace": {"sha256": hashes["trace"]},
                                 "manifest": {"sha256": hashes["manifest"]}},
                   "archive_index": {
                       "batch_id": batch_id,
                       "manifest": {"sha256": hashes["manifest"]},
                       "checksums": {"sha256": hashes["index"]},
                       "artifacts": {"trace": {"relative_path": trace,
                                                "sha256": hashes["trace"]}}}},
    }
    replay_path = _write(tmp_path / "replay.json", replay)
    manifest = {
        "schema_version": schema, "condition_id": condition, "seed": 1,
        "branch_id": "source", "source_run_id": f"{batch_id}/{condition}/seed-1",
        "team_size": 2, "tick_rate": 2, "fps": 2,
        "uncompressed_frame_sha256": [[hashes["frame"]] * 2 for _ in ticks],
        "artifact_sha256": {"videos/seat_0.mp4": hashes["video"]},
        "input_lineage": {"source_report_sha256": _file_sha(replay_path),
                          "tick_rate": 2, "fps": 2,
                          "trace_sha256": hashes["trace"],
                          "view_report_sha256": hashes["view"],
                          "viewer_binary_sha256": hashes["viewer"]},
    }
    manifest_path = _write(tmp_path / "thaw_export_manifest.json", manifest)
    verified = {"status": "verified", "schema_version": schema,
                "manifest_sha256": _file_sha(manifest_path),
                "artifact_sha256": manifest["artifact_sha256"],
                "frames": len(ticks), "team_size": 2}
    verify_path = _write(tmp_path / "verification.json", verified)
    return catalog_path, replay_path, manifest_path, verify_path, hashes


@pytest.mark.parametrize("schema", ("thaw-p6-v1", "thaw-p6-v2"))
def test_exact_source_replay_and_export_count_once(tmp_path, schema):
    catalog, replay, manifest, verify, hashes = _fixture(tmp_path, schema=schema)
    report = coverage.build_coverage(catalog, [replay], [(manifest, verify)])
    assert report["totals"] == {"indexed": 1, "attempted": 1, "reproduced": 1,
                                 "exported": 1, "blocked": 0,
                                 "full_episode_exported": 1}
    row = report["episodes"][0]
    assert row["provenance"]["catalog_report_sha256"] == _file_sha(catalog)
    assert row["provenance"]["checksum_index_sha256"] == hashes["index"]
    assert row["replay_reports"][0]["sha256"] == _file_sha(replay)
    assert row["exports"][0]["sha256"] == _file_sha(manifest)
    assert row["exports"][0]["verification_sha256"] == _file_sha(verify)
    assert row["exports"][0]["frames"] == 3
    assert row["gaps"] == []
    assert report["by_condition_seed"][0]["condition"] == "quiet"
    assert report["by_condition_seed"][0]["seed"] == 1


def test_indexed_unknown_seed_is_not_an_attempt(tmp_path):
    catalog, replay, _, _, _ = _fixture(tmp_path, catalog_seed=None)
    report = coverage.build_coverage(catalog, [], [])
    row = report["episodes"][0]
    assert row["seed"] is None and row["seed_source"] == "unknown"
    assert report["totals"]["attempted"] == 0
    assert row["gaps"] == ["replay_not_attempted"]
    report = coverage.build_coverage(catalog, [replay], [])
    row = report["episodes"][0]
    assert row["seed"] == 1 and row["seed_source"] == "replay_report"
    assert row["reproduced"] and row["gaps"] == ["no_verified_export"]


def test_wrong_index_or_condition_cannot_clear_reproduction(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path)
    original = json.loads(replay.read_text())
    for mutation in (
        lambda d: d["source"]["archive_index"]["checksums"].update(sha256="0" * 64),
        lambda d: d.update(condition="other"),
        lambda d: d["source"]["archive_index"].update(batch_id="other-batch"),
        lambda d: d["source"]["artifacts"]["trace"].update(sha256="0" * 64),
    ):
        changed = json.loads(json.dumps(original))
        mutation(changed)
        _write(replay, changed)
        report = coverage.build_coverage(catalog, [replay], [(manifest, verify)])
        assert report["totals"]["attempted"] == 0
        assert report["totals"]["reproduced"] == 0
        assert report["totals"]["exported"] == 0
        assert len(report["unmatched_replay_reports"]) == 1
        assert len(report["unmatched_exports"]) == 1


def test_omitted_indexed_companion_cannot_clear_reproduction(tmp_path):
    catalog, replay, _, _, _ = _fixture(tmp_path)
    data = json.loads(catalog.read_text())
    data["batches"][0]["artifacts"]["quiet/logs/quiet_s1.log"] = {
        "expected_sha256": "a" * 64}
    _write(catalog, data)
    report = coverage.build_coverage(catalog, [replay], [])
    assert report["totals"]["attempted"] == 0
    assert report["totals"]["reproduced"] == 0
    assert report["unmatched_replay_reports"][0]["reason"] == \
        "replay_companion_identity_mismatch"


def test_boolean_schema_versions_do_not_clear_reproduction(tmp_path):
    catalog, replay, _, _, _ = _fixture(tmp_path)
    source = json.loads(catalog.read_text())
    source["schema_version"] = True
    _write(catalog, source)
    with pytest.raises(coverage.CoverageError, match="unsupported source catalog schema"):
        coverage.build_coverage(catalog, [replay], [])
    source["schema_version"] = 1
    _write(catalog, source)
    candidate = json.loads(replay.read_text())
    candidate["schema_version"] = True
    _write(replay, candidate)
    report = coverage.build_coverage(catalog, [replay], [])
    assert report["totals"]["reproduced"] == 0
    assert report["unmatched_replay_reports"][0]["reason"] == \
        "replay_source_identity_mismatch"


def test_failed_verifier_and_tail_sample_are_explicit(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path, ticks=(2, 3))
    report = coverage.build_coverage(catalog, [replay], [(manifest, verify)])
    row = report["episodes"][0]
    assert row["exported"] and not row["full_episode_exported"]
    assert row["gaps"] == ["full_episode_export_missing"]
    assert row["exports"][0]["temporal_coverage"] == "sampled"

    failed = json.loads(verify.read_text())
    failed["artifact_sha256"] = {}
    _write(verify, failed)
    row = coverage.build_coverage(catalog, [replay], [(manifest, verify)])["episodes"][0]
    assert row["reproduced"] and not row["exported"] and row["blocked"]
    assert row["blocked_reasons"] == ["export_verification_failed"]


def test_verifier_result_cannot_clear_changed_export_manifest(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path)
    changed = json.loads(manifest.read_text())
    changed["repo_id"] = "changed-after-verification"
    _write(manifest, changed)
    row = coverage.build_coverage(catalog, [replay], [(manifest, verify)])["episodes"][0]
    assert row["reproduced"] and not row["exported"] and row["blocked"]
    assert row["blocked_reasons"] == ["export_verification_failed"]


def test_export_requires_exact_replay_clock_and_run_identity(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path)
    original_replay = json.loads(replay.read_text())
    original_manifest = json.loads(manifest.read_text())
    for change, expected in (
        (lambda source, export: source["source"].update(tick_rate=60),
         "export_capture_schedule_mismatch"),
        (lambda source, export: export.update(tick_rate=60, fps=60,
                                              input_lineage={**export["input_lineage"],
                                                             "tick_rate": 60, "fps": 60}),
         "export_capture_schedule_mismatch"),
        (lambda source, export: export.update(
            source_run_id="fixture-batch/quiet/different-session"),
         "export_run_id_mismatch"),
        (lambda source, export: source["source"].pop("run_id"),
         "export_run_id_mismatch"),
        (lambda source, export: export.update(seed=True),
         "export_manifest_identity_mismatch"),
        (lambda source, export: export.update(tick_rate=True),
         "export_capture_schedule_mismatch"),
        (lambda source, export: export["input_lineage"].update(fps=True),
         "export_capture_schedule_mismatch"),
        (lambda source, export: export.update(team_size=True),
         "export_verification_failed"),
    ):
        source = json.loads(json.dumps(original_replay))
        export = json.loads(json.dumps(original_manifest))
        change(source, export)
        _write(replay, source)
        export["input_lineage"]["source_report_sha256"] = _file_sha(replay)
        _write(manifest, export)
        verified = json.loads(verify.read_text())
        verified.update(manifest_sha256=_file_sha(manifest),
                        team_size=export["team_size"])
        _write(verify, verified)
        row = coverage.build_coverage(catalog, [replay], [(manifest, verify)])["episodes"][0]
        assert row["reproduced"] and not row["exported"]
        assert row["exports"][0]["reason"] == expected


def test_boolean_verifier_frame_and_team_counts_cannot_clear_export(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path, ticks=(1,))
    export = json.loads(manifest.read_text())
    export["team_size"] = 1
    export["uncompressed_frame_sha256"] = [export["uncompressed_frame_sha256"][0][:1]]
    _write(manifest, export)
    original = json.loads(verify.read_text())
    original.update(manifest_sha256=_file_sha(manifest), team_size=1)
    for field in ("frames", "team_size"):
        candidate = {**original, field: True}
        _write(verify, candidate)
        row = coverage.build_coverage(catalog, [replay], [(manifest, verify)])["episodes"][0]
        assert row["reproduced"] and not row["exported"]
        assert row["exports"][0]["reason"] == "export_verification_failed"


def test_malformed_export_source_hash_is_unmatched(tmp_path):
    catalog, replay, manifest, verify, _ = _fixture(tmp_path)
    changed = json.loads(manifest.read_text())
    changed["input_lineage"]["source_report_sha256"] = ["not-a-digest"]
    _write(manifest, changed)
    report = coverage.build_coverage(catalog, [replay], [(manifest, verify)])
    assert report["totals"]["exported"] == 0
    assert report["unmatched_exports"][0]["reason"] == "export_source_replay_not_matched"


def test_catalog_blocked_reason_is_preserved_without_replay(tmp_path):
    catalog, _, _, _, _ = _fixture(tmp_path)
    data = json.loads(catalog.read_text())
    data["episodes"][0].update(status="blocked", reasons=["trace_missing_local"])
    _write(catalog, data)
    row = coverage.build_coverage(catalog, [], [])["episodes"][0]
    assert row["blocked"] and row["blocked_reasons"] == ["trace_missing_local"]
    assert not row["attempted"] and not row["reproduced"]


def test_failed_replay_is_attempted_and_blocked(tmp_path):
    catalog, replay, _, _, _ = _fixture(tmp_path)
    data = json.loads(replay.read_text())
    data["status"] = "failed"
    data["passed"] = False
    _write(replay, data)
    row = coverage.build_coverage(catalog, [replay], [])["episodes"][0]
    assert row["attempted"] and not row["reproduced"] and not row["exported"]
    assert row["blocked_reasons"] == ["replay_not_reproduced"]


def test_cli_writes_report_outside_archive(tmp_path):
    catalog, replay, _, _, _ = _fixture(tmp_path)
    output = tmp_path / "coverage.json"
    assert coverage.main(["--catalog", str(catalog), "--replay-report", str(replay),
                          "--out", str(output)]) == 0
    assert json.loads(output.read_text())["totals"]["attempted"] == 1
    with pytest.raises(SystemExit, match="2"):
        coverage.main(["--catalog", str(catalog), "--out", str(catalog)])


def test_catalog_hash_and_parse_use_the_same_read(tmp_path, monkeypatch):
    catalog, _, _, _, _ = _fixture(tmp_path)
    before = catalog.read_bytes()
    changed = json.loads(before)
    changed["episodes"][0]["condition"] = "changed-after-read"
    changed_bytes = (json.dumps(changed, sort_keys=True) + "\n").encode()
    original_read = Path.read_bytes
    reads = 0

    def mutate_after_read(path):
        nonlocal reads
        raw = original_read(path)
        if path == catalog:
            reads += 1
            path.write_bytes(changed_bytes)
        return raw

    monkeypatch.setattr(Path, "read_bytes", mutate_after_read)
    report = coverage.build_coverage(catalog, [], [])
    assert reads == 1
    assert report["episodes"][0]["condition"] == "quiet"
    assert report["catalog_report"]["sha256"] == hashlib.sha256(before).hexdigest()


def test_catalog_includes_exact_index_and_manifest_binary_metadata(tmp_path):
    root = tmp_path / "runs"
    batch = root / "reboot_p4_fixture"
    batch.mkdir(parents=True)
    manifest = {"batch_id": "fixture-batch", "conditions": ["quiet"],
                "git": {"commit": "fixture-commit"},
                "runtime": {"simulator_sha256": "4" * 64}}
    manifest_path = _write(batch / "manifest.json", manifest)
    index_path = batch / "SHA256SUMS"
    index_path.write_text(f"{source_catalog.sha256(manifest_path)}  manifest.json\n")
    result = source_catalog.catalog(root)["batches"][0]
    assert result["manifest_batch_id"] == "fixture-batch"
    assert result["manifest_sim_binary_sha256"] == "4" * 64
    assert result["checksum_index_sha256"] == source_catalog.sha256(index_path)

"""Offline tests for automatic S3 preservation (tools/experiments/s3_archive).

No network and no real S3: subprocess.run is monkeypatched. Run from the repo
root:

    python -m pytest tools/experiments/test_s3_archive.py -q
"""

from __future__ import annotations

import subprocess

import pytest

from tools.experiments import s3_archive as s3


# --------------------------------------------------------------------------- #
# Phase derivation and URI construction
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    "batch_id,expected",
    [
        ("phase1-level-matrix-v1", "phase1"),
        ("phase1", "phase1"),
        ("phase2-cadence-fair", "phase2"),
        ("phase2", "phase2"),
        ("phase3-corrected-v2", "phase3"),
        ("corrected-phase3-scale", "phase3"),
        ("frontier-band-v3", "misc"),
        ("", "misc"),
        (None, "misc"),
    ],
)
def test_phase_from_batch_id(batch_id, expected):
    assert s3.phase_from_batch_id(batch_id) == expected


def test_s3_destination_uri_layout_matches_manual_archive():
    uri = s3.s3_destination_uri(
        "thaw-experiment-logs-ACCOUNT_ID",
        "thaw-experiments",
        "phase1",
        "2026-08-28-run",
    )
    assert uri == (
        "s3://thaw-experiment-logs-ACCOUNT_ID/thaw-experiments/"
        "phase1/2026-08-28-run/"
    )


def test_s3_destination_uri_strips_prefix_slashes():
    uri = s3.s3_destination_uri("bucket", "/pre/fix/", "phase2", "run")
    assert uri == "s3://bucket/pre/fix/phase2/run/"


def test_s3_destination_uri_empty_prefix_omits_segment():
    uri = s3.s3_destination_uri("bucket", "", "misc", "run")
    assert uri == "s3://bucket/misc/run/"


def test_s3_destination_uri_is_batch_qualified():
    uri = s3.s3_destination_uri(
        "bucket", "prefix", "phase3", "condition", "phase3-reset8-v2"
    )
    assert uri == "s3://bucket/prefix/phase3/phase3-reset8-v2/condition/"


# --------------------------------------------------------------------------- #
# Command construction
# --------------------------------------------------------------------------- #
def test_build_sync_command_includes_profile_and_region(tmp_path):
    cmd = s3.build_sync_command(
        tmp_path, "s3://bucket/thaw-experiments/phase1/run/",
        "AdminAccess-ACCOUNT_ID", "us-east-2",
    )
    assert cmd[:3] == ["aws", "s3", "sync"]
    assert cmd[3] == str(tmp_path)
    assert cmd[4] == "s3://bucket/thaw-experiments/phase1/run/"
    assert cmd[cmd.index("--profile") + 1] == "AdminAccess-ACCOUNT_ID"
    assert cmd[cmd.index("--region") + 1] == "us-east-2"


def test_build_sync_command_omits_absent_flags(tmp_path):
    cmd = s3.build_sync_command(tmp_path, "s3://bucket/x/", None, None)
    assert "--profile" not in cmd
    assert "--region" not in cmd


# --------------------------------------------------------------------------- #
# sync_dir_to_s3: opt-in, success, and handled-failure paths
# --------------------------------------------------------------------------- #
def test_sync_noop_when_no_bucket(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(
        subprocess, "run",
        lambda *a, **k: called.append(a) or _completed(0),
    )
    assert s3.sync_dir_to_s3(tmp_path, None, "thaw-experiments", "phase1") is False
    assert s3.sync_dir_to_s3(tmp_path, "", "thaw-experiments", "phase1") is False
    assert called == []  # no subprocess spawned when unconfigured


def _completed(returncode, stderr=""):
    return subprocess.CompletedProcess(
        args=["aws"], returncode=returncode, stdout="", stderr=stderr
    )


def test_sync_success_builds_correct_command(tmp_path, monkeypatch):
    captured = {}

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        captured["kwargs"] = kwargs
        return _completed(0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    ok = s3.sync_dir_to_s3(
        tmp_path, "my-bucket", "thaw-experiments", "phase2",
        profile="AdminAccess-ACCOUNT_ID", region="us-east-2",
    )
    assert ok is True
    cmd = captured["cmd"]
    assert cmd[:3] == ["aws", "s3", "sync"]
    assert cmd[3] == str(tmp_path)
    # Destination uses the out-dir basename as the run-dir segment.
    assert cmd[4] == (
        f"s3://my-bucket/thaw-experiments/phase2/{tmp_path.name}/"
    )
    assert cmd[cmd.index("--profile") + 1] == "AdminAccess-ACCOUNT_ID"
    assert cmd[cmd.index("--region") + 1] == "us-east-2"
    # Output is captured so a noisy sync does not pollute the run's stdout.
    assert captured["kwargs"].get("capture_output") is True


def test_sync_returns_false_on_nonzero_exit(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        subprocess, "run",
        lambda *a, **k: _completed(1, stderr="Unable to locate credentials"),
    )
    ok = s3.sync_dir_to_s3(tmp_path, "my-bucket", "thaw-experiments", "phase1")
    assert ok is False  # handled, not raised
    err = capsys.readouterr().err
    assert "warning: S3 preservation" in err
    assert "Unable to locate credentials" in err


def test_sync_returns_false_when_aws_missing(tmp_path, monkeypatch, capsys):
    def raise_fnf(*a, **k):
        raise FileNotFoundError("aws")

    monkeypatch.setattr(subprocess, "run", raise_fnf)
    ok = s3.sync_dir_to_s3(tmp_path, "my-bucket", "thaw-experiments", "phase1")
    assert ok is False  # FileNotFoundError swallowed, not raised
    err = capsys.readouterr().err
    assert "aws CLI not found" in err


def test_sync_never_raises_on_unexpected_error(tmp_path, monkeypatch, capsys):
    def boom(*a, **k):
        raise RuntimeError("network exploded")

    monkeypatch.setattr(subprocess, "run", boom)
    # Must not propagate: a failed backup can never fail the experiment.
    ok = s3.sync_dir_to_s3(tmp_path, "my-bucket", "thaw-experiments", "phase1")
    assert ok is False
    assert "S3 preservation failed" in capsys.readouterr().err


def test_sync_passes_timeout_to_subprocess(tmp_path, monkeypatch):
    captured = {}

    def fake_run(cmd, **kwargs):
        captured["kwargs"] = kwargs
        return _completed(0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    s3.sync_dir_to_s3(
        tmp_path, "my-bucket", "thaw-experiments", "phase2", timeout=123,
    )
    assert captured["kwargs"].get("timeout") == 123


def test_sync_returns_false_on_timeout(tmp_path, monkeypatch, capsys):
    def raise_timeout(*a, **k):
        raise subprocess.TimeoutExpired(cmd="aws s3 sync", timeout=1800)

    monkeypatch.setattr(subprocess, "run", raise_timeout)
    # A hung sync must be abandoned, not propagated -- it runs in the run-end
    # finally block and would otherwise pin the runner (and its flock).
    ok = s3.sync_dir_to_s3(tmp_path, "my-bucket", "thaw-experiments", "phase1")
    assert ok is False
    assert "timed out" in capsys.readouterr().err

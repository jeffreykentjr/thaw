"""Tests for the provenance gate in tools/rebuttal/common.py.

Run from the repo root:

    python -m pytest tools/rebuttal/test_common.py -q
"""

from __future__ import annotations

import pytest

from tools.rebuttal import common


def z(*entries: str) -> str:
    return "".join(entry + "\0" for entry in entries)


def test_porcelain_keeps_leading_space_and_rename_source():
    entries = common._porcelain_entries(
        z(" M tools/x.py", "R  new.py", "old.py", "?? rebuttal/runs/a/b.json")
    )
    assert entries == [
        (" M", "tools/x.py"),
        ("R ", "new.py"),
        ("R ", "old.py"),
        ("??", "rebuttal/runs/a/b.json"),
    ]


def test_generated_roots_and_ignore_paths_do_not_count(tmp_path):
    out_dir = common.ROOT / "scratch_runs" / "probe"
    ledger = common.ROOT / "ledgers" / "spend.jsonl"
    source, generated = common.split_worktree_status(
        z(
            " M rebuttal/runs/reboot_spend.jsonl",
            "?? rebuttal/runs/other_probe/summary.jsonl",
            "?? scratch_runs/probe/manifest.json",
            " M ledgers/spend.jsonl",
            " M tools/experiments/run_level_matrix.py",
            "?? scratch_runs/probe_two/summary.jsonl",
        ),
        ignore_paths=[out_dir, ledger, None],
    )
    assert source == [
        " M tools/experiments/run_level_matrix.py",
        "?? scratch_runs/probe_two/summary.jsonl",
    ]
    assert len(generated) == 4


def test_ignore_path_outside_repo_is_harmless(tmp_path):
    source, generated = common.split_worktree_status(
        z(" M tools/a.py"), ignore_paths=[tmp_path / "out"],
    )
    assert source == [" M tools/a.py"] and generated == []


def test_rename_out_of_source_into_runs_still_counts():
    source, _ = common.split_worktree_status(
        z("R  rebuttal/runs/moved.py", "tools/moved.py")
    )
    assert source == ["R  tools/moved.py"]


def _fake_git(monkeypatch, status_z, head="abc", upstream="abc"):
    monkeypatch.setattr(common, "worktree_status_z", lambda: status_z)

    def git_output(*args):
        if args == ("rev-parse", "HEAD"):
            return head
        if args == ("rev-parse", "@{u}"):
            return upstream
        raise AssertionError(args)

    monkeypatch.setattr(common, "git_output", git_output)


def test_require_clean_head_accepts_generated_only(monkeypatch):
    _fake_git(monkeypatch, z(" M rebuttal/runs/reboot_spend.jsonl"))
    git = common.require_clean_head(allow_unpushed=True)
    assert git["commit"] == "abc"
    assert git["clean_status"] == ""
    assert git["ignored_status"] == [" M rebuttal/runs/reboot_spend.jsonl"]
    assert git["ignored_status_count"] == 1


def test_require_clean_head_refuses_source_change(monkeypatch):
    _fake_git(monkeypatch, z(" M rebuttal/runs/x.jsonl", " M thaw-sim/src/main.rs"))
    with pytest.raises(RuntimeError, match="thaw-sim/src/main.rs"):
        common.require_clean_head(allow_unpushed=True)


def test_require_clean_head_still_checks_upstream(monkeypatch):
    _fake_git(monkeypatch, "", head="abc", upstream="def")
    monkeypatch.setattr(common, "is_ancestor", lambda commit, of: False)
    with pytest.raises(RuntimeError, match="not pushed"):
        common.require_clean_head(allow_unpushed=False)


def test_require_clean_head_accepts_head_the_upstream_contains(monkeypatch):
    _fake_git(monkeypatch, "", head="abc", upstream="def")
    monkeypatch.setattr(common, "is_ancestor", lambda commit, of: (commit, of) == ("abc", "def"))
    git = common.require_clean_head(allow_unpushed=False)
    assert git["commit"] == "abc"
    assert git["upstream_commit"] == "def"


def test_ignored_status_is_capped(monkeypatch):
    entries = [f"?? rebuttal/runs/p/f{i}.json" for i in range(200)]
    _fake_git(monkeypatch, z(*entries))
    git = common.require_clean_head(allow_unpushed=True)
    assert len(git["ignored_status"]) == common.IGNORED_STATUS_LIMIT
    assert git["ignored_status_count"] == 200

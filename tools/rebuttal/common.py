"""Shared provenance and preflight helpers for rebuttal experiments."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def find_thaw_sim() -> Path:
    """Locate the thaw-sim binary with the rule in
    openreward/sim_manager.select_thaw_sim_binary: THAW_SIM_BINARY, else the
    release build, else the debug build (with a warning), else PATH.

    A THAW_SIM_BINARY that does not exist is returned as given, and when
    nothing is found the release path is, so callers' run-time existence
    checks report a sensible location instead of raising at import time.
    """
    override = os.environ.get("THAW_SIM_BINARY")
    if override:
        return Path(override).resolve()
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from openreward.sim_manager import select_thaw_sim_binary

    try:
        return Path(select_thaw_sim_binary(str(ROOT))[0]).resolve()
    except FileNotFoundError:
        return (ROOT / "target" / "release" / "thaw-sim").resolve()


def git_output(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, text=True
    ).strip()


def is_ancestor(commit: str, of: str) -> bool:
    """True when commit is reachable from of, so pushing "of" pushed "commit"."""
    return subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, of], cwd=ROOT,
    ).returncode == 0


def require_clean_pushed() -> dict[str, str]:
    status = git_output("status", "--porcelain")
    if status:
        raise RuntimeError(f"worktree is not clean:\n{status}")
    head = git_output("rev-parse", "HEAD")
    upstream = git_output("rev-parse", "@{u}")
    if head != upstream:
        raise RuntimeError(f"HEAD {head} is not pushed upstream ({upstream})")
    return {"commit": head, "upstream_commit": upstream, "clean_status": status}


# Directories whose contents are run output, not source: runners write their
# out-dirs and spend ledgers here, so a sibling run in progress (or a ledger
# another runner just appended to) must not block a new launch. Nothing under
# these roots is read as code by the sim or the controllers; an input that does
# live here (an injected-latency pool, say) is hashed into the manifest by the
# runner that consumes it.
GENERATED_ARTIFACT_ROOTS = ("rebuttal/runs",)
# The manifest lists at most this many ignored entries (with the full count).
IGNORED_STATUS_LIMIT = 50


def _porcelain_entries(status_z: str) -> list[tuple[str, str]]:
    """(xy, path) pairs from `git status --porcelain -z`. A rename or copy
    carries its source path as the next NUL field; both paths are returned so
    either side of the rename counts as a change."""
    fields = status_z.split("\0")
    entries: list[tuple[str, str]] = []
    index = 0
    while index < len(fields):
        field = fields[index]
        index += 1
        if len(field) < 4:
            continue
        xy, path = field[:2], field[3:]
        entries.append((xy, path))
        if xy[0] in "RC" and index < len(fields):
            entries.append((xy, fields[index]))
            index += 1
    return entries


def _relative_to_root(path) -> str | None:
    """Repo-relative POSIX form of a path, or None when it is outside ROOT."""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = Path.cwd() / candidate
    try:
        return candidate.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return None


def _is_under(path: str, prefix: str) -> bool:
    path = path.rstrip("/")
    prefix = prefix.rstrip("/")
    return path == prefix or path.startswith(prefix + "/")


def split_worktree_status(
    status_z: str, ignore_paths=(), generated_roots=GENERATED_ARTIFACT_ROOTS,
) -> tuple[list[str], list[str]]:
    """Split porcelain -z output into (source changes, generated artifacts).

    A generated artifact is a path equal to or under one of ignore_paths
    (the caller's out-dir and spend ledger) or one of generated_roots.
    Everything else is a source change, which would make the recorded commit
    an incomplete description of the code."""
    prefixes = list(generated_roots or ())
    for raw in ignore_paths or ():
        if raw is None:
            continue
        relative = _relative_to_root(raw)
        if relative:
            prefixes.append(relative)
    source: list[str] = []
    generated: list[str] = []
    for xy, path in _porcelain_entries(status_z):
        line = f"{xy} {path}"
        if any(_is_under(path, prefix) for prefix in prefixes):
            generated.append(line)
        else:
            source.append(line)
    return source, generated


def worktree_status_z() -> str:
    """Raw `git status --porcelain -z` listing every untracked file. Not
    stripped: the first entry may start with a space (" M path")."""
    return subprocess.check_output(
        ["git", "status", "--porcelain", "-z", "--untracked-files=all"],
        cwd=ROOT, text=True,
    )


def require_clean_head(
    allow_unpushed: bool = False, ignore_paths=(),
) -> dict[str, str | None]:
    """Provenance gate that demands tracked==HEAD for every source file.

    Run output is not source: paths under GENERATED_ARTIFACT_ROOTS and under
    ignore_paths (a runner passes its out-dir and spend ledger) may be
    untracked or modified without blocking the launch. They are returned in
    "ignored_status" so the manifest shows what was dirty. Any other change
    refuses the launch.

    When allow_unpushed is False HEAD must also be pushed to its upstream.
    When allow_unpushed is True the upstream-push requirement is dropped
    (upstream may be missing entirely), but the exact HEAD commit SHA is still
    captured for the manifest and the source tree must be clean so the
    recorded SHA fully describes the code.
    """
    source, generated = split_worktree_status(worktree_status_z(), ignore_paths)
    status = "\n".join(source)
    if source:
        raise RuntimeError(
            "worktree has source changes; commit them first (run output "
            f"under {', '.join(GENERATED_ARTIFACT_ROOTS)}, the out-dir and the "
            f"spend ledger do not count):\n{status}"
        )
    head = git_output("rev-parse", "HEAD")
    if not allow_unpushed:
        upstream = git_output("rev-parse", "@{u}")
        # HEAD counts as pushed when the upstream contains it, so a long
        # detached launch keeps working after later commits are pushed.
        if head != upstream and not is_ancestor(head, upstream):
            raise RuntimeError(
                f"HEAD {head} is not pushed upstream ({upstream}); pass "
                "--allow-unpushed to record the local SHA instead"
            )
        return {
            "commit": head,
            "upstream_commit": upstream,
            "clean_status": status,
            "ignored_status": generated[:IGNORED_STATUS_LIMIT],
            "ignored_status_count": len(generated),
            "allow_unpushed": False,
        }
    try:
        # Quiet: a branch with no upstream is the normal case here.
        upstream = subprocess.check_output(
            ["git", "rev-parse", "@{u}"], cwd=ROOT, text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except subprocess.CalledProcessError:
        upstream = None
    return {
        "commit": head,
        "upstream_commit": upstream,
        "clean_status": status,
        "ignored_status": generated[:IGNORED_STATUS_LIMIT],
        "ignored_status_count": len(generated),
        "allow_unpushed": True,
    }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_versions() -> dict[str, str]:
    return dict(
        sorted(
            (dist.metadata["Name"], dist.version)
            for dist in importlib.metadata.distributions()
            if dist.metadata.get("Name")
        )
    )


def runtime_provenance(
    simulator: Path,
    *,
    tick_rate: float | None = None,
    tick_compression: float | None = None,
    clock_mode: str | None = None,
) -> dict:
    """Runtime identity for run manifests.

    The base keys are frozen: resume preflights compare them for exact
    equality against previously written manifests (see
    run_guided_matrix.require_resume_preflight), so the run-condition
    fields below are OPTIONAL and omitted when not supplied -- a
    manifest written by older code resumes cleanly under newer code and
    vice versa (#193).
    """
    provenance = {
        "python": sys.version,
        "platform": platform.platform(),
        "packages": package_versions(),
        "simulator_path": str(simulator),
        "simulator_sha256": sha256_file(simulator),
    }
    if tick_rate is not None:
        provenance["tick_rate"] = tick_rate
    if tick_compression is not None:
        provenance["tick_compression"] = tick_compression
    if clock_mode is not None:
        if clock_mode not in ("synchronous", "realtime"):
            raise ValueError(
                f"clock_mode must be 'synchronous' or 'realtime', "
                f"got {clock_mode!r}"
            )
        provenance["clock_mode"] = clock_mode
    return provenance


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    with tempfile.NamedTemporaryFile(
        "w",
        dir=path.parent,
        prefix=f".{path.name}.",
        delete=False,
    ) as handle:
        handle.write(payload)
        handle.flush()
        __import__("os").fsync(handle.fileno())
        temp_path = Path(handle.name)
    temp_path.replace(path)

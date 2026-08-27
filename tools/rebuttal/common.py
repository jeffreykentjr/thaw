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
    """Locate the thaw-sim binary (openreward/sim_manager.py pattern).

    Honors a THAW_SIM_BINARY override; otherwise picks the NEWEST of the
    debug and release builds (so a fresh release is never shadowed by a
    stale debug binary, and vice versa), warning on stderr when both exist,
    then falls back to PATH. If nothing is found, returns the release path
    so callers' run-time existence checks report a sensible location
    instead of raising at import time.
    """
    override = os.environ.get("THAW_SIM_BINARY")
    if override:
        return Path(override).resolve()
    candidates = [
        c
        for profile in ("debug", "release")
        if (c := (ROOT / "target" / profile / "thaw-sim").resolve()).is_file()
        and os.access(c, os.X_OK)
    ]
    if len(candidates) == 2:
        chosen = max(candidates, key=lambda c: c.stat().st_mtime)
        print(
            f"note: both debug and release thaw-sim exist; using newest: "
            f"{chosen} (set THAW_SIM_BINARY to override)",
            file=sys.stderr,
        )
        return chosen
    if candidates:
        return candidates[0]
    found = shutil.which("thaw-sim")
    if found:
        return Path(found).resolve()
    return (ROOT / "target" / "release" / "thaw-sim").resolve()


def git_output(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, text=True
    ).strip()


def require_clean_pushed() -> dict[str, str]:
    status = git_output("status", "--porcelain")
    if status:
        raise RuntimeError(f"worktree is not clean:\n{status}")
    head = git_output("rev-parse", "HEAD")
    upstream = git_output("rev-parse", "@{u}")
    if head != upstream:
        raise RuntimeError(f"HEAD {head} is not pushed upstream ({upstream})")
    return {"commit": head, "upstream_commit": upstream, "clean_status": status}


def require_clean_head(allow_unpushed: bool = False) -> dict[str, str | None]:
    """Provenance gate that always demands a clean, tracked==HEAD worktree.

    When allow_unpushed is False this is equivalent to require_clean_pushed:
    HEAD must also be pushed to its upstream. When allow_unpushed is True the
    upstream-push requirement is dropped (upstream may be missing entirely),
    but the exact HEAD commit SHA is still captured for the manifest and the
    worktree must be clean so the recorded SHA fully describes the tree.
    """
    status = git_output("status", "--porcelain")
    if status:
        raise RuntimeError(f"worktree is not clean:\n{status}")
    head = git_output("rev-parse", "HEAD")
    if not allow_unpushed:
        upstream = git_output("rev-parse", "@{u}")
        if head != upstream:
            raise RuntimeError(
                f"HEAD {head} is not pushed upstream ({upstream}); pass "
                "--allow-unpushed to record the local SHA instead"
            )
        return {
            "commit": head,
            "upstream_commit": upstream,
            "clean_status": status,
            "allow_unpushed": False,
        }
    try:
        upstream = git_output("rev-parse", "@{u}")
    except subprocess.CalledProcessError:
        upstream = None
    return {
        "commit": head,
        "upstream_commit": upstream,
        "clean_status": status,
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

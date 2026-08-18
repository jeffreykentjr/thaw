"""Shared provenance and preflight helpers for rebuttal experiments."""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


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


def runtime_provenance(simulator: Path) -> dict:
    return {
        "python": sys.version,
        "platform": platform.platform(),
        "packages": package_versions(),
        "simulator_path": str(simulator),
        "simulator_sha256": sha256_file(simulator),
    }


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

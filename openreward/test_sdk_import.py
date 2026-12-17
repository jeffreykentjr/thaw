"""The local openreward package must not hide the OpenReward SDK.

Both are named ``openreward``. openreward/_sdk.py, which server.py imports
first, appends the installed SDK's package directory to the local package
path, so
``openreward.environments`` is the SDK and server.py serves the real
environment rather than its stubs. These tests install a small fake SDK in
a temporary directory, so they run without the real one; the last test runs
the streaming patch against the real SDK when it is installed.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / "openreward"

FAKE_ENVIRONMENTS = textwrap.dedent('''
    """A stand-in for the SDK's environments module."""
    from pydantic import BaseModel

    FAKE_SDK = True

    class Environment:
        def __init__(self, task_spec={}, secrets={}):
            self.task_spec = task_spec

    def tool(fn=None, *, shared=True):
        if fn is None:
            return lambda inner: inner
        return fn

    class ToolOutput(BaseModel):
        blocks: list = []
        metadata: dict | None = None
        reward: float | None = None
        finished: bool = False

    class TextBlock(BaseModel):
        text: str
        type: str = "text"

    class Split(BaseModel):
        name: str
        type: str
''')


def _fake_sdk(tmp_path: Path) -> Path:
    site = tmp_path / "site"
    package = site / "openreward"
    (package / "environments").mkdir(parents=True)
    (package / "__init__.py").write_text("raise ImportError('the SDK __init__ must not run')\n")
    (package / "environments" / "__init__.py").write_text(FAKE_ENVIRONMENTS)
    (package / "sdk_only.py").write_text("from openreward.environments import FAKE_SDK\n")
    return site


def _run(code: str, site: Path) -> dict:
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(site), str(ROOT)])
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env=env,
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout.strip().splitlines()[-1])


def test_server_imports_the_sdk_from_the_repository_root(tmp_path):
    site = _fake_sdk(tmp_path)
    out = _run(textwrap.dedent("""
        import json
        import openreward
        from openreward import server, sdk_only
        print(json.dumps({
            "available": server.SDK_AVAILABLE,
            "environment_module": server.Environment.__module__,
            "sdk_only": sdk_only.FAKE_SDK,
            "local_first": openreward.__path__[0],
        }))
    """), site)
    assert out["available"] is True
    assert out["environment_module"] == "openreward.environments"
    assert out["sdk_only"] is True
    assert out["local_first"] == str(LOCAL)


def test_server_falls_back_to_stubs_without_the_sdk(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = _run(textwrap.dedent("""
        import json, sys
        import importlib.machinery
        real = importlib.machinery.PathFinder.find_spec
        def hide_sdk(name, path=None, target=None):
            spec = real(name, path, target)
            if name == "openreward" and spec is not None and "site-packages" in (spec.origin or ""):
                return None
            return spec
        importlib.machinery.PathFinder.find_spec = hide_sdk
        from openreward import server
        print(json.dumps({"available": server.SDK_AVAILABLE,
                          "environment_module": server.Environment.__module__}))
    """), empty)
    assert out == {"available": False, "environment_module": "openreward.server"}


def test_no_local_module_shadows_an_sdk_module():
    import openreward
    from openreward import _sdk

    _sdk.install()
    sdk_dirs = [Path(p) for p in openreward.__path__ if Path(p) != LOCAL]
    if not sdk_dirs:
        pytest.skip("the OpenReward SDK is not installed")
    local = {p.stem for p in LOCAL.glob("*.py")} | {
        p.name for p in LOCAL.iterdir() if (p / "__init__.py").exists()
    }
    sdk = set()
    for directory in sdk_dirs:
        sdk |= {p.stem for p in directory.glob("*.py")}
        sdk |= {p.name for p in directory.iterdir() if (p / "__init__.py").exists()}
    assert local & sdk <= {"__init__"}


def test_streaming_progress_patch_runs_against_the_real_sdk():
    from openreward import server

    if not server.SDK_AVAILABLE:
        pytest.skip("the OpenReward SDK is not installed")
    from openreward.environments import reconnect

    server._install_streaming_progress_support()

    class Request:
        async def is_disconnected(self) -> bool:
            return False

    async def slow_tool():
        for step in range(3):
            await asyncio.sleep(0.01)
            server._emit_progress_event({"step": step + 1})
        return json.dumps({"ok": True, "output": {"blocks": [], "finished": False}})

    async def collect():
        return [event async for event in reconnect.sse_task_stream(slow_tool, Request())]

    events = asyncio.run(collect())
    assert events[0]["event"] == "task_id"
    assert [e for e in events if e["event"] == "progress"]
    assert events[-1]["event"] == "end"

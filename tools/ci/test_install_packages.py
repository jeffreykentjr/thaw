"""Exercise failure propagation and owned process deadlines without installing packages."""

import json
import os
from pathlib import Path
import subprocess
import textwrap

import pytest


SCRIPT = Path(__file__).with_name("install_packages.sh")


@pytest.fixture
def runner(tmp_path):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    log = tmp_path / "calls.jsonl"
    programs = {
        "sudo": "#!/bin/sh\nexec \"$@\"\n",
        "timeout": "#!/bin/sh\nshift 2\nexec /usr/bin/timeout --kill-after=0.1s 0.5s \"$@\"\n",
        "apt-get": textwrap.dedent("""\
            #!/usr/bin/env python3
            import json, os, sys, time
            args = sys.argv[1:]
            with open(os.environ['PACKAGE_TEST_LOG'], 'a') as stream:
                stream.write(json.dumps(args) + '\\n')
            operation = 'update' if args[-1] == 'update' else 'install'
            if os.environ.get('PACKAGE_TEST_STALL') == operation:
                time.sleep(60)
            sys.exit(int(os.environ.get('PACKAGE_TEST_' + operation.upper(), '0')))
            """),
    }
    for name, body in programs.items():
        program = bindir / name
        program.write_text(body)
        program.chmod(0o755)

    def run(packages=("cmake",), **settings):
        environment = dict(os.environ, PATH=f"{bindir}:{os.environ['PATH']}",
                           PACKAGE_TEST_LOG=str(log))
        environment.update(settings)
        result = subprocess.run(["bash", str(SCRIPT), *packages], env=environment,
                                capture_output=True, text=True, timeout=3)
        calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, calls

    return run


def test_success_preserves_packages_and_requires_complete_indexes(runner):
    result, calls = runner(("pkg-config", "libudev-dev", "libwayland-dev", "libasound2-dev"))
    assert result.returncode == 0
    assert len(calls) == 2
    assert "APT::Update::Error-Mode=any" in calls[0]
    for call in calls:
        assert "Acquire::Retries=2" in call
        assert "Acquire::http::Timeout=30" in call
        assert "Acquire::https::Timeout=30" in call
    assert calls[1][-6:] == ["install", "-y", "pkg-config", "libudev-dev", "libwayland-dev", "libasound2-dev"]


def test_index_failure_prevents_install(runner):
    result, calls = runner(PACKAGE_TEST_UPDATE="100")
    assert result.returncode == 100
    assert len(calls) == 1


def test_install_failure_propagates(runner):
    result, calls = runner(PACKAGE_TEST_INSTALL="100")
    assert result.returncode == 100
    assert len(calls) == 2


@pytest.mark.parametrize("operation,call_count", [("update", 1), ("install", 2)])
def test_stalled_process_is_bounded(runner, operation, call_count):
    result, calls = runner(PACKAGE_TEST_STALL=operation)
    assert result.returncode == 124
    assert len(calls) == call_count


def test_missing_packages_does_not_invoke_apt(runner):
    result, calls = runner(())
    assert result.returncode == 2
    assert "usage:" in result.stderr
    assert calls == []

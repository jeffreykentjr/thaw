"""Exercise failure propagation and owned process deadlines without installing packages."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import textwrap
import time

import pytest


SCRIPT = Path(__file__).with_name("install_packages.sh")


def _child_state(identity):
    """Observe the recorded child, without confusing a reused PID with it."""
    try:
        fields = Path(f"/proc/{identity['pid']}/stat").read_text().rsplit(")", 1)[1].split()
    except (FileNotFoundError, ProcessLookupError):
        return None
    return fields[0] if int(fields[19]) == identity["start_ticks"] else None


def _assert_child_exited(identity, timeout=1.0):
    deadline = time.monotonic() + timeout
    while True:
        state = _child_state(identity)
        # Group SIGKILL may terminate timeout before its descendants get CPU.
        # A dead descendant can await its host reaper, but cannot stay running.
        if state in (None, "Z"):
            return
        remaining = deadline - time.monotonic()
        assert remaining > 0, f"child {identity['pid']} still alive in state {state}"
        time.sleep(min(0.01, remaining))


def _kill_owned_child(identity):
    try:
        descriptor = os.pidfd_open(identity["pid"])
    except ProcessLookupError:
        return
    try:
        if _child_state(identity) not in (None, "Z"):
            try:
                signal.pidfd_send_signal(descriptor, signal.SIGKILL)
            except ProcessLookupError:
                pass
    finally:
        os.close(descriptor)


@pytest.mark.parametrize("error", [FileNotFoundError, ProcessLookupError])
def test_disappearing_child_record_is_an_exit(monkeypatch, error):
    identity = {"pid": 1, "start_ticks": 1}

    def vanished(path, *args, **kwargs):
        assert str(path) == "/proc/1/stat"
        raise error("child record disappeared during read")

    monkeypatch.setattr(Path, "read_text", vanished)
    assert _child_state(identity) is None
    _assert_child_exited(identity)


def test_unreadable_child_record_does_not_establish_exit(monkeypatch):
    def unreadable(path, *args, **kwargs):
        raise PermissionError("child state cannot be observed")

    monkeypatch.setattr(Path, "read_text", unreadable)
    with pytest.raises(PermissionError):
        _assert_child_exited({"pid": 1, "start_ticks": 1})


@pytest.fixture
def runner(tmp_path):
    bindir = tmp_path / "bin"
    bindir.mkdir()
    log = tmp_path / "calls.jsonl"
    programs = {
        "sudo": "#!/bin/sh\nexec \"$@\"\n",
        "timeout": f"#!{sys.executable}\n" + textwrap.dedent("""\
            import os, sys
            args = sys.argv[1:]
            duration = '5m' if args[-1] == 'update' else '15m'
            assert args[:3] == ['--kill-after=15s', duration, 'apt-get']
            os.execv('/usr/bin/timeout', ['timeout', '--kill-after=0.1s', '0.5s', *args[2:]])
            """),
        "apt-get": f"#!{sys.executable}\n" + textwrap.dedent("""\
            import json, os, pathlib, signal, subprocess, sys, time
            args = sys.argv[1:]
            with open(os.environ['PACKAGE_TEST_LOG'], 'a') as stream:
                stream.write(json.dumps(args) + '\\n')
            operation = 'update' if args[-1] == 'update' else 'install'
            if os.environ.get('PACKAGE_TEST_STALL') == operation:
                if os.environ.get('PACKAGE_TEST_CHILD'):
                    child = subprocess.Popen([sys.executable, '-c',
                        'import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(60)'])
                    with open(os.environ['PACKAGE_TEST_CHILD'], 'w') as stream:
                        fields = pathlib.Path(f'/proc/{child.pid}/stat').read_text().rsplit(')', 1)[1].split()
                        json.dump({'pid': child.pid, 'start_ticks': int(fields[19])}, stream)
                    signal.signal(signal.SIGTERM, signal.SIG_IGN)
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


@pytest.mark.parametrize("packages", [
    ("cmake",),
    ("cmake", "ffmpeg"),
    ("pkg-config", "libudev-dev", "libwayland-dev", "libasound2-dev"),
    ("poppler-utils",),
])
def test_success_preserves_packages_and_requires_complete_indexes(runner, packages):
    result, calls = runner(packages)
    assert result.returncode == 0
    assert len(calls) == 2
    assert "APT::Update::Error-Mode=any" in calls[0]
    for call in calls:
        assert "Acquire::Retries=2" in call
        assert "Acquire::http::Timeout=30" in call
        assert "Acquire::https::Timeout=30" in call
    assert calls[1][-len(packages)-3:] == ["install", "-y", "--no-install-recommends", *packages]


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


@pytest.mark.parametrize("operation,call_count", [("update", 1), ("install", 2)])
def test_stalled_process_and_child_that_ignore_term_are_killed(runner, tmp_path, operation, call_count):
    child_record = tmp_path / "child.pid"
    result, calls = runner(PACKAGE_TEST_STALL=operation, PACKAGE_TEST_CHILD=str(child_record))
    identity = json.loads(child_record.read_text())
    try:
        assert result.returncode == 137
        assert len(calls) == call_count
        _assert_child_exited(identity)
    finally:
        _kill_owned_child(identity)


def test_cleanup_observation_rejects_running_child():
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) as child:
        fields = Path(f"/proc/{child.pid}/stat").read_text().rsplit(")", 1)[1].split()
        identity = {"pid": child.pid, "start_ticks": int(fields[19])}
        try:
            with pytest.raises(AssertionError, match="still alive"):
                _assert_child_exited(identity, timeout=0.05)
            assert child.poll() is None
        finally:
            child.kill()


def test_child_cleanup_does_not_signal_different_process_identity():
    with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"]) as child:
        fields = Path(f"/proc/{child.pid}/stat").read_text().rsplit(")", 1)[1].split()
        old_identity = {"pid": child.pid, "start_ticks": int(fields[19]) - 1}
        try:
            _assert_child_exited(old_identity)
            _kill_owned_child(old_identity)
            assert child.poll() is None
        finally:
            child.kill()


def test_missing_packages_does_not_invoke_apt(runner):
    result, calls = runner(())
    assert result.returncode == 2
    assert "usage:" in result.stderr
    assert calls == []

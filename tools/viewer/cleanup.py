"""Attempt every owned teardown operation while retaining the first failure."""

import hashlib
from pathlib import Path
import threading

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def bounded(action, seconds):
    """Wait a bounded time for operations whose internal lock may be stuck.

    The worker owns the outstanding operation. Process teardown must still run
    after a timeout to release a writer/socket lock, and retained handles allow
    subsequent cleanup to retry. A blocked close cannot hold the launcher open.
    """
    done = threading.Event()
    result, errors = [], []
    def work():
        try:
            result.append(action())
        except BaseException as error:
            errors.append(error)
        finally:
            done.set()
    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    if not done.wait(seconds):
        raise TimeoutError(f'Owned cleanup operation exceeded {seconds} seconds')
    if errors:
        raise errors[0]
    return result[0]


class Teardown:
    def __init__(self, errors=None, first=None):
        self.errors = errors if errors is not None else []
        self.first = first

    def attempt(self, label, action, *, timeout=None):
        try:
            return action() if timeout is None else bounded(action, timeout)
        except BaseException as error:
            self.errors.append(f'{label}: {type(error).__name__}: {error}')
            if self.first is None:
                self.first = error
            return None

    def raise_first(self):
        if self.first is not None:
            for error in self.errors:
                self.first.add_note(error)
            raise self.first


def finish_process(process, *, interrupt=False, force=False):
    """Reap an owned process, falling back to kill after a signal/wait failure."""
    teardown = Teardown()
    if interrupt:
        teardown.attempt('Signal encoder', lambda: process.send_signal(2), timeout=2)
        force = force or bool(teardown.errors)
    def kill():
        count = len(teardown.errors)
        teardown.attempt('Kill encoder', lambda: process.kill(), timeout=2)
        if len(teardown.errors) != count:
            # A failed kill must not defer its retry until buffered stdin.close,
            # which may hold forever behind a blocked writer.
            teardown.attempt('Retry encoder kill', lambda: process.kill(), timeout=2)
    if force:
        kill()
    code = teardown.attempt('Wait for encoder', lambda: process.wait(timeout=5), timeout=6)
    if code is None:
        kill()
        code = teardown.attempt('Reap encoder', lambda: process.wait(timeout=5), timeout=6)
    teardown.raise_first()
    return code

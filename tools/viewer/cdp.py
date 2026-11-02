"""Own a continuously drained CDP connection and bounded public log writer."""
import base64
import hashlib
import io
import json
from pathlib import Path
import queue
import sys
import threading
import time
import types

from tools.viewer.cleanup import Teardown, bounded

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
_DEADLINE = threading.local()


class CallDeadline:
    """Restrict nested browser commands to their original predicate deadline."""
    def __init__(self, deadline):
        self.deadline = deadline

    def __enter__(self):
        self.previous = getattr(_DEADLINE, 'value', None)
        _DEADLINE.value = min(self.previous, self.deadline) if self.previous is not None else self.deadline

    def __exit__(self, *args):
        _DEADLINE.value = self.previous


def check_owner(owner, kind):
    """Reject retained old effective methods on an otherwise current owner."""
    if type(owner) is not kind:
        raise RuntimeError('Loaded browser owner differs from the bound helper')
    for name, method in vars(kind).items():
        if isinstance(method, types.FunctionType):
            effective = getattr(owner, name)
            if getattr(effective, '__func__', None) is not method or getattr(effective, '__self__', None) is not owner:
                raise RuntimeError(f'Loaded browser effective method differs: {name}')


class Connection:
    def __init__(self, socket, event_handler):
        self.ws = socket
        self.event_handler = event_handler
        self.condition = threading.Condition()
        self.send_lock = threading.Lock()
        self.ident = 0
        self.pending = {}
        self.error = None
        self.closed = False
        self.done = threading.Event()
        self.frame = None
        self.frame_number = 0
        self.ws.settimeout(.25)
        self.thread = threading.Thread(target=self.receive, daemon=True)
        self.thread.start()

    def fail(self, error):
        with self.condition:
            if self.error is None:
                self.error = error
            self.condition.notify_all()

    def check(self):
        if self.error is not None:
            raise self.error
        if self.closed:
            raise RuntimeError('Browser CDP connection is closed')

    def receive(self):
        import websocket
        try:
            while not self.done.is_set():
                try:
                    data = self.ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                if not data:
                    raise RuntimeError('Browser CDP connection ended')
                row = json.loads(data)
                if 'id' in row:
                    with self.condition:
                        if row['id'] in self.pending:
                            self.pending[row['id']] = row
                            self.condition.notify_all()
                elif row.get('method') == 'Page.screencastFrame':
                    with self.condition:
                        self.frame, self.frame_number = row, self.frame_number + 1
                        self.condition.notify_all()
                else:
                    self.event_handler(row)
        except Exception as error:
            if not self.done.is_set():
                self.fail(error)

    def call(self, method, params, timeout=15):
        check_owner(self, Connection)
        deadline = min(time.monotonic() + timeout, getattr(_DEADLINE, 'value', None) or float('inf'))
        if not self.send_lock.acquire(timeout=max(0, deadline - time.monotonic())):
            raise TimeoutError(f'DevTools {method} exceeded its total deadline')
        ident = None
        try:
            with self.condition:
                self.check()
                self.ident += 1
                ident = self.ident
                self.pending[ident] = None
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f'DevTools {method} exceeded its total deadline')
            bounded(lambda: self.ws.send(json.dumps({'id': ident, 'method': method, 'params': params})), remaining)
        except Exception as error:
            if ident is not None:
                with self.condition:
                    self.pending.pop(ident, None)
            self.fail(error)
            raise
        finally:
            self.send_lock.release()
        try:
            with self.condition:
                while True:
                    self.check()
                    row = self.pending[ident]
                    if row is not None:
                        if time.monotonic() > deadline:
                            raise TimeoutError(f'DevTools {method} exceeded its total deadline')
                        if 'error' in row:
                            raise RuntimeError(f'DevTools {method} failed')
                        return row.get('result', {})
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError(f'DevTools {method} exceeded its total deadline')
                    self.condition.wait(remaining)
        finally:
            with self.condition:
                self.pending.pop(ident, None)

    def wait_frame(self, after, timeout=15):
        deadline = min(time.monotonic() + timeout, getattr(_DEADLINE, 'value', None) or float('inf'))
        with self.condition:
            while self.frame_number <= after:
                self.check()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError('Browser viewport frame exceeded its total deadline')
                self.condition.wait(remaining)
            self.check()
            return self.frame_number, self.frame

    def close(self):
        check_owner(self, Connection)
        teardown = Teardown(first=self.error)
        with self.condition:
            self.closed = True
            self.condition.notify_all()
        self.done.set()
        # Abort the transport before close can wait behind a protocol/send lock.
        if hasattr(self.ws, 'abort'):
            teardown.attempt('Abort CDP transport', self.ws.abort, timeout=2)
        before = len(teardown.errors)
        teardown.attempt('Close CDP socket', self.ws.close, timeout=2)
        if len(teardown.errors) != before:
            teardown.attempt('Retry CDP socket close', self.ws.close, timeout=2)
        if hasattr(self.ws, 'shutdown'):
            teardown.attempt('Release CDP transport descriptor', self.ws.shutdown, timeout=2)
        teardown.attempt('Join CDP receive owner', lambda: self.thread.join(2))
        if self.thread.is_alive():
            teardown.attempt('Verify CDP receive exit', lambda: (_ for _ in ()).throw(RuntimeError('Browser CDP receive owner did not stop')))
        teardown.raise_first()


class PublicLogs:
    """Keep every successful run's public row without blocking the CDP reader."""
    def __init__(self, streams, capacity=1024):
        self.streams = streams
        self.rows = queue.Queue(capacity)
        self.error = None
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.write, daemon=True)
        self.thread.start()

    def check(self):
        if self.error is not None:
            raise self.error

    def submit(self, kind, value):
        check_owner(self, PublicLogs)
        self.check()
        try:
            self.rows.put_nowait((kind, value))
        except queue.Full:
            self.error = RuntimeError('Public browser log writer cannot keep up; capture is incomplete')
            raise self.error

    def write(self):
        try:
            while not self.done.is_set() or not self.rows.empty():
                try:
                    kind, value = self.rows.get(timeout=.25)
                except queue.Empty:
                    continue
                stream = self.streams[kind]
                stream.write(json.dumps(value) + '\n')
                stream.flush()
                self.rows.task_done()
        except Exception as error:
            if self.error is None:
                self.error = error

    def close(self):
        check_owner(self, PublicLogs)
        self.done.set()
        self.thread.join(2)
        self.check()
        if self.thread.is_alive():
            raise TimeoutError('Public browser log writer did not stop')


def jpeg_size(data):
    from PIL import Image
    with Image.open(io.BytesIO(data)) as image:
        return image.size


def prepare_viewport(connection, viewport, out, timeout=15):
    """Establish actual compositor JPEG dimensions before recording/navigation."""
    deadline = time.monotonic() + timeout
    probes = []
    started = False
    first_bad = None
    try:
        with CallDeadline(deadline):
            connection.call('Emulation.setDeviceMetricsOverride', {'width': viewport[0], 'height': viewport[1], 'deviceScaleFactor': 1, 'mobile': False})
            connection.call('Emulation.setVisibleSize', {'width': viewport[0], 'height': viewport[1]})
            connection.call('Runtime.evaluate', {'expression': 'new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve([innerWidth, innerHeight]))))', 'awaitPromise': True, 'returnByValue': True})
            after = connection.frame_number
            connection.call('Page.startScreencast', {'format': 'jpeg', 'quality': 85})
            started = True
            while time.monotonic() < deadline:
                after, row = connection.wait_frame(after)
                data = base64.b64decode(row['params']['data'])
                size = jpeg_size(data)
                probes.append({'size': list(size), 'metadata': row['params']['metadata']})
                connection.call('Page.screencastFrameAck', {'sessionId': row['params']['sessionId']})
                if size == tuple(viewport):
                    (out / 'viewport-ready.jpg').write_bytes(data)
                    return
                if first_bad is None:
                    first_bad = data
                    (out / 'viewport-not-ready.jpg').write_bytes(data)
            raise RuntimeError('Browser compositor did not establish the exact requested viewport')
    finally:
        teardown = Teardown(first=sys.exception())
        if started:
            # This cleanup runs after the readiness deadline scope restores.
            teardown.attempt('Stop viewport readiness screencast', lambda: connection.call('Page.stopScreencast', {}, timeout=2))
        teardown.attempt('Record actual viewport readiness', lambda: (out / 'browser-viewport-readiness.json').write_text(json.dumps({'expected': viewport, 'probes': probes, 'scope': 'Before movie start and game navigation; no recorded frame is dropped or resized.'}, indent=2) + '\n'))
        teardown.raise_first()

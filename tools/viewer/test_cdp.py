"""Real WebSocket oracles for fresh browser state and finite owner lifetimes."""
import base64
import hashlib
import io
import json
import socket
import struct
import threading
import time

import pytest
import websocket

from tools.viewer import cdp
from tools.viewer.selfplay import Browser, Capture


class Endpoint:
    """A small actual RFC 6455 peer; tests control event/ack order independently."""
    def __init__(self, handler=None):
        self.handler = handler
        self.listener = socket.socket()
        self.listener.bind(('127.0.0.1', 0))
        self.listener.listen()
        self.listener.settimeout(2)
        self.address = f'ws://127.0.0.1:{self.listener.getsockname()[1]}/fixture'
        self.socket = None
        self.lock = threading.Lock()
        self.done, self.connected = threading.Event(), threading.Event()
        self.errors = []
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def exact(self, count):
        data = b''
        while len(data) < count and not self.done.is_set():
            try:
                part = self.socket.recv(count - len(data))
            except socket.timeout:
                continue
            if not part:
                return None
            data += part
        return data if len(data) == count else None

    def receive(self):
        header = self.exact(2)
        if header is None:
            return None
        opcode = header[0] & 15
        length = header[1] & 127
        if length == 126:
            length = struct.unpack('!H', self.exact(2))[0]
        elif length == 127:
            length = struct.unpack('!Q', self.exact(8))[0]
        mask = self.exact(4) if header[1] & 128 else None
        payload = self.exact(length)
        if payload is None or opcode == 8:
            return None
        if mask:
            payload = bytes(value ^ mask[i % 4] for i, value in enumerate(payload))
        return json.loads(payload)

    def send(self, row):
        data = json.dumps(row).encode()
        size = len(data)
        prefix = bytes([0x81, size]) if size < 126 else bytes([0x81, 126]) + struct.pack('!H', size)
        if size >= 65536:
            prefix = bytes([0x81, 127]) + struct.pack('!Q', size)
        with self.lock:
            self.socket.sendall(prefix + data)

    def serve(self):
        try:
            self.socket, _ = self.listener.accept()
            header = b''
            while b'\r\n\r\n' not in header:
                header += self.socket.recv(4096)
            key = next(line.split(':', 1)[1].strip() for line in header.decode().splitlines() if line.lower().startswith('sec-websocket-key:'))
            accept = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
            self.socket.sendall(('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + accept + '\r\n\r\n').encode())
            self.socket.settimeout(.25)
            self.connected.set()
            while not self.done.is_set():
                row = self.receive()
                if row is None:
                    break
                if self.handler:
                    self.handler(row, self)
                else:
                    self.send({'id': row['id'], 'result': {}})
        except (OSError, TypeError):
            if not self.done.is_set() and not self.connected.is_set():
                self.errors.append('Handshake failed')
        except Exception as error:
            self.errors.append(error)
        finally:
            if self.socket is not None:
                self.socket.close()

    def close(self):
        self.done.set()
        if self.socket is not None:
            try:
                self.socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        self.listener.close()
        self.thread.join(2)
        assert not self.thread.is_alive()
        assert not self.errors


def connected(handler=None, event=None):
    endpoint = Endpoint(handler)
    ws = websocket.create_connection(endpoint.address, timeout=2)
    assert endpoint.connected.wait(1)
    owner = cdp.Connection(ws, event or (lambda row: None))
    return endpoint, owner


def wait_for(predicate, seconds=2):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.005)
    raise AssertionError('Expected actual peer/owner state did not arrive')


def public_state(tick, settled=False):
    return {'method': 'Runtime.consoleAPICalled', 'params': {'type': 'log', 'timestamp': time.time() * 1000, 'args': [{'value': 'THAW_UI ' + json.dumps({'buttons': [], 'displayed_tick': tick, 'debrief_settled': settled})}]}}


def test_idle_browser_consumes_high_rate_state_and_preserves_all_public_rows(tmp_path):
    driver = object.__new__(Browser)
    driver.ui_state, driver.evidence_state, driver.render_errors = {'buttons': []}, None, []
    driver.state_lock = threading.Lock()
    ui, console = (tmp_path/'ui.jsonl').open('w'), (tmp_path/'console.jsonl').open('w')
    driver.public_logs = cdp.PublicLogs({'ui': ui, 'console': console})
    endpoint, driver.cdp = connected(event=driver.event)
    try:
        for tick in range(600):
            endpoint.send(public_state(tick, tick == 599))
        # No command or UI barrier is issued while events arrive. The old
        # synchronous Browser.call left this state stale until its next ack drain.
        wait_for(lambda: driver.ui_state.get('displayed_tick') == 599)
        assert driver.ui_state['debrief_settled'] is True
        assert driver.ui()['debrief_settled'] is True
    finally:
        driver.cdp.close()
        driver.public_logs.close()
        ui.close(); console.close(); endpoint.close()
    rows = [json.loads(line) for line in (tmp_path/'ui.jsonl').read_text().splitlines()]
    assert [r['displayed_tick'] for r in rows] == list(range(600))


def test_total_call_deadline_covers_delayed_ack_and_late_ack_cannot_match_next_call():
    def handler(row, peer):
        if row['method'] == 'delay':
            peer.done.wait(.12)
        peer.send({'id': row['id'], 'result': {'method': row['method']}})
    endpoint, owner = connected(handler)
    try:
        start = time.monotonic()
        with pytest.raises(TimeoutError, match='total deadline'):
            owner.call('delay', {}, timeout=.03)
        assert time.monotonic() - start < .3
        assert owner.call('next', {}, timeout=1) == {'method': 'next'}
        assert not owner.pending
    finally:
        owner.close(); endpoint.close()


def test_original_predicate_deadline_bounds_nested_browser_call(tmp_path):
    endpoint, owner = connected(lambda row, peer: None)
    capture = Capture(tmp_path/'absent.jsonl')
    try:
        start = time.monotonic()
        with pytest.raises(TimeoutError, match='total deadline'):
            capture.wait(lambda: owner.call('no-ack', {}, timeout=15), 'displayed mission debrief with settled counters', timeout=.04)
        assert time.monotonic() - start < .3
        assert not owner.pending
    finally:
        owner.close(); endpoint.close()


def test_total_call_deadline_does_not_reset_on_continuous_events():
    event_stop = threading.Event()
    endpoint, owner = connected(lambda row, peer: None)
    def flood():
        while not event_stop.wait(.005):
            endpoint.send({'method': 'fixture.event'})
    writer = threading.Thread(target=flood, daemon=True)
    try:
        writer.start()
        start = time.monotonic()
        with pytest.raises(TimeoutError, match='total deadline'):
            owner.call('no-ack', {}, timeout=.04)
        assert time.monotonic() - start < .3
    finally:
        event_stop.set(); writer.join(1); owner.close(); endpoint.close()


def test_close_wakes_pending_call_and_reaps_actual_receive_owner():
    received = threading.Event()
    endpoint, owner = connected(lambda row, peer: received.set())
    errors = []
    def call():
        try:
            owner.call('no-ack', {}, timeout=15)
        except Exception as error:
            errors.append(error)
    waiter = threading.Thread(target=call, daemon=True)
    try:
        waiter.start()
        # The peer must receive the command before this tests response-wait
        # cancellation; otherwise teardown can race the socket send itself.
        assert received.wait(1)
        owner.close()
        waiter.join(1)
        assert not waiter.is_alive() and not owner.thread.is_alive()
        assert errors and 'closed' in str(errors[0])
    finally:
        endpoint.close()


def test_actual_websocket_send_lock_cannot_extend_command_deadline():
    endpoint, owner = connected()
    owner.ws.lock.acquire()
    try:
        start = time.monotonic()
        with pytest.raises(TimeoutError):
            owner.call('blocked-send', {}, timeout=.04)
        assert time.monotonic() - start < .3
    finally:
        owner.ws.lock.release()
        try:
            owner.close()
        except TimeoutError:
            pass
        endpoint.close()
    assert not owner.thread.is_alive()


def test_blocked_public_log_fails_closed_without_blocking_actual_socket_reader():
    entered, release = threading.Event(), threading.Event()
    class Stream(io.StringIO):
        def write(self, value):
            entered.set()
            assert release.wait(3)
            return super().write(value)
    stream = Stream()
    logs = cdp.PublicLogs({'ui': stream}, capacity=2)
    states = []
    def event(row):
        states.append(row['tick'])
        logs.submit('ui', row)
    endpoint, owner = connected(event=event)
    try:
        endpoint.send({'method': 'fixture.state', 'tick': 0})
        assert entered.wait(1)
        for tick in range(1, 5):
            endpoint.send({'method': 'fixture.state', 'tick': tick})
        wait_for(lambda: owner.error is not None)
        start = time.monotonic()
        with pytest.raises(RuntimeError, match='incomplete'):
            owner.call('cannot-admit', {})
        assert time.monotonic() - start < .3
        assert states[-1] == 3 and logs.rows.qsize() == 2
    finally:
        release.set()
        with pytest.raises(RuntimeError, match='incomplete'):
            owner.close()
        with pytest.raises(RuntimeError, match='incomplete'):
            logs.close()
        endpoint.close()
    assert not owner.thread.is_alive() and not logs.thread.is_alive()


def test_actual_socket_close_failure_retries_and_does_not_skip_reader_reap():
    endpoint, owner = connected()
    original = owner.ws.close
    error = OSError('first close failed')
    count = []
    def close():
        count.append(True)
        if len(count) == 1:
            raise error
        original()
    owner.ws.close = close
    try:
        with pytest.raises(OSError) as raised:
            owner.close()
        assert raised.value is error
        assert len(count) == 2 and not owner.thread.is_alive()
    finally:
        original(); endpoint.close()


def test_recorded_jpeg_dimensions_reject_actual_odd_frame_before_encoder_write(tmp_path):
    from PIL import Image
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    recorder.browser_viewport = (1280, 720)
    recorder.last, recorder.written = None, 0
    image = io.BytesIO()
    Image.new('RGB', (1280, 577)).save(image, format='JPEG')
    try:
        with pytest.raises(RuntimeError, match='exact requested viewport'):
            recorder.event({'method': 'Page.screencastFrame', 'params': {'data': base64.b64encode(image.getvalue()).decode()}})
        assert recorder.last is None and recorder.written == 0
        assert cdp.jpeg_size((tmp_path/'session-invalid-viewport.jpg').read_bytes()) == (1280, 577)
    finally:
        recorder.log.close()


@pytest.mark.parametrize('alias', ['CDPConnection', 'PublicLogs', 'CallDeadline', 'prepare_viewport'])
def test_capture_rejects_retained_browser_helper_alias_before_resources(tmp_path, monkeypatch, alias):
    from types import SimpleNamespace
    from tools.viewer import selfplay
    monkeypatch.setattr(selfplay, alias, object())
    with pytest.raises(RuntimeError, match='alias.*differ'):
        selfplay.run(SimpleNamespace(record_video=True, out=tmp_path/'never-created'))
    assert not (tmp_path/'never-created').exists()


def test_effective_old_browser_method_is_not_bound_to_current_owner():
    endpoint, owner = connected()
    original = owner.close
    owner.call = lambda *args, **kwargs: {}
    try:
        with pytest.raises(RuntimeError, match='effective method'):
            cdp.check_owner(owner, cdp.Connection)
    finally:
        del owner.call
        original(); endpoint.close()


def test_browser_constructor_records_actual_first_jpeg_with_bound_viewport(tmp_path):
    """Use the source constructor, actual peer and real encoder, not manual fields."""
    from PIL import Image, ImageDraw
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    image = Image.new('RGB', (320, 180))
    draw = ImageDraw.Draw(image)
    for x in range(0, 320, 20):
        for y in range(0, 180, 20):
            draw.rectangle((x, y, x+19, y+19), fill=('orange' if (x+y)//20 % 2 else 'blue'))
    encoded = io.BytesIO(); image.save(encoded, format='JPEG')
    def handler(row, peer):
        peer.send({'id': row['id'], 'result': {}})
        if row['method'] == 'Page.startScreencast':
            peer.send({'method': 'Page.screencastFrame', 'params': {'data': base64.b64encode(encoded.getvalue()).decode(), 'sessionId': 1, 'metadata': {'deviceWidth': 320, 'deviceHeight': 180}}})
    endpoint = Endpoint(handler)
    recorder = None
    try:
        recorder = SessionVideo.browser(tmp_path, SimpleNamespace(video_fps=4, video_seconds=5, browser_size='320x180'), endpoint.address)
        wait_for(lambda: recorder.written > 0 or recorder.errors)
        assert recorder.browser_viewport == (320, 180) and not recorder.errors
        image.save(tmp_path/'scene.png')
        recorder.witness(tmp_path/'scene.png')
        recorder.finish()
        assert recorder.finished and not recorder.errors
        assert not recorder.thread and recorder.process is None
    finally:
        if recorder and not recorder.finished:
            recorder.finish()
        endpoint.close()


@pytest.mark.parametrize('mutation', ['reader_callback', 'driver_call', 'log_close'])
def test_producer_rejects_effective_browser_owner_aliases(mutation):
    from tools.viewer import producer
    driver = object.__new__(Browser)
    driver.ui_state, driver.evidence_state, driver.render_errors = {'buttons': []}, None, []
    driver.state_lock = threading.Lock()
    driver.public_logs = cdp.PublicLogs({'ui': io.StringIO(), 'console': io.StringIO()})
    endpoint, driver.cdp = connected(event=driver.event)
    try:
        producer.validate_browser_owner(driver)
        if mutation == 'reader_callback':
            driver.cdp.event_handler = lambda row: None
        elif mutation == 'driver_call':
            driver.call = lambda *args, **kwargs: {}
        else:
            driver.public_logs.close = lambda: None
        with pytest.raises(RuntimeError, match='(callback|effective method).*differ'):
            producer.validate_browser_owner(driver)
    finally:
        if mutation == 'log_close':
            del driver.public_logs.close
        driver.cdp.close(); driver.public_logs.close(); endpoint.close()


def test_reader_clears_previous_document_state_on_reload_events():
    driver = object.__new__(Browser)
    driver.ui_state, driver.evidence_state, driver.render_errors = {'debrief_settled': True}, {'old': True}, []
    driver.state_lock = threading.Lock()
    driver.public_logs = cdp.PublicLogs({'ui': io.StringIO(), 'console': io.StringIO()})
    endpoint, driver.cdp = connected(event=driver.event)
    try:
        endpoint.send({'method': 'Runtime.executionContextsCleared'})
        wait_for(lambda: driver.ui_state == {'buttons': []})
        assert driver.evidence_state is None
        endpoint.send(public_state(1, False))
        wait_for(lambda: driver.ui_state.get('displayed_tick') == 1)
        endpoint.send({'method': 'Page.frameNavigated', 'params': {'frame': {'id': 'main'}}})
        wait_for(lambda: driver.ui_state == {'buttons': []})
    finally:
        driver.cdp.close(); driver.public_logs.close(); endpoint.close()


def test_blocked_protocol_close_releases_actual_transport_before_send_lock_unblocks():
    endpoint, owner = connected()
    owner.ws.lock.acquire()
    try:
        with pytest.raises(TimeoutError):
            owner.call('blocked-send', {}, timeout=.03)
        start = time.monotonic()
        with pytest.raises(TimeoutError):
            owner.close()
        assert time.monotonic() - start < 3
        assert owner.ws.sock is None and not owner.thread.is_alive()
    finally:
        owner.ws.lock.release()
        endpoint.close()

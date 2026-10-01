"""A direct WebSocket relay to the runner's seat socket, for tests.

The human seat's browser reaches the runner through thaw-bridge's seat
route (HS-3, docs/reboot/human_seat_design.md section 6.4). Until that route
is on the branch a test runs against, this relay stands in for it on one
machine: a WebSocket server (standard library only; the environment has no
WebSocket package) on 127.0.0.1 that accepts `/seat/<id>` and relays text
frames to the runner's ROUTER as `[seat id, relay key, JSON]`, and the
runner's `[seat id, JSON]` back as text frames.

It checks no token and serves one connection at a time. Unlike the bridge
it sends no `resume` of its own: the viewer sends one on every open. It
sends `detach` when a connection closes, as the bridge does.

  .venv/bin/python tools/viewer/seat_ws_relay.py ENDPOINTS_FILE
      prints "relay -> ws://127.0.0.1:PORT" and serves until killed
"""

from __future__ import annotations

import base64
import hashlib
import json
import socket
import struct
import sys
import threading
import time
from pathlib import Path

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


def _read_endpoints(path, wait_s=300.0):
    deadline = time.monotonic() + wait_s
    path = Path(path)
    while True:
        try:
            data = json.loads(path.read_text())
            if data.get("seat_router") and data.get("relay_key"):
                return data
        except (OSError, ValueError):
            pass
        if time.monotonic() > deadline:
            raise TimeoutError(f"no endpoints file at {path}")
        time.sleep(0.05)


def frame(opcode, payload):
    """One server frame (unmasked, final)."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    if n < 126:
        head += bytes([n])
    elif n < 1 << 16:
        head += bytes([126]) + struct.pack(">H", n)
    else:
        head += bytes([127]) + struct.pack(">Q", n)
    return head + payload


def handshake(conn):
    """Read the upgrade request; answer 101 for /seat/<id>. Returns the
    seat id, or None after refusing."""
    request = b""
    while b"\r\n\r\n" not in request:
        chunk = conn.recv(4096)
        if not chunk:
            return None
        request += chunk
    lines = request.decode("latin-1").split("\r\n")
    path = lines[0].split(" ")[1] if len(lines[0].split(" ")) > 1 else ""
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    route = path.split("?", 1)[0].rstrip("/")
    key = headers.get("sec-websocket-key")
    if not route.startswith("/seat/") or not key:
        conn.sendall(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n")
        return None
    try:
        seat = int(route[len("/seat/"):])
    except ValueError:
        conn.sendall(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n")
        return None
    accept = base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()
    conn.sendall((
        "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
        f"Connection: Upgrade\r\nSec-WebSocket-Accept: {accept}\r\n\r\n"
    ).encode())
    return seat


class Relay:
    """One seat's WebSocket front door to the runner's ROUTER."""

    def __init__(self, endpoints_file, host="127.0.0.1", port=0):
        import zmq

        self._zmq = zmq
        self.endpoints = _read_endpoints(endpoints_file)
        self.key = str(self.endpoints["relay_key"]).encode()
        self.ctx = zmq.Context()
        self.dealer = self.ctx.socket(zmq.DEALER)
        self.dealer.setsockopt(zmq.LINGER, 0)
        self.dealer.connect(self.endpoints["seat_router"])
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.listener.bind((host, port))
        self.listener.listen(4)
        self.addr = f"{host}:{self.listener.getsockname()[1]}"
        self.frames_in = 0
        self.frames_out = 0
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, name="seat-relay", daemon=True)
        self._thread.start()

    def url(self, seat=0):
        return f"ws://{self.addr}/seat/{seat}"

    def _serve(self):
        self.listener.settimeout(0.2)
        while not self._stop.is_set():
            try:
                conn, _ = self.listener.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            try:
                seat = handshake(conn)
                if seat is not None:
                    self._relay(conn, seat)
            except (ConnectionError, OSError):
                pass
            finally:
                conn.close()

    def _relay(self, conn, seat):
        zmq = self._zmq
        seat_raw = str(seat).encode()
        conn.settimeout(0.02)
        pending = b""
        try:
            while not self._stop.is_set():
                # Runner to client.
                while self.dealer.poll(0):
                    frames = self.dealer.recv_multipart()
                    if len(frames) == 2 and frames[0] == seat_raw:
                        conn.sendall(frame(0x1, frames[1]))
                        self.frames_out += 1
                # Client to runner.
                try:
                    chunk = conn.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    return
                pending += chunk
                while True:
                    parsed = _parse(pending)
                    if parsed is None:
                        break
                    (opcode, payload), pending = parsed
                    if opcode == 0x8:
                        conn.sendall(frame(0x8, payload[:2]))
                        return
                    if opcode == 0x9:
                        conn.sendall(frame(0xA, payload))
                    elif opcode in (0x1, 0x2):
                        self.dealer.send_multipart([seat_raw, self.key, payload], zmq.NOBLOCK)
                        self.frames_in += 1
        finally:
            try:
                self.dealer.send_multipart([seat_raw, self.key, b'{"type":"detach"}'], zmq.NOBLOCK)
            except zmq.ZMQError:
                pass

    def close(self):
        self._stop.set()
        self.listener.close()
        self._thread.join(timeout=2.0)
        self.dealer.close(0)
        self.ctx.term()


def _parse(buf):
    """One whole frame off the front of buf: ((opcode, payload), rest), or
    None when more bytes are needed."""
    if len(buf) < 2:
        return None
    b0, b1 = buf[0], buf[1]
    length = b1 & 0x7F
    at = 2
    if length == 126:
        if len(buf) < 4:
            return None
        length = struct.unpack(">H", buf[2:4])[0]
        at = 4
    elif length == 127:
        if len(buf) < 10:
            return None
        length = struct.unpack(">Q", buf[2:10])[0]
        at = 10
    masked = b1 & 0x80
    mask = buf[at:at + 4] if masked else b"\0\0\0\0"
    at += 4 if masked else 0
    if len(buf) < at + length:
        return None
    data = bytearray(buf[at:at + length])
    for i in range(len(data)):
        data[i] ^= mask[i % 4]
    return (b0 & 0x0F, bytes(data)), buf[at + length:]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    relay = Relay(argv[0])
    print(f"relay -> {relay.url()}", flush=True)
    try:
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        pass
    relay.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

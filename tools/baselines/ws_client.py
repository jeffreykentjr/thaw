"""A small WebSocket client on the standard library (RFC 6455, client side,
no extensions, no TLS).

The Python environment has no WebSocket package (requirements-dev.txt), and
the headless seat bot needs one to reach the runner through thaw-bridge's seat
route the way a browser does (docs/reboot/human_seat_design.md, HS-3). It
speaks just what the bridge uses: text and binary messages, ping and pong,
close with a code.

    ws = WebSocket.connect("ws://127.0.0.1:9111/seat/0?token=...")
    ws.send_text('{"type": "ping", "nonce": 1}')
    kind, data = ws.recv(timeout=1.0)   # ("text", str), ("binary", bytes),
                                        # ("close", (code, reason)) or None
"""

from __future__ import annotations

import base64
import hashlib
import os
import socket
import struct
import time
from urllib.parse import urlsplit

_GUID = b"258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

OP_CONT, OP_TEXT, OP_BINARY, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA


class WebSocketError(RuntimeError):
    pass


class HandshakeRefused(WebSocketError):
    """The server answered the upgrade with an HTTP status other than 101."""

    def __init__(self, status, reason):
        super().__init__(f"HTTP {status} {reason}")
        self.status = int(status)
        self.reason = reason


class WebSocket:
    def __init__(self, sock):
        self.sock = sock
        self._buf = b""
        self._fragments = None
        self.closed = None  # (code, reason) once a close arrived

    @classmethod
    def connect(cls, url, timeout=10.0):
        parts = urlsplit(url)
        if parts.scheme != "ws":
            raise WebSocketError(f"only ws:// URLs are supported, got {parts.scheme!r}")
        host = parts.hostname or "127.0.0.1"
        port = parts.port or 80
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        key = base64.b64encode(os.urandom(16))
        request = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key.decode()}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode()
        sock.sendall(request)
        ws = cls(sock)
        head = ws._read_until(b"\r\n\r\n", timeout)
        lines = head.decode("latin-1").split("\r\n")
        status_parts = lines[0].split(" ", 2)
        status = int(status_parts[1]) if len(status_parts) > 1 else 0
        if status != 101:
            sock.close()
            raise HandshakeRefused(status, status_parts[2] if len(status_parts) > 2 else "")
        headers = {}
        for line in lines[1:]:
            if ":" in line:
                name, value = line.split(":", 1)
                headers[name.strip().lower()] = value.strip()
        expected = base64.b64encode(hashlib.sha1(key + _GUID).digest()).decode()
        if headers.get("sec-websocket-accept") != expected:
            sock.close()
            raise WebSocketError("bad Sec-WebSocket-Accept in the handshake")
        return ws

    # -- reading --

    def _read_until(self, marker, timeout):
        deadline = time.monotonic() + timeout
        while marker not in self._buf:
            try:
                self._fill(deadline)
            except ConnectionError:
                # A refusal without a full header (the bridge's 503).
                if self._buf:
                    return self._buf + marker
                raise
        index = self._buf.index(marker) + len(marker)
        head, self._buf = self._buf[:index], self._buf[index:]
        return head

    def _fill(self, deadline):
        remaining = deadline - time.monotonic() if deadline is not None else None
        if remaining is not None and remaining <= 0:
            raise TimeoutError
        self.sock.settimeout(remaining)
        try:
            chunk = self.sock.recv(65536)
        except socket.timeout:
            raise TimeoutError from None
        if not chunk:
            raise ConnectionError("the server closed the connection")
        self._buf += chunk

    @staticmethod
    def _parse(buf):
        """((fin, opcode, payload), bytes used) of the first whole frame in
        buf, or None while it is incomplete."""
        if len(buf) < 2:
            return None
        b0, b1 = buf[0], buf[1]
        length, pos = b1 & 0x7F, 2
        if length == 126:
            if len(buf) < 4:
                return None
            (length,) = struct.unpack("!H", buf[2:4])
            pos = 4
        elif length == 127:
            if len(buf) < 10:
                return None
            (length,) = struct.unpack("!Q", buf[2:10])
            pos = 10
        mask = None
        if b1 & 0x80:
            if len(buf) < pos + 4:
                return None
            mask = buf[pos:pos + 4]
            pos += 4
        if len(buf) < pos + length:
            return None
        payload = buf[pos:pos + length]
        if mask:
            payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        return (bool(b0 & 0x80), b0 & 0x0F, payload), pos + length

    def _frame(self, deadline):
        """One frame, or TimeoutError when none completes by the deadline.
        A partly read frame stays buffered."""
        while True:
            parsed = self._parse(self._buf)
            if parsed is not None:
                frame, used = parsed
                self._buf = self._buf[used:]
                return frame
            self._fill(deadline)

    def recv(self, timeout=None):
        """The next message: ("text", str), ("binary", bytes) or
        ("close", (code, reason)); None when nothing arrives in time.
        Pings are answered on the way."""
        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            try:
                fin, opcode, payload = self._frame(deadline)
            except TimeoutError:
                return None
            if opcode == OP_PING:
                self._send(OP_PONG, payload)
                continue
            if opcode == OP_PONG:
                continue
            if opcode == OP_CLOSE:
                code = struct.unpack("!H", payload[:2])[0] if len(payload) >= 2 else None
                reason = payload[2:].decode("utf-8", "replace")
                if self.closed is None:
                    self.closed = (code, reason)
                    try:
                        self._send(OP_CLOSE, payload[:2])
                    except OSError:
                        pass
                return "close", (code, reason)
            if opcode in (OP_TEXT, OP_BINARY):
                self._fragments = (opcode, [payload])
            elif opcode == OP_CONT and self._fragments is not None:
                self._fragments[1].append(payload)
            else:
                raise WebSocketError(f"unexpected opcode {opcode}")
            if fin:
                kind, parts = self._fragments
                self._fragments = None
                data = b"".join(parts)
                if kind == OP_TEXT:
                    return "text", data.decode("utf-8")
                return "binary", data

    # -- writing --

    def _send(self, opcode, payload):
        header = bytes([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack("!H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack("!Q", n)
        mask = os.urandom(4)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.settimeout(10.0)
        self.sock.sendall(header + mask + masked)

    def send_text(self, text):
        self._send(OP_TEXT, text.encode("utf-8"))

    def close(self, code=1000, reason=""):
        """Send a close frame, wait briefly for the server's, and close the
        socket."""
        if self.sock is None:
            return
        try:
            if self.closed is None:
                self._send(OP_CLOSE, struct.pack("!H", code) + reason.encode("utf-8"))
                deadline = time.monotonic() + 1.0
                while self.closed is None and time.monotonic() < deadline:
                    try:
                        if self.recv(timeout=max(0.0, deadline - time.monotonic())) is None:
                            break
                    except (ConnectionError, OSError, WebSocketError):
                        break
        except OSError:
            pass
        finally:
            self.sock.close()
            self.sock = None

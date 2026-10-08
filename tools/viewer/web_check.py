#!/usr/bin/env python3
"""Load a built web bundle in headless Chromium on the real GPU and check it.

Usage:
    uv run --no-project --with websocket-client python tools/viewer/web_check.py \
        DIST OUTDIR [--wait 25] [--early 1.5] [--renderers webgpu,webgl2] [--query follow=0]

Serves DIST (a `trunk build --release` output with both bundles) on a free
local port, opens index.html once per renderer (`?renderer=`), and after
--wait seconds of real time saves OUTDIR/web_<renderer>.png. Prints the
viewer's art timing lines (fetch finished, views built, in ms after page
load) and every required HTTP response of 400 or more, so a bundle that fetches its
art from the wrong place shows up as 404s, and page exceptions, panics
and art fetch errors count as failures too. Missing optional Bevy .meta files
use loader defaults and do not fail the check. Virtual-time screenshots
(`--screenshot --virtual-time-budget`) stop the clock while the art
downloads and catch the page before the world is built, so this drives the
page over the DevTools protocol instead. Exits 1 on any failure.
"""

from __future__ import annotations

import hashlib
import argparse
import base64
import functools
import http.server
import io
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from urllib.parse import unquote, urlsplit

import websocket

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

try:
    from .profile_native import memory
    from . import presentation_input
except ImportError:
    from profile_native import memory
    import presentation_input


def gpu_memory(pid: int) -> dict[str, int]:
    """Read Linux DRM accounting for this Chromium instance's GPU process."""
    pending, seen, totals = [pid], set(), {}
    while pending:
        child = pending.pop()
        if child in seen:
            continue
        seen.add(child)
        try:
            pending.extend(int(value) for value in
                           Path(f"/proc/{child}/task/{child}/children").read_text().split())
            if b"--type=gpu-process" in Path(f"/proc/{child}/cmdline").read_bytes():
                for name, value in memory(child).items():
                    totals[name] = totals.get(name, 0) + value
        except (OSError, ValueError):
            continue
    return totals


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def serve(root: str, presentation=None) -> tuple[http.server.ThreadingHTTPServer, int]:
    prefix = '/__thaw_presentation__/assets/'
    asset_root = Path(presentation['mount']) / 'assets' if presentation else None
    published = {str(path.relative_to(asset_root)) for name, path in presentation['artifacts'].items()
                 if name.startswith('presentation/staged/')} if presentation else set()
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def presentation_path(self):
            name = unquote(urlsplit(self.path).path)[len(prefix):]
            if name not in published:
                return None
            candidate = asset_root / name
            resolved = candidate.resolve()
            if not resolved.is_relative_to(asset_root.resolve()) or not candidate.is_file():
                return None
            return candidate

        def send_head(self):
            if presentation and unquote(urlsplit(self.path).path).startswith(prefix):
                candidate = self.presentation_path()
                try:
                    if candidate is None:
                        raise ValueError('Unpublished presentation asset')
                    content = presentation_input.bounded_read(
                        asset_root, candidate, presentation_input.MAX_ASSET_BYTES + 1)
                    if len(content) > presentation_input.MAX_ASSET_BYTES:
                        raise ValueError('Presentation asset exceeds the staging bound')
                except (OSError, ValueError):
                    self.send_error(404, 'Presentation asset is not staged')
                    return None
                self.send_response(200)
                self.send_header('Content-Type', self.guess_type(str(candidate)))
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                return io.BytesIO(content)
            return super().send_head()

        def translate_path(self, path):
            if presentation and unquote(urlsplit(path).path).startswith(prefix):
                candidate = self.presentation_path()
                if candidate is not None:
                    return str(candidate)
            return super().translate_path(path)

    port = free_port()
    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", port), functools.partial(Quiet, directory=root)
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, port


def check(url: str, out: str, wait: float, early: float | None,
          expected_asset: str | None = None, sample_frames: bool = False) -> list[tuple[int, str]]:
    profile = tempfile.mkdtemp()
    port = free_port()
    chrome = subprocess.Popen(
        [
            "chromium-browser",
            "--headless=new",
            "--no-sandbox",
            "--use-angle=vulkan",
            "--enable-features=Vulkan,WebGPU",
            "--enable-unsafe-webgpu",
            "--ignore-gpu-blocklist",
            "--enable-gpu",
            "--window-size=1280,720",
            f"--user-data-dir={profile}",
            f"--remote-debugging-port={port}",
            "--remote-allow-origins=*",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        tabs = None
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
                if any(t["type"] == "page" for t in tabs):
                    break
            except OSError:
                pass
            time.sleep(0.1)
        page = next((t for t in tabs or [] if t["type"] == "page"), None)
        if page is None:
            raise RuntimeError("Chromium did not open its page within ten seconds")
        ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=60)
        next_id = [0]
        failures: list[tuple[int, str]] = []
        fetched_expected = False
        start = time.time()

        def handle(event: dict) -> None:
            nonlocal fetched_expected
            method = event.get("method")
            if method == "Network.responseReceived":
                response = event["params"]["response"]
                if (expected_asset and response["status"] == 200
                        and unquote(urlsplit(response["url"]).path).endswith(
                            "/" + expected_asset.lstrip("/"))):
                    fetched_expected = True
                path = unquote(urlsplit(response["url"]).path)
                # Bevy uses loader defaults when read_meta returns NotFound.
                optional_missing = response["status"] == 404 and path.endswith(".meta")
                if (response["status"] >= 400 and not optional_missing
                        and not path.endswith("favicon.ico")):
                    failures.append((response["status"], response["url"]))
            elif method == "Runtime.exceptionThrown":
                details = event["params"]["exceptionDetails"]
                text = details.get("exception", {}).get("description") or details.get("text", "")
                print(f"  {time.time() - start:5.1f} s  EXCEPTION {text[:300]}")
                failures.append((0, f"page exception: {text.splitlines()[0][:120]}"))
            elif method == "Runtime.consoleAPICalled":
                text = " ".join(str(a.get("value", "")) for a in event["params"]["args"])
                for key in ("art:", "thaw:", "panicked", "not fetched", "cannot fetch", "ERROR"):
                    if key in text:
                        line = text[text.index(key) :].split(" color:")[0]
                        print(f"  {time.time() - start:5.1f} s  {line[:1200]}")
                        if key in ("panicked", "not fetched", "cannot fetch", "ERROR"):
                            failures.append((0, line[:120]))
                        break

        def call(method: str, **params):
            # Events that arrive while waiting for the reply still count.
            next_id[0] += 1
            ws.send(json.dumps({"id": next_id[0], "method": method, "params": params}))
            while True:
                reply = json.loads(ws.recv())
                if reply.get("id") == next_id[0]:
                    return reply
                handle(reply)

        def screenshot(path: str) -> None:
            ws.settimeout(60)
            shot = call("Page.captureScreenshot", format="png")
            with open(path, "wb") as f:
                f.write(base64.b64decode(shot["result"]["data"]))
            ws.settimeout(0.5)

        call("Runtime.enable")
        call("Network.enable")
        start = time.time()
        call("Page.navigate", url=url)
        ws.settimeout(0.5)
        peaks, last_sample = {}, 0.0
        while time.time() - start < wait:
            if time.time() - last_sample >= 0.5:
                for name, value in gpu_memory(chrome.pid).items():
                    peaks[name] = max(peaks.get(name, 0), value)
                last_sample = time.time()
            if early is not None and time.time() - start >= early:
                screenshot(out.removesuffix(".png") + "_early.png")
                early = None
            try:
                handle(json.loads(ws.recv()))
            except (websocket.WebSocketTimeoutException, TimeoutError):
                continue
        screenshot(out)
        for name, value in sorted(peaks.items()):
            print(f"  browser GPU-process peak {name}: {value / 2**20:.2f} MiB")
        if not peaks:
            print("  browser GPU-process DRM accounting unavailable")
        if expected_asset and not fetched_expected:
            failures.append((0, f"expected asset was not fetched: {expected_asset}"))
        elif expected_asset:
            print(f"  verified asset fetch: {expected_asset}")
        if sample_frames:
            ws.settimeout(60)
            result = call("Runtime.evaluate", awaitPromise=True, returnByValue=True, expression="""
                new Promise(resolve => {
                    const intervals = []; let previous;
                    function frame(time) {
                        if (previous !== undefined) intervals.push(time - previous);
                        previous = time;
                        if (intervals.length < 120) requestAnimationFrame(frame);
                        else resolve(intervals);
                    }
                    requestAnimationFrame(frame);
                })
            """)
            intervals = result["result"]["result"]["value"]
            ordered = sorted(intervals)
            print(f"  browser frame intervals: mean {sum(intervals)/len(intervals):.2f} ms, "
                  f"p99 {ordered[-2]:.2f} ms; 120 requestAnimationFrame samples")
        return failures
    finally:
        chrome.terminate()
        chrome.wait()
        shutil.rmtree(profile, ignore_errors=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("dist")
    parser.add_argument("outdir")
    parser.add_argument("--wait", type=float, default=25.0)
    parser.add_argument(
        "--early", type=float, help="also save web_<renderer>_early.png this many seconds in"
    )
    parser.add_argument("--renderers", default="webgpu,webgl2")
    parser.add_argument("--query", default="", help="extra query string, e.g. follow=0")
    parser.add_argument("--expect-asset", help="Require a successful HTTP fetch containing this asset path")
    parser.add_argument("--frame-sample", action="store_true", help="Report browser frame intervals after loading")
    args = parser.parse_args(argv)
    server, port = serve(args.dist)
    bad = 0
    try:
        for renderer in args.renderers.split(","):
            query = f"renderer={renderer}" + (f"&{args.query}" if args.query else "")
            out = f"{args.outdir}/web_{renderer}.png"
            print(f"== {renderer}")
            failures = check(f"http://127.0.0.1:{port}/index.html?{query}", out, args.wait, args.early,
                             args.expect_asset, args.frame_sample)
            for status, url in failures:
                print(f"  {'HTTP ' + str(status) if status else 'FAIL'} {url}")
            print(f"  {len(failures)} failures (requests, exceptions, panics); screenshot {out}")
            bad += len(failures)
    finally:
        server.shutdown()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

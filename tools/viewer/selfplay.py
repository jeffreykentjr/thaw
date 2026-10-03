#!/usr/bin/env python3
"""Exercise real native or browser input against a fresh local mission.

No commands are injected into the bridge, Desk, or sim. Decisions read only the
controller's recorded observations; keys and clicks use XTEST or Chrome CDP.
Failures retain screenshots and action/seat records under the output directory.
"""
from __future__ import annotations

import argparse
import base64
import ctypes as C
import ctypes.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
from urllib.parse import urlencode
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def stop(process):
    if process and process.poll() is None:
        process.send_signal(signal.SIGINT)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


class Capture:
    def __init__(self, path):
        self.path = path
        self.rows = []
        self.offset = 0

    def refresh(self):
        if self.path.exists():
            with self.path.open() as stream:
                stream.seek(self.offset)
                while line := stream.readline():
                    if not line.endswith('\n'):
                        break
                    self.rows.append(json.loads(line))
                    self.offset = stream.tell()
        return self.rows

    def latest(self, kind):
        return next((r for r in reversed(self.refresh()) if r['type'] == kind), None)

    def wait(self, predicate, label, timeout=15):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self.refresh()
            if value := predicate():
                return value
            time.sleep(.1)
        raise RuntimeError(f'No {label} within {timeout:g} seconds')

    def obs(self):
        return (self.latest('view') or {}).get('obs', {})

    def receipt(self, offset, tool):
        def found():
            for row in self.rows[offset:]:
                if row['type'] == 'result' and row['tool'] == tool:
                    content = json.loads(row['content'])
                    if content.get('status') in ('rejected', 'refused', 'error') or content.get('error'):
                        raise RuntimeError(f'{tool} was rejected: {content}')
                    return row
        return self.wait(found, f'{tool} UI receipt')


class Browser:
    def __init__(self, args, route, out):
        import websocket
        from tools.viewer.web_check import free_port, serve
        self.server, http = serve(str(args.web_dist.resolve()))
        self.profile = tempfile.mkdtemp(prefix='thaw-selfplay-browser-')
        port = free_port()
        self.process = subprocess.Popen([
            args.chromium, '--headless=new', '--no-sandbox', '--use-angle=vulkan',
            '--enable-features=Vulkan,WebGPU', '--enable-unsafe-webgpu', '--enable-gpu',
            '--ignore-gpu-blocklist', '--window-size=1280,720',
            f'--user-data-dir={self.profile}', f'--remote-debugging-port={port}',
            '--remote-allow-origins=*', 'about:blank'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 15
        page = None
        while time.monotonic() < deadline:
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=1))
                page = next((p for p in tabs if p['type'] == 'page'), None)
                if page:
                    break
            except OSError:
                pass
            time.sleep(.1)
        if not page:
            self.close()
            raise RuntimeError('Chromium never opened a page')
        self.ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)
        self.ident = 0
        self.call('Page.enable')
        self.call('Runtime.enable')
        endpoint, token = route.split('?token=')
        self.url = f'http://127.0.0.1:{http}/?' + urlencode({
            'renderer': args.renderer, 'seat': endpoint, 'token': token})
        self.call('Page.navigate', url=self.url)

    def call(self, method, **params):
        self.ident += 1
        self.ws.send(json.dumps({'id': self.ident, 'method': method, 'params': params}))
        while True:
            row = json.loads(self.ws.recv())
            if row.get('method') == 'Runtime.exceptionThrown':
                raise RuntimeError('Browser raised an exception; see failure screenshot')
            if row.get('id') == self.ident:
                if 'error' in row:
                    raise RuntimeError(f'DevTools {method} failed')
                return row.get('result', {})

    def key(self, key):
        special = {'Enter': ('Enter', 13), 'Tab': ('Tab', 9), 'Escape': ('Escape', 27)}
        code, vk = special.get(key, (f'Digit{key}' if key.isdigit() else f'Key{key.upper()}', ord(key.upper()[0])))
        for kind in ('keyDown', 'keyUp'):
            self.call('Input.dispatchKeyEvent', type=kind, key=key, code=code, windowsVirtualKeyCode=vk)
            time.sleep(.1)

    def click(self, x, y):
        self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        for kind in ('mousePressed', 'mouseReleased'):
            self.call('Input.dispatchMouseEvent', type=kind, x=x, y=y, button='left', clickCount=1)
            time.sleep(.15)

    def screenshot(self, path):
        path.write_bytes(base64.b64decode(self.call('Page.captureScreenshot', format='png')['data']))

    def reconnect(self):
        self.call('Page.reload')

    def close(self):
        if hasattr(self, 'ws'):
            self.ws.close()
        stop(self.process)
        self.server.shutdown()
        shutil.rmtree(self.profile, ignore_errors=True)


class Native:
    """Own an isolated compositor; never send input to the user's desktop."""
    def __init__(self, args, route, out):
        self.runtime = tempfile.mkdtemp(prefix='thaw-selfplay-', dir=os.environ['XDG_RUNTIME_DIR'])
        runtime = Path(self.runtime)
        compositor_env = os.environ.copy()
        compositor_env['XDG_RUNTIME_DIR'] = self.runtime
        before = set(runtime.glob('.mutter-Xwaylandauth.*'))
        self.log = (out / 'display.log').open('w')
        self.compositor = subprocess.Popen([
            'mutter', '--headless', '--virtual-monitor', '1280x800', '--wayland',
            '--wayland-display', f'thaw-selfplay-{uuid.uuid4().hex[:8]}'],
            env=compositor_env, stdout=self.log, stderr=self.log)
        self.process = None
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            text = (out / 'display.log').read_text()
            match = re.search(r'Using public X11 display (:\d+)', text)
            auth = set(runtime.glob('.mutter-Xwaylandauth.*')) - before
            if match and len(auth) == 1:
                break
            if self.compositor.poll() is not None:
                raise RuntimeError('Isolated compositor stopped; see display.log')
            time.sleep(.1)
        else:
            self.close()
            raise RuntimeError('Isolated X11 display did not start')
        env = os.environ.copy()
        env.pop('WAYLAND_DISPLAY', None)
        env['XDG_RUNTIME_DIR'] = self.runtime
        env['WINIT_UNIX_BACKEND'] = 'x11'
        env['DISPLAY'] = match[1]
        env['XAUTHORITY'] = str(next(iter(auth)))
        # XOpenDisplay uses this authority; display is always explicitly owned.
        self.old_auth = os.environ.get('XAUTHORITY')
        os.environ['XAUTHORITY'] = env['XAUTHORITY']
        self.x = C.CDLL(ctypes.util.find_library('X11'))
        self.xt = C.CDLL(ctypes.util.find_library('Xtst'))
        self.x.XOpenDisplay.argtypes = [C.c_char_p]
        self.x.XOpenDisplay.restype = C.c_void_p
        self.display = self.x.XOpenDisplay(match[1].encode())
        if not self.display:
            self.close()
            raise RuntimeError('Cannot open owned X11 display')
        for fn in ('XDefaultRootWindow', 'XFlush', 'XCloseDisplay'):
            getattr(self.x, fn).argtypes = [C.c_void_p]
        self.x.XDefaultRootWindow.restype = C.c_ulong
        self.x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
        self.x.XStringToKeysym.argtypes = [C.c_char_p]
        self.x.XStringToKeysym.restype = C.c_ulong
        self.xt.XTestFakeKeyEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
        self.xt.XTestFakeMotionEvent.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_int, C.c_ulong]
        self.xt.XTestFakeButtonEvent.argtypes = [C.c_void_p, C.c_uint, C.c_int, C.c_ulong]
        self.x.XQueryTree.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_ulong), C.POINTER(C.POINTER(C.c_ulong)), C.POINTER(C.c_uint)]
        self.x.XFetchName.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_char_p)]
        self.x.XFree.argtypes = [C.c_void_p]
        self.x.XSetInputFocus.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_ulong]
        self.viewer_log = (out / 'viewer.log').open('w')
        self.env, self.args, self.route = env, args, route
        try:
            self.launch()
        except Exception:
            self.close()
            raise

    def launch(self):
        self.process = subprocess.Popen([str(self.args.viewer_binary.resolve()), '--seat', self.route,
                                        '--screenshot-size', '1280x720'],
                                       cwd=ROOT, env=self.env, stdout=self.viewer_log, stderr=self.viewer_log)
        root = self.x.XDefaultRootWindow(self.display)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            pending = [root]
            candidates = []
            while pending:
                parent, root_out = C.c_ulong(), C.c_ulong()
                children, count = C.POINTER(C.c_ulong)(), C.c_uint()
                self.x.XQueryTree(self.display, pending.pop(), C.byref(root_out), C.byref(parent), C.byref(children), C.byref(count))
                windows = list(children[:count.value])
                if children:
                    self.x.XFree(children)
                pending.extend(windows)
                for window in windows:
                    name = C.c_char_p()
                    if self.x.XFetchName(self.display, window, C.byref(name)):
                        title = name.value.decode(errors='replace')
                        self.x.XFree(name)
                        if 'thaw' in title.lower():
                            candidates.append(window)
            if candidates:
                self.window = candidates[-1]
                return
            if self.process.poll() is not None:
                raise RuntimeError('Viewer stopped before opening its window')
            time.sleep(.1)
        raise RuntimeError('No Thaw window on isolated display')

    def key(self, key):
        symbol = {'Enter': 'Return', 'Escape': 'Escape'}.get(key, key)
        code = self.x.XKeysymToKeycode(self.display, self.x.XStringToKeysym(symbol.encode()))
        if not code:
            raise RuntimeError(f'No X11 key for {key}')
        for pressed in (1, 0):
            self.xt.XTestFakeKeyEvent(self.display, code, pressed, 0)
            self.x.XFlush(self.display)
            time.sleep(.1)

    def click(self, x, y):
        root = self.x.XDefaultRootWindow(self.display)
        rx, ry, child = C.c_int(), C.c_int(), C.c_ulong()
        self.x.XTranslateCoordinates.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong, C.c_int, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_ulong)]
        self.x.XTranslateCoordinates(self.display, self.window, root, int(x), int(y), C.byref(rx), C.byref(ry), C.byref(child))
        self.xt.XTestFakeMotionEvent(self.display, -1, rx.value, ry.value, 0)
        for pressed in (1, 0):
            self.xt.XTestFakeButtonEvent(self.display, 1, pressed, 0)
            self.x.XFlush(self.display)
            time.sleep(.15)

    def screenshot(self, path):
        from PIL import Image
        class XImage(C.Structure):
            _fields_ = [('width', C.c_int), ('height', C.c_int), ('xoffset', C.c_int),
                        ('format', C.c_int), ('data', C.c_void_p), ('byte_order', C.c_int),
                        ('bitmap_unit', C.c_int), ('bitmap_bit_order', C.c_int),
                        ('bitmap_pad', C.c_int), ('depth', C.c_int),
                        ('bytes_per_line', C.c_int), ('bits_per_pixel', C.c_int)]
        self.x.XGetImage.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_ulong, C.c_int]
        self.x.XGetImage.restype = C.POINTER(XImage)
        self.x.XDestroyImage.argtypes = [C.POINTER(XImage)]
        root, x, y = C.c_ulong(), C.c_int(), C.c_int()
        width, height, border, depth = C.c_uint(), C.c_uint(), C.c_uint(), C.c_uint()
        self.x.XGetGeometry.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_uint), C.POINTER(C.c_uint), C.POINTER(C.c_uint), C.POINTER(C.c_uint)]
        self.x.XGetGeometry(self.display, self.window, C.byref(root), C.byref(x), C.byref(y), C.byref(width), C.byref(height), C.byref(border), C.byref(depth))
        image = self.x.XGetImage(self.display, self.window, 0, 0, width.value, height.value, C.c_ulong(-1).value, 2)
        if not image:
            raise RuntimeError('Cannot capture native window')
        try:
            data = image.contents
            if data.bits_per_pixel != 32 or data.byte_order != 0:
                raise RuntimeError('Native screenshot requires 32-bit little-endian X11')
            pixels = C.string_at(data.data, data.bytes_per_line * data.height)
            Image.frombytes('RGB', (data.width, data.height), pixels, 'raw', 'BGRX', data.bytes_per_line).save(path)
        finally:
            self.x.XDestroyImage(image)

    def reconnect(self):
        stop(self.process)
        self.launch()

    def close(self):
        stop(self.process)
        if getattr(self, 'display', None):
            self.x.XCloseDisplay(self.display)
        stop(self.compositor)
        if hasattr(self, 'old_auth'):
            if self.old_auth is None:
                os.environ.pop('XAUTHORITY', None)
            else:
                os.environ['XAUTHORITY'] = self.old_auth
        self.log.close()
        shutil.rmtree(self.runtime, ignore_errors=True)
        if hasattr(self, 'viewer_log'):
            self.viewer_log.close()


def busy(obs):
    agent = obs.get('agent', {})
    return ((agent.get('location') or {}).get('kind') == 'on_route'
            or (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'))


def run(args):
    out = args.out.resolve() / f'{args.renderer}-{args.mission}-{uuid.uuid4().hex[:8]}'
    out.mkdir(parents=True)
    host_log = out / 'host.private.log'
    host_log.touch(mode=0o600)
    stream = host_log.open('w')
    host = subprocess.Popen([sys.executable, 'tools/seat/continuous.py', '--mission', args.mission,
                             '--pace', str(args.pace), '--viewer', 'none', '--bridge-binary',
                             str(args.bridge_binary.resolve()), '--out', str(out / 'session')],
                            cwd=ROOT, stdout=stream, stderr=stream)
    driver = None
    capture = Capture(out / 'session/seat.jsonl')
    checks = []
    def command(keys, tool):
        # The host capture precedes WebSocket delivery and a rendered frame.
        # Give the UI time to display the offer that this decision used.
        time.sleep(.5)
        offset = len(capture.refresh())
        for key in keys:
            driver.key(key)
        return capture.receipt(offset, tool)
    def idle():
        return capture.wait(lambda: capture.obs() and not busy(capture.obs()), 'completed action')
    def move(zone):
        command(['m', *str(zone), 'Enter'], 'move_to')
        capture.wait(lambda: capture.obs().get('agent', {}).get('zone') == zone and not busy(capture.obs()), f'arrival in zone {zone}')
    def cargo(item):
        return any(s.get('item') == item and s['quantity'] > 0 for s in capture.obs()['agent']['inventory'])
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            match = re.search(r'Local player route: (\S+)', host_log.read_text())
            if match:
                break
            if host.poll() is not None:
                raise RuntimeError('Local host stopped; verify missions and binary paths')
            time.sleep(.1)
        else:
            raise RuntimeError('Local host never published its route')
        driver = Native(args, match[1], out) if args.renderer == 'native' else Browser(args, match[1], out)
        capture.wait(lambda: capture.latest('turn'), 'connected UI turn', timeout=30)
        time.sleep(2)
        driver.click(900, 450)
        driver.screenshot(out / 'ready.png')
        if args.start_click:
            offset = len(capture.refresh())
            from PIL import Image
            with Image.open(out / 'ready.png') as image:
                width, height = image.size
            driver.click(width / 2 - 37, height - 74)
            capture.receipt(offset, 'start_game')
        else:
            command(['Enter'], 'start_game')
        capture.wait(lambda: capture.obs().get('tick', 0) > 1, 'mission clock to start')
        checks.append('ready start through real input')
        print(f'{args.renderer}: started mission', flush=True)
        # First-person destination input, then isometric destination input.
        driver.key('v')
        ore = next(z['zone_id'] for z in capture.obs()['world'] if any(r['type'] == 'GeothermalOre' for r in z['resources']))
        move(ore)
        driver.screenshot(out / 'arrived-ego.png')
        command(['g'], 'gather')
        capture.wait(lambda: cargo('GeothermalOre'), 'gathered cargo')
        idle()
        checks.append('first-person travel and gathering change the observation')
        driver.key('v')
        home = next(z['zone_id'] for z in capture.latest('hello')['episode']['zones'] if z['name'].startswith('Station'))
        move(home)
        command(['p'], 'process')
        capture.wait(lambda: cargo('HeatCell'), 'processed heat cell')
        idle()
        command(['d'], 'deposit')
        capture.wait(lambda: any(g['item'] == 'HeatCell' and g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']), 'delivered heat goal')
        idle()
        checks.append('isometric return, process and delivery change mission progress')
        print(f'{args.renderer}: manual travel, gather, process and deposit passed', flush=True)
        driver.screenshot(out / 'delivered-iso.png')
        if args.mission == 'first_supply':
            # At the station there are no gather/process/deposit offers. The
            # context menu lists the other three crew, then thermal/power/bio.
            command(['Tab'], 'select_scientist')
            capture.wait(lambda: capture.latest('hello')['seat'] == 1, 'Kepler selection')
            command(['b', '5'], 'standing_order')
            checks.append('crew selection and power supply order')
            before = capture.obs()['tick']
            reconnect_offset = len(capture.refresh())
            driver.reconnect()
            capture.wait(lambda: any(row['type'] == 'hello' and row['seat'] == 1 for row in capture.rows[reconnect_offset:]) and capture.obs()['tick'] > before + 15, 'reconnected advancing mission', timeout=30)
            time.sleep(2)
            driver.screenshot(out / 'reconnected.png')
            checks.append('reconnect preserves selected scientist and advancing work')
            command(['Tab'], 'select_scientist')
            capture.wait(lambda: capture.latest('hello')['seat'] == 2, 'Margulis selection')
            command(['b', '6'], 'standing_order')
        else:
            capture.wait(lambda: (capture.obs().get('available_actions', {}).get('can_repel') or {}).get('in_leviathan_zone'), 'arriving leviathan', timeout=30)
            command(['r'], 'repel')
            idle()
            capture.wait(lambda: not (capture.obs().get('available_actions', {}).get('can_repel') or {}).get('in_leviathan_zone'), 'leviathan repelled')
            checks.append('emergency repel through actual keyboard')
        capture.wait(lambda: all(g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']), 'all delivery goals', timeout=45)
        end = capture.wait(lambda: capture.latest('end'), 'mission debrief', timeout=2400 / args.pace + 10)
        if end['outcome'] != 'win':
            raise RuntimeError(f'Mission ended with {end["outcome"]}')
        driver.screenshot(out / 'debrief.png')
        checks.append('mission win and debrief')
        result = {'renderer': args.renderer, 'mission': args.mission, 'checks': checks,
                  'outcome': end['outcome'], 'input': 'XTEST' if args.renderer == 'native' else 'Chrome CDP'}
        (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        print(f'{args.renderer}: {args.mission}: {len(checks)} UI checks passed, mission won. {out}', flush=True)
    except Exception:
        if driver:
            try:
                driver.screenshot(out / 'failure.png')
            except Exception:
                pass
        print(f'Selfplay failed; inspect {out}', file=sys.stderr)
        raise
    finally:
        if driver:
            driver.close()
        stop(host)
        stream.close()
        # Contains the private bearer route, not a useful failure artifact.
        host_log.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renderer', choices=('native', 'webgpu', 'webgl2'), default='native')
    parser.add_argument('--mission', choices=('first_supply', 'field_emergency'), default='first_supply')
    parser.add_argument('--viewer-binary', type=Path, default=ROOT / 'thaw-viewer/target/release/thaw-viewer')
    parser.add_argument('--bridge-binary', type=Path, default=ROOT / 'target/debug/thaw-bridge')
    parser.add_argument('--web-dist', type=Path, default=ROOT / 'thaw-viewer/dist')
    parser.add_argument('--chromium', default=shutil.which('chromium-browser') or shutil.which('chromium') or 'chromium-browser')
    parser.add_argument('--out', type=Path, default=ROOT / 'target/ui-selfplay')
    parser.add_argument('--pace', type=float, default=30)
    parser.add_argument('--start-click', action='store_true', help='Test the visible start button instead of Enter')
    args = parser.parse_args()
    if args.pace <= 0:
        parser.error('--pace must be positive')
    os.chdir(ROOT)
    run(args)


if __name__ == '__main__':
    main()

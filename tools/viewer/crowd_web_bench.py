#!/usr/bin/env python3
"""Opt-in actual-scene pacing; run only with a quiet renderer reservation."""
from __future__ import annotations
import argparse
from collections import deque
import hashlib
import json
import math
import struct
from fractions import Fraction
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.viewer import cdp, producer, selfplay, web_check
from tools.viewer.cleanup import Teardown


def validate_result(log, viewport=(1280, 720), *, requested_seconds, requested_first_tick):
    """Bind nearest-rank totals to requested time and both actual clocks.

    Runtime prints six decimals. Fraction intervals account for exactly half
    a printed unit, rather than accepting arbitrary discrepancies. Tick sums
    additionally allow one f32 ULP per playback addition/multiplication.
    """
    if re.search(r'ERROR|panicked|EXCEPTION|benchmark asset failed|lost readiness', log):
        raise ValueError('Renderer or asset failure in measurement log')
    number = r'(\d+\.\d{6})'
    def one(pattern):
        matches = re.findall(pattern, log)
        if len(matches) != 1:
            raise ValueError('Viewer did not complete one unambiguous measurement')
        return matches[0]
    totals = one(r'frame-stats: (\d+) frames over ticks ' + number + r'\.\.' + number
                 + r' at (\d+) ticks/s: mean ' + number + r' ms, p99 ' + number
                 + r' ms, worst ' + number + r' ms')
    pacing = one(r'frame-stats: pacing p50 ' + number + r' ms, p95 ' + number
                 + r' ms, over 16\.67 ms (\d+)/(\d+)')
    clocks = one(r'frame-stats: sample elapsed ' + number + r' s, requested ' + number
                 + r' s; clock real ' + number + r' s, virtual ' + number
                 + r' s, max real delta ' + number + r' s, clamp ' + number
                 + r' s, phase start ' + number + r' s, phase end ' + number + r' s')
    frames, speed = int(totals[0]), int(totals[3])
    first, last, mean, p99, worst = map(Fraction, (totals[1], totals[2], *totals[4:]))
    p50, p95 = map(Fraction, pacing[:2])
    slow, denominator = map(int, pacing[2:])
    elapsed, requested, real, virtual, max_real, clamp, phase_start, phase_end = map(Fraction, clocks)
    if (frames <= 0 or last <= first or speed != 60 or denominator != frames
            or not 0 <= slow <= frames or not 0 <= p50 <= p95 <= p99 <= worst
            or not 0 < mean <= worst or min(elapsed, requested, real, virtual, max_real, clamp) <= 0):
        raise ValueError('Malformed or incomplete frame totals')
    if f'frame-stats: viewport {viewport[0]}x{viewport[1]}' not in log:
        raise ValueError('Viewer did not confirm actual requested viewport')
    if not math.isfinite(requested_seconds) or requested_seconds <= 0:
        raise ValueError('Invalid requested duration')
    if not math.isfinite(requested_first_tick) or requested_first_tick < 0:
        raise ValueError('Invalid requested first tick')
    try:
        native_requested = struct.unpack('f', struct.pack('f', requested_seconds))[0]
    except OverflowError as error:
        raise ValueError('Requested duration exceeds viewer f32 range') from error
    try:
        native_first_tick = struct.unpack('f', struct.pack('f', requested_first_tick))[0]
    except OverflowError as error:
        raise ValueError('Requested first tick exceeds viewer f32 range') from error
    if not math.isfinite(native_requested):
        raise ValueError('Requested duration exceeds viewer f32 range')
    if not math.isfinite(native_first_tick):
        raise ValueError('Requested first tick exceeds viewer f32 range')
    half = Fraction(1, 2_000_000)
    def interval(value):
        return max(Fraction(0), value-half), value+half
    def overlaps(left, right):
        return max(left[0], right[0]) <= min(left[1], right[1])
    if not overlaps(interval(requested), (Fraction.from_float(native_requested),)*2):
        raise ValueError('Reported requested duration differs from the actual request')
    if not overlaps(interval(first), (Fraction.from_float(native_first_tick),)*2):
        raise ValueError('Actual first tick differs from the requested start')
    mean_range, elapsed_range = interval(mean), interval(elapsed)
    if not overlaps((frames*mean_range[0]/1000, frames*mean_range[1]/1000), elapsed_range):
        raise ValueError('Frame count and mean differ from actual elapsed sample time')
    if elapsed_range[1] < interval(requested)[0] or elapsed_range[0] > interval(requested)[1]+interval(worst)[1]/1000:
        raise ValueError('Sample did not finish at the requested duration boundary')

    # Each sorted sample is constrained by all exact nearest-rank quantiles
    # and the slow count. Segment endpoints keep this constant-size work even
    # for a corrupt enormous frame count. Include the quantile's own rank.
    ranks = [(frames*percent+99)//100 for percent in (50, 95, 99)]
    quantiles = [(rank, *interval(value)) for rank, value in zip(ranks, (p50, p95, p99))]
    nonslow = frames-slow
    threshold = Fraction.from_float(1000.0/60.0)
    boundaries = sorted({1, frames, frames+1, nonslow+1,
                         *(rank for rank in ranks), *(rank+1 for rank in ranks)})
    lower_sum = upper_sum = Fraction(0)
    for begin, end in zip(boundaries, boundaries[1:]):
        if not 1 <= begin <= frames:
            continue
        low = max([Fraction(0), *[lo for rank, lo, _ in quantiles if begin >= rank],
                   interval(worst)[0] if begin == frames else Fraction(0),
                   threshold if begin > nonslow else Fraction(0)])
        high = min([interval(worst)[1], *[hi for rank, _, hi in quantiles if begin <= rank],
                    threshold if begin <= nonslow else interval(worst)[1]])
        if low > high:
            raise ValueError('Quantiles and slow-frame count cannot describe one sample')
        lower_sum += (end-begin)*low
        upper_sum += (end-begin)*high
    if not overlaps(mean_range, (lower_sum/frames, upper_sum/frames)):
        raise ValueError('Mean contradicts nearest-rank quantiles or slow-frame count')

    # Instant is sampled during Update, while Time<Real> was updated in First.
    # The logged endpoint offsets bind that phase difference explicitly.
    clock_elapsed = real+phase_end-phase_start
    if not overlaps(elapsed_range, (clock_elapsed-3*half, clock_elapsed+3*half)):
        raise ValueError('Actual elapsed time differs from the engine clock and phase offsets')
    real_range, virtual_range, max_real_range, clamp_range = map(interval, (real, virtual, max_real, clamp))
    if real_range[0] > frames*max_real_range[1] or max_real_range[0] > real_range[1]:
        raise ValueError('Real clock totals contradict frame count or maximum delta')
    virtual_min = real_range[0]*min(Fraction(1), clamp_range[0]/max_real_range[1])
    # At least one measured frame has the reported maximum real delta. Its
    # excess above the clamp must be lost even when all other frames fit.
    mandatory_loss = max(Fraction(0), max_real_range[0]-clamp_range[1])
    virtual_max = min(real_range[1]-mandatory_loss, frames*clamp_range[1])
    if not overlaps(virtual_range, (virtual_min, virtual_max)):
        raise ValueError('Virtual playback clock contradicts the actual clamp and real clock')
    expected_ticks = virtual*speed
    tick_error = Fraction.from_float(frames*2**-23*max(float(last), float(first), speed*float(clamp)))+2*half+speed*half
    if abs(last-first-expected_ticks) > tick_error:
        raise ValueError('Tick span differs from the actual clamped playback clock')
    return {'frames': frames, 'first_tick': float(first), 'last_tick': float(last),
            'ticks_per_second': speed, 'mean_ms': float(mean), 'p99_ms': float(p99),
            'worst_ms': float(worst), 'p50_ms': float(p50), 'p95_ms': float(p95),
            'over_16_67_ms': slow, 'total_frames': denominator,
            'elapsed_seconds': float(elapsed), 'requested_seconds': float(requested),
            'engine_real_seconds': float(real), 'engine_virtual_seconds': float(virtual),
            'max_real_delta_seconds': float(max_real), 'clamp_seconds': float(clamp),
            'phase_start_seconds': float(phase_start), 'phase_end_seconds': float(phase_end)}


def bind_inputs(build_record, artifacts):
    """Reject old binaries or fixtures before and after a run, using build evidence."""
    record = json.loads(build_record.read_text())
    head = producer.source_revision(ROOT)
    if not isinstance(record, dict) or not isinstance(record.get('artifacts'), dict):
        raise ValueError('Malformed build record')
    log = record.get('build_log')
    if not isinstance(log, str) or not log:
        raise ValueError('Build record requires a retained nonempty build log')
    path = Path(log)
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('Build record requires a retained nonempty build log')
    if producer.digest(path) != record.get('build_log_sha256'):
        raise ValueError('Retained build log differs')
    if record.get('source_commit') != head:
        raise ValueError('Build record source differs from the frozen checkout')
    for name, path in artifacts.items():
        if record['artifacts'].get(name) != producer.digest(path):
            raise ValueError(f'Build record artifact differs: {name}')
    return {'source_commit': head, 'build_record_sha256': producer.digest(build_record),
            'artifacts': {name: {'path': str(path), 'sha256': producer.digest(path)} for name, path in artifacts.items()}}


class BenchmarkBrowser(selfplay.Browser):
    def open(self, args, route, out):
        import websocket
        self.out, self.viewport = out, [1280, 720]
        self.ui_log = (out / 'viewer-ui.jsonl').open('w')
        self.console_log = (out / 'viewer-console.jsonl').open('w')
        self.render_errors, self.lines = [], deque(maxlen=4096)
        self.state_lock = threading.Lock()
        self.ui_state, self.evidence_state = {'buttons': []}, None
        self.public_logs = cdp.PublicLogs({'ui': self.ui_log, 'console': self.console_log})
        self.profile = tempfile.mkdtemp(prefix='thaw-crowd-benchmark-')
        port = web_check.free_port()
        self.process = subprocess.Popen([args.chromium, '--headless=new', '--no-sandbox',
            '--use-angle=vulkan', '--enable-features=Vulkan,WebGPU', '--enable-unsafe-webgpu',
            '--enable-gpu', '--ignore-gpu-blocklist', f'--user-data-dir={self.profile}',
            f'--remote-debugging-port={port}', '--remote-allow-origins=*', 'about:blank'],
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
            raise RuntimeError('Chromium never opened a page')
        self.ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)
        self.cdp = cdp.Connection(self.ws, self.event)
        self.call('Page.enable')
        self.call('Runtime.enable')
        self.call('Network.enable')
        cdp.prepare_viewport(self.cdp, self.viewport, out)
        self.call('Page.navigate', url=route)

    def event(self, row):
        super().event(row)
        if row.get('method') == 'Network.responseReceived':
            response = row['params']['response']
            if response['status'] >= 400 and not response['url'].endswith(('.meta', 'favicon.ico')):
                raise RuntimeError('Asset fetch failed: ' + response['url'])
        if row.get('method') == 'Network.loadingFailed' and not row['params'].get('canceled'):
            raise RuntimeError('Asset network load failed')
        if row.get('method') == 'Runtime.consoleAPICalled':
            text = ' '.join(str(a.get('value', a.get('description', ''))) for a in row['params']['args'])
            with self.state_lock:
                self.lines.append(text)

    def measure(self, wait):
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            self.ui()
            with self.state_lock:
                log = '\n'.join(self.lines)
            if 'frame-stats: load ' in log:
                actual = self.call('Runtime.evaluate', expression='[innerWidth, innerHeight, ...Array.from(document.querySelectorAll("canvas")).flatMap(c => [c.width,c.height])]', returnByValue=True)['result']['value']
                if actual != [1280, 720, 1280, 720]:
                    raise RuntimeError(f'Actual page/canvas dimensions differ: {actual}')
                return log
            time.sleep(.1)
        raise TimeoutError('Viewer never completed its ready measurement')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist', type=Path)
    parser.add_argument('recording', type=Path)
    parser.add_argument('outdir', type=Path)
    parser.add_argument('--build-record', type=Path, required=True)
    parser.add_argument('--native-binary', type=Path)
    parser.add_argument('--chromium', default='chromium-browser')
    parser.add_argument('--seconds', type=float, default=12)
    parser.add_argument('--wait', type=float, default=120)
    parser.add_argument('--at-tick', type=float, default=1200)
    parser.add_argument('--renderers', default='webgpu,webgl2')
    parser.add_argument('--cameras', default='full,follow,ego')
    args = parser.parse_args(argv)
    renderers = ['native'] if args.native_binary else args.renderers.split(',')
    cameras = args.cameras.split(',')
    if (not all(math.isfinite(v) and v > 0 for v in (args.seconds, args.wait))
            or not math.isfinite(args.at_tick) or args.at_tick < 0
            or any(r not in ('native', 'webgpu', 'webgl2') for r in renderers)
            or any(c not in ('full', 'follow', 'ego') for c in cameras)):
        parser.error('Invalid measurement settings')
    args.outdir.mkdir(parents=True, exist_ok=False)
    artifacts = {'fixture': args.recording.resolve()}
    if args.native_binary:
        artifacts['binary/viewer'] = args.native_binary.resolve()
    else:
        artifacts.update(producer.bundle_paths(args.dist.resolve()))
    binding = bind_inputs(args.build_record, artifacts)
    (args.outdir / 'inputs.json').write_text(json.dumps(binding, indent=2) + '\n')
    server, driver, results = None, None, []
    served = None
    try:
        if not args.native_binary:
            # Never mutate a sealed bundle. A disposable private copy owns the harness.
            private = args.outdir / 'dist'
            shutil.copytree(args.dist, private)
            shutil.copyfile(args.recording, private / 'benchmark.thawrec')
            html = (private / 'index.html').read_text()
            marker = 'await viewer.default({ module_or_path:'
            if html.count(marker) != 1:
                raise ValueError('Expected one viewer module start')
            html = html.replace(marker, "const recording = await fetch('benchmark.thawrec'); if (!recording.ok) throw new Error('benchmark recording fetch failed'); window.thawBenchmarkRecording = new Uint8Array(await recording.arrayBuffer()); " + marker)
            (private / 'crowd_benchmark.html').write_text(html)
            served = {name: producer.digest(path) for name, path in producer.bundle_paths(private).items()}
            (args.outdir / 'served-inputs.json').write_text(json.dumps(served, indent=2) + '\n')
            server, port = web_check.serve(str(private))
        for renderer in renderers:
            for camera in cameras:
                case = args.outdir / f'{renderer}_{camera}'
                case.mkdir()
                result = {'renderer': renderer, 'camera': camera, 'status': 'failed'}
                try:
                    if renderer == 'native':
                        command = [str(args.native_binary.resolve()), '--frames', str(args.recording.resolve()), '--at-tick', str(args.at_tick), '--camera', camera, '--frame-stats', str(args.seconds), '--frame-stats-speed', '60', '--frame-stats-window', '--screenshot-size', '1280x720']
                        if camera != 'full':
                            command += ['--follow', '0']
                        if camera == 'follow':
                            command += ['--zoom', '1.7']
                        result['command'] = command
                        with (case / 'viewer.log').open('w') as output:
                            completed = subprocess.run(command, cwd=ROOT / 'thaw-viewer', stdout=output, stderr=subprocess.STDOUT, timeout=args.wait)
                        log = (case / 'viewer.log').read_text()
                        if completed.returncode:
                            raise RuntimeError(f'Viewer exited {completed.returncode}')
                    else:
                        query = urlencode(dict(renderer=renderer, benchmark=1, benchmark_seconds=args.seconds, benchmark_speed=60, at_tick=args.at_tick, camera=camera, **({'follow': 0} if camera != 'full' else {}), **({'zoom': 1.7} if camera == 'follow' else {})))
                        result['query'] = query
                        driver = BenchmarkBrowser(args, f'http://127.0.0.1:{port}/crowd_benchmark.html?{query}', case)
                        log = driver.measure(args.wait)
                        (case / 'viewer.log').write_text(log + '\n')
                        if f'thaw: {"WebGPU" if renderer == "webgpu" else "WebGL2"} build' not in log:
                            raise RuntimeError('Requested renderer did not start')
                    result.update(validate_result(log, requested_seconds=args.seconds,
                                                  requested_first_tick=args.at_tick))
                    if served is not None and {name: producer.digest(path) for name, path in producer.bundle_paths(private).items()} != served:
                        raise RuntimeError('Actual served bundle changed during measurement')
                    if bind_inputs(args.build_record, artifacts) != binding:
                        raise RuntimeError('Source or input changed during measurement')
                    result['status'] = 'completed'
                except Exception as error:
                    result['error'] = str(error)
                finally:
                    if driver:
                        try:
                            driver.close()
                        except Exception as error:
                            result.update(status='failed', cleanup_error=str(error))
                        driver = None
                    results.append(result)
                    (args.outdir / 'summary.json').write_text(json.dumps(results, indent=2) + '\n')
                print(f'{renderer} {camera}: {result["status"]}')
    finally:
        teardown = Teardown(first=sys.exception())
        if driver:
            teardown.attempt('Close browser', driver.close)
        if server:
            teardown.attempt('Stop HTTP server', server.shutdown, timeout=2)
            teardown.attempt('Close HTTP socket', server.server_close, timeout=2)
        teardown.raise_first()
    return int(any(r['status'] != 'completed' for r in results))


if __name__ == '__main__':
    raise SystemExit(main())

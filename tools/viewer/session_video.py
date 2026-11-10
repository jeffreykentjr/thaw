"""Stream actual-input sessions to bounded video, including browser output audio.

Browser frames retain elapsed capture time by holding the last delivered frame
through compositor stalls. Encoding uses a pipe, never an in-memory frame list.
Audio taps mirror destination connections and stream MediaRecorder chunks to
separate files across page reloads; the original output path stays connected.
"""
from __future__ import annotations

import hashlib
import base64
import json
import math
from fractions import Fraction
from pathlib import Path
import subprocess
import threading
import time
import uuid
import os
import wave
import shlex
import re

from tools.viewer.cleanup import Teardown, finish_process

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

# MediaRecorder can leave timestamp holes without storing silent samples.
# Fill/trim against that clock before adding the segment's recorder offset.
# async=1 and max_soft_comp=0 prohibit time stretching and pitch changes.
# Ignore up to 10 ms of packet-clock jitter instead of splicing ordinary audio.
BROWSER_AUDIO_CLOCK = 'aresample=async=1:min_comp=0.01:min_hard_comp=0:max_soft_comp=0'


AUDIO_RECORDING = r"""
(() => {
    const connect = AudioNode.prototype.connect;
    const disconnect = AudioNode.prototype.disconnect;
    const groups = new WeakMap(), sources = new WeakMap();
    const epoch = crypto.randomUUID();
    const pending = new Set();
    const clocks = new WeakMap(), failures = new WeakMap(), stopping = new WeakMap();
    window.thawSessionRecorders = [];
    const releaseClock = recorder => {
        const owned = clocks.get(recorder);
        if (!owned) return;
        clocks.delete(recorder);
        owned.source.context.removeEventListener('statechange', owned.closed);
        for (const release of [() => owned.source.stop(), () => disconnect.call(owned.source)]) {
            try { release(); }
            catch (error) { if (!failures.has(recorder)) failures.set(recorder, error); }
        }
    };
    const stopRecorder = recorder => {
        if (!stopping.has(recorder)) {
            const work = (async () => {
                try {
                    await new Promise((resolve, reject) => {
                        if (recorder.state === 'inactive') return resolve();
                        recorder.addEventListener('stop', resolve, {once: true});
                        try { recorder.stop(); } catch (error) { reject(error); }
                    });
                } catch (error) {
                    if (!failures.has(recorder)) failures.set(recorder, error);
                } finally { releaseClock(recorder); }
                if (failures.has(recorder)) throw failures.get(recorder);
            })();
            stopping.set(recorder, work);
        }
        return stopping.get(recorder);
    };
    AudioNode.prototype.connect = function (...args) {
        const result = connect.apply(this, args);
        if (args[0] === this.context.destination) {
            let group = groups.get(this.context);
            if (!group) {
                const destination = this.context.createMediaStreamDestination();
                const recorder = new MediaRecorder(destination.stream, {mimeType: 'audio/webm;codecs=opus'});
                const id = epoch + '-' + window.thawSessionRecorders.length;
                const start = Date.now() / 1000;
                recorder.ondataavailable = event => {
                    if (!event.data.size) return;
                    const work = event.data.arrayBuffer().then(buffer => {
                        const bytes = new Uint8Array(buffer);
                        let binary = '';
                        for (let i = 0; i < bytes.length; i += 8192)
                            binary += String.fromCharCode(...bytes.subarray(i, i + 8192));
                        window.thawSessionAudio(JSON.stringify({id, start, data: btoa(binary)}));
                    });
                    pending.add(work);
                    work.finally(() => pending.delete(work));
                };
                // Keep the recording clock alive when mirrored sources fall silent.
                // This zero-valued node never connects to the audible destination.
                const source = this.context.createConstantSource();
                source.offset.value = 0;
                connect.call(source, destination);
                const closed = () => {
                    if (this.context.state === 'closed') {
                        stopRecorder(recorder).catch(error => console.error('Audio recording cleanup failed', error));
                    }
                };
                clocks.set(recorder, {source, closed});
                this.context.addEventListener('statechange', closed);
                recorder.addEventListener('stop', () => releaseClock(recorder), {once: true});
                recorder.addEventListener('error', event => {
                    if (!failures.has(recorder)) failures.set(recorder, event.error);
                });
                try { source.start(); recorder.start(500); }
                catch (error) { releaseClock(recorder); throw error; }
                window.thawSessionRecorders.push(recorder);
                group = {destination};
                groups.set(this.context, group);
            }
            const output = args[1] ?? 0;
            connect.call(this, group.destination, output);
            let outputs = sources.get(this);
            if (!outputs) sources.set(this, outputs = new Set());
            outputs.add(output);
        }
        return result;
    };
    AudioNode.prototype.disconnect = function (...args) {
        const result = disconnect.apply(this, args);
        const outputs = sources.get(this);
        if (outputs && args[0] === this.context.destination) {
            const destination = groups.get(this.context).destination;
            if (args.length === 1) {
                disconnect.call(this, destination);
                outputs.clear();
            } else if (outputs.has(args[1])) {
                disconnect.call(this, destination, ...args.slice(1));
                outputs.delete(args[1]);
            }
        } else if (outputs && args.length === 0) outputs.clear();
        else if (outputs && typeof args[0] === 'number') outputs.delete(args[0]);
        return result;
    };
    window.thawSessionStopAudio = async () => {
        const stopped = await Promise.allSettled(window.thawSessionRecorders.map(stopRecorder));
        const flushed = await Promise.allSettled([...pending]);
        const failed = [...stopped, ...flushed].find(result => result.status === 'rejected');
        if (failed) throw failed.reason;
    };
    window.addEventListener('pagehide', () => {
        window.thawSessionStopAudio().catch(error => console.error('Audio recording cleanup failed', error));
    });
})();
"""


class RecordingSendLock:
    """Keep websocket-client's real send lock cancellable during teardown."""
    def __init__(self, lock, stopped):
        self.lock, self.stopped = lock, stopped

    def acquire(self, *args, **kwargs):
        return self.lock.acquire(*args, **kwargs)

    def release(self):
        return self.lock.release()

    def locked(self):
        return self.lock.locked()

    def __enter__(self):
        while not self.stopped.is_set():
            if self.lock.acquire(timeout=.05):
                if self.stopped.is_set():
                    self.lock.release()
                    break
                return self
        raise RuntimeError('Browser recording transport is stopping')

    def __exit__(self, *args):
        self.lock.release()


def hold_count(elapsed, fps, written):
    """Number of constant-rate frames needed to cover elapsed wall time."""
    return max(0, int(elapsed * fps) + 1 - written)


def native_interval_frames(start, end, fps, previous_end):
    """Put real window intervals and gaps on the same session frame grid."""
    if (type(fps) is not int or fps <= 0 or
            type(previous_end) is not int or previous_end < 0 or
            any(type(value) not in (int, float) for value in [start, end]) or
            not all(math.isfinite(value) for value in [start, end]) or
            start < 0 or end <= start):
        raise RuntimeError('Invalid native recording interval')
    first, last = round(start * fps), round(end * fps)
    if first < previous_end or last <= first:
        raise RuntimeError('Overlapping or empty native recording interval')
    return first, last


def native_acquisition_timing(log, name, fps):
    """Certify bounded live frame holds from pre-conversion integer timestamps."""
    source = re.escape('showinfo@source_' + name)
    converted = re.escape('fps@cfr_' + name)
    prefix = rf'\[{source} @ [^\]]+\]'
    config = re.findall(prefix + r' config in time_base: (\d+)/(\d+)', log)
    rows = []
    for body in re.findall(prefix + r'([^\r\n]*)', log):
        if re.search(r'\bn\s*:', body):
            row = re.fullmatch(r'\s*n:\s*(\d+)\s+pts:\s*(-?\d+)\s+.*', body)
            if row is None:
                raise RuntimeError('Malformed native acquisition frame row')
            rows.append(row.groups())
    counts = re.findall(rf'\[{converted} @ [^\]]+\] (\d+) frames in, '
                        r'(\d+) frames out; (\d+) frames dropped, (\d+) frames duplicated\.', log)
    # FFmpeg also destroys an unused graph during output initialization. Its
    # all-zero summary has consumed no input and does not describe acquisition.
    counts = [tuple(map(int, row)) for row in counts if row != ('0', '0', '0', '0')]
    if len(config) != 1 or not rows or len(counts) != 1:
        raise RuntimeError('Missing native acquisition timing')
    numerator, denominator = map(int, config[0])
    if numerator <= 0 or denominator <= 0:
        raise RuntimeError('Invalid native acquisition time base')
    tick = Fraction(numerator, denominator)
    timestamps = []
    for number, (index, pts) in enumerate(rows):
        timestamp = int(pts) * tick
        if int(index) != number or timestamp < 0 or (timestamps and timestamp <= timestamps[-1]):
            raise RuntimeError('Invalid native acquisition timestamps')
        timestamps.append(timestamp)
    gaps = [timestamps[0], *(b - a for a, b in zip(timestamps, timestamps[1:]))]
    incoming, outgoing, dropped, duplicated = counts[0]
    if (incoming != len(timestamps) or outgoing <= 0 or
            outgoing != incoming + duplicated - dropped or
            max(gaps) > Fraction(1, 4) or duplicated + dropped > fps):
        raise RuntimeError('Excessive or invalid native acquisition frame holds/drops')
    return {'input_frames': incoming, 'output_frames': outgoing,
            'duplicated_frames': duplicated, 'dropped_frames': dropped,
            'input_time_base': str(tick), 'max_input_gap_seconds': float(max(gaps)),
            'max_input_gap_limit_seconds': .25, 'hold_drop_frame_limit': fps,
            'limits': 'Live PTS-based CFR conversion only. Each input gap is at most 250ms; '
                      'combined duplicated/dropped frames at most one second per window. '
                      'This does not certify movement or scene freshness.'}


def validate_native_acquisition(timing, fps, frames):
    """Bind bounded acquisition counts to the actual selected CFR video."""
    if type(timing) is not dict:
        raise RuntimeError('Invalid native acquisition certificate')
    counts = [timing.get(key) for key in
              ['input_frames', 'output_frames', 'duplicated_frames', 'dropped_frames']]
    if any(type(value) is not int for value in counts):
        raise RuntimeError('Incomplete native acquisition certificate')
    incoming, outgoing, duplicated, dropped = counts
    gap = timing.get('max_input_gap_seconds')
    time_base = timing.get('input_time_base')
    try:
        tick = Fraction(time_base) if type(time_base) is str else None
    except (ValueError, ZeroDivisionError):
        tick = None
    if (incoming <= 0 or outgoing <= 0 or min(duplicated, dropped) < 0 or
            outgoing != incoming + duplicated - dropped or outgoing != frames or
            duplicated + dropped > fps or tick is None or tick <= 0 or
            type(gap) not in (int, float) or not math.isfinite(gap) or not 0 <= gap <= .25 or
            type(timing.get('max_input_gap_limit_seconds')) not in (int, float) or
            timing['max_input_gap_limit_seconds'] != .25 or
            type(timing.get('hold_drop_frame_limit')) is not int or
            timing['hold_drop_frame_limit'] != fps):
        raise RuntimeError('Invalid or unbound native acquisition certificate')


class SessionVideo:
    def __init__(self, out: Path, fps: int, seconds: int):
        self.out, self.fps, self.seconds = out, fps, seconds
        self.started = time.time()
        self.video = out / 'session-video.mp4'
        self.log = (out / 'session-video.log').open('w')
        self.errors = []
        self.audio = {}
        self.process = None
        self.finished = False
        self.finalized = False
        self.witnesses = []

    def encoder(self, inputs, env=None):
        native = env is not None
        self.process = subprocess.Popen([
            'ffmpeg', '-nostdin', '-y', '-loglevel', 'verbose' if native else 'warning', *inputs,
            *(['-r', str(self.fps), '-fps_mode', 'cfr'] if native else []),
            '-an', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '23',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(self.video)],
            stdin=subprocess.PIPE if env is None else subprocess.DEVNULL,
            stdout=self.log, stderr=self.log, env=env)

    @classmethod
    def native(cls, out, args, env):
        recorder = cls(out, args.video_fps, args.video_seconds)
        try:
            recorder.env, recorder.segments = env, []
            recorder.process = None
            recorder.audio_process = None
            recorder.audio_module = None
            if args.enable_sound:
                sink = f'thaw_session_{uuid.uuid4().hex}'
                recorder.sink = sink
                recorder.audio_module = subprocess.check_output([
                    'pactl', 'load-module', 'module-null-sink', f'sink_name={sink}'], text=True, timeout=10).strip()
                original_runtime = os.environ['XDG_RUNTIME_DIR']
                config = out / 'session-alsa.conf'
                config.write_text('<' + '/usr/share/alsa/alsa.conf' + '>\n'
                    + f'pcm.!default {{ type pipewire server "pipewire-0" playback_node "{sink}" }}\n')
                env.update(THAW_AUDIO='1', PULSE_SINK=sink,
                           PIPEWIRE_RUNTIME_DIR=original_runtime, ALSA_CONFIG_PATH=str(config),
                           PIPEWIRE_PROPS=f'{{ target.object = "{sink}" }}')
                path = out / 'session-audio-native.wav'
                recorder.audio_process = subprocess.Popen([
                    'ffmpeg', '-nostdin', '-y', '-loglevel', 'warning', '-f', 'pulse',
                    '-server', f'unix:{original_runtime}/pulse/native', '-i', f'{sink}.monitor',
                    '-t', str(args.video_seconds), '-c:a', 'pcm_s16le', str(path)],
                    stdout=recorder.log, stderr=recorder.log)
                recorder.audio['native'] = {'path': str(path), 'start': 0}
        except Exception as error:
            recorder.abort_setup(error)
        return recorder

    def verify_native_audio(self, pid):
        if not self.audio_process:
            return
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            def rows(kind):
                return json.loads(subprocess.check_output(['pactl', '--format=json', 'list', kind],
                    env={**os.environ, 'LC_ALL': 'C.UTF-8'}, timeout=5))
            clients = {str(row['index']) for row in rows('clients') if
                       row.get('properties', {}).get('application.process.id') == str(pid)}
            sinks = {row['index'] for row in rows('sinks') if row['name'] == self.sink}
            inputs = [row for row in rows('sink-inputs') if str(row.get('client')) in clients]
            if inputs:
                if any(row['sink'] not in sinks for row in inputs):
                    raise RuntimeError('Native audio is not routed to its owned recording sink')
                with (self.out / 'session-audio-routes.jsonl').open('a') as stream:
                    stream.write(json.dumps({'pid': pid, 'sink': self.sink,
                                             'inputs': inputs, 'elapsed': time.time() - self.started}) + '\n')
                return
            time.sleep(.1)
        raise RuntimeError('Native viewer did not open its owned audio output')

    def native_window(self, window):
        self.native_pause()
        path = self.out / f'session-native-{len(self.segments)}.mp4'
        name = str(len(self.segments))
        self.segments.append({'path': str(path), 'start': time.time() - self.started,
                              'source_clock': name})
        self.video = path
        self.encoder(['-f', 'x11grab', '-framerate', str(self.fps),
                      '-window_id', str(window), '-i', self.env['DISPLAY'],
                      '-t', str(self.seconds), '-vf',
                      f'showinfo@source_{name}=checksum=0,'
                      f'fps@cfr_{name}=fps={self.fps}:start_time=0:round=near,'
                      'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2'], self.env)

    def native_pause(self):
        if self.process is not None:
            code = finish_process(self.process, interrupt=True)
            self.process = None
            if code not in (0, 255):
                self.errors.append(f'Native window encoder failed with exit {code}')
            self.segments[-1]['end'] = time.time() - self.started
            self.log.flush()
            self.segments[-1]['source_timing'] = native_acquisition_timing(
                (self.out / 'session-video.log').read_text(),
                self.segments[-1]['source_clock'], self.fps)

    def close_native_audio(self):
        teardown = Teardown(self.errors)
        if getattr(self, 'audio_process', None):
            def close_audio():
                code = finish_process(self.audio_process, interrupt=True)
                self.audio_process = None
                if code not in (0, 255):
                    self.errors.append(f'Native audio encoder failed with exit {code}')
            teardown.attempt('Stop native audio', close_audio)
        if getattr(self, 'audio_module', None) or getattr(self, 'sink', None):
            def unload_modules():
                modules = [self.audio_module] if getattr(self, 'audio_module', None) else []
                if not modules:
                    # A timed-out acquisition may create the server module
                    # without returning its ID. Find only this unique owned sink.
                    rows = json.loads(subprocess.check_output([
                        'pactl', '--format=json', 'list', 'modules'], text=True, timeout=5))
                    def owned(row):
                        argument = row.get('argument')
                        if row.get('name') != 'module-null-sink' or not isinstance(argument, str):
                            return False
                        try:
                            return f'sink_name={self.sink}' in shlex.split(argument)
                        except ValueError:
                            return False
                    modules = [str(row['index']) for row in rows if owned(row)]
                owned = Teardown(self.errors)
                for module in modules:
                    owned.attempt('Unload owned sink module', lambda module=module: subprocess.run(
                        ['pactl', 'unload-module', module], check=True, timeout=10))
                owned.raise_first()
                self.audio_module, self.sink = None, None
            teardown.attempt('Unload private audio module', unload_modules)
        teardown.raise_first()

    def native_finish(self, duration):
        teardown = Teardown(self.errors)
        teardown.attempt('Stop native window encoder', self.native_pause)
        teardown.attempt('Stop private audio recording', self.close_native_audio)
        teardown.raise_first()
        if 'native' in self.audio:
            import numpy as np
            with wave.open(self.audio['native']['path']) as stream:
                samples = np.frombuffer(stream.readframes(stream.getnframes()), dtype='<i2')
                if not samples.size or not np.any(samples):
                    self.errors.append('Native sound recording contains no output samples')
        # Rootless XWayland's root is blank while the client is visible.
        # Read clients directly and explicitly retain the no-window intervals.
        entries, cursor, previous_end = [], 0, 0.
        self.native_composition = []
        for index, segment in enumerate(self.segments):
            if segment['start'] < previous_end:
                raise RuntimeError('Overlapping native recording windows')
            first, last = native_interval_frames(
                segment['start'], segment['end'], self.fps, cursor)
            source = Path(segment['path'])
            probe = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_streams', '-of', 'json', str(source)], timeout=30))
            if len(probe['streams']) != 1:
                raise RuntimeError('Missing native recorded video stream')
            video = probe['streams'][0]
            frames = int(video['nb_frames'])
            if 'source_clock' in segment:
                validate_native_acquisition(segment.get('source_timing'), self.fps, frames)
            needed = last - first - frames
            if (frames <= 0 or needed < 0 or needed > self.fps or
                    video['r_frame_rate'] != f'{self.fps}/1' or
                    float(video['start_time']) != 0):
                raise RuntimeError('Invalid or overlong native recorded segment')
            # Resetting timestamps is safe only for a genuine constant-rate
            # source. Nominal FPS alone can hide holes in its recorded clock.
            tick = Fraction(video['time_base'])
            if (tick <= 0 or tick > Fraction(1, self.fps) or
                    Fraction(video['avg_frame_rate']) != self.fps or
                    abs(int(video['duration_ts']) * tick - Fraction(frames, self.fps)) > tick / 2):
                raise RuntimeError('Invalid native recorded source clock')
            timings = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_entries', 'frame=best_effort_timestamp,duration,pkt_duration',
                '-of', 'json', str(source)], timeout=30))['frames']
            if len(timings) != frames:
                raise RuntimeError('Incomplete native recorded source clock')
            for frame_index, timing in enumerate(timings):
                timestamp = timing.get('best_effort_timestamp')
                frame_duration = timing.get('duration', timing.get('pkt_duration'))
                if (type(timestamp) is not int or type(frame_duration) is not int or
                        abs(timestamp * tick - Fraction(frame_index, self.fps)) > tick / 2 or
                        abs(frame_duration * tick - Fraction(1, self.fps)) > tick / 2):
                    raise RuntimeError('Invalid native recorded source clock')
            gap = first - cursor
            if gap:
                path = self.out / f'session-gap-{index}.mp4'
                subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'warning',
                    '-f', 'lavfi', '-i',
                    f'color=c=black:s={video["width"]}x{video["height"]}:r={self.fps}',
                    '-frames:v', str(gap), '-c:v', 'libx264', '-preset', 'ultrafast',
                    '-crf', '23', '-pix_fmt', 'yuv420p', str(path)],
                    stdout=self.log, stderr=self.log, check=True, timeout=30)
                entries.append(path)
            # Encoder startup and shutdown can shorten the media relative to
            # its still-open window. Hold only that window's final real frame,
            # retaining every source frame and the full separate black gap.
            path = self.out / f'session-aligned-{index}.mp4'
            subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'warning',
                '-i', str(source), '-vf',
                f'tpad=stop_mode=clone:stop={needed},setpts=N/({self.fps}*TB)',
                '-frames:v', str(last - first), '-r', str(self.fps),
                '-fps_mode', 'cfr', '-an', '-c:v', 'libx264',
                '-preset', 'ultrafast', '-crf', '23', '-pix_fmt', 'yuv420p',
                str(path)], stdout=self.log, stderr=self.log, check=True, timeout=30)
            aligned = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-select_streams', 'v:0',
                '-show_streams', '-of', 'json', str(path)], timeout=30))['streams']
            if (len(aligned) != 1 or int(aligned[0]['nb_frames']) != last - first or
                    abs(float(aligned[0]['duration']) - (last - first) / self.fps) > 1e-6):
                raise RuntimeError('Native composition did not retain its exact frame interval')
            entries.append(path)
            self.native_composition.append({
                'source': str(source), 'aligned': str(path),
                'first_frame': first, 'end_frame': last, 'gap_frames': gap,
                'source_frames': frames, 'held_tail_frames': needed})
            cursor = last
            previous_end = segment['end']
        if not entries:
            raise RuntimeError('No native viewer window was recorded')
        listing = self.out / 'session-native-concat.txt'
        # Paths are generated fixed basenames, never a user-provided shell string.
        listing.write_text(''.join(f"file '{path.name}'\n" for path in entries))
        self.video = self.out / 'session-video.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'warning',
            '-f', 'concat', '-safe', '1', '-i', str(listing), '-c', 'copy',
            '-movflags', '+faststart', str(self.video)],
            stdout=self.log, stderr=self.log, check=True, timeout=30)

    def witness(self, path, field=False):
        self.witnesses.append({'path': str(path), 'elapsed': time.time() - self.started, 'field': field})

    @classmethod
    def browser(cls, out, args, address):
        import websocket
        recorder = cls(out, args.video_fps, args.video_seconds)
        recorder.browser_viewport = tuple(map(int, getattr(args, 'browser_size', '1280x720').split('x')))
        try:
            recorder.done = threading.Event()
            recorder.ws = websocket.create_connection(address, timeout=15)
            if hasattr(recorder.ws, 'lock'):
                recorder.send_lock = RecordingSendLock(recorder.ws.lock, recorder.done)
                recorder.ws.lock = recorder.send_lock
            recorder.ident = 0
            recorder.encoder(['-f', 'image2pipe', '-framerate', str(args.video_fps),
                              '-vcodec', 'mjpeg', '-i', 'pipe:0'])
            recorder.events = (out / 'session-frames.jsonl').open('w')
            recorder.last = None
            recorder.written = 0
            recorder.command_done = threading.Event()
            recorder.command_id = None
            for method, params in [('Page.enable', {}), ('Runtime.enable', {}),
                                   ('Runtime.addBinding', {'name': 'thawSessionAudio'}),
                                   ('Page.addScriptToEvaluateOnNewDocument', {'source': AUDIO_RECORDING}),
                                   ('Page.startScreencast', {'format': 'jpeg', 'quality': 85})]:
                recorder.ident += 1
                recorder.ws.send(json.dumps({'id': recorder.ident, 'method': method, 'params': params}))
                while True:
                    row = json.loads(recorder.ws.recv())
                    recorder.event(row)
                    if row.get('id') == recorder.ident:
                        if 'error' in row:
                            raise RuntimeError(f'Video setup failed: {row["error"]}')
                        break
            recorder.ws.settimeout(.25)
            recorder.thread = threading.Thread(target=recorder.receive, daemon=True)
            recorder.thread.start()
        except Exception as error:
            recorder.abort_setup(error)
        return recorder

    def send(self, method, params):
        self.ident += 1
        self.ws.send(json.dumps({'id': self.ident, 'method': method, 'params': params}))
        return self.ident

    def emit(self, elapsed):
        if self.last is not None:
            for _ in range(hold_count(elapsed, self.fps, self.written)):
                self.process.stdin.write(self.last)
                self.written += 1

    def event(self, row):
        method, params = row.get('method'), row.get('params', {})
        if method == 'Page.screencastFrame':
            elapsed = time.time() - self.started
            if elapsed > self.seconds:
                raise RuntimeError('Session recording exceeded its duration bound')
            self.emit(elapsed)
            frame = base64.b64decode(params['data'])
            from tools.viewer.cdp import jpeg_size
            if jpeg_size(frame) != self.browser_viewport:
                (self.out / 'session-invalid-viewport.jpg').write_bytes(frame)
                raise RuntimeError('Recorded browser JPEG differs from the exact requested viewport')
            self.last = frame
            if not self.written:
                self.emit(elapsed)
            self.events.write(json.dumps({'elapsed': elapsed, 'metadata': params['metadata']}) + '\n')
            self.events.flush()
            self.send('Page.screencastFrameAck', {'sessionId': params['sessionId']})
        elif method == 'Runtime.bindingCalled' and params.get('name') == 'thawSessionAudio':
            chunk = json.loads(params['payload'])
            key = chunk['id']
            if key not in self.audio:
                path = self.out / f'session-audio-{len(self.audio)}.webm'
                self.audio[key] = {'path': str(path), 'start': chunk['start'] - self.started}
            with Path(self.audio[key]['path']).open('ab') as stream:
                stream.write(base64.b64decode(chunk['data']))

    def receive(self):
        import websocket
        try:
            while not self.done.is_set():
                try:
                    row = json.loads(self.ws.recv())
                except websocket.WebSocketTimeoutException:
                    if time.time() - self.started > self.seconds:
                        raise RuntimeError('Session recording exceeded its duration bound')
                    continue
                self.event(row)
                if row.get('id') == self.command_id:
                    if 'error' in row or row.get('result', {}).get('exceptionDetails'):
                        raise RuntimeError('Browser audio recording did not finalize')
                    self.command_done.set()
        except Exception as error:
            if not self.done.is_set():
                self.errors.append(str(error))
            self.command_done.set()

    def flush_audio(self):
        self.command_done.clear()
        self.command_id = -1
        self.ws.send(json.dumps({'id': -1, 'method': 'Runtime.evaluate', 'params': {
            'expression': 'window.thawSessionStopAudio?.()', 'awaitPromise': True}}))
        if not self.command_done.wait(10):
            self.errors.append('Timed out finalizing browser audio')

    def flush_audio_bounded(self):
        failures = []
        def flush():
            try:
                self.flush_audio()
            except Exception as error:
                failures.append(error)
        self.flush_thread = threading.Thread(target=flush, daemon=True)
        self.flush_thread.start()
        self.flush_thread.join(12)
        if self.flush_thread.is_alive():
            raise TimeoutError('Owned cleanup operation exceeded 12 seconds')
        if failures:
            raise failures[0]

    def abort_setup(self, error):
        self.errors.append(f'Recording setup failed: {type(error).__name__}: {error}')
        self.finalized = True
        self.finish_error = error
        self.finish()

    def cleanup_recording(self, teardown, duration=None):
        if hasattr(self, 'ws'):
            if hasattr(self, 'done'):
                teardown.attempt('Stop browser receive loop', self.done.set, timeout=2)
            if self.ws is not None:
                # Neither transport operation acquires the protocol send lock.
                # Cancel lock waiters and wake recv before any graceful close.
                socket = self.ws
                if hasattr(socket, 'abort'):
                    teardown.attempt('Abort browser recording transport', socket.abort, timeout=2)
                if hasattr(socket, 'shutdown'):
                    teardown.attempt('Release browser recording descriptor', socket.shutdown, timeout=2)
                def close_socket():
                    socket.close()
                    self.ws = None
                before = len(teardown.errors)
                teardown.attempt('Close browser recording socket', close_socket, timeout=2)
                if len(teardown.errors) != before:
                    teardown.attempt('Retry browser recording socket close', close_socket, timeout=2)
            if getattr(self, 'command_done', None) is not None:
                teardown.attempt('Wake browser audio flush', self.command_done.set)
            if getattr(self, 'flush_thread', None) is not None:
                teardown.attempt('Join browser audio flush owner', lambda: self.flush_thread.join(2))
                if self.flush_thread.is_alive():
                    teardown.attempt('Verify browser flush exit', lambda: (_ for _ in ()).throw(
                        RuntimeError('Video audio flush thread did not stop')))
            if getattr(self, 'thread', None):
                teardown.attempt('Join browser receive thread', lambda: self.thread.join(2))
                if self.thread.is_alive() and getattr(self, 'process', None) is not None:
                    # Stop and reap the pipe reader before any buffered close.
                    # finish_process retries a failed kill without touching stdin.
                    teardown.attempt('Reap stalled browser encoder', lambda: finish_process(self.process, force=True))
                    teardown.attempt('Join unblocked receive thread', lambda: self.thread.join(2))
                if self.thread.is_alive():
                    teardown.attempt('Verify browser receive exit', lambda: (_ for _ in ()).throw(
                        RuntimeError('Video receive thread did not stop')))
                else:
                    self.thread = None
                    if duration is not None and not teardown.errors:
                        teardown.attempt('Retain final browser frames', lambda: self.emit(min(duration, self.seconds)), timeout=2)
            if getattr(self, 'process', None) is not None:
                teardown.attempt('Close browser encoder input', lambda: self.process.stdin.close(), timeout=2)
            if getattr(self, 'events', None) is not None:
                def close_events():
                    self.events.close()
                    self.events = None
                teardown.attempt('Close frame timestamp log', close_events, timeout=2)
        else:
            teardown.attempt('Stop native window encoder', self.native_pause)
            teardown.attempt('Stop private audio recording', self.close_native_audio)
        if getattr(self, 'process', None) is not None:
            def reap_encoder():
                code = finish_process(self.process)
                self.process = None
                if code not in (0, 255):
                    self.errors.append(f'Video encoder failed with exit {code}')
            teardown.attempt('Reap video encoder', reap_encoder)

    def finish(self):
        if self.finished:
            return
        duration = getattr(self, 'duration', time.time() - self.started)
        self.duration = duration
        teardown = Teardown(self.errors, first=getattr(self, 'finish_error', None))
        if not self.finalized:
            self.finalized = True
            teardown.attempt('Finalize session video', lambda: self.finalize(duration))
        # Every acquired recorder resource is attempted even if finalization or
        # another teardown failed. Pending handles remain available for a retry.
        teardown.attempt('Release recording resources', lambda: self.cleanup_recording(teardown))
        teardown.attempt('Close encoder log', self.log.close, timeout=2)
        record = {'fps': self.fps, 'limit_seconds': self.seconds, 'elapsed_seconds': duration,
                  'audio': list(self.audio.values()), 'errors': self.errors,
                  'witnesses': self.witnesses}
        if hasattr(self, 'segments'):
            record['windows'] = self.segments
            record['native_composition'] = getattr(self, 'native_composition', [])
        teardown.attempt('Record session finalization', lambda: (self.out / 'session-recording.json').write_text(
            json.dumps(record, indent=2) + '\n'))
        self.finish_error = teardown.first
        teardown.raise_first()
        if self.errors:
            raise RuntimeError('; '.join(self.errors))
        self.finished = True

    def finalize(self, duration):
        if hasattr(self, 'ws'):
            teardown = Teardown(self.errors)
            teardown.attempt('Flush browser audio', self.flush_audio_bounded)
            teardown.attempt('Release browser recording resources', lambda: self.cleanup_recording(teardown, duration))
            teardown.raise_first()
        else:
            self.native_finish(duration)
        if duration >= self.seconds:
            self.errors.append('Session recording exceeded its duration bound')
        if not self.errors:
            try:
                probe = subprocess.check_output([
                    'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(self.video)], timeout=30)
                details = json.loads(probe)
                actual = float(details['format']['duration'])
                if actual < duration - max(2, 2 / self.fps):
                    self.errors.append(f'Incomplete video: {actual:.2f}s of {duration:.2f}s')
                from tools.viewer.selfplay import check_image
                for index, witness in enumerate(self.witnesses):
                    path = self.out / f'session-witness-{index}.png'
                    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error',
                        '-ss', str(min(witness['elapsed'], actual - 1 / self.fps)),
                        '-i', str(self.video), '-frames:v', '1', str(path)], check=True, timeout=30)
                    # A white pointer on rootless black output defeats the
                    # brightness check. Use the existing scene-detail tripwire
                    # for accepted movie witnesses, including isometric views.
                    check_image(path, field=True)
            except (subprocess.CalledProcessError, KeyError, ValueError) as error:
                self.errors.append(f'Cannot validate video: {error}')
            except RuntimeError as error:
                self.errors.append(str(error))
        if self.audio and not self.errors:
            inputs, filters, labels = [], [], []
            for index, audio in enumerate(self.audio.values(), 1):
                inputs.extend(['-i', audio['path']])
                label = f'a{index}'
                delay = max(0, round(audio['start'] * 1000))
                clock = f'{BROWSER_AUDIO_CLOCK},' if hasattr(self, 'ws') and BROWSER_AUDIO_CLOCK else ''
                filters.append(f'[{index}:a]{clock}adelay={delay}:all=1[{label}]')
                labels.append(f'[{label}]')
            filters.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0[audio]')
            with (self.out / 'session-video.log').open('a') as log:
                try:
                    subprocess.run([
                        'ffmpeg', '-nostdin', '-y', '-loglevel', 'warning',
                        '-i', str(self.video), *inputs, '-filter_complex', ';'.join(filters),
                        '-map', '0:v', '-map', '[audio]', '-c:v', 'copy', '-c:a', 'aac',
                        '-t', str(actual), '-movflags', '+faststart', str(self.out / 'session.mp4')],
                        stdout=log, stderr=log, check=True, timeout=60)
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
                    self.errors.append(f'Audio/video mux failed: {error}')

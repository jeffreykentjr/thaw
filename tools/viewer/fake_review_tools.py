#!/usr/bin/env python3
"""Offline stand-ins for the GPU viewer and the media tools, for the port pins.

    fake_review_tools.py install BINDIR

writes BINDIR/{viewer,ffmpeg,ffprobe,magick,montage,identify,uv,python,cargo}
as small scripts that run this file. Each run appends one JSON line to $FAKE_LOG
({"who", "args", "cwd"}) and then acts just enough like the real tool for
shotset.py, ab_merge.py and record_art_fixtures.py to go on: the viewer
writes its screenshot and the capture log lines the scripts parse, ffmpeg
counts the frames the viewer streams into its FIFO, magick and montage write
their output file, uv prints pass-band hits, and so on. Nothing renders.

Behaviour switches (environment):
  FAKE_VIEWER_FAIL     a viewer run whose output name contains this exits 3
  FAKE_VIEWER_MISSING  ...or exits 0 without writing its screenshot
  FAKE_TICK            the replay tick the viewer reports (default: --at-tick)
  FAKE_CLIP_SHORT      stream this many fewer frames into a clip FIFO
  FAKE_KEY_DIFF        the pixel count magick compare reports (default 500)
  FAKE_NO_LOG_RECT     the viewer logs no call-log rectangle
  FAKE_WEB_EXCEPTION   web_check prints an EXCEPTION line
  FAKE_BUILD_FAIL      cargo build fails when the tree holds this file
  FAKE_REAL_PYTHON     the interpreter python - (stdin scripts) runs under
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

TOOLS = ('viewer', 'ffmpeg', 'ffprobe', 'magick', 'montage', 'identify', 'uv', 'python', 'cargo')


def log(who: str, args: list[str]) -> None:
    with open(os.environ['FAKE_LOG'], 'a') as stream:
        stream.write(json.dumps({'who': who, 'args': args, 'cwd': os.getcwd()}) + '\n')


def value(args: list[str], flag: str, default: str = '') -> str:
    return args[args.index(flag) + 1] if flag in args else default


def viewer(args: list[str]) -> int:
    print('viewer chatter')
    if '--clip' in args:
        frames = round(float(value(args, '--clip-seconds')) * 30) - int(os.environ.get('FAKE_CLIP_SHORT', 0))
        with open(value(args, '--clip'), 'w') as fifo:
            for n in range(frames):
                fifo.write(f'frame {n}\n')
        print('capture camera: follow')
        return 0
    shot = value(args, '--screenshot')
    name = os.path.basename(shot)
    if os.environ.get('FAKE_VIEWER_FAIL') and os.environ['FAKE_VIEWER_FAIL'] in name:
        return 3
    if '--at-tick' in args:
        print('capture tick: ' + os.environ.get('FAKE_TICK', value(args, '--at-tick')))
    shift = 40 if name.startswith('seat_1040') else 0
    print(f'capture actor: 0 {960 + shift}.5 540.0')
    print('capture actor: 1 700.0 -12.25')
    if name.startswith('hud_log') and not os.environ.get('FAKE_NO_LOG_RECT'):
        print('capture ui: log_stack 100 200 300 400')
    if os.environ.get('FAKE_VIEWER_MISSING') and os.environ['FAKE_VIEWER_MISSING'] in name:
        return 0
    Path(shot).write_text(' '.join(args))
    return 0


def ffmpeg(args: list[str]) -> int:
    with open(value(args, '-i')) as fifo:
        frames = sum(1 for _ in fifo)
    for arg in args:
        if arg.endswith('.webm'):
            Path(arg).write_text(str(frames))
        elif arg.endswith('.png') and '%' not in arg:
            Path(arg).write_text('strip')
        elif '%03d' in arg:
            for n in range(0, frames, 5):
                Path(arg.replace('%03d', f'{n // 5:03d}')).write_text('frame')
    return 0


def magick(args: list[str]) -> int:
    if args[:1] == ['compare']:
        # ImageMagick 7.1 prints the absolute count and the normalized fraction.
        diff = os.environ.get('FAKE_KEY_DIFF', '500')
        print(f'{diff} ({float(diff) / 6750:.6g})', file=sys.stderr)
        return 1
    Path(args[-1]).write_text('magick ' + ' '.join(args[:3]))
    return 0


def uv(args: list[str]) -> int:
    if any(a.endswith('measure_targets.py') for a in args):
        camera = value(args, '--camera')
        print(f'{camera}: {11 if camera == "seat_3244" else 12}/12 pass-band checks hold')
        return 0
    print('page loaded: webgpu')
    if os.environ.get('FAKE_WEB_EXCEPTION'):
        print('EXCEPTION: boom')
    return 0


def python(args: list[str]) -> int:
    if args[:1] == ['-']:
        real = os.environ['FAKE_REAL_PYTHON']
        os.execv(real, [real, *args])
    script = os.path.basename(args[0]) if args else ''
    if script == 'clip_metrics.py':
        Path(value(args, '--json')).write_text('{}')
        print('clip metrics ok')
    elif script == 'judge_stats.py':
        print(json.dumps({'candidate': os.path.basename(args[1])}))
    else:
        print('python ' + script)
    return 0


def cargo(args: list[str]) -> int:
    if os.environ.get('FAKE_BUILD_FAIL') and Path(os.environ['FAKE_BUILD_FAIL']).exists():
        return 101
    target = Path(os.environ.get('CARGO_TARGET_DIR') or 'target')
    binary = target / 'release' / ('thaw-sim' if '-p' in args else 'thaw-viewer')
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_text(f'built from {os.getcwd()}')
    return 0


def main() -> int:
    if sys.argv[1:2] == ['install']:
        bindir = Path(sys.argv[2])
        bindir.mkdir(parents=True, exist_ok=True)
        for tool in TOOLS:
            wrapper = bindir / tool
            wrapper.write_text(f'#!{sys.executable}\nimport sys\n'
                               f'sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\n'
                               f'import fake_review_tools\nsys.exit(fake_review_tools.run({tool!r}))\n')
            wrapper.chmod(0o755)
        return 0
    print('usage: fake_review_tools.py install BINDIR', file=sys.stderr)
    return 2


def run(who: str) -> int:
    """Act as the tool WHO on this process's arguments."""
    args = sys.argv[1:]
    log(who, args)
    if who == 'viewer':
        return viewer(args)
    if who == 'ffprobe':
        print(Path(args[-1]).read_text())
        return 0
    if who == 'identify':
        print(1920, end='')
        return 0
    if who == 'montage':
        Path(args[-1]).write_text('montage')
        return 0
    return {'ffmpeg': ffmpeg, 'magick': magick, 'uv': uv, 'python': python, 'cargo': cargo}[who](args)


if __name__ == '__main__':
    sys.exit(main())

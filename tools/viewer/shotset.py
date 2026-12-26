#!/usr/bin/env python3
"""The look review set from one viewer binary, captured sequentially by default.

1080p frames at the fixed review cameras (full map and S0 follow of
art_fauna.thawrec at tick 2000, and the seat_1040 and seat_3244
restricted-seat frames of session_fog_r60.jsonl, exactly as scene_review.py
takes them), each also scaled to 900 pixels and rendered in a 900-pixel
window (*_win900), a HUD state gallery from the seat session, a 15-second
1080p follow clip at quarter speed (travel, Gather and Process) as WebM with
a frame strip and a 10 fps strip of the first Gather, and one labeled
contact sheet.

Usage:
  tools/viewer/shotset.py BIN OUTDIR [--asset-override DIR] [--no-clip]
      [--no-hud] [--jobs N] [--compare BEFORE_DIR [TARGET_DIR]] [--no-compare]
  tools/viewer/shotset.py - OUTDIR [--compare BEFORE_DIR [TARGET_DIR]]
  (also [--framing-ref DIR]: the set whose framing.json the guard uses,
  and [--web DIST]: load a `trunk build --release` DIST in headless
  Chromium on the real GPU with web_check.py, both renderers, into
  OUTDIR/web/, and fail the run on any failed request or page exception)

With BIN given as "-" nothing is captured and OUTDIR must hold an earlier
set. Every run writes compare_<target>.png per target frame: the BEFORE_DIR
frame, this set's frame and the owner-approved target side by side (full,
hud_full, follow_s0, seat_1040, seat_3244 and hud_seat; the HUD targets are
painted over full and seat_3244), with stats_<target>.json from
judge_stats.py (this frame as the candidate, BEFORE as the best). BEFORE_DIR
defaults to the base captures of the look sprint and TARGET_DIR to the
approved targets, both in $THAW_LOOK_SHARED (the team's shared output
folder; see docs/reboot/VISUAL_PLAYBOOK.md).

The art bible's measure_targets.py scores each world camera's HUD-free frame
(<camera>_world.png) against its pass band (measure_<camera>.txt), leaving
out the #0E141B HUD blocks of the targets; the hit counts label the contact
sheet. framing.json holds each scientist's screen position per review
camera, and a move over 20 px from the reference is flagged. It is taken
from tools/viewer/art_bible/ with the targets in
docs/reboot/art_shots/game_look_targets/, or from origin/main when this
checkout does not have them yet.

Frames need no warm-up flag: every capture waits until the world has loaded
and its pipelines have compiled.

Environment: PYTHON (the repository Python for clip_metrics.py and
judge_stats.py, default .venv/bin/python), THAW_LOOK_SHARED. The viewer,
ffmpeg, ffprobe, ImageMagick (magick, montage, identify) and uv come from
PATH. tools/viewer/test_shotset_ports.py runs it against offline fakes.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import time
from typing import IO, Sequence

ROOT = Path(__file__).resolve().parents[2]
VIEWER_DIR = ROOT / 'thaw-viewer'
REC = 'tests/art_fixtures/art_fauna.thawrec'
SEAT = 'tests/seat_fixtures/session_fog_r60.jsonl'
PACING = 'tests/art_fixtures/art_pacing.thawrec'
PACING3 = 'tests/art_fixtures/art_pacing3.thawrec'
CAMERAS = ('full', 'follow_s0', 'seat_1040', 'seat_3244')
FONT = str(VIEWER_DIR / 'assets/fonts/ibm-plex-sans/IBMPlexSans-SemiBold.ttf')
SHEET_OPTS = ['-font', FONT, '-background', '#1b1d22', '-fill', '#e8e8e8', '-depth', '8',
              '-quality', '10']
# target frame : this set's frame (the HUD targets were painted over the full
# map and seat 3244 captures).
PAIRS = (('full', 'full'), ('hud_full', 'full'), ('follow_s0', 'follow_s0'),
         ('seat_1040', 'seat_1040'), ('seat_3244', 'seat_3244'), ('hud_seat', 'seat_3244'))
CLIP_LABEL = ('clip: art_pacing S0 follow at 0.5x (30 ticks/s), ticks 400 to 700, one frame every '
              '2.5 s (clip_1x: 1x from tick 1100)')
# The ffmpeg graph: the WebM, a strip of one frame every 2.5 s, the first 3 s
# at 10 fps cropped to the middle of the map area, and every 5th frame.
FILTER = ("[0:v]split=4[a][b][c][d];"
          "[b]select='not(mod(n\\,75))',scale=640:-1,tile=6x1[s];"
          "[c]select='between(n\\,0\\,89)*not(mod(n\\,3))',crop=960:600:340:219,scale=320:-1,tile=6x5[k];"
          "[d]select='not(mod(n\\,5))'[f]")


def usage() -> int:
    text = __doc__.split('Usage:\n', 1)[1].split('\n\n', 1)[0]
    print('Usage:\n' + text, file=sys.stderr)
    return 2


@dataclass
class Options:
    binary: str | None
    out: Path
    override: list[str] = field(default_factory=list)
    clip: bool = True
    hud: bool = True
    jobs: int = 1
    before: str = ''
    target: str = ''
    framing_ref: str = ''
    web_dist: str = ''


def realpath(path: str) -> str:
    return os.path.realpath(path)


def default_shared() -> str:
    """$THAW_LOOK_SHARED, else thaw-look-shared beside the main checkout."""
    if os.environ.get('THAW_LOOK_SHARED'):
        return os.environ['THAW_LOOK_SHARED']
    found = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--path-format=absolute',
                            '--git-common-dir'], capture_output=True, text=True)
    common = found.stdout.strip() if found.returncode == 0 else ''
    main = os.path.dirname(common) if common else str(ROOT)
    return f'{main}/../thaw-look-shared'


def parse(argv: list[str], shared: str) -> Options | None:
    binary = None if argv[0] == '-' else realpath(argv[0])
    opts = Options(binary, Path(realpath(argv[1])), before=f'{shared}/captures',
                   target=f'{shared}/targets')
    rest = argv[2:]
    try:
        while rest:
            arg = rest.pop(0)
            if arg == '--asset-override':
                opts.override = ['--asset-override', realpath(rest.pop(0))]
            elif arg == '--no-clip':
                opts.clip = False
            elif arg == '--no-hud':
                opts.hud = False
            elif arg == '--jobs':
                opts.jobs = int(rest.pop(0))
            elif arg == '--compare':
                opts.before, opts.target = realpath(rest.pop(0)), ''
                if rest and not rest[0].startswith('--'):
                    opts.target = realpath(rest.pop(0))
            elif arg == '--no-compare':
                opts.before = opts.target = ''
            elif arg == '--framing-ref':
                opts.framing_ref = realpath(rest.pop(0))
            elif arg == '--web':
                opts.web_dist = realpath(rest.pop(0))
            else:
                return None
    except (IndexError, ValueError):
        return None
    return opts


def shot_table(hud: bool) -> list[tuple[str, str, str]]:
    """(name, size, viewer args) per still; --seat-keys steps write spaces as tildes."""
    shots = []
    # *_world: the same camera and tick with the HUD hidden, which is what the
    # pass band measures; the HUD frames stay for the sheets.
    for size, suffix in (('1920x1080', ''), ('900x506', '_win900'), ('1920x1080 --world-only', '_world')):
        shots += [
            (f'full{suffix}', size, f'--frames {REC} --at-tick 2000 --camera full --paused'),
            (f'follow_s0{suffix}', size,
             f'--frames {REC} --at-tick 2000 --camera follow --follow 0 --zoom 2.3 --paused'),
            (f'seat_1040{suffix}', size, f'--seat-capture {SEAT} --at-seq 1040'),
            (f'seat_3244{suffix}', size, f'--seat-capture {SEAT} --at-seq 3244'),
        ]
    # seat_3244 again, HUD hidden, with the rig mirrored (key from the screen
    # right, as its target was painted): the pass band scores its
    # sun-dependent checks on this frame (measure_targets.py SUN_CHECKS).
    shots.append(('seat_3244_world_mirror', '1920x1080 --world-only --sun-azimuth 100 --fill-azimuth 280',
                  f'--seat-capture {SEAT} --at-seq 3244'))
    # The biologist (S2, the third suit), which only art_pacing3.thawrec has:
    # processing at the camp (tick 400) and gathering at Moss Hollow (1480).
    shots += [
        ('s2_camp', '1920x1080', f'--frames {PACING3} --at-tick 400 --camera follow --follow 2 --zoom 2.3 --paused'),
        ('s2_moss', '1920x1080', f'--frames {PACING3} --at-tick 1480 --camera follow --follow 2 --zoom 2.3 --paused'),
    ]
    if hud:
        # The seat HUD in the states seat_shots.py and seat_input_shots.py
        # show: start, a running turn, an open turn with the controls, a
        # hovered move, the composer, the queue on the full map, the call log
        # and the end screen.
        at = f'--seat-capture {SEAT} --at-seq 3244 --seat-play'
        shots += [
            ('hud_start', '1920x1080', f'--seat-capture {SEAT} --at-tick 60'),
            ('hud_running', '1920x1080', f'--seat-capture {SEAT} --at-tick 1500'),
            ('hud_turn', '1920x1080', at),
            ('hud_hover_move', '1920x1080', f'{at} --seat-keys hoverkey=move'),
            ('hud_composer', '1920x1080', f'{at} --seat-keys c~tab~tab~tab~tab~text=vent_at_zone_3,_heavy'),
            ('hud_queue', '1920x1080', f'{at} --camera full --seat-keys zone=4~shift+zone=0'),
            ('hud_log', '1920x1080', f'{at} --seat-keys zone=4~shift+zone=0~h'),
            ('hud_end', '1920x1080', f'--seat-capture {SEAT}'),
        ]
    return shots


def say(text: str, stream: IO[str] = sys.stdout) -> None:
    print(text, file=stream, flush=True)


def to_log(command: list[str], log: Path, **kwargs: object) -> int:
    """Run command from thaw-viewer/ with stdout and stderr to log."""
    with open(log, 'w') as stream:
        try:
            return subprocess.run(command, cwd=VIEWER_DIR, stdout=stream, stderr=subprocess.STDOUT,
                                  **kwargs).returncode  # type: ignore[call-overload]
        except OSError as error:
            stream.write(f'{error}\n')
            return 127


def take(opts: Options, name: str, size: str, args: str) -> bool:
    """One still into OUTDIR/NAME.png, with its log beside it."""
    assert opts.binary
    words = args.split()
    steps: list[str] = []
    if '--seat-keys' in words:
        index = words.index('--seat-keys')
        steps = ['--seat-keys', words[index + 1].replace('~', ' ')]
        del words[index:index + 2]
    png, log = opts.out / f'{name}.png', opts.out / f'{name}.log'
    png.unlink(missing_ok=True)
    command = [opts.binary, *words, *steps, *opts.override, '--screenshot-size', *size.split(),
               '--wait-frames', '1', '--screenshot', str(png)]
    if to_log(command, log) != 0:
        say(f'FAILED: {name} (see {log})', sys.stderr)
        return False
    if not png.is_file() or png.stat().st_size == 0:
        say(f'MISSING: {name} (see {log})', sys.stderr)
        return False
    return True


def nonempty(path: Path) -> bool:
    return path.is_file() and path.stat().st_size > 0


def record_clip(opts: Options, name: str, rec: str, tick: str, seconds: str, speed: str) -> bool:
    """A follow clip of S0 as NAME.webm with its strips, frames and log.

    NAME_frames/ holds every 5th frame as lossless PNG, NAME_strip.png one
    frame every 2.5 s, NAME_beat.png the first 3 s at 10 fps cropped to the
    middle of the map area (where the follow camera keeps S0 within its dead
    zone), and NAME.log the camera and every scientist's screen position per
    frame. The viewer runs on a fixed 1/30 s clock (devtools.rs); the raw
    frames keep their order and count (no setpts, which drops frames here).
    """
    assert opts.binary
    out = opts.out
    fifo = out / f'.{name}.fifo'
    webm, strip, beat = out / f'{name}.webm', out / f'{name}_strip.png', out / f'{name}_beat.png'
    frames = out / f'{name}_frames'
    for path in (fifo, webm, strip, beat):
        path.unlink(missing_ok=True)
    os.mkfifo(fifo)
    frames.mkdir(parents=True, exist_ok=True)
    for old in frames.glob('*.png'):
        old.unlink()
    failed = False
    encoder = subprocess.Popen(
        ['ffmpeg', '-loglevel', 'error', '-xerror', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
         '-s', '1920x1080', '-r', '30', '-i', str(fifo), '-filter_complex', FILTER,
         '-map', '[a]', '-fps_mode', 'passthrough', '-c:v', 'libsvtav1', '-preset', '8', '-crf', '20',
         '-pix_fmt', 'yuv420p', str(webm),
         '-map', '[s]', '-frames:v', '1', '-update', '1', str(strip),
         '-map', '[k]', '-frames:v', '1', '-update', '1', str(beat),
         '-map', '[f]', '-fps_mode', 'passthrough', '-start_number', '0', str(frames / 'f%03d.png')],
        cwd=VIEWER_DIR, env=dict(os.environ, SVT_LOG='1'))
    log = out / f'{name}.log'
    command = [opts.binary, '--frames', rec, '--at-tick', tick, '--camera', 'follow', '--follow', '0',
               '--zoom', '2.3', *opts.override, '--screenshot-size', '1920x1080', '--wait-frames', '20',
               '--clip', str(fifo), '--clip-seconds', seconds, '--clip-fps', '30', '--clip-speed', speed]
    if to_log(command, log) != 0:
        say(f'FAILED: {name} (see {log})', sys.stderr)
        failed = True
        encoder.terminate()
    if encoder.wait() != 0:
        say(f'FAILED: {name} encode', sys.stderr)
        failed = True
    if not all(nonempty(path) for path in (webm, strip, beat)):
        failed = True
    if not failed:
        expected = '%.0f' % (float(seconds) * 30)
        probe = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                                '-show_entries', 'stream=nb_read_frames', '-of',
                                'default=noprint_wrappers=1:nokey=1', str(webm)],
                               cwd=VIEWER_DIR, stdout=subprocess.PIPE, text=True)
        actual = probe.stdout.rstrip('\n')
        if probe.returncode != 0 or actual != expected:
            say(f'FAILED: {name} encode has {actual or "unknown"} frames; expected {expected}', sys.stderr)
            failed = True
    fifo.unlink(missing_ok=True)
    return not failed


def record_clips(opts: Options) -> bool:
    """The review clips, one after the other (each is a full-size GPU stream).

    clip: art_pacing.thawrec (ordinary action durations and travel) from tick
    400 at half speed (30 ticks/s, one frame a tick): Gather at Rime Shelf,
    the walk home, Deposit and Process. clip_1x: the same recording at game
    speed (60 ticks/s) from tick 1100: the walk out to Moss Hollow, Gather,
    the walk back to the station door and Process. The first failure stops
    the clips.
    """
    return (record_clip(opts, 'clip', PACING, '400', '10', '30')
            and record_clip(opts, 'clip_1x', PACING, '1100', '6.5', '60'))


def run(command: list[str], **kwargs: object) -> int:
    """Run from thaw-viewer/ with this process's output; exit as the shell did (set -e) on failure."""
    sys.stdout.flush()
    rc = subprocess.run(command, cwd=VIEWER_DIR, **kwargs).returncode  # type: ignore[call-overload]
    if rc != 0:
        raise SystemExit(rc)
    return rc


def ui_rect(log: Path, name: str) -> tuple[int, int, int, int] | None:
    """The rendered control bounds in physical pixels."""
    pattern = re.compile(rf'capture ui: {re.escape(name)} (-?\d+) (-?\d+) (\d+) (\d+)')
    for line in log.read_text(errors='replace').splitlines():
        if match := pattern.fullmatch(line):
            x, y, w, h = map(int, match.groups())
            if w and h:
                return x, y, w, h
    return None


def check_move_hover(out: Path) -> None:
    """Compare the same key in both frames, wherever this layout put it."""
    hover = ui_rect(out / 'hud_hover_move.log', 'move_key')
    turn = ui_rect(out / 'hud_turn.log', 'move_key')
    if not hover or not turn or hover != turn:
        say('WARNING: hud_hover_move has no matching Move key rectangle in hud_turn', sys.stderr)
        return
    x, y, w, h = hover
    crop = f'{w}x{h}{x:+d}{y:+d}'
    compare = subprocess.run(['magick', 'compare', '-metric', 'AE', '-fuzz', '2%',
                              '(', str(out / 'hud_hover_move.png'), '-crop', crop, ')',
                              '(', str(out / 'hud_turn.png'), '-crop', crop, ')', 'null:'],
                             cwd=VIEWER_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    # ImageMagick 7.1 prints the pixel count before the fraction in parentheses.
    found = [m.group(1) for line in compare.stdout.splitlines()
             for m in [re.match(r'\s*([0-9][0-9.e+]*)', line)] if m]
    key_diff = '\n'.join(found)
    if not key_diff or below(key_diff, 50):
        say(f'WARNING: hud_hover_move shows no hover on the Move key ({key_diff} px differ)', sys.stderr)


def capture(opts: Options, python: str) -> None:
    """Take the stills and clips, then the derived frames and the capture checks."""
    out = opts.out
    with ThreadPoolExecutor(max_workers=1) as clips, ThreadPoolExecutor(max_workers=max(opts.jobs, 1)) as pool:
        clip_ok = clips.submit(record_clips, opts) if opts.clip else None
        # One process per shot; the GPU is shared, so run a few at a time.
        shots_ok = all(list(pool.map(lambda shot: take(opts, *shot), shot_table(opts.hud))))
        captured = shots_ok and (clip_ok.result() if clip_ok else True)
    if not captured:
        say(f'review capture failed; inspect {out}/*.log', sys.stderr)
        raise SystemExit(1)
    if opts.clip:
        for name in ('clip', 'clip_1x'):
            if (out / f'{name}.log').is_file():
                sys.stdout.flush()
                subprocess.run([python, str(ROOT / 'tools/viewer/clip_metrics.py'), str(out / f'{name}.log'),
                                '--json', str(out / f'{name}_metrics.json')], cwd=VIEWER_DIR)
    if (out / 'hud_log.png').is_file():
        # A 2x crop of the call log card for judging it, from the card's own
        # UI rectangle as the capture logged it, with a 12 px margin.
        rect = ui_rect(out / 'hud_log.log', 'log_stack')
        if rect:
            lx, ly, lw, lh = rect
            run(['magick', str(out / 'hud_log.png'), '-crop', f'{lw + 24}x{lh + 24}+{lx - 12}+{ly - 12}',
                 '+repage', '-scale', '200%', str(out / 'hud_log_panel.png')])
        else:
            say('WARNING: hud_log.log has no call log rectangle; no hud_log_panel.png', sys.stderr)
    if (out / 'hud_hover_move.png').is_file() and (out / 'hud_turn.png').is_file():
        check_move_hover(out)
    # The 900-pixel review frames are the 1080p frames scaled down, so the HUD
    # reads as it would on a small view of the real layout; *_win900 are
    # native renders in a 900-pixel window, whose HUD lays out anew.
    sys.stdout.flush()
    resizes = [subprocess.Popen(['magick', str(out / f'{name}.png'), '-filter', 'Lanczos', '-resize', '900x',
                                 str(out / f'{name}_900.png')], cwd=VIEWER_DIR)
               for name in CAMERAS if (out / f'{name}.png').is_file()]
    for job in resizes:
        job.wait()
    for shot in ('full', 'follow_s0'):
        log = out / f'{shot}.log'
        lines = log.read_text(errors='replace').splitlines() if log.is_file() else []
        if 'capture tick: 2000' not in lines:
            say(f'unexpected replay tick in {log}', sys.stderr)
            raise SystemExit(1)


def below(value: str, limit: float) -> bool:
    try:
        return float(value) < limit
    except ValueError:
        return value < str(limit)


def framing_guard(out: Path, ref: str) -> None:
    """Every scientist's screen position per review camera to framing.json; flag moves over 20 px."""
    framing: dict[str, dict[str, list[float]]] = {}
    for cam in CAMERAS:
        log = out / f'{cam}.log'
        if not log.exists():
            continue
        actors = {}
        for line in log.read_text(errors='replace').splitlines():
            match = re.match(r'capture actor: (\d+) (-?[\d.]+) (-?[\d.]+)', line)
            if match:
                actors[match.group(1)] = [float(match.group(2)), float(match.group(3))]
        framing[cam] = actors
    (out / 'framing.json').write_text(json.dumps(framing, indent=1))
    old: dict[str, dict[str, list[float]]] = {}
    if ref and os.path.exists(os.path.join(ref, 'framing.json')):
        old = json.loads(Path(ref, 'framing.json').read_text())
        say(f'framing reference: {ref}')
    for cam, actors in framing.items():
        shown = ', '.join(f'S{k} {x:.0f},{y:.0f}' for k, (x, y) in sorted(actors.items()))
        moved = []
        for k, (x, y) in actors.items():
            if k in old.get(cam, {}):
                ox, oy = old[cam][k]
                d = ((x - ox) ** 2 + (y - oy) ** 2) ** 0.5
                if d > 20:
                    moved.append(f'S{k} moved {d:.0f} px from {ox:.0f},{oy:.0f}')
        say(f"framing {cam}: {shown or 'no actor on screen'}")
        for m in moved:
            say(f'WARNING: framing drift in {cam}: {m}', sys.stderr)


def newest_framing(shared: str, out: Path) -> str:
    """The newest checkpoint under SHARED/checkpoints with a framing.json, other than OUTDIR."""
    base = Path(shared, 'checkpoints')
    dirs = [d for d in base.iterdir() if d.is_dir()] if base.is_dir() else []
    for d in sorted(dirs, key=lambda d: d.stat().st_mtime, reverse=True):
        if (d / 'framing.json').is_file() and Path(realpath(str(d))) != out:
            return f'{shared}/checkpoints/{d.name}/'
    return ''


def pass_band(out: Path) -> dict[str, str]:
    """Score each world camera with the art bible's measure_targets.py; camera -> hits."""
    bible_root = ROOT
    script: Path | None = ROOT / 'tools/viewer/art_bible/measure_targets.py'
    if not script.is_file() or not (ROOT / 'docs/reboot/art_shots/game_look_targets').is_dir():
        bible_root = out / '.bible'
        shutil.rmtree(bible_root, ignore_errors=True)
        bible_root.mkdir(parents=True)
        archive = subprocess.run(['git', '-C', str(ROOT), 'archive', 'origin/main',
                                  'tools/viewer/art_bible', 'docs/reboot/art_shots/game_look_targets'],
                                 capture_output=True)
        try:
            if archive.returncode != 0:
                raise tarfile.TarError
            with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
                tar.extractall(bible_root, filter='tar')
            script = bible_root / 'tools/viewer/art_bible/measure_targets.py'
        except tarfile.TarError:
            script = None
            say('note: no art bible here or on origin/main; skipping the pass band', sys.stderr)
    band: dict[str, str] = {}
    if script is None:
        return band
    jobs = []
    for name in CAMERAS:
        world = out / f'{name}_world.png'
        if not world.is_file():
            continue
        mirror = out / f'{name}_world_mirror.png'
        # Its own numpy guard: the repo venv miscomputes on large arrays.
        with open(out / f'measure_{name}.txt', 'w') as stream:
            jobs.append(subprocess.Popen(
                ['uv', 'run', '--quiet', '--no-project', '--with', 'numpy>=2.3', '--with', 'pillow', 'python3',
                 str(script), '--targets', str(bible_root / 'docs/reboot/art_shots/game_look_targets'),
                 '--check', str(world), '--camera', name,
                 *(['--mirrored', str(mirror)] if mirror.is_file() else [])],
                cwd=VIEWER_DIR, stdout=stream, stderr=subprocess.STDOUT))
    for job in jobs:
        job.wait()
    for name in CAMERAS:
        measure = out / f'measure_{name}.txt'
        if not measure.is_file():
            continue
        hits = '\n'.join(m.group(1) for line in measure.read_text(errors='replace').splitlines()
                         for m in [re.fullmatch(r'.*: ([0-9]*/[0-9]*) pass-band checks hold', line)] if m)
        band[name] = hits or '?'
        say(f"pass band {name}: {hits or f'failed (see measure_{name}.txt)'}")
    if bible_root == out / '.bible':
        shutil.rmtree(bible_root, ignore_errors=True)
    return band


def contact_sheet(out: Path, band: dict[str, str], jobs: int) -> None:
    """The review cameras at both sizes, the HUD gallery and the clip strip, each tile labeled."""
    tiles = [out / f for name in CAMERAS for f in (f'{name}.png', f'{name}_900.png', f'{name}_win900.png')
             if (out / f).is_file()]
    tiles += sorted(p for p in out.glob('s2_*.png') if p.is_file())
    tiles += sorted(p for p in out.glob('hud_*.png') if p.is_file())
    if not tiles:
        return
    thumbs = out / '.thumbs'
    thumbs.mkdir(exist_ok=True)
    sys.stdout.flush()

    def shrink(tile: Path) -> int:
        return subprocess.run(['magick', str(tile), '-resize', '640x360', '-quality', '10',
                               str(thumbs / tile.name)], cwd=VIEWER_DIR).returncode

    with ThreadPoolExecutor(max_workers=max(jobs, 1)) as pool:
        if any(rc != 0 for rc in pool.map(shrink, tiles)):
            raise SystemExit(123)
    labeled: list[str] = []
    for tile in tiles:
        base = tile.stem
        label = f'{base}   pass band {band[base]}' if band.get(base) else base
        labeled += ['-label', label, str(thumbs / f'{base}.png')]
    contact = out / 'contact.png'
    run(['montage', '-pointsize', '18', *SHEET_OPTS, '-geometry', '+6+6', '-tile', '4x', *labeled, str(contact)])
    if (out / 'clip_strip.png').is_file():
        width = subprocess.run(['identify', '-format', '%w', str(contact)], cwd=VIEWER_DIR,
                               stdout=subprocess.PIPE, text=True).stdout.rstrip('\n')
        run(['magick', str(contact), '(', str(out / 'clip_strip.png'), '-resize', f'{width}x',
             '-background', '#1b1d22', '-fill', '#e8e8e8', '-font', FONT, '-pointsize', '18',
             f'label:{CLIP_LABEL}', '-gravity', 'center', '-append', ')',
             '-append', '+repage', '-depth', '8', '-quality', '10', str(contact)])
    shutil.rmtree(thumbs, ignore_errors=True)


def compare_pairs(out: Path, before: str, target: str) -> list[tuple[str, str, str | None]]:
    """(target name, this set's frame, target file) for each pair BEFORE and the targets cover."""
    pairs = []
    for goal, name in PAIRS:
        if not ((out / f'{name}.png').is_file() and os.path.isfile(f'{before}/{name}.png')):
            continue
        goal_file = f'{target}/{goal}.png' if target and os.path.isfile(f'{target}/{goal}.png') else None
        if goal == name or goal_file:
            pairs.append((goal, name, goal_file))
    return pairs


def web_check(out: Path, dist: str) -> bool:
    """The web bundles in a real browser: a web-only regression (a panic on load,
    art fetched from the wrong place) shows up here. True when it passed."""
    web = out / 'web'
    web.mkdir(parents=True, exist_ok=True)
    report = web / 'web_check.txt'
    with open(report, 'w') as stream:
        rc = subprocess.run(['uv', 'run', '--quiet', '--no-project', '--with', 'websocket-client', 'python3',
                             str(ROOT / 'tools/viewer/web_check.py'), dist, str(web), '--wait', '20',
                             '--early', '1.0'], cwd=VIEWER_DIR, stdout=stream,
                            stderr=subprocess.STDOUT).returncode
    text = report.read_text(errors='replace')
    ok = rc == 0 and not re.search('EXCEPTION|panicked', text)
    for line in text.splitlines():
        say(f'web: {line}')
    if not ok:
        say(f'FAILED: web check (see {report})', sys.stderr)
    return ok


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) < 2 or args[0] in ('-h', '--help'):
        return usage()
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    if not (os.path.isfile(python) and os.access(python, os.X_OK)):
        say(f'repository Python unavailable: {python}', sys.stderr)
        return 1
    shared = default_shared()
    opts = parse(args, shared)
    if opts is None:
        return usage()
    start = time.monotonic()
    out = opts.out
    out.mkdir(parents=True, exist_ok=True)
    captured = None
    if opts.binary:
        capture(opts, python)
        captured = time.monotonic()

    # The judge's numbers, started first so they overlap the rest: this frame
    # against the before frame and the target. judge_stats.py reruns itself
    # under a numpy that computes correctly (see its header).
    pairs = compare_pairs(out, opts.before, opts.target) if opts.before else []
    sys.stdout.flush()
    stats = []
    for goal, name, goal_file in pairs:
        with open(out / f'stats_{goal}.json', 'w') as stream:
            stats.append(subprocess.Popen(
                [python, str(ROOT / 'tools/viewer/judge_stats.py'), str(out / f'{name}.png'),
                 f'{opts.before}/{name}.png', *([goal_file] if goal_file else [])],
                cwd=VIEWER_DIR, stdout=stream))

    # The framing guard: the reference is --framing-ref DIR, else the newest
    # checkpoint with a framing.json.
    framing_guard(out, opts.framing_ref or newest_framing(shared, out))
    band = pass_band(out)
    contact_sheet(out, band, opts.jobs)

    sys.stdout.flush()
    montages = []
    for goal, name, goal_file in pairs:
        cols = [f'{opts.before}/{name}.png', str(out / f'{name}.png')]
        labels = [f'before: {name}', f'after: {name}' + (f', pass band {band[name]}' if band.get(name) else '')]
        if goal_file:
            cols.append(goal_file)
            labels.append(f'target: {goal}')
        montage_args = [a for label, col in zip(labels, cols) for a in ('-label', label, col)]
        montages.append(subprocess.Popen(
            ['montage', '-pointsize', '22', *SHEET_OPTS, '-geometry', '960x540+6+6', '-tile', f'{len(cols)}x1',
             *montage_args, str(out / f'compare_{goal}.png')], cwd=VIEWER_DIR))
    for job in stats + montages:
        job.wait()

    web_ok = web_check(out, opts.web_dist) if opts.web_dist else True
    end = time.monotonic()
    if captured is not None:
        say(f'captures {captured - start:.1f} s, total {end - start:.1f} s -> {out}')
    else:
        say(f'total {end - start:.1f} s -> {out}')
    return 0 if web_ok else 1


if __name__ == '__main__':
    sys.exit(main())

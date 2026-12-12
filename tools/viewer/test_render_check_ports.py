"""Pin determinism_check and gallery_still_check: commands, outputs and exit codes.

Fake viewers write synthetic captures; a fake Python stands in for
capture_pixels.py where its own tests already cover the comparison.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
VIEWER_DIR = ROOT / 'thaw-viewer'

TOOLS = {
    'determinism_check': ('tools/viewer/determinism_check.py', 'python'),
    'gallery_still_check': ('tools/viewer/gallery_still_check.py', 'python'),
    'ego_review': ('tools/viewer/ego_review.py', 'python'),
}


def run(name, *args, env, cwd=None):
    relative, kind = TOOLS[name]
    command = [sys.executable if kind == 'python' else kind, str(ROOT / relative)]
    return subprocess.run([*command, *map(str, args)], env=env, cwd=cwd, capture_output=True,
                          text=True, timeout=120)


def entries(log):
    return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []


# determinism_check

@pytest.fixture
def determinism(tmp_path):
    log = tmp_path / 'calls.jsonl'
    viewer = tmp_path / 'viewer'
    viewer.write_text(f'''#!{sys.executable}
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'who': 'viewer', 'args': args, 'cwd': os.getcwd(),
                             'python': os.environ.get('PYTHON')}}) + '\\n')
print('viewer output')
if os.environ.get('FAKE_VIEWER_FAIL') and os.environ['FAKE_VIEWER_FAIL'] in ' '.join(args):
    sys.exit(7)
target = args[args.index('--clip') + 1] if '--clip' in args else args[args.index('--screenshot') + 1]
Path(target).write_bytes(b'capture')
''')
    viewer.chmod(0o755)
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    python = bindir / 'fakepy'
    python.write_text(f'''#!{sys.executable}
import json, os, sys
args = sys.argv[1:]
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'who': 'python', 'args': args, 'cwd': os.getcwd()}}) + '\\n')
print('compared', os.path.basename(args[-1]))
fail = os.environ.get('FAKE_PIX_FAIL')
sys.exit(1 if fail and any(os.path.basename(a).startswith(fail + '_') for a in args) else 0)
''')
    python.chmod(0o755)
    env = dict(os.environ, PYTHON=str(python), PATH=f'{bindir}:{os.environ["PATH"]}')
    for key in ('CAMERA', 'TOLERANCE_PX', 'LEVEL_TOLERANCE', 'FAKE_PIX_FAIL', 'FAKE_VIEWER_FAIL'):
        env.pop(key, None)

    def go(*args, **extra):
        result = run('determinism_check', viewer, *args, env=dict(env, **extra))
        calls = entries(log)
        return (result, [c for c in calls if c['who'] == 'viewer'],
                [c for c in calls if c['who'] == 'python'])
    return go, python


SEAT = 'tests/seat_fixtures/session_fog_r60.jsonl'
ISO_CLIPS = {'clip': ('--frames tests/art_fixtures/art_fauna.thawrec --at-tick 1870 --camera follow '
                      '--follow 0 --zoom 2.3 --clip-seconds 15', 450)}
ISO_STILLS = {
    'full': '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera full --paused --wait-frames 30',
    'seat': f'--seat-capture {SEAT} --at-seq 3244 --wait-frames 30',
    'fig5a': '--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera follow --follow 1 '
             '--zoom 1.7 --paused --wait-frames 120',
    'fig5b': f'--seat-capture {SEAT} --at-seq 3244 --seat-play --wait-frames 120',
}
EGO_CLIPS = {
    'ego_clip': ('--frames tests/art_fixtures/art_thaw.thawrec --at-tick 6180 --camera ego --follow 1 '
                 '--clip-seconds 10', 300),
    'ego_work_clip': ('--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera ego '
                      '--follow 0 --clip-seconds 10', 300),
}
EGO_STILLS = {
    'ego_repel': '--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera ego --follow 1 '
                 '--paused --wait-frames 120',
    'ego_fauna': '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera ego --follow 0 '
                 '--paused --wait-frames 60',
    'ego_seat': f'--seat-capture {SEAT} --at-seq 3244 --camera ego --wait-frames 60',
    'ego_dataset': f'--seat-capture {SEAT} --at-tick 400 --camera ego --world-only --wait-frames 60',
    'ego_arc': '--frames tests/art_fixtures/art_fog.thawrec --at-tick 3250 --camera ego --follow 1 '
               '--ego-at 0.2564,0.6397,-5.7,6 --paused --wait-frames 60',
}


def expected_viewer(out, clips, stills):
    calls = []
    for name, (view, _) in clips.items():
        for side in 'ab':
            calls.append([*view.split(), '--screenshot-size', '1280x720', '--wait-frames', '20',
                          '--clip-fps', '30', '--clip', f'{out}/{name}_{side}.rgba'])
    for name, view in stills.items():
        for take in '123':
            calls.append([*view.split(), '--screenshot-size', '1920x1080', '--screenshot',
                          f'{out}/{name}_{take}.png'])
    return calls


def expected_python(out, clips, stills, px='16', levels='8'):
    script = str(ROOT / 'tools/viewer/capture_pixels.py')
    calls = [[script, 'clip', '--width', '1280', '--height', '720', '--frames', str(frames),
              '--tolerance-px', px, '--level-tolerance', levels, f'{out}/{n}_a.rgba', f'{out}/{n}_b.rgba']
             for n, (_, frames) in clips.items()]
    calls += [[script, 'still', '--width', '1920', '--height', '1080', '--tolerance-bytes', px,
               *(f'{out}/{n}_{t}.png' for t in '123')] for n in stills]
    return calls


@pytest.mark.parametrize('camera', [None, 'ego', 'all'])  # None is the iso default
def test_determinism_check_sets(determinism, tmp_path, camera):
    go, python = determinism
    out = tmp_path / 'out'
    result, viewer, pixels = go(out, **({'CAMERA': camera} if camera else {}))
    assert result.returncode == 0, result.stderr
    clips = {**(ISO_CLIPS if camera != 'ego' else {}), **(EGO_CLIPS if camera in ('ego', 'all') else {})}
    stills = {**(ISO_STILLS if camera != 'ego' else {}), **(EGO_STILLS if camera in ('ego', 'all') else {})}
    assert [c['args'] for c in viewer] == expected_viewer(out, clips, stills)
    assert [c['args'] for c in pixels] == expected_python(out, clips, stills)
    assert {c['cwd'] for c in viewer + pixels} == {str(VIEWER_DIR)}
    assert {c['python'] for c in viewer} == {str(python)}
    assert 'viewer output' in (out / 'full_2.log' if camera != 'ego' else out / 'ego_seat_2.log').read_text()
    assert result.stdout.count('compared ') == len(clips) + len(stills)


def test_determinism_check_tolerances_and_failures(determinism, tmp_path):
    go, _ = determinism
    out = tmp_path / 'out'
    result, _, pixels = go(out, TOLERANCE_PX='3', LEVEL_TOLERANCE='2', FAKE_PIX_FAIL='seat')
    assert result.returncode == 1
    assert len(pixels) == 5
    assert pixels[0]['args'][8:12] == ['--tolerance-px', '3', '--level-tolerance', '2']
    assert pixels[1]['args'][6:8] == ['--tolerance-bytes', '3']


def test_determinism_check_stops_when_the_viewer_fails(determinism, tmp_path):
    go, _ = determinism
    result, viewer, pixels = go(tmp_path / 'out', FAKE_VIEWER_FAIL='seat_2.png')
    assert result.returncode == 7
    assert viewer[-1]['args'][-1].endswith('seat_2.png') and pixels == []


def test_determinism_check_rejects_an_unknown_camera(determinism, tmp_path):
    go, _ = determinism
    result, viewer, _ = go(tmp_path / 'out', CAMERA='top')
    assert result.returncode == 2
    assert result.stderr.strip() == 'CAMERA must be iso, ego or all'
    assert viewer == []


def test_determinism_check_resolves_a_python_on_path(determinism, tmp_path):
    go, python = determinism
    result, viewer, _ = go(tmp_path / 'out', PYTHON='fakepy', FAKE_VIEWER_FAIL='clip_a')
    assert result.returncode == 7
    assert [c['python'] for c in viewer] == [str(python)]


def test_determinism_check_needs_python(determinism, tmp_path):
    go, _ = determinism
    result, viewer, _ = go(tmp_path / 'out', PYTHON=str(tmp_path / 'nope'))
    assert result.returncode == 2
    assert result.stderr.strip() == (f'Python not found: {tmp_path}/nope '
                                     '(set PYTHON to the repository virtual environment)')
    assert viewer == []


def test_determinism_check_defaults_to_a_temporary_directory(determinism):
    go, _ = determinism
    result, viewer, _ = go(FAKE_VIEWER_FAIL='clip_a')
    assert result.returncode == 7
    assert Path(viewer[0]['args'][-1]).parent.is_dir()


# gallery_still_check

SEAT_STATES = 'idle targeting composer alert details title pause settings debrief_win debrief_loss'.split()
REPLAY_STATES = 'replay title pause settings debrief'.split()


@pytest.fixture
def gallery(tmp_path):
    log = tmp_path / 'calls.jsonl'
    viewer = tmp_path / 'viewer'
    viewer.write_text(f'''#!{sys.executable}
import json, os, sys
from pathlib import Path
from PIL import Image
args = sys.argv[1:]
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'args': args, 'cwd': os.getcwd(),
        'env': {{k: os.environ.get(k) for k in ('THAW_GALLERY_HUD_ONLY', 'THAW_GALLERY_FRAMES')}}}}) + '\\n')
print('viewer output')
frames = os.environ.get('THAW_GALLERY_FRAMES')
long = '72' in args or frames == '97'
def image(rel):
    img = Image.new('RGB', (8, 4), (20, 20, 20))
    diff = os.environ.get('FAKE_DIFF', '')
    if long and diff.startswith(rel + ':'):
        for x in range(int(diff.split(':')[1])):
            img.putpixel((x % 8, x // 8), (200, 0, 0))
    return img
if '--ui-gallery' in args:
    root = Path(args[args.index('--ui-gallery') + 1]); gal = root.name
    root.mkdir(parents=True, exist_ok=True)
    states = {SEAT_STATES!r} if gal == 'seat' else {REPLAY_STATES!r}
    for state in states:
        for width in (1920, 900):
            rel = f'{{gal}}/{{state}}_{{width}}'
            if os.environ.get('FAKE_SKIP') == rel and long:
                continue
            image(rel).save(root / f'{{state}}_{{width}}.png')
    actor = ('idle', 'targeting', 'alert') if gal == 'seat' else ('replay',)
    moved = os.environ.get('FAKE_MOVE') == gal and long
    rows = [[f'{{s}}_{{w}}', [100.0 + (3 if moved and s == actor[0] and w == 1920 else 0), 50.0]]
            for s in actor for w in (1920, 900)]
    (root / 'actor_clear.json').write_text(json.dumps({{'actor_at': rows}}))
else:
    shot = Path(args[args.index('--screenshot') + 1])
    image('shot/' + shot.stem).save(shot)
if os.environ.get('FAKE_VIEWER_FAIL') and os.environ['FAKE_VIEWER_FAIL'] in ' '.join(args):
    sys.exit(5)
''')
    viewer.chmod(0o755)
    env = dict(os.environ, PYTHON=sys.executable)
    for key in ('TOLERANCE_PX', 'FAKE_DIFF', 'FAKE_SKIP', 'FAKE_MOVE', 'FAKE_VIEWER_FAIL'):
        env.pop(key, None)

    def go(out, **extra):
        result = run('gallery_still_check', viewer, out, env=dict(env, **extra))
        return result, entries(log)
    return go


def test_gallery_still_check_passes_and_shoots_both_waits(gallery, tmp_path):
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'stale.png').touch()
    result, calls = gallery(out)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == '33 shots compared\n'
    assert not (out / 'stale.png').exists()
    seat = ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244']
    follow = ['--frames', 'tests/art_fixtures/art_fauna.thawrec', '--at-tick', '2000', '--camera',
              'follow', '--follow', '0', '--zoom', '2.3']
    expected = []
    for wait, frames, still in (('short', '40', '30'), ('long', '97', '72')):
        d = f'{out}/{wait}'
        expected += [
            ([*seat, '--seat-play', '--ui-gallery', f'{d}/seat'], {'THAW_GALLERY_HUD_ONLY': '1', 'THAW_GALLERY_FRAMES': frames}),
            ([*follow, '--ui-gallery', f'{d}/replay'], {'THAW_GALLERY_HUD_ONLY': '1', 'THAW_GALLERY_FRAMES': frames}),
            ([*seat, '--screenshot-size', '1920x1080', '--wait-frames', still, '--screenshot', f'{d}/shot/seat_watch.png'], None),
            ([*seat, '--seat-play', '--screenshot-size', '1920x1080', '--wait-frames', still, '--screenshot', f'{d}/shot/seat_play.png'], None),
            ([*follow, '--screenshot-size', '1920x1080', '--wait-frames', still, '--screenshot', f'{d}/shot/follow.png'], None)]
    assert [c['args'] for c in calls] == [args for args, _ in expected]
    for call, (_, env) in zip(calls, expected):
        if env:
            assert call['env'] == env
        else:
            assert call['env'] == {'THAW_GALLERY_HUD_ONLY': None, 'THAW_GALLERY_FRAMES': None}
    assert {c['cwd'] for c in calls} == {str(VIEWER_DIR)}
    assert 'viewer output' in (out / 'long/shot/follow.log').read_text()
    assert 'viewer output' in (out / 'short/seat.log').read_text()


@pytest.mark.parametrize('setting,code,line', [
    (dict(FAKE_DIFF='shot/follow:12'), 0, None),
    (dict(FAKE_DIFF='shot/follow:17'), 1, 'shot/follow.png: 17 pixels differ in (0, 0, 8, 3)'),
    (dict(FAKE_DIFF='shot/follow:17', TOLERANCE_PX='20'), 0, None),
    (dict(FAKE_DIFF='seat/pause_900:1'), 1, 'seat/pause_900.png: 1 pixels differ in (0, 0, 1, 1)'),
    (dict(FAKE_SKIP='replay/title_900'), 1, "long: missing ['replay/title_900.png']; unexpected []"),
    (dict(FAKE_MOVE='seat'), 1,
     'seat/idle_1920: the scientist moved from [100.0, 50.0] to [103.0, 50.0] between waits'),
])
def test_gallery_still_check_names_what_differs(gallery, tmp_path, setting, code, line):
    result, _ = gallery(tmp_path / 'out', **setting)
    assert result.returncode == code, result.stdout
    lines = result.stdout.splitlines()
    assert lines[0] == '33 shots compared'
    assert lines[1:] == ([line] if line else [])


def test_gallery_still_check_stops_when_the_viewer_fails(gallery, tmp_path):
    result, calls = gallery(tmp_path / 'out', FAKE_VIEWER_FAIL='seat_play.png')
    assert result.returncode == 5
    assert len(calls) == 4 and 'shots compared' not in result.stdout


# ego_review

POSITIONS = {
    'seat250': (f'--seat-capture {SEAT} --at-tick 250 --seat-play', f'--seat-capture {SEAT} --at-tick 250 --world-only'),
    'seat1180': (f'--seat-capture {SEAT} --at-tick 1180 --seat-play', f'--seat-capture {SEAT} --at-tick 1180 --world-only'),
    'seat1900': (f'--seat-capture {SEAT} --at-tick 1900 --seat-play', f'--seat-capture {SEAT} --at-tick 1900 --world-only'),
    'seat3250': (f'--seat-capture {SEAT} --at-tick 3250 --seat-play', f'--seat-capture {SEAT} --at-tick 3250 --world-only'),
    'fauna0': ('--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused',
               '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused --world-only'),
    'pacing1': ('--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused',
                '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused --world-only'),
}


@pytest.fixture
def ego_review(tmp_path):
    log = tmp_path / 'calls.jsonl'
    viewer = tmp_path / 'viewer'
    viewer.write_text(f'''#!{sys.executable}
import json, os, sys
from pathlib import Path
from PIL import Image
args = sys.argv[1:]
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'args': args, 'cwd': os.getcwd(), 'look': os.environ.get('THAW_LOOK_FILE')}}) + '\\n')
shot = Path(args[args.index('--screenshot') + 1])
fail = os.environ.get('FAKE_FAIL', '')
if fail.startswith('exit:') and fail[5:] in shot.name:
    sys.exit(4)
if not (fail.startswith('missing:') and fail[8:] in shot.name):
    w, h = map(int, args[args.index('--screenshot-size') + 1].split('x'))
    Image.new('RGB', (w // 40, h // 40), (40, 60, 80)).save(shot)
''')
    viewer.chmod(0o755)
    env = dict(os.environ, PYTHON=sys.executable)
    for key in ('FULL', 'LOW_SUN', 'JOBS', 'FAKE_FAIL'):
        env.pop(key, None)

    def go(*args, **extra):
        result = run('ego_review', *args, env=dict(env, **extra))
        return result, entries(log)
    return go, viewer


def test_ego_review_renders_every_position_sun_size_and_kind(ego_review, tmp_path):
    go, viewer = ego_review
    out = tmp_path / 'out'
    override = tmp_path / 'assets'
    override.mkdir()
    result, calls = go(viewer, out, override, JOBS='8', LOW_SUN='12')
    assert result.returncode == 0, result.stderr
    expected = []
    for name, (live, captured) in POSITIONS.items():
        for sun in ('stock', 'low'):
            for size in ('1920x1080', '640x480'):
                for kind, view in (('live', live), ('captured', captured)):
                    shot = f'{out}/{name}_{kind}_{sun}_{size}.png'
                    expected.append(([*view.split(), '--asset-override', str(override), '--camera', 'ego',
                                      '--screenshot', shot, '--screenshot-size', size, '--wait-frames', '60'],
                                     f'{out}/look_low_sun.ron' if sun == 'low' else None))
    assert sorted((c['args'], c['look']) for c in calls) == sorted(expected)
    assert {c['cwd'] for c in calls} == {str(VIEWER_DIR)}
    look = (out / 'look_low_sun.ron').read_text()
    stock = (VIEWER_DIR / 'assets/look.ron').read_text()
    assert 'elevation_deg: 12.0' in look and look != stock
    assert len(look.splitlines()) == len(stock.splitlines())
    assert result.stdout.splitlines() == [
        'sheet_stock_1920x1080.png: 12 frames', 'sheet_low_1920x1080.png: 12 frames',
        'sheet_stock_640x480.png: 12 frames', 'sheet_low_640x480.png: 12 frames',
        f'rendered 48 frames into {out}']
    from PIL import Image
    assert Image.open(out / 'sheet_low_1920x1080.png').size == (2560, 3 * (360 + 18))
    assert Image.open(out / 'sheet_stock_640x480.png').size == (2560, 3 * (480 + 18))


def test_ego_review_full_size(ego_review, tmp_path):
    go, viewer = ego_review
    result, calls = go(viewer, tmp_path / 'out', FULL='1280x720', JOBS='8')
    assert result.returncode == 0
    assert all('--asset-override' not in c['args'] for c in calls)
    assert {c['args'][c['args'].index('--screenshot-size') + 1] for c in calls} == {'1280x720', '640x480'}
    assert result.stdout.splitlines()[0] == 'sheet_stock_1280x720.png: 12 frames'


@pytest.mark.parametrize('failure,message', [('exit:', 'render failed'), ('missing:', 'missing capture')])
def test_ego_review_stops_after_the_batch_with_a_failed_render(ego_review, tmp_path, failure, message):
    go, viewer = ego_review
    out = tmp_path / 'out'
    result, calls = go(viewer, out, FAKE_FAIL=failure + 'seat1180_live_low_640x480', JOBS='3')
    assert result.returncode == 1
    shot = f'{out}/seat1180_live_low_640x480.png'
    assert result.stderr.strip() == f'{message}: {shot} (see {out}/seat1180_live_low_640x480.log)'
    # Batches of three: the failing render is the 15th, so its batch ends at 15.
    assert len(calls) == 15
    assert 'rendered' not in result.stdout


@pytest.mark.parametrize('setting,message', [
    (dict(JOBS='0'), 'JOBS must be a positive integer'),
    (dict(JOBS='two'), 'JOBS must be a positive integer'),
    (dict(PYTHON='/nonexistent/python'), 'repository Python unavailable: /nonexistent/python'),
])
def test_ego_review_validates_its_environment(ego_review, tmp_path, setting, message):
    go, viewer = ego_review
    result, calls = go(viewer, tmp_path / 'out', **setting)
    assert result.returncode == 2
    assert result.stderr.strip() == message
    assert calls == []


@pytest.mark.parametrize('args', [[], ['bin'], ['a', 'b', 'c', 'd']])
def test_ego_review_usage(ego_review, args):
    go, _ = ego_review
    result, calls = go(*args)
    assert result.returncode == 2
    assert 'usage:' in result.stderr and 'BIN OUTDIR [ASSET_OVERRIDE_DIR]' in result.stderr

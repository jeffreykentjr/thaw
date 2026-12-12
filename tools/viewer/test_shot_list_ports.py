"""Pin the viewer shot-list tools: the commands they run, their output and exit codes.

A fake thaw-viewer logs each invocation (arguments and working directory) and
writes the screenshot it is asked for. Nothing here renders.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import textwrap

import pytest

ROOT = Path(__file__).resolve().parents[2]
VIEWER_DIR = ROOT / 'thaw-viewer'
SESSION = VIEWER_DIR / 'tests/seat_fixtures/session_fog_r60.jsonl'
FIX = VIEWER_DIR / 'tests/art_fixtures'

# The implementation under test: name -> (repo path, interpreter).
TOOLS = {
    'seat_shots': ('tools/viewer/seat_shots.py', 'python'),
    'seat_input_shots': ('tools/viewer/seat_input_shots.py', 'python'),
    'board_shots': ('tools/seat/board_shots.py', 'python'),
    'scene_review': ('tools/viewer/scene_review.py', 'python'),
    'ego_toggle_check': ('tools/viewer/ego_toggle_check.py', 'python'),
    'art_shots': ('tools/viewer/art_shots.py', 'python'),
    'asset_review': ('tools/viewer/asset_review.py', 'python'),
    'check_viewer': ('tools/viewer/check_viewer.py', 'python'),
    'motion_check': ('tools/viewer/motion_check.py', 'python'),
    'ego_void_check': ('tools/viewer/ego_void_check.py', 'python'),
}

VIEWER = '''#!{python}
import json, os, sys
args = sys.argv[1:]
with open(os.environ['FAKE_LOG'], 'a') as log:
    log.write(json.dumps({{'args': args, 'cwd': os.getcwd()}}) + '\\n')
print('viewer chatter'); print('viewer warning', file=sys.stderr)
if args == ['--help']:
    print('  --classic   the analysis look' if os.environ.get('FAKE_CLASSIC') else '  --art')
    sys.exit(0)
if '--at-tick' in args:
    print('capture tick: ' + os.environ.get('FAKE_TICK', args[args.index('--at-tick') + 1]))
shot = args[args.index('--screenshot') + 1]
fail = os.environ.get('FAKE_FAIL')
if fail and fail in os.path.basename(shot):
    sys.exit(3)
if os.environ.get('FAKE_IMAGE'):
    from PIL import Image
    image = Image.new('RGB', (8, 4), (10, 20, 30))
    if os.environ.get('FAKE_DIFFER') and '--seat-keys' in args:
        for x in range(3):
            image.putpixel((x, 1), (255, 0, 0))
    image.save(shot)
else:
    open(shot, 'w').write(' '.join(args[:-2]))
'''


@pytest.fixture
def viewer(tmp_path):
    log = tmp_path / 'calls.jsonl'
    path = tmp_path / 'fake-viewer'
    path.write_text(VIEWER.format(python=sys.executable))
    path.chmod(0o755)
    env = dict(os.environ, FAKE_LOG=str(log), PYTHON=sys.executable)
    for key in ('STAY', 'FAKE_FAIL', 'FAKE_TICK', 'FAKE_CLASSIC', 'FAKE_IMAGE', 'FAKE_DIFFER'):
        env.pop(key, None)

    def calls():
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    return path, env, calls


def run(name, *args, env):
    relative, kind = TOOLS[name]
    command = [sys.executable if kind == 'python' else kind, str(ROOT / relative)]
    return subprocess.run([*command, *map(str, args)], env=env, capture_output=True, text=True,
                          timeout=120)


def listed(stdout):
    return sorted(line for line in stdout.splitlines() if line.endswith('.png'))


def shots(calls):
    return [c for c in calls() if c['args'] != ['--help']]


# seat_shots

def test_seat_shots(viewer, tmp_path):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    result = run('seat_shots', binary, out, env=dict(env, FAKE_FAIL='running'))
    assert result.returncode == 0
    names = ['seat_follow_start_60', 'seat_follow_running_1500', 'seat_follow_your_turn_3273',
             'seat_full_map_fog_3273', 'seat_end_6225']
    assert 'FAILED: seat_follow_running_1500' in result.stdout.splitlines()
    assert listed(result.stdout) == sorted(f'{n}.png' for n in names if 'running' not in n)
    extra = [['--at-tick', '60'], ['--at-tick', '1500'], ['--at-seq', '3244'],
             ['--at-seq', '3244', '--camera', 'full'], []]
    assert [c['args'] for c in calls()] == [
        ['--seat-capture', str(SESSION), *e, '--screenshot', f'{out}/{n}.png']
        for n, e in zip(names, extra)]
    assert {c['cwd'] for c in calls()} == {str(VIEWER_DIR)}
    assert 'viewer chatter' not in result.stdout and 'viewer warning' not in result.stderr


# seat_input_shots

def test_seat_input_shots(viewer, tmp_path):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    result = run('seat_input_shots', binary, out, env=env)
    assert result.returncode == 0
    table = [('seat_input_action_bar_3273', [], ''),
             ('seat_input_move_target_3273', ['--camera', 'full'], 'm 3'),
             ('seat_input_hover_move_3273', [], 'hover=4'),
             ('seat_input_sent_3273', [], 'zone=4'),
             ('seat_input_context_3273', [], 'here'),
             ('seat_input_composer_3273', [], 'c tab tab tab tab text=vent_at_zone_3,_heavy'),
             ('seat_input_claim_3273', [], 'c right'),
             ('seat_input_queue_3273', ['--camera', 'full'], 'zone=4 shift+zone=0'),
             ('seat_input_log_3273', [], 'zone=4 shift+zone=0 h'),
             ('seat_input_wait_ticks_3273', [], 't bksp bksp bksp 4 0')]
    assert [c['args'] for c in calls()] == [
        ['--seat-capture', str(SESSION), '--at-seq', '3244', *extra, '--seat-play',
         '--seat-keys', steps, '--screenshot', f'{out}/{name}.png'] for name, extra, steps in table]
    assert listed(result.stdout) == sorted(f'{n}.png' for n, _, _ in table)
    assert {c['cwd'] for c in calls()} == {str(VIEWER_DIR)}


# board_shots

def test_board_shots(viewer, tmp_path):
    binary, env, calls = viewer
    capture = tmp_path / 'seat_capture.jsonl'
    turns = {3: 30, 5: 50, 11: 110, 285: 2850, 287: 2870}
    capture.write_text(''.join(json.dumps(m) + '\n' for m in [
        {'type': 'obs', 'tick': 3, 'seq': 1}, *({'type': 'turn', 'tick': t, 'seq': s}
                                               for t, s in turns.items()),
        {'type': 'turn', 'tick': 3, 'seq': 999}]))
    out = tmp_path / 'out'
    result = run('board_shots', binary, capture, out, env=dict(env, FAKE_FAIL='give_sent'))
    assert result.returncode == 0
    table = [('board_keys_note_claim_share_t3', 3, ''), ('board_key_hover_share_t3', 3, 'hoverkey=share'),
             ('board_claim_picker_t3', 3, '/'), ('board_share_picker_t3', 3, ';'),
             ('board_note_card_t3', 3, 'n text=ore_at_the_ridge,_two_loads'),
             ('board_note_sent_t3', 3, 'n text=ore_at_the_ridge enter'),
             ('board_release_picker_t5', 5, '\\'), ('board_give_picker_t11', 11, 'u'),
             ('board_give_sent_t11', 11, 'u 1'), ('board_keys_store_t285', 285, ''),
             ('board_store_sent_t285', 285, 's'), ('board_keys_take_t287', 287, ''),
             ('board_actions_here_t287', 287, 'here')]
    assert [c['args'] for c in calls()] == [
        ['--seat-capture', str(capture), '--at-seq', str(turns[tick]), '--seat-play',
         '--seat-keys', steps, '--screenshot', f'{out}/{name}.png'] for name, tick, steps in table]
    assert result.stdout.splitlines()[0] == 'FAILED: board_give_sent_t11'
    assert listed(result.stdout) == sorted(f'{n}.png' for n, _, _ in table if n != 'board_give_sent_t11')


def test_board_shots_stop_when_a_turn_is_missing(viewer, tmp_path):
    binary, env, calls = viewer
    capture = tmp_path / 'seat_capture.jsonl'
    capture.write_text(json.dumps({'type': 'turn', 'tick': 3, 'seq': 30}) + '\n')
    result = run('board_shots', binary, capture, tmp_path / 'out', env=env)
    assert result.returncode != 0
    assert 'no turn opens at tick 5' in result.stderr
    assert len(calls()) == 6


# scene_review

def test_scene_review_captures_and_hashes(viewer, tmp_path):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    override = tmp_path / 'assets'
    override.mkdir()
    result = run('scene_review', binary, out, override, env=env)
    assert result.returncode == 0, result.stderr
    common = ['--asset-override', str(override), '--screenshot-size', '1920x1080', '--wait-frames', '120']
    rec = 'tests/art_fixtures/art_fauna.thawrec'
    seat = 'tests/seat_fixtures/session_fog_r60.jsonl'
    assert [c['args'] for c in calls()] == [
        ['--frames', rec, '--at-tick', '2000', '--camera', 'full', '--paused', *common,
         '--screenshot', f'{out}/full.png'],
        ['--frames', rec, '--at-tick', '2000', '--camera', 'follow', '--follow', '0', '--zoom', '2.3',
         '--paused', *common, '--screenshot', f'{out}/follow_s0.png'],
        ['--seat-capture', seat, '--at-seq', '1040', *common, '--screenshot', f'{out}/seat_1040.png'],
        ['--seat-capture', seat, '--at-seq', '3244', *common, '--screenshot', f'{out}/seat_3244.png']]
    assert {c['cwd'] for c in calls()} == {str(VIEWER_DIR)}
    names = ['follow_s0', 'full', 'seat_1040', 'seat_3244']
    assert result.stdout.splitlines() == [
        f'{hashlib.sha256((out / f"{n}.png").read_bytes()).hexdigest()}  {out}/{n}.png' for n in names]
    assert 'viewer chatter' in (out / 'full.log').read_text()
    assert 'viewer warning' in (out / 'full.log').read_text()


def test_scene_review_without_override(viewer, tmp_path):
    binary, env, calls = viewer
    run('scene_review', binary, tmp_path / 'out', env=env)
    assert all('--asset-override' not in c['args'] for c in calls())


def test_scene_review_rejects_a_wrong_replay_tick(viewer, tmp_path):
    binary, env, calls = viewer
    result = run('scene_review', binary, tmp_path / 'out', env=dict(env, FAKE_TICK='1999'))
    assert result.returncode == 1
    assert result.stderr.strip() == f'unexpected replay tick in {tmp_path}/out/full.log'
    assert len(calls()) == 2


@pytest.mark.parametrize('args', [[], ['only-bin'], ['a', 'b', 'c', 'd']])
def test_scene_review_usage(viewer, args):
    _, env, calls = viewer
    result = run('scene_review', *args, env=env)
    assert result.returncode == 2
    assert 'usage:' in result.stderr and 'BIN OUTDIR [ASSET_OVERRIDE_DIR]' in result.stderr
    assert calls() == []


def test_scene_review_stops_on_a_failed_capture(viewer, tmp_path):
    binary, env, calls = viewer
    result = run('scene_review', binary, tmp_path / 'out', env=dict(env, FAKE_FAIL='follow_s0'))
    assert result.returncode == 3
    assert len(calls()) == 2


# ego_toggle_check

@pytest.mark.parametrize('stay', [None, '3'])
def test_ego_toggle_check_passes_on_identical_frames(viewer, tmp_path, stay):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    env = dict(env, FAKE_IMAGE='1')
    if stay:
        env['STAY'] = stay
    result = run('ego_toggle_check', binary, out, env=env)
    assert result.returncode == 0, result.stderr
    assert result.stdout == 'EGO_TOGGLE_OK: the toggled frame is byte-identical to the direct one\n'
    base = ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244',
            '--seat-play', '--world-only', '--wait-frames', '90', '--screenshot-size', '1280x720']
    idle = 'idle ' * int(stay or 20)
    assert [c['args'] for c in calls()] == [
        [*base, '--screenshot', f'{out}/direct.png'],
        [*base, '--seat-keys', f'view {idle}view', '--screenshot', f'{out}/toggled.png']]
    assert {c['cwd'] for c in calls()} == {str(VIEWER_DIR)}
    assert (out / 'direct.log').exists() and (out / 'toggled.log').exists()


def test_ego_toggle_check_fails_and_counts_differing_pixels(viewer, tmp_path):
    binary, env, calls = viewer
    result = run('ego_toggle_check', binary, tmp_path / 'o', env=dict(env, FAKE_IMAGE='1', FAKE_DIFFER='1'))
    assert result.returncode == 1
    assert result.stdout == 'EGO_TOGGLE_DIFFERS: 3 px of 32\n'


def test_ego_toggle_check_defaults_to_a_temporary_directory(viewer):
    binary, env, calls = viewer
    result = run('ego_toggle_check', binary, env=dict(env, FAKE_IMAGE='1'))
    assert result.returncode == 0
    shot = Path(calls()[0]['args'][-1])
    assert shot.name == 'direct.png' and shot.exists()


# art_shots

ART = [('sample_1800', ['--at-tick', '1800']),
       ('fauna_2000', ['--frames', f'{FIX}/art_fauna.thawrec', '--at-tick', '2000']),
       ('fauna_markers_2000', ['--frames', f'{FIX}/art_fauna.thawrec', '--at-tick', '2000',
                               '--markers', 'world,fauna'])]


@pytest.mark.parametrize('themes,classic_flag', [
    ('both', True), ('both', False), ('classic', True), ('art', True), (None, True)])
def test_art_shots_themes(viewer, tmp_path, themes, classic_flag):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    if classic_flag:
        env = dict(env, FAKE_CLASSIC='1')
    args = [binary, out] + ([themes] if themes else [])
    result = run('art_shots', *args, env=dict(env, FAKE_FAIL='repel_500_art'))
    assert result.returncode == 0
    assert calls()[0]['args'] == ['--help']
    taken = shots(calls)
    order = {'both': ['classic', 'art'], None: ['classic', 'art'], 'classic': ['classic'], 'art': ['art']}
    order = order[themes]
    assert len(taken) == 13 * len(order)
    for index, theme in enumerate(order):
        block = taken[13 * index:13 * (index + 1)]
        flag = (['--art'] if theme == 'art' else ['--classic'] if classic_flag else [])
        for (name, extra), call in zip(ART, block):
            assert call['args'] == [*extra, *flag, '--screenshot', f'{out}/{name}_{theme}.png']
        assert block[-1]['args'][-1] == f'{out}/repel_1310_{theme}.png'
    assert {c['cwd'] for c in taken} == {str(VIEWER_DIR)}
    failed = [line for line in result.stdout.splitlines() if line.startswith('FAILED')]
    assert failed == (['FAILED: repel_500 (art)'] if 'art' in order else [])
    assert len(listed(result.stdout)) == 13 * len(order) - len(failed)


def test_art_shots_rejects_an_unknown_theme(viewer, tmp_path):
    binary, env, calls = viewer
    result = run('art_shots', binary, tmp_path / 'o', 'neon', env=env)
    assert result.returncode == 2
    assert result.stderr.strip().endswith('themes: classic, art or both')
    assert shots(calls) == []


def test_art_shots_compare(tmp_path, viewer):
    _, env, _ = viewer
    a, b = tmp_path / 'a', tmp_path / 'b'
    a.mkdir(); b.mkdir()
    for name, left, right in [('x.png', 'same', 'same'), ('y.png', 'one', 'two'),
                              ('z.png', 'only-a', None), ('w.txt', 'p', 'q')]:
        (a / name).write_text(left)
        if right is not None:
            (b / name).write_text(right)
    result = run('art_shots', '--compare', a, b, env=env)
    assert (result.returncode, result.stdout) == (1, 'DIFFERS: y.png\ncompared 2 shots\n')
    (b / 'y.png').write_text('one')
    result = run('art_shots', '--compare', a, b, env=env)
    assert (result.returncode, result.stdout) == (0, 'compared 2 shots\n')


# asset_review

def test_asset_review_takes_three_captures_in_parallel(viewer, tmp_path):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'seat.png').write_text('stale')
    result = run('asset_review', binary, out, env=env)
    assert (result.returncode, result.stdout, result.stderr) == (0, '', '')
    common = ['--screenshot-size', '900x740', '--wait-frames', '90']
    replay = ['--frames', 'tests/art_fixtures/art_fauna.thawrec', '--at-tick', '2000', '--paused']
    assert sorted(c['args'] for c in calls()) == sorted([
        [*replay, '--camera', 'full', *common, '--screenshot', f'{out}/full.png'],
        [*replay, '--camera', 'follow', '--follow', '0', '--zoom', '2.3', *common,
         '--screenshot', f'{out}/follow.png'],
        ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244', *common,
         '--screenshot', f'{out}/seat.png']])
    assert {c['cwd'] for c in calls()} == {str(VIEWER_DIR)}
    assert (out / 'seat.png').read_text() != 'stale'
    assert 'viewer chatter' in (out / 'follow.log').read_text()


def test_asset_review_reports_failed_and_missing_captures(viewer, tmp_path):
    binary, env, calls = viewer
    out = tmp_path / 'out'
    result = run('asset_review', binary, out, env=dict(env, FAKE_FAIL='follow'))
    assert result.returncode == 1
    assert result.stderr.splitlines() == [f'missing capture: follow (see {out}/follow.log)',
                                          f'asset review capture failed; inspect {out}/*.log']
    assert len(calls()) == 3


@pytest.mark.parametrize('args', [[], ['only-bin'], ['a', 'b', 'c', 'd']])
def test_asset_review_usage(viewer, args):
    _, env, calls = viewer
    result = run('asset_review', *args, env=env)
    assert result.returncode == 2
    assert 'usage:' in result.stderr and 'BIN OUTDIR [ASSET_OVERRIDE_DIR]' in result.stderr
    assert calls() == []


# check_viewer

CARGO = '''#!{python}
import json, os, sys
args = sys.argv[1:]
with open(os.environ['FAKE_LOG'], 'a') as log:
    log.write(json.dumps({{'args': args, 'cwd': os.getcwd()}}) + '\\n')
if args[0] == 'test':
    print('running 3 tests'); print('test result: ok. 3 passed; 0 failed')
    print('noise', file=sys.stderr); print('test result: ok. 1 passed; 0 failed')
fail = os.environ.get('FAKE_CARGO_FAIL', '')
if fail and fail == ' '.join(args):
    sys.exit(101 if args[0] == 'test' else 9)
'''

CHILD = '''#!/usr/bin/env bash
echo "args $*"
echo "{keep}"
echo noise
exit ${{{fail}:-0}}
'''


@pytest.fixture
def gate(tmp_path):
    tree = tmp_path / 'tree'
    relative = TOOLS['check_viewer'][0]
    (tree / relative).parent.mkdir(parents=True)
    import shutil
    shutil.copy2(ROOT / relative, tree / relative)
    (tree / 'thaw-viewer').mkdir()
    for name, keep, fail in (('ego_void_check', 'checked 4 frames EGO_VOID_OK', 'FAKE_VOID_FAIL'),
                             ('motion_check', 'frames, ticks 12 MOTION_OK', 'FAKE_MOTION_FAIL')):
        for suffix in ('.sh', '.py'):
            child = tree / 'tools/viewer' / f'{name}{suffix}'
            # Fake children under both names; the gate calls one of them directly.
            if not child.exists():
                child.write_text(CHILD.format(keep=keep, fail=fail))
                child.chmod(0o755)
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    (bindir / 'cargo').write_text(CARGO.format(python=sys.executable))
    (bindir / 'cargo').chmod(0o755)
    log = tmp_path / 'cargo.jsonl'
    env = dict(os.environ, FAKE_LOG=str(log), PATH=f'{bindir}:{os.environ["PATH"]}')
    for key in ('THAW_EGO_VOID_CHECK', 'THAW_MOTION_CHECK', 'FAKE_CARGO_FAIL'):
        env.pop(key, None)

    def go(**extra):
        kind = TOOLS['check_viewer'][1]
        result = subprocess.run([sys.executable if kind == 'python' else kind, str(tree / relative)],
                                env=dict(env, **extra), capture_output=True, text=True, timeout=60)
        cargo = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, cargo
    return tree, go


GATE = [['fmt', '--check'], ['clippy', '-q', '--', '-D', 'warnings'],
        ['clippy', '-q', '--target', 'wasm32-unknown-unknown', '--', '-D', 'warnings'],
        ['test', '-q']]


def test_check_viewer_passes(gate):
    tree, go = gate
    result, cargo = go()
    assert result.returncode == 0
    assert result.stdout.splitlines() == ['test result: ok. 3 passed; 0 failed',
                                          'test result: ok. 1 passed; 0 failed', 'GATE_OK']
    assert [c['args'] for c in cargo] == GATE
    assert {c['cwd'] for c in cargo} == {str(tree / 'thaw-viewer')}


def test_check_viewer_prints_the_whole_test_log_on_failure(gate):
    _, go = gate
    result, cargo = go(FAKE_CARGO_FAIL='test -q')
    assert result.returncode == 1
    assert 'running 3 tests' in result.stdout and 'noise' in result.stdout
    assert 'GATE_OK' not in result.stdout


@pytest.mark.parametrize('step', [0, 1, 2])
def test_check_viewer_stops_at_the_first_failing_lint(gate, step):
    _, go = gate
    result, cargo = go(FAKE_CARGO_FAIL=' '.join(GATE[step]))
    assert result.returncode == 9
    assert [c['args'] for c in cargo] == GATE[:step + 1]
    assert 'GATE_OK' not in result.stdout


def test_check_viewer_runs_the_optional_render_checks(gate):
    _, go = gate
    result, _ = go(THAW_EGO_VOID_CHECK='/bin/void', THAW_MOTION_CHECK='/bin/motion')
    assert result.returncode == 0
    assert result.stdout.splitlines()[2:] == ['checked 4 frames EGO_VOID_OK',
                                              'frames, ticks 12 MOTION_OK', 'GATE_OK']


@pytest.mark.parametrize('variable,failing', [('THAW_EGO_VOID_CHECK', 'FAKE_VOID_FAIL'),
                                              ('THAW_MOTION_CHECK', 'FAKE_MOTION_FAIL')])
def test_check_viewer_prints_a_failed_render_check_log(gate, variable, failing):
    _, go = gate
    result, _ = go(**{variable: '/bin/viewer', failing: '4'})
    assert result.returncode == 1
    assert 'args /bin/viewer' in result.stdout and 'noise' in result.stdout
    assert 'GATE_OK' not in result.stdout


# motion_check

CLIPS = [
    ('iso_follow', 'tests/art_fixtures/art_fauna.thawrec 1870 follow 0 --zoom 2.3 15'),
    ('iso_work', 'tests/art_fixtures/art_pacing.thawrec 0 follow 0 --zoom 2.3 10'),
    ('ego_walk', 'tests/art_fixtures/art_thaw.thawrec 6180 ego 1 10'),
    ('ego_work', 'tests/art_fixtures/art_pacing.thawrec 0 ego 0 10'),
    ('ego_fauna', 'tests/art_fixtures/art_fauna.thawrec 2700 ego 1 10'),
]


def clip_args(spec):
    parts = spec.split()
    rec, tick, camera, follow = parts[:4]
    zoom = parts[4:6] if parts[4] == '--zoom' else []
    seconds = parts[-1]
    return ['--frames', rec, '--at-tick', tick, '--camera', camera, '--follow', follow, *zoom,
            '--clip-seconds', seconds, '--screenshot-size', '1280x720', '--wait-frames', '20',
            '--clip-fps', '30', '--clip', '/dev/null']


@pytest.fixture
def motion(tmp_path):
    log = tmp_path / 'calls.jsonl'
    viewer = tmp_path / 'viewer'
    viewer.write_text(f'''#!{sys.executable}
import json, os, sys, time
from pathlib import Path
args = sys.argv[1:]
live = Path({str(tmp_path / 'live')!r}); live.mkdir(exist_ok=True)
me = live / str(os.getpid()); me.touch()
running = len(list(live.iterdir()))
time.sleep(0.15)
me.unlink()
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'who': 'viewer', 'args': args, 'cwd': os.getcwd(), 'running': running}}) + '\\n')
print('motion frame for', args[1])
fail = os.environ.get('FAKE_FAIL')
sys.exit(3 if fail and fail in args[1] else 0)
''')
    viewer.chmod(0o755)
    python = tmp_path / 'python'
    python.write_text(f'''#!{sys.executable}
import json, os, sys
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'who': 'python', 'args': sys.argv[1:], 'cwd': os.getcwd()}}) + '\\n')
print('metrics report')
sys.exit(int(os.environ.get('FAKE_METRICS_RC', '0')))
''')
    python.chmod(0o755)
    env = dict(os.environ, PYTHON=str(python))
    for key in ('JOBS', 'UPDATE', 'FAKE_FAIL', 'FAKE_METRICS_RC'):
        env.pop(key, None)

    def go(*args, **extra):
        result = run('motion_check', viewer, *args, env=dict(env, **extra))
        entries = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, [e for e in entries if e['who'] == 'viewer'], [e for e in entries if e['who'] == 'python']
    return go, viewer


def test_motion_check_records_every_clip_then_checks_the_baseline(motion, tmp_path):
    go, _ = motion
    out = tmp_path / 'out'
    out.mkdir()
    (out / 'stale.failed').touch()
    result, clips, metrics = go(out)
    assert result.returncode == 0
    assert result.stdout == 'metrics report\n'
    assert [c['args'] for c in clips] == [clip_args(spec) for _, spec in CLIPS]
    assert {c['cwd'] for c in clips} == {str(VIEWER_DIR)}
    assert max(c['running'] for c in clips) == 1
    (check,) = metrics
    assert check['args'] == [str(ROOT / 'tools/viewer/motion_metrics.py'), '--check',
                             str(ROOT / 'tools/viewer/motion_baseline.json'), '--json',
                             f'{out}/motion.json', *(f'{out}/{n}.log' for n, _ in CLIPS)]
    assert not (out / 'stale.failed').exists()
    assert 'motion frame for' in (out / 'iso_work.log').read_text()


def test_motion_check_update_and_metric_failure(motion, tmp_path):
    go, _ = motion
    result, _, metrics = go(tmp_path / 'out', UPDATE='1', FAKE_METRICS_RC='1')
    assert result.returncode == 1
    assert metrics[0]['args'][3] == '--update'


def test_motion_check_runs_jobs_clips_at_once(motion, tmp_path):
    go, _ = motion
    result, clips, _ = go(tmp_path / 'out', JOBS='3')
    assert result.returncode == 0
    assert 2 <= max(c['running'] for c in clips) <= 3
    assert sorted(c['args'][1] for c in clips) == sorted(spec.split()[0] for _, spec in CLIPS)


def test_motion_check_names_failed_clips(motion, tmp_path):
    go, _ = motion
    result, clips, metrics = go(tmp_path / 'out', FAKE_FAIL='art_pacing')
    assert result.returncode == 1
    assert result.stdout.splitlines() == [
        f'clip failed: iso_work (see {tmp_path}/out/iso_work.log)',
        f'clip failed: ego_work (see {tmp_path}/out/ego_work.log)', 'MOTION_FAIL']
    assert len(clips) == 5 and metrics == []


def test_motion_check_needs_the_repository_python(motion, tmp_path):
    go, _ = motion
    result, clips, _ = go(tmp_path / 'out', PYTHON=str(tmp_path / 'missing-python'))
    assert result.returncode == 1
    assert result.stderr.strip() == f'Missing repository Python: {tmp_path}/missing-python'
    assert clips == []


def test_motion_check_defaults_to_a_temporary_directory(motion):
    go, _ = motion
    result, _, metrics = go()
    assert result.returncode == 0
    assert Path(metrics[0]['args'][-1]).parent.is_dir()


# ego_void_check

EYES = ['0.5,0.5', '0.3,0.3', '0.7,0.3', '0.3,0.7', '0.7,0.7', '0.5,0', '1,0.5', '0.5,1', '0,0.5',
        '0,0', '1,0', '0,1', '1,1']
HEADINGS = ['0', '45', '90', '135', '180', '225', '270', '315']
WORLDS = {'replay': ['--frames', 'tests/art_fixtures/art_thaw.thawrec', '--at-tick', '3000', '--paused'],
          'seat': ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-tick', '120']}


@pytest.fixture
def void(tmp_path):
    log = tmp_path / 'calls.jsonl'
    viewer = tmp_path / 'viewer'
    viewer.write_text(f'''#!{sys.executable}
import json, os, sys
from PIL import Image
args = sys.argv[1:]
with open({str(log)!r}, 'a') as stream:
    stream.write(json.dumps({{'args': args, 'cwd': os.getcwd()}}) + '\\n')
shot = args[args.index('--screenshot') + 1]
eye = args[args.index('--ego-at') + 1].rsplit(',', 1)[0]
image = Image.new('RGB', (96, 54), (90, 90, 90))
for y in range(16):
    for x in range(96):
        image.putpixel((x, y), (255, 0, 255))
probe = '--ego-void-probe' in args
if probe and eye == os.environ.get('FAKE_CLEAR'):
    image.putpixel((5, 40), (0, 255, 0)); image.putpixel((6, 40), (0, 255, 0))
if probe and eye == os.environ.get('FAKE_LOW_SKY'):
    image.putpixel((7, 30), (255, 0, 255))
if eye == os.environ.get('FAKE_CRASH'):
    sys.exit(2)
image.save(shot)
''')
    viewer.chmod(0o755)
    env = dict(os.environ, PYTHON=sys.executable, JOBS='16')
    for key in ('SHEET', 'HORIZON_MARGIN', 'FAKE_CLEAR', 'FAKE_LOW_SKY', 'FAKE_CRASH'):
        env.pop(key, None)

    def go(*args, **extra):
        result = run('ego_void_check', viewer, *args, env=dict(env, **extra))
        calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, calls
    return go


def test_ego_void_check_renders_every_eye_and_heading(void, tmp_path):
    out = tmp_path / 'out'
    result, calls = void(out)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines() == ['checked 208 frames', 'EGO_VOID_OK']
    expected = []
    for world, view in WORLDS.items():
        for eye in EYES:
            for heading in HEADINGS:
                shot = f"{out}/{world}_probe_{eye.replace(',', '_', 1)}_{heading}.png"
                expected.append([*view, '--camera', 'ego', '--ego-at', f'{eye},{heading}',
                                 '--ego-void-probe', '--world-only', '--screenshot', shot,
                                 '--screenshot-size', '960x540', '--wait-frames', '20'])
    assert sorted(c['args'] for c in calls) == sorted(expected)
    assert {c['cwd'] for c in calls} == {str(VIEWER_DIR)}
    assert (out / 'seat_probe_1_0.5_90.log').exists()


def test_ego_void_check_names_the_failing_frames(void, tmp_path):
    out = tmp_path / 'out'
    result, _ = void(out, FAKE_CLEAR='0,1', FAKE_LOW_SKY='0.5,0.5', FAKE_CRASH='1,1')
    assert result.returncode == 1
    lines = result.stdout.splitlines()
    crashed = sorted(line for line in lines if line.startswith('render failed: '))
    assert crashed == sorted(f'render failed: {out}/{w}_probe_1_1_{h}.png' for w in WORLDS for h in HEADINGS)
    rest = [line for line in lines if not line.startswith('render failed: ')]
    assert rest[0] == 'checked 192 frames'
    assert rest[1] == 'EGO_VOID_FAIL'
    problems = rest[2:]
    assert len(problems) == 32
    assert f'  replay_probe_0_1_0.png: 2 clear-color pixels' in problems
    assert f'  seat_probe_0.5_0.5_45.png: 1 sky pixels below the horizon (row 18, lowest 30)' in problems


def test_ego_void_check_horizon_margin(void, tmp_path):
    result, _ = void(tmp_path / 'out', FAKE_LOW_SKY='0.5,0.5', HORIZON_MARGIN='20')
    assert result.returncode == 0
    assert result.stdout.splitlines()[-1] == 'EGO_VOID_OK'


def test_ego_void_check_contact_sheets(void, tmp_path):
    out = tmp_path / 'out'
    result, calls = void(out, SHEET='1', JOBS='24')
    assert result.returncode == 0
    assert len(calls) == 416
    assert sum('--ego-void-probe' not in c['args'] for c in calls) == 208
    sheets = [line for line in result.stdout.splitlines() if line.startswith('sheet ')]
    assert len(sheets) == 7
    assert sheets[0] == (f'sheet {out}/sheet_00.png: replay at 0,0; replay at 0,0.5; '
                         'replay at 0,1; replay at 0.3,0.3')
    from PIL import Image
    assert Image.open(out / 'sheet_00.png').size == (2560, 720)
    assert Image.open(out / 'sheet_06.png').size == (2560, 360)
    assert result.stdout.splitlines()[-1] == 'EGO_VOID_OK'

"""Pin the observable behaviour of the local tools ported from shell.

Each tool runs as a subprocess in a scratch copy of its part of the tree, with
fake external commands (aws, trunk, cargo, blender, the viewer, the bridge and
the Python controllers) that log their arguments, working directory and the
environment that matters. Nothing here builds, renders or touches the network.
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import textwrap

import pytest

ROOT = Path(__file__).resolve().parents[1]

# The implementation under test for each tool: (repo path, interpreter).
TOOLS = {
    'archive': ('tools/archive_runs_s3.py', 'python'),
    'trunk_hook': ('thaw-viewer/trunk_post_build.py', 'python'),
    'wasm_size': ('tools/viewer/wasm_size.py', 'python'),
    'showcase': ('tools/viewer/promo/render_showcase.py', 'python'),
    'paper_shots': ('docs/reboot/paper_shots/make_shots.py', 'python'),
    'quickstart': ('scripts/quickstart.py', 'python'),
    'live_demo': ('tools/viewer/live_demo.py', 'python'),
}


def interpreter(name: str) -> str:
    kind = TOOLS[name][1]
    return sys.executable if kind == 'python' else kind


def place(root: Path, *names: str) -> dict[str, Path]:
    """Copy the named tools into a scratch tree at their repo paths."""
    placed = {}
    for name in names:
        relative = TOOLS[name][0]
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)
        placed[name] = target
    return placed


FAKE = '''#!{python}
import json, os, sys
NAME = {name!r}
with open(os.environ['FAKE_LOG'], 'a') as log:
    log.write(json.dumps({{'name': NAME, 'args': sys.argv[1:], 'cwd': os.getcwd(),
        'env': {{k: os.environ.get(k) for k in {env!r}}}}}) + '\\n')
{body}
'''


def fake(bindir: Path, name: str, body: str = '', env: tuple[str, ...] = ()) -> Path:
    bindir.mkdir(parents=True, exist_ok=True)
    path = bindir / name
    path.write_text(FAKE.format(python=sys.executable, name=name, env=list(env),
                                body=textwrap.dedent(body)))
    path.chmod(0o755)
    return path


def calls(log: Path, name: str | None = None) -> list[dict]:
    if not log.exists():
        return []
    entries = [json.loads(line) for line in log.read_text().splitlines()]
    return [e for e in entries if name is None or e['name'] == name]


@pytest.fixture
def sandbox(tmp_path):
    log = tmp_path / 'calls.jsonl'
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    env = dict(os.environ, FAKE_LOG=str(log), PATH=f'{bindir}:{os.environ["PATH"]}')
    for key in ('GITHUB_OUTPUT', 'THAW_RUNS_BUCKET', 'BUDGET_MB', 'NO_BUILD', 'THAW_BLENDER',
                'PYTHON', 'VIEWER', 'RECORD', 'SHOT', 'CONFIG', 'MODE', 'CONTROLLER'):
        env.pop(key, None)
    return tmp_path, bindir, log, env


def run(name, script, *args, env, cwd=None, timeout=60):
    return subprocess.run([interpreter(name), str(script), *map(str, args)], env=env,
                          cwd=cwd, capture_output=True, text=True, timeout=timeout)


# archive_runs_s3

@pytest.fixture
def checkout(sandbox):
    tmp_path, bindir, log, env = sandbox
    repo = tmp_path / 'checkout'
    runs = repo / 'rebuttal/runs/batch'
    runs.mkdir(parents=True)

    def git(*args):
        subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True)
    git('init', '-q')
    git('config', 'user.name', 'Archive test')
    git('config', 'user.email', 'archive@example.invalid')
    (repo / '.gitignore').write_text('*.log\n')
    (runs / 'summary.json').write_text('{}')
    git('add', '.')
    git('commit', '-qm', 'base')
    for relative in ('rebuttal/runs/batch/trace.jsonl', 'rebuttal/runs/batch/run.log',
                     'rebuttal/runs/batch/heuristic_a/metrics/m.bin',
                     'rebuttal/runs/batch/dp_b/metrics/m.bin',
                     'rebuttal/runs/batch/llm_c/metrics/m.bin',
                     'rebuttal/runs/batch/heuristic_a/trace.jsonl',
                     'elsewhere/untracked.txt'):
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(relative)
    fake(bindir, 'aws', body='''
        args = sys.argv[1:]
        if args[:2] == ['s3', 'sync']:
            src = args[2]
            files = sorted(os.path.relpath(os.path.join(d, f), src)
                           for d, _, fs in os.walk(src) for f in fs)
            with open(os.environ['FAKE_LOG'] + '.sync', 'w') as out:
                json.dump({'files': files, 'src': src}, out)
        elif args[:2] == ['s3', 'ls']:
            print('2026-01-01 obj1\\n2026-01-01 obj2\\n\\nTotal Objects: 4\\n   Total Size: 99')
        ''')
    return repo, tmp_path, log, env


EXPECTED_ARCHIVE = ['rebuttal/runs/batch/heuristic_a/trace.jsonl',
                    'rebuttal/runs/batch/llm_c/metrics/m.bin',
                    'rebuttal/runs/batch/run.log',
                    'rebuttal/runs/batch/trace.jsonl']


def test_archive_dry_run_lists_untracked_and_ignored_run_files(checkout):
    repo, tmp_path, log, env = checkout
    script = place(tmp_path / 'tree', 'archive')['archive']
    result = run('archive', script, repo, 'label', '--dry-run', env=env)
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [f'files to archive from {repo}: 4', *EXPECTED_ARCHIVE]
    assert calls(log, 'aws') == []


def test_archive_syncs_a_stage_of_the_listed_files_and_summarizes(checkout):
    repo, tmp_path, log, env = checkout
    script = place(tmp_path / 'tree', 'archive')['archive']
    result = run('archive', script, repo, 'mac1-thaw', env=dict(env, THAW_RUNS_BUCKET='bkt'))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [f'files to archive from {repo}: 4',
                                          'Total Objects: 4', '   Total Size: 99']
    sync, listing = calls(log, 'aws')
    assert sync['args'][:2] == ['s3', 'sync']
    assert sync['args'][3:] == ['s3://bkt/mac1-thaw/rebuttal/runs', '--only-show-errors']
    assert sync['args'][2].endswith('/rebuttal/runs')
    assert listing['args'] == ['s3', 'ls', 's3://bkt/mac1-thaw/', '--recursive', '--summarize']
    staged = json.loads(Path(str(log) + '.sync').read_text())
    assert staged['files'] == [p.removeprefix('rebuttal/runs/') for p in EXPECTED_ARCHIVE]
    assert not Path(staged['src']).exists(), 'the stage is removed after the sync'


def test_archive_uses_the_default_bucket(checkout):
    repo, tmp_path, log, env = checkout
    script = place(tmp_path / 'tree', 'archive')['archive']
    run('archive', script, repo, 'lbl', env=env)
    assert calls(log, 'aws')[0]['args'][3] == 's3://thaw-reboot-runs-ACCOUNT_ID/lbl/rebuttal/runs'


def test_archive_with_nothing_to_send_stops_before_aws(checkout):
    repo, tmp_path, log, env = checkout
    subprocess.run(['git', '-C', str(repo), 'clean', '-qfdx', 'rebuttal'], check=True)
    script = place(tmp_path / 'tree', 'archive')['archive']
    result = run('archive', script, repo, 'lbl', env=env)
    # The shell script died in its grep pipeline here (exit 1, no output).
    assert result.returncode == 0
    assert result.stdout == f'files to archive from {repo}: 0\n'
    assert calls(log, 'aws') == []


# trunk_post_build

INDEX = '''<html>
<script type="module">
import init from './thaw-viewer.js';
const wasm = await init('./thaw-viewer_bg.wasm');
dispatchEvent(new CustomEvent("TrunkApplicationStarted", {detail: {wasm}}));
</script>
<p>kept</p>
</html>
'''


@pytest.mark.parametrize('profile,marker,nested', [
    ('release', None, True), ('debug', None, False), ('release', '1', False)])
def test_trunk_hook_strips_the_injected_start_and_nests_the_webgpu_build(
        sandbox, profile, marker, nested):
    tmp_path, bindir, log, env = sandbox
    script = place(tmp_path / 'tree', 'trunk_hook')['trunk_hook']
    staging = tmp_path / 'staging'
    staging.mkdir()
    (staging / 'index.html').write_text(INDEX)
    fake(bindir, 'trunk', env=('THAW_WEBGPU_BUILD',))
    env = dict(env, TRUNK_STAGING_DIR=str(staging), TRUNK_PROFILE=profile)
    if marker:
        env['THAW_WEBGPU_BUILD'] = marker
    result = run('trunk_hook', script, env=env, cwd=script.parent)
    assert result.returncode == 0, result.stderr
    assert (staging / 'index.html').read_text() == (
        '<html>\n<script type="module">\n</script>\n<p>kept</p>\n</html>\n')
    trunk = calls(log, 'trunk')
    if nested:
        assert [c['args'] for c in trunk] == [
            ['build', 'webgpu.html', '--release', '--dist', f'{staging}/webgpu']]
        assert trunk[0]['env']['THAW_WEBGPU_BUILD'] == '1'
        assert trunk[0]['cwd'] == str(script.parent)
    else:
        assert trunk == []


def test_trunk_hook_drops_blender_sources_and_expedition_art_from_the_bundle(sandbox):
    tmp_path, bindir, log, env = sandbox
    script = place(tmp_path / 'tree', 'trunk_hook')['trunk_hook']
    staging = tmp_path / 'staging'
    kept = ['mesh/thaw_station.glb', 'ui/frost.png', 'materials/rock.png', 'LICENSES.md']
    dropped = ['mesh/thaw_scientist_engineer_organic.blend', 'mesh/old.blend1',
               'ui/nansen.png', 'ui/rime.png', 'ui/thaw.png']
    for name in kept + dropped:
        (staging / 'assets' / name).parent.mkdir(parents=True, exist_ok=True)
        (staging / 'assets' / name).write_bytes(b'x')
    (staging / 'index.html').write_text(INDEX)
    env = dict(env, TRUNK_STAGING_DIR=str(staging), TRUNK_PROFILE='debug')
    result = run('trunk_hook', script, env=env, cwd=script.parent)
    assert result.returncode == 0, result.stderr
    left = sorted(p.relative_to(staging / 'assets').as_posix()
                  for p in (staging / 'assets').rglob('*') if p.is_file())
    assert left == sorted(kept)


def test_trunk_hook_names_expedition_art_that_exists():
    spec = importlib.util.spec_from_file_location('trunk_hook', ROOT / TOOLS['trunk_hook'][0])
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    assets = ROOT / 'thaw-viewer' / 'assets'
    assert [name for name in hook.EXPEDITION_ONLY if not (assets / name).is_file()] == []


def test_trunk_hook_fails_without_a_staged_index(sandbox):
    tmp_path, bindir, log, env = sandbox
    script = place(tmp_path / 'tree', 'trunk_hook')['trunk_hook']
    result = run('trunk_hook', script, env=dict(env, TRUNK_STAGING_DIR=str(tmp_path / 'none'),
                                                  TRUNK_PROFILE='release'), cwd=script.parent)
    assert result.returncode != 0
    assert calls(log, 'trunk') == []


# wasm_size

@pytest.fixture
def wasm_tree(sandbox):
    tmp_path, bindir, log, env = sandbox
    tree = tmp_path / 'tree'
    script = place(tree, 'wasm_size')['wasm_size']
    dist = tree / 'thaw-viewer/dist'
    dist.mkdir(parents=True)
    payload = os.urandom(300_000) + b'\0' * 700_000
    (dist / 'thaw-viewer_bg.wasm').write_bytes(payload)
    fake(bindir, 'trunk', body='print("noisy build output")')
    return script, payload, log, env


def _sizes(line):
    # "<file>: R MB raw, G MB gzipped (budget B MB)"
    name, rest = line.split(': ', 1)
    parts = rest.replace(',', '').replace('(', '').replace(')', '').split()
    return name, float(parts[0]), float(parts[3]), float(parts[7])


@pytest.mark.parametrize('budget,code', [('6.1', 0), ('0.1', 1)])
def test_wasm_size_measures_the_existing_build(wasm_tree, budget, code):
    script, payload, log, env = wasm_tree
    result = run('wasm_size', script, env=dict(env, NO_BUILD='1', BUDGET_MB=budget))
    assert result.returncode == code, result.stderr
    (line,) = result.stdout.splitlines()
    name, raw, gz, shown_budget = _sizes(line)
    assert name == 'dist/thaw-viewer_bg.wasm'
    assert raw == round(len(payload) / 1e6, 2)
    assert abs(gz - len(gzip.compress(payload, 9)) / 1e6) <= 0.011
    assert shown_budget == float(budget)
    assert calls(log, 'trunk') == []


def test_wasm_size_builds_quietly_first_with_the_default_budget(wasm_tree):
    script, _, log, env = wasm_tree
    result = run('wasm_size', script, env=env)
    assert result.returncode == 0
    assert 'noisy' not in result.stdout
    assert result.stdout.endswith('(budget 6.1 MB)\n')
    (build,) = calls(log, 'trunk')
    assert build['args'] == ['build', '--release']
    assert build['cwd'] == str(script.parents[2] / 'thaw-viewer')


# render_showcase

def test_showcase_renders_each_spec_and_prints_its_result_lines(sandbox):
    tmp_path, bindir, log, env = sandbox
    script = place(tmp_path / 'tree', 'showcase')['showcase']
    blender = fake(bindir, 'blender', env=('THAW_PROMO_OUT',), body='''
        import time
        spec = os.path.basename(sys.argv[-1])[:-5]
        time.sleep(0.2)
        if spec == 'bad':
            print('Traceback (most recent call last):')
            print('Error: broken spec')
            sys.exit(1)
        print('noise')
        print(f'WROTE /out/{spec}.png')
        ''')
    out = tmp_path / 'out'
    names = ['a', 'bad', 'c', 'd', 'e']
    result = run('showcase', script, out, *names, env=dict(env, THAW_BLENDER=str(blender)))
    assert result.returncode == 0
    assert result.stdout.splitlines() == [
        'a: WROTE /out/a.png', 'bad: Traceback (most recent call last):',
        'bad: Error: broken spec', 'c: WROTE /out/c.png', 'd: WROTE /out/d.png',
        'e: WROTE /out/e.png']
    here = script.parent
    renders = calls(log, 'blender')
    assert sorted(c['args'][-1] for c in renders) == sorted(str(here / f'specs/{n}.json') for n in names)
    for call in renders:
        assert call['args'][:5] == ['-b', '--python', str(here / 'showcase.py'), '--',
                                    str(here / 'specs/base.json')]
        assert call['env']['THAW_PROMO_OUT'] == str(out)
    assert sorted(p.name for p in (out / 'logs').iterdir()) == [f'{n}.txt' for n in names]
    assert 'noise' in (out / 'logs/a.txt').read_text()


def test_showcase_runs_at_most_four_renders_at_once(sandbox):
    tmp_path, bindir, log, env = sandbox
    script = place(tmp_path / 'tree', 'showcase')['showcase']
    live = tmp_path / 'live'
    live.mkdir()
    blender = fake(bindir, 'blender', body=f'''
        import time
        from pathlib import Path
        me = Path({str(live)!r}, str(os.getpid()))
        me.touch()
        count = len(list(Path({str(live)!r}).iterdir()))
        time.sleep(0.4)
        me.unlink()
        print(f'WROTE running={{count}}')
        ''')
    result = run('showcase', script, tmp_path / 'out', *'abcdefgh',
                 env=dict(env, THAW_BLENDER=str(blender)))
    counts = [int(line.rsplit('=', 1)[1]) for line in result.stdout.splitlines()]
    assert len(counts) == 8 and max(counts) <= 4 and max(counts) >= 2


# paper_shots

def test_paper_shots_render_every_listed_capture_from_the_viewer_dir(sandbox):
    tmp_path, bindir, log, env = sandbox
    tree = tmp_path / 'tree'
    script = place(tree, 'paper_shots')['paper_shots']
    (tree / 'thaw-viewer').mkdir()
    viewer = fake(bindir, 'viewer', body='''
        out = sys.argv[sys.argv.index('--screenshot') + 1]
        print('chatty viewer output'); print('more', file=sys.stderr)
        if '07_stalker' in out or '21_seat' in out:
            sys.exit(3)
        open(out, 'w').write('png')
        ''')
    result = run('paper_shots', script, viewer, env=env)
    lines = result.stdout.split()
    assert lines[:-1] == ['FAILED:', '07_stalker_t500', 'FAILED:', '21_seat_running_t1500']
    assert lines[-1] == '21'
    shots = calls(log, 'viewer')
    assert len(shots) == 23
    assert all(c['cwd'] == str(tree / 'thaw-viewer') for c in shots)
    fixtures = tree / 'thaw-viewer/tests/art_fixtures'
    assert shots[0]['args'] == ['--frames', f'{fixtures}/art_fauna.thawrec', '--at-tick', '2000',
                                '--screenshot', str(script.parent / '01_overview_fauna_flood_t2000.png')]
    assert shots[9]['args'][:8] == ['--frames', f'{fixtures}/art_fog.thawrec', '--at-tick', '3308',
                                    '--layers', 'fog,messages', '--focus', '0']
    seat = tree / 'thaw-viewer/tests/seat_fixtures/session_fog_r60.jsonl'
    assert shots[-1]['args'] == ['--seat-capture', str(seat), '--at-tick', '6225', '--screenshot',
                                 str(script.parent / '23_seat_end_t6225.png')]


def test_paper_shots_default_to_the_release_viewer(sandbox):
    tmp_path, bindir, log, env = sandbox
    tree = tmp_path / 'tree'
    script = place(tree, 'paper_shots')['paper_shots']
    release = tree / 'thaw-viewer/target/release'
    release.mkdir(parents=True)
    fake(release, 'thaw-viewer', body='open(sys.argv[-1], "w").write("png")')
    result = run('paper_shots', script, env=env)
    assert result.stdout.split()[-1] == '23'
    assert len(calls(log, 'thaw-viewer')) == 23


# quickstart and live_demo

@pytest.fixture
def demo(sandbox):
    tmp_path, bindir, log, env = sandbox
    tree = tmp_path / 'tree'
    scripts = place(tree, 'quickstart', 'live_demo')
    fake(bindir, 'cargo')
    release = tree / 'target/release'
    fake(release, 'thaw-bridge', body='''
        import time
        open(os.environ['FAKE_LOG'] + '.bridge', 'w').write(str(os.getpid()))
        time.sleep(60)
        ''')
    fake(tree / 'thaw-viewer/target/release', 'thaw-viewer',
         body='''
        if '--screenshot' in sys.argv:
            open(sys.argv[sys.argv.index('--screenshot') + 1], 'w').write('png')
        ''')
    python = fake(bindir, 'fakepython', env=(
        'THAW_SIM_BINARY', 'THAW_METRICS_PATH', 'THAW_SIM_EXTRA_ARGS'), body=f'''
        args = sys.argv[1:]
        if args and args[0] in ('-c', '-'):
            if os.environ.get('FAKE_NO_DEPS') and args[0] == '-c':
                sys.exit(1)
            os.execv({sys.executable!r}, [{sys.executable!r}, *args])
        script = os.path.basename(args[0])
        if script == 'record_spectator.py':
            open(args[args.index('-o') + 1], 'wb').write(b'x' * 250_000)
        elif script in ('heuristic_agent.py', 'chatty_heuristic.py'):
            print('step chatter')
            if not os.environ.get('FAKE_NO_RESULT'):
                print('RESULT_JSON: ' + json.dumps({{'config': 'cfg', 'seed': 42,
                    'outcome': 'survived', 'survival_ticks': 1234, 'total_messages_sent': 5}}))
        ''')
    env = dict(env, PYTHON=str(python), START_DELAY='0')
    return tree, scripts, log, env


def _no_bridge_left(log):
    pid_file = Path(str(log) + '.bridge')
    if pid_file.exists():
        pid = int(pid_file.read_text())
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        state = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[0]
        if state != 'Z':
            os.kill(pid, signal.SIGKILL)
            return False
    return True


def test_live_demo_realtime_defaults(demo):
    tree, scripts, log, env = demo
    result = run('live_demo', scripts['live_demo'], env=env)
    assert result.returncode == 0, result.stderr
    ws = 'ws://127.0.0.1:9111'
    assert result.stdout.splitlines() == [
        '== building thaw-sim and thaw-bridge (release)',
        '== starting thaw-bridge: tcp://127.0.0.1:9110 -> ' + ws,
        '', '== watch it',
        f'native:  (cd {tree}/thaw-viewer && cargo run --release -- --live {ws})',
        f'web:     (cd {tree}/thaw-viewer && trunk serve)',
        f'         then open http://127.0.0.1:8080/?live={ws}',
        '', '== running the heuristic controller on latstress_1x (seed 42, realtime)',
        'RESULT_JSON: ' + json.dumps({'config': 'cfg', 'seed': 42, 'outcome': 'survived',
                                      'survival_ticks': 1234, 'total_messages_sent': 5}),
        '== done']
    (cargo,) = calls(log, 'cargo')
    assert cargo['args'] == ['build', '--release', '-p', 'thaw-sim', '-p', 'thaw-bridge']
    assert cargo['cwd'] == str(tree)
    (bridge,) = calls(log, 'thaw-bridge')
    assert bridge['args'] == ['--spectate', 'tcp://127.0.0.1:9110', '--listen', '127.0.0.1:9111']
    (agent,) = [c for c in calls(log, 'fakepython') if c['args'][0].endswith('.py')]
    assert agent['args'] == ['tools/baselines/heuristic_agent.py', '--config', 'latstress_1x',
                             '--seed', '42', '--tick-rate', '60']
    assert agent['cwd'] == str(tree)
    assert agent['env'] == {
        'THAW_SIM_BINARY': f'{tree}/target/release/thaw-sim',
        'THAW_METRICS_PATH': '/tmp/thaw-live-demo-metrics.bin',
        'THAW_SIM_EXTRA_ARGS': '--zmq-spectate tcp://127.0.0.1:9110 --spectate-name latstress_1x '
                               '--spectate-every 1'}
    assert calls(log, 'thaw-viewer') == []
    assert _no_bridge_left(log)


def test_live_demo_sync_chatty_record_and_viewer(demo, tmp_path):
    tree, scripts, log, env = demo
    record = tmp_path / 'run.thawrec'
    result = run('live_demo', scripts['live_demo'], env=dict(
        env, MODE='sync', CONTROLLER='chatty', CONFIG='cfg', SEED='7', EVERY='3',
        SPECTATE_PORT='9200', WS_PORT='9201', RECORD=str(record), VIEWER='1',
        THAW_METRICS_PATH='/tmp/m.bin'))
    assert result.returncode == 0, result.stderr
    assert '== running the chatty controller on cfg (seed 7, sync)' in result.stdout
    pythons = [c['args'] for c in calls(log, 'fakepython')]
    assert [f'{tree}/tools/viewer/record_spectator.py', 'tcp://127.0.0.1:9200', '-o', str(record),
            '--idle-timeout', '30'] in pythons
    assert ['tools/viewer/chatty_heuristic.py', '--config', 'cfg', '--seed', '7', '--synchronous',
            '--no-realtime', '--action-interval-ticks', '1'] in pythons
    builds = [(c['args'], c['cwd']) for c in calls(log, 'cargo')]
    assert builds[1] == (['build', '--release'], str(tree / 'thaw-viewer'))
    assert [c['args'] for c in calls(log, 'thaw-viewer')] == [['--live', 'ws://127.0.0.1:9201']]
    agent = [c for c in calls(log, 'fakepython') if c['args'][0].endswith('chatty_heuristic.py')][0]
    assert agent['env']['THAW_METRICS_PATH'] == '/tmp/m.bin'
    assert agent['env']['THAW_SIM_EXTRA_ARGS'].endswith('--spectate-name cfg --spectate-every 3')
    assert record.stat().st_size == 250_000
    assert _no_bridge_left(log)


@pytest.mark.parametrize('setting,message', [
    (dict(MODE='fast'), 'MODE must be realtime or sync'),
    (dict(CONTROLLER='llm'), 'CONTROLLER must be heuristic or chatty')])
def test_live_demo_rejects_unknown_choices(demo, setting, message):
    tree, scripts, log, env = demo
    result = run('live_demo', scripts['live_demo'], env=dict(env, **setting))
    assert result.returncode == 2
    assert result.stderr.strip().endswith(message)
    assert not [c for c in calls(log, 'fakepython') if c['args'][0].endswith('_agent.py')]
    assert _no_bridge_left(log)


def test_quickstart_smoke(demo):
    tree, scripts, log, env = demo
    result = run('quickstart', scripts['quickstart'], '--smoke', '12', env=env)
    assert result.returncode == 0
    assert result.stdout.splitlines()[:2] == [
        'quickstart: building thaw-sim (release)...',
        'quickstart: running the centralized heuristic for 12 action steps...']
    assert [c['args'] for c in calls(log, 'cargo')] == [['build', '--release', '--bin', 'thaw-sim']]
    (agent,) = calls(log, 'fakepython')
    assert agent['args'] == ['tools/baselines/heuristic_agent.py', '--config', 'route_phased',
                             '--tick-rate', '60', '--no-realtime', '--synchronous',
                             '--max-steps', '12', '--seed', '0']
    assert agent['cwd'] == str(tree)
    assert calls(log, 'thaw-bridge') == []


def test_quickstart_smoke_default_steps(demo):
    tree, scripts, log, env = demo
    run('quickstart', scripts['quickstart'], '--smoke', env=env)
    assert calls(log, 'fakepython')[0]['args'][8] == '40'


def test_quickstart_default_run_records_and_reports(demo, tmp_path):
    tree, scripts, log, env = demo
    out = tmp_path / 'qs'
    shot = tmp_path / 'shot.png'
    result = run('quickstart', scripts['quickstart'], env=dict(env, OUT=str(out), SHOT=str(shot)))
    assert result.returncode == 0, result.stdout + result.stderr
    cfg = 'test_viewer_fauna'
    rec = out / f'{cfg}.thawrec'
    assert json.loads((out / f'{cfg}.result.json').read_text())['outcome'] == 'survived'
    assert rec.stat().st_size == 250_000
    assert '== running the chatty controller on test_viewer_fauna (seed 42, realtime)' in (
        out / f'{cfg}.log').read_text()
    tail = result.stdout.split('== result\n', 1)[1].splitlines()
    assert tail[:2] == ['config cfg, seed 42: survived after 1234 ticks, 5 team messages',
                        f'recording: {rec} (0.2 MB)']
    assert tail[2:5] == ['== screenshot of the recording at tick 1900', f'saved {shot}', '']
    assert tail[5:] == [
        '== watch it',
        f'replay (native):  (cd {tree}/thaw-viewer && cargo run --release -- --frames {rec})',
        'live (native):    VIEWER=1 scripts/quickstart.py',
        f'live (web):       (cd {tree}/thaw-viewer && trunk serve), open',
        '                  http://127.0.0.1:8080/?live=ws://127.0.0.1:9111',
        '                  and run scripts/quickstart.py again; the page reconnects',
        '                  on its own and follows the new episode']
    agent = [c for c in calls(log, 'fakepython') if c['args'][0].endswith('chatty_heuristic.py')][0]
    assert agent['args'][-2:] == ['--tick-rate', '120']
    assert agent['env']['THAW_METRICS_PATH'] == f'{out}/{cfg}.metrics.bin'
    (viewer,) = calls(log, 'thaw-viewer')
    assert viewer['args'] == ['--frames', str(rec), '--at-tick', '1900', '--classic',
                              '--screenshot', str(shot)]
    assert _no_bridge_left(log)


def test_quickstart_fails_without_a_result(demo, tmp_path):
    tree, scripts, log, env = demo
    out = tmp_path / 'qs'
    result = run('quickstart', scripts['quickstart'],
                 env=dict(env, OUT=str(out), FAKE_NO_RESULT='1'))
    assert result.returncode == 1
    assert f'quickstart: the episode produced no RESULT_JSON; see {out}/test_viewer_fauna.log' in result.stderr


def test_quickstart_needs_the_python_dependencies(demo):
    tree, scripts, log, env = demo
    result = run('quickstart', scripts['quickstart'], env=dict(env, FAKE_NO_DEPS='1'))
    assert result.returncode == 1
    assert 'needs pyzmq, msgpack and toml' in result.stderr
    assert calls(log, 'cargo') == []

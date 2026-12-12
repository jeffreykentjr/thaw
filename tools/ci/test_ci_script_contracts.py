"""Pin the observable behaviour of the CI helper scripts.

These cover what the older suites (test_changes.py, test_install_packages.py,
test_pytest_scope.py) leave implicit: the exact stdout lines, usage errors,
rename handling, GITHUB_OUTPUT appending, the grouped pytest output and the
concurrency setting.
"""
from pathlib import Path
import os
import subprocess
import sys
import textwrap

import pytest

HERE = Path(__file__).parent
CHANGES = [sys.executable, str(HERE / 'changes.py')]
RUN_PYTEST = [sys.executable, str(HERE / 'run_pytest_files.py')]
INSTALL = [sys.executable, str(HERE / 'install_packages.py')]
FLAGS = ('code', 'sim', 'pixel', 'rust', 'viewer')


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    git('init', '-q')
    git('config', 'user.name', 'CI contract test')
    git('config', 'user.email', 'ci-contract@example.invalid')
    (tmp_path / 'README.md').write_text('base\n')
    git('add', '.')
    git('commit', '-qm', 'Base')

    def commit(files=(), removed=(), moved=()):
        for path in files:
            target = tmp_path / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('changed\n')
        for src, dst in moved:
            (tmp_path / dst).parent.mkdir(parents=True, exist_ok=True)
            git('mv', src, dst)
        for path in removed:
            git('rm', '-q', path)
        git('add', '-A')
        git('commit', '-qm', 'Change')
        return git('rev-parse', 'HEAD')

    return tmp_path, git, commit, git('rev-parse', 'HEAD')


def changes(root, *args, env=None):
    return subprocess.run([*CHANGES, *args], cwd=root, env=dict(os.environ, **(env or {})),
                          capture_output=True, text=True)


def flags(stdout):
    return {k: v for k, v in (line.split('=', 1) for line in stdout.splitlines() if '=' in line)}


@pytest.mark.parametrize('path,enabled', [
    ('docs/rulebook.md', ('code',)),
    ('docs/api.md', ('code',)),
    ('docs/reboot/community_registry_v1.json', ('code',)),
    ('docs/reboot/certification/card.json', ('code',)),
    ('rebuttal/runs/batch/summary.json', ()),
    ('tools/paper/x.py', ()),
    ('nested/notes.md', ()),
    ('requirements-pixel.txt', ('code', 'pixel')),
    ('requirements-rlds.txt', ('code', 'pixel')),
    ('requirements-dev.txt', ('code', 'sim')),
    ('tools/ci/helper.py', ('code', 'sim', 'pixel')),
    ('tools/seat/offline_capture.py', ('code', 'sim', 'pixel')),
    ('tools/pixel/export.py', ('code', 'pixel')),
    ('tools/g3_verify_supply.py', ('code', 'sim')),
    ('tools/generate_tech_graph.py', ('code', 'sim')),
    ('tools/smoke_test.py', ('code', 'sim')),
    ('tools/experiments/run_level_matrix.py', ('code', 'sim')),
    ('tools/experiments/other.py', ('code',)),
    ('thaw-rules.json', ('code', 'sim', 'rust')),
    ('thaw-bridge/src/lib.rs', ('code', 'sim', 'rust')),
    ('rust-toolchain.toml', ('code', 'sim', 'rust', 'viewer')),
    ('Cargo.toml', ('code', 'sim', 'rust', 'viewer')),
    ('tools/viewer/x.py', ('code', 'viewer')),
    ('scripts/x.py', ('code',)),
])
def test_more_paths_select_their_components(repo, path, enabled):
    root, _, commit, base = repo
    commit([path])
    result = changes(root, base, 'HEAD')
    assert result.returncode == 0, result.stderr
    assert flags(result.stdout) == {k: str(k in enabled).lower() for k in FLAGS}


def test_stdout_lists_each_non_docs_file_with_its_tier(repo):
    root, _, commit, base = repo
    commit(['docs/guide.md', 'tools/baselines/a.py', 'scripts/b.py'])
    result = changes(root, base, 'HEAD')
    assert result.stdout.splitlines() == [
        'code: scripts/b.py', 'sim: tools/baselines/a.py',
        'code=true', 'sim=true', 'pixel=false', 'rust=false', 'viewer=false']
    assert result.stderr == ''


def test_head_defaults_to_HEAD(repo):
    root, _, commit, base = repo
    commit(['thaw-sim/src/x.rs'])
    assert flags(changes(root, base).stdout)['rust'] == 'true'


def test_no_change_selects_nothing(repo):
    root, _, _, base = repo
    result = changes(root, base, 'HEAD')
    assert result.stdout.splitlines() == [f'{k}=false' for k in FLAGS]


@pytest.mark.parametrize('base', ['', '0' * 40, 'not-a-commit'])
def test_unusable_base_runs_everything(repo, base):
    root, *_ = repo
    result = changes(root, base, 'HEAD')
    assert result.returncode == 0
    assert result.stdout.splitlines() == ['No usable base commit; running everything.',
                                          *[f'{k}=true' for k in FLAGS]]


def test_no_arguments_runs_everything(repo):
    root, *_ = repo
    assert flags(changes(root).stdout) == {k: 'true' for k in FLAGS}


def test_a_move_counts_both_paths(repo):
    root, _, commit, _ = repo
    base = commit(['tools/baselines/agent.py'])
    commit(moved=[('tools/baselines/agent.py', 'docs/agent.md')])
    result = changes(root, base, 'HEAD')
    assert 'sim: tools/baselines/agent.py' in result.stdout.splitlines()
    assert flags(result.stdout)['sim'] == 'true'


def test_a_deletion_counts(repo):
    root, _, commit, _ = repo
    base = commit(['thaw-viewer/src/a.rs'])
    commit(removed=['thaw-viewer/src/a.rs'])
    assert flags(changes(root, base, 'HEAD').stdout)['viewer'] == 'true'


def test_github_output_is_appended(repo, tmp_path_factory):
    root, _, commit, base = repo
    commit(['scripts/x.py'])
    out = tmp_path_factory.mktemp('gh') / 'output'
    out.write_text('earlier=1\n')
    changes(root, base, 'HEAD', env={'GITHUB_OUTPUT': str(out)})
    assert out.read_text().splitlines() == ['earlier=1', 'code=true', 'sim=false',
                                            'pixel=false', 'rust=false', 'viewer=false']


# run_pytest_files

def _write_tests(tmp_path, **bodies):
    paths = []
    for name, body in bodies.items():
        path = tmp_path / f'test_{name}.py'
        path.write_text(textwrap.dedent(body))
        paths.append(path)
    return paths


def run_pytest(tmp_path, *files, **env):
    environment = dict(os.environ, PYTHON=sys.executable, PYTEST_JOBS='2')
    environment.pop('PYTEST_ADDOPTS', None)
    environment.update(env)
    return subprocess.run([*RUN_PYTEST, *map(str, files)], cwd=tmp_path, env=environment,
                          capture_output=True, text=True, timeout=60)


def test_runner_usage_without_files(tmp_path):
    result = run_pytest(tmp_path)
    assert result.returncode == 2
    assert 'usage:' in result.stderr and 'FILE...' in result.stderr
    assert result.stdout == ''


def test_runner_groups_output_in_argument_order(tmp_path):
    a, b = _write_tests(tmp_path, a='def test_a():\n    print("A-OUT")\n',
                        b='def test_b():\n    pass\n')
    result = run_pytest(tmp_path, b, a)
    assert result.returncode == 0, result.stdout
    lines = result.stdout.splitlines()
    done = [line for line in lines if line.startswith('done ')]
    assert sorted(line.split()[-1] for line in done) == sorted([str(a), str(b)])
    assert all(' exit 0  ' in line for line in done)
    groups = [line for line in lines if line.startswith('::group::')]
    assert [g.split()[1] for g in groups] == [str(b), str(a)]
    assert all(g.endswith('s, exit 0)') for g in groups)
    assert lines.count('::endgroup::') == 2
    assert lines[-1] == 'All 2 files passed.'
    # Each group holds that file's own pytest output.
    second = lines.index(groups[1])
    assert '1 passed' in '\n'.join(lines[second:])


def test_runner_reports_each_failure_and_exits_one(tmp_path):
    good, bad = _write_tests(tmp_path, good='def test_ok():\n    pass\n',
                             bad='def test_no():\n    assert False\n')
    missing = tmp_path / 'test_missing.py'
    result = run_pytest(tmp_path, good, bad, missing)
    assert result.returncode == 1
    lines = result.stdout.splitlines()
    assert lines[-2:] == [f'::error::pytest failed: {bad}', f'::error::pytest failed: {missing}']
    assert f'::group::pytest {bad} (' in result.stdout and 'exit 1)' in result.stdout
    assert 'exit 4)' in result.stdout  # pytest's usage error for a missing file
    assert 'All ' not in result.stdout


def test_runner_fails_a_file_without_tests(tmp_path):
    (empty,) = _write_tests(tmp_path, empty='X = 1\n')
    result = run_pytest(tmp_path, empty)
    assert result.returncode == 1 and 'exit 5)' in result.stdout


def test_runner_runs_files_concurrently_up_to_pytest_jobs(tmp_path):
    body = '''
        import os, time
        from pathlib import Path
        def test_meet():
            Path(os.environ['MEET_DIR'], '{me}').touch()
            deadline = time.monotonic() + 10
            while not Path(os.environ['MEET_DIR'], '{other}').exists():
                assert time.monotonic() < deadline, 'files did not run concurrently'
                time.sleep(0.05)
        '''
    meet = tmp_path / 'meet'
    meet.mkdir()
    a, b = _write_tests(tmp_path, a=body.format(me='a', other='b'),
                        b=body.format(me='b', other='a'))
    result = run_pytest(tmp_path, a, b, MEET_DIR=str(meet))
    assert result.returncode == 0, result.stdout


def test_runner_runs_one_at_a_time_with_one_job(tmp_path):
    body = '''
        import os, time
        from pathlib import Path
        def test_alone():
            lock = Path(os.environ['MEET_DIR'], 'busy')
            assert not lock.exists(), 'two files ran at once'
            lock.touch()
            time.sleep(0.3)
            lock.unlink()
        '''
    meet = tmp_path / 'meet'
    meet.mkdir()
    files = _write_tests(tmp_path, a=body, b=body, c=body)
    result = run_pytest(tmp_path, *files, MEET_DIR=str(meet), PYTEST_JOBS='1')
    assert result.returncode == 0, result.stdout


def test_runner_uses_the_python_variable(tmp_path):
    (a,) = _write_tests(tmp_path, a='def test_a():\n    pass\n')
    result = run_pytest(tmp_path, a, PYTHON='/nonexistent/python')
    assert result.returncode == 1
    assert f'::error::pytest failed: {a}' in result.stdout


# install_packages

def test_install_reports_already_installed_packages(tmp_path):
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    dpkg = bindir / 'dpkg-query'
    dpkg.write_text(f'#!{sys.executable}\nimport sys\n'
                    f'open({str(tmp_path / "args")!r}, "a").write(" ".join(sys.argv[1:]) + "\\n")\n'
                    'print("install ok installed", end="")\n')
    dpkg.chmod(0o755)
    result = subprocess.run([*INSTALL, 'cmake', 'ffmpeg'], capture_output=True, text=True,
                            env=dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}'))
    assert result.returncode == 0
    assert result.stdout == 'Required packages are already installed: cmake ffmpeg\n'
    assert (tmp_path / 'args').read_text().splitlines() == [
        '-W -f=${Status} -- cmake', '-W -f=${Status} -- ffmpeg']


def test_runner_gives_each_file_no_stdin_and_a_file_for_output(tmp_path):
    (probe,) = _write_tests(tmp_path, probe='''
        import os, stat, sys
        def test_streams():
            assert sys.stdin.read() == ''
            assert stat.S_ISCHR(os.fstat(0).st_mode), 'stdin is /dev/null'
            assert stat.S_ISREG(os.fstat(1).st_mode), 'output goes to a file'
        ''')
    # pytest's own capture swaps fds 0 to 2 during a test; -s shows the real ones.
    result = run_pytest(tmp_path, probe, PYTEST_ADDOPTS='-s')
    assert result.returncode == 0, result.stdout

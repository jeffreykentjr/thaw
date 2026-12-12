"""CI checks changed components without substituting an unvalidated baseline."""
from pathlib import Path
import os
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).with_name('changes.py')
FLAGS = ('code', 'sim', 'pixel', 'rust', 'viewer')


@pytest.fixture
def repository(tmp_path):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    git('init', '-q')
    git('config', 'user.name', 'CI scope test')
    git('config', 'user.email', 'ci-scope@example.invalid')
    (tmp_path / 'README.md').write_text('base\n')
    git('add', '.')
    git('commit', '-qm', 'Base')
    return tmp_path, git, git('rev-parse', 'HEAD')


@pytest.mark.parametrize('path,enabled', [
    ('docs/guide.md', ()), ('paper/arxiv/build_table.py', ()),
    ('paper/arxiv/data/table.csv', ()), ('paper/arxiv/appendix/table.tex', ()),
    ('paper/iclr/main.tex', ()), ('tools/paper/check_numbers.py', ()),
    ('output/pdf/thaw-arxiv-draft.pdf', ()),
    ('tools/baselines/llm_agent.py', ('code', 'sim')),
    ('openreward/observation.py', ('code', 'sim')),
    ('episodes/task.toml', ('code', 'sim', 'rust')),
    ('thaw-sim/src/main.rs', ('code', 'sim', 'rust')),
    ('thaw-protocol/src/types.rs', ('code', 'sim', 'rust', 'viewer')),
    ('thaw-viewer/src/main.rs', ('code', 'viewer')),
    ('tools/viewer/asset.glb', ('code', 'viewer')),
    ('Cargo.lock', ('code', 'sim', 'rust', 'viewer')),
    ('.cargo/config.toml', ('code', 'sim', 'rust', 'viewer')),
    ('docs/reboot/witness/reference.json', ('code', 'sim')),
    ('pytest.ini', ('code', 'sim')),
    ('.github/workflows/ci.yml', ('code', 'sim', 'pixel')),
])
def test_changed_paths_select_their_actual_components(repository, path, enabled):
    root, git, base = repository
    changed = root / path
    changed.parent.mkdir(parents=True, exist_ok=True)
    changed.write_text('changed\n')
    git('add', '.')
    git('commit', '-qm', 'Change')
    github_output = root / 'job-output'
    result = subprocess.run([sys.executable, str(SCRIPT), base, 'HEAD'], cwd=root,
                            env=dict(os.environ, GITHUB_OUTPUT=str(github_output)),
                            capture_output=True, text=True, check=True)
    expected = {key: str(key in enabled).lower() for key in FLAGS}
    actual = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    assert actual == expected
    assert dict(line.split('=', 1) for line in github_output.read_text().splitlines()) == expected


def test_missing_trustworthy_base_keeps_all_checks(repository):
    root, _, _ = repository
    result = subprocess.run([sys.executable, str(SCRIPT), '', 'HEAD'], cwd=root,
                            capture_output=True, text=True, check=True)
    assert {line for line in result.stdout.splitlines() if '=' in line} == {f'{key}=true' for key in FLAGS}


def _merge_steps():
    import yaml
    workflow = yaml.safe_load((SCRIPT.parents[2] / '.github/workflows/ci.yml').read_text())
    return workflow['jobs']['merge-ready']['steps']


def _aggregate(results, **env):
    import json
    command = next(step['run'] for step in _merge_steps()
                   if step.get('name') == 'Require all applicable jobs to pass')
    base_env = {key: value for key, value in os.environ.items() if key != 'PAPER_OPTIONAL'}
    return subprocess.run(['bash', '-e', '-c', command],
                          env=dict(base_env, RESULTS=json.dumps(results), **env),
                          capture_output=True, text=True)


def _results(enabled=()):
    jobs = ('changes', 'check', 'viewer', 'paper-gates', 'datasets', 'python-fast', 'python-sim')
    result = {job: dict(result='skipped') for job in jobs}
    for job in ('changes', 'paper-gates'):
        result[job]['result'] = 'success'
    result['changes']['outputs'] = {flag: str(flag in enabled).lower() for flag in FLAGS}
    selected = dict(code=('python-fast',), sim=('python-sim',),
                    pixel=('datasets',), rust=('check',), viewer=('viewer',))
    for flag in enabled:
        for job in selected[flag]:result[job]['result'] = 'success'
    return result


@pytest.mark.parametrize('flag,job', [
    ('code', 'python-fast'), ('sim', 'python-sim'),
    ('pixel', 'datasets'), ('rust', 'check'), ('viewer', 'viewer'),
])
def test_merge_gate_rejects_a_silently_skipped_required_job(flag, job):
    results = _results((flag,))
    assert _aggregate(results).returncode == 0
    results[job]['result'] = 'skipped'
    assert _aggregate(results).returncode != 0


def test_paper_only_merge_gate_accepts_unrelated_skips():
    assert _aggregate(_results()).returncode == 0


@pytest.mark.parametrize('change', ['missing', 'invalid', 'failure', 'cancelled'])
def test_merge_gate_rejects_missing_flags_or_unsuccessful_jobs(change):
    results = _results()
    if change == 'missing':del results['changes']['outputs']['viewer']
    elif change == 'invalid':results['changes']['outputs']['sim'] = 'unknown'
    else:results['python-fast']['result'] = change
    assert _aggregate(results).returncode != 0


def test_merge_gate_allows_skipped_paper_gates_only_on_a_main_push():
    results = _results()
    results['paper-gates']['result'] = 'skipped'
    assert _aggregate(results).returncode != 0
    assert _aggregate(results, PAPER_OPTIONAL='false').returncode != 0
    assert _aggregate(results, PAPER_OPTIONAL='true').returncode == 0
    results['paper-gates']['result'] = 'failure'
    assert _aggregate(results, PAPER_OPTIONAL='true').returncode != 0


def test_merge_gate_fails_a_draft_pull_request_first():
    step = _merge_steps()[0]
    assert step['if'] == 'github.event.pull_request.draft'
    assert 'exit 1' in step['run']


def test_smoke_test_runs_in_the_fast_tier():
    import yaml
    workflow = yaml.safe_load((SCRIPT.parents[2] / '.github/workflows/ci.yml').read_text())
    runs = [step.get('run', '') for step in workflow['jobs']['python-fast']['steps']]
    assert any('tools/smoke_test.py' in run for run in runs)
    assert workflow['jobs']['python-fast']['if'] == "needs.changes.outputs.code == 'true'"

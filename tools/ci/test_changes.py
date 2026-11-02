"""CI checks changed components without substituting an unvalidated baseline."""
from pathlib import Path
import os
import subprocess

import pytest

SCRIPT = Path(__file__).with_name('changes.sh')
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
    result = subprocess.run(['bash', str(SCRIPT), base, 'HEAD'], cwd=root,
                            env=dict(os.environ, GITHUB_OUTPUT=str(github_output)),
                            capture_output=True, text=True, check=True)
    expected = {key: str(key in enabled).lower() for key in FLAGS}
    actual = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    assert actual == expected
    assert dict(line.split('=', 1) for line in github_output.read_text().splitlines()) == expected


def test_missing_trustworthy_base_keeps_all_checks(repository):
    root, _, _ = repository
    result = subprocess.run(['bash', str(SCRIPT), '', 'HEAD'], cwd=root,
                            capture_output=True, text=True, check=True)
    assert {line for line in result.stdout.splitlines() if '=' in line} == {f'{key}=true' for key in FLAGS}


def _aggregate(results):
    import json
    import yaml
    workflow = yaml.safe_load((SCRIPT.parents[2] / '.github/workflows/ci.yml').read_text())
    command = workflow['jobs']['merge-ready']['steps'][0]['run']
    return subprocess.run(['bash', '-e', '-c', command],
                          env=dict(os.environ, RESULTS=json.dumps(results)),
                          capture_output=True, text=True)


def _results(enabled=()):
    jobs = ('changes', 'check', 'viewer', 'paper-gates',
            'smoke-test', 'pixel-dataset', 'rlds-dataset', 'python-fast', 'python-sim')
    result = {job: dict(result='skipped') for job in jobs}
    for job in ('changes', 'paper-gates'):
        result[job]['result'] = 'success'
    result['changes']['outputs'] = {flag: str(flag in enabled).lower() for flag in FLAGS}
    selected = dict(code=('python-fast', 'smoke-test'), sim=('python-sim',),
                    pixel=('pixel-dataset', 'rlds-dataset'), rust=('check',), viewer=('viewer',))
    for flag in enabled:
        for job in selected[flag]:result[job]['result'] = 'success'
    return result


@pytest.mark.parametrize('flag,job', [
    ('code', 'python-fast'), ('code', 'smoke-test'), ('sim', 'python-sim'),
    ('pixel', 'pixel-dataset'), ('pixel', 'rlds-dataset'), ('rust', 'check'), ('viewer', 'viewer'),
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
    else:results['smoke-test']['result'] = change
    assert _aggregate(results).returncode != 0

"""Automatic CI must never execute a local research validation by accident."""
import os
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).with_name('run_pytest_files.sh')
ROOT = SCRIPT.parents[2]


@pytest.mark.parametrize('mixed', [False, True])
def test_ci_runner_excludes_local_validation_even_when_explicitly_requested(tmp_path, mixed):
    proof = tmp_path / 'proof-ran'
    smoke = tmp_path / 'smoke-ran'
    test_file = tmp_path / 'test_scope.py'
    text = ('import pytest\nfrom pathlib import Path\n'
            '@pytest.mark.local_validation\n'
            'def test_full_playthrough():\n'
            f'    Path({str(proof)!r}).touch()\n'
            '    raise AssertionError("research proof executed in CI")\n')
    if mixed:
        text += f'def test_short_regression():\n    Path({str(smoke)!r}).touch()\n'
    test_file.write_text(text)
    (tmp_path / 'pytest.ini').write_text('[pytest]\nmarkers =\n    local_validation: local research proof\n')
    env = dict(os.environ, PYTHON=sys.executable, PYTEST_JOBS='1', CI='true',
               PYTEST_ADDOPTS='-m local_validation')
    result = subprocess.run(['bash', str(SCRIPT), str(test_file)], cwd=tmp_path,
                            env=env, capture_output=True, text=True, timeout=15)
    assert not proof.exists(), result.stdout + result.stderr
    assert smoke.exists() is mixed
    assert result.returncode == (0 if mixed else 1), result.stdout + result.stderr
    assert 'deselected' in result.stdout


def test_default_pytest_selection_excludes_local_proofs(tmp_path):
    proof = tmp_path / 'proof-ran'
    test_file = tmp_path / 'test_local_only.py'
    test_file.write_text('import pytest\nfrom pathlib import Path\n'
                         '@pytest.mark.local_validation\n'
                         'def test_local_proof():\n'
                         f'    Path({str(proof)!r}).touch()\n'
                         '    raise AssertionError("local proof executed by default")\n')
    env = dict(os.environ)
    env.pop('PYTEST_ADDOPTS', None)
    result = subprocess.run([sys.executable, '-m', 'pytest', '-c', str(ROOT / 'pytest.ini'),
                             '-q', str(test_file)], env=env, cwd=tmp_path,
                            capture_output=True, text=True, timeout=15)
    assert result.returncode == 5 and not proof.exists(), result.stdout + result.stderr
    assert '1 deselected' in result.stdout


@pytest.mark.parametrize('relative', [
    'tools/experiments/test_weather_supply_winnability.py',
    'tools/baselines/test_survival_witnesses.py',
    'tools/test_g3_full_supply_episode.py',
])
def test_full_horizon_proof_keeps_its_local_only_marker(relative):
    path = ROOT / relative
    if not path.exists():
        pytest.skip('local proof is not present in this revision')
    import importlib.util
    spec = importlib.util.spec_from_file_location('weather_local_validation_scope', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert any(mark.name == 'local_validation' for mark in module.pytestmark), (
        'Full-horizon proofs must remain local-only')

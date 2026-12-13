"""Pin the human-seat launcher: what it runs, from where, and what it passes back.

The launcher runs from a copy in a scratch root with a fake repository Python
(.venv/bin/python) that records its argv and working directory and exits with
FAKE_EXIT. The pins in scripts/play_pins.json were recorded from the shell
launcher scripts/play.sh before the port.

    python3 -m unittest scripts/test_play_port.py
    PIN_RECORD=1 python3 -m unittest scripts/test_play_port.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / 'scripts/play_pins.json'

# The implementation under test: repo path and interpreter.
TOOL = ('scripts/play.py', 'python')

FAKE = '''import json, os, sys
print(json.dumps({'who': os.path.basename(os.path.dirname(os.path.dirname(sys.argv[0]))) + '/'
                  + os.path.basename(sys.argv[0]), 'args': sys.argv[1:], 'cwd': os.getcwd(),
                  'stdin': sys.stdin.read()}))
print('to stderr', file=sys.stderr)
sys.exit(int(os.environ.get('FAKE_EXIT', '0')))
'''


class PlayLauncher(unittest.TestCase):
    maxDiff = None
    pins: dict[str, object] = {}

    @classmethod
    def setUpClass(cls) -> None:
        cls.pins = json.loads(PINS.read_text()) if PINS.exists() else {}

    @classmethod
    def tearDownClass(cls) -> None:
        if os.environ.get('PIN_RECORD'):
            PINS.write_text(json.dumps(cls.pins, indent=1, sort_keys=True) + '\n')

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix='play_pin_')).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / 'root'
        (self.root / 'scripts').mkdir(parents=True)
        relative, _ = TOOL
        shutil.copy(ROOT / relative, self.root / relative)
        self.fake(self.root / '.venv/bin/python')
        self.fake(self.tmp / 'other/bin/python')
        self.elsewhere = self.tmp / 'elsewhere'
        self.elsewhere.mkdir()
        self.env = {k: v for k, v in os.environ.items() if k not in ('PYTHON', 'FAKE_EXIT')}

    def fake(self, path: Path) -> None:
        path.parent.mkdir(parents=True)
        path.write_text(f'#!{sys.executable}\n{FAKE}')
        path.chmod(0o755)

    def run_tool(self, *args: str, cwd: Path | None = None, stdin: str = '',
                 **env: str | None) -> dict[str, object]:
        relative, kind = TOOL
        command = [sys.executable if kind == 'python' else kind, str(self.root / relative), *args]
        environment = dict(self.env)
        for key, value in env.items():
            if value is None:
                environment.pop(key, None)
            else:
                environment[key] = value
        result = subprocess.run(command, env=environment, cwd=cwd or self.elsewhere, input=stdin,
                                capture_output=True, text=True, timeout=60)
        normalize = lambda text: text.replace(str(self.tmp), '<TMP>')  # noqa: E731
        return {
            'returncode': result.returncode,
            'stdout': [json.loads(normalize(line)) for line in result.stdout.splitlines()],
            'stderr': [normalize(line) for line in result.stderr.splitlines()],
        }

    def check_pin(self, name: str, record: dict[str, object]) -> None:
        if os.environ.get('PIN_RECORD'):
            type(self).pins[name] = record
        self.assertEqual(record, self.pins[name])

    def test_defaults_run_the_seat_launcher_from_the_root(self) -> None:
        record = self.run_tool()
        self.check_pin('defaults', record)
        self.assertEqual(record['stdout'][0]['cwd'], '<TMP>/root')
        self.assertEqual(record['stdout'][0]['args'], ['tools/seat/play.py'])

    def test_every_argument_passes_through_unchanged(self) -> None:
        record = self.run_tool('--viewer', 'native', '--arm', 'paused', 'a b', '', '--help', '--',
                               '-x')
        self.check_pin('arguments', record)
        self.assertEqual(record['stdout'][0]['args'][1:],
                         ['--viewer', 'native', '--arm', 'paused', 'a b', '', '--help', '--', '-x'])

    def test_python_override(self) -> None:
        record = self.run_tool('--seed', '2', PYTHON=str(self.tmp / 'other/bin/python'))
        self.check_pin('python_override', record)
        self.assertEqual(record['stdout'][0]['who'], 'other/python')

    def test_empty_python_falls_back_to_the_venv(self) -> None:
        record = self.run_tool(PYTHON='')
        self.check_pin('empty_python', record)
        self.assertEqual(record['stdout'][0]['who'], '.venv/python')

    def test_exit_status_and_stdin_pass_through(self) -> None:
        record = self.run_tool(stdin='typed\n', FAKE_EXIT='7')
        self.check_pin('exit_and_stdin', record)
        self.assertEqual(record['returncode'], 7)

    def test_run_from_the_root_by_relative_path(self) -> None:
        record = self.run_tool('--seed', '42', cwd=self.root)
        self.check_pin('relative', record)

    def test_bare_command_name_is_found_on_path(self) -> None:
        self.fake(self.tmp / 'onpath/bin/fakepython')
        path = f"{self.tmp / 'onpath/bin'}{os.pathsep}{os.environ.get('PATH', '')}"
        record = self.run_tool('--seed', '3', PYTHON='fakepython', PATH=path)
        self.check_pin('bare_command_name', record)
        self.assertEqual(record['stdout'][0]['who'], 'onpath/fakepython')

    def test_missing_bare_command_name_fails_with_127(self) -> None:
        record = self.run_tool(PYTHON='no-such-python-thaw')
        self.check_pin('missing_bare_command_name',
                       {k: v for k, v in record.items() if k != 'stderr'})
        self.assertEqual(len(record['stderr']), 1)
        self.assertIn('no-such-python-thaw', record['stderr'][0])

    def test_missing_python_fails_with_127(self) -> None:
        record = self.run_tool(PYTHON=str(self.tmp / 'missing/python'))
        # The message wording is the shell's own; only the status and the silence on stdout are pinned.
        self.check_pin('missing_python', {k: v for k, v in record.items() if k != 'stderr'})
        self.assertEqual(len(record['stderr']), 1)
        self.assertIn('<TMP>/missing/python', record['stderr'][0])


if __name__ == '__main__':
    unittest.main()

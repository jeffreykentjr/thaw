"""Pin record_art_fixtures: the recordings it runs, in order, and the files it writes.

The script runs from a copy in a scratch root (it writes the fixtures under
its own checkout), with the repository Python, the recorders and cargo
replaced by the offline fakes in fake_review_tools.py. The pins in
tools/viewer/shotset_pins/record_art_*.json were recorded from the shell
script.

    python3 -m unittest tools/viewer/test_record_art_fixtures_port.py
    PIN_RECORD=1 python3 -m unittest tools/viewer/test_record_art_fixtures_port.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
FAKES = ROOT / 'tools/viewer/fake_review_tools.py'
PINS = ROOT / 'tools/viewer/shotset_pins'

# The implementation under test: repo path and interpreter.
TOOL = ('tools/viewer/record_art_fixtures.py', 'python')

FIXTURES = ('fauna thaw fog repel pacing pacing3 quake worldstate pollution floodroute corruption '
            'seatweather deplete scalem4').split()


class RecordArtFixtures(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix='record_art_pin_')).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.bin = self.tmp / 'bin'
        subprocess.run([sys.executable, str(FAKES), 'install', str(self.bin)], check=True)
        self.root = self.tmp / 'root'
        (self.root / 'tools/viewer').mkdir(parents=True)
        (self.root / 'episodes').mkdir()
        relative, _ = TOOL
        shutil.copy(ROOT / relative, self.root / relative)
        shutil.copy(ROOT / 'episodes/route_storm_dev.toml', self.root / 'episodes/route_storm_dev.toml')
        self.log = self.tmp / 'calls.jsonl'
        self.work = self.tmp / 'work'
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(('FAKE_', 'THAW_')) and k not in ('ONLY', 'WORK', 'SIM', 'PYTHON')}
        self.env.update(PATH=f'{self.bin}:{os.environ["PATH"]}', PYTHON=str(self.bin / 'python'),
                        SIM='/opt/thaw-sim', WORK=str(self.work), FAKE_LOG=str(self.log),
                        FAKE_REAL_PYTHON=sys.executable, LC_ALL='C',
                        FAKE_LOG_ENV='THAW_SIM_BINARY,THAW_METRICS_PATH,THAW_SIM_EXTRA_ARGS')

    def run_tool(self, **env: str) -> subprocess.CompletedProcess[str]:
        relative, kind = TOOL
        command = [sys.executable if kind == 'python' else kind, str(self.root / relative)]
        environment = dict(self.env, **env)
        for key in [k for k, v in env.items() if v is None]:
            environment.pop(key)
        return subprocess.run(command, env=environment, cwd=self.tmp, capture_output=True, text=True,
                              timeout=300)

    def normalize(self, text: str) -> str:
        text = text.replace(str(self.tmp), '<TMP>').replace(sys.executable, '<PY>')
        text = re.sub(r'zz_test_seatweather_\d+', 'zz_test_seatweather_<PID>', text)
        return re.sub(r'tcp://127\.0\.0\.1:\d+', 'tcp://127.0.0.1:<PORT>', text)

    def record(self, result: subprocess.CompletedProcess[str]) -> dict[str, object]:
        # The free-port probe (python -c) is an implementation detail.
        calls = [json.loads(self.normalize(line)) for line in self.log.read_text().splitlines()] \
            if self.log.exists() else []
        calls = [c for c in calls if c['args'][:1] != ['-c']]
        out = self.root / 'thaw-viewer/tests'
        files = {str(p.relative_to(self.root)): p.read_text()
                 for p in sorted(out.rglob('*')) if p.is_file()} if out.exists() else {}
        stdout = result.stdout.splitlines()
        listing = [line.split()[-1] for line in stdout if line.startswith('-')]
        return {
            'returncode': result.returncode,
            'calls': calls,
            'stdout': [self.normalize(line) for line in stdout
                       if not line.startswith(('-', 'total '))],
            'listing': listing,
            'stderr': [self.normalize(line) for line in result.stderr.splitlines()],
            'files': files,
            'episodes': sorted(p.name for p in (self.root / 'episodes').iterdir()),
        }

    def check_pin(self, name: str, record: dict[str, object]) -> None:
        pin = PINS / f'{name}.json'
        if os.environ.get('PIN_RECORD'):
            pin.write_text(json.dumps(record, indent=1, sort_keys=True) + '\n')
        self.assertEqual(record, json.loads(pin.read_text()))

    def test_every_fixture(self) -> None:
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.record(result)
        self.check_pin('record_art_all', record)
        self.assertEqual(len(record['listing']), len(FIXTURES) - 3)  # no deplete, scalem4 or seat file
        self.assertEqual(record['episodes'], ['route_storm_dev.toml'])
        config = next(c for c in record['calls'] if c['who'] == 'config')
        self.assertTrue(config['text'].endswith('comm_range_multiplier = 0.5\n'))
        self.assertIn('[weather]\n[[weather.events]]\nstart_tick = 60\n', config['text'])

    def test_one_fixture(self) -> None:
        for only in ('fog', 'quake', 'seatweather', 'deplete'):  # the full run covers the rest
            with self.subTest(only=only):
                self.log.unlink(missing_ok=True)
                result = self.run_tool(ONLY=only)
                self.assertEqual(result.returncode, 0, result.stderr)
                scripts = {os.path.basename(c['args'][0]) for c in self.record(result)['calls']
                           if c['who'] == 'python'}
                self.assertTrue(scripts)
                if only in ('deplete', 'scalem4'):
                    self.assertEqual(scripts, {'record_spectator.py', 'heuristic_agent.py'})

    def test_pacing_window(self) -> None:
        result = self.run_tool(ONLY='pacing', PACING_FROM='100', PACING_TO='900')
        self.assertEqual(result.returncode, 0, result.stderr)
        trim = [c for c in self.record(result)['calls'] if c['args'][0].endswith('trim_recording.py')]
        self.assertEqual(trim[0]['args'][3:], ['--from', '100', '--to', '900', '--every', '2'])

    def test_unknown_fixture_records_nothing(self) -> None:
        result = self.run_tool(ONLY='nothing')
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.record(result)
        self.assertEqual(record['calls'], [])
        self.assertEqual(record['stdout'], ['full recordings in <TMP>/work'])

    def test_builds_the_sim_when_none_is_given(self) -> None:
        result = self.run_tool(ONLY='quake', SIM=None, FAKE_CARGO_DRY='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.record(result)['calls']
        self.assertEqual(calls[0], {'who': 'cargo', 'args': ['build', '--release', '-p', 'thaw-sim'],
                                    'cwd': '<TMP>/root'})
        self.assertEqual(calls[1]['env'], {'THAW_SIM_BINARY': '<TMP>/root/target/release/thaw-sim'})

    def test_a_failed_recording_stops_the_run(self) -> None:
        result = self.run_tool(FAKE_FAIL_SCRIPT='quake_demo.py')
        self.assertEqual(result.returncode, 5)
        record = self.record(result)
        self.assertNotIn('full recordings in <TMP>/work', record['stdout'])
        self.assertFalse(any(c['args'][0].endswith('worldstate_demo.py') for c in record['calls']))

    def test_seat_config_is_removed_when_the_seat_run_fails(self) -> None:
        result = self.run_tool(ONLY='seatweather', FAKE_FAIL_SCRIPT='llm_agent.py')
        self.assertEqual(result.returncode, 5)
        self.assertEqual(sorted(p.name for p in (self.root / 'episodes').iterdir()),
                         ['route_storm_dev.toml'])

    @unittest.skipIf(TOOL[1] == 'bash', "GNU mktemp rejects the shell script's template (no X's)")
    def test_default_work_directory(self) -> None:
        result = self.run_tool(ONLY='nothing', WORK=None)
        self.assertEqual(result.returncode, 0, result.stderr)
        work = result.stdout.splitlines()[-1].removeprefix('full recordings in ')
        self.assertTrue(Path(work).is_dir())
        self.assertIn('thaw_art_rec', Path(work).name)
        shutil.rmtree(work)


if __name__ == '__main__':
    unittest.main()

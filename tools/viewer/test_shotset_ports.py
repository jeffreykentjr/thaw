"""Pin shotset and ab_merge: the commands they run, the files they write, their output.

The viewer, ffmpeg, ffprobe, ImageMagick, uv, cargo and the repository Python
are the offline fakes in fake_review_tools.py, so nothing renders or builds.
Each scenario's calls (sorted, since the captures run in parallel), stdout,
stderr, exit code and output files are compared with the recorded pins in
tools/viewer/shotset_pins/, which were recorded from the shell scripts.

    python3 -m unittest tools/viewer/test_shotset_ports.py
    PIN_RECORD=1 python3 -m unittest tools/viewer/test_shotset_ports.py   # rewrite the pins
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
SHOTSET = ('tools/viewer/shotset.py', 'python')
AB_MERGE = ('tools/viewer/ab_merge.py', 'python')

TIMING = re.compile(r'^(captures \d+\.\d s, )?total \d+\.\d s -> (.*)$')


class Fixture:
    """A temporary directory with the fakes on PATH and a shared look folder."""

    def __init__(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix='shotset_pin_')).resolve()
        self.bin = self.tmp / 'bin'
        subprocess.run([sys.executable, str(FAKES), 'install', str(self.bin)], check=True)
        self.log = self.tmp / 'calls.jsonl'
        self.shared = self.tmp / 'shared'
        for name in ('full', 'follow_s0', 'seat_1040', 'seat_3244'):
            self.touch(self.shared / 'captures' / f'{name}.png')
        for name in ('full', 'hud_full', 'follow_s0', 'hud_seat'):
            self.touch(self.shared / 'targets' / f'{name}.png')
        framing = {'full': {'0': [960.5, 540.0]}, 'seat_1040': {'0': [960.0, 540.0], '1': [700, -12.25]}}
        self.touch(self.shared / 'checkpoints/c1/framing.json', json.dumps(framing))
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(('FAKE_', 'THAW_', 'AB_'))}
        self.env.update(PATH=f'{self.bin}:{os.environ["PATH"]}', PYTHON=str(self.bin / 'python'),
                        THAW_LOOK_SHARED=str(self.shared), FAKE_LOG=str(self.log),
                        FAKE_REAL_PYTHON=sys.executable, LC_ALL='C')

    @staticmethod
    def touch(path: Path, text: str = 'x') -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def calls(self) -> list[dict[str, object]]:
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def normalize(self, text: str) -> str:
        return (text.replace(str(self.tmp), '<TMP>').replace(str(ROOT), '<ROOT>')
                .replace(sys.executable, '<PY>'))

    def close(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)


def command(tool: tuple[str, str], root: Path = ROOT) -> list[str]:
    relative, kind = tool
    return [sys.executable if kind == 'python' else kind, str(root / relative)]


class PinCase(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.fx = Fixture()
        self.addCleanup(self.fx.close)

    def summary(self, result: subprocess.CompletedProcess[str], out: Path | None) -> dict[str, object]:
        """The run as a comparable record: calls, output lines, exit code and files."""
        fx = self.fx
        stdout = result.stdout.splitlines()
        timing = [line for line in stdout if TIMING.match(line)]
        files: dict[str, str] = {}
        if out is not None and out.exists():
            for path in sorted(out.rglob('*')):
                if path.is_file():
                    rel = str(path.relative_to(out))
                    keep = rel.endswith(('.json', '.txt', '.log')) or rel == 'clip.webm'
                    files[rel] = fx.normalize(path.read_text(errors='replace')) if keep else ''
        # The framing guard's own Python (python - on stdin) is an implementation detail.
        calls = sorted(json.dumps(call, sort_keys=True) for call in fx.calls()
                       if not (call['who'] == 'python' and call['args'][:1] == ['-']))
        return {
            'returncode': result.returncode,
            'calls': [json.loads(fx.normalize(call)) for call in calls],
            'stdout': [fx.normalize(line) for line in stdout if line not in timing],
            'timing': [fx.normalize(TIMING.sub(lambda m: ('captures ' if m.group(1) else '') + 'total -> '
                                               + m.group(2), line)) for line in timing],
            'stderr': sorted(fx.normalize(line) for line in result.stderr.splitlines()),
            'files': files,
        }

    def check_pin(self, name: str, record: dict[str, object]) -> None:
        pin = PINS / f'{name}.json'
        if os.environ.get('PIN_RECORD'):
            pin.parent.mkdir(exist_ok=True)
            pin.write_text(json.dumps(record, indent=1, sort_keys=True) + '\n')
        self.assertEqual(record, json.loads(pin.read_text()))


class ShotsetPins(PinCase):
    def shotset(self, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([*command(SHOTSET), *args], env=dict(self.fx.env, **env),
                              capture_output=True, text=True, timeout=300)

    def test_full_set(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        record = self.summary(result, out)
        self.check_pin('shotset_full', record)
        self.assertIn('WARNING: framing drift in seat_1040: S0 moved 40 px from 960,540', record['stderr'])
        self.assertFalse([line for line in record['stderr'] if 'hud_hover_move' in line])

    def test_world_only_set_with_override(self) -> None:
        out = self.fx.tmp / 'out'
        override = self.fx.tmp / 'assets'
        override.mkdir()
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--asset-override', str(override),
                              '--no-clip', '--no-hud', '--jobs', '3', '--no-compare')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.check_pin('shotset_world_only', self.summary(result, out))

    def test_rescore_with_compare_and_web(self) -> None:
        out = self.fx.tmp / 'out'
        first = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--no-compare')
        self.assertEqual(first.returncode, 0, first.stderr)
        self.fx.log.unlink()
        before, target, dist = self.fx.tmp / 'before', self.fx.tmp / 'target', self.fx.tmp / 'dist'
        for name in ('full', 'seat_3244'):
            self.fx.touch(before / f'{name}.png')
        for name in ('hud_full', 'hud_seat', 'full'):
            self.fx.touch(target / f'{name}.png')
        dist.mkdir()
        result = self.shotset('-', str(out), '--compare', str(before), str(target), '--framing-ref',
                              str(self.fx.shared / 'checkpoints/c1'), '--web', str(dist),
                              FAKE_WEB_EXCEPTION='1')
        self.assertEqual(result.returncode, 1)
        record = self.summary(result, out)
        self.check_pin('shotset_rescore', record)
        self.assertIn('web: EXCEPTION: boom', record['stdout'])

    def test_compare_before_only(self) -> None:
        out = self.fx.tmp / 'out'
        before = self.fx.tmp / 'before'
        self.fx.touch(before / 'follow_s0.png')
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--no-hud',
                              '--compare', str(before), FAKE_KEY_DIFF='10')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.check_pin('shotset_compare_before', self.summary(result, out))

    def test_hud_warnings(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--no-compare',
                              FAKE_KEY_DIFF='10', FAKE_NO_LOG_RECT='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        stderr = self.summary(result, out)['stderr']
        self.assertIn('WARNING: hud_hover_move shows no hover on the Move key (10 px differ)', stderr)
        self.assertIn('WARNING: hud_log.log has no call log rectangle; no hud_log_panel.png', stderr)
        self.assertFalse((out / 'hud_log_panel.png').exists())

    def test_failed_shot(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--jobs', '2',
                              FAKE_VIEWER_FAIL='seat_1040_win900')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(sorted(self.fx.normalize(result.stderr).splitlines()), [
            'FAILED: seat_1040_win900 (see <TMP>/out/seat_1040_win900.log)',
            'review capture failed; inspect <TMP>/out/*.log'])
        viewer = [c for c in self.fx.calls() if c['who'] == 'viewer']
        self.assertEqual(len(viewer), 23)  # every other shot is still taken

    def test_missing_shot(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--no-hud',
                              FAKE_VIEWER_MISSING='full_world')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.fx.normalize(result.stderr).splitlines(), [
            'MISSING: full_world (see <TMP>/out/full_world.log)',
            'review capture failed; inspect <TMP>/out/*.log'])

    def test_short_clip(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-hud', '--no-compare',
                              FAKE_CLIP_SHORT='2')
        self.assertEqual(result.returncode, 1)
        # The first failed clip stops the clips: clip_1x is not recorded.
        self.assertFalse((out / 'clip_1x.log').exists())
        self.assertEqual(sorted(result.stderr.splitlines()), [
            'FAILED: clip encode has 298 frames; expected 300',
            f'review capture failed; inspect {self.fx.tmp}/out/*.log'])

    def test_wrong_replay_tick(self) -> None:
        out = self.fx.tmp / 'out'
        result = self.shotset(str(self.fx.bin / 'viewer'), str(out), '--no-clip', '--no-hud',
                              FAKE_TICK='1999')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), f'unexpected replay tick in {out}/full.log')

    def test_usage(self) -> None:
        for args in ([], ['-'], ['-', 'out', '--bogus']):
            with self.subTest(args=args):
                result = self.shotset(*args)
                self.assertEqual(result.returncode, 2)
                self.assertTrue(result.stderr.startswith('Usage:\n  tools/viewer/shotset'), result.stderr)
                self.assertEqual(self.fx.calls(), [])

    def test_needs_python(self) -> None:
        result = self.shotset('-', 'out', PYTHON=str(self.fx.tmp / 'nope'))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.strip(), f'repository Python unavailable: {self.fx.tmp}/nope')


class AbMergePins(PinCase):
    """ab_merge against a scratch origin with a stub shotset that logs its arguments."""

    STUB = '''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
with open(os.environ['FAKE_LOG'], 'a') as stream:
    stream.write(json.dumps({'who': 'shotset', 'args': sys.argv[1:], 'cwd': os.getcwd(),
                             'side': Path('side.txt').read_text().strip()}) + '\\n')
if sys.argv[1] == '-':
    print('framing reference: x')
    print('framing full: S0 960,540')
    print('WARNING: framing drift in full: S0 moved 30 px from 930,540', file=sys.stderr)
    print('noise')
    sys.exit(0)
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for camera, hits in (('full', 12), ('follow_s0', 11), ('seat_3244', 10)):
    (out / f'measure_{camera}.txt').write_text(f'{camera}: {hits}/12 pass-band checks hold\\n')
print('shotset ran')
'''

    def setUp(self) -> None:
        super().setUp()
        fx = self.fx
        self.origin = fx.tmp / 'origin.git'
        self.main = fx.tmp / 'main'
        git = ['git', '-c', 'user.name=t', '-c', 'user.email=t@example.com', '-c', 'core.hooksPath=/dev/null']
        self.git = git
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', str(self.origin)], check=True)
        subprocess.run(['git', 'clone', '-q', str(self.origin), str(self.main)], check=True,
                       capture_output=True)
        relative, _ = AB_MERGE
        (self.main / 'tools/viewer').mkdir(parents=True)
        (self.main / 'thaw-viewer').mkdir()
        (self.main / 'thaw-viewer/Cargo.toml').write_text('[package]\n')
        shutil.copy(ROOT / relative, self.main / relative)
        self.add_stub('shotset.sh', 'A')
        subprocess.run([*git, '-C', str(self.main), 'add', '-A'], check=True)
        subprocess.run([*git, '-C', str(self.main), 'commit', '-qm', 'base'], check=True)
        subprocess.run([*git, '-C', str(self.main), 'push', '-q', 'origin', 'main'], check=True,
                       capture_output=True)
        subprocess.run([*git, '-C', str(self.main), 'checkout', '-qb', 'wip/look-snow'], check=True)
        (self.main / 'side.txt').write_text('B\n')
        subprocess.run([*git, '-C', str(self.main), 'commit', '-qam', 'branch'], check=True)
        subprocess.run([*git, '-C', str(self.main), 'push', '-q', 'origin', 'wip/look-snow'], check=True,
                       capture_output=True)
        subprocess.run([*git, '-C', str(self.main), 'checkout', '-q', 'main'], check=True)
        self.env = dict(fx.env, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@example.com',
                        GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@example.com',
                        GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
        self.env.pop('CARGO_TARGET_DIR', None)

    def add_stub(self, name: str, side: str) -> None:
        stub = self.main / 'tools/viewer' / name
        stub.write_text(self.STUB)
        stub.chmod(0o755)
        (self.main / 'side.txt').write_text(side + '\n')

    def ab_merge(self, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([*command(AB_MERGE, self.main), *args], env=dict(self.env, **env),
                              capture_output=True, text=True, timeout=300)

    def normalize_record(self, record: dict[str, object]) -> dict[str, object]:
        text = json.dumps(record)
        for rev in sorted({m for m in re.findall(r'\b[0-9a-f]{7,40}\b', text)}, key=len, reverse=True):
            text = text.replace(rev, '<REV>')
        return json.loads(text)

    def test_ab_run(self) -> None:
        result = self.ab_merge('wip/look-snow', 'snow1')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        record = self.normalize_record(self.summary(result, None))
        record['summary'] = (self.fx.shared / 'ab/snow1.summary').read_text().splitlines()
        record['shared'] = sorted(str(p.relative_to(self.fx.shared)) for p in self.fx.shared.rglob('*')
                                  if p.is_file())
        record['built'] = [self.fx.normalize((self.fx.shared / f'ab_snow1_{s}.bin').read_text())
                           for s in 'AB']
        self.check_pin('ab_merge_run', self.normalize_record(record))
        self.assertIn('== A', record['stdout'])
        self.assertIn('seat_3244 10/12', record['stdout'])

    def test_ab_compare_and_targets(self) -> None:
        targets = self.fx.tmp / 'targets'
        result = self.ab_merge('wip/look-snow', 'snow2', AB_BEFORE='/before', AB_TARGET='/target',
                               THAW_AB_TARGETS=str(targets))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        shotset = [c for c in self.fx.calls() if c['who'] == 'shotset' and c['args'][0] != '-']
        self.assertEqual([c['args'][2:] for c in shotset],
                         [['--no-clip', '--no-hud', '--compare', '/before', '/target']] * 2)
        self.assertEqual([c['side'] for c in shotset], ['A', 'B'])
        self.assertTrue((targets / 'look-snow/release/thaw-viewer').exists())

    def test_build_failure(self) -> None:
        result = self.ab_merge('wip/look-snow', 'snow3', FAKE_BUILD_FAIL='../side.txt')
        self.assertEqual(result.returncode, 4)
        self.assertEqual(result.stdout.splitlines()[-1], 'BUILD FAILED (A)')

    def test_merge_conflict(self) -> None:
        subprocess.run([*self.git, '-C', str(self.main), 'checkout', '-q', 'main'], check=True)
        (self.main / 'side.txt').write_text('C\n')
        subprocess.run([*self.git, '-C', str(self.main), 'commit', '-qam', 'conflict'], check=True)
        subprocess.run([*self.git, '-C', str(self.main), 'push', '-q', 'origin', 'main'], check=True,
                       capture_output=True)
        result = self.ab_merge('wip/look-snow', 'snow4')
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout.splitlines()[-1], 'MERGE CONFLICT')
        self.assertTrue((self.fx.shared / 'ab_snow4_A.bin').exists())
        self.assertFalse((self.fx.shared / 'ab_snow4_B.bin').exists())

    def test_prefers_the_python_shotset(self) -> None:
        stub = self.main / 'tools/viewer/shotset.py'
        stub.write_text(self.STUB.replace("'who': 'shotset'", "'who': 'shotset.py'"))
        subprocess.run([*self.git, '-C', str(self.main), 'add', '-A'], check=True)
        subprocess.run([*self.git, '-C', str(self.main), 'commit', '-qm', 'port'], check=True)
        subprocess.run([*self.git, '-C', str(self.main), 'push', '-q', 'origin', 'main'], check=True,
                       capture_output=True)
        result = self.ab_merge('wip/look-snow', 'snow5')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual([c['who'] for c in self.fx.calls() if c['who'].startswith('shotset')],
                         ['shotset.py'] * 3)
        self.assertIn('follow_s0 11/12', result.stdout.splitlines())

    def test_usage(self) -> None:
        result = self.ab_merge('only-one')
        self.assertEqual(result.returncode, 2)
        self.assertIn('Usage: tools/viewer/ab_merge', result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()

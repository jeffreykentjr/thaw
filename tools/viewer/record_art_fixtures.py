#!/usr/bin/env python3
"""Record the art fixtures and trim them into thaw-viewer/tests/art_fixtures/.

docs/reboot/art_design.md section 5 describes them. Free: the scripted
heuristic, synchronous, one action per tick, seed 1. No model calls.

    tools/viewer/record_art_fixtures.py            # all fixtures
    WORK=/tmp/art_rec tools/viewer/record_art_fixtures.py
    ONLY=repel tools/viewer/record_art_fixtures.py

Environment:
  WORK      where the full recordings go (default: a new temp dir). The fog
            run's full stride-1 recording is also the 18000-tick
            performance recording (art_design.md section 5).
  PYTHON    Python with pyzmq and msgpack (default: .venv/bin/python)
  SIM       thaw-sim binary (default: target/release/thaw-sim, built here)
  ONLY      record only this fixture: fauna, thaw, fog, repel, pacing,
            pacing3, quake, worldstate, pollution, floodroute, corruption,
            seatweather, deplete, scalem4
  PACING_FROM, PACING_TO  the art_pacing window (default 0 to 1500)

Outputs (committed, each under 3 MB):
  art_fauna.thawrec     test_viewer_fauna, ticks 0..3096 every 4: thaw,
                        floods, fauna
  art_thaw.thawrec      thaw_econ133_1x, ticks 6000..12000 every 16: the front
  art_fog.thawrec       heuristic_comms_FOGR60_k16, ticks 2800..4000 every 2:
                        fog views and messages
  art_repel.thawrec     test_viewer_repel, ticks 0..1340 every 2: leviathans
                        (repelled and departing), stalkers, a grazer
  art_pacing.thawrec    test_viewer_pacing, a window every 2 ticks: actions
                        at 1x durations, for the viewer's action beats
  art_pacing3.thawrec   test_viewer_pacing3, the same with three scientists
                        (ticks 300..1500 every 2), so the third suit (the
                        biologist, S2) is on screen
  art_quake.thawrec     quake_repair_dev to tick 900 with scientist 0 walked
                        into the quake's zone (tools/viewer/quake_demo.py):
                        the quake at tick 570, for the rubble
  art_worldstate.thawrec  route_storm_dev with scheduled events and three
                        scripted scientists (tools/viewer/worldstate_demo.py),
                        ticks 1..1200 every 2: a route storm, a cold snap,
                        pollution from a vent that spreads and is cleaned,
                        a flood that rises and recedes, a relay built,
                        damaged by a quake and repaired, a corrupted and
                        quarantined scientist, and the station's heat failing
  art_pollution_cleanup.thawrec  pollution_cleanup_event_dev, all 30 ticks:
                        a vent gather raises pollution in the outpost zone
                        and the scheduled cleanup event at tick 8 lowers it
                        (the level also falls with no event at ticks 11
                        and 25, which must draw no cleanup beat)
  art_flood_route.thawrec  flood_route_supply_dev, ticks 1..600 every 2:
                        the flood closes route 0 at tick 120 while the
                        scientist hauls ore around it
  art_corruption.thawrec  corr_quarantine_power_dev, ticks 4200..7200 every
                        8: scientist 1 goes from mimic to sabotage (4278)
                        to assimilated (6678), spoiled deposits, and the
                        station's power failing at 7126
  ../seat_fixtures/session_weather.jsonl  a human-seat session (the seat
                        bot beside a scripted teammate) on route_storm_dev
                        with a cold snap over the station from tick 60 and
                        over zone 2 from tick 200: weather in a seat view
Also recorded for screenshots (not committed; large):
  deplete_1x (plague and depletion), scalem4_1x (four scientists).

A failed step stops the run with its exit status.
tools/viewer/test_record_art_fixtures_port.py runs it against offline fakes.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from typing import Sequence

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'thaw-viewer/tests/art_fixtures'
SEAT_WEATHER = '''
[weather]
[[weather.events]]
start_tick = 60
end_tick = 1100
zone_id = 0
energy_drain_per_tick = 0.02
comm_range_multiplier = 0.5

[[weather.events]]
start_tick = 200
end_tick = 900
zone_id = 2
energy_drain_per_tick = 0.02
comm_range_multiplier = 0.5
'''


class StepFailed(Exception):
    def __init__(self, returncode: int) -> None:
        self.returncode = returncode


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        return probe.getsockname()[1]


class Recorder:
    def __init__(self, python: str, sim: str, work: Path) -> None:
        self.python, self.sim, self.work = python, sim, work

    def run(self, args: list[str], cwd: Path | None = None, quiet: bool = False,
            env: dict[str, str] | None = None) -> None:
        """Run PYTHON ARGS; a failure stops the whole run."""
        sys.stdout.flush()
        rc = subprocess.run([self.python, *args], cwd=cwd, env=None if env is None else dict(os.environ, **env),
                            stdout=subprocess.DEVNULL if quiet else None).returncode
        if rc != 0:
            raise StepFailed(rc)

    def sim_env(self, **extra: str) -> dict[str, str]:
        return {'THAW_SIM_BINARY': self.sim, **extra}

    def trim(self, name: str, fixture: str, *window: str, source: Path | None = None) -> None:
        self.run([str(ROOT / 'tools/viewer/trim_recording.py'), str(source or self.work / f'{name}.thawrec'),
                  str(OUT / fixture), *window])

    def spectated(self, name: str, config: str, driver: list[str], **extra: str) -> None:
        """Record the spectator stream to WORK/NAME.thawrec while DRIVER runs CONFIG."""
        port = free_port()
        sys.stdout.flush()
        recorder = subprocess.Popen([self.python, str(ROOT / 'tools/viewer/record_spectator.py'),
                                     f'tcp://127.0.0.1:{port}', '-o', str(self.work / f'{name}.thawrec'),
                                     '--idle-timeout', '30'])
        try:
            time.sleep(1)
            self.run(driver, cwd=ROOT, quiet=True, env=self.sim_env(
                **extra, THAW_SIM_EXTRA_ARGS=f'--zmq-spectate tcp://127.0.0.1:{port} --spectate-name {config} '
                                             '--spectate-every 1'))
        except StepFailed:
            recorder.kill()
            recorder.wait()
            raise
        rc = recorder.wait()
        if rc != 0:
            raise StepFailed(rc)

    def record(self, config: str, name: str) -> None:
        """The heuristic on CONFIG with the spectator stream recorded at stride 1."""
        self.spectated(name, config, ['tools/baselines/heuristic_agent.py', '--config', config, '--seed', '1',
                                      '--synchronous', '--no-realtime', '--action-interval-ticks', '1'],
                       THAW_METRICS_PATH=str(self.work / f'{name}.metrics.bin'))

    def seat_weather(self) -> None:
        """A seat session, not a spectator recording: the seat view draws weather
        from the seat's own observations. The config is route_storm_dev plus two
        cold snaps, written under a unique name and removed afterwards."""
        config = f'zz_test_seatweather_{os.getpid()}'
        path = ROOT / 'episodes' / f'{config}.toml'
        path.write_text((ROOT / 'episodes/route_storm_dev.toml').read_text() + SEAT_WEATHER)
        try:
            self.run(['tools/baselines/llm_agent.py', '--provider', 'fake', '--model', 'openai.gpt-5.6-fake',
                      '--config', config, '--seed', '1', '--synchronous', '--no-realtime',
                      '--sync-tool-mode', 'nonblocking', '--architecture', 'per-agent',
                      '--fake-policy', 'heuristic-mem', '--max-steps', '120', '--per-agent-serial',
                      '--messaging', 'on', '--scripted-seat', '1:heuristic-comms', '--human-seat', '0',
                      '--seat-bot', 'heuristic-comms', '--seat-pace-tps', '0', '--assigned-latency-ticks', '16',
                      '--step-log', str(self.work / 'seatweather.jsonl')],
                     cwd=ROOT, quiet=True, env=self.sim_env())
        finally:
            path.unlink(missing_ok=True)
        self.run([str(ROOT / 'tools/viewer/seat_session_fixture.py'),
                  str(self.work / 'seatweather.jsonl.seat_io.jsonl'),
                  str(ROOT / 'thaw-viewer/tests/seat_fixtures/session_weather.jsonl')])


def record_all(rec: Recorder, only: str) -> None:
    def want(name: str) -> bool:
        return not only or only == name

    if want('fauna'):
        rec.record('test_viewer_fauna', 'fauna')
        rec.trim('fauna', 'art_fauna.thawrec', '--every', '4')
    if want('thaw'):
        rec.record('thaw_econ133_1x', 'thaw')
        rec.trim('thaw', 'art_thaw.thawrec', '--from', '6000', '--to', '12000', '--every', '16')
    if want('fog'):
        rec.run(['tools/viewer/record_cell.py', '--cell', 'heuristic_comms_FOGR60_k16', '--seed', '1',
                 '--out-dir', str(rec.work / 'fog'), '--family', 'fog', '--scripted-k-grid', '16', '--no-sidecar'],
                cwd=ROOT, env=rec.sim_env())
        found = sorted((rec.work / 'fog').glob('*/recordings/*.thawrec'))
        if not found:
            print(f'no fog recording under {rec.work / "fog"}', file=sys.stderr)
            raise StepFailed(1)
        (rec.work / 'fog.thawrec').write_bytes(found[0].read_bytes())
        rec.trim('fog', 'art_fog.thawrec', '--from', '2800', '--to', '4000', '--every', '2')
    if want('repel'):
        # A scripted driver instead of the heuristic, which neither repels
        # together nor stands still where a stalker lurks.
        rec.spectated('repel', 'test_viewer_repel', ['tools/viewer/fauna_fixture_driver.py', '--until', '1500'])
        rec.trim('repel', 'art_repel.thawrec', '--to', '1340', '--every', '2')
    if want('pacing'):
        rec.record('test_viewer_pacing', 'pacing')
        rec.trim('pacing', 'art_pacing.thawrec', '--from', os.environ.get('PACING_FROM') or '0',
                 '--to', os.environ.get('PACING_TO') or '1500', '--every', '2')
    if want('pacing3'):
        rec.record('test_viewer_pacing3', 'pacing3')
        rec.trim('pacing3', 'art_pacing3.thawrec', '--from', '300', '--to', '1500', '--every', '2')
    if want('quake'):
        rec.run(['tools/viewer/quake_demo.py', '--out', str(OUT / 'art_quake.thawrec')], cwd=ROOT,
                env=rec.sim_env())
    if want('worldstate'):
        rec.run(['tools/viewer/worldstate_demo.py', '--out', str(rec.work / 'worldstate.thawrec')], cwd=ROOT,
                env=rec.sim_env())
        rec.trim('worldstate', 'art_worldstate.thawrec', '--to', '1200', '--every', '2')
    if want('pollution'):
        rec.record('pollution_cleanup_event_dev', 'pollution')
        (OUT / 'art_pollution_cleanup.thawrec').write_bytes((rec.work / 'pollution.thawrec').read_bytes())
    if want('floodroute'):
        rec.record('flood_route_supply_dev', 'floodroute')
        rec.trim('floodroute', 'art_flood_route.thawrec', '--every', '2')
    if want('corruption'):
        rec.record('corr_quarantine_power_dev', 'corruption')
        rec.trim('corruption', 'art_corruption.thawrec', '--from', '4200', '--to', '7200', '--every', '8')
    if want('seatweather'):
        rec.seat_weather()
    if want('deplete'):
        rec.record('deplete_1x', 'deplete')
    if want('scalem4'):
        rec.record('scalem4_1x', 'scalem4')


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split('\n\n', 1)[1])
    parser.parse_args(argv)
    work = Path(os.environ.get('WORK') or tempfile.mkdtemp(prefix='thaw_art_rec.'))
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    sim = os.environ.get('SIM')
    if not sim:
        sys.stdout.flush()
        rc = subprocess.run(['cargo', 'build', '--release', '-p', 'thaw-sim'], cwd=ROOT).returncode
        if rc != 0:
            return rc
        sim = str(ROOT / 'target/release/thaw-sim')
    OUT.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    try:
        record_all(Recorder(python, sim, work), os.environ.get('ONLY', ''))
    except StepFailed as failure:
        return failure.returncode
    sys.stdout.flush()
    subprocess.run(['ls', '-l', str(OUT)])
    print(f'full recordings in {work}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

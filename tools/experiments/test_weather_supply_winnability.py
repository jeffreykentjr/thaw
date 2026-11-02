"""Completing baselines and preset weather world under a development clock.

These are authoring witnesses, outside calibration denominators. The fixed
one-second draws do not establish holding under either hosted timing pool.
Run locally with: .venv/bin/python -m pytest -q -m local_validation <this file>.
"""
import hashlib
import json
from pathlib import Path

import pytest
from openreward import sim_manager
from tools.experiments import run_weather_supply as weather

pytestmark = [pytest.mark.local_validation]


def test_unmodified_baselines_and_easier_weather_world_complete_from_public_inputs(tmp_path):
    try:binary=Path(sim_manager._find_thaw_sim_binary())
    except FileNotFoundError:pytest.skip('build matching simulator first')
    jobs=[]
    for design in weather.DESIGNS:
        for world in weather.WORLDS:
            # Initial weather-on is a calibration candidate, not an admitted
            # completing reference. Its input/replay path has the short tests;
            # both complete failed development playthroughs remain retained.
            if design=='initial' and world=='on':continue
            cell=next(c for c in weather.planned_cells(design,rehearsal=True)
                      if c['policy']=='surface-weather' and c['world']==world)
            cell.update(seed=9009,sampler_seed=13009,max_steps=20000)
            out=tmp_path/cell['config'];source=out/'sources';source.mkdir(parents=True)
            values=[1000.]
            pool=dict(kind='injected_latency_draws',model=cell['model'],source_architecture='per-agent',n=1,
                values_ms=values,values_sha256=hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest())
            (source/(cell['condition']+'.json')).write_text(json.dumps(pool))
            jobs.append((cell,out,binary))
    # CI runs another test file beside this one on a two-core host. Three
    # concurrent full-horizon sims here can starve each other and hit the unchanged
    # 300-second command timeout. Keep every world and assertion, one sim at a time.
    rows=[weather.run_cell(*args) for args in jobs]
    for row in rows:
        assert 'error' not in row, row.get('error')
        assert row['outcome']=='win' and row['survival_ticks']==weather.HORIZON,row
        assert not row['censored'] and row['replay_passed'] and row['successful_power_deposits']>0
        assert row['first_power_departure']['target_zone']==(4 if row['world']=='on' else 3)

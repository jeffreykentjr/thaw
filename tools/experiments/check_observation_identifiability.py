#!/usr/bin/env python3
"""Free observation-only checks, without claiming task or model admission.

A matched pair of hidden research effects must remain indistinguishable through
commitment, then reveal different outcomes. A scripted cache observer must
identify a spoilage interval within a declared finite hypothesis class before
taking the stock.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import sys

import toml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.python_api import ThawMultiSeat


def consistent_intervals(readings, candidates=(2, 5)):
    """Infer only from tick/quantity observations of one untouched cache stack."""
    if (not candidates or any(type(period) is not int or period < 1 for period in candidates)
            or len(set(candidates)) != len(candidates)):
        raise ValueError('spoilage hypotheses must be distinct positive integer intervals')
    if any(not isinstance(row, dict) or type(row.get('tick')) is not int or row['tick'] < 1
           or type(row.get('quantity')) is not int or row['quantity'] < 0 for row in readings):
        raise ValueError('spoilage inference requires positive integer ticks and nonnegative quantities')
    remaining = set(candidates)
    for before, after in zip(readings, readings[1:]):
        if after['tick'] <= before['tick']:
            raise ValueError('spoilage inference requires strictly increasing observation ticks')
        remaining = {period for period in remaining
                     if after['quantity'] == max(0, before['quantity']
                        - (after['tick'] // period - before['tick'] // period))}
    return sorted(remaining)


def quantity(obs):
    return sum(slot['quantity'] for slot in obs['raw_cache']['slots']
               if slot.get('item_type') == 'GeothermalOre')


def play(config, *, research, observation_stride=1, candidates=tuple(range(1, 11))):
    """A fixed probe policy uses only offered actions and its own observations."""
    if type(observation_stride) is not int or observation_stride < 1:
        raise ValueError('observation stride must be a positive integer')
    trace, actions = [], []
    with ThawMultiSeat() as env:
        turn = env.reset(str(config), seed=101)
        info = env.episode_info
        phase = 'gather'
        readings = []
        precommit = None
        for _ in range(90):
            obs = turn.observations[0]
            trace.append(deepcopy(obs))
            offers = obs['available_actions']
            inventory = obs['self_state']['inventory']
            command = None
            if phase == 'gather':
                node = next((offer['node_id'] for offer in offers['can_gather']
                             if offer['resource_type'] == 'GeothermalOre'), None)
                if node is None:
                    raise ValueError('probe has no legal geothermal Gather offer')
                command = {'Gather': {'resource_node': node}}
                phase = 'wait_raw'
            elif phase == 'wait_raw':
                raw = next((slot['slot_index'] for slot in inventory
                            if slot.get('item_type') == 'GeothermalOre'), None)
                if raw is not None:
                    if research:
                        station = next((offer['station_id'] for offer in offers['can_process']
                                        if raw in offer['processable_inventory_slots']), None)
                        if station is None:
                            raise ValueError('probe has no legal Process offer')
                        command = {'Process': {'input_slot': raw, 'station': station}}
                        phase = 'wait_good'
                    else:
                        if raw not in offers['can_store_raw']:
                            raise ValueError('probe has no legal StoreRaw offer')
                        command = {'StoreRaw': {'slot': raw}}
                        phase = 'observe_cache'
            elif phase == 'wait_good':
                good = next((slot['slot_index'] for slot in inventory
                             if slot.get('item_type') == 'HeatCell'), None)
                if good is not None:
                    target = next((offer['target_id'] for offer in offers['can_deposit']
                                   if good in offer['depositable_inventory_slots']
                                   and 'HeatCell' in offer['accepts']), None)
                    if target is None:
                        raise ValueError('probe has no legal Deposit offer')
                    command = {'Deposit': {'target': target, 'slot': good}}
                    precommit = len(trace)
                    phase = 'wait_reveal'
            elif phase == 'wait_reveal':
                if obs.get('research_revealed_effects'):
                    return dict(episode_info=info, observations=trace, actions=actions,
                                precommit_observations=precommit, revealed=obs['research_revealed_effects'])
            elif phase == 'observe_cache':
                readings.append(dict(tick=obs['tick'], quantity=quantity(obs)))
                remaining = consistent_intervals(readings, candidates)
                if not remaining:
                    raise ValueError('no candidate spoilage rule explains observations')
                if len(remaining) == 1:
                    return dict(episode_info=info, observations=trace, actions=actions,
                                readings=readings, inferred_interval=remaining[0],
                                inference_tick=obs['tick'], stock_taken=False)
            if command is not None:
                actions.append(dict(tick=obs['tick'], command=command))
            turn = env.step({0: command} if command is not None else {})
            if phase == 'observe_cache' and command is None:
                for _ in range(observation_stride - 1):
                    if turn.terminated:
                        break
                    turn = env.step({})
            if turn.terminated:
                break
    raise ValueError(f'observation probe stalled in {phase}')


def check(out, binary):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    os.environ['THAW_SIM_BINARY'] = str(binary.resolve())
    os.environ.pop('THAW_SIM_EXTRA_ARGS', None)
    os.environ.pop('THAW_METRICS_PATH', None)
    os.environ.pop('THAW_METRICS_DIR', None)
    base = toml.load(ROOT / 'episodes/cache_shelf_life_dev.toml')
    base['params']['process_duration'] = 3
    hidden = toml.load(ROOT / 'episodes/hidden_research_dev.toml')['tech_tree']
    research, spoilage = [], []
    for multiplier in (.25, .75):
        config = deepcopy(base)
        config['tech_tree'] = deepcopy(hidden)
        config['outpost']['thermal']['drain_rate'] = .05
        config['tech_tree']['nodes'][1]['effect']['multiplier'] = multiplier
        directory = out / f'hidden_{multiplier}'
        directory.mkdir()
        path = directory / 'episode.toml'
        path.write_text(toml.dumps(config))
        research.append(play(path, research=True))
    a, b = research
    if (a['episode_info'] != b['episode_info']
            or a['actions'] != b['actions']
            or a['precommit_observations'] != b['precommit_observations']
            or a['observations'][:a['precommit_observations']]
               != b['observations'][:b['precommit_observations']]
            or a['revealed'] == b['revealed']):
        raise ValueError('hidden-effect pair is distinguishable before commitment or fails to reveal')
    for interval in (2, 5):
        config = deepcopy(base)
        config['outpost']['raw_cache_spoilage_by_item']['GeothermalOre'] = interval
        directory = out / f'spoilage_{interval}'
        directory.mkdir()
        path = directory / 'episode.toml'
        path.write_text(toml.dumps(config))
        row = play(path, research=False)
        if row['inferred_interval'] != interval:
            raise ValueError('observation-only policy identified the wrong interval')
        spoilage.append(row)
    report = dict(simulator_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
        model_calls=0, cost_usd=0, benchmark_admitted=False,
        hidden_outcome=dict(status='indistinguishable_on_observed_precommit_history',
            scope='paired hidden thermal effects under this fixed legal probe; no precommit inference claim',
            runs=research),
        spoilage=dict(status='candidate_intervals_identified_before_take',
            scope='finite integer hypotheses 1 through 10, actual intervals 2 and 5, untouched geothermal stack; no task-difficulty claim',
            candidate_intervals=list(range(1, 11)),
            runs=spoilage))
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--sim-binary', type=Path, required=True)
    args = parser.parse_args()
    check(args.out_dir, args.sim_binary)
    print('Hidden outcomes remain ambiguous before commitment; spoilage candidates identified; model cost USD 0')


if __name__ == '__main__':
    main()

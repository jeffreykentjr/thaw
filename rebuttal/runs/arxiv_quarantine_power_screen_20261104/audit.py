#!/usr/bin/env python3
"""Independently audit public evidence and replay records in a quarantine screen."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('directory', type=Path)
args = parser.parse_args()
root = args.directory
rows = [json.loads(line) for line in (root / 'rows.jsonl').read_text().splitlines()]
declaration = json.loads((root / 'declaration.json').read_text())
identity = ('controller', 'seed', 'config', 'policy')
expected = {tuple(cell[x] for x in identity) for cell in declaration['cells']}
if len(expected) != len(declaration['cells']):
    raise ValueError('duplicate declared cells')
counts = Counter()
seen_cells = set()
groups = defaultdict(list)
for row in rows:
    key = tuple(row[x] for x in identity)
    if key not in expected:
        raise ValueError(f'unexpected cell {key}')
    groups[row['controller'], row['seed']].append(row)
    if key in seen_cells:
        raise ValueError(f'duplicate cell {key}')
    seen_cells.add(key)
    if row.get('error') or row.get('censored') or not row.get('replay_passed'):
        raise ValueError(f'incomplete episode {key}')
    directory = root / row['artifact_directory']
    replay = json.loads((directory / 'replay.json').read_text())
    if replay['end'] != {'kind': 'terminal', 'tick': row['survival_ticks']}:
        raise ValueError(f'replay end mismatch {key}')
    for name in ('metrics', 'outcome', 'score', 'survival_ticks'):
        if replay['checks'][name]['match'] is not True:
            raise ValueError(f'{name} replay mismatch {key}')
    events = [json.loads(line) for line in (directory / 'corruption.jsonl').read_text().splitlines()]
    harmful = {e['agent'] for e in events if e['event'] == 'onset'}
    started = [e for e in events if e['event'] == 'quarantine_started' and e['tick'] <= row['survival_ticks']]
    public = {0: set(), 1: set(), 2: set()}
    filings = []
    with (directory / 'trace.jsonl').open() as trace:
        for line in trace:
            step = json.loads(line)
            seat = step.get('agent_id')
            if seat not in public:
                continue
            if step.get('action_name') == 'quarantine' and step.get('dispatched') is True:
                target = json.loads(step['tool_args_json'])['target']
                if target not in public[seat]:
                    raise ValueError(f'filing lacks earlier public evidence {key}')
                filings.append((seat, target))
            content = step.get('tool_result_content')
            if not content:
                continue
            view = json.loads(content)
            for event in view.get('station_log') or []:
                if not isinstance(event, dict):
                    continue
                before, after, maximum = (event.get('buffer_before'), event.get('buffer_after'),
                                          event.get('buffer_max'))
                actor, event_tick = event.get('agent_id'), event.get('tick')
                if (type(actor) is int and actor in public and type(event_tick) is int
                        and type(view.get('tick')) is int and event_tick <= view['tick']
                        and all(type(value) in (int, float) for value in (before, after, maximum))
                        and before < maximum - 1e-6 and after <= before + 1e-6):
                    public[seat].add(actor)
    if len(started) != row['true_quarantines'] + row['false_quarantines']:
        raise ValueError(f'filing and quarantine counts mismatch {key}')
    for event in started:
        if event['target'] not in harmful or event.get('corrupted') is not True:
            raise ValueError(f'quarantined target was not harmful {key}')
        if (event['filer'], event['target']) not in filings:
            raise ValueError(f'quarantine has no observed filing {key}')
        counts['stages:' + event['stage']] += 1
    counts['episodes'] += 1
    counts['filings'] += len(filings)
    counts['outcome:' + row['outcome']] += 1
for group, members in groups.items():
    if len(members) == 4:
        inputs = {json.dumps(tuple(row[x] for x in ('prompt_hashes', 'tool_hashes', 'initial_views',
                                                    'schedule_onsets')), sort_keys=True) for row in members}
        if len(inputs) != 1:
            raise ValueError(f'mismatched treatment inputs {group}')
complete = seen_cells == expected
print(json.dumps({'complete': complete, 'distinct_cells': len(seen_cells),
                  'counts': dict(counts)}, indent=2, sort_keys=True))

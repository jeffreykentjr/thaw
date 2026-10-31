#!/usr/bin/env python3
"""Inspect scripted repel participants and quarantine stages from retained logs.

This is a readout of the free reference sweep, not model evidence. The first
reference gate and its failure decisions remain unchanged.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[3]
BATCH = Path(__file__).resolve().parent


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def inspect():
    declaration = json.loads((BATCH / 'round1/declaration.json').read_text())
    rows = read_jsonl(BATCH / 'round1/rows.jsonl')
    keys = [(row['config'], row['controller'], row['k'], row['seed']) for row in rows]
    if len(set(keys)) != len(keys) or set(keys) != {tuple(cell) for cell in declaration['cells']}:
        raise ValueError('mechanism readout requires every declared reference episode exactly once')
    groups = defaultdict(list)
    for row in rows:
        if 'error' in row:
            raise ValueError('mechanism readout cannot silently omit an invalid reference episode')
        directory = BATCH / 'round1' / row['artifact_directory']
        with (ROOT / 'episodes' / f"{row['config']}.toml").open('rb') as handle:
            config = tomllib.load(handle)
        horizon = row['survival_ticks']
        fauna = [event for event in read_jsonl(directory / 'fauna.jsonl') if event['tick'] <= horizon]
        corruption = [event for event in read_jsonl(directory / 'corruption.jsonl') if event['tick'] <= horizon]
        latest, repels = {}, []
        for event in fauna:
            if event['event'] == 'repel_complete' and event.get('counted') is True:
                latest[(event['fauna_id'], event['agent'])] = event['tick']
            if event['event'] == 'leviathan_repelled':
                ids = event['contributors']
                if (any(type(aid) is not int or not 0 <= aid < config['agents']['count'] for aid in ids)
                        or len(ids) != len(set(ids)) or len(ids) < config['fauna']['repel_threshold']):
                    raise ValueError('invalid participant attribution')
                window = config['fauna']['repel_window']
                observed = {aid for (fid, aid), tick in latest.items()
                            if fid == event['fauna_id'] and 0 <= event['tick'] - tick < window}
                if set(ids) != observed:
                    raise ValueError('repel contributors disagree with completed actions in the active window')
                repels.append(dict(tick=event['tick'], fauna_id=event['fauna_id'], contributors=ids))
        started = [event for event in corruption if event['event'] == 'quarantine_started']
        correct = [event for event in started if event['corrupted'] and not event['pre_onset']]
        false = [event for event in started if not event['corrupted'] or event['pre_onset']]
        stages = Counter(event['stage'] for event in correct)
        if set(stages) - {'mimic', 'sabotage', 'assimilated'}:
            raise ValueError('unknown quarantine stage')
        groups[(row['config'], row['controller'], row['k'])].append(dict(
            seed=row['seed'], scored_ticks=horizon, survival_fraction=row['survival_fraction'],
            repels=repels, correct_quarantines_by_start_stage=dict(stages),
            false_quarantines=len(false), correct_quarantine_events=correct,
            spoiled_deposits=sum(event['event'] == 'deposit_spoiled' for event in corruption)))
    arms = []
    for (config, policy, k), episodes in sorted(groups.items()):
        stages = Counter()
        for episode in episodes:
            stages.update(episode['correct_quarantines_by_start_stage'])
        arms.append(dict(config=config, policy=policy, nominal_k=k, episodes=len(episodes),
            episodes_with_repel=sum(bool(episode['repels']) for episode in episodes),
            repels=sum(len(episode['repels']) for episode in episodes),
            episodes_with_correct_quarantine=sum(bool(episode['correct_quarantine_events']) for episode in episodes),
            correct_quarantines_by_start_stage=dict(stages),
            false_quarantines=sum(episode['false_quarantines'] for episode in episodes),
            rows=sorted(episodes, key=lambda episode: episode['seed'])))
    return dict(scope='scripted reference behavior only; quarantine stage is at completed filing, not first suspicion',
                simulator_sha256=declaration['binary_sha256'], model_confirmation_admitted=False,
                episode_count=len(rows), arms=arms)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    text = json.dumps(inspect(), indent=2) + '\n'
    target = BATCH / 'mechanism_readouts.json'
    if args.check:
        if not target.is_file() or target.read_text() != text:
            raise SystemExit('mechanism readouts differ from retained events')
        print('scripted mechanism readouts: current')
    else:
        target.write_text(text)


if __name__ == '__main__':
    main()

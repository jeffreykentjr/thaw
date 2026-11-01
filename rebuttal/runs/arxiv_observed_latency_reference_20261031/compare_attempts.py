#!/usr/bin/env python3
"""Compare the excluded instrument attempt with the complete repaired repeat.

Protect the claim that the repair changed terminal recording, not scored worlds.
Keep both attempts; repeated seeds never become independent observations.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p/'tools/experiments/run_observed_latency_reference.py').is_file())
sys.path.insert(0, str(ROOT))
from tools.engine.witness import score_hash
from tools.experiments.behavior_scripted_ref import metrics_hash_nowall
from tools.experiments.run_level_matrix import parse_result
from tools.experiments.run_observed_latency_reference import planned_cells, summarize
from tools.experiments.behavior_metrics import DISPATCH_ACTIONS


def read(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]


def key(row):
    return row['condition'], row['rate'], row['seed']


def audit(batch, excluded, errors, hashes):
    original, repaired = batch/excluded, batch/'run_verified'
    declarations = [read(p/'declaration.json') for p in (original,repaired)]
    for field in ('cells','config','config_sha256','binary_sha256','source_pools','model_calls',
                  'cost_usd','model_confirmation_admitted'):
        if declarations[0][field] != declarations[1][field]:
            raise ValueError('repeat changed '+field)
    cohorts = [lines(p/'rows.jsonl') for p in (original,repaired)]
    expected = {key(c) for c in planned_cells()}
    for out,rows in zip((original,repaired),cohorts):
        if len(rows) != 72 or {key(r) for r in rows} != expected:
            raise ValueError('missing, duplicate or different repeat cells')
        if summarize(rows) != read(out/'report.json'):
            raise ValueError('report differs from retained rows')
        if any(r.get('model_calls') != 0 or r.get('cost_usd') != 0
               or r.get('tokens_are_synthetic') is not True for r in rows):
            raise ValueError('reference has undeclared calls, costs or token interpretation')
    if sum('error' in r for r in cohorts[0]) != errors or any('error' in r for r in cohorts[1]):
        raise ValueError('original/repaired instrument status differs')
    if any(r.get('replay_passed') is not True for r in cohorts[1]):
        raise ValueError('unverified repaired cell')
    for p in (original/'sources').glob('*.json'):
        if p.read_bytes() != (repaired/'sources'/p.name).read_bytes():
            raise ValueError('repeat source bytes differ')
    retained_hashes = read(batch/hashes)
    actual_paths = {str(p.relative_to(original)) for p in original.rglob('*') if p.is_file()}
    if set(retained_hashes) != actual_paths:
        raise ValueError('original attempt file set differs')
    for rel,expected_hash in retained_hashes.items():
        with (original/rel).open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest() != expected_hash:
                raise ValueError('original file changed: '+rel)
    indexed = [{key(r):r for r in rows} for rows in cohorts]
    compared = []
    terminal_charge_differences = []
    for k in sorted(expected):
        old,new = (r[k] for r in indexed)
        dirs = [out/r['artifact_directory'] for out,r in ((original,old),(repaired,new))]
        results,traces = [],[]
        for directory in dirs:
            result,error = parse_result((directory/'runner.log').read_text())
            if error or result['outcome'] not in ('win','loss'):
                raise ValueError('comparison requires complete scored worlds')
            results.append(result); traces.append(lines(directory/'trace.jsonl')[1:])
        tick = results[0]['survival_ticks']
        if results[1]['survival_ticks'] != tick or score_hash(results[0]) != score_hash(results[1]):
            raise ValueError('scored world differs: '+str(k))
        metrics = [metrics_hash_nowall(d/'metrics.bin',up_to_tick=tick)[:2] for d in dirs]
        if metrics[0] != metrics[1] or metrics[0][1] != tick:
            raise ValueError('scored metrics differ: '+str(k))
        def commands(rows):
            return [(r['agent_id'],r['action_name'],r['tick_before'],r.get('tool_args_json'))
                    for r in rows if r.get('dispatched') is True
                    and r.get('action_name') in DISPATCH_ACTIONS | {'noop'} and r['tick_before'] < tick]
        if commands(traces[0]) != commands(traces[1]):
            raise ValueError('scored submitted commands differ: '+str(k))
        def draws(rows):
            streams={}
            for r in rows:
                if r.get('clock_billed') is True:
                    seat=-1 if old['architecture']=='centralized' else r['agent_id']
                    inp={a:b for a,b in r['clock_input'].items() if a!='measured_ms'}
                    streams.setdefault(seat,[]).append(inp)
            return streams
        before,after=map(draws,traces)
        if set(before) != set(after):
            raise ValueError('billed seats differ')
        for seat in before:
            n=min(len(before[seat]),len(after[seat]))
            for index,(a,b) in enumerate(zip(before[seat][:n],after[seat][:n])):
                sampled=lambda v:{f:x for f,x in v.items() if f not in ('charged_ticks','terminal_clipped')}
                if sampled(a) != sampled(b):
                    raise ValueError('common sampled delay/request/carry prefix differs: '+str(k))
                if a != b:
                    terminal_charge_differences.append(dict(condition=k[0],rate=k[1],seed=k[2],
                        seat=seat,draw=index,original=a,repaired=b))
        totals=lambda rows:{f:sum(r.get(f,0) or 0 for r in rows if r.get('model_response')) for f in
                           ('tokens_prompt','tokens_completion','tokens_cached','tokens_cache_write')}
        compared.append(dict(condition=k[0],rate=k[1],seed=k[2],outcome=results[0]['outcome'],
            scored_tick=tick,score_sha256=score_hash(results[0]),metrics_sha256=metrics[0][0],
            metric_records=metrics[0][1],scored_commands=len(commands(traces[0])),
            original_billed_windows={str(s):len(v) for s,v in before.items()},
            repaired_billed_windows={str(s):len(v) for s,v in after.items()},
            original_synthetic_tokens=totals(traces[0]),repaired_synthetic_tokens=totals(traces[1])))
    return dict(episodes=72,excluded_instrument_episodes=72,excluded_attempt=excluded, original_replay_failures=errors,
        original_files_unchanged=len(retained_hashes),all_scored_worlds_identical=True,
        all_scored_command_sequences_identical=True,all_common_sampled_delay_request_carry_prefixes_identical=True,
        terminal_charge_differences=terminal_charge_differences,
        whole_trace_counter_equality_claimed=False,model_calls=0,cost_usd=0,
        model_confirmation_admitted=False,cells=compared)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch-dir',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args();batch=args.batch_dir.resolve()
    result=dict(accepted_episodes=72, excluded_instrument_episodes=144, model_calls=0, cost_usd=0,
        model_confirmation_admitted=False, attempts=[
            audit(batch,'run',5,'original_sha256.json'),
            audit(batch,'run_repaired',1,'repaired_attempt_sha256.json')])
    output=args.batch_dir/'attempt_comparison.json'
    if args.check:
        if result != read(output):raise ValueError('attempt comparison differs')
        print('Both complete cell sets, original files and scored-world comparison verified')
    else:
        with output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()

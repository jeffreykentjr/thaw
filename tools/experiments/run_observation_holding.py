#!/usr/bin/env python3
"""Free baseline supply calibration using only rendered model tool inputs.

Freeze matched feedback/rotation scripts under two audited per-scientist delay
pools. A complete screen can pass its reference gates but never admit models.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import hashlib
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import re
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'tools/baselines'))

import llm_agent
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

POLICIES = ('surface-feedback','surface-rotation')
DESIGNS = {'initial': ('econ_m133_b50_1x',tuple(range(701,731))),
           'easier': ('level0_1x',tuple(range(801,831)))}
SETTINGS = dict(rate=8,minimum_effect=.10,competent_median_min=.9,
                bootstrap_seed=7301,bootstrap_repeats=2000,
                model_confirmation_admitted=False)

def validate_source_commit(commit):
    if not isinstance(commit,str) or re.fullmatch('[0-9a-f]{40}',commit) is None:
        raise ValueError('invalid holding producer revision')
    exists=subprocess.run(['git','rev-parse','--verify',commit+'^{commit}'],cwd=ROOT,capture_output=True)
    # Bind the complete Python policy/request/rendering source, without a
    # duplicate fingerprint registry or irrelevant documentation/test coupling.
    paths=[':(glob)tools/baselines/**/*.py',':(glob)openreward/**/*.py',
           ':(exclude,glob)**/test_*.py',':(exclude,glob)**/tests/**']
    difference=subprocess.run(['git','diff','--quiet',commit,'--',*paths],cwd=ROOT,capture_output=True)
    if exists.returncode or difference.returncode:
        raise ValueError('holding producer source is unavailable or incompatible')


def validate_visible_decisions(records,cell):
    """Reconstruct every decision from the preceding rendered result.

    Provider compaction removes the old tool history: its first following
    decision has no JSON result and must pay for Observe again. This validates
    internal consistency and the frozen source/interface, not authenticity of
    unsigned raw observations.
    """
    header=records[0]
    config_path=llm_agent.config_path_of(cell['config'])
    with config_path.open('rb') as stream:
        config=tomllib.load(stream)
    params=config.get('params',{})
    tools=llm_agent.build_tools(2,synchronous=True,sync_tool_mode='nonblocking',latency_replay=True,
        controlled_agent_id=0,gather_duration=params.get('gather_duration',15),
        process_duration=params.get('process_duration',30))
    digest=lambda value:hashlib.sha256(value.encode()).hexdigest()
    tool_sha=digest(json.dumps(tools,sort_keys=True,separators=(',',':')))
    if (header.get('reasoning_effort')!='medium'
            or header.get('mechanics_in_system_prompt') is not True
            or header.get('compaction_mode')!='tokens' or header.get('store') is not True
            or header.get('reasoning_replay')!='by_id' or header.get('tick_rate')!=2
            or header.get('observation_char_limit')!=llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
            or header.get('observation_instrument_version')!=llm_agent.OBSERVATION_INSTRUMENT_VERSION
            or header.get('world_details',False) is not cell.get('world_details',False)
            or header.get('tool_schema')!=tools or header.get('tool_schema_sha256')!=tool_sha
            or header.get('config_sha256')!=reference.sha(config_path)
            or not isinstance(header.get('system_prompt'),str)
            or header.get('system_prompt_sha256')!=digest(header['system_prompt'])):
        raise ValueError('holding frozen model interface differs')
    seats=header.get('per_agent')
    seat_tool_shas=[digest(json.dumps(llm_agent.build_tools(2,synchronous=True,sync_tool_mode='nonblocking',
        latency_replay=True,controlled_agent_id=aid,gather_duration=params.get('gather_duration',15),
        process_duration=params.get('process_duration',30)),sort_keys=True,separators=(',',':'))) for aid in (0,1)]
    if (not isinstance(seats,list) or [s.get('agent_id') for s in seats]!=[0,1]
            or seats[0].get('system_prompt_sha256')!=header['system_prompt_sha256']
            or any(s.get('tool_schema_sha256')!=seat_tool_shas[i] or 'scripted_seat' in s or 'human_seat' in s
                   or not isinstance(s.get('system_prompt'),str)
                   or s.get('system_prompt_sha256')!=digest(s['system_prompt'])
                   or not s['system_prompt'].startswith(f'ARCHITECTURE: per-agent. You control scientist {i} only.')
                   for i,s in enumerate(seats))):
        raise ValueError('holding per-scientist interfaces differ')
    latest={0:None,1:None};stopped=set();decisions=0
    for row in records[1:]:
        if ((row.get('clock_billed') is True)!=(row.get('model_response') is True)):
            raise ValueError('holding billed windows and model responses disagree')
        if row.get('model_response') is not True:
            if row.get('dispatched') is True or row.get('tool_result_content') is not None:
                raise ValueError('holding non-model row hides a command or visible result')
            continue
        aid=row.get('agent_id')
        if type(aid) is not int or aid not in latest or row.get('reasoning_effort')!='medium':
            raise ValueError('holding decision seat or reasoning effort differs')
        name=row.get('action_name');result=row.get('action_result')
        if name=='compaction':
            if (result!='compaction' or row.get('dispatched') is not False
                    or row.get('summary_failed') is not False or row.get('summary_status')!='completed'
                    or row.get('summary_error') is not None
                    or not isinstance(row.get('summary_text'),str) or not row['summary_text'].strip()
                    or llm_agent.summary_failed(row,row['summary_text'])):
                raise ValueError('malformed holding summary boundary')
            latest[aid]=None
            continue
        if aid in stopped or row.get('max_output_tokens')!=1024:
            raise ValueError('holding decision follows a stopped seat or changes its output cap')
        inputs=[] if latest[aid] is None else [dict(type='function_call_output',output=latest[aid])]
        expected=llm_agent.build_fake_policy(cell['policy'],2,agent_id=aid).decide(
            dict(instructions=seats[aid]['system_prompt'],input=inputs))
        try:args=json.loads(row.get('tool_args_json') or '{}')
        except (TypeError,ValueError) as exc:raise ValueError('invalid holding tool arguments') from exc
        undelivered=result in ('decision_not_landed','response_after_terminal')
        if expected!=(name,args) or row.get('action_valid') is not (
                False if undelivered else llm_agent.semantic_action_valid(result)):
            raise ValueError('holding decision differs from its visible inputs or validity')
        decisions+=1
        if undelivered:
            if (row.get('dispatched') is not False or row.get('tool_metadata') is not None
                    or row.get('tool_result_content') is not None):
                raise ValueError('holding undelivered response contains a dispatch or result')
            stopped.add(aid)
            continue
        metadata=row.get('tool_metadata')
        if not isinstance(metadata,dict) or row.get('dispatched') is not (
                not llm_agent.terminal_reply_without_dispatch(metadata,row['tick_before'],row['tick_after'],result)):
            raise ValueError('holding dispatch label differs from its tool metadata')
        content=row.get('tool_result_content')
        try:payload=json.loads(content)
        except (TypeError,ValueError) as exc:raise ValueError('holding visible tool result is not JSON') from exc
        if (not isinstance(payload,dict) or not isinstance(payload.get('agent'),dict)
                or payload['agent'].get('id')!=aid or type(payload.get('tick')) is not int
                or payload['tick']>row['tick_after'] or not isinstance(payload.get('available_actions'),dict)
                or not isinstance(payload.get('base'),dict)
                or row.get('tool_result_chars')!=len(content)
                or row.get('json_char_limit')!=llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT
                or row.get('observation_truncated')!=payload.get('_truncated',[])):
            raise ValueError('holding rendered observation or render metadata differs')
        latest[aid]=content
    if not decisions:raise ValueError('holding trace has no model-visible decisions')


def planned_cells(design='initial',rehearsal=False):
    config,seeds=DESIGNS[design]
    if rehearsal:seeds=(9001,)
    return [dict(**c,config=config,policy=p,rate=SETTINGS['rate'],seed=s,sampler_seed=s+2000,
                 max_steps=60 if rehearsal else 20000)
            for c in reference.cells() if c['architecture']=='per-agent'
            for p in POLICIES for s in seeds]


def summarize(rows,design='initial',rehearsal=False):
    expected=planned_cells(design,rehearsal)
    key=lambda r:(r['condition'],r['policy'],r['seed'])
    keys=[key(r) for r in rows]
    if len(keys)!=len(set(keys)) or set(keys)!={key(c) for c in expected}:
        raise ValueError('missing, duplicate or different holding cells')
    indexed_expected={key(c):c for c in expected}
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k]!=v for k,v in indexed_expected[key(row)].items()):
            raise ValueError('holding cell metadata differs from its declaration')
        if (type(row.get('model_calls')) is not int or row['model_calls']!=0
                or type(row.get('cost_usd')) not in (int,float) or row['cost_usd']!=0
                or row.get('tokens_are_synthetic') is not True):
            raise ValueError('holding model calls, costs or synthetic-token labels differ')
    incomplete=any('error' in r for r in rows)
    groups=[]
    if not incomplete:
        if any(r.get('replay_passed') is not True for r in rows):
            raise ValueError('holding cell lacks a passing saved replay')
        indexed={key(r):r for r in rows}
        seeds=(9001,) if rehearsal else DESIGNS[design][1]
        for source in reference.cells():
            if source['architecture']!='per-agent':continue
            condition=source['condition']
            expert=[indexed[condition,POLICIES[0],s] for s in seeds]
            naive=[indexed[condition,POLICIES[1],s] for s in seeds]
            if any(type(r.get('survival_fraction')) not in (int,float)
                   or not math.isfinite(r['survival_fraction']) or not 0<=r['survival_fraction']<=1
                   or type(r.get('censored')) is not bool
                   or r.get('outcome') not in ('win','loss','max_steps_reached','action_budget_exhausted','wall_budget_exhausted')
                   or r['censored'] != (r['outcome'] not in ('win','loss'))
                   or (r['outcome']=='win' and r['survival_fraction']!=1) for r in expert+naive):
                raise ValueError('invalid holding outcome')
            differences=[a['survival_fraction']-b['survival_fraction'] for a,b in zip(expert,naive)]
            effect=statistics.mean(differences)
            interval=bootstrap_mean_ci(differences,.05,SETTINGS['bootstrap_seed'],repeats=SETTINGS['bootstrap_repeats'])
            holding=(statistics.median(r['survival_fraction'] for r in expert)>=SETTINGS['competent_median_min']
                     and any(r['outcome']=='win' for r in expert))
            valid=not any(r['censored'] for r in expert+naive)
            passed=valid and holding and effect>=SETTINGS['minimum_effect'] and (interval[0] if interval else effect)>0
            groups.append(dict(condition=condition,paired_seeds=len(seeds),
                status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
                baseline_holding=holding,complete_uncensored=valid,paired_mean=effect,paired_interval_95=interval,
                competent_median=statistics.median(r['survival_fraction'] for r in expert),
                policy_groups=[dict(policy=p,n=len(selected),wins=sum(r['outcome']=='win' for r in selected),
                    censored=sum(r['censored'] for r in selected),
                    mean_survival_lower_bound=statistics.mean(r['survival_fraction'] for r in selected))
                    for p,selected in zip(POLICIES,(expert,naive))]))
    return dict(status='incomplete' if incomplete else 'rehearsal_complete' if rehearsal else 'reference_screen_complete',
        design=design,episodes=len(rows),failed=sum('error' in r for r in rows),model_calls=0,cost_usd=0,
        model_confirmation_admitted=False,
        all_reference_gates_passed=bool(groups) and all(g['status']=='reference_gate_passed' for g in groups),
        groups=groups)


def inspect(directory,cell,pool,decision_validator=validate_visible_decisions):
    records=[json.loads(l) for l in (directory/'trace.jsonl').read_text().splitlines()]
    header=records[0]
    if header.get('reference_policy')!=cell['policy'] or header.get('agent_count')!=cell.get('agent_count', 2):
        raise ValueError('holding reference policy or scientist count differs')
    decision_validator(records,cell)
    # The provider factory is frozen code; every decision is a pure function of
    # model-visible inputs. Reject any raw row indicating a hosted SDK request.
    if any(r.get('sdk_request_issued') is True or r.get('provider') not in (None,'fake') for r in records[1:]):
        raise ValueError('holding reference contains hosted-provider evidence')
    if any(r.get('action_result') in ('tool_error','model_error','provider_error','infrastructure_error') for r in records[1:]):
        raise ValueError('holding reference contains an instrument/tool failure')
    results=[json.loads(l.removeprefix('RESULT_JSON: ')) for l in (directory/'runner.log').read_text().splitlines()
             if l.startswith('RESULT_JSON: ')]
    if any(r.get(k) for r in results for k in ('provider_error','superseded_provider_error',
                                              'infrastructure_error','superseded_infrastructure_error')):
        raise ValueError('holding result retains an instrument/provider failure')
    summaries=[r for r in records[1:] if r.get('model_response') is True and r.get('action_name')=='compaction']
    for result in results:
        if (type(result.get('compaction_summary_failures')) is not int or result['compaction_summary_failures']!=0
                or result.get('compaction_count')!=len(summaries)
                or any(result.get('compaction_'+k)!=sum(r.get(k,0) or 0 for r in summaries)
                       for k in ('tokens_prompt','tokens_completion'))):
            raise ValueError('holding summary accounting differs or retains a failed summary')
        for field in ('tokens_prompt','tokens_completion','tokens_cached','tokens_cache_write'):
            if result.get(field)!=sum(r.get(field,0) or 0 for r in records[1:] if r.get('model_response') is True):
                raise ValueError('holding response usage does not match its result')
    return reference.inspect_cell(directory,cell,pool)


def run_cell(cell,out,binary):
    world='_'+cell['world'] if 'world' in cell else ''
    name=f"{cell['condition']}_{cell['policy']}{world}_s{cell['seed']}"
    directory=out/'artifacts'/name;directory.mkdir(parents=True,exist_ok=False)
    pool=out/'sources'/(cell['condition']+'.json')
    env=dict(os.environ,THAW_SIM_BINARY=str(binary),THAW_METRICS_PATH=str(directory/'metrics.bin'))
    for field in ('THAW_SIM_EXTRA_ARGS','THAW_METRICS_DIR'):env.pop(field,None)
    command=reference.command(cell,directory,pool)
    row=dict(**cell,command=command,artifact_directory=str(directory.relative_to(out)),
             model_calls=0,cost_usd=0,tokens_are_synthetic=True)
    try:
        reference.checked(command,env,directory/'runner.log')
        observed=inspect(directory,cell,pool)
        reference.checked(reference.replay_command(directory,binary,directory/'replay.json'),env,directory/'replay.log')
        reference.validate_replay(reference.read(directory/'replay.json'),observed)
        row.update(**observed,replay_passed=True)
    except Exception as exc:row['error']=f'{type(exc).__name__}: {exc}'
    return row


def check(out,binary):
    declared=reference.read(out/'declaration.json')
    validate_source_commit(declared.get('runner_commit'))
    design,rehearsal=declared['design'],declared['rehearsal']
    if (type(rehearsal) is not bool or declared['cells']!=planned_cells(design,rehearsal) or declared['settings']!=SETTINGS
            or declared['binary_sha256']!=reference.sha(binary)
            or declared['config_sha256']!=reference.sha(ROOT/'episodes'/(DESIGNS[design][0]+'.toml'))
            or declared.get('model_calls')!=0 or declared.get('cost_usd')!=0
            or declared.get('model_confirmation_admitted') is not False):
        raise ValueError('holding design, configuration or binary differs')
    with tempfile.TemporaryDirectory(prefix='thaw-holding-sources-') as tmp:
        batches=sorted({Path(i['source_batch']) for i in declared['source_pools'].values()})
        if reference.prepare_sources(batches,Path(tmp),binary)!=declared['source_pools']:
            raise ValueError('holding source identities differ')
    for condition,identity in declared['source_pools'].items():
        if reference.sha(out/'sources'/(condition+'.json'))!=identity['pool_sha256']:
            raise ValueError('frozen holding source pool differs')
    if design=='easier' and not rehearsal:
        validate_initial(declared.get('initial_record'),binary,declared['source_pools'])
    rows=[json.loads(l) for l in (out/'rows.jsonl').read_text().splitlines()]
    report=summarize(rows,design,rehearsal)
    if report['status']=='incomplete':raise ValueError('incomplete holding screen cannot pass verification')
    with tempfile.TemporaryDirectory(prefix='thaw-holding-replay-') as tmp:
        for i,row in enumerate(rows):
            cell=next(c for c in planned_cells(design,rehearsal) if all(row.get(k)==v for k,v in c.items()))
            directory=(out/row['artifact_directory']).resolve();directory.relative_to(out)
            pool=out/'sources'/(cell['condition']+'.json')
            if reference.sha(pool)!=declared['source_pools'][cell['condition']]['pool_sha256']:
                raise ValueError('frozen holding pool differs')
            observed=inspect(directory,cell,pool)
            if (row.get('command')!=reference.command(cell,directory,pool) or row.get('replay_passed') is not True
                    or row.get('model_calls')!=0 or row.get('cost_usd')!=0 or row.get('tokens_are_synthetic') is not True
                    or any(row.get(k)!=v for k,v in observed.items())):
                raise ValueError('holding row differs from its raw evidence')
            saved=reference.read(directory/'replay.json');reference.validate_replay(saved,observed)
            output=Path(tmp)/f'{i}.json'
            reference.checked(reference.replay_command(directory,binary,output),
                              dict(os.environ,THAW_SIM_BINARY=str(binary)),output.with_suffix('.log'))
            fresh=reference.read(output);reference.validate_replay(fresh,observed)
            if any(saved.get(k)!=fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('holding fresh replay differs')
    if report!=reference.read(out/'report.json'):raise ValueError('holding report differs')
    return report


def validate_initial(record,binary,source_pools=None):
    if not isinstance(record,dict):
        raise ValueError('redesign requires a bound initial record')
    directory=Path(record['directory']).resolve()
    declared=reference.read(directory/'declaration.json')
    if (declared.get('design')!='initial' or declared.get('rehearsal') is not False
            or reference.sha(directory/'report.json')!=record['report_sha256']
            or (source_pools is not None and declared['source_pools']!=source_pools)):
        raise ValueError('redesign initial identity or source pools differ')
    report=check(directory,binary)
    if report['status']!='reference_screen_complete' or report['all_reference_gates_passed']:
        raise ValueError('redesign requires an initial failed gate')
    if all(group['baseline_holding'] for group in report['groups']):
        raise ValueError('easier redesign is allowed only when baseline holding fails')


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-batch',type=Path,action='append',required=True)
    parser.add_argument('--out-dir',type=Path,required=True)
    parser.add_argument('--sim-binary',type=Path,required=True)
    parser.add_argument('--design',choices=DESIGNS,default='initial')
    parser.add_argument('--initial-dir',type=Path)
    parser.add_argument('--rehearsal',action='store_true')
    parser.add_argument('--plan-only',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args(argv)
    if args.plan_only:
        print(json.dumps(planned_cells(args.design,args.rehearsal),indent=2));return 0
    out,binary=args.out_dir.resolve(),args.sim_binary.resolve()
    if args.check:print(json.dumps(check(out,binary),indent=2));return 0
    if out.exists():raise FileExistsError(out)
    initial_record=None
    if args.design=='easier' and not args.rehearsal:
        if args.initial_dir is None:raise ValueError('redesign requires its complete failed initial screen')
        initial_record=dict(directory=str(args.initial_dir.resolve()),
                            report_sha256=reference.sha(args.initial_dir/'report.json'))
        validate_initial(initial_record,binary)
    with tempfile.TemporaryDirectory(prefix='thaw-holding-prepare-') as tmp:
        identities=reference.prepare_sources([p.resolve() for p in args.source_batch],Path(tmp),binary)
        if initial_record is not None:
            initial_declared=reference.read(Path(initial_record['directory'])/'declaration.json')
            if initial_declared['source_pools']!=identities:
                raise ValueError('redesign cannot replace its initial timing sources')
        out.mkdir(parents=True,exist_ok=False)
        shutil.copytree(Path(tmp)/'sources',out/'sources')
    declared=dict(design=args.design,rehearsal=args.rehearsal,cells=planned_cells(args.design,args.rehearsal),
        settings=SETTINGS,source_pools=identities,binary_sha256=reference.sha(binary),
        config_sha256=reference.sha(ROOT/'episodes'/(DESIGNS[args.design][0]+'.toml')),
        runner_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        initial_record=initial_record,model_calls=0,cost_usd=0,model_confirmation_admitted=False)
    (out/'declaration.json').write_text(json.dumps(declared,indent=2)+'\n')
    rows=[]
    with (out/'rows.jsonl').open('x') as stream, ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run_cell,c,out,binary) for c in planned_cells(args.design,args.rehearsal)]):
            row=future.result();rows.append(row);stream.write(json.dumps(row,sort_keys=True)+'\n');stream.flush()
            print(row['condition'],row['policy'],row['seed'],row.get('outcome'),row.get('error',''),flush=True)
    (out/'report.json').write_text(json.dumps(summarize(rows,args.design,args.rehearsal),indent=2)+'\n')
    return int(any('error' in r for r in rows))


if __name__=='__main__':raise SystemExit(main())

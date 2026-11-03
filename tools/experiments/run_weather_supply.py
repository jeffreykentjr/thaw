#!/usr/bin/env python3
"""Free matched route-weather supply screen using public model-tool inputs."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tools.experiments import run_observation_holding as holding
from tools.experiments import run_observed_latency_reference as reference
from tools.experiments.analyze_level_matrix import bootstrap_mean_ci

POLICIES = ('surface-weather','surface-static')
WORLDS = ('off','on')
DESIGNS = {'initial':('econ',tuple(range(1001,1031))),
           'easier':('level0',tuple(range(1101,1131))),
           'current':('level0',tuple(range(1201,1231)))}
HORIZON = 18000
SETTINGS = dict(rate=8,minimum_effect_ticks=1800,holding_min_ticks=16200,
                bootstrap_seed=10301,bootstrap_repeats=2000,
                model_confirmation_admitted=False)


def planned_cells(design='initial',rehearsal=False):
    profile,seeds=DESIGNS[design]
    if rehearsal:seeds=(9001,)
    return [dict(**source,policy=policy,world=world,config=f'weather_supply_{profile}_{world}',
                 world_details=True,rate=SETTINGS['rate'],seed=seed,sampler_seed=seed+4000,
                 max_steps=60 if rehearsal else 20000)
            for source in reference.cells() if source['architecture']=='per-agent'
            for policy in POLICIES for world in WORLDS for seed in seeds]


def summarize(rows,design='initial',rehearsal=False):
    expected=planned_cells(design,rehearsal)
    key=lambda r:(r['condition'],r['policy'],r['world'],r['seed'])
    keys=[key(row) for row in rows];wanted={key(c):c for c in expected}
    if len(keys)!=len(set(keys)) or set(keys)!=set(wanted):
        raise ValueError('missing, duplicate or different weather cells')
    for row in rows:
        if any(type(row.get(k)) is not type(v) or row[k]!=v for k,v in wanted[key(row)].items()):
            raise ValueError('weather cell metadata differs')
        if (type(row.get('model_calls')) is not int or row['model_calls']!=0
                or type(row.get('cost_usd')) not in (int,float) or row['cost_usd']!=0
                or row.get('tokens_are_synthetic') is not True):
            raise ValueError('weather reference contains model cost or unlabeled tokens')
    incomplete=any('error' in row for row in rows)
    groups=[]
    if not incomplete:
        for row in rows:
            ticks=row.get('survival_ticks');outcome=row.get('outcome');censored=row.get('censored')
            if (row.get('replay_passed') is not True or type(ticks) is not int or not 0<=ticks<=HORIZON
                    or type(censored) is not bool
                    or outcome not in ('win','loss','max_steps_reached','action_budget_exhausted','wall_budget_exhausted')
                    or censored != (outcome not in ('win','loss'))
                    or (outcome=='win' and ticks!=HORIZON)
                    or type(row.get('survival_fraction')) not in (int,float)
                    or not math.isfinite(row['survival_fraction']) or row['survival_fraction']!=ticks/HORIZON):
                raise ValueError('weather outcome, censoring or replay differs')
        indexed={key(r):r for r in rows}
        seeds=(9001,) if rehearsal else DESIGNS[design][1]
        for condition in sorted({c['condition'] for c in expected}):
            arms={(policy,world):[indexed[condition,policy,world,s] for s in seeds]
                  for policy in POLICIES for world in WORLDS}
            holds=lambda selected:(statistics.median(r['survival_ticks'] for r in selected)>=SETTINGS['holding_min_ticks']
                                   and any(r['outcome']=='win' for r in selected))
            holding={name:holds(arms[p,w]) for name,p,w in (
                ('competent_on',POLICIES[0],'on'),('competent_off',POLICIES[0],'off'),('naive_off',POLICIES[1],'off'))}
            complete=not any(r['censored'] for selected in arms.values() for r in selected)
            differences=[indexed[condition,POLICIES[0],'on',s]['survival_ticks']
                         -indexed[condition,POLICIES[1],'on',s]['survival_ticks']
                         -indexed[condition,POLICIES[0],'off',s]['survival_ticks']
                         +indexed[condition,POLICIES[1],'off',s]['survival_ticks'] for s in seeds]
            # Use tick contrasts for the practical threshold and bootstrap.
            # Convert only the reported outcome units to survival fractions.
            effect=statistics.mean(differences)
            interval=bootstrap_mean_ci(differences,.05,SETTINGS['bootstrap_seed'],
                                       repeats=SETTINGS['bootstrap_repeats']) if complete else None
            passed=(complete and all(holding.values()) and effect>=SETTINGS['minimum_effect_ticks']
                    and (interval[0] if interval else effect)>0)
            groups.append(dict(condition=condition,paired_seeds=len(seeds),
                status='rehearsal_only' if rehearsal else 'reference_gate_passed' if passed else 'gated_out',
                holding=holding,required_holding=all(holding.values()),complete_uncensored=complete,
                paired_mean_ticks=effect if complete else None,paired_mean=effect/HORIZON if complete else None,
                paired_interval_95=[v/HORIZON for v in interval] if interval else None,
                policy_groups=[dict(policy=p,world=w,n=len(selected),wins=sum(r['outcome']=='win' for r in selected),
                    censored=sum(r['censored'] for r in selected),
                    median_survival_lower_bound=statistics.median(r['survival_ticks'] for r in selected)/HORIZON,
                    mean_survival_lower_bound=statistics.mean(r['survival_ticks'] for r in selected)/HORIZON)
                    for (p,w),selected in arms.items()]))
    return dict(status='incomplete' if incomplete else 'rehearsal_complete' if rehearsal else 'reference_screen_complete',
                design=design,episodes=len(rows),failed=sum('error' in r for r in rows),model_calls=0,cost_usd=0,
                model_confirmation_admitted=False,
                all_reference_gates_passed=bool(groups) and all(g['status']=='reference_gate_passed' for g in groups),
                groups=groups)


def config_hashes(cells):
    return {name:reference.sha(ROOT/'episodes'/(name+'.toml')) for name in sorted({c['config'] for c in cells})}


def route_readouts(directory):
    """Bind route-response attribution to actual public inputs and commands.

    Route counts are delivered observation counts, not exposure durations.
    A power deposit count requires a submitted successful FuelRod action.
    """
    latest={0:None,1:None};hops={'0':{},'1':{}};slow={'0':0,'1':0}
    first_power=None;deposits=0
    with (directory/'trace.jsonl').open() as stream:
        header=json.loads(next(stream))
        for line in stream:
            row=json.loads(line)
            if row.get('model_response') is not True:continue
            aid=row['agent_id'];name=row.get('action_name')
            if name=='compaction':
                if header.get('architecture')=='centralized':latest={0:None,1:None}
                else:latest[aid]=None
                continue
            if row.get('action_result') in ('decision_not_landed','response_after_terminal'):
                continue
            before=latest[aid]
            if row.get('dispatched') is True and before is not None:
                args=json.loads(row.get('tool_args_json') or '{}')
                if (name=='move_to' and before['agent'].get('zone')==0
                        and before['agent'].get('location',{}).get('kind')!='on_route'):
                    target=str(args['target_zone']);hops[str(aid)][target]=hops[str(aid)].get(target,0)+1
                    if aid==1 and first_power is None:
                        route=next(r for r in before['visible_routes'] if r['route_id']==3)
                        first_power=dict(observation_tick=before['tick'],command_tick=row['tick_before'],
                            target_zone=args['target_zone'],visible_speed=route.get('movement_speed_multiplier',1.))
                if name=='deposit' and row.get('action_result')=='success':
                    slot=next((s for s in before['agent'].get('inventory') or [] if s['slot']==args['slot']),None)
                    if slot is not None and slot.get('item')=='FuelRod':deposits+=1
            content=row.get('tool_result_content')
            if content is not None:
                obs=json.loads(content);latest[aid]=obs
                route=next((r for r in obs.get('visible_routes') or [] if r['route_id']==3),{})
                location=obs['agent'].get('location') or {}
                if (location.get('kind')=='on_route' and location.get('route_id')==3
                        and route.get('movement_speed_multiplier',1.)<1):slow[str(aid)]+=1
    return dict(outpost_first_hops=hops,first_power_departure=first_power,
                sampled_slow_route_observations=slow,successful_power_deposits=deposits)


def inspect(directory,cell,pool):
    return dict(**holding.inspect(directory,cell,pool),**route_readouts(directory))


def run_cell(cell,out,binary):
    row=holding.run_cell(cell,out,binary)
    if 'error' not in row:
        try:row.update(route_readouts(out/row['artifact_directory']))
        except Exception as exc:row['error']=f'{type(exc).__name__}: {exc}'
    return row


def validate_initial(record,binary,source_pools=None):
    if not isinstance(record,dict):raise ValueError('weather repeat requires its complete failed initial record')
    initial=Path(record['directory']).resolve();declared=reference.read(initial/'declaration.json')
    if (declared.get('design')!='initial' or declared.get('rehearsal') is not False
            or reference.sha(initial/'report.json')!=record['report_sha256']
            or (source_pools is not None and declared['source_pools']!=source_pools)):
        raise ValueError('weather repeat initial identity differs')
    report=check(initial,binary)
    if report['status']!='reference_screen_complete' or report['all_reference_gates_passed']:
        raise ValueError('weather repeat requires a complete failed initial gate')
    if not all(g.get('complete_uncensored') is True for g in report['groups']):
        raise ValueError('weather repeat requires an uncensored initial screen')
    if all(g['required_holding'] for g in report['groups']):
        raise ValueError('weather repeat is allowed only when required holding fails')


def check(out,binary,source_binary=None):
    declared=reference.read(out/'declaration.json')
    source_binary = source_binary or binary
    if declared.get('source_binary_sha256',declared['binary_sha256']) != reference.sha(source_binary):
        raise ValueError('weather timing-source simulator differs')
    holding.validate_source_commit(declared.get('runner_commit'))
    design,rehearsal=declared['design'],declared['rehearsal']
    cells=planned_cells(design,rehearsal)
    if (type(rehearsal) is not bool or declared['cells']!=cells or declared['settings']!=SETTINGS
            or declared['binary_sha256']!=reference.sha(binary) or declared['configs']!=config_hashes(cells)
            or declared.get('model_calls')!=0 or declared.get('cost_usd')!=0
            or declared.get('model_confirmation_admitted') is not False):
        raise ValueError('weather declaration, interface, build or configurations differ')
    with tempfile.TemporaryDirectory(prefix='thaw-weather-sources-') as tmp:
        batches=sorted({Path(i['source_batch']) for i in declared['source_pools'].values()})
        if reference.prepare_sources(batches,Path(tmp),source_binary)!=declared['source_pools']:
            raise ValueError('weather timing source identities differ')
    for condition,identity in declared['source_pools'].items():
        if reference.sha(out/'sources'/(condition+'.json'))!=identity['pool_sha256']:
            raise ValueError('weather frozen timing pool differs')
    if design=='easier' and not rehearsal:validate_initial(declared.get('initial_record'),binary,declared['source_pools'])
    rows=[json.loads(line) for line in (out/'rows.jsonl').read_text().splitlines()]
    report=summarize(rows,design,rehearsal)
    if report['status']=='incomplete':raise ValueError('incomplete weather instrument cannot pass verification')
    expected={(c['condition'],c['policy'],c['world'],c['seed']):c for c in cells}
    with tempfile.TemporaryDirectory(prefix='thaw-weather-replay-') as tmp:
        for i,row in enumerate(rows):
            cell=expected[row['condition'],row['policy'],row['world'],row['seed']]
            directory=(out/row['artifact_directory']).resolve();directory.relative_to(out)
            pool=out/'sources'/(cell['condition']+'.json')
            observed=inspect(directory,cell,pool)
            if row.get('command')!=reference.command(cell,directory,pool) or any(row.get(k)!=v for k,v in observed.items()):
                raise ValueError('weather episode row differs from raw evidence')
            saved=reference.read(directory/'replay.json');reference.validate_replay(saved,observed)
            output=Path(tmp)/f'{i}.json'
            reference.checked(reference.replay_command(directory,binary,output),
                              dict(os.environ,THAW_SIM_BINARY=str(binary)),output.with_suffix('.log'))
            fresh=reference.read(output);reference.validate_replay(fresh,observed)
            if any(saved.get(k)!=fresh.get(k) for k in reference.REPLAY_FIELDS):
                raise ValueError('weather fresh replay differs')
    if report!=reference.read(out/'report.json'):raise ValueError('weather report differs from actual outcomes')
    return report


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-batch',type=Path,action='append',required=True)
    parser.add_argument('--out-dir',type=Path,required=True)
    parser.add_argument('--sim-binary',type=Path,required=True)
    parser.add_argument('--source-sim-binary',type=Path,
                        help='simulator used to verify historical timing sources (defaults to --sim-binary)')
    parser.add_argument('--design',choices=DESIGNS,default='initial')
    parser.add_argument('--initial-dir',type=Path)
    parser.add_argument('--rehearsal',action='store_true')
    parser.add_argument('--plan-only',action='store_true')
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args(argv)
    if args.plan_only:print(json.dumps(planned_cells(args.design,args.rehearsal),indent=2));return 0
    out,binary=args.out_dir.resolve(),args.sim_binary.resolve()
    source_binary = (args.source_sim_binary or binary).resolve()
    if args.check:print(json.dumps(check(out,binary,source_binary),indent=2));return 0
    if args.design != 'current' and source_binary != binary:
        raise ValueError('separate timing-source simulator is supported for the current-interface screen')
    if out.exists():raise FileExistsError(out)
    initial_record=None
    if args.design=='easier' and not args.rehearsal:
        if args.initial_dir is None:raise ValueError('weather repeat requires its failed initial directory')
        initial_record=dict(directory=str(args.initial_dir.resolve()),report_sha256=reference.sha(args.initial_dir/'report.json'))
        validate_initial(initial_record,binary)
    with tempfile.TemporaryDirectory(prefix='thaw-weather-prepare-') as tmp:
        identities=reference.prepare_sources([p.resolve() for p in args.source_batch],Path(tmp),source_binary)
        if initial_record is not None and reference.read(Path(initial_record['directory'])/'declaration.json')['source_pools']!=identities:
            raise ValueError('weather repeat cannot replace timing sources')
        out.mkdir(parents=True,exist_ok=False);shutil.copytree(Path(tmp)/'sources',out/'sources')
    cells=planned_cells(args.design,args.rehearsal)
    declared=dict(design=args.design,rehearsal=args.rehearsal,cells=cells,settings=SETTINGS,source_pools=identities,
        binary_sha256=reference.sha(binary),configs=config_hashes(cells),
        runner_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        initial_record=initial_record,model_calls=0,cost_usd=0,model_confirmation_admitted=False)
    if source_binary != binary:
        declared['source_binary_sha256'] = reference.sha(source_binary)
    holding.validate_source_commit(declared['runner_commit'])
    (out/'declaration.json').write_text(json.dumps(declared,indent=2)+'\n')
    rows=[]
    with (out/'rows.jsonl').open('x') as stream,ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(run_cell,c,out,binary) for c in cells]):
            row=future.result();rows.append(row);stream.write(json.dumps(row,sort_keys=True)+'\n');stream.flush()
            print(row['condition'],row['policy'],row['world'],row['seed'],row.get('outcome'),row.get('error',''),flush=True)
    (out/'report.json').write_text(json.dumps(summarize(rows,args.design,args.rehearsal),indent=2)+'\n')
    return int(any('error' in row for row in rows))


if __name__=='__main__':raise SystemExit(main())

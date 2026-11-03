from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path.cwd() / 'tools/baselines'))
import llm_agent

if len(sys.argv) != 2:
    raise SystemExit('usage: role-handoff-check-schemas.py DATA_DIRECTORY')
root = Path(sys.argv[1]) / 'artifacts'
count = 0
for trace in root.glob('*/trace.jsonl'):
    header = json.loads(trace.open().readline())
    reversed_roles = '-reversed-' in trace.parent.name
    for seat in (0, 1):
        gatherer = (seat == 1) if reversed_roles else (seat == 0)
        gather, process = (120, 240) if gatherer else (240, 120)
        schema = llm_agent.build_tools(2, synchronous=True, sync_tool_mode='nonblocking',
            latency_replay=True, controlled_agent_id=seat, gather_duration=gather,
            process_duration=process, economy=True)
        digest = hashlib.sha256(json.dumps(schema, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if digest != header['per_agent'][seat]['tool_schema_sha256']:
            raise ValueError(f'{trace}: scientist {seat} schema differs')
        if seat == 0 and (schema != header['tool_schema'] or digest != header['tool_schema_sha256']):
            raise ValueError(f'{trace}: header schema differs')
    count += 1
if count != 240:
    raise ValueError(f'expected 240 traces, found {count}')
print('Both scientist tool schemas reconstruct for all 240 episodes.')

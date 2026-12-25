"""The UI runner must not pass on missing, partial, or rejected receipts."""
import copy
import json
import copy
from pathlib import Path

import pytest

from tools.viewer import crew_demo

from tools.viewer.selfplay import (Browser, Capture, Native, UIInput, audible_output,
                                  check_evidence, check_image, parse_evidence_line, parse_ui_line,
                                  canvas_focus_point, colony_grove_node, harvest_colony_grove,
                                  colony_supply_action, finish_colony_supplies,
                                  public_console_text, require_no_commands, viewer_error)


def colony_partial_prefix():
    # Public fields consumed by the runner, from the actual failed native
    # colony recording. Two samples became one filter compound; the grove
    # was exhausted and the final tick still required another compound.
    return json.loads((Path(__file__).parent / 'fixtures/colony-partial-harvest.json').read_text())


def colony_grove_prefix():
    # Actual public arrival and later exhaustion from the no-Gather retry.
    # These observations contain no successful harvest or completion.
    return json.loads((Path(__file__).parent / 'fixtures/colony-grove-arrival.json').read_text())


def test_colony_actual_arrival_offers_harvest_before_camera_wait_exhaustion():
    arrival, depleted = colony_grove_prefix()
    assert arrival['tick'] == 156 and arrival['agent']['inventory'][0]['quantity'] == 0
    assert colony_grove_node(arrival, 114) == 185
    assert depleted['tick'] == 698 and depleted['known_nodes'][0]['quantity'] == 0
    with pytest.raises(RuntimeError, match='exactly one current gather offer'):
        colony_grove_node(depleted, 114)


@pytest.mark.parametrize('change', ['absent_offer', 'ambiguous', 'wrong_resource',
                                  'zero_offer', 'nonfinite_offer', 'missing_node',
                                  'wrong_node', 'empty_stock', 'nonfinite_stock',
                                  'inaccessible', 'foreign_zone', 'wrong_arrival',
                                  'invalid_node_id', 'still_moving'])
def test_colony_fast_harvest_refuses_unobserved_or_ambiguous_resources(change):
    obs = colony_grove_prefix()[0]
    offers = obs['available_actions']['can_gather']
    node = obs['known_nodes'][0]
    if change == 'absent_offer':
        offers.clear()
    elif change == 'ambiguous':
        offers.append(dict(offers[0], node_id=186))
    elif change == 'wrong_resource':
        offers[0]['resource_type'] = 'GeothermalOre'
    elif change == 'zero_offer':
        offers[0]['estimated_quantity'] = 0
    elif change == 'nonfinite_offer':
        offers[0]['estimated_quantity'] = float('nan')
    elif change == 'missing_node':
        obs['known_nodes'].clear()
    elif change == 'wrong_node':
        node['node_id'] = 186
    elif change == 'empty_stock':
        node['quantity'] = 0
    elif change == 'nonfinite_stock':
        node['quantity'] = float('inf')
    elif change == 'inaccessible':
        node['accessible'] = False
    elif change == 'foreign_zone':
        node['zone'] = 100
    elif change == 'wrong_arrival':
        obs['agent']['zone'] = 100
    elif change == 'invalid_node_id':
        offers[0]['node_id'] = node['node_id'] = True
    else:
        obs['agent']['location']['kind'] = 'on_route'
    with pytest.raises(RuntimeError, match='Colony harvest needs'):
        colony_grove_node(obs, 114)


@pytest.mark.parametrize('failure', [None, 'missing', 'wrong_node', 'rejected',
                                    'duplicate', 'no_cargo'])
def test_colony_ui_harvest_receipt_and_cargo_precede_camera_acquisition(
        tmp_path, monkeypatch, failure):
    fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    events = []
    arrival = colony_grove_prefix()[0]
    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    def move(zone):
        events.append(('move', zone))
        append({'type': 'view', 'obs': arrival})
    def command(keys, tool):
        events.append(('keys', keys, tool))
        assert keys == ['g'] and tool == 'gather'
        if failure == 'missing':
            return
        receipt = {'type': 'result', 'turn_id': 1, 'tool': 'gather',
                   'arguments': {'resource_node': 186 if failure == 'wrong_node' else 185},
                   'content': json.dumps({'status': 'rejected' if failure == 'rejected' else 'queued'})}
        append(receipt)
        if failure == 'duplicate':
            append(dict(receipt, turn_id=2))
        if failure != 'no_cargo':
            # Counterfactual completion, not a successful historical/live run.
            completed = copy.deepcopy(arrival)
            completed['agent']['inventory'][0].update(item='XenofloraSample', quantity=2)
            append({'type': 'view', 'obs': completed})
    def idle():
        events.append(('idle',))
    def view(ego):
        events.append(('view', ego))
    if failure:
        with pytest.raises(RuntimeError, match='receipt|offered node|rejected|also submitted|gathered'):
            harvest_colony_grove(capture, 114, move, command, idle, view)
        assert not any(event[0] in ('idle', 'view') for event in events)
    else:
        harvest_colony_grove(capture, 114, move, command, idle, view)
        assert events == [('move', 114), ('keys', ['g'], 'gather'), ('idle',), ('view', True)]


def test_colony_actual_partial_harvest_cannot_claim_complete_supply():
    raw, processed, deposited, final = colony_partial_prefix()
    assert raw['agent']['inventory'][0]['quantity'] == 2
    assert colony_supply_action(raw, 100) == ('process', 'Filter compound')
    assert processed['agent']['inventory'][1]['quantity'] == 1
    assert colony_supply_action(processed, 100) == ('deposit', 'Filter compound')
    for obs in [deposited, final]:
        assert obs['scenario_item_progress'][1] == {
            'item': 'FilterCompound', 'delivered': 1, 'required': 2}
        with pytest.raises(RuntimeError, match='No observed colony supply source for FilterCompound: 1'):
            colony_supply_action(obs, 100)
    assert final['tick'] == 2400


def test_colony_additional_offered_batch_uses_actual_completion():
    # Counterfactual legal public offers, separate from the exhausted record.
    # No batch is assumed to contain five units or to produce four goods.
    obs = copy.deepcopy(colony_partial_prefix()[2])
    node = next(node for node in obs['known_nodes'] if node['node_id'] == 185)
    node['quantity'] = 1
    calls = []
    class Live:
        def obs(self):
            return obs
    def move(zone):
        calls.append(('move', zone))
        obs['agent']['zone'] = zone
        obs['available_actions']['can_gather'] = [
            {'node_id': 185, 'resource_type': 'XenofloraSample', 'estimated_quantity': 1}]
        obs['available_actions']['can_process'] = [
            {'station_id': 0, 'processable_inventory_slots': [0]}]
    def gather(raw):
        calls.append(('gather', raw))
        obs['agent']['inventory'][0].update(item='XenofloraSample', quantity=1)
        node['quantity'] = 0
    def process(item):
        calls.append(('process', item))
        obs['agent']['inventory'][0].update(item=None, quantity=0)
        obs['agent']['inventory'][1].update(item='FilterCompound', quantity=1)
        obs['available_actions']['can_deposit'] = [
            {'target_type': 'outpost', 'depositable_inventory_slots': [1]}]
    def pick(menu, label, tool):
        calls.append((tool, label))
        assert menu == 'Actions' and label == ('deposit', 'Filter compound')
        obs['agent']['inventory'][1].update(item=None, quantity=0)
        obs['scenario_item_progress'][1]['delivered'] += 1
    def idle():
        calls.append(('idle',))
    finish_colony_supplies(Live(), 100, move, gather, process, pick, idle)
    assert calls == [('move', 114), ('gather', 'XenofloraSample'), ('move', 100),
                     ('process', 'Filter compound'), ('deposit', ('deposit', 'Filter compound')),
                     ('idle',)]
    assert colony_supply_action(obs, 100) is None


@pytest.mark.parametrize('change', ['absent', 'inaccessible', 'empty', 'unoffered', 'wrong_node'])
def test_colony_cannot_invent_an_additional_harvest(change):
    obs = copy.deepcopy(colony_partial_prefix()[2])
    obs['agent']['zone'] = 114
    node = next(node for node in obs['known_nodes'] if node['node_id'] == 185)
    node['quantity'] = 1
    obs['available_actions']['can_gather'] = [
        {'node_id': 185, 'resource_type': 'XenofloraSample', 'estimated_quantity': 1}]
    if change == 'absent':
        obs['known_nodes'] = []
    elif change == 'inaccessible':
        node['accessible'] = False
    elif change == 'empty':
        node['quantity'] = 0
    elif change == 'unoffered':
        obs['available_actions']['can_gather'] = []
    else:
        obs['available_actions']['can_gather'][0]['node_id'] = 184
    with pytest.raises(RuntimeError, match='No observed colony supply source|no offered colony gather'):
        colony_supply_action(obs, 100)


def test_colony_does_not_repeat_processing_or_deposit_without_its_offer():
    raw, processed, _, _ = colony_partial_prefix()
    raw['available_actions']['can_process'] = []
    processed['available_actions']['can_deposit'] = [
        {'target_type': 'extraction_depot', 'depositable_inventory_slots': [1]}]
    for obs in [raw, processed]:
        with pytest.raises(RuntimeError, match='has no offered colony'):
            colony_supply_action(obs, 100)


def test_colony_nonprogressing_legal_choices_are_bounded():
    obs = colony_partial_prefix()[0]
    calls = []
    class Live:
        def obs(self):
            return obs
    def process(item):
        calls.append(item)
    with pytest.raises(RuntimeError, match='within 16 visible actions'):
        finish_colony_supplies(Live(), 100, None, None, process, None, None)
    assert calls == ['Filter compound'] * 16


def biofilter_receipt(tick=10):
    arguments = {'kind': 'supply_trip', 'lane': 'biofilter'}
    return {'type': 'result', 'tool': 'standing_order', 'turn_id': 100,
            'arguments': arguments, 'content': json.dumps({'command_id': '100', 'status': 'queued',
            'received_tick': tick, 'request': {'scientist': 2, 'tool': 'standing_order', 'arguments': arguments}})}


class OrderCaptureModel:
    """Standing-order fixture for scheduling; production history has separate controls."""
    def __init__(self, selected, orders):
        self.selected, self.orders, self.rows = selected, orders, []
        self.pending = False

    def latest(self, kind):
        assert kind == 'hello'
        return {'type': 'hello', 'seat': self.selected(), 'session_id': 'original-session',
                'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}}

    def obs(self):
        return {'tick': 10, 'agent': {'id': self.selected()}, 'events': [], 'team': [],
                'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 0}],
                'orders': [{'scientist': row['scientist'], 'description': row['lane'],
                            'started_tick': 10, 'phase': 'processing'} for row in self.orders]}

    def refresh(self):
        hello = self.latest('hello')
        previous = next((row for row in reversed(self.rows) if row['type'] == 'hello'), None)
        if previous is None or {key: value for key, value in previous.items() if key != 'seq'} != hello:
            self.rows.append(hello)
        view = {'type': 'view', 'obs': self.obs()}
        if not self.rows or {key: value for key, value in self.rows[-1].items() if key != 'seq'} != view:
            self.rows.append(view)
        for index, row in enumerate(self.rows):
            row['seq'] = index + 1
        return self.rows

    def wait(self, predicate, label):
        if not predicate():
            raise RuntimeError(label)


# Minimal public prefix from the retained879 WebGPU run that legally won
# but failed the active-order-only check. Keep its receipt, phases, actor,
# completion event and goal deltas; unrelated presentation fields are omitted.
COMPLETED_BIO_PREFIX = [{'type': 'hello',
  'seat': 2,
  'session_id': 'fed7e0ce4561ee4a26c94ee7',
  'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}},
 {'type': 'view',
  'obs': {'tick': 1361,
          'agent': {'id': 2},
          'orders': [{'scientist': 1,
                      'description': 'power',
                      'phase': 'processing',
                      'started_tick': 1066}],
          'events': ['Scientist 1: order started'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 1, 'action': 'process'},
                   {'agent_id': 3, 'action': 'noop'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 0, 'required': 1}]}},
 {'type': 'result',
  'source': 'click', 'charge_ticks': 0, 'decided_tick': 1366, 'land_tick': None,
  'turn_id': 337,
  'tool': 'standing_order',
  'arguments': {'kind': 'supply_trip', 'lane': 'biofilter'},
  'content': '{"command_id": "337", "status": "queued", "received_tick": 1366, "request": '
             '{"scientist": 2, "tool": "standing_order", "arguments": {"kind": "supply_trip", '
             '"lane": "biofilter"}}}'},
 {'type': 'view',
  'obs': {'tick': 1451,
          'agent': {'id': 1},
          'orders': [{'scientist': 1,
                      'description': 'power',
                      'phase': 'processing',
                      'started_tick': 1066},
                     {'scientist': 2,
                      'description': 'biofilter',
                      'phase': 'gathering',
                      'started_tick': 1366}],
          'events': ['Scientist 1: order started', 'Scientist 2: order started'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 2, 'action': 'gather'},
                   {'agent_id': 3, 'action': 'noop'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 0, 'required': 1}]}},
 {'type': 'view',
  'obs': {'tick': 1623,
          'agent': {'id': 1},
          'orders': [{'scientist': 1,
                      'description': 'power',
                      'phase': 'processing',
                      'started_tick': 1066},
                     {'scientist': 2,
                      'description': 'biofilter',
                      'phase': 'processing',
                      'started_tick': 1366}],
          'events': ['Scientist 1: order started', 'Scientist 2: order started'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 2, 'action': 'process'},
                   {'agent_id': 3, 'action': 'noop'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 0, 'required': 1}]}},
 {'type': 'view',
  'obs': {'tick': 1985,
          'agent': {'id': 1},
          'orders': [{'scientist': 2,
                      'description': 'biofilter',
                      'phase': 'depositing',
                      'started_tick': 1366}],
          'events': ['Scientist 1: order started',
                     'Scientist 2: order started',
                     'Scientist 1: order completed'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 2, 'action': 'deposit'},
                   {'agent_id': 3, 'action': 'noop'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 12, 'required': 1}]}},
 {'type': 'view',
  'obs': {'tick': 1991,
          'agent': {'id': 1},
          'orders': [],
          'events': ['Scientist 1: order started',
                     'Scientist 2: order started',
                     'Scientist 1: order completed',
                     'Scientist 2: order completed'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 2, 'action': 'deposit'},
                   {'agent_id': 3, 'action': 'noop'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 16, 'required': 1}]}},
 {'type': 'hello',
  'seat': 3,
  'session_id': 'fed7e0ce4561ee4a26c94ee7',
  'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}},
 {'type': 'view',
  'obs': {'tick': 2058,
          'agent': {'id': 3},
          'orders': [],
          'events': ['Scientist 1: order started',
                     'Scientist 2: order started',
                     'Scientist 1: order completed',
                     'Scientist 2: order completed'],
          'team': [{'agent_id': 0, 'action': 'deposit'},
                   {'agent_id': 1, 'action': 'deposit'},
                   {'agent_id': 2, 'action': 'deposit'}],
          'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': 16, 'required': 1}]}}]


def completion_capture(tmp_path, trace):
    # This minimal modeled excerpt has its own contiguous public sequence;
    # the external retained raw-prefix check preserves all original sequences.
    for index, row in enumerate(trace):
        row['seq'] = index + 1
    path = tmp_path / 'completed-trip.jsonl'
    path.write_text(''.join(json.dumps(row) + '\n' for row in trace))
    capture = Capture(path)
    receipt = next(row for row in trace if row['type'] == 'result')
    before = {'offset': 2, 'hello': trace[0], 'obs': trace[1]['obs']}
    return capture, receipt, before


def test_completed_margulis_trip_passes_production_history_where_active_only_failed(tmp_path):
    from tools.viewer.selfplay import supply_order_survives
    capture, receipt, before = completion_capture(tmp_path, COMPLETED_BIO_PREFIX)
    assert not any(order['scientist'] == 2 for order in capture.obs()['orders'])
    assert supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('mutation', ['other_actor', 'other_completion', 'old_completion',
    'no_deposit_phase', 'no_progress', 'other_good', 'lost', 'cancelled', 'replaced',
    'other_biofilter', 'other_delivery', 'wrong_receipt_actor', 'missing_receipt',
    'identity', 'reversed_phase', 'unselected_witness'])
def test_completion_history_rejects_unrelated_lost_or_unproved_work(tmp_path, mutation):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    views = [row['obs'] for row in trace if row['type'] == 'view']
    receipt = next(row for row in trace if row['type'] == 'result')
    if mutation == 'other_actor':
        for obs in views:
            for member in obs['team']:
                if member['agent_id'] == 2: member['agent_id'] = 3
    elif mutation == 'other_completion':
        for obs in views: obs['events'] = [event.replace('Scientist 2: order completed', 'Scientist 3: order completed') for event in obs['events']]
    elif mutation == 'old_completion': views[0]['events'].append('Scientist 2: order completed')
    elif mutation == 'no_deposit_phase':
        for obs in views:
            for order in obs['orders']:
                if order['scientist'] == 2 and order['phase'] == 'depositing': order['phase'] = 'processing'
    elif mutation == 'no_progress':
        for obs in views: obs['scenario_item_progress'][0]['delivered'] = 0
    elif mutation == 'other_good':
        for obs in views: obs['scenario_item_progress'][0]['item'] = 'FuelRod'
    elif mutation == 'lost':
        for obs in views: obs['events'] = [event for event in obs['events'] if event != 'Scientist 2: order completed']
    elif mutation == 'cancelled': views[-1]['events'].append('Scientist 2: order cancelled')
    elif mutation == 'replaced':
        for order in views[-2]['orders']: order['started_tick'] += 1
        views[-1]['orders'] = [{'scientist': 2, 'description': 'biofilter', 'phase': 'outbound', 'started_tick': 2000}]
    elif mutation == 'other_biofilter': views[1]['orders'].append({'scientist': 3, 'description': 'biofilter'})
    elif mutation == 'other_delivery':
        trace.insert(3, {'type': 'result', 'tool': 'deposit', 'content': json.dumps({'command_id': 'other', 'request': {'scientist': 3}})})
    elif mutation == 'wrong_receipt_actor':
        content = json.loads(receipt['content']); content['request']['scientist'] = 1; receipt['content'] = json.dumps(content)
    elif mutation == 'identity': trace[-2]['session_id'] = 'different-session'
    elif mutation == 'reversed_phase':
        earlier = copy.deepcopy(views[1])
        earlier['tick'] = 1700
        trace.insert(5, {'type': 'view', 'obs': earlier})
    elif mutation == 'unselected_witness': views[-1]['agent']['id'] = 1
    capture, receipt, before = completion_capture(tmp_path, trace)
    if mutation == 'missing_receipt':
        trace.remove(receipt)
        capture.path.write_text(''.join(json.dumps(row) + '\n' for row in trace))
    try:
        accepted = supply_order_survives(capture, receipt, before)
    except RuntimeError:
        accepted = False
    assert not accepted, mutation


@pytest.mark.parametrize('field', ['received_tick', 'status', 'tool', 'arguments',
    'turn_id', 'command_id', 'request', 'source', 'decided_tick', 'land_tick', 'extra_content'])
def test_conflicting_same_command_result_cannot_admit_completion(tmp_path, field):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    duplicate = copy.deepcopy(trace[2])
    content = json.loads(duplicate['content'])
    if field == 'received_tick': content[field] += 1
    elif field == 'status': content[field] = 'rejected'
    elif field == 'tool': duplicate[field] = 'cancel_order'
    elif field == 'arguments': duplicate[field] = {}
    elif field == 'turn_id': duplicate[field] += 1
    elif field == 'command_id': content[field] = 'different'
    elif field == 'request': content[field]['scientist'] = 1
    elif field == 'extra_content': content['error'] = 'rejected'
    else: duplicate[field] = 'changed'
    duplicate['content'] = json.dumps(content)
    trace.insert(3, duplicate)
    capture, receipt, before = completion_capture(tmp_path, trace)
    with pytest.raises(RuntimeError, match='envelope or content changed'):
        supply_order_survives(capture, receipt, before)


def test_identical_result_repeat_with_new_public_sequence_is_safe(tmp_path):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    duplicate = copy.deepcopy(trace[2])
    # JSON spacing has no effect on the accepted content's semantic identity.
    content = json.loads(duplicate['content'])
    duplicate['content'] = json.dumps(dict(reversed(list(content.items()))), separators=(',', ':'))
    duplicate = dict(reversed(list(duplicate.items())))
    trace.insert(3, duplicate)
    capture, receipt, before = completion_capture(tmp_path, trace)
    assert supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('field', ['received_tick', 'turn_id', 'scientist', 'charge_ticks'])
@pytest.mark.parametrize('accepted_choice', ['original', 'duplicate'])
def test_result_identity_preserves_json_types_independent_of_receipt_choice(tmp_path, field, accepted_choice):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    duplicate = copy.deepcopy(trace[2]); content = json.loads(duplicate['content'])
    if field == 'received_tick': content[field] = float(content[field])
    elif field == 'turn_id': duplicate[field] = float(duplicate[field])
    elif field == 'scientist': content['request'][field] = float(content['request'][field])
    else: duplicate[field] = False
    duplicate['content'] = json.dumps(content)
    trace.insert(3, duplicate)
    capture, receipt, before = completion_capture(tmp_path, trace)
    if accepted_choice == 'duplicate': receipt = duplicate
    with pytest.raises(RuntimeError, match='envelope or content changed|actual accepted Margulis order'):
        supply_order_survives(capture, receipt, before)


def test_resequenced_receipt_after_witnesses_is_rejected(tmp_path):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    receipt = trace.pop(2)
    trace.insert(-1, receipt)
    capture, receipt, before = completion_capture(tmp_path, trace)
    with pytest.raises(RuntimeError, match='precedes its observed acceptance'):
        supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('fault', ['dropped', 'reordered', 'duplicate', 'missing_seq', 'noninteger'])
def test_observed_public_sequence_must_be_complete_and_ordered(tmp_path, fault):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX)
    capture, receipt, before = completion_capture(tmp_path, trace)
    if fault == 'dropped': trace.pop(4)
    elif fault == 'reordered': trace[4], trace[5] = trace[5], trace[4]
    elif fault == 'duplicate': trace.insert(4, copy.deepcopy(trace[3]))
    elif fault == 'missing_seq': trace[4].pop('seq')
    else: trace[4]['seq'] = True
    capture.path.write_text(''.join(json.dumps(row) + '\n' for row in trace))
    with pytest.raises(RuntimeError, match='public sequence'):
        supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('identity_changed', [False, True])
def test_partial_trailing_record_is_pending_until_complete(tmp_path, identity_changed):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    capture, receipt, before = completion_capture(tmp_path, copy.deepcopy(COMPLETED_BIO_PREFIX))
    assert supply_order_survives(capture, receipt, before)
    hello = copy.deepcopy(COMPLETED_BIO_PREFIX[-2])
    hello['seq'] = len(COMPLETED_BIO_PREFIX) + 1
    if identity_changed: hello['session_id'] = 'changed-session'
    with capture.path.open('a') as stream: stream.write(json.dumps(hello))
    assert not supply_order_survives(capture, receipt, before)
    assert capture.pending
    with capture.path.open('a') as stream: stream.write('\n')
    if identity_changed:
        with pytest.raises(RuntimeError, match='identity changed'):
            supply_order_survives(capture, receipt, before)
    else:
        assert supply_order_survives(capture, receipt, before)
    assert not capture.pending


def test_concurrent_partial_record_preserves_normal_capture_wait(tmp_path, monkeypatch):
    import copy
    from tools.viewer import selfplay
    capture, receipt, before = completion_capture(tmp_path, copy.deepcopy(COMPLETED_BIO_PREFIX))
    hello = copy.deepcopy(COMPLETED_BIO_PREFIX[-2]); hello['seq'] = len(COMPLETED_BIO_PREFIX) + 1
    with capture.path.open('a') as stream: stream.write(json.dumps(hello))
    def finish_record(seconds):
        with capture.path.open('a') as stream: stream.write('\n')
    monkeypatch.setattr(selfplay.time, 'sleep', finish_record)
    assert capture.wait(lambda: selfplay.supply_order_survives(capture, receipt, before), 'completed public record')


def test_active_order_history_still_passes_without_completion(tmp_path):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = copy.deepcopy(COMPLETED_BIO_PREFIX[:5])
    trace.append(copy.deepcopy(COMPLETED_BIO_PREFIX[-2]))
    view = copy.deepcopy(trace[4]); view['obs']['agent']['id'] = 3
    trace.append(view)
    capture, receipt, before = completion_capture(tmp_path, trace)
    assert supply_order_survives(capture, receipt, before)


def sampled_completion_prefix():
    """Small public excerpt of the failed browser trip, with its real tick order.

    Public refresh skipped depositing between processing at 2062 and completed
    delivery at 2068. The modeled excerpt gets its own sequence in the helper;
    the external reproduction retains the complete original 1498-row prefix.
    """
    receipt = biofilter_receipt(1447)
    hello = {'type': 'hello', 'seat': 2, 'session_id': 'sampled-trip',
             'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}}

    def view(tick, phase=None, goal=0, action='process', complete=False, selected=1):
        return {'type': 'view', 'obs': {
            'tick': tick, 'agent': {'id': selected},
            'orders': [] if phase is None else [{'scientist': 2,
                'description': 'biofilter', 'started_tick': 1447, 'phase': phase}],
            'team': [{'agent_id': 2, 'action': action}],
            'events': ['Scientist 2: order completed'] if complete else [],
            'scenario_item_progress': [{'item': 'FilterCompound', 'delivered': goal}]}}

    return [hello, view(1447, selected=2), receipt,
            view(1454, 'outbound', action='move', selected=2),
            view(1485, 'gathering', action='gather', selected=2),
            view(1670, 'returning', action='move'), view(1701, 'processing'),
            view(2062, 'processing'), view(2068, goal=16, action='deposit', complete=True),
            {**hello, 'seat': 3}, view(2174, goal=16, action='deposit', complete=True, selected=3)]


def test_delivery_completion_can_skip_transient_depositing_sample(tmp_path):
    from tools.viewer.selfplay import supply_order_survives
    capture, receipt, before = completion_capture(tmp_path, sampled_completion_prefix())
    assert supply_order_survives(capture, receipt, before)


def test_validated_completion_survives_later_event_and_action_rolloff(tmp_path):
    from tools.viewer.selfplay import supply_order_survives
    trace = sampled_completion_prefix()
    # The first terminal view proved delivery. Later bounded event history and
    # last action need not keep repeating that same witness forever.
    trace[-1]['obs']['events'] = []
    trace[-1]['obs']['team'][0]['action'] = 'noop'
    capture, receipt, before = completion_capture(tmp_path, trace)
    assert supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('phase', ['processing', 'depositing'])
@pytest.mark.parametrize('tail', ['retained_event', 'rolled_off', 'repeated_view'])
def test_completed_trip_cannot_attribute_later_stock_with_stale_action(tmp_path, phase, tail):
    import copy
    from tools.viewer.selfplay import supply_order_survives
    trace = sampled_completion_prefix()
    trace[7]['obs']['orders'][0]['phase'] = phase
    if phase == 'depositing':
        trace[7]['obs']['team'][0]['action'] = 'deposit'
        trace[7]['obs']['scenario_item_progress'][0]['delivered'] = 12
    # Completion at 2068 proves this trip's 16 units; a later increase at 2174
    # cannot borrow its retained completion event and last deposit action.
    trace[-1]['obs']['scenario_item_progress'][0]['delivered'] = 17
    if tail == 'rolled_off': trace[-1]['obs']['events'] = []
    elif tail == 'repeated_view': trace.insert(-1, copy.deepcopy(trace[8]))
    capture, receipt, before = completion_capture(tmp_path, trace)
    with pytest.raises(RuntimeError, match='progress lacks an attributed'):
        supply_order_survives(capture, receipt, before)


@pytest.mark.parametrize('mutation', ['wrong_actor', 'unrelated_deposit', 'absent_completion',
    'stale_completion', 'repeated_completion', 'changed_order', 'stock_only',
    'prior_stock_increase', 'early_phase', 'still_active', 'competing_order', 'cancelled',
    'wrong_item', 'late_stock', 'unselected'])
def test_unsampled_deposit_needs_attributable_terminal_delivery(tmp_path, mutation):
    from tools.viewer.selfplay import supply_order_survives
    trace = sampled_completion_prefix()
    views = [row['obs'] for row in trace if row['type'] == 'view']
    completion = views[-2]
    if mutation == 'wrong_actor': completion['team'][0]['agent_id'] = 3
    elif mutation == 'unrelated_deposit':
        trace.insert(3, {'type': 'result', 'tool': 'deposit', 'content': json.dumps(
            {'command_id': 'other', 'request': {'scientist': 3}})})
    elif mutation == 'absent_completion':
        for obs in views: obs['events'] = []
    elif mutation == 'stale_completion': views[0]['events'] = list(completion['events'])
    elif mutation == 'repeated_completion':
        for obs in views[-2:]: obs['events'] *= 2
    elif mutation == 'changed_order': views[-3]['orders'][0]['started_tick'] += 1
    elif mutation == 'stock_only': completion['team'][0]['action'] = 'noop'
    elif mutation == 'prior_stock_increase': views[-3]['scenario_item_progress'][0]['delivered'] = 1
    elif mutation == 'early_phase':
        for obs in views:
            for order in obs['orders']:
                if order['phase'] == 'processing': order['phase'] = 'returning'
    elif mutation == 'still_active': completion['orders'] = list(views[-3]['orders'])
    elif mutation == 'competing_order': completion['orders'] = [
        {'scientist': 3, 'description': 'biofilter', 'started_tick': 1500, 'phase': 'depositing'}]
    elif mutation == 'cancelled': completion['events'].append('Scientist 2: order cancelled')
    elif mutation == 'wrong_item':
        for obs in views: obs['scenario_item_progress'][0]['item'] = 'FuelRod'
    elif mutation == 'late_stock': completion['scenario_item_progress'][0]['delivered'] = 0
    elif mutation == 'unselected': views[-1]['agent']['id'] = 1
    capture, receipt, before = completion_capture(tmp_path, trace)
    try:
        accepted = supply_order_survives(capture, receipt, before)
    except RuntimeError:
        accepted = False
    assert not accepted, mutation


@pytest.fixture
def native_selection(tmp_path, monkeypatch):
    """Execute production selection and Capture with a granted-crew keyboard model."""
    from tools.viewer import selfplay
    import copy
    monkeypatch.setattr(selfplay.time, 'sleep', lambda seconds: None)

    def make(crew, selected, mutation=None):
        path = tmp_path / 'selection.jsonl'
        hello = {'type': 'hello', 'session_id': 'original-session', 'seat': selected,
                 'controller': {'name': 'player', 'scientists': list(crew)}}
        path.write_text(json.dumps(hello) + '\n')
        capture = Capture(path)

        class Keyboard(Native):
            def __init__(self):
                self.keys = []

            def key(self, key):
                assert key == 'Tab'
                self.keys.append(key)
                # Match Desk's actual forward cycle through granted IDs.
                current = capture.latest('hello')
                next_hello = copy.deepcopy(current)
                granted = current['controller']['scientists']
                scientist = granted[(granted.index(current['seat']) + 1) % len(granted)]
                next_hello['seat'] = scientist
                receipt = {'type': 'result', 'tool': 'select_scientist', 'turn_id': len(self.keys),
                           'arguments': {'scientist': scientist}, 'content': json.dumps({'status': 'selected'})}
                if mutation:
                    mutation(next_hello, receipt)
                with path.open('a') as stream:
                    stream.write(json.dumps(receipt) + '\n' + json.dumps(next_hello) + '\n')

        return Keyboard(), capture
    return make


@pytest.mark.parametrize('crew,start,target,tabs', [
    ([0, 1, 2, 3], 2, 1, 3), ([0, 1, 2, 3], 1, 3, 2),
    ([0, 1, 2, 3], 0, 1, 1), ([7, 2, 9, 5], 2, 7, 3),
    ([3, 1, 0, 2], 1, 3, 3), ([7, 2, 9, 5], 7, 9, 2),
    ([7], 7, 7, 0), ([0, 1, 2, 3], 2, 2, 0),
])
def test_native_selection_reaches_requested_scientist_through_capture_receipts(native_selection, crew, start, target, tabs):
    from tools.viewer.selfplay import select_scientist
    driver, capture = native_selection(crew, start)
    select_scientist(driver, capture, target, 'requested scientist')
    assert capture.latest('hello')['seat'] == target
    assert driver.keys == ['Tab'] * tabs
    assert len([row for row in capture.refresh() if row['type'] == 'result']) == tabs


@pytest.mark.parametrize('crew,start,target', [([0, 2], 0, 1), ([], 0, 0),
    ([0, 0, 2], 0, 2), ([0, 2], 1, 2), ([0, True], 0, 1)])
def test_native_selection_refuses_ungranted_or_ambiguous_crew_before_input(native_selection, crew, start, target):
    from tools.viewer.selfplay import select_scientist
    driver, capture = native_selection(crew, start)
    with pytest.raises(RuntimeError, match='granted'):
        select_scientist(driver, capture, target, 'requested scientist')
    assert not driver.keys and not any(row['type'] == 'result' for row in capture.refresh())


@pytest.mark.parametrize('change', ['session', 'controller', 'grants', 'receipt', 'rejected'])
def test_native_selection_stops_on_identity_drift_or_actual_bad_receipt(native_selection, change):
    from tools.viewer.selfplay import select_scientist

    def mutate(hello, receipt):
        if change == 'session': hello['session_id'] = 'different-session'
        elif change == 'controller': hello['controller']['name'] = 'different-controller'
        elif change == 'grants': hello['controller']['scientists'] = [3, 2, 1, 0]
        elif change == 'receipt': receipt['arguments']['scientist'] = 0
        elif change == 'rejected': receipt['content'] = json.dumps({'status': 'rejected', 'error': 'request refused'})

    driver, capture = native_selection([0, 1, 2, 3], 2, mutate)
    with pytest.raises(RuntimeError, match='changed|receipt|was rejected'):
        select_scientist(driver, capture, 1, 'Kepler')
    assert driver.keys == ['Tab'], 'A failed transition must not issue another key'


def test_supply_schedule_executes_production_native_selection_for_both_nonadjacent_transitions(native_selection):
    from tools.viewer.selfplay import order_supply_crew, select_scientist
    driver, capture = native_selection([0, 1, 2, 3], 0)
    orders, selected, checks = [], [], []
    observed_orders = OrderCaptureModel(lambda: capture.latest('hello')['seat'], orders)

    def select(scientist, name):
        select_scientist(driver, capture, scientist, name)
        selected.append(capture.latest('hello')['seat'])

    def pick(menu, label, tool):
        orders.append({'scientist': capture.latest('hello')['seat'],
                       'lane': {'Supply power:': 'power', 'Supply biofilter:': 'biofilter'}[label]})
        if label == 'Supply biofilter:':
            receipt = biofilter_receipt()
            observed_orders.rows.append(receipt)
            return receipt

    def reconnect():
        assert capture.latest('hello')['seat'] == 1
        assert orders == [{'scientist': 1, 'lane': 'power'}, {'scientist': 2, 'lane': 'biofilter'}]

    order_supply_crew(select, pick, reconnect, observed_orders, checks)
    assert selected == [1, 2, 1, 3, 0] and len(checks) == 2


@pytest.mark.parametrize('target', [2, 9])
def test_browser_selection_keeps_direct_card_input_and_current_scientist_noop(native_selection, target):
    from tools.viewer.selfplay import select_scientist
    _, capture = native_selection([7, 2, 9, 5], 2)

    class Cards(Browser):
        def __init__(self):
            self.pressed = []

        def crew_button(self, scientist, name):
            return {'scientist': scientist}

        def press(self, button):
            scientist = button['scientist']
            self.pressed.append(scientist)
            hello = capture.latest('hello')
            hello = {**hello, 'seat': scientist}
            receipt = {'type': 'result', 'tool': 'select_scientist', 'turn_id': 1,
                       'arguments': {'scientist': scientist}, 'content': json.dumps({'status': 'selected'})}
            with capture.path.open('a') as stream:
                stream.write(json.dumps(receipt) + '\n' + json.dumps(hello) + '\n')

    driver = Cards()
    select_scientist(driver, capture, target, 'requested scientist')
    assert capture.latest('hello')['seat'] == target
    assert driver.pressed == ([] if target == 2 else [target])


@pytest.mark.parametrize('lost_after_reconnect', [False, True])
def test_both_supply_orders_run_before_reconnect_and_survive_other_crew_selection(lost_after_reconnect):
    from tools.viewer.selfplay import order_supply_crew
    selected = 0
    orders = []
    checks = []
    reconnects = []
    observed_orders = OrderCaptureModel(lambda: selected, orders)

    def select(scientist, name):
        nonlocal selected
        selected = scientist

    def pick(menu, label, tool):
        assert menu == 'Orders' and tool == 'standing_order'
        lane = {'Supply power:': 'power', 'Supply biofilter:': 'biofilter'}[label]
        orders.append({'scientist': selected, 'lane': lane})
        if lane == 'biofilter':
            receipt = biofilter_receipt()
            observed_orders.rows.append(receipt)
            return receipt

    def reconnect():
        assert selected == 1, 'Kepler selection must survive reconnect'
        assert orders == [{'scientist': 1, 'lane': 'power'},
                          {'scientist': 2, 'lane': 'biofilter'}], 'Both trips need their head start'
        reconnects.append(selected)
        if lost_after_reconnect:
            orders.clear()

    if lost_after_reconnect:
        with pytest.raises(RuntimeError, match='Margulis order continues'):
            order_supply_crew(select, pick, reconnect, observed_orders, checks)
        assert selected == 3
    else:
        order_supply_crew(select, pick, reconnect, observed_orders, checks)
        assert selected == 0 and len(checks) == 2
    assert reconnects == [1]


@pytest.mark.parametrize('rejected_lane', ['power', 'biofilter'])
def test_rejected_supply_order_stays_primary_and_does_not_reconnect(rejected_lane):
    from tools.viewer.selfplay import order_supply_crew
    original = RuntimeError('actual standing order rejected')
    reconnects = []

    def pick(menu, label, tool):
        if label == {'power': 'Supply power:', 'biofilter': 'Supply biofilter:'}[rejected_lane]:
            raise original

    with pytest.raises(RuntimeError) as raised:
        order_supply_crew(lambda scientist, name: None, pick,
                          lambda: reconnects.append(True), OrderCaptureModel(lambda: 2, []), [])
    assert raised.value is original and not reconnects


@pytest.mark.parametrize('budget,offered', [
    ('ping_cost = 0', True), ('channels = ["Ping"]', True),
    ('ping_cost = 1\nchannels = ["Note"]', False), ('channels = []', False), ('', False),
])
def test_signal_config_uses_the_actual_public_tool_opt_in(tmp_path, budget, offered):
    from tools.viewer.ping_selfplay import config_inputs
    path = tmp_path / 'config.toml'
    path.write_text('seed = 7\n[agents]\ncount = 2\n[agents.bandwidth]\n' + budget + '\n')
    if offered:
        data, seed = config_inputs(path)
        assert seed == 7 and data == path.read_bytes()
    else:
        with pytest.raises(ValueError, match='does not offer pings'):
            config_inputs(path)


def test_canonical_signal_flag_refuses_before_host_or_output(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer import selfplay
    monkeypatch.setattr(selfplay.subprocess, 'Popen', lambda *_a, **_k: pytest.fail('No host'))
    with pytest.raises(ValueError, match='canonical mission does not offer pings'):
        selfplay.run(SimpleNamespace(test_pings=True, mission='first_supply', out=tmp_path / 'absent'))
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('invalid', ['seed = -1', 'seed = true', 'count = 1'])
def test_signal_config_rejects_an_unbound_seed_or_no_recipient(tmp_path, invalid):
    from tools.viewer.ping_selfplay import config_inputs
    path = tmp_path / 'config.toml'
    path.write_text(('seed = 42\n[agents]\ncount = 2\n[agents.bandwidth]\nping_cost = 1\n')
                    .replace('seed = 42' if invalid.startswith('seed') else 'count = 2', invalid))
    with pytest.raises(ValueError):
        config_inputs(path)


def test_live_signal_hello_checks_the_production_offer():
    # The host's import also establishes its local baseline helper path.
    from tools.seat.continuous import send_message_tool
    from tools.viewer.ping_selfplay import check_hello
    hello = {'seat': 0, 'session_id': 'creator-world', 'teammates': [{'agent_id': 1, 'name': 'Kepler'}],
             'tools': [send_message_tool({'bandwidth_budget': {'ping_cost': 2}})['function']]}
    check_hello(hello)
    hello['tools'] = [send_message_tool({'bandwidth_budget': {}})['function']]
    with pytest.raises(RuntimeError, match='does not offer the ping tool'):
        check_hello(hello)


@pytest.mark.parametrize('budget,offered', [({'ping_cost': 2}, True), ({}, False),
                                          ({'ping_cost': 2, 'channels': ['Note']}, False)])
def test_signal_hello_uses_actual_controller_seat_tools(budget, offered):
    from types import SimpleNamespace
    from tools.seat.continuous import ControllerSeat
    from tools.viewer.ping_selfplay import check_hello
    seat = ControllerSeat.__new__(ControllerSeat)
    seat.selected = 0
    seat.game = SimpleNamespace(config_text='seed = 42\n',
                                episode_info={'agent_count': 2, 'bandwidth_budget': budget})
    hello = {'seat': 0, 'session_id': 'creator-world',
             'teammates': [{'agent_id': 1, 'name': 'Kepler'}],
             'tools': seat._tools()}
    assert all('name' in tool and 'function' not in tool for tool in hello['tools'])
    if offered:
        assert check_hello(hello) == 'creator-world'
    else:
        with pytest.raises(RuntimeError, match='does not offer the ping tool'):
            check_hello(hello)


def test_signal_hello_does_not_accept_model_api_tools():
    from tools.seat.continuous import send_message_tool
    from tools.viewer.ping_selfplay import check_hello
    hello = {'seat': 0, 'session_id': 'creator-world',
             'teammates': [{'agent_id': 1, 'name': 'Kepler'}],
             'tools': [send_message_tool({'bandwidth_budget': {'ping_cost': 2}})]}
    with pytest.raises(RuntimeError, match='does not offer the ping tool'):
        check_hello(hello)


@pytest.mark.parametrize('session', [None, 'new-session'])
def test_signal_reconnect_refuses_missing_or_replaced_session(session):
    from tools.viewer.ping_selfplay import check_hello
    with pytest.raises(RuntimeError, match='session'):
        check_hello({'session_id': session}, expected_session='original-session')


@pytest.mark.parametrize('mutation', [None, 'identity', 'arguments', 'error', 'missing_identity'])
def test_signal_reconnect_accepts_only_bound_receipt_replay(tmp_path, mutation):
    from tools.viewer.ping_selfplay import check_reconnect_commands
    old = {'type': 'result', 'turn_id': 12, 'tool': 'send_message',
           'arguments': {'kind': 'ping', 'ping': 'look', 'to': '1'}, 'content': '{}'}
    later = dict(old, content='{"sent": [{"status": "delivered"}]}')
    if mutation == 'identity':
        later['turn_id'] = 13
    elif mutation == 'arguments':
        later['arguments'] = dict(old['arguments'], to='all')
    elif mutation == 'error':
        later = {'type': 'error', 'message_type': 'command'}
    elif mutation == 'missing_identity':
        old.pop('turn_id')
        later.pop('turn_id')
    path = tmp_path / 'seat.jsonl'
    path.write_text('\n'.join(json.dumps(r) for r in [old, later]) + '\n')
    if mutation is None:
        check_reconnect_commands(Capture(path), 1)
    else:
        with pytest.raises(RuntimeError, match='Reconnect'):
            check_reconnect_commands(Capture(path), 1)


def test_signal_spawn_failure_keeps_config_seed_and_closes_private_stream(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer import ping_selfplay
    path = tmp_path / 'source.toml'
    path.write_text('seed = 7\n[agents]\ncount = 2\n[agents.bandwidth]\nping_cost = 1\n')
    original = OSError('host spawn failed')
    streams = []
    def spawn(argv, **kwargs):
        config = argv[argv.index('--config') + 1]
        assert Path(config).read_bytes() == path.read_bytes()
        assert argv[argv.index('--seed') + 1] == '7'
        assert 'THAW_SIM_EXTRA_ARGS' not in kwargs['env']
        streams.append(kwargs['stdout'])
        raise original
    from pathlib import Path
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS', '--unrecorded-modifier')
    monkeypatch.setattr(ping_selfplay.subprocess, 'Popen', spawn)
    args = SimpleNamespace(config=path, out=tmp_path / 'runs', renderer='native', pace=10,
                           bridge_binary=tmp_path / 'bridge')
    with pytest.raises(OSError) as raised:
        ping_selfplay.run(args)
    assert raised.value is original and streams[0].closed
    out = next(args.out.iterdir())
    assert not (out / 'host.private.log').exists()
    assert not (out / 'result.json').exists()
    assert json.loads((out / 'failure.json').read_text())['status'] == 'failed'


@pytest.mark.parametrize('fail_exercise', [False, True])
def test_signal_launcher_reconnect_and_partial_teardown_preserve_first_error(tmp_path, monkeypatch, fail_exercise):
    from types import SimpleNamespace
    from tools.viewer import ping_selfplay
    from tools.seat.continuous import send_message_tool
    from pathlib import Path
    fake_clock(monkeypatch)
    events = []
    path = tmp_path / 'source.toml'
    path.write_text('seed = 7\n[agents]\ncount = 2\n[agents.bandwidth]\nping_cost = 1\n')
    hello = {'type': 'hello', 'seat': 0, 'session_id': 'creator-world', 'teammates': [{'agent_id': 1, 'name': 'Kepler'}],
             'tools': [send_message_tool({'bandwidth_budget': {'ping_cost': 1}})['function']]}
    seat = [None]
    def append(*rows):
        with seat[0].open('a') as stream:
            stream.write(''.join(json.dumps(r) + '\n' for r in rows))
    def spawn(argv, **kwargs):
        folder = Path(argv[argv.index('--out') + 1])
        folder.mkdir()
        seat[0] = folder / 'seat.jsonl'
        append(hello, {'type': 'turn'}, {'type': 'view', 'obs': {'tick': 0}})
        kwargs['stdout'].write('Local player route: ws://local/seat/0?token=private-token\n')
        kwargs['stdout'].flush()
        return SimpleNamespace(poll=lambda: None)
    class Driver:
        def __init__(self, args, route, out):
            assert route.endswith('token=private-token')
        def focus(self):
            events.append('focus')
        def displayed(self, tick):
            events.append(('displayed', tick))
        def framed(self):
            events.append('framed')
        def checked_screenshot(self, path):
            path.write_bytes(b'fixture')
        def button(self, label):
            return {'key': 'Enter', 'bounds': [10, 20, 60, 30]}
        def click(self, x, y):
            assert (x, y) == (40, 35)
            append({'type': 'result', 'turn_id': 1, 'tool': 'start_game', 'arguments': {}, 'content': '{}'},
                   {'type': 'view', 'obs': {'tick': 2}})
        def reconnect(self):
            events.append('reconnect')
            append(hello, {'type': 'result', 'turn_id': 1, 'tool': 'start_game', 'arguments': {}, 'content': '{}'},
                   {'type': 'view', 'obs': {'tick': 20}})
        def close(self):
            events.append('close')
            if fail_exercise:
                raise OSError('secondary close failure')
    original = RuntimeError('signal receipt failed')
    def exercise(*_args):
        events.append('exercise')
        if fail_exercise:
            raise original
    monkeypatch.setattr(ping_selfplay.subprocess, 'Popen', spawn)
    monkeypatch.setattr(ping_selfplay, 'Native', Driver)
    monkeypatch.setattr(ping_selfplay, 'exercise_pings', exercise)
    monkeypatch.setattr(ping_selfplay, 'stop', lambda _host: events.append('stop'))
    args = SimpleNamespace(config=path, out=tmp_path / 'runs', renderer='native', pace=10,
                           bridge_binary=tmp_path / 'bridge')
    if fail_exercise:
        with pytest.raises(RuntimeError) as raised:
            ping_selfplay.run(args)
        assert raised.value is original
        assert events[-2:] == ['close', 'stop'] and 'reconnect' not in events
    else:
        out = ping_selfplay.run(args)
        result = json.loads((out / 'result.json').read_text())
        assert result['scope'] == 'creator signal input exercise' and result['last_tick'] == 20
        assert result['seed'] == 7 and 'reconnect' in events
    out = next(args.out.iterdir())
    assert not (out / 'host.private.log').exists()


@pytest.mark.parametrize('failure', ['report', 'interrupt'])
def test_signal_failure_reporting_cannot_replace_the_original_failure(tmp_path, monkeypatch, failure):
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import ping_selfplay
    config = tmp_path / 'config.toml'
    config.write_text('seed = 42\n[agents]\ncount = 2\n[agents.bandwidth]\nping_cost = 1\n')
    original = OSError('primary spawn failure') if failure == 'report' else KeyboardInterrupt('primary interrupt')
    streams = []
    def spawn(*_args, **kwargs):
        streams.append(kwargs['stdout'])
        raise original
    def stop(_host):
        if failure == 'interrupt':
            raise OSError('secondary cleanup failure')
    write_text = Path.write_text
    def fail_report(path, *args, **kwargs):
        if failure == 'report' and path.name == 'failure.json':
            raise OSError('secondary report failure')
        return write_text(path, *args, **kwargs)
    monkeypatch.setattr(ping_selfplay.subprocess, 'Popen', spawn)
    monkeypatch.setattr(ping_selfplay, 'stop', stop)
    monkeypatch.setattr(Path, 'write_text', fail_report)
    args = SimpleNamespace(config=config, out=tmp_path / 'runs', renderer='native', pace=10,
                           bridge_binary=tmp_path / 'bridge')
    with pytest.raises(type(original)) as raised:
        ping_selfplay.run(args)
    assert raised.value is original and streams[0].closed
    assert any('secondary' in note for note in original.__notes__)
    out = next(args.out.iterdir())
    assert not (out / 'host.private.log').exists() and not (out / 'result.json').exists()


def test_partial_browser_cleanup_redacts_private_route_in_every_record(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer.selfplay import Browser
    token = 'private-review-token'
    route = 'ws://localhost/seat/0?token=' + token
    original = RuntimeError('startup ' + route)
    streams = []
    class Logs:
        def close(self):
            raise OSError('cleanup ' + route)
    def open_driver(self, args, actual_route, out):
        assert actual_route == route
        self.public_logs = Logs()
        self.ui_log = (out / 'viewer-ui.jsonl').open('w')
        streams.append(self.ui_log)
        raise original
    monkeypatch.setattr(Browser, 'open', open_driver)
    with pytest.raises(RuntimeError) as raised:
        Browser(SimpleNamespace(), route, tmp_path)
    assert raised.value is original and streams[0].closed
    assert '[redacted]' in (tmp_path / 'driver-cleanup-errors.json').read_text()
    assert not any(token.encode() in p.read_bytes() for p in tmp_path.iterdir() if p.is_file())


@pytest.mark.parametrize('driver_class,stream_name', [(Browser, 'ui_log'), (Native, 'viewer_log')])
def test_interrupted_driver_constructor_closes_its_partial_stream(tmp_path, monkeypatch, driver_class, stream_name):
    from types import SimpleNamespace
    original = KeyboardInterrupt('interrupted after acquiring a stream')
    streams = []
    def open_driver(self, args, route, out):
        stream = (out / 'partial.log').open('w')
        setattr(self, stream_name, stream)
        streams.append(stream)
        raise original
    monkeypatch.setattr(driver_class, 'open', open_driver)
    with pytest.raises(KeyboardInterrupt) as raised:
        driver_class(SimpleNamespace(), 'ws://local', tmp_path)
    assert raised.value is original and streams[0].closed


@pytest.mark.parametrize('bounded_call', [False, True])
def test_teardown_attempts_after_cleanup_interrupt_and_preserves_first(bounded_call):
    from tools.viewer.cleanup import Teardown
    first = RuntimeError('primary failure')
    secondary = KeyboardInterrupt('cleanup interrupted')
    teardown = Teardown(first=first)
    events = []
    def interrupt():
        raise secondary
    teardown.attempt('Interrupted cleanup', interrupt, timeout=1 if bounded_call else None)
    teardown.attempt('Remaining cleanup', lambda: events.append('completed'))
    with pytest.raises(RuntimeError) as raised:
        teardown.raise_first()
    assert raised.value is first and events == ['completed']
    assert any('KeyboardInterrupt' in note for note in first.__notes__)


def fake_clock(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr('tools.viewer.selfplay.time.monotonic', lambda: clock[0])
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda value: clock.__setitem__(0, clock[0] + value))
    return clock


@pytest.mark.parametrize('already_ego', [False, True])
def test_view_waits_for_geometry_and_does_not_toggle_an_incomplete_selected_mode(tmp_path, monkeypatch, already_ego):
    clock = fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self):
            return {'camera': 'ego' if already_ego or events else 'scene',
                    'ego_geometry_ready': clock[0] >= .3, 'buttons': []}
        def key(self, key):
            events.append(key)
    events = []
    Driver().set_view(True, Capture(tmp_path / 'seat.jsonl'))
    assert events == ([] if already_ego else ['v'])
    assert clock[0] >= .3
    assert not UIInput.geometry_complete({'camera': 'ego', 'ego_geometry_ready': 1})
    assert not UIInput.geometry_complete({'camera': 'ego'})
    assert UIInput.geometry_complete({'camera': 'scene'})


@pytest.mark.parametrize('camera', ['scene', 'full', 'follow'])
def test_selected_scene_waits_until_the_preparation_card_clears(tmp_path, monkeypatch, camera):
    clock = fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self):
            return {'camera': camera, 'ego_geometry_ready': True,
                    'view_geometry_ready': clock[0] >= .3}
        def key(self, key):
            raise AssertionError('An already selected view must not be toggled')
    Driver().set_view(False, Capture(tmp_path / 'seat.jsonl'))
    assert clock[0] >= .3
    for pending in [False, None, 1, 'true']:
        assert not UIInput.geometry_complete({'camera': camera,
            'ego_geometry_ready': True, 'view_geometry_ready': pending})


def test_field_arrival_and_framing_require_geometry_not_only_tick_and_mode(monkeypatch):
    clock = fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self):
            return {'camera': 'ego', 'displayed_tick': 79, 'displayed_zone': 107,
                    'ego_geometry_ready': clock[0] >= .3}
    assert Driver().displayed(79, 107)['ego_geometry_ready'] is True
    clock[0] = 0
    Driver().framed()
    assert clock[0] >= .3


def test_checked_screenshot_reuses_initial_panel_snapshot_and_reads_after_capture(tmp_path, monkeypatch):
    fake_clock(monkeypatch)
    events = []
    monkeypatch.setattr('tools.viewer.selfplay.check_image',
                        lambda _path, **kwargs: events.append(('image', kwargs)))
    class Video:
        def witness(self, path, field):
            events.append(('witness', path.name, field))
    class Driver(UIInput):
        video = Video()
        def ui(self):
            events.append('ui')
            return {'camera': 'ego', 'displayed_tick': 100, 'ego_geometry_ready': True}
        def screenshot(self, path):
            events.append('capture')
            path.write_bytes(b'capture')
    Driver().checked_screenshot(tmp_path / 'field.png', field=True)
    assert events == ['ui', 'capture', 'ui', ('image', {'field': True}),
                      ('witness', 'field.png', True)]


def test_checked_screenshot_rejects_overlapping_panels_in_initial_snapshot(tmp_path, monkeypatch):
    fake_clock(monkeypatch)
    reads = []
    class Driver(UIInput):
        def ui(self):
            reads.append('ui')
            return {'camera': 'ego', 'displayed_tick': 100, 'ego_geometry_ready': True,
                    'scientist_card_bounds': [10, 10, 199, 128],
                    'menu_bounds': [10, 60, 232, 108]}
        def screenshot(self, _path):
            pytest.fail('Overlapping panels must refuse before capture')
    with pytest.raises(RuntimeError, match='covers the scientist'):
        Driver().checked_screenshot(tmp_path / 'field.png', field=True)
    assert reads == ['ui'] and not list(tmp_path.iterdir())


@pytest.mark.parametrize('changed', [{'camera': 'scene'}, {'ego_geometry_ready': False},
                                   {'displayed_tick': 99}])
def test_checked_screenshot_uses_fresh_postcapture_and_retry_snapshots(tmp_path, monkeypatch, changed):
    fake_clock(monkeypatch)
    accepted = []
    monkeypatch.setattr('tools.viewer.selfplay.check_image',
                        lambda path, **_kwargs: accepted.append(path.read_bytes()))
    initial = {'camera': 'ego', 'displayed_tick': 100, 'ego_geometry_ready': True}
    states = [initial, {**initial, **changed}, {**initial, 'displayed_tick': 101},
              {**initial, 'displayed_tick': 101}]
    reads, witnesses = [], []
    class Video:
        def witness(self, path, field):
            witnesses.append((path.read_bytes(), field))
    class Driver(UIInput):
        video = Video()
        shots = 0
        def ui(self):
            state = states.pop(0)
            reads.append(state)
            return state
        def screenshot(self, path):
            self.shots += 1
            path.write_bytes(str(self.shots).encode())
    path = tmp_path / 'field.png'
    driver = Driver()
    driver.checked_screenshot(path, field=True)
    assert driver.shots == 2 and len(reads) == 4 and not states
    assert accepted == [b'2'] and witnesses == [(b'2', True)]
    assert path.read_bytes() == b'2'
    assert [p.read_bytes() for p in tmp_path.glob('field-incomplete-*.png')] == [b'1']


def test_helmet_observations_use_one_fresh_snapshot_for_pose_tick_and_viewport(tmp_path, monkeypatch):
    fake_clock(monkeypatch)
    forward, rotated = [0, 0, 1], [1, 0, 0]
    initial = {'displayed_tick': 100, 'pose': {'forward': forward}, 'viewport': [1000, 600]}
    def observation(direction, tick):
        return {'pose': {'forward': direction}, 'displayed_tick': tick}
    states = {'initial': [initial],
              'rotation': [observation(forward, 100), observation(rotated, 101)],
              'reset': [observation(forward, 99), observation(rotated, 102),
                        observation(forward, 103)]}
    reads, inputs, shots = [], [], []
    class Driver(Browser):
        def __init__(self):
            self.phase = 'initial'
        def ui(self):
            reads.append(self.phase)
            return states[self.phase].pop(0)
        def call(self, method, **params):
            inputs.append((method, params))
            if params['type'] == 'mouseReleased':
                self.phase = 'rotation'
        def checked_screenshot(self, path, **kwargs):
            shots.append((path.name, kwargs))
        def key(self, key):
            assert key == 'Home'
            self.phase = 'reset'
    Driver().check_helmet_look(Capture(tmp_path / 'seat.jsonl'), tmp_path)
    assert reads == ['initial', 'rotation', 'rotation', 'reset', 'reset', 'reset']
    assert all(not remaining for remaining in states.values())
    assert inputs[0] == ('Input.dispatchMouseEvent', {'type': 'mouseMoved', 'x': 500, 'y': 330})
    assert shots == [('grove-look.png', {'field': True})]


def test_capture_waits_and_retains_images_crossing_a_session_or_key_reset(tmp_path, monkeypatch):
    clock = fake_clock(monkeypatch)
    monkeypatch.setattr('tools.viewer.selfplay.check_image', lambda *_args, **_kwargs: None)
    class Driver(UIInput):
        shots = []
        def ui(self):
            reset = bool(self.shots)
            return {'camera': 'ego', 'displayed_tick': 2 if reset else 120,
                    'ego_geometry_ready': clock[0] >= (.3 if reset else .2)}
        def screenshot(self, path):
            assert self.geometry_complete(self.ui())
            self.shots.append(clock[0])
            path.write_bytes(str(len(self.shots)).encode())
    path = tmp_path / 'field.png'
    driver = Driver()
    driver.checked_screenshot(path)
    assert len(driver.shots) == 2
    assert path.read_bytes() == b'2'
    assert [p.read_bytes() for p in tmp_path.glob('field-incomplete-*.png')] == [b'1']


def test_missing_geometry_never_produces_an_accepted_field_image(tmp_path, monkeypatch):
    fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self):
            return {'camera': 'ego', 'displayed_tick': 100, 'ego_geometry_ready': False}
        def screenshot(self, _path):
            pytest.fail('Incomplete field must not be captured')
    with pytest.raises(RuntimeError, match='geometry never completed'):
        Driver().checked_screenshot(tmp_path / 'field.png', timeout=.3)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('camera', ['scene', 'ego'])
def test_recorded_witness_waits_for_detail_in_actual_reconnect_background(tmp_path, monkeypatch, camera):
    from pathlib import Path
    from PIL import Image, ImageDraw
    clock = fake_clock(monkeypatch)
    background = Path(__file__).parent / 'fixtures/reconnect-ready-background.png'
    check_image(background)
    with pytest.raises(RuntimeError, match='no visible scene detail'):
        check_image(background, field=True)
    accepted = []
    class Video:
        def witness(self, path, field):
            accepted.append((driver.shots, clock[0], field))
    class Driver(UIInput):
        shots = 0
        video = Video()
        def ui(self):
            return {'camera': camera, 'displayed_tick': 1, 'ego_geometry_ready': True}
        def screenshot(self, path):
            self.shots += 1
            with Image.open(background) as image:
                if self.shots > 1:
                    ImageDraw.Draw(image).rectangle((420, 320, 800, 500), fill='#c4a55d')
                image.save(path)
    driver = Driver()
    # The first capture must be rejected before invoking witness, rather than
    # relying on a recorder callback to reject an already accepted image.
    path = tmp_path / 'ready.png'
    driver.checked_screenshot(path)
    assert driver.shots == 2
    assert accepted == [(2, .25, False)]
    check_image(path, field=True)


@pytest.mark.parametrize('recording', [False, True])
def test_actual_reconnect_background_keeps_bounded_recorded_readiness(tmp_path, monkeypatch, recording):
    from pathlib import Path
    import shutil
    clock = fake_clock(monkeypatch)
    background = Path(__file__).parent / 'fixtures/reconnect-ready-background.png'
    witnesses = []
    class Video:
        def witness(self, path, field):
            witnesses.append((path, field))
    class Driver(UIInput):
        shots = 0
        video = Video() if recording else None
        def ui(self):
            return {'camera': 'scene', 'displayed_tick': 1}
        def screenshot(self, path):
            self.shots += 1
            shutil.copyfile(background, path)
    driver = Driver()
    path = tmp_path / 'ready.png'
    if recording:
        with pytest.raises(RuntimeError, match='no visible scene detail'):
            driver.checked_screenshot(path)
        assert clock[0] == 10
        assert driver.shots == 41
        assert witnesses == []
    else:
        driver.checked_screenshot(path)
        assert clock[0] == 0 and driver.shots == 1
    assert path.read_bytes() == background.read_bytes()


@pytest.mark.parametrize('cut', ['json_prefix', 'missing_newline'])
def test_native_ui_waits_for_the_actual_record_newline(tmp_path, cut):
    raw = (Path(__file__).parent / 'fixtures/native-process-ui.jsonl').read_bytes()
    marker = b'THAW_UI '
    boundary = raw.index(marker) + len(marker) + 592 if cut == 'json_prefix' else len(raw) - 1
    path = tmp_path / 'viewer.log'
    path.write_bytes(raw[:boundary])
    driver = object.__new__(Native)
    driver.viewer_path, driver.probe_offset = path, 0
    assert driver.ui() == {'buttons': [], 'evidence': None}
    with path.open('ab') as stream:
        stream.write(raw[boundary:])
    expected = parse_ui_line(raw.decode())
    assert driver.ui() == {**expected, 'evidence': None}
    assert expected['displayed_tick'] == 2155


@pytest.mark.parametrize('finish', [True, False])
def test_native_button_waits_for_completed_actual_ui_record(tmp_path, monkeypatch, finish):
    raw = (Path(__file__).parent / 'fixtures/native-process-ui.jsonl').read_bytes()
    boundary = raw.index(b'THAW_UI ') + len(b'THAW_UI ') + 592
    path = tmp_path / 'viewer.log'
    path.write_bytes(raw[:boundary])
    driver = object.__new__(Native)
    driver.viewer_path, driver.probe_offset = path, 0
    writes = []
    clock = [0.0]
    def complete(seconds):
        clock[0] += seconds
        if finish and not writes:
            writes.append(seconds)
            with path.open('ab') as stream:
                stream.write(raw[boundary:])
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', complete)
    monkeypatch.setattr('tools.viewer.selfplay.time.monotonic', lambda: clock[0])
    if finish:
        assert driver.button('Actions')['label'] == 'ACTIONS'
        assert len(writes) == 1 and clock[0] >= .6
    else:
        with pytest.raises(RuntimeError, match='No stable displayed control'):
            driver.button('Actions')
        assert not writes and clock[0] >= 15


@pytest.mark.parametrize('record', ['ui', 'evidence'])
def test_native_completed_malformed_probe_is_still_rejected(tmp_path, record):
    raw = (Path(__file__).parent / 'fixtures/native-process-ui.jsonl').read_bytes()
    boundary = raw.index(b'THAW_UI ') + len(b'THAW_UI ') + 592
    if record == 'evidence':
        raw = raw.replace(b'THAW_UI ', b'THAW_EVIDENCE ', 1)
        boundary += len(b'THAW_EVIDENCE ') - len(b'THAW_UI ')
    path = tmp_path / 'viewer.log'
    path.write_bytes(raw[:boundary] + b'\n')
    driver = object.__new__(Native)
    driver.viewer_path, driver.probe_offset = path, 0
    with pytest.raises(json.JSONDecodeError):
        driver.ui()


def test_native_unterminated_evidence_cannot_publish_its_body(tmp_path):
    path = tmp_path / 'viewer.log'
    raw = b'THAW_EVIDENCE {"buttons": [], "body": {"text": "actual receipt"}}\n'
    path.write_bytes(raw[:-2])
    driver = object.__new__(Native)
    driver.viewer_path, driver.probe_offset = path, 0
    assert driver.ui()['evidence'] is None
    with path.open('ab') as stream:
        stream.write(raw[-2:])
    assert driver.ui()['evidence']['body']['text'] == 'actual receipt'


def test_native_reconnect_probe_offset_excludes_stale_geometry_readiness(tmp_path):
    path = tmp_path / 'viewer.log'
    old = 'THAW_UI ' + json.dumps({'buttons': [], 'camera': 'ego', 'ego_geometry_ready': True}) + '\n'
    path.write_text(old)
    driver = object.__new__(Native)
    driver.viewer_path, driver.probe_offset = path, len(old)
    with path.open('a') as stream:
        stream.write('THAW_UI ' + json.dumps({'buttons': [], 'camera': 'ego', 'ego_geometry_ready': False}) + '\n')
    assert not driver.geometry_complete(driver.ui())
    with path.open('a') as stream:
        stream.write('THAW_UI ' + json.dumps({'buttons': [], 'camera': 'ego', 'ego_geometry_ready': True}) + '\n')
    assert driver.geometry_complete(driver.ui())


@pytest.mark.parametrize('canvas', ([0, 0, 900, 507], [0, 0, 1280, 720], [31, 19, 280, 160]))
def test_browser_focus_stays_in_canvas_and_keeps_one_enter_start_gesture(canvas, monkeypatch):
    from io import StringIO
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    x, y, width, height = canvas
    start = [x + width * .3, y + height * .6, width * .4, height * .25]
    driver = object.__new__(Browser)
    driver.ui_state = {'buttons': [{'label': 'Start', 'key': 'Enter', 'enabled': True, 'bounds': start}]}
    driver.ui_log = StringIO()
    driver.ui = lambda: driver.ui_state
    events = []
    def call(method, **params):
        if method == 'Runtime.evaluate':
            assert 'getBoundingClientRect' in params['expression']
            return {'result': {'value': canvas}}
        events.append((method, params))
        return {}
    driver.call = call
    driver.focus_game()
    driver.key('Enter')
    clicks = [p for method, p in events if method == 'Input.dispatchMouseEvent']
    assert [p['type'] for p in clicks] == ['mouseMoved', 'mousePressed', 'mouseReleased']
    px, py = clicks[0]['x'], clicks[0]['y']
    assert x < px < x + width and y < py < y + height
    a, b, w, h = start
    assert not (a <= px <= a + w and b <= py <= b + h)
    assert [(p['type'], p['key']) for method, p in events if method == 'Input.dispatchKeyEvent'] == [
        ('keyDown', 'Enter'), ('keyUp', 'Enter')]
    assert canvas_focus_point(canvas, [x + width - 16, y, 16, height])[0] < x + width - 16


@pytest.mark.parametrize('destination', ['0', '107', '114', '9999'])
def test_browser_move_keys_preserve_real_event_order_and_repeated_digits(monkeypatch, destination):
    driver = object.__new__(Browser)
    calls, guards = [], []
    driver.call = lambda method, **params: calls.append((method, params))
    def no_sleep(_):
        raise AssertionError('Move event delivery must not add fixed sleeps')
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', no_sleep)
    keys = ['m', *destination, 'Enter']
    driver.move_keys(keys, before_key=lambda: guards.append(len(calls)))
    assert guards == list(range(0, len(keys) * 2, 2))
    expected = []
    for key in keys:
        code, vk = ('KeyM', 77) if key == 'm' else ('Enter', 13) if key == 'Enter' else (f'Digit{key}', ord(key))
        expected.extend([('Input.dispatchKeyEvent', dict(type=kind, key=key, code=code,
                         windowsVirtualKeyCode=vk)) for kind in ('keyDown', 'keyUp')])
    assert calls == expected


@pytest.mark.parametrize('keys', [[], ['m', 'Enter'], ['m', '107', 'Enter'],
    ['m', 'x', 'Enter'], ['m', '١', 'Enter'], ['m', True, 'Enter'],
    ['p', '1', 'Enter'], ['m', '1', 'Escape']])
def test_browser_move_keys_reject_invalid_sequences_before_any_input(keys):
    driver = object.__new__(Browser)
    calls = []
    driver.call = lambda *args, **kwargs: calls.append((args, kwargs))
    with pytest.raises(ValueError, match='destination digits'):
        driver.move_keys(keys, before_key=lambda: calls.append('guard'))
    assert calls == []


@pytest.mark.parametrize('refuse_at', [0, 1, 4])
def test_browser_move_keys_stop_at_each_original_pre_key_guard(refuse_at):
    driver = object.__new__(Browser)
    calls, guards = [], []
    driver.call = lambda method, **params: calls.append((method, params))
    def guard():
        guards.append(len(guards))
        if guards[-1] == refuse_at:
            raise RuntimeError('Observed End or selected state changed')
    with pytest.raises(RuntimeError, match='Observed End'):
        driver.move_keys(['m', '1', '0', '7', 'Enter'], before_key=guard)
    assert len(calls) == refuse_at * 2
    assert not any(params['key'] == 'Enter' for _, params in calls)


def test_browser_default_key_retains_both_original_pacing_sleeps(monkeypatch):
    driver = object.__new__(Browser)
    calls, sleeps = [], []
    driver.call = lambda method, **params: calls.append((method, params))
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', sleeps.append)
    driver.key('1')
    assert [params['type'] for _, params in calls] == ['keyDown', 'keyUp']
    assert sleeps == [.1, .1]


def reconnect_picker_driver(entry='choice'):
    from io import StringIO
    driver = object.__new__(Browser)
    button = {'key': 'B' if entry == 'menu' else '2',
              'label': 'ACTIONS' if entry == 'menu' else '2   build comm relay (1 ceramic)',
              'enabled': True, 'bounds': [20, 40, 100, 30]}
    driver.ui_state = {'displayed_tick': 1400, 'camera': 'ego', 'ego_geometry_ready': True,
                       'debrief': False, 'composer': None, 'buttons': [button],
                       'menu_bounds': None if entry == 'menu' else [10, 30, 200, 100]}
    driver.ui = lambda: driver.ui_state
    driver.ui_log = StringIO()
    return driver, button


@pytest.mark.parametrize('entry', ['menu', 'choice'])
def test_reconnect_picker_emits_original_real_mouse_event_order_without_pacing(monkeypatch, entry):
    driver, button = reconnect_picker_driver(entry)
    calls = []
    driver.call = lambda method, **params: calls.append((method, params))
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep',
                        lambda _: pytest.fail('Picker input must not add fixed event sleeps'))
    driver.reconnect_picker_click(button, mission='reconnect_expedition', entry=entry)
    assert calls == [('Input.dispatchMouseEvent', dict(type='mouseMoved', x=70, y=55)),
                     ('Input.dispatchMouseEvent', dict(type='mousePressed', x=70, y=55,
                                                      button='left', clickCount=1)),
                     ('Input.dispatchMouseEvent', dict(type='mouseReleased', x=70, y=55,
                                                      button='left', clickCount=1))]
    assert json.loads(driver.ui_log.getvalue()) == {'click': [70, 55], 'state': driver.ui_state}


@pytest.mark.parametrize('failure', ['mission', 'entry', 'missing_tick', 'wrong_camera',
    'debrief', 'composer', 'unready', 'closed_picker', 'missing_button', 'disabled',
    'changed_button', 'duplicate_key', 'wrong_key', 'nonfinite_bounds', 'empty_bounds'])
def test_reconnect_picker_refuses_stale_missing_disabled_or_wrong_context_before_input(failure):
    driver, button = reconnect_picker_driver()
    requested = copy.deepcopy(button)
    mission, entry = 'reconnect_expedition', 'choice'
    if failure == 'mission':
        mission = 'living_colony'
    elif failure == 'entry':
        entry = 'world'
    elif failure == 'missing_tick':
        driver.ui_state.pop('displayed_tick')
    elif failure == 'wrong_camera':
        driver.ui_state['camera'] = 'loading'
    elif failure == 'debrief':
        driver.ui_state['debrief'] = True
    elif failure == 'composer':
        driver.ui_state['composer'] = {}
    elif failure == 'unready':
        driver.ui_state['ego_geometry_ready'] = False
    elif failure == 'closed_picker':
        driver.ui_state['menu_bounds'] = None
    elif failure == 'missing_button':
        driver.ui_state['buttons'].clear()
    elif failure == 'disabled':
        button['enabled'] = requested['enabled'] = False
    elif failure == 'changed_button':
        button['bounds'][0] += 1
    elif failure == 'duplicate_key':
        driver.ui_state['buttons'].append(copy.deepcopy(button))
    elif failure == 'wrong_key':
        button['key'] = requested['key'] = 'B'
    elif failure == 'nonfinite_bounds':
        button['bounds'][0] = requested['bounds'][0] = float('inf')
    else:
        button['bounds'][2] = requested['bounds'][2] = 0
    calls = []
    driver.call = lambda *args, **kwargs: calls.append((args, kwargs))
    with pytest.raises((ValueError, RuntimeError), match='[Pp]icker'):
        driver.reconnect_picker_click(requested, mission=mission, entry=entry)
    assert calls == [] and driver.ui_log.getvalue() == ''


@pytest.mark.parametrize('failure', ['open_picker', 'wrong_menu'])
def test_reconnect_picker_menu_refuses_foreign_entry_context(failure):
    driver, button = reconnect_picker_driver('menu')
    if failure == 'open_picker':
        driver.ui_state['menu_bounds'] = [10, 30, 200, 100]
    else:
        button['label'] = 'ORDERS'
    calls = []
    driver.call = lambda *args, **kwargs: calls.append((args, kwargs))
    with pytest.raises(RuntimeError, match='picker'):
        driver.reconnect_picker_click(button, mission='reconnect_expedition', entry='menu')
    assert calls == []


@pytest.mark.parametrize('fail_event', [0, 1, 2])
def test_reconnect_picker_preserves_real_transport_failure_without_fallback(fail_event):
    driver, button = reconnect_picker_driver()
    calls = []
    def call(method, **params):
        calls.append(params)
        if len(calls) == fail_event + 1:
            raise RuntimeError('CDP transport failure')
    driver.call = call
    with pytest.raises(RuntimeError, match='CDP transport failure'):
        driver.reconnect_picker_click(button, mission='reconnect_expedition', entry='choice')
    assert len(calls) == fail_event + 1


def test_browser_default_click_preserves_original_events_and_both_pacing_sleeps(monkeypatch):
    from io import StringIO
    driver = object.__new__(Browser)
    driver.ui_log, driver.ui_state = StringIO(), {}
    calls, sleeps = [], []
    driver.call = lambda method, **params: calls.append((method, params))
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', sleeps.append)
    driver.click(70, 55)
    assert [params['type'] for _, params in calls] == ['mouseMoved', 'mousePressed', 'mouseReleased']
    assert sleeps == [.15, .15]


@pytest.mark.parametrize('driver_type,mission', [(Native, 'reconnect_expedition'),
    (Browser, 'living_colony'), (Browser, 'research_fieldwork'), (Browser, 'first_supply')])
def test_reconnect_picker_dispatch_leaves_other_browser_missions_and_native_unchanged(
        tmp_path, monkeypatch, driver_type, mission):
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text(json.dumps({'type': 'view', 'obs': {'tick': 10}}) + '\n')
    capture = Capture(path)
    events = []
    class Driver(driver_type):
        opened = False
        def ui(self):
            buttons = [{'key': 'B', 'label': 'Actions', 'enabled': True, 'bounds': [0, 0, 40, 20]}]
            if self.opened:
                buttons.append({'key': '1', 'label': 'build comm relay', 'enabled': True,
                                'bounds': [0, 20, 100, 20]})
            return {'displayed_tick': 10, 'camera': 'scene', 'buttons': buttons,
                    'menu_bounds': [0, 0, 100, 40] if self.opened else None}
        def press(self, button):
            events.append(('legacy-press', button['key']))
            if button['key'] == 'B':
                self.opened = True
            else:
                with path.open('a') as stream:
                    stream.write(json.dumps({'type': 'result', 'tool': 'build',
                                             'content': '{"status":"queued"}'}) + '\n')
        def reconnect_picker_click(self, *args, **kwargs):
            pytest.fail('Ordered picker input escaped its reconnect browser scope')
        def check_menu_sound(self):
            events.append(('menu-sound',))
        def checked_screenshot(self, target):
            events.append(('witness', target.name))
    driver = object.__new__(Driver)
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'run')
    pick = next(node for node in run.body if isinstance(node, ast.FunctionDef) and node.name == 'pick')
    ns = dict(vars(selfplay), driver=driver, capture=capture, out=tmp_path,
              args=SimpleNamespace(mission=mission, enable_sound=True))
    exec(compile(ast.fix_missing_locations(ast.Module(body=[pick], type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)
    ns['pick']('Actions', 'build comm relay', 'build')
    assert [event for event in events if event[0] == 'legacy-press'] == [
        ('legacy-press', 'B'), ('legacy-press', '1')]
    assert events.index(('witness', 'actions-menu.png')) < events.index(('legacy-press', '1'))


@pytest.mark.parametrize('driver_type,mission,failure', [
    (Browser, 'changing_habitat', None), (Browser, 'first_supply', None),
    (Browser, 'living_colony', None), (Browser, 'research_fieldwork', None),
    (Browser, 'reconnect_expedition', None), (Native, 'reconnect_expedition', None),
    (Native, 'changing_habitat', None), (Native, 'living_colony', None),
    (Native, 'first_supply', None),
    *[(Browser, mission, failure) for mission in ('changing_habitat', 'living_colony', 'reconnect_expedition')
      for failure in (
        'missing_receipt', 'refused_receipt', 'missing_arrival', 'busy_arrival', 'missing_display')]])
def test_move_entry_composes_actual_command_receipt_arrival_and_display(
        tmp_path, monkeypatch, driver_type, mission, failure):
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    obs = {'tick': 10, 'agent': {'id': 0, 'zone': 100}}
    calls, legacy, displays = [], [], []
    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    append({'type': 'hello', 'seat': 0, 'session_id': 'selected-session'})
    append({'type': 'view', 'obs': obs})
    class Driver(driver_type):
        def accept(self, key):
            if key == 'm':
                self.destination = ''
            elif key.isdigit():
                self.destination += key
            elif key == 'Enter':
                target = int(self.destination)
                if failure != 'missing_receipt':
                    append({'type': 'result', 'tool': 'move_to',
                        'arguments': {'target_zone': target},
                        'content': json.dumps({'status': 'refused' if failure == 'refused_receipt'
                                              else 'queued'})})
                if failure != 'missing_arrival':
                    obs['tick'] += 10
                    obs['agent']['zone'] = target
                    if failure == 'busy_arrival':
                        obs['agent']['location'] = {'kind': 'on_route'}
                    append({'type': 'view', 'obs': obs})
        def call(self, method, **params):
            assert method == 'Input.dispatchKeyEvent'
            calls.append(params)
            if params['type'] == 'keyDown':
                self.accept(params['key'])
            return {}
        def key(self, key):
            legacy.append(key)
            self.accept(key)
        def ui(self):
            return {'displayed_tick': None if failure == 'missing_display' else obs['tick'],
                    'displayed_zone': obs['agent']['zone'], 'camera': 'scene'}
        def displayed(self, tick, zone=None, timeout=15):
            displays.append((tick, zone))
            return UIInput.displayed(self, tick, zone, timeout)
    driver = object.__new__(Driver)
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'run')
    bodies = [n for n in run.body if isinstance(n, ast.FunctionDef)
              and n.name in ('command', 'move', 'arrive')]
    ns = dict(vars(selfplay), driver=driver, capture=capture,
              args=SimpleNamespace(mission=mission))
    exec(compile(ast.fix_missing_locations(ast.Module(body=bodies, type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)
    if failure is not None:
        with pytest.raises(RuntimeError):
            ns['move'](114)
        if failure == 'missing_display' and mission in ('changing_habitat', 'reconnect_expedition'):
            assert calls == [] and legacy == []
        else:
            assert len(calls) == 10
        if failure in ('missing_receipt', 'refused_receipt'):
            assert displays == ([(10, None)] if mission == 'changing_habitat' else [])
        if failure == 'missing_display' and mission == 'living_colony':
            assert displays == [(20, 114)]
    else:
        destinations = ([114, 107, 100] if driver_type is Browser and mission == 'living_colony'
                        else [107] if driver_type is Browser and mission == 'reconnect_expedition' else [114])
        for destination in destinations:
            ns['move'](destination)
        receipts = [row for row in capture.refresh() if row['type'] == 'result']
        assert [row['arguments']['target_zone'] for row in receipts] == destinations
        if driver_type is Browser and mission in ('changing_habitat', 'living_colony', 'reconnect_expedition'):
            keys = [key for destination in destinations for key in ['m', *str(destination), 'Enter']]
            assert [p['key'] for p in calls if p['type'] == 'keyDown'] == keys
            assert [p['key'] for p in calls if p['type'] == 'keyUp'] == keys
            assert legacy == []
            arrivals = [(20 + index * 10, destination) for index, destination in enumerate(destinations)]
            assert displays == ([(10, None)] + arrivals if mission == 'changing_habitat'
                                else [] if mission == 'reconnect_expedition' else arrivals)
        else:
            assert calls == []
            assert legacy == ['m', '1', '1', '4', 'Enter']
            assert displays == [(20, 114)]


@pytest.mark.parametrize('fail_event', [0, 1, 8, 9])
def test_browser_move_keys_preserve_cdp_failure_without_fallback(fail_event):
    driver = object.__new__(Browser)
    calls = []
    def call(method, **params):
        calls.append(params)
        if len(calls) - 1 == fail_event:
            raise RuntimeError('CDP transport refused real event')
    driver.call = call
    with pytest.raises(RuntimeError, match='CDP transport refused'):
        driver.move_keys(['m', '1', '0', '7', 'Enter'], before_key=lambda: None)
    assert len(calls) == fail_event + 1


def test_browser_focus_refuses_a_canvas_covered_by_start():
    with pytest.raises(RuntimeError, match='outside Start'):
        canvas_focus_point([0, 0, 900, 507], [0, 0, 900, 507])


def signal_browser(calls, *, active, focused=True, on_focus=lambda: None):
    """Use the real Browser methods with a CDP transport response fixture."""
    from io import StringIO
    import threading
    from types import SimpleNamespace
    driver = object.__new__(Browser)
    driver.viewport = [900, 507]
    driver.ui_state = {'buttons': [] if active else [
        {'label': 'Start', 'key': 'Enter', 'enabled': True, 'bounds': [270, 304, 360, 126]}],
        'viewport': driver.viewport, 'displayed_tick': 20 if active else 0,
        'camera': 'scene', 'focused_model_ready': True, 'focused_actor': [450, 250]}
    driver.ui_log = StringIO()
    driver.evidence_state = None
    driver.state_lock = threading.Lock()
    driver.render_errors = []
    driver.public_logs = SimpleNamespace(check=lambda: None)
    def call(method, params):
        calls.append((method, params))
        if method == 'Runtime.evaluate':
            expression = params['expression']
            if 'canvas.focus' in expression:
                assert "document.querySelector('canvas')" in expression
                assert 'if (!canvas) return null' in expression
                assert 'canvas.focus({preventScroll: true})' in expression
                assert 'return document.activeElement === canvas' in expression
                assert params['returnByValue'] is True
                on_focus()
                return {'result': {'value': focused}}
            if 'getBoundingClientRect' in expression:
                return {'result': {'value': [0, 0, 900, 507]}}
            assert expression == '0'
        else:
            assert method in ('Input.dispatchMouseEvent', 'Input.dispatchKeyEvent')
        return {}
    driver.cdp = SimpleNamespace(call=call)
    return driver


@pytest.mark.parametrize('active,old_focus', [(False, False), (True, False), (True, True)])
def test_signal_ready_uses_real_browser_focus_for_paused_start_and_active_reconnect(
        tmp_path, monkeypatch, active, old_focus):
    from tools.viewer import ping_selfplay
    fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    prior = {'type': 'result', 'turn_id': 1, 'tool': 'start_game', 'arguments': {}, 'content': '{}'}
    rows = [prior, dict(prior), {'type': 'view', 'obs': {'tick': 20}}] if active else [
        {'type': 'view', 'obs': {'tick': 0}}]
    original = ''.join(json.dumps(row) + '\n' for row in rows)
    path.write_text(original)
    calls = []
    driver = signal_browser(calls, active=active)
    queries = []
    actual_button = driver.button
    def button(label):
        queries.append(label)
        return actual_button(label)
    monkeypatch.setattr(driver, 'button', button)
    if old_focus:
        # The old consumer fails even with a present canvas and advancing world.
        monkeypatch.setattr(driver, 'focus_active_game', driver.focus_game)
        with pytest.raises(RuntimeError, match="No stable displayed control matching 'Start'"):
            ping_selfplay.ready(driver, Capture(path), reconnect_offset=1)
        assert queries == ['Start']
        assert not any('canvas.focus' in params.get('expression', '') for _, params in calls)
    else:
        ping_selfplay.ready(driver, Capture(path), reconnect_offset=1 if active else None)
        focus = [params for _, params in calls if 'canvas.focus' in params.get('expression', '')]
        pointer = [params for method, params in calls if method == 'Input.dispatchMouseEvent']
        if active:
            assert len(focus) == 1 and not pointer
            assert queries == []
            assert driver.ui_state['buttons'] == []
            assert all(method == 'Runtime.evaluate' for method, _ in calls)
        else:
            assert not focus
            assert queries == ['Start']
            assert [params['type'] for params in pointer] == ['mouseMoved', 'mousePressed', 'mouseReleased']
            x, y = pointer[0]['x'], pointer[0]['y']
            assert 0 < x < 900 and 0 < y < 507
            assert not (270 <= x <= 630 and 304 <= y <= 430)
    assert path.read_text() == original
    assert not any(method in ('Page.reload', 'Page.navigate', 'Input.dispatchKeyEvent') for method, _ in calls)


@pytest.mark.parametrize('focused,message', [(None, 'canvas is unavailable'), (False, 'did not receive')])
def test_signal_ready_refuses_missing_or_unfocused_active_canvas_without_fallback(
        tmp_path, monkeypatch, focused, message):
    from tools.viewer.ping_selfplay import ready
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text('{"type":"view","obs":{"tick":20}}\n')
    calls = []
    driver = signal_browser(calls, active=True, focused=focused)
    with pytest.raises(RuntimeError, match=message):
        ready(driver, Capture(path), reconnect_offset=0)
    assert clock[0] == 0
    assert len(calls) == 1 and calls[0][0] == 'Runtime.evaluate'


@pytest.mark.parametrize('tool', ['start_game', 'move'])
def test_signal_ready_reconnect_still_rejects_new_commands(tmp_path, monkeypatch, tool):
    from tools.viewer.ping_selfplay import ready
    fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text('{"type":"view","obs":{"tick":20}}\n')
    def command():
        with path.open('a') as stream:
            stream.write(json.dumps({'type': 'result', 'turn_id': 2, 'tool': tool,
                                     'arguments': {}, 'content': '{}'}) + '\n')
    calls = []
    driver = signal_browser(calls, active=True, on_focus=command)
    with pytest.raises(RuntimeError, match='Reconnect submitted a new command'):
        ready(driver, Capture(path), reconnect_offset=1)
    assert len(calls) == 1 and calls[0][0] == 'Runtime.evaluate'


def test_active_browser_focus_keeps_keyboard_and_pointer_input_on_cdp(monkeypatch):
    fake_clock(monkeypatch)
    calls = []
    driver = signal_browser(calls, active=True)
    driver.focus_active_game()
    assert len(calls) == 1 and calls[0][0] == 'Runtime.evaluate'
    driver.key('p')
    driver.click(300, 250)
    assert [(method, params['type']) for method, params in calls[1:]] == [
        ('Input.dispatchKeyEvent', 'keyDown'), ('Input.dispatchKeyEvent', 'keyUp'),
        ('Input.dispatchMouseEvent', 'mouseMoved'), ('Input.dispatchMouseEvent', 'mousePressed'),
        ('Input.dispatchMouseEvent', 'mouseReleased')]
    assert [params['key'] for method, params in calls if method == 'Input.dispatchKeyEvent'] == ['p', 'p']


def test_native_client_class_requires_the_exact_requested_executable():
    import ctypes as C
    from types import SimpleNamespace
    from pathlib import Path
    class Function:
        def __init__(self, body):
            self.body = body
        def __call__(self, *args):
            return self.body(*args)
    class X:
        def __init__(self, name):
            self.name = C.create_string_buffer(name.encode())
            self.freed = []
            self.XGetClassHint = Function(self.hint)
        def hint(self, display, window, hint):
            assert display == 7 and window == 12
            hint._obj.name = C.addressof(self.name)
            return 1
        def XFree(self, value):
            self.freed.append(value.value)
    driver = object.__new__(Native)
    driver.display = 7
    driver.args = SimpleNamespace(viewer_binary=Path('/candidate/viewer-mesh'))
    for name, expected in [('viewer-mesh', True), ('viewer-mesh-old', False),
                           ('other-viewer-mesh', False), ('thaw-other', False)]:
        driver.x = X(name)
        assert driver.is_client(12) is expected
        assert driver.x.freed == [C.addressof(driver.x.name)]


def evidence_state():
    return {'viewport': [900, 507], 'buttons': [], 'evidence': {
        'bounds': [280, 140, 340, 200], 'buttons': [
            {'label': 'Station evidence', 'bounds': [280, 105, 340, 30]},
            {'label': 'Older', 'bounds': [292, 298, 150, 30]}],
        'body': {'text': 'Kepler delivered 3 fuel rod\nKepler: confined until tick 150',
                 'bounds': [292, 152, 315, 135]}}}


def test_evidence_requires_rendered_facts_and_full_uncovered_bounds():
    import copy
    good = evidence_state()
    assert check_evidence(good, ['delivered 3 fuel rod', 'until tick 150']) == good['evidence']
    for change in ('missing', 'clipped', 'outside', 'covered', 'paging'):
        state = copy.deepcopy(good)
        if change == 'missing':
            state['evidence']['body']['text'] = 'No public receipt yet'
        elif change == 'clipped':
            state['evidence']['body']['bounds'][3] = 300
        elif change == 'outside':
            state['evidence']['bounds'][0] = 850
        elif change == 'covered':
            state['clock_bounds'] = [400, 125, 200, 80]
        else:
            state['evidence']['buttons'][1]['bounds'][1] = 340
        with pytest.raises(RuntimeError):
            check_evidence(state, ['delivered 3 fuel rod'])
    assert parse_evidence_line('INFO THAW_EVIDENCE ' + json.dumps(good['evidence'])) == good['evidence']
    assert parse_evidence_line('THAW_UI {"buttons": []}') is None


def test_readonly_drawer_rejects_any_command_result_or_command_error(tmp_path):
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    path.write_text(json.dumps({'type': 'view', 'obs': {'station_log': []}}) + '\n')
    require_no_commands(capture, 0)
    for row in ({'type': 'result', 'tool': 'move_to'},
                {'type': 'error', 'message_type': 'command', 'text': 'bad command'}):
        offset = len(capture.refresh())
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
        with pytest.raises(RuntimeError, match='Read-only'):
            require_no_commands(capture, offset)


@pytest.mark.parametrize('change', ['allowed', 'no_move', 'missing', 'inaccessible', 'empty', 'nonfinite', 'invalid_zone'])
def test_early_trip_uses_the_first_actual_public_crystal_offer(change):
    from tools.viewer.selfplay import public_crystal_destination
    fixture = json.loads((Path(__file__).parent / 'fixtures' / 'conflicting-report-early-move.json').read_text())
    obs = copy.deepcopy(fixture['before_move'])
    assert [zone['zone_id'] for zone in obs['world']] == [107, 149]
    if change == 'no_move':
        obs['available_actions']['can_move'] = False
    elif change == 'missing':
        obs['world'] = []
    elif change == 'inaccessible':
        obs['world'][0]['resources'][0]['accessible'] = False
    elif change in ('empty', 'nonfinite'):
        obs['world'][0]['resources'][0]['quantity'] = 0 if change == 'empty' else float('nan')
    elif change == 'invalid_zone':
        obs['world'][0]['zone_id'] = None
    if change == 'allowed':
        assert public_crystal_destination(obs) == 107
    else:
        # The second visible legal site cannot disguise an invalid first choice.
        with pytest.raises(RuntimeError):
            public_crystal_destination(obs)


@pytest.mark.parametrize('change', ['matching', 'owner', 'tool', 'target', 'outer_target', 'source', 'status', 'identity'])
def test_early_move_receipt_is_bound_to_actual_public_owner_tool_and_target(change):
    from tools.viewer.selfplay import check_queued_move
    fixture = json.loads((Path(__file__).parent / 'fixtures' / 'conflicting-report-early-move.json').read_text())
    row = copy.deepcopy(fixture['actual_queued_move'])
    content = json.loads(row['content'])
    if change == 'owner':
        content['request']['scientist'] = 1
    elif change == 'tool':
        content['request']['tool'] = 'gather'
    elif change == 'target':
        content['request']['arguments']['target_zone'] = 149
    elif change == 'outer_target':
        row['arguments']['target_zone'] = 149
    elif change == 'source':
        row['source'] = 'button'
    elif change == 'status':
        content['status'] = 'rejected'
    elif change == 'identity':
        content['command_id'] = 'different'
    row['content'] = json.dumps(content)
    if change == 'matching':
        check_queued_move(row, 0, 107)
    else:
        with pytest.raises(RuntimeError, match='Queued Move receipt'):
            check_queued_move(row, 0, 107)


@pytest.mark.parametrize('change', [None, 'wrong-owner', 'wrong-home', 'missing-home', 'busy',
                                     'no-offer', 'full', 'unoffered-slot', 'wrong-raw', 'empty-raw',
                                     'nonfinite-raw', 'duplicate-offer'])
def test_process_overlap_requires_actual_idle_home_and_offered_raw_slot(change):
    from tools.viewer.selfplay import public_process_arguments
    public = json.loads((Path(__file__).parent / 'fixtures/conflicting-report-process.json').read_text())
    obs = copy.deepcopy(public['arrival'])
    if change == 'wrong-owner':
        obs['agent']['id'] = 1
    elif change == 'wrong-home':
        obs['agent']['zone'] = 107
    elif change == 'missing-home':
        obs['world'] = [z for z in obs['world'] if z['zone_id'] != 100]
    elif change == 'busy':
        obs['agent']['last_action_outcome']['result'] = 'pending'
    elif change == 'no-offer':
        obs['available_actions']['can_process'] = []
    elif change == 'full':
        obs['available_actions']['can_process'][0]['open_slots'] = 0
    elif change == 'unoffered-slot':
        obs['available_actions']['can_process'][0]['processable_inventory_slots'] = [1]
    elif change == 'wrong-raw':
        obs['agent']['inventory'][0]['item'] = 'GeothermalOre'
    elif change == 'empty-raw':
        obs['agent']['inventory'][0]['quantity'] = 0
    elif change == 'nonfinite-raw':
        obs['agent']['inventory'][0]['quantity'] = float('nan')
    elif change == 'duplicate-offer':
        obs['available_actions']['can_process'] *= 2
    if change is None:
        assert public_process_arguments(obs, 100, 0) == {'station': 0, 'input_slot': 0}
    else:
        with pytest.raises(RuntimeError):
            public_process_arguments(obs, 100, 0)


@pytest.mark.parametrize('change', [None, 'click', 'wrong-owner', 'wrong-tool', 'wrong-station',
                                     'wrong-slot', 'bool-slot', 'wrong-command', 'missing-tick',
                                     'rejected', 'malformed', 'non-object-request'])
def test_process_overlap_binds_actual_ui_receipt_to_public_work(change):
    from tools.viewer.selfplay import check_queued_process
    public = json.loads((Path(__file__).parent / 'fixtures/conflicting-report-process.json').read_text())
    row = copy.deepcopy(public['actual_later_queued_process'])
    body = json.loads(row['content'])
    if change == 'click':
        row['source'] = 'click'
    elif change == 'wrong-owner':
        body['request']['scientist'] = 1
    elif change == 'wrong-tool':
        body['request']['tool'] = 'gather'
    elif change in ('wrong-station', 'wrong-slot', 'bool-slot'):
        row['arguments']['station' if change == 'wrong-station' else 'input_slot'] = False if change == 'bool-slot' else 1
    elif change == 'wrong-command':
        body['command_id'] = '0408'
    elif change == 'missing-tick':
        body.pop('received_tick')
    elif change == 'rejected':
        body['status'] = 'rejected'
    elif change == 'non-object-request':
        body['request'] = ['scientist', 0]
    row['content'] = '{' if change == 'malformed' else json.dumps(body)
    if change in (None, 'click'):
        check_queued_process(row, 0, {'station': 0, 'input_slot': 0})
    else:
        with pytest.raises(RuntimeError, match='Queued Process receipt'):
            check_queued_process(row, 0, {'station': 0, 'input_slot': 0})


@pytest.mark.parametrize('mission', ['conflicting_reports', 'conflicting_reports_null'])
@pytest.mark.parametrize('delivery_tick', [1007, 1500, 'recorded', 'wrong_target', 'extended', 'wrong_body', 'terminal',
                                          'unavailable_move', 'missing_destination', 'inaccessible_destination',
                                          'wrong_move_receipt', 'duplicate_move', 'failed_reconnect',
                                          'wrong_arrival', 'busy_arrival', 'expired_reconnect', 'terminal_receipt',
                                          'return_recorded', 'return_unavailable', 'return_missing',
                                          'return_wrong_receipt', 'return_duplicate', 'return_wrong_arrival',
                                          'return_busy_arrival', 'unfinished_gather', 'process_recorded',
                                          'process_unavailable', 'process_no_slot', 'process_full',
                                          'process_wrong_receipt', 'process_duplicate', 'process_missing_cargo',
                                          'process_busy_completion',
                                          *['process_update_' + case for case in (
                                              'identical', 'owner', 'bool_owner', 'float_owner', 'tool',
                                              'station_bool', 'slot_bool', 'arguments_float', 'command',
                                              'turn_float', 'received_bool', 'error', 'nonobject')],
                                          *['return_update_' + case for case in (
                                              'identical', 'owner', 'bool_owner', 'float_owner', 'tool',
                                              'arguments_float', 'command', 'turn_float', 'received_bool',
                                              'error', 'nonobject')]])
def test_trust_run_inspects_active_confinement_before_supply(tmp_path, monkeypatch, mission, delivery_tick):
    from types import SimpleNamespace
    from tools.viewer import selfplay

    # Actual public clock/cargo milestones from the failed mission. Driver
    # responses are controlled ordering tests, not a rendered success replay.
    public = json.loads((Path(__file__).parent / 'fixtures' / 'conflicting-report-public-clock.json').read_text())
    early = json.loads((Path(__file__).parent / 'fixtures' / 'conflicting-report-early-move.json').read_text())
    recorded = isinstance(delivery_tick, str)
    failure = delivery_tick if recorded and delivery_tick not in ('recorded', 'return_recorded', 'process_recorded',
                                                                              'return_update_identical', 'process_update_identical') else None
    returning = isinstance(delivery_tick, str) and delivery_tick.startswith('return_')
    returned = json.loads((Path(__file__).parent / 'fixtures/conflicting-report-return.json').read_text())
    processing = json.loads((Path(__file__).parent / 'fixtures/conflicting-report-process.json').read_text())
    receipt_tick = 2110 if recorded else delivery_tick
    events = []
    expiry_timeouts = []

    def receipt_update(row, change):
        # Mutate a later body for the same genuine queued command. These
        # controlled updates reproduce the review findings, not live results.
        update = copy.deepcopy(row)
        body = json.loads(update['content'])
        if change in ('owner', 'bool_owner', 'float_owner'):
            body['request']['scientist'] = {'owner': 1, 'bool_owner': False, 'float_owner': 0.0}[change]
        elif change == 'tool':
            body['request']['tool'] = 'gather'
        elif change == 'station_bool':
            body['request']['arguments']['station'] = False
        elif change == 'slot_bool':
            update['arguments']['input_slot'] = False
            body['request']['arguments']['input_slot'] = False
        elif change == 'arguments_float':
            key = 'target_zone' if row['tool'] == 'move_to' else 'input_slot'
            update['arguments'][key] = float(update['arguments'][key])
            body['request']['arguments'][key] = float(body['request']['arguments'][key])
        elif change == 'command':
            body['command_id'] = '0' + body['command_id']
        elif change == 'turn_float':
            update['turn_id'] = float(update['turn_id'])
        elif change == 'received_bool':
            body['received_tick'] = True
        elif change == 'error':
            body['error'] = 'changed result failure'
        update['content'] = '[]' if change == 'nonobject' else json.dumps(body)
        return update

    def observe(row):
        state['tick'] = row['tick']
        state['quarantined_until'] = copy.deepcopy(row['quarantined_until'])
        state['agent']['inventory'] = copy.deepcopy(row['agent']['inventory'] if 'agent' in row else row['inventory'])
        state['scenario_item_progress'] = copy.deepcopy(row['scenario_item_progress'])

    state = {'tick': 2, 'agent': {'id': 0, 'zone': 100, 'inventory': []},
             'world': [*copy.deepcopy(early['before_move']['world']), {'zone_id': 100}],
             'available_actions': {'can_quarantine': {'targets': [0]}, 'can_move': True},
             'station_log': [], 'quarantined_until': [],
             'scenario_item_progress': [{'item': 'FuelRod', 'delivered': 0, 'required': 1}]}

    class Model:
        def __init__(self, path):
            self.rows = []

        def obs(self):
            return state

        def refresh(self):
            return self.rows

        def latest(self, kind):
            if kind == 'hello':
                return {'type': 'hello', 'seat': 0,
                        'episode': {'max_ticks': 2400, 'zones': [
                            {'zone_id': 100, 'name': 'Station Nansen'}]}}
            if kind == 'end':
                assert state['tick'] < 2400
                return {'outcome': 'win'}
            return {'type': 'turn'}

        def wait(self, predicate, label, **kwargs):
            if label == 'arrival in zone 100':
                events.append('home arrival')
                if returning:
                    observe(returned['arrival'])
                state['available_actions']['can_process'] = copy.deepcopy(processing['arrival']['available_actions']['can_process'])
                if failure == 'process_unavailable':
                    state['available_actions']['can_process'] = []
                elif failure == 'process_no_slot':
                    state['available_actions']['can_process'][0]['processable_inventory_slots'] = []
                elif failure == 'process_full':
                    state['available_actions']['can_process'][0]['open_slots'] = 0
                state['agent']['zone'] = 107 if failure == 'return_wrong_arrival' else 100
                state['agent']['location'] = copy.deepcopy(returned['arrival']['agent']['location'])
                if failure == 'return_busy_arrival':
                    state['agent']['last_action_outcome'] = {'result': 'pending'}
            if label in ('processed FuelRod', 'processed Fuel rod'):
                events.append('processing completion')
                if failure != 'process_missing_cargo':
                    state['agent']['inventory'] = copy.deepcopy(processing['complete']['agent']['inventory'])
                    state['agent']['last_action_outcome'] = copy.deepcopy(processing['complete']['agent']['last_action_outcome'])
                    if failure == 'process_busy_completion':
                        state['agent']['last_action_outcome']['result'] = 'pending'
            if label == 'public confinement expiry':
                expiry_timeouts.append(kwargs['timeout'])
                if not recorded:
                    state['tick'] = max(state['tick'], state['quarantined_until'][0]['until_tick'])
                events.append('expiry')
            result = predicate()
            if not result:
                raise RuntimeError(f'Timed out: {label}')
            return result

        def receipt(self, offset, tool):
            if tool in ('move_to', 'process'):
                if tool == 'move_to':
                    events.append(tool)
                return Capture.receipt(self, offset, tool)
            return self.rows[-1]

        def single_receipt(self, offset, tool, *, validate=None):
            return (Capture.single_receipt(self, offset, tool, validate=validate)
                    if tool in ('move_to', 'process') else self.receipt(offset, tool))

    capture = Model(None)

    class Driver:
        def __init__(self, *args):
            self.open = False
            self.confinement = False
            self.destination = ''

        def focus(self): pass
        def displayed(self, *args):
            if len(args) > 1 and args[1] == 100:
                events.append('displayed home')
        def framed(self): pass
        def screenshot(self, path): pass
        def close(self): pass

        def checked_screenshot(self, path, **kwargs):
            events.append(path.name)
            if self.open:
                state['tick'] += 90
            if path.name == 'delivery-evidence-iso.png' and failure == 'terminal_receipt':
                state['tick'] = 2400
                self.open = False

        def set_view(self, ego, *args, **kwargs):
            events.append('ego' if ego else 'iso')
            if recorded and ego and state['scenario_item_progress'][0]['delivered']:
                observe(public[-1])

        def button(self, label):
            return {'label': label}

        def press(self, button): pass

        def key(self, key):
            if key == 'j':
                if state['tick'] >= 2400:
                    return
                self.open = True
                state['tick'] += 30
                events.append('open drawer')
            elif key == 'm':
                self.destination = ''
            elif key.isdigit():
                self.destination += key
            elif key == 'Enter':
                tool = 'move_to' if self.destination else 'start_game'
                if self.destination:
                    target = int(self.destination)
                    state['agent']['zone'] = 100 if failure == 'wrong_arrival' else target
                    if failure == 'busy_arrival':
                        state['agent']['location'] = {'kind': 'on_route'}
                    if returning and target == 100:
                        state['agent']['zone'] = 107
                        state['agent']['location'] = {'kind': 'on_route'}
                    row = copy.deepcopy(returned['actual_later_queued_return'] if returning and target == 100 else early['actual_queued_move'])
                    row['arguments'] = {'target_zone': target}
                    content = json.loads(row['content'])
                    content['request']['arguments'] = row['arguments']
                    if failure == 'wrong_move_receipt' or (target == 100 and failure == 'return_wrong_receipt'):
                        content['request']['scientist'] = 1
                    row['content'] = json.dumps(content)
                    capture.rows.append(row)
                    if target == 100 and str(delivery_tick).startswith('return_update_'):
                        capture.rows.append(receipt_update(row, delivery_tick.removeprefix('return_update_')))
                    if failure == 'duplicate_move' or (target == 100 and failure == 'return_duplicate'):
                        capture.rows.append({**row, 'turn_id': row['turn_id'] + 1})
                else:
                    capture.rows.append({'type': 'result', 'tool': tool})

        def choose(self, label):
            tool = 'quarantine' if isinstance(label, str) else label[0]
            events.append(tool)
            if tool == 'gather':
                if recorded:
                    observe(returned['after_gather'] if returning else public[1])
                    for index, slot in enumerate(state['agent']['inventory']):
                        slot.setdefault('slot', index)
                    if returning:
                        state['world'] = copy.deepcopy(returned['after_gather']['world'])
                        state['available_actions']['can_move'] = returned['after_gather']['available_actions']['can_move']
                        state['agent']['location'] = copy.deepcopy(returned['after_gather']['agent']['location'])
                        state['agent']['zone'] = returned['after_gather']['agent']['zone']
                        if failure == 'return_unavailable':
                            state['available_actions']['can_move'] = False
                        elif failure == 'return_missing':
                            state['world'] = [z for z in state['world'] if z['zone_id'] != 100]
                    if failure == 'unfinished_gather':
                        state['agent']['last_action_outcome'] = {'result': 'pending'}
                    if failure == 'wrong_target':
                        state['quarantined_until'] = [q for q in state['quarantined_until'] if q['agent_id'] != 0]
                    elif failure == 'extended':
                        state['quarantined_until'][0]['until_tick'] = 2000
                    elif failure == 'terminal':
                        # Controlled deadline transition retains gathered cargo.
                        state['tick'] = public[-1]['tick']
                else:
                    state['agent']['inventory'] = [{'slot': 0, 'item': 'CryoCrystal', 'quantity': 3}]
            elif tool == 'process':
                state['agent']['last_action_outcome'] = copy.deepcopy(processing['pending']['agent']['last_action_outcome'])
                row = copy.deepcopy(processing['actual_later_queued_process'])
                content = json.loads(row['content'])
                if failure == 'process_wrong_receipt':
                    content['request']['scientist'] = 1
                row['content'] = json.dumps(content)
                capture.rows.append(row)
                if str(delivery_tick).startswith('process_update_'):
                    capture.rows.append(receipt_update(row, delivery_tick.removeprefix('process_update_')))
                if failure == 'process_duplicate':
                    capture.rows.append({**row, 'turn_id': row['turn_id'] + 1})
                return
            elif tool == 'deposit':
                if recorded:
                    observe(public[3])
                else:
                    state['tick'] = max(state['tick'], delivery_tick)
                state['station_log'] = [{'agent_id': 0, 'item': 'FuelRod', 'quantity': 3,
                                        'tick': receipt_tick, 'buffer_before': 57.5,
                                        'buffer_after': 60.5, 'buffer_max': 100.0}]
                state['scenario_item_progress'][0]['delivered'] = 3
            elif tool == 'quarantine':
                assert label == 'quarantine Fourier'
                if recorded:
                    observe(public[0])
                else:
                    state['tick'] += 130
                    state['quarantined_until'] = [{'agent_id': 0, 'until_tick': state['tick'] + 1200}]
            capture.rows.append({'type': 'result', 'tool': tool,
                                 'arguments': {'target': 0} if tool == 'quarantine' else {}})

        def ui(self):
            evidence = {'body': None, 'buttons': []}
            if self.open:
                until = next((q['until_tick'] or 0 for q in state['quarantined_until'] if q['agent_id'] == 0), 0)
                text = ('Fourier: not confined' if state['tick'] >= until else
                        f'Fourier: confined until tick {until}') if self.confinement else (
                        f'Receipt t{receipt_tick}: Fourier delivered 3 fuel rod\n57.5 to 60.5 of 100.0')
                if failure == 'wrong_body' and state['tick'] >= public[1]['tick'] and self.confinement:
                    text = 'Kepler: not confined'
                labels = ['Close evidence', 'Receipts'] if self.confinement else [
                    'Close evidence', 'Older', 'Newer', 'Confinement']
                evidence = {'bounds': [100, 100, 500, 300],
                            'body': {'bounds': [110, 110, 450, 100], 'text': text},
                            'buttons': [{'label': label, 'bounds': [110 + i * 100, 250, 90, 30]}
                                        for i, label in enumerate(labels)]}
            return {'viewport': [900, 507], 'evidence': evidence, 'debrief_settled': True}

        def click(self, x, y):
            label = next(b['label'] for b in self.ui()['evidence']['buttons']
                         if b['bounds'][0] <= x <= b['bounds'][0] + b['bounds'][2])
            events.append(label)
            state['tick'] += 30
            if label == 'Close evidence':
                self.open = False
                if 'reconnect' not in events:
                    if failure == 'unavailable_move':
                        state['available_actions']['can_move'] = False
                    elif failure == 'missing_destination':
                        state['world'] = []
                    elif failure == 'inaccessible_destination':
                        state['world'][0]['resources'][0]['accessible'] = False
            elif label in ('Receipts', 'Confinement'):
                self.confinement = label == 'Confinement'

        def reconnect(self):
            events.append('reconnect')
            if failure == 'failed_reconnect':
                raise RuntimeError('Reconnect did not establish the selected public seat')
            capture.rows.append(capture.latest('hello'))
            state['tick'] += 30
            if failure == 'expired_reconnect':
                state['tick'] = state['quarantined_until'][0]['until_tick'] + 1

    def start(args, **kwargs):
        kwargs['stdout'].write('Local player route: ws://fixture/\n')
        kwargs['stdout'].flush()
        return SimpleNamespace(poll=lambda: None)

    monkeypatch.setattr(selfplay, 'Native', Driver)
    monkeypatch.setattr(selfplay, 'Capture', lambda path: capture)
    monkeypatch.setattr(selfplay.subprocess, 'Popen', start)
    monkeypatch.setattr(selfplay.time, 'sleep', lambda seconds: None)
    monkeypatch.setattr(selfplay, 'stop', lambda host: None)
    args = SimpleNamespace(out=tmp_path, renderer='native', mission=mission, pace=30,
                           bridge_binary=tmp_path / 'bridge', verification=tmp_path / 'admissions',
                           seat=None, scripted_crew=False, enable_sound=False,
                           start_click=False, test_pings=False)
    if failure:
        expected = {'wrong_target': 'public confinement expiry', 'extended': 'public confinement expiry',
                    'wrong_body': 'Expected public evidence is not displayed', 'terminal': 'opened rendered evidence',
                    'unavailable_move': 'not currently available', 'missing_destination': 'No observed crystal',
                    'inaccessible_destination': 'not currently available',
                    'wrong_move_receipt': 'Queued Move receipt', 'duplicate_move': 'also submitted commands',
                    'failed_reconnect': 'Reconnect did not establish', 'wrong_arrival': 'arrival in zone 107',
                    'busy_arrival': 'arrival in zone 107', 'expired_reconnect': 'Expected public evidence',
                    'terminal_receipt': 'Expected public evidence',
                    'return_unavailable': 'Public return Move', 'return_missing': 'Public return Move',
                    'return_wrong_receipt': 'Queued Move receipt', 'return_duplicate': 'also submitted commands',
                    'return_wrong_arrival': 'arrival in zone 100', 'return_busy_arrival': 'arrival in zone 100',
                    'unfinished_gather': 'completed action',
                    'process_unavailable': 'No unique offered CryoCrystal Process',
                    'process_no_slot': 'No unique offered CryoCrystal Process',
                    'process_full': 'No unique offered CryoCrystal Process',
                    'process_wrong_receipt': 'Queued Process receipt',
                    'process_duplicate': 'also submitted commands',
                    'process_missing_cargo': 'processed FuelRod',
                    'process_busy_completion': 'completed action'}.get(failure)
        if failure.startswith('process_update_'):
            expected = 'Queued Process receipt'
        elif failure.startswith('return_update_'):
            expected = 'Queued Move receipt'
        assert expected is not None
        with pytest.raises(RuntimeError, match=expected):
            selfplay.run(args)
        if failure == 'terminal_receipt':
            assert 'process' in events and 'deposit' in events
            assert 'Older' not in events and 'Newer' not in events
            assert 'delivery-evidence-iso.png' in events
            return
        assert 'deposit' not in events
        if failure in ('wrong_target', 'extended', 'wrong_body', 'terminal',
                       'process_wrong_receipt', 'process_duplicate', 'process_missing_cargo', 'process_busy_completion') or failure.startswith('process_update_'):
            assert 'process' in events
        else:
            assert 'process' not in events
        expected_moves = 0 if failure in ('unavailable_move', 'missing_destination', 'inaccessible_destination') else 1
        if failure in ('wrong_target', 'extended', 'wrong_body', 'terminal',
                       'return_wrong_receipt', 'return_duplicate', 'return_wrong_arrival', 'return_busy_arrival') or failure.startswith(('process_', 'return_update_')):
            expected_moves = 2
        assert events.count('move_to') == expected_moves
        assert 'delivery-evidence-iso.png' not in events
        assert expiry_timeouts == ([15] if failure in ('wrong_target', 'extended', 'wrong_body', 'terminal',
                                                      'process_missing_cargo', 'process_busy_completion') else [])
        if failure in ('wrong_move_receipt', 'duplicate_move'):
            assert 'reconnect' not in events
        if failure in ('failed_reconnect', 'wrong_arrival', 'busy_arrival', 'expired_reconnect'):
            assert 'gather' not in events
        return
    selfplay.run(args)
    assert [event for event in events if event in ('move_to', 'gather', 'process', 'deposit', 'quarantine')] == [
        'quarantine', 'move_to', 'gather', 'move_to', 'process', 'deposit']
    assert events.index('quarantine') < events.index('open drawer')
    assert 'Older' in events and 'Newer' in events
    assert events.index('confinement-start-iso.png') < events.index('reconnect')
    assert events.index('confinement-start-iso.png') < events.index('move_to') < events.index('reconnect')
    assert events.index('confinement-reconnected-ego.png') < events.index('gather')
    assert events.index('gather') < [i for i, event in enumerate(events) if event == 'move_to'][1] < events.index('expiry')
    assert events.index('expiry') < events.index('confinement-expired-ego.png')
    assert events.index('home arrival') < events.index('displayed home') < events.index('process')
    assert events.index('process') < events.index('expiry') < events.index('confinement-expired-ego.png')
    assert events.index('confinement-expired-ego.png') < events.index('processing completion') < events.index('deposit')
    assert events.index('process') < events.index('delivery-evidence-iso.png')
    assert events.count('ego') == 1
    assert expiry_timeouts == ([15] if recorded else [38])
    assert 'confinement-expired-ego.png' in events
    assert state['quarantined_until'][0]['until_tick'] == (None if recorded else 1332)


def test_engine_errors_cannot_pass_as_playable_ui(tmp_path):
    text = '\x1b[31m2026-10-05T17:00:00Z ERROR\x1b[0m bevy_render: Use-after-free'
    assert viewer_error(text) is not None
    assert viewer_error('%cERROR%c slab_allocator.rs:975%c Use-after-free color: red') is not None
    assert viewer_error('thread main panicked at allocator.rs:1') is not None
    assert viewer_error('GPU validation failed', console_error=True) is not None
    assert viewer_error('INFO bevy_render: created buffers') is None
    assert viewer_error('THAW_UI {"buttons": [], "radio": "ERROR"}') is None
    evidence = 'THAW_EVIDENCE {"buttons": [], "body": {"text": "ERROR panicked at delivery"}}'
    assert viewer_error(evidence) is None
    driver = object.__new__(Native)
    driver.viewer_path = tmp_path / 'viewer.log'
    driver.probe_offset = 0
    driver.viewer_path.write_text('THAW_UI {"buttons": []}\n' + text + '\n')
    with pytest.raises(RuntimeError, match='Viewer rendering error'):
        driver.ui()
    driver.viewer_path.write_text(evidence + '\n')
    assert driver.ui()['evidence']['body']['text'] == 'ERROR panicked at delivery'
    with driver.viewer_path.open('a') as stream:
        stream.write(text + '\n')
    with pytest.raises(RuntimeError, match='Viewer rendering error'):
        driver.ui()


def test_browser_retains_non_ui_console_errors_and_rejects_them():
    from io import StringIO
    import threading
    from tools.viewer.cdp import PublicLogs
    driver = object.__new__(Browser)
    driver.ui_state, driver.render_errors, driver.evidence_state = {'buttons': []}, [], None
    driver.state_lock = threading.Lock()
    driver.console_log, driver.ui_log = StringIO(), StringIO()
    driver.public_logs = PublicLogs({'ui': driver.ui_log, 'console': driver.console_log})
    driver.call = lambda *args, **kwargs: None
    try:
        driver.event({'method': 'Runtime.consoleAPICalled', 'params': {'type': 'log', 'args': [
            {'value': 'ERROR bevy_render: unallocated key ws://localhost/?token=secret'}]}})
        driver.event({'method': 'Runtime.consoleAPICalled', 'params': {'type': 'log', 'args': [
            {'value': 'THAW_UI {"buttons": []}'}]}})
        with pytest.raises(RuntimeError, match='Viewer rendering error'):
            driver.ui()
    finally:
        driver.public_logs.close()
    assert 'unallocated key' in driver.console_log.getvalue()
    assert 'secret' not in driver.console_log.getvalue()
    assert '[redacted]' in driver.console_log.getvalue()
    assert 'THAW_UI' not in driver.console_log.getvalue()
    assert json.loads(driver.ui_log.getvalue()) == {'buttons': []}
    assert public_console_text('url?token=secret&renderer=webgpu') == 'url?token=[redacted]&renderer=webgpu'


def test_capture_waits_for_complete_appended_lines(tmp_path):
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    assert capture.latest('view') is None
    row = json.dumps({'type': 'view', 'tick': 7, 'obs': {'tick': 7}})
    path.write_text(row[:10])
    assert capture.refresh() == []
    with path.open('a') as stream:
        stream.write(row[10:] + '\n')
    assert capture.obs()['tick'] == 7
    assert len(capture.refresh()) == 1


@pytest.mark.parametrize('renderer', ['native', 'webgpu'])
def test_initial_turn_wait_reports_actual_driver_error_before_timeout(tmp_path, renderer):
    from types import SimpleNamespace
    import threading
    from tools.viewer import selfplay
    error = 'ERROR src/asset_source.rs: cannot fetch assets/terrain/rime_field_v1_f32.bin'
    if renderer == 'native':
        driver = object.__new__(selfplay.Native)
        driver.viewer_path = tmp_path / 'viewer.log'
        driver.viewer_path.write_text(error + '\n')
        driver.probe_offset = 0
    else:
        driver = object.__new__(selfplay.Browser)
        driver.call = lambda *args, **kwargs: {}
        driver.public_logs = SimpleNamespace(check=lambda: None)
        driver.state_lock = threading.Lock()
        driver.render_errors = [error]
    with pytest.raises(RuntimeError, match='Viewer rendering error') as caught:
        selfplay.wait_for_connected_turn(Capture(tmp_path / 'no-turn.jsonl'), driver)
    assert 'No connected UI turn' not in str(caught.value)


def test_initial_turn_wait_checks_loading_until_the_actual_turn_arrives(tmp_path):
    from tools.viewer import selfplay
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    class Driver:
        checks = 0
        def ui(self):
            self.checks += 1
            if self.checks == 2:
                path.write_text(json.dumps({'type': 'turn', 'turn_id': 17, 'tick': 1}) + '\n')
            return {'buttons': []}
    driver = Driver()
    assert selfplay.wait_for_connected_turn(capture, driver)['turn_id'] == 17
    assert driver.checks >= 2


def test_receipt_refusal_cannot_count_as_ui_success(tmp_path):
    path = tmp_path / 'seat.jsonl'
    path.write_text(json.dumps({'type': 'result', 'tool': 'gather',
                               'content': json.dumps({'status': 'rejected', 'error': 'stale offer'})}) + '\n')
    capture = Capture(path)
    with pytest.raises(RuntimeError, match='rejected'):
        capture.receipt(0, 'gather')


def test_receipt_requires_the_new_command_and_its_tool(tmp_path):
    path = tmp_path / 'seat.jsonl'
    def row(tool):
        return json.dumps({'type': 'result', 'tool': tool,
                           'content': json.dumps({'status': 'queued'})}) + '\n'
    path.write_text(row('gather') + row('move_to') + row('gather'))
    capture = Capture(path)
    capture.refresh()
    assert capture.receipt(1, 'gather') is capture.rows[2]
    with pytest.raises(RuntimeError, match='No missing'):
        capture.wait(lambda: None, 'missing result', timeout=.01)


def test_menu_gesture_cannot_pass_with_an_extra_world_command(tmp_path, monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    path = tmp_path / 'seat.jsonl'
    def row(tool):
        return json.dumps({'type': 'result', 'tool': tool,
                           'content': json.dumps({'status': 'queued'})}) + '\n'
    path.write_text(row('standing_order'))
    capture = Capture(path)
    capture.single_receipt(0, 'standing_order')
    with path.open('a') as stream:
        stream.write(row('move_to'))
    with pytest.raises(RuntimeError, match='also submitted commands'):
        capture.single_receipt(0, 'standing_order')


def test_receipt_reports_command_errors_without_waiting(tmp_path):
    path = tmp_path / 'seat.jsonl'
    path.write_text(json.dumps({'type': 'error', 'message_type': 'command',
                               'turn_id': 4, 'text': 'Command slot expired.'}) + '\n')
    with pytest.raises(RuntimeError, match='Command slot expired'):
        Capture(path).receipt(0, 'send_message')


def test_one_ack_cannot_hide_a_second_command_error(tmp_path, monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    path = tmp_path / 'seat.jsonl'
    rows = [{'type': 'result', 'turn_id': 7, 'tool': 'send_message',
             'content': json.dumps({'status': 'queued'})},
            {'type': 'error', 'message_type': 'command', 'turn_id': 7, 'text': 'Command slot expired.'}]
    path.write_text('\n'.join(map(json.dumps, rows)) + '\n')
    with pytest.raises(RuntimeError, match='command error'):
        Capture(path).single_receipt(0, 'send_message')


def test_one_command_can_have_delivery_updates_but_not_a_second_send(tmp_path, monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    path = tmp_path / 'seat.jsonl'
    command = {'type': 'result', 'turn_id': 7, 'tool': 'send_message',
               'arguments': {'kind': 'ping', 'ping': 'look'},
               'content': json.dumps({'status': 'queued'})}
    delivered = dict(command, content=json.dumps({'sent': [{'kind': 'ping', 'tick': 11,
                       'status': 'delivered', 'delivered_to': [1]}]}))
    path.write_text('\n'.join(map(json.dumps, [command, delivered])) + '\n')
    capture = Capture(path)
    assert capture.single_receipt(0, 'send_message')['turn_id'] == 7
    assert capture.ping_delivery(0, command, 10)['delivered_to'] == [1]
    with path.open('a') as stream:
        stream.write(json.dumps(dict(command, turn_id=8)) + '\n')
    with pytest.raises(RuntimeError, match='also submitted commands'):
        capture.single_receipt(0, 'send_message')


@pytest.mark.parametrize('change', [{'turn_id': 8}, {'arguments': {'ping': 'danger'}},
                                  {'sent_status': 'queued'}, {'sent_tick': 10}])
def test_ping_delivery_cannot_use_another_command_or_queue_ack(tmp_path, monkeypatch, change):
    path = tmp_path / 'seat.jsonl'
    command = {'type': 'result', 'turn_id': 7, 'tool': 'send_message',
               'arguments': {'kind': 'ping', 'ping': 'look'}}
    receipt = {'kind': 'ping', 'tick': change.get('sent_tick', 11),
               'status': change.get('sent_status', 'delivered'), 'delivered_to': [1]}
    result = dict(command, content=json.dumps({'sent': [receipt]}))
    result.update({key: value for key, value in change.items() if key in ('turn_id', 'arguments')})
    path.write_text(json.dumps(result) + '\n')
    capture = Capture(path)
    def once(predicate, label):
        capture.refresh()
        assert predicate() is None
        raise RuntimeError('no matching delivery')
    monkeypatch.setattr(capture, 'wait', once)
    with pytest.raises(RuntimeError, match='no matching delivery'):
        capture.ping_delivery(0, command, 10)


class FakeUI(UIInput):
    def __init__(self, pages):
        self.pages = pages
        self.page = 0
        self.clicks = []

    def ui(self):
        return {'buttons': self.pages[self.page]}

    def click(self, x, y):
        self.clicks.append((x, y))
        self.page = min(self.page + 1, len(self.pages) - 1)


def test_crew_selection_scrolls_clipped_card_before_click(monkeypatch):
    # These are the actual failed narrow-browser bounds: Margulis lies
    # inside the window but below the 90-pixel scroll parent's bottom.
    hidden = {'key': 'crew:2', 'label': 'MARGULIS', 'enabled': True,
              'bounds': [26, 247, 201, 43]}
    visible = dict(hidden, bounds=[26, 205, 201, 43])
    driver = FakeUI([[hidden], [visible]])
    scrolls = []

    def state():
        return {'buttons': driver.pages[driver.page],
                'team_channel_bounds': [10, 148, 232, 90]}

    def scroll(x, y, delta):
        scrolls.append((x, y, delta))
        driver.page = 1

    now = [0.]
    monkeypatch.setattr(driver, 'ui', state)
    monkeypatch.setattr(driver, 'scroll', scroll, raising=False)
    monkeypatch.setattr('tools.viewer.selfplay.time.monotonic', lambda: now[0])
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda seconds: now.__setitem__(0, now[0] + seconds))
    driver.press(driver.crew_button(2, 'Margulis'))
    assert scrolls == [(126, 193, 60)]
    assert driver.clicks == [(126.5, 221.5)]


def test_crew_selection_scrolls_up_and_rejects_disabled_card(monkeypatch):
    card = {'key': 'crew:0', 'label': 'FOURIER', 'enabled': False,
            'bounds': [26, 60, 201, 43]}
    driver = FakeUI([[card], [dict(card, bounds=[26, 170, 201, 43])]])
    scrolls = []

    def scroll(x, y, delta):
        scrolls.append((x, y, delta))
        driver.page = 1

    monkeypatch.setattr(driver, 'ui', lambda: {'buttons': driver.pages[driver.page],
                                             'team_channel_bounds': [10, 148, 232, 90]})
    monkeypatch.setattr(driver, 'scroll', scroll, raising=False)
    now = [0.]
    monkeypatch.setattr('tools.viewer.selfplay.time.monotonic', lambda: now[0])
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda seconds: now.__setitem__(0, now[0] + seconds))
    with pytest.raises(RuntimeError, match='disabled'):
        driver.crew_button(0, 'Fourier')
    assert scrolls == [(126, 193, -60)]
    assert driver.clicks == []


def test_crew_selection_does_not_substitute_a_name_match_for_identity():
    driver = FakeUI([[{'key': 'crew:3', 'label': 'MARGULIS', 'enabled': True,
                       'bounds': [26, 170, 201, 43]}]])
    with pytest.raises(RuntimeError, match='No displayed crew card'):
        driver.crew_button(2, 'Margulis')
    assert driver.clicks == []


def test_browser_cannot_claim_requested_viewport_from_outer_window_size():
    driver = Browser.__new__(Browser)
    driver.viewport = [900, 507]
    # Actual failures with different Chrome decoration heights. A ready
    # scene and successful connection do not make these the requested size.
    for actual in ([900, 364], [900, 451], None):
        driver.ui = lambda: {'viewport': actual}
        with pytest.raises(RuntimeError, match='expected'):
            driver.assert_viewport()
    driver.ui = lambda: {'viewport': [900, 507]}
    driver.assert_viewport()


def test_ping_point_click_avoids_the_narrow_composer_covering_the_scientist(monkeypatch):
    driver = FakeUI([[]])
    state = {'focused_actor': [373, 319], 'viewport': [900, 507],
             'composer': {'bounds': [252, 155, 249, 226]},
             'team_channel_bounds': [10, 178, 232, 239], 'buttons': []}
    monkeypatch.setattr(driver, 'ui', lambda: state)
    driver.place_ping_point()
    assert driver.clicks == [(513, 319)]
    state['composer']['bounds'] = [0, 0, 900, 507]
    with pytest.raises(RuntimeError, match='No exposed map point'):
        driver.place_ping_point()
    assert driver.clicks == [(513, 319)]


def test_action_menu_cannot_hide_scientist_status(monkeypatch):
    driver = FakeUI([[]])
    state = {'buttons': [], 'scientist_card_bounds': [10, 10, 199, 128],
             'menu_bounds': [10, 60, 232, 108]}
    monkeypatch.setattr(driver, 'ui', lambda: state)
    with pytest.raises(RuntimeError, match='covers the scientist'):
        driver.check_field_panels()
    state['menu_bounds'] = [252, 350, 232, 108]
    driver.check_field_panels()


def test_ui_inspection_uses_visible_labels_and_click_bounds(monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    driver = FakeUI([
        [{'key': '9', 'label': '9. more actions', 'enabled': True, 'bounds': [10, 20, 100, 30]}],
        [{'key': '2', 'label': '2. repair CommRelay', 'enabled': True, 'bounds': [10, 50, 100, 30]}],
    ])
    driver.choose('repair CommRelay')
    assert driver.clicks == [(60, 35), (60, 65)]


def test_ui_inspection_rejects_missing_disabled_and_ambiguous_actions():
    row = {'key': '1', 'label': 'repair relay', 'enabled': False, 'bounds': [10, 20, 100, 30]}
    driver = FakeUI([[row]])
    with pytest.raises(RuntimeError, match='disabled'):
        driver.choose('repair')
    with pytest.raises(RuntimeError, match='No displayed action'):
        driver.choose('build')
    assert driver.clicks == []
    driver = FakeUI([[dict(row, enabled=True), dict(row, key='2', enabled=True)]])
    with pytest.raises(RuntimeError, match='Ambiguous'):
        driver.choose('repair')
    assert driver.clicks == []


def test_ui_log_parser_ignores_unrelated_logs_and_accepts_trailing_ansi():
    assert parse_ui_line('Connecting to viewer') is None
    assert parse_ui_line('INFO THAW_UI {"buttons": []}\x1b[0m') == {'buttons': []}
    with pytest.raises(RuntimeError, match='Invalid viewer UI probe'):
        parse_ui_line('THAW_UI {"buttons": 7}')


def test_capture_rejects_black_and_sky_only_field_even_with_visible_hud(tmp_path):
    from PIL import Image, ImageDraw
    path = tmp_path / 'frame.png'
    image = Image.new('RGB', (900, 540))
    image.save(path)
    with pytest.raises(RuntimeError, match='Blank displayed'):
        check_image(path)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 200, 100), fill='white')
    image.save(path)
    with pytest.raises(RuntimeError, match='Blank displayed'):
        check_image(path)
    image = Image.new('RGB', image.size, '#84a1b7')
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 200, 100), fill='#0a121c')
    draw.text((10, 10), 'Mission goals', fill='white')
    image.save(path)
    with pytest.raises(RuntimeError, match='no visible scene detail'):
        check_image(path, field=True)
    draw.rectangle((350, 220, 500, 340), fill='#c4a55d')
    image.save(path)
    check_image(path, field=True)


def test_capture_waits_for_displayed_arrival_not_only_host_arrival(monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    class Delayed(UIInput):
        def __init__(self):
            self.frames = iter([
                {'displayed_tick': 6, 'displayed_zone': 100},
                {'displayed_tick': 10, 'displayed_zone': 100},
                {'displayed_tick': 11, 'displayed_zone': 107},
            ])
        def ui(self):
            return next(self.frames)
    assert Delayed().displayed(10, 107)['displayed_zone'] == 107


def test_camera_waits_for_visible_scientist_and_rejects_offscreen_view(monkeypatch):
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    class Framing(UIInput):
        def __init__(self, points):
            self.points = iter(points)
        def ui(self):
            return {'camera': 'scene', 'viewport': [900, 507],
                    'focused_actor': next(self.points), 'focused_model_ready': True}
    Framing([None, [1200, 200], [400, 300]]).framed()
    class Offscreen(UIInput):
        def ui(self):
            return {'camera': 'scene', 'viewport': [900, 507], 'focused_actor': [-10, 200]}
    with pytest.raises(RuntimeError, match='never framed'):
        Offscreen().framed(timeout=.001)


def test_running_audio_context_cannot_pass_without_a_real_output_signal():
    stats = {'running': 1, 'taps': 1, 'windows': 10, 'peak': .1, 'rms': .02,
             'max_peak': .4, 'max_rms': .1, 'invalid': False}
    assert audible_output(stats)
    assert not audible_output(dict(stats, max_rms=0, peak=0, rms=0, max_peak=0))
    assert not audible_output(dict(stats, taps=0))
    assert not audible_output(dict(stats, running=0))
    assert not audible_output(None)
    for bad in [dict(stats, invalid=True), dict(stats, max_peak=1.1), dict(stats, rms=float('nan'))]:
        with pytest.raises(RuntimeError, match='audio output'):
            audible_output(bad)


def test_follow_framing_waits_for_scientist_mesh_not_just_ring(monkeypatch):
    driver = FakeUI([[]])
    state = {'camera': 'follow', 'focused_actor': [100, 100],
             'viewport': [900, 507], 'focused_model_ready': False}
    monkeypatch.setattr(driver, 'ui', lambda: state)
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    with pytest.raises(RuntimeError, match='never framed'):
        driver.framed(timeout=.001)
    state['focused_model_ready'] = True
    driver.framed(timeout=.001)


def test_audio_probe_ignores_roundoff_but_detects_real_scheduling_faults():
    import shutil
    import subprocess
    from tools.viewer.selfplay import AUDIO_OUTPUT_PROBE
    node = shutil.which('node')
    if not node:
        pytest.skip('Node is needed to evaluate the actual browser observer')
    setup = """
    global.window = global;
    global.setInterval = () => {};
    global.AudioContext = class {};
    global.AudioNode = class { connect() {} disconnect() {} };
    global.AudioBufferSourceNode = class {
        constructor(context, duration) { this.context = context; this.buffer = {duration}; }
        start() {}
    };
    """
    schedule = """
    const context = {currentTime: 1};
    new AudioBufferSourceNode(context, .1).start(2);
    new AudioBufferSourceNode(context, .1).start(2.1 - Number.EPSILON);
    const adjacent = thawTestAudioMaxOverlap;
    context.currentTime = 2.3;
    new AudioBufferSourceNode(context, .1).start(2.3 - Number.EPSILON);
    const roundedLate = thawTestAudioLateBuffers;
    new AudioBufferSourceNode(context, .1).start(2.35);
    new AudioBufferSourceNode(context, .1).start(2.299);
    process.stdout.write(JSON.stringify({adjacent, roundedLate,
        overlap: thawTestAudioMaxOverlap, late: thawTestAudioLateBuffers}));
    """
    result = subprocess.run([node, '-e', setup + AUDIO_OUTPUT_PROBE + schedule],
                            text=True, capture_output=True, check=True, timeout=10)
    assert json.loads(result.stdout) == {'adjacent': 1, 'roundedLate': 0, 'overlap': 3, 'late': 1}


def test_audio_probe_observes_expired_buffer_horizon_without_claiming_continuity():
    import shutil
    import subprocess
    from tools.viewer.selfplay import AUDIO_OUTPUT_PROBE
    node = shutil.which('node')
    if not node:
        pytest.skip('Node is needed to evaluate the actual browser observer')
    setup = r"""
    const assert = require('assert');
    global.window = global;
    global.setInterval = () => {};
    global.AudioNode = class { connect() {} disconnect() {} };
    global.AudioContext = class {
        constructor() { this.currentTime = 0; this.state = 'running'; }
        addEventListener(name, callback) { this.stateChanged = callback; }
    };
    global.AudioBufferSourceNode = class extends AudioNode {
        constructor(context, duration = .1) {
            super(); this.context = context; this.buffer = {duration};
            this.playbackRate = {value: 1}; this.detune = {value: 0}; this.loop = false;
        }
        start() { if (this.reject) throw new Error('start rejected'); return 'started'; }
        stop() { if (this.reject) throw new Error('stop rejected'); }
    };
    """
    exercise = r"""
    const context = new AudioContext();
    const destination = {};
    function source(c = context, duration = .1) {
        const s = new AudioBufferSourceNode(c, duration);
        // The existing output observer tracks direct destination connections.
        c.destination = destination;
        c.createGain = () => ({channelCount: 0, channelCountMode: ''});
        c.createChannelSplitter = () => ({});
        c.destination.channelCount = 0;
        s.connect(c.destination);
        return s;
    }
    const stats = () => thawTestAudioSample().buffer_coverage;
    assert.equal(source().start(1), 'started'); // Initial startup is not a gap.
    source().start(1.1 - Number.EPSILON);
    context.currentTime = 1.15;
    source().start(1.2);
    assert.equal(stats().expirations, 0);
    // Recovery chooses a future cursor, so no buffer starts late. The old
    // horizon nevertheless expired for .2 seconds before the new start.
    context.currentTime = 1.5;
    source().start(1.6);
    assert.equal(thawTestAudioLateBuffers, 0);
    assert.equal(stats().expirations, 1);
    assert(Math.abs(stats().expired_seconds - .2) < 1e-12);
    assert.equal(stats().events[0].context, 0);
    assert.equal(stats().events[0].next_start, 1.6);
    // Out-of-order future starts and floating-point adjacency do not invent
    // expired time. Only the maximum scheduled end is observed.
    source().start(1.55);
    context.currentTime = 1.7 + Number.EPSILON;
    source().start(1.7);
    assert.equal(stats().expirations, 1);
    context.state = 'suspended'; context.stateChanged();
    context.currentTime = 20; context.state = 'running'; context.stateChanged();
    source().start(20.1);
    assert.equal(stats().expirations, 1);
    const other = new AudioContext(); other.currentTime = 100;
    source(other).start(100.5);
    assert.equal(stats().expirations, 1); // New contexts have independent horizons.
    const cancelled = source(); cancelled.start(20.2); cancelled.stop();
    context.currentTime = 30; source().start(30.1);
    assert.equal(stats().expirations, 1); // Explicit stop marks an unknown boundary.
    const removed = source(); removed.disconnect(destination);
    context.currentTime = 40; source().start(40.1);
    assert.equal(stats().expirations, 1);
    const unsupported = source(); unsupported.loop = true; unsupported.start();
    assert.equal(stats().unsupported_starts, 1);
    context.currentTime = 50; source().start(50.1);
    assert.equal(stats().expirations, 1);
    const rejected = source(); rejected.reject = true;
    const starts = stats().starts;
    assert.throws(() => rejected.start());
    assert.equal(stats().starts, starts);
    // Event retention is bounded without discarding aggregate counts.
    for (let i = 0; i < 70; i++) {
        context.currentTime = 60 + i; source().start();
    }
    assert.equal(stats().events.length, 64);
    assert(stats().dropped_events > 0);
    assert.equal(stats().expirations, 71);
    process.stdout.write(JSON.stringify(stats()));
    """
    result = subprocess.run([node, '-e', setup + AUDIO_OUTPUT_PROBE + exercise],
                            text=True, capture_output=True, check=True, timeout=10)
    assert json.loads(result.stdout)['expirations'] == 71


@pytest.mark.parametrize('mode', ['normal', 'inactive', 'closed', 'pagehide',
                                  'recorder_error', 'stop_error', 'clock_error', 'start_error',
                                  'error_then_stop_error', 'pending_then_stop_error', 'two_recorder_errors'])
def test_browser_audio_recording_clock_lifecycle(mode):
    import shutil
    import subprocess
    from tools.viewer.session_video import AUDIO_RECORDING
    node = shutil.which('node')
    if not node:
        pytest.skip('Node is needed to exercise the browser recording lifecycle')
    setup = r"""
    const assert = require('assert');
    global.window = global;
    global.crypto = require('crypto');
    class Events {
        constructor() { this.listeners = new Map(); }
        addEventListener(name, fn, options) {
            const rows = this.listeners.get(name) || [];
            rows.push({fn, once: options?.once}); this.listeners.set(name, rows);
        }
        removeEventListener(name, fn) {
            this.listeners.set(name, (this.listeners.get(name) || []).filter(row => row.fn !== fn));
        }
        fire(name, event = {}) {
            for (const row of [...(this.listeners.get(name) || [])]) {
                if (row.once) this.removeEventListener(name, row.fn);
                row.fn(event);
            }
        }
    }
    const page = new Events();
    window.addEventListener = page.addEventListener.bind(page);
    let delivered = 0;
    window.thawSessionAudio = payload => {
        assert.equal(JSON.parse(payload).start, 123456); delivered++;
    };
    Date.now = () => 123456000;
    global.AudioNode = class {
        constructor(context) { this.context = context; this.edges = []; this.stops = 0; }
        connect(target, ...args) { this.edges.push({target, args}); return target; }
        disconnect(target) { this.edges = target ? this.edges.filter(e => e.target !== target) : []; }
        start() {}
        stop() { this.stops++; if (MODE === 'clock_error') throw new Error('clock failed'); }
    };
    const context = new Events(); context.state = 'running';
    context.destination = new AudioNode(context);
    context.createMediaStreamDestination = () => {
        context.tap = new AudioNode(context); context.tap.stream = {}; return context.tap;
    };
    context.createConstantSource = () => {
        context.clock = new AudioNode(context); context.clock.offset = {value: 1}; return context.clock;
    };
    global.MediaRecorder = class extends Events {
        constructor() { super(); this.state = 'inactive'; this.stops = 0; }
        start(timeslice) {
            assert.equal(timeslice, 500);
            if (MODE === 'start_error') throw new Error('start failed');
            this.state = 'recording';
        }
        stop() {
            this.stops++;
            if (['stop_error', 'error_then_stop_error', 'pending_then_stop_error'].includes(MODE)) throw new Error('stop failed');
            this.state = 'inactive';
            queueMicrotask(() => {
                this.ondataavailable({data: {size: 1, arrayBuffer: async () => new Uint8Array([9]).buffer}});
                this.fire('stop');
            });
        }
    };
    """
    exercise = r"""
    (async () => {
        const source = new AudioNode(context);
        if (MODE === 'start_error') {
            assert.throws(() => source.connect(context.destination), /start failed/);
            assert.equal(context.clock.stops, 1); assert.equal(context.clock.edges.length, 0);
            return;
        }
        source.connect(context.destination, 0);
        assert.equal(source.edges.length, 2);
        assert.equal(context.clock.offset.value, 0);
        assert.equal(context.clock.edges.length, 1);
        assert.equal(context.clock.edges[0].target, context.tap);
        source.disconnect(context.destination);
        assert.equal(source.edges.length, 0);
        assert.equal(context.clock.edges.length, 1);
        const recorder = thawSessionRecorders[0];
        if (MODE === 'pending_then_stop_error') recorder.ondataavailable({data: {
            size: 1, arrayBuffer: () => new Promise(resolve => setTimeout(() => resolve(new Uint8Array([9]).buffer), 20))}});
        if (MODE === 'inactive') recorder.state = 'inactive';
        if (['recorder_error', 'error_then_stop_error', 'two_recorder_errors'].includes(MODE)) recorder.fire('error', {error: new Error('recorder failed')});
        if (MODE === 'two_recorder_errors') recorder.fire('error', {error: new Error('later recorder failed')});
        if (MODE === 'closed') { context.state = 'closed'; context.fire('statechange'); }
        if (MODE === 'pagehide') page.fire('pagehide');
        let error;
        try { await Promise.all([thawSessionStopAudio(), thawSessionStopAudio()]); }
        catch (failed) { error = failed.message; }
        const expected = {recorder_error: 'recorder failed', stop_error: 'stop failed', clock_error: 'clock failed', error_then_stop_error: 'recorder failed', pending_then_stop_error: 'stop failed', two_recorder_errors: 'recorder failed'};
        assert.equal(error, expected[MODE]);
        assert.equal(context.clock.stops, 1); assert.equal(context.clock.edges.length, 0);
        assert.equal(context.listeners.get('statechange').length, 0);
        assert.equal(recorder.stops, MODE === 'inactive' ? 0 : 1);
        assert.equal(delivered, ['inactive', 'stop_error', 'error_then_stop_error'].includes(MODE) ? 0 : 1);
        let repeated;
        try { await thawSessionStopAudio(); } catch (failed) { repeated = failed.message; }
        assert.equal(repeated, expected[MODE]);
        assert.equal(context.clock.stops, 1);
    })().catch(error => { console.error(error); process.exitCode = 1; });
    """
    result = subprocess.run([node, '-e', f'const MODE = {json.dumps(mode)};\n' + setup + AUDIO_RECORDING + exercise],
                            text=True, capture_output=True, timeout=10)
    assert result.returncode == 0, result.stderr


def test_browser_arrow_keys_are_real_cdp_arrow_events(monkeypatch):
    from tools.viewer.selfplay import Browser
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    driver = object.__new__(Browser)
    events = []
    driver.call = lambda method, **args: events.append((method, args))
    driver.key('Right')
    assert [(event['type'], event['key'], event['code'], event['windowsVirtualKeyCode'])
            for _, event in events] == [('keyDown', 'ArrowRight', 'ArrowRight', 39),
                                        ('keyUp', 'ArrowRight', 'ArrowRight', 39)]


def test_composer_choice_reads_displayed_focus_arrows(monkeypatch):
    from tools.viewer.selfplay import composer_value
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    class ComposerUI(UIInput):
        def __init__(self):
            self.focus = 0
            self.choice = 0
        def ui(self):
            return {'composer': {'rows': [
                {'label': 'Kind', 'value': '< ping >' if self.focus == 0 else 'ping', 'focused': self.focus == 0},
                {'label': 'Signal', 'value': ['look', 'help'][self.choice], 'focused': self.focus == 1}]}}
        def key(self, key):
            if key == 'Tab':
                self.focus = (self.focus + 1) % 2
            elif key == 'Right':
                self.choice = (self.choice + 1) % 2
    driver = ComposerUI()
    driver.composer_choose('Kind', 'ping')
    driver.composer_choose('Signal', 'help')
    assert driver.choice == 1 and driver.focus == 1
    with pytest.raises(RuntimeError, match='no displayed'):
        driver.composer_choose('Signal', 'absent')
    with pytest.raises(RuntimeError, match='No unique'):
        driver.composer_focus('absent')
    assert composer_value('< real >') == 'real'
    assert composer_value('place <east>') == 'place <east>'


@pytest.mark.parametrize('change', [{'kind': 'note'}, {'ping': 'danger'}, {'to': 'all'},
                                    {'zone': None}, {'x': float('nan')}, {'y': None}])
def test_ping_call_cannot_pass_with_wrong_or_missing_draft_arguments(change):
    from tools.viewer.selfplay import check_ping_call
    args = {'kind': 'ping', 'ping': 'look', 'to': '1', 'zone': 100, 'x': 1., 'y': 2.}
    check_ping_call({'arguments': args}, 'look', '1', point=True)
    with pytest.raises(RuntimeError):
        check_ping_call({'arguments': {**args, **change}}, 'look', '1', point=True)


def test_session_video_holds_stalled_frames_without_shortening_chronology():
    import io
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo, hold_count
    recorder = object.__new__(SessionVideo)
    recorder.fps, recorder.written = 4, 0
    recorder.last = b'first'
    recorder.process = SimpleNamespace(stdin=io.BytesIO())
    recorder.emit(0)
    recorder.emit(1.2)
    assert recorder.written == 5
    assert recorder.process.stdin.getvalue() == b'first' * 5
    recorder.last = b'next'
    recorder.emit(1.3)
    assert recorder.written == 6
    assert recorder.process.stdin.getvalue() == b'first' * 5 + b'next'
    assert hold_count(.2, 4, 6) == 0


def test_session_video_duration_bound_rejects_new_frames(monkeypatch):
    from tools.viewer.session_video import SessionVideo
    recorder = object.__new__(SessionVideo)
    recorder.started, recorder.seconds = 10, 5
    monkeypatch.setattr('tools.viewer.session_video.time.time', lambda: 16)
    with pytest.raises(RuntimeError, match='duration bound'):
        recorder.event({'method': 'Page.screencastFrame', 'params': {}})


def test_session_audio_streams_chunks_and_preserves_reload_offsets(tmp_path):
    import base64
    from tools.viewer.session_video import SessionVideo
    recorder = object.__new__(SessionVideo)
    recorder.out, recorder.started, recorder.audio = tmp_path, 10, {}
    for ident, start, data in [('old', 12, b'header'), ('old', 12, b'body'), ('new', 20, b'reload')]:
        recorder.event({'method': 'Runtime.bindingCalled', 'params': {
            'name': 'thawSessionAudio', 'payload': json.dumps({
                'id': ident, 'start': start, 'data': base64.b64encode(data).decode()})}})
    assert (tmp_path / 'session-audio-0.webm').read_bytes() == b'headerbody'
    assert (tmp_path / 'session-audio-1.webm').read_bytes() == b'reload'
    assert [row['start'] for row in recorder.audio.values()] == [2, 10]


@pytest.fixture(scope='module')
def session_audio_timeline_fixture(tmp_path_factory):
    """Small real Opus input with known tones and three deliberate PTS holes."""
    import shutil
    import wave
    import numpy as np
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('ffmpeg and ffprobe are optional capture tools')
    root = tmp_path_factory.mktemp('session-audio-timeline')
    samples = np.zeros(96000, dtype='<i2')
    for begin, frequency in [(5760, 440), (34560, 880), (63360, 1320)]:
        samples[begin:begin + 4800] = (12000 * np.sin(
            2 * np.pi * frequency * np.arange(4800) / 48000)).astype('<i2')
    samples[[16800, 45600, 79200]] = 24000
    source = root / 'source.wav'
    with wave.open(str(source), 'wb') as stream:
        stream.setparams((1, 2, 48000, 0, 'NONE', 'not compressed'))
        stream.writeframes(samples.tobytes())
    pts = ('asetnsamples=n=960,asetpts=PTS+'
           'if(gte(N\\,24000)\\,10992\\,0)+'
           'if(gte(N\\,48000)\\,40608\\,0)+'
           'if(gte(N\\,72000)\\,6384\\,0)')
    _session_audio_ffmpeg(['-i', str(source), '-af', pts, '-c:a', 'libopus',
                           '-frame_duration', '20', str(root / 'gapped.webm')])
    _session_audio_ffmpeg(['-i', str(source), '-c:a', 'libopus', str(root / 'contiguous.webm')])
    jitter = ('asetnsamples=n=2880,asetpts=PTS+'
              'if(eq(N\\,0)\\,0\\,if(eq(mod(N/2880\\,8)\\,0)\\,288\\,96))')
    _session_audio_ffmpeg(['-i', str(source), '-af', jitter, '-c:a', 'libopus',
                           '-frame_duration', '60', str(root / 'jitter.webm')])
    _session_audio_ffmpeg(['-f', 'lavfi', '-i', 'color=black:s=32x32:r=4', '-t', '6',
                           '-c:v', 'libx264', str(root / 'video.mp4')])
    return root


def _session_audio_ffmpeg(arguments):
    import subprocess
    return subprocess.check_output([
        'ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-threads', '2',
        '-filter_threads', '2', '-filter_complex_threads', '2',
        *arguments[:-1], '-threads', '2', arguments[-1]], timeout=30)


def _session_audio_decoded(path):
    import subprocess
    import numpy as np
    frames = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-threads', '2', '-select_streams', 'a:0',
        '-show_frames', '-show_entries', 'frame=best_effort_timestamp_time,nb_samples',
        '-of', 'json', str(path)], timeout=30))['frames']
    spans = [(float(row['best_effort_timestamp_time']), row['nb_samples']) for row in frames]
    gaps = [b[0] - a[0] - a[1] / 48000 for a, b in zip(spans, spans[1:])]
    samples = np.frombuffer(_session_audio_ffmpeg([
        '-i', str(path), '-map', '0:a:0', '-ar', '48000', '-ac', '1', '-f', 'f32le', 'pipe:1']), dtype='<f4')
    window = 240
    rms = np.sqrt(np.mean(samples[:len(samples) // window * window].reshape(-1, window) ** 2, axis=1))
    edges = np.diff(np.r_[False, rms > .05, False].astype(int))
    bursts = list(zip(np.flatnonzero(edges == 1) * window / 48000,
                      np.flatnonzero(edges == -1) * window / 48000))
    return samples, gaps, bursts


def _session_audio_export(root, out, monkeypatch, names, browser=True):
    import shutil
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(out, 4, 10)
    shutil.copyfile(root / 'video.mp4', recorder.video)
    recorder.audio = {str(index): {'path': str(root / name), 'start': start}
                      for index, (name, start) in enumerate(names)}
    recorder.native_finish = lambda duration: None
    if browser:
        recorder.ws = None
        recorder.flush_audio_bounded = lambda: None
        recorder.cleanup_recording = lambda *args: None
    # Bound encoder threading without changing the production filter or mappings.
    from tools.viewer import session_video
    run = session_video.subprocess.run
    def bounded(command, **kwargs):
        if command[0] == 'ffmpeg':
            command = [command[0], '-threads', '2', '-filter_threads', '2',
                       '-filter_complex_threads', '2', *command[1:-1], '-threads', '2', command[-1]]
        return run(command, **kwargs)
    with monkeypatch.context() as patch:
        patch.setattr(session_video.subprocess, 'run', bounded)
        try:
            recorder.finalize(6)
        finally:
            recorder.log.close()
    return recorder


def test_browser_mux_fills_recorded_timestamp_holes_without_moving_later_tones(
        session_audio_timeline_fixture, tmp_path, monkeypatch):
    import hashlib
    import numpy as np
    root = session_audio_timeline_fixture
    original = hashlib.sha256((root / 'gapped.webm').read_bytes()).hexdigest()
    _, source_gaps, _ = _session_audio_decoded(root / 'gapped.webm')
    assert sorted(gap for gap in source_gaps if gap > .01) == pytest.approx([.133, .229, .846], abs=.001)
    names = [('gapped.webm', .3), ('contiguous.webm', 4)]
    corrected = _session_audio_export(root, tmp_path, monkeypatch, names)
    assert corrected.errors == []
    samples, gaps, bursts = _session_audio_decoded(tmp_path / 'session.mp4')
    assert max(abs(gap) for gap in gaps) < 1 / 48000
    assert len(samples) / 48000 == pytest.approx(6, abs=.025)  # AAC final-frame padding.
    expected = [.42, .3 + .72 + .229, .3 + 1.32 + .229 + .846, 4.12, 4.72, 5.32]
    assert [begin for begin, _ in bursts] == pytest.approx(expected, abs=.012)
    assert [end - begin for begin, end in bursts] == pytest.approx([.1] * 6, abs=.012)
    for expected_impulse in [.65, 1.479, 3.158, 4.35, 4.95, 5.65]:
        start, end = round((expected_impulse - .02) * 48000), round((expected_impulse + .02) * 48000)
        peak = np.argmax(abs(samples[start:end]))
        assert (start + peak) / 48000 == pytest.approx(expected_impulse, abs=.012)
        assert abs(samples[start + peak]) > .1
    for (begin, end), frequency in zip(bursts, [440, 880, 1320] * 2):
        tone = samples[round((begin + .02) * 48000):round((end - .02) * 48000)]
        peak = np.argmax(abs(np.fft.rfft(tone))) * 48000 / len(tone)
        assert peak == pytest.approx(frequency, abs=20)
    # The missing-segment interval between reloads remains silent, as do packet holes.
    for begin, end in [(.86, 1.04), (1.6, 2.35), (2.94, 3.02), (3.55, 4.05)]:
        assert np.max(abs(samples[round(begin * 48000):round(end * 48000)])) < .001
    assert hashlib.sha256((root / 'gapped.webm').read_bytes()).hexdigest() == original
    old = tmp_path / 'disabled'
    old.mkdir()
    monkeypatch.setattr('tools.viewer.session_video.BROWSER_AUDIO_CLOCK', '')
    negative = _session_audio_export(root, old, monkeypatch, names)
    assert negative.errors == []
    old_samples, old_gaps, old_bursts = _session_audio_decoded(old / 'session.mp4')
    assert max(old_gaps) == pytest.approx(.846, abs=.001)
    assert len(samples) - len(old_samples) > 48000
    assert old_bursts[2][0] < expected[2] - 1


@pytest.mark.parametrize('browser', [False, True])
def test_contiguous_recorded_audio_keeps_its_offset_and_tones(
        session_audio_timeline_fixture, tmp_path, monkeypatch, browser):
    root = session_audio_timeline_fixture
    name = 'contiguous.webm' if browser else 'source.wav'
    recorder = _session_audio_export(root, tmp_path, monkeypatch, [(name, .3)], browser)
    assert recorder.errors == []
    samples, gaps, bursts = _session_audio_decoded(tmp_path / 'session.mp4')
    assert max(abs(gap) for gap in gaps) < 1 / 48000
    assert [begin for begin, _ in bursts] == pytest.approx([.42, 1.02, 1.62], abs=.012)
    assert [end - begin for begin, end in bursts] == pytest.approx([.1] * 3, abs=.012)
    if browser:
        disabled = tmp_path / 'disabled'
        disabled.mkdir()
        monkeypatch.setattr('tools.viewer.session_video.BROWSER_AUDIO_CLOCK', '')
        _session_audio_export(root, disabled, monkeypatch, [('contiguous.webm', .3)])
        old_samples, _, old_bursts = _session_audio_decoded(disabled / 'session.mp4')
        assert len(samples) == len(old_samples)
        assert bursts == old_bursts


def test_recorded_audio_mux_failure_is_retained(session_audio_timeline_fixture, tmp_path, monkeypatch):
    root = session_audio_timeline_fixture
    recorder = _session_audio_export(root, tmp_path, monkeypatch, [('missing.webm', .3)])
    assert len(recorder.errors) == 1
    assert recorder.errors[0].startswith('Audio/video mux failed:')
    assert not (tmp_path / 'session.mp4').exists()


def test_browser_packet_jitter_keeps_all_decoded_samples_and_contiguous_mux_clock(
        session_audio_timeline_fixture, tmp_path, monkeypatch):
    import numpy as np
    from tools.viewer.session_video import BROWSER_AUDIO_CLOCK
    root = session_audio_timeline_fixture
    raw, raw_gaps, _ = _session_audio_decoded(root / 'jitter.webm')
    assert max(raw_gaps) == pytest.approx(.004, abs=.001)
    assert min(raw_gaps) == pytest.approx(-.004, abs=.001)
    corrected = np.frombuffer(_session_audio_ffmpeg([
        '-i', str(root / 'jitter.webm'), '-af', BROWSER_AUDIO_CLOCK,
        '-ar', '48000', '-ac', '1', '-f', 'f32le', 'pipe:1']), dtype='<f4')
    assert np.array_equal(corrected, raw)
    recorder = _session_audio_export(root, tmp_path, monkeypatch, [('jitter.webm', .3)])
    assert recorder.errors == []
    _, gaps, bursts = _session_audio_decoded(tmp_path / 'session.mp4')
    assert max(abs(gap) for gap in gaps) < 1 / 48000
    assert [begin for begin, _ in bursts] == pytest.approx([.42, 1.02, 1.62], abs=.015)


@pytest.mark.parametrize('color, accepted', [('black', False), ('cursor', False), ('scene', True)])
def test_decoded_session_witness_rejects_rootless_black_video(tmp_path, color, accepted):
    import shutil
    import subprocess
    import time
    from tools.viewer.session_video import SessionVideo
    if not shutil.which('ffmpeg'):
        pytest.skip('ffmpeg is an optional capture tool')
    recorder = SessionVideo(tmp_path, 4, 10)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'lavfi',
                    '-i', ('testsrc2=s=320x180:r=4' if color == 'scene' else
                           'color=black:s=320x180:r=4' +
                           (',drawbox=x=150:y=90:w=2:h=2:color=white:t=fill' if color == 'cursor' else '')),
                    '-t', '1',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(recorder.video)], check=True)
    recorder.started = time.time() - 1
    recorder.process = None
    recorder.native_finish = lambda _: None
    recorder.witnesses = [{'path': 'expected-ready.png', 'elapsed': .5, 'field': False}]
    if accepted:
        recorder.finish()
    else:
        with pytest.raises(RuntimeError, match='Blank displayed capture|no visible scene detail'):
            recorder.finish()
    record = json.loads((tmp_path / 'session-recording.json').read_text())
    assert bool(record['errors']) != accepted
    assert (tmp_path / 'session-witness-0.png').exists()


@pytest.mark.parametrize('sink_index', [70, 71])
def test_native_audio_verifies_owned_process_and_sink_in_utf8(tmp_path, monkeypatch, sink_index):
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    recorder.audio_process, recorder.sink = object(), 'owned_sink'
    def output(command, **kwargs):
        assert kwargs['env']['LC_ALL'] == 'C.UTF-8'
        return json.dumps({
            'clients': [{'index': 5, 'properties': {'application.process.id': '123'}}],
            'sinks': [{'index': 70, 'name': 'owned_sink'}],
            'sink-inputs': [{'client': '5', 'sink': sink_index}],
        }[command[-1]]).encode()
    monkeypatch.setattr('tools.viewer.session_video.subprocess.check_output', output)
    if sink_index == 70:
        recorder.verify_native_audio(123)
        assert json.loads((tmp_path / 'session-audio-routes.jsonl').read_text())['pid'] == 123
    else:
        with pytest.raises(RuntimeError, match='owned recording sink'):
            recorder.verify_native_audio(123)
        assert not (tmp_path / 'session-audio-routes.jsonl').exists()
    recorder.log.close()


@pytest.mark.parametrize('driver_type', [Native, Browser])
def test_video_finalize_failure_still_stops_owned_driver_resources(tmp_path, monkeypatch, driver_type):
    import io
    from types import SimpleNamespace
    events = []
    error = RuntimeError('incomplete recording')
    def fail():
        raise error
    monkeypatch.setattr('tools.viewer.selfplay.stop', lambda process: events.append(process))
    driver = object.__new__(driver_type)
    driver.video = SimpleNamespace(finish=fail)
    driver.process = 'viewer'
    if driver_type is Native:
        driver.compositor, driver.bus_process = 'compositor', 'input-bus'
        driver.runtime = str(tmp_path / 'private-runtime')
        driver.log = io.StringIO()
        runtime = driver.runtime
    else:
        driver.server = SimpleNamespace(shutdown=lambda: events.append('server'))
        driver.profile = str(tmp_path / 'private-profile')
        driver.ws = SimpleNamespace(close=lambda: events.append('websocket'))
        runtime = driver.profile
    from pathlib import Path
    Path(runtime).mkdir()
    with pytest.raises(RuntimeError) as raised:
        driver.close()
    assert raised.value is error
    assert not Path(runtime).exists()
    assert events == (['viewer', 'compositor', 'input-bus'] if driver_type is Native
                      else ['websocket', 'viewer', 'server'])


@pytest.mark.parametrize('driver_type', [Native, Browser])
@pytest.mark.parametrize('recording_fails', [False, True])
def test_one_driver_close_failure_does_not_skip_later_cleanup(tmp_path, monkeypatch, driver_type, recording_fails):
    import io
    from types import SimpleNamespace
    events = []
    original = RuntimeError('recording failed first')
    secondary = RuntimeError('owned input/socket close failed')
    def fail(error):
        def action():
            raise error
        return action
    monkeypatch.setattr('tools.viewer.selfplay.stop', lambda process: events.append(process))
    driver = object.__new__(driver_type)
    driver.out = tmp_path
    driver.video = SimpleNamespace(finish=fail(original)) if recording_fails else None
    driver.process = 'viewer'
    if driver_type is Native:
        driver.compositor, driver.bus_process = 'compositor', 'bus'
        driver.native_input = SimpleNamespace(close=fail(secondary))
        driver.runtime = str(tmp_path / 'owned-runtime')
        driver.log, driver.viewer_log, driver.display_lock = io.StringIO(), io.StringIO(), io.StringIO()
        private_path = driver.runtime
    else:
        driver.ws = SimpleNamespace(close=fail(secondary))
        driver.server = SimpleNamespace(shutdown=lambda: events.append('server'),
                                        server_close=lambda: events.append('http-socket'))
        driver.profile = str(tmp_path / 'owned-profile')
        driver.ui_log, driver.console_log = io.StringIO(), io.StringIO()
        private_path = driver.profile
    from pathlib import Path
    Path(private_path).mkdir()
    with pytest.raises(RuntimeError) as raised:
        driver.close()
    assert raised.value is (original if recording_fails else secondary)
    assert not Path(private_path).exists()
    assert events == (['viewer', 'compositor', 'bus'] if driver_type is Native
                      else ['viewer', 'server', 'http-socket'])
    errors = json.loads((tmp_path / 'driver-cleanup-errors.json').read_text())
    assert any(str(secondary) in error for error in errors)


def test_native_encoder_timeout_still_reaps_audio_unloads_sink_and_records_failure(tmp_path, monkeypatch):
    import subprocess
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    original = subprocess.TimeoutExpired('owned-video', 30)
    events = []
    waits = 0
    def wait(**kwargs):
        nonlocal waits
        waits += 1
        if waits == 1:
            raise original
        return 0
    recorder.process = SimpleNamespace(send_signal=lambda n: events.append('video-signal'),
        kill=lambda: events.append('video-kill'), wait=wait)
    recorder.segments = [{'path': 'owned-segment.mp4', 'start': 0}]
    recorder.audio_process = SimpleNamespace(send_signal=lambda n: events.append('audio-signal'),
        kill=lambda: events.append('audio-kill'), wait=lambda **kwargs: events.append('audio-wait') or 0)
    recorder.audio_module = 'owned-module'
    monkeypatch.setattr('tools.viewer.session_video.subprocess.run',
        lambda command, **kwargs: events.append(command))
    with pytest.raises(subprocess.TimeoutExpired) as raised:
        recorder.finish()
    assert raised.value is original
    assert 'video-kill' in events and 'audio-signal' in events and 'audio-wait' in events
    assert ['pactl', 'unload-module', 'owned-module'] in events
    assert recorder.audio_process is None and recorder.audio_module is None
    record = json.loads((tmp_path / 'session-recording.json').read_text())
    assert any('TimeoutExpired' in error for error in record['errors'])
    assert not recorder.finished and recorder.log.closed


def test_failed_private_sink_unload_can_be_retried_after_failed_finish(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    recorder.process, recorder.audio_process, recorder.audio_module = None, None, 'owned-module'
    recorder.segments = []
    original = RuntimeError('owned sink unload failed')
    calls = []
    def unload(command, **kwargs):
        calls.append(command)
        if len(calls) <= 2:
            raise original
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr('tools.viewer.session_video.subprocess.run', unload)
    with pytest.raises(RuntimeError) as raised:
        recorder.finish()
    assert raised.value is original
    assert recorder.audio_module == 'owned-module' and len(calls) == 2
    with pytest.raises(RuntimeError) as retried:
        recorder.finish()
    assert retried.value is original
    assert recorder.audio_module is None and len(calls) == 3
    assert (tmp_path / 'session-recording.json').exists()


def test_browser_audio_flush_failure_still_stops_thread_socket_encoder_and_records_errors(tmp_path, monkeypatch):
    import io
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    original = RuntimeError('audio flush failed first')
    events = []
    def flush():
        raise original
    def socket_close():
        events.append('socket')
        raise RuntimeError('socket close failed too')
    recorder.flush_audio = flush
    recorder.ws = SimpleNamespace(close=socket_close)
    recorder.done = SimpleNamespace(set=lambda: events.append('done'))
    recorder.thread = SimpleNamespace(join=lambda n: events.append('join'), is_alive=lambda: False)
    recorder.events = io.StringIO()
    frame_log = recorder.events
    recorder.emit = lambda seconds: events.append('final-frame')
    recorder.process = SimpleNamespace(stdin=SimpleNamespace(close=lambda: events.append('stdin')),
        wait=lambda **kwargs: events.append('wait') or 0)
    with pytest.raises(RuntimeError) as raised:
        recorder.finish()
    assert raised.value is original
    assert all(event in events for event in ('done', 'join', 'socket', 'stdin', 'wait'))
    assert frame_log.closed and recorder.log.closed
    record = json.loads((tmp_path / 'session-recording.json').read_text())
    assert any('audio flush failed first' in error for error in record['errors'])
    assert any('socket close failed too' in error for error in record['errors'])
    assert not recorder.finished


def test_native_recorder_setup_failure_unloads_already_acquired_private_module(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    original = OSError('audio encoder spawn failed')
    calls = []
    monkeypatch.setenv('XDG_RUNTIME_DIR', str(tmp_path))
    monkeypatch.setattr('tools.viewer.session_video.subprocess.check_output', lambda *a, **kw: '123')
    monkeypatch.setattr('tools.viewer.session_video.subprocess.run', lambda command, **kw: calls.append(command))
    def spawn(*args, **kwargs):
        raise original
    monkeypatch.setattr('tools.viewer.session_video.subprocess.Popen', spawn)
    with pytest.raises(OSError) as raised:
        SessionVideo.native(tmp_path, SimpleNamespace(video_fps=4, video_seconds=10, enable_sound=True), {})
    assert raised.value is original
    assert ['pactl', 'unload-module', '123'] in calls
    assert (tmp_path / 'session-recording.json').exists()


@pytest.mark.parametrize('driver_type', [Native, Browser])
def test_driver_startup_error_closes_partially_acquired_resources_without_masking_error(tmp_path, monkeypatch, driver_type):
    from types import SimpleNamespace
    original = RuntimeError('driver startup failed first')
    events = []
    def partial_open(driver, args, route, out):
        driver.process = 'partial-process'
        if driver_type is Native:
            driver.compositor, driver.bus_process = 'compositor', 'bus'
            driver.native_input = SimpleNamespace(close=lambda: (_ for _ in ()).throw(RuntimeError('input close')))
            driver.runtime = str(tmp_path / 'owned-runtime')
            private_path = driver.runtime
        else:
            driver.ws = SimpleNamespace(close=lambda: (_ for _ in ()).throw(RuntimeError('socket close')))
            driver.server = SimpleNamespace(shutdown=lambda: events.append('http-server'))
            driver.profile = str(tmp_path / 'owned-profile')
            private_path = driver.profile
        from pathlib import Path
        Path(private_path).mkdir()
        raise original
    monkeypatch.setattr(driver_type, 'open', partial_open)
    monkeypatch.setattr('tools.viewer.selfplay.stop', lambda process: events.append(process))
    with pytest.raises(RuntimeError) as raised:
        driver_type(SimpleNamespace(), 'ws://owned', tmp_path)
    assert raised.value is original
    assert 'partial-process' in events
    assert not (tmp_path / ('owned-runtime' if driver_type is Native else 'owned-profile')).exists()


@pytest.mark.parametrize('signal_fails', [False, True])
def test_owned_process_signal_or_timeout_failure_still_kills_and_reaps(monkeypatch, signal_fails):
    import subprocess
    from types import SimpleNamespace
    from tools.viewer.selfplay import stop
    events = []
    original = OSError('owned process signal failed')
    waits = 0
    def signal(number):
        events.append('signal')
        if signal_fails:
            raise original
    def wait(**kwargs):
        nonlocal waits
        waits += 1
        events.append('wait')
        if waits == 1 and not signal_fails:
            raise subprocess.TimeoutExpired('owned-child', 5)
        return 0
    process = SimpleNamespace(poll=lambda: None, send_signal=signal, wait=wait,
                              kill=lambda: events.append('kill'))
    if signal_fails:
        with pytest.raises(OSError) as raised:
            stop(process)
        assert raised.value is original
    else:
        stop(process)
    assert events == (['signal', 'kill', 'wait'] if signal_fails else ['signal', 'wait', 'kill', 'wait'])


def test_browser_recorder_setup_failure_closes_acquired_socket_and_encoder(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    original = RuntimeError('browser recorder setup send failed')
    events = []
    def send(message):
        raise original
    monkeypatch.setattr('websocket.create_connection', lambda *a, **kw: SimpleNamespace(
        send=send, close=lambda: events.append('socket')))
    monkeypatch.setattr('tools.viewer.session_video.subprocess.Popen', lambda *a, **kw: SimpleNamespace(
        stdin=SimpleNamespace(close=lambda: events.append('stdin')),
        wait=lambda **kw: events.append('wait') or 0))
    with pytest.raises(RuntimeError) as raised:
        SessionVideo.browser(tmp_path, SimpleNamespace(video_fps=4, video_seconds=10), 'ws://owned')
    assert raised.value is original
    assert events == ['socket', 'stdin', 'wait']
    assert (tmp_path / 'session-recording.json').exists()


def test_real_blocked_encoder_pipe_and_failed_kill_cannot_block_recording_or_driver_cleanup(tmp_path):
    import io
    import subprocess
    import sys
    import threading
    import time
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    children = []
    def child():
        import select
        # Shell background jobs inherit ignored SIGINT. This stand-in tests
        # fast browser shutdown, independently of the real blocked pipe.
        code = ('import signal,time; signal.signal(signal.SIGINT, signal.SIG_DFL); '
                'print("ready", flush=True); time.sleep(90)')
        process = subprocess.Popen([sys.executable, '-c', code],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        children.append(process)
        try:
            assert select.select([process.stdout], [], [], 1)[0], 'Child did not install its signal handler'
            assert process.stdout.readline() == b'ready\n'
        except BaseException:
            for owned in children:
                if owned.poll() is None: owned.kill()
                owned.wait(timeout=5)
            raise
        finally:
            process.stdout.close()
        return process
    encoder, browser = child(), child()
    original = RuntimeError('audio flush failed first')
    events = []
    kills = 0
    class Encoder:
        stdin = encoder.stdin
        def kill(self):
            nonlocal kills
            kills += 1
            if kills == 1:
                raise OSError('one-shot encoder kill failure')
            encoder.kill()
        def wait(self, **kwargs):
            return encoder.wait(**kwargs)
    recorder = SessionVideo(tmp_path, 4, 100)
    recorder.process = Encoder()
    recorder.ws = SimpleNamespace(close=lambda: events.append('recording-socket'))
    recorder.done = threading.Event()
    recorder.events = io.StringIO()
    recorder.last, recorder.written = b'x' * (4 * 1024 * 1024), 0
    entered = threading.Event()
    def write():
        entered.set()
        try:
            recorder.emit(0)
        except BrokenPipeError:
            events.append('writer-released')
    writer = threading.Thread(target=write, daemon=True)
    recorder.thread = writer
    # Shorten only the test's join polling. The pipe and writer remain real,
    # so a buffered close behind their lock still blocks until the owner reaps.
    real_join = writer.join
    writer.join = lambda seconds: real_join(min(seconds, .05))
    def flush():
        raise original
    recorder.flush_audio = flush
    driver = object.__new__(Browser)
    driver.out, driver.video, driver.process = tmp_path, recorder, browser
    driver.ws = SimpleNamespace(close=lambda: events.append('driver-socket'))
    driver.server = SimpleNamespace(shutdown=lambda: events.append('http-stop'), server_close=lambda: None)
    driver.profile = str(tmp_path / 'owned-profile')
    from pathlib import Path
    Path(driver.profile).mkdir()
    driver.ui_log, driver.console_log = io.StringIO(), io.StringIO()
    worker = None
    try:
        writer.start()
        assert entered.wait(1)
        time.sleep(.05)
        assert writer.is_alive()
        escaped = []
        def close():
            try:
                driver.close()
            except Exception as error:
                escaped.append(error)
        worker = threading.Thread(target=close, daemon=True)
        worker.start()
        worker.join(3)
        assert not worker.is_alive(), 'Cleanup blocked behind the real pipe writer'
        assert escaped[0] is original
        assert encoder.poll() is not None and browser.poll() is not None
        assert not writer.is_alive() and kills >= 2
        assert not Path(driver.profile).exists()
        assert driver.ui_log.closed and driver.console_log.closed
        record = json.loads((tmp_path / 'session-recording.json').read_text())
        assert any('one-shot encoder kill failure' in error for error in record['errors'])
        assert 'driver-socket' in events and 'http-stop' in events
    finally:
        for process in children:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=5)
        writer.join(2)
        if worker is not None:
            worker.join(2)
        for process in children:
            try:
                process.stdin.close()
            except BrokenPipeError:
                pass


@pytest.mark.parametrize('renderer', ['native', 'webgpu'])
def test_real_host_stop_error_preserves_mission_error_closes_stream_and_removes_private_log(tmp_path, monkeypatch, renderer):
    import subprocess
    import sys
    from types import SimpleNamespace
    from tools.viewer import selfplay
    host = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(90)'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    original = RuntimeError('original mission failure')
    secondary = OSError('host SIGINT failed')
    real_signal = host.send_signal
    def signal(number):
        if number == 2:
            raise secondary
        return real_signal(number)
    host.send_signal = signal
    streams = []
    class Driver:
        def __init__(self, *args): pass
        def close(self): pass
        def screenshot(self, path): pass
    class Capture:
        def __init__(self, *args): pass
        def wait(self, *args, **kwargs): raise original
    def start(args, **kwargs):
        streams.append(kwargs['stdout'])
        kwargs['stdout'].write('Local player route: ws://owned/?token=private-fixture\n')
        kwargs['stdout'].flush()
        return host
    monkeypatch.setattr(selfplay, 'Native', Driver)
    monkeypatch.setattr(selfplay, 'Browser', Driver)
    monkeypatch.setattr(selfplay, 'Capture', Capture)
    monkeypatch.setattr(selfplay.subprocess, 'Popen', start)
    args = SimpleNamespace(out=tmp_path, renderer=renderer, mission='first_supply', pace=12,
                           bridge_binary=tmp_path/'bridge', verification=tmp_path/'admissions',
                           seat=None, scripted_crew=False)
    try:
        with pytest.raises(RuntimeError) as raised:
            selfplay.run(args)
        assert raised.value is original
        out = next(tmp_path.iterdir())
        assert host.poll() is not None
        assert streams[0].closed and not (out / 'host.private.log').exists()
        assert str(secondary) in (out / 'cleanup-error.log').read_text()
    finally:
        if host.poll() is None:
            host.kill()
        host.wait(timeout=5)
        for stream in streams:
            stream.close()


def test_timed_out_stream_close_does_not_block_other_owned_teardown():
    import threading
    from tools.viewer.cleanup import Teardown
    released, started, closed = threading.Event(), threading.Event(), threading.Event()
    events = []
    def close():
        started.set()
        released.wait(2)
        events.append('closed')
        closed.set()
    teardown = Teardown()
    try:
        teardown.attempt('Close blocked stream', close, timeout=.02)
        assert started.is_set()
        teardown.attempt('Stop remaining owner', lambda: events.append('stopped'))
        assert events == ['stopped']
        with pytest.raises(TimeoutError):
            teardown.raise_first()
        assert any('Close blocked stream' in error for error in teardown.errors)
    finally:
        released.set()
        assert closed.wait(1)


@pytest.mark.parametrize('mutation', ['head', 'runner', 'binary'])
def test_capture_producer_stamp_rejects_actual_source_or_artifact_swaps(tmp_path, monkeypatch, mutation):
    from types import SimpleNamespace
    from tools.viewer import producer
    root, out = tmp_path / 'checkout', tmp_path / 'run'
    runner = root / 'tools/viewer'
    runner.mkdir(parents=True)
    out.mkdir()
    for name in producer.RUNNER_FILES:
        (runner / name).write_text('frozen runner bytes')
    for name in ('sim', 'bridge', 'viewer'):
        (root / name).write_bytes(('frozen ' + name).encode())
    args = SimpleNamespace(renderer='native', mission='first_supply',
                           bridge_binary=root/'bridge', viewer_binary=root/'viewer')
    monkeypatch.setenv('THAW_SIM_BINARY', str(root/'sim'))
    monkeypatch.setattr(producer, 'source_revision', lambda _: 'frozen-head')
    monkeypatch.setattr(producer, 'loaded_helpers', lambda _: {'artifact-only-fixture': 'unchanged'})
    record = producer.begin(root, out, args, producer.digest(runner/'selfplay.py'))
    producer.validate(root, record)
    assert json.loads((out/'producer.json').read_text())['source_commit'] == 'frozen-head'
    if mutation == 'head':
        monkeypatch.setattr(producer, 'source_revision', lambda _: 'later-head')
    elif mutation == 'runner':
        (runner/'session_video.py').write_text('later recorder bytes')
    else:
        (root/'sim').write_bytes(b'different simulator binary')
    with pytest.raises(RuntimeError, match='changed during the run'):
        producer.finish(root, out, record, False)
    failed = json.loads((out/'producer.json').read_text())
    assert failed['status'] == 'failed' and failed['errors']


def test_capture_producer_rejects_a_stale_loaded_input_runner(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer import producer
    runner = tmp_path/'tools/viewer'
    runner.mkdir(parents=True)
    (runner/'selfplay.py').write_text('current runner')
    monkeypatch.setattr(producer, 'source_revision', lambda _: 'head')
    with pytest.raises(RuntimeError, match='Loaded input runner differs'):
        producer.begin(tmp_path, tmp_path, SimpleNamespace(), 'old-loaded-runner')


def test_host_spawn_failure_closes_and_removes_private_stream(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer import selfplay
    original = OSError('host spawn failed')
    streams = []
    def start(args, **kwargs):
        streams.append(kwargs['stdout'])
        raise original
    monkeypatch.setattr(selfplay.subprocess, 'Popen', start)
    args = SimpleNamespace(out=tmp_path, renderer='native', mission='first_supply', pace=12,
                           bridge_binary=tmp_path/'bridge', verification=tmp_path/'admissions',
                           seat=None, scripted_crew=False)
    with pytest.raises(OSError) as raised:
        selfplay.run(args)
    assert raised.value is original
    out = next(tmp_path.iterdir())
    assert streams[0].closed and not (out/'host.private.log').exists()


@pytest.mark.parametrize('mission,seed', [('first_supply', 42), ('field_emergency', 227), ('living_colony', 1209)])
def test_creator_host_stages_original_seed_and_clears_inherited_modifiers(tmp_path, monkeypatch, mission, seed):
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import selfplay
    source = selfplay.ROOT / f'episodes/play/{mission}.toml'
    expected = source.read_bytes()
    monkeypatch.setenv('THAW_SIM_EXTRA_ARGS', '--content-registry unrelated.json --seed 999')
    spawned = []
    original = OSError('host spawn failure after input staging')
    def spawn(argv, **options):
        spawned.append((argv, options))
        raise original
    monkeypatch.setattr(selfplay.subprocess, 'Popen', spawn)
    args = SimpleNamespace(config=source, out=tmp_path, renderer='native', mission=mission,
                           pace=30, bridge_binary=tmp_path/'bridge', verification=tmp_path/'admissions',
                           seat=None, scripted_crew=False)
    with pytest.raises(OSError) as raised:
        selfplay.run(args)
    assert raised.value is original
    argv, options = spawned[0]
    staged = Path(argv[argv.index('--config') + 1])
    assert staged.read_bytes() == expected and staged != source
    assert argv[argv.index('--seed') + 1] == str(seed)
    assert '--mission' not in argv and 'THAW_SIM_EXTRA_ARGS' not in options['env']
    assert options['stdout'].closed and not (staged.parent/'host.private.log').exists()
    assert source.read_bytes() == expected


@pytest.mark.parametrize('seed_text', ['', 'seed = true', 'seed = -1', 'seed = 18446744073709551616'])
def test_invalid_creator_seed_refuses_before_host_or_output(tmp_path, monkeypatch, seed_text):
    from types import SimpleNamespace
    from tools.viewer import selfplay
    config = tmp_path/'invalid.toml'
    config.write_text(seed_text + '\n')
    monkeypatch.setattr(selfplay.subprocess, 'Popen', lambda *_a, **_k: pytest.fail('No host'))
    output = tmp_path/'never-created'
    with pytest.raises(ValueError, match='unsigned 64-bit'):
        selfplay.run(SimpleNamespace(config=config, mission='first_supply', out=output))
    assert not output.exists()


@pytest.mark.parametrize('mission,pings', [('research_fieldwork', False), ('first_supply', True)])
def test_unsupported_creator_schedule_refuses_before_output(tmp_path, mission, pings):
    from types import SimpleNamespace
    from tools.viewer import selfplay
    with pytest.raises(ValueError):
        selfplay.run(SimpleNamespace(config=tmp_path/'absent.toml', mission=mission,
                                    test_pings=pings, out=tmp_path/'never-created'))
    assert not (tmp_path/'never-created').exists()


@pytest.mark.parametrize('mutation', [None, 'declared_seed', 'config_copy', 'config_header', 'seed', 'seed_type',
                                     'simulator', 'modifiers', 'external'])
def test_creator_capture_binds_actual_host_inputs(tmp_path, monkeypatch, mutation):
    from types import SimpleNamespace
    from tools.viewer import producer
    runner = tmp_path/'tools/viewer'
    runner.mkdir(parents=True)
    for name in producer.RUNNER_FILES:
        (runner/name).write_text('bound source fixture')
    for name in ('sim', 'bridge', 'viewer'):
        (tmp_path/name).write_bytes(('bound ' + name).encode())
    out = tmp_path/'run'
    (out/'session').mkdir(parents=True)
    config = out/'config.toml'
    config.write_text('seed = 227\n')
    header = {'type': 'header', 'config': config.read_text(), 'seed': 227,
              'sim_sha256': producer.digest(tmp_path/'sim'), 'extra_args': [], 'external_sha256': {}}
    args = SimpleNamespace(renderer='native', mission='field_emergency', input_config=config,
                           input_seed=227, bridge_binary=tmp_path/'bridge', viewer_binary=tmp_path/'viewer')
    monkeypatch.setenv('THAW_SIM_BINARY', str(tmp_path/'sim'))
    monkeypatch.setattr(producer, 'source_revision', lambda _: 'frozen fixture')
    monkeypatch.setattr(producer, 'loaded_helpers', lambda _: {'focused-input-fixture': 'same'})
    if mutation == 'declared_seed':
        args.input_seed = 42
        with pytest.raises(RuntimeError, match='declared creator seed'):
            producer.begin(tmp_path, out, args, producer.digest(runner/'selfplay.py'))
        assert not (out/'producer.json').exists()
        return
    record = producer.begin(tmp_path, out, args, producer.digest(runner/'selfplay.py'))
    if mutation == 'config_copy': config.write_text('seed = 42\n')
    elif mutation == 'config_header': header['config'] = 'seed = 42\n'
    elif mutation == 'seed': header['seed'] = 42
    elif mutation == 'seed_type': header['seed'] = 227.0
    elif mutation == 'simulator': header['sim_sha256'] = 'another build'
    elif mutation == 'modifiers': header['extra_args'] = ['--seed', '42']
    elif mutation == 'external': header['external_sha256'] = {'unrelated.json': 'another input'}
    (out/'session/actions.jsonl').write_text(json.dumps(header) + '\n')
    if mutation is None:
        producer.validate(tmp_path, record)
    else:
        with pytest.raises(RuntimeError, match='changed during the run|Live creator inputs differ'):
            producer.validate(tmp_path, record)
    assert not (out/'result.json').exists()


def test_capture_producer_rejects_an_added_unstamped_browser_asset(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from tools.viewer import producer
    runner = tmp_path/'tools/viewer'
    runner.mkdir(parents=True)
    for name in producer.RUNNER_FILES:
        (runner/name).write_text('frozen runner')
    for name in ('sim', 'bridge'):
        (tmp_path/name).write_bytes(b'frozen binary')
    dist, out = tmp_path/'web-dist', tmp_path/'run'
    dist.mkdir()
    out.mkdir()
    (dist/'viewer.wasm').write_bytes(b'frozen wasm')
    monkeypatch.setenv('THAW_SIM_BINARY', str(tmp_path/'sim'))
    monkeypatch.setattr(producer, 'source_revision', lambda _: 'head')
    monkeypatch.setattr(producer, 'loaded_helpers', lambda _: {'artifact-only-fixture': 'unchanged'})
    record = producer.begin(tmp_path, out, SimpleNamespace(renderer='webgpu',mission='first_supply',
                            bridge_binary=tmp_path/'bridge',web_dist=dist),producer.digest(runner/'selfplay.py'))
    (dist/'later-material.png').write_bytes(b'new surface')
    with pytest.raises(RuntimeError, match='inventory changed'):
        producer.validate(tmp_path, record)


def test_browser_flush_blocked_on_real_socket_lock_still_releases_recorder_resources(tmp_path):
    import base64
    import io
    import threading
    from types import SimpleNamespace
    from PIL import Image
    from tools.viewer.session_video import SessionVideo
    from tools.viewer.test_cdp import Endpoint, wait_for
    encoded = io.BytesIO()
    Image.new('RGB', (320, 180), 'orange').save(encoded, format='JPEG')
    def handler(row, peer):
        peer.send({'id': row['id'], 'result': {}})
        if row['method'] == 'Page.startScreencast':
            peer.send({'method': 'Page.screencastFrame', 'params': {
                'data': base64.b64encode(encoded.getvalue()).decode(), 'sessionId': 1,
                'metadata': {'deviceWidth': 320, 'deviceHeight': 180}}})
    endpoint = Endpoint(handler)
    recorder = SessionVideo.browser(tmp_path, SimpleNamespace(video_fps=4, video_seconds=60,
                                       browser_size='320x180'), endpoint.address)
    ws, receiver, encoder = recorder.ws, recorder.thread, recorder.process
    original_lock = ws.lock.lock
    try:
        wait_for(lambda: recorder.written > 0)
        before = set(threading.enumerate())
        original_lock.acquire()
        with pytest.raises(TimeoutError) as raised:
            recorder.finish()
        first = raised.value
        assert str(first) == 'Owned cleanup operation exceeded 12 seconds'
        # Do not release the injected real websocket lock to supply cleanup.
        assert original_lock.locked()
        assert ws.sock is None and not receiver.is_alive()
        assert encoder.poll() is not None and recorder.process is None
        assert not [thread for thread in threading.enumerate() if thread not in before]
        assert recorder.log.closed and recorder.events is None
        assert json.loads((tmp_path/'session-recording.json').read_text())['errors']
        with pytest.raises(TimeoutError) as retried:
            recorder.finish()
        assert retried.value is first
    finally:
        if original_lock.locked():
            original_lock.release()
        ws.shutdown()
        endpoint.close()


def test_partial_browser_constructor_retries_actual_socket_close_without_masking_setup_error(tmp_path, monkeypatch):
    import threading
    from types import SimpleNamespace
    import websocket
    from tools.viewer import session_video
    from tools.viewer.test_cdp import Endpoint
    endpoint = Endpoint()
    original = RuntimeError('Actual partial recorder setup failed')
    secondary = RuntimeError('Actual socket first close failed')
    connections, processes, closes = [], [], []
    connect, spawn = websocket.create_connection, session_video.subprocess.Popen
    def connection(*args, **kwargs):
        ws = connect(*args, **kwargs)
        connections.append(ws)
        close = ws.close
        def close_once():
            closes.append(ws)
            if len(closes) == 1:
                raise secondary
            return close()
        ws.close = close_once
        def send(message):
            raise original
        ws.send = send
        return ws
    def process(*args, **kwargs):
        result = spawn(*args, **kwargs)
        processes.append(result)
        return result
    monkeypatch.setattr(websocket, 'create_connection', connection)
    monkeypatch.setattr(session_video.subprocess, 'Popen', process)
    before = set(threading.enumerate())
    try:
        with pytest.raises(RuntimeError) as raised:
            session_video.SessionVideo.browser(tmp_path, SimpleNamespace(video_fps=4,
                video_seconds=60, browser_size='320x180'), endpoint.address)
        assert raised.value is original and len(closes) == 2
        assert connections[0].sock is None and processes[0].poll() is not None
        assert not [thread for thread in threading.enumerate() if thread not in before]
        record = json.loads((tmp_path/'session-recording.json').read_text())
        assert any(str(secondary) in row for row in record['errors'])
    finally:
        for ws in connections:
            ws.shutdown()
        endpoint.close()


@pytest.mark.parametrize('mutation', ['effective_method', 'cancellation_owner', 'socket_alias'])
def test_producer_binds_actual_recorder_send_lock_owner(tmp_path, monkeypatch, mutation):
    import threading
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import producer
    from tools.viewer.session_video import RecordingSendLock, SessionVideo
    root = Path(producer.__file__).parents[2]
    monkeypatch.setattr(producer.subprocess, 'check_output', lambda command, **kwargs:
                        'frozen-owner-fixture' if 'rev-parse' in command else '')
    record = {'source_commit': 'frozen-owner-fixture', 'loaded_helpers': producer.loaded_helpers(root),
              'renderer': 'native', 'artifacts': {}}
    recorder = SessionVideo(tmp_path, 4, 10)
    recorder.done = threading.Event()
    recorder.send_lock = RecordingSendLock(threading.Lock(), recorder.done)
    recorder.ws = SimpleNamespace(lock=recorder.send_lock)
    try:
        producer.validate(root, record, recorder)
        if mutation == 'effective_method':
            recorder.send_lock.__enter__ = lambda: None
        elif mutation == 'cancellation_owner':
            recorder.send_lock.stopped = threading.Event()
        else:
            recorder.ws.lock = threading.Lock()
        with pytest.raises(RuntimeError, match='(effective method|transport owner).*differ'):
            producer.validate(root, record, recorder)
    finally:
        recorder.log.close()


@pytest.mark.parametrize('failure', [None, 'no_hello', 'wrong_hello', 'wrong_owner',
                                    'end_at_readiness', 'end_at_command', 'seat_at_command',
                                    'missing_receipt', 'framed', 'viewport', 'witness'])
def test_habitat_reconnect_requires_live_ready_input_and_retains_evidence(
        tmp_path, monkeypatch, failure):
    from tools.viewer.selfplay import reconnect_player, reconnect_to_habitat, wait_for_command_display
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    events = []
    obs = {'tick': 2200, 'agent': {'id': 0, 'zone': 100}}

    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    append({'type': 'hello', 'seat': 0, 'session_id': 'habitat-reconnect'})
    append({'type': 'view', 'obs': obs})

    class Driver(Browser):
        def __init__(self):
            self.displays = 0
        def reconnect(self):
            events.append('reconnect')
            if failure != 'no_hello':
                append({'type': 'hello', 'seat': 1 if failure == 'wrong_hello' else 0,
                        'session_id': 'habitat-reconnect'})
            obs['tick'] += 16
            if failure == 'wrong_owner':
                obs['agent']['id'] = 1
            append({'type': 'view', 'obs': obs})
        def ui(self):
            return {'displayed_tick': obs['tick'], 'displayed_zone': obs['agent']['zone'],
                    'camera': 'ego', 'ego_geometry_ready': clock[0] >= .3}
        def displayed(self, *args):
            state = UIInput.displayed(self, *args)
            self.displays += 1
            if failure == 'end_at_readiness' and self.displays == 1:
                append({'type': 'end', 'outcome': 'win'})
            return state
        def framed(self):
            assert obs['agent']['zone'] == 107
            events.append('framed')
            if failure == 'framed':
                raise RuntimeError('Follow camera failed')
        def assert_viewport(self):
            events.append('viewport')
            if failure == 'viewport':
                raise RuntimeError('Viewport failed')
        def checked_screenshot(self, path):
            assert path.name == 'reconnected.png' and obs['agent']['zone'] == 107
            assert clock[0] >= moved[0] + 2
            events.append('witness')
            if failure == 'witness':
                raise RuntimeError('Recorded witness failed')
        def check_audio_output(self, out, name=None):
            events.append('audio-before' if name else 'audio-after')
        def enable_sound(self, out):
            assert events[-1] == 'witness'
            events.append('sound')

    driver = Driver()
    moved = []
    checks = []
    def move(target):
        assert target == 107
        if failure == 'end_at_command':
            append({'type': 'end', 'outcome': 'win'})
        if failure == 'seat_at_command':
            append({'type': 'hello', 'seat': 1, 'session_id': 'habitat-reconnect'})
            obs['agent']['id'] = 1
            append({'type': 'view', 'obs': obs})
        wait_for_command_display(driver, capture, 'changing_habitat')
        assert clock[0] >= .3 and capture.latest('hello')['seat'] == 0
        assert capture.obs()['agent']['id'] == 0 and capture.latest('end') is None
        assert 'witness' not in events and 'sound' not in events
        offset = len(capture.refresh())
        events.append('move-input')
        if failure != 'missing_receipt':
            append({'type': 'result', 'tool': 'move_to', 'content': '{"status":"queued"}'})
        capture.receipt(offset, 'move_to')
        obs['agent']['zone'] = 107
        append({'type': 'view', 'obs': obs})
        moved.append(clock[0])

    if failure:
        with pytest.raises(RuntimeError):
            reconnect_to_habitat(driver, lambda **kw: reconnect_player(
                driver, capture, tmp_path, checks, True, **kw), move, 107)
        assert checks == []
        if failure in ('no_hello', 'wrong_hello', 'wrong_owner',
                       'end_at_readiness', 'end_at_command', 'seat_at_command'):
            assert 'move-input' not in events
        if failure == 'missing_receipt':
            assert clock[0] >= 15 and 'witness' not in events
    else:
        reconnect_to_habitat(driver, lambda **kw: reconnect_player(
            driver, capture, tmp_path, checks, True, **kw), move, 107)
        assert events == ['audio-before', 'reconnect', 'move-input', 'framed',
                          'viewport', 'witness', 'sound', 'audio-after']
        assert checks == ['browser sound restarts through a new gesture after reconnect',
                          'reconnect preserves selected scientist and advancing work']


@pytest.mark.parametrize('mission', ['changing_habitat', 'first_supply', 'field_emergency',
                                    'reconnect_expedition', 'research_fieldwork',
                                    'living_colony', 'conflicting_reports', 'conflicting_reports_null'])
@pytest.mark.parametrize('renderer', ['native', 'webgpu', 'webgl2'])
def test_habitat_rendered_waits_leave_other_input_schedules_unchanged(
        tmp_path, monkeypatch, mission, renderer):
    from tools.viewer.selfplay import wait_for_action_picker, wait_for_command_display
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text(json.dumps({'type': 'hello', 'seat': 0, 'session_id': 'original'}) + '\n' +
                    json.dumps({'type': 'view', 'obs': {'tick': 100, 'agent': {'id': 0, 'zone': 100}}}) + '\n')
    capture = Capture(path)
    events = []
    class Model:
        def displayed(self, tick):
            assert tick == 100
            events.append('displayed')
            clock[0] += .25
        def ui(self):
            events.append('menu-readiness')
            # Neither menu bounds alone nor invisible numbered rows suffice.
            return {'menu_bounds': [0, 0, 20, 20] if clock[0] >= .44 else None,
                    'buttons': [{'key': '1', 'enabled': True, 'bounds': [0, 0, 10, 10]}]
                    if clock[0] >= .35 else [], 'displayed_tick': 100,
                    'displayed_zone': 100, 'camera': 'scene'}
    class Web(Model, Browser):
        def __init__(self): pass
    class Local(Model, Native):
        def __init__(self): pass
    driver = Local() if renderer == 'native' else Web()
    wait_for_command_display(driver, capture, mission)
    wait_for_action_picker(driver, capture, mission)
    if renderer != 'native' and mission == 'changing_habitat':
        assert clock[0] == pytest.approx(.45) and events[0] == 'displayed'
        assert events.count('menu-readiness') == 3
    elif renderer != 'native' and mission == 'reconnect_expedition':
        assert clock[0] == pytest.approx(.5) and events == ['menu-readiness'] * 7
    else:
        assert clock[0] == 1 and events == []


def reconnect_picker_capture(tmp_path):
    path = tmp_path / 'seat.jsonl'
    path.write_text('{"type":"hello","seat":0,"session_id":"original"}\n'
                    '{"type":"view","obs":{"tick":100,"agent":{"id":0,"zone":114}}}\n')
    return Capture(path)


def reconnect_open_picker_state():
    return {'displayed_tick': 100, 'displayed_zone': 114, 'camera': 'ego',
            'ego_geometry_ready': True, 'menu_bounds': [10, 20, 120, 60],
            'buttons': [{'key': '1', 'enabled': True, 'bounds': [12, 22, 100, 30]}]}


@pytest.mark.parametrize('incomplete', [None, 'tick', 'bool_tick', 'zone', 'bool_zone',
                                      'geometry', 'camera', 'debrief', 'composer'])
def test_reconnect_input_readiness_waits_for_public_display_without_presentation_sleep(
        tmp_path, monkeypatch, incomplete):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    complete = {**reconnect_open_picker_state(), 'menu_bounds': None}
    bad = copy.deepcopy(complete)
    if incomplete == 'tick': bad['displayed_tick'] = 99
    elif incomplete == 'bool_tick': bad['displayed_tick'] = True
    elif incomplete == 'zone': bad['displayed_zone'] = 100
    elif incomplete == 'bool_zone': bad['displayed_zone'] = True
    elif incomplete == 'geometry': bad['ego_geometry_ready'] = False
    elif incomplete == 'camera': bad['camera'] = 'loading'
    elif incomplete == 'debrief': bad['debrief'] = True
    elif incomplete == 'composer': bad['composer'] = {}
    class Driver(Browser):
        def __init__(self): pass
        def ui(self): return bad if incomplete and clock[0] < .2 else complete
    proof = ReconnectInputDisplay(Driver(), capture).wait()
    assert proof.state is complete
    assert clock[0] == pytest.approx(.2 if incomplete else 0)


@pytest.mark.parametrize('change', ['seat', 'session', 'agent', 'bool_agent', 'end', 'rewind', 'zone'])
def test_reconnect_input_refuses_owner_loss_inside_last_ui_poll(tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self):
            row = ({'type': 'hello', 'seat': 1 if change == 'seat' else 0,
                    'session_id': 'foreign' if change == 'session' else 'original'}
                   if change in ('seat', 'session') else {'type': 'end'} if change == 'end'
                   else {'type': 'view', 'obs': {'tick': 99 if change == 'rewind' else 100,
                         'agent': {'id': True if change == 'bool_agent' else 1 if change == 'agent' else 0,
                                   'zone': 100 if change == 'zone' else 114}}})
            with capture.path.open('a') as stream:
                stream.write(json.dumps(row) + '\n')
            return reconnect_open_picker_state()
    with pytest.raises(RuntimeError, match='selected live scientist'):
        ReconnectInputDisplay(Driver(), capture).wait()


@pytest.mark.parametrize('rewind', ['observation', 'display'])
def test_reconnect_input_refuses_rewind_after_advancing_beyond_original_tick(
        tmp_path, monkeypatch, rewind):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): self.polls = 0
        def ui(self):
            self.polls += 1
            tick = 120 if self.polls == 1 else 110
            if rewind == 'observation':
                with capture.path.open('a') as stream:
                    stream.write(json.dumps({'type': 'view', 'obs': {'tick': tick,
                                 'agent': {'id': 0, 'zone': 114}}}) + '\n')
            return {**reconnect_open_picker_state(), 'displayed_tick': tick,
                    'ego_geometry_ready': self.polls > 1}
    with pytest.raises(RuntimeError, match='selected live scientist|tick moved backwards'):
        ReconnectInputDisplay(Driver(), capture).wait()


def test_reconnect_input_never_ready_preserves_original_fifteen_second_deadline(tmp_path, monkeypatch):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self): return {**reconnect_open_picker_state(), 'ego_geometry_ready': False}
    with pytest.raises(RuntimeError, match='No displayed reconnect input within 15 seconds'):
        ReconnectInputDisplay(Driver(), capture).wait()
    assert 15 <= clock[0] < 15.2


def reconnect_actions_state(tick=100):
    return {**reconnect_open_picker_state(), 'displayed_tick': tick, 'menu_bounds': None,
            'buttons': [{'key': 'B', 'label': 'ACTIONS', 'enabled': True,
                         'bounds': [10, 620, 100, 40]}]}


@pytest.mark.parametrize('change', [None, 'bounds', 'disappears', 'same_tick_change', 'in_place'])
def test_reconnect_actions_waits_for_same_control_across_advancing_display_ticks(
        tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    states = [reconnect_actions_state(tick) for tick in [100, 100, 101]]
    if change == 'bounds':
        states = [reconnect_actions_state(tick) for tick in [100, 101, 102]]
        for state in states[1:]: state['buttons'][0]['bounds'][0] = 20
    elif change == 'disappears':
        states = [reconnect_actions_state(tick) for tick in [100, 101, 102, 103]]
        states[1]['buttons'] = []
    elif change == 'same_tick_change':
        for state in states[1:]: state['buttons'][0]['bounds'][0] = 20
    class Driver(Browser):
        def __init__(self): self.polls = 0
        def ui(self):
            index = min(self.polls, len(states) - 1)
            self.polls += 1
            if change == 'in_place':
                state = states[0]
                state['displayed_tick'] = 99 + self.polls
                if self.polls >= 2: state['buttons'][0]['bounds'][0] = 20
                return state
            return states[index]
    driver = Driver()
    proof = ReconnectInputDisplay(driver, capture)
    button = proof.actions_button('Actions')
    assert button['key'] == 'B' and button['enabled'] is True
    assert driver.polls == (4 if change == 'disappears' else 3)
    assert clock[0] == pytest.approx(.3 if change == 'disappears' else .2)
    assert proof.displayed_tick == (103 if change == 'disappears' else 102
                                    if change in ('bounds', 'in_place') else 101)


@pytest.mark.parametrize('invalid', ['duplicate', 'wrong_label', 'disabled', 'bool_enabled',
    'missing_bounds', 'nan_bounds', 'infinite_bounds', 'bool_bounds', 'zero_bounds',
    'open_menu', 'composer', 'tick', 'bool_tick', 'zone', 'geometry', 'camera', 'debrief'])
def test_reconnect_actions_refuses_invalid_current_control_before_any_event(
        tmp_path, monkeypatch, invalid):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    state = reconnect_actions_state()
    button = state['buttons'][0]
    if invalid == 'duplicate': state['buttons'].append(copy.deepcopy(button))
    elif invalid == 'wrong_label': button['label'] = 'Orders'
    elif invalid == 'disabled': button['enabled'] = False
    elif invalid == 'bool_enabled': button['enabled'] = 1
    elif invalid == 'missing_bounds': button.pop('bounds')
    elif invalid == 'nan_bounds': button['bounds'][0] = float('nan')
    elif invalid == 'infinite_bounds': button['bounds'][0] = float('inf')
    elif invalid == 'bool_bounds': button['bounds'][0] = True
    elif invalid == 'zero_bounds': button['bounds'][2] = 0
    elif invalid == 'open_menu': state['menu_bounds'] = [0, 0, 100, 100]
    elif invalid == 'composer': state['composer'] = {}
    elif invalid == 'tick': state['displayed_tick'] = 99
    elif invalid == 'bool_tick': state['displayed_tick'] = True
    elif invalid == 'zone': state['displayed_zone'] = 100
    elif invalid == 'geometry': state['ego_geometry_ready'] = False
    elif invalid == 'camera': state['camera'] = 'loading'
    elif invalid == 'debrief': state['debrief'] = True
    class Driver(Browser):
        def __init__(self): self.events = []
        def ui(self): return state
        def call(self, method, **params): self.events.append(params)
    driver = Driver()
    with pytest.raises(RuntimeError):
        ReconnectInputDisplay(driver, reconnect_picker_capture(tmp_path)).actions_button('Actions')
    assert driver.events == []


@pytest.mark.parametrize('change', ['seat', 'session', 'agent', 'end', 'rewind', 'zone', 'display_rewind'])
def test_reconnect_actions_refuses_owner_or_tick_loss_during_last_stability_poll(
        tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): self.polls = 0
        def ui(self):
            self.polls += 1
            if self.polls == 2 and change != 'display_rewind':
                row = ({'type': 'hello', 'seat': 1 if change == 'seat' else 0,
                        'session_id': 'foreign' if change == 'session' else 'original'}
                       if change in ('seat', 'session') else {'type': 'end'} if change == 'end'
                       else {'type': 'view', 'obs': {'tick': 99 if change == 'rewind' else 100,
                             'agent': {'id': 1 if change == 'agent' else 0,
                                       'zone': 100 if change == 'zone' else 114}}})
                with capture.path.open('a') as stream: stream.write(json.dumps(row) + '\n')
            return reconnect_actions_state(110 if self.polls == 1 else 105
                                            if change == 'display_rewind' else 111)
    with pytest.raises(RuntimeError, match='selected live scientist|original site, tick'):
        ReconnectInputDisplay(Driver(), capture).actions_button('Actions')


@pytest.mark.parametrize('stalled', ['tick', 'missing', 'changing'])
def test_reconnect_actions_stability_keeps_original_fifteen_second_deadline(
        tmp_path, monkeypatch, stalled):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    class Driver(Browser):
        def __init__(self): self.polls = 0
        def ui(self):
            self.polls += 1
            state = reconnect_actions_state(100 if stalled == 'tick' else 100 + self.polls)
            if stalled == 'missing': state['buttons'] = []
            elif stalled == 'changing': state['buttons'][0]['bounds'][0] += self.polls
            return state
    with pytest.raises(RuntimeError, match='No stable displayed reconnect Actions control within 15 seconds'):
        ReconnectInputDisplay(Driver(), reconnect_picker_capture(tmp_path)).actions_button('Actions')
    assert 15 <= clock[0] < 15.2


def test_generic_actions_control_keeps_original_half_second_stability(monkeypatch):
    clock = fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self): return reconnect_actions_state()
    assert Driver().button('Actions')['key'] == 'B'
    assert clock[0] == pytest.approx(.5)


@pytest.mark.parametrize('change', ['session', 'end', 'rewind', 'zone'])
@pytest.mark.parametrize('after_event', [0, 1, 7, 8])
def test_reconnect_move_rechecks_original_owner_between_actual_key_events(
        tmp_path, monkeypatch, change, after_event):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): self.events = []
        def ui(self): return reconnect_open_picker_state()
        def call(self, method, **params):
            self.events.append(params)
            if len(self.events) == after_event + 1:
                row = ({'type': 'hello', 'seat': 0, 'session_id': 'foreign'} if change == 'session'
                       else {'type': 'end'} if change == 'end' else {'type': 'view', 'obs': {
                           'tick': 99 if change == 'rewind' else 100,
                           'agent': {'id': 0, 'zone': 100 if change == 'zone' else 114}}})
                with capture.path.open('a') as stream:
                    stream.write(json.dumps(row) + '\n')
    driver = Driver()
    proof = ReconnectInputDisplay(driver, capture).wait()
    with pytest.raises(RuntimeError, match='selected live scientist'):
        driver.move_keys(['m', '1', '0', '7', 'Enter'],
                         before_key=lambda: proof.check(driver, capture), before_event=proof.before_event)
    assert len(driver.events) == after_event + 1


@pytest.mark.parametrize('after_event', ['mouseMoved', 'mousePressed'])
def test_reconnect_picker_refuses_owner_loss_before_press_or_release(tmp_path, monkeypatch, after_event):
    from tools.viewer.selfplay import ReconnectInputDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    driver, button = reconnect_picker_driver('menu')
    driver.ui_state['displayed_zone'] = 114
    driver.ui_state['displayed_tick'] = 100
    proof = ReconnectInputDisplay(driver, capture).wait()
    events = []
    def call(method, **params):
        events.append(params['type'])
        if params['type'] == after_event:
            with capture.path.open('a') as stream:
                stream.write('{"type":"hello","seat":0,"session_id":"foreign"}\n')
    driver.call = call
    with pytest.raises(RuntimeError, match='selected live scientist'):
        driver.reconnect_picker_click(button, mission='reconnect_expedition', entry='menu', before_input=proof.owner)
    assert events == (['mouseMoved'] if after_event == 'mouseMoved' else ['mouseMoved', 'mousePressed'])


@pytest.mark.parametrize('after_event', range(9))
@pytest.mark.parametrize('change', ['tick', 'site', 'geometry', 'camera', 'debrief'])
def test_reconnect_each_key_event_refuses_new_display_loss(
        tmp_path, monkeypatch, change, after_event):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self):
            self.state, self.events = reconnect_open_picker_state(), []
        def ui(self): return self.state
        def call(self, method, **params):
            self.events.append(params)
            if len(self.events) == after_event + 1:
                self.state = {**self.state, **{'tick': {'displayed_tick': 99},
                    'site': {'displayed_zone': 100}, 'geometry': {'ego_geometry_ready': False},
                    'camera': {'camera': 'loading'}, 'debrief': {'debrief': True}}[change]}
    driver = Driver()
    proof = ReconnectInputDisplay(driver, capture).wait()
    with pytest.raises(RuntimeError, match='Reconnect input display'):
        driver.move_keys(['m', '1', '0', '7', 'Enter'], before_key=proof.owner,
                         before_event=proof.before_event)
    assert len(driver.events) == after_event + 1 and clock[0] == 0


@pytest.mark.parametrize('entry', ['menu', 'choice'])
@pytest.mark.parametrize('after_event', ['mouseMoved', 'mousePressed'])
@pytest.mark.parametrize('change', ['tick', 'site', 'geometry', 'camera', 'debrief'])
def test_reconnect_mouse_press_and_release_refuse_new_display_loss(
        tmp_path, monkeypatch, entry, after_event, change):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    driver, button = reconnect_picker_driver(entry)
    driver.ui_state.update(displayed_tick=100, displayed_zone=114)
    proof = ReconnectInputDisplay(driver, capture).wait()
    events = []
    def call(method, **params):
        events.append(params['type'])
        if params['type'] == after_event:
            driver.ui_state = {**driver.ui_state, **{'tick': {'displayed_tick': 99},
                'site': {'displayed_zone': 100}, 'geometry': {'ego_geometry_ready': False},
                'camera': {'camera': 'loading'}, 'debrief': {'debrief': True}}[change]}
    driver.call = call
    with pytest.raises(RuntimeError, match='Reconnect input display'):
        driver.reconnect_picker_click(button, mission='reconnect_expedition', entry=entry, before_input=proof.owner)
    assert events == (['mouseMoved'] if after_event == 'mouseMoved' else ['mouseMoved', 'mousePressed'])
    assert clock[0] == 0


@pytest.mark.parametrize('entry', ['menu', 'choice'])
@pytest.mark.parametrize('change', ['bounds', 'disabled', 'label', 'duplicate', 'removed', 'context'])
def test_reconnect_pointer_movement_requires_same_current_button_before_press(
        monkeypatch, entry, change):
    fake_clock(monkeypatch)
    driver, button = reconnect_picker_driver(entry)
    events = []
    def call(method, **params):
        events.append(params['type'])
        if params['type'] == 'mouseMoved':
            state = copy.deepcopy(driver.ui_state)
            current = state['buttons'][0]
            if change == 'bounds': current['bounds'][0] += 10
            elif change == 'disabled': current['enabled'] = False
            elif change == 'label': current['label'] = 'FOREIGN'
            elif change == 'duplicate': state['buttons'].append(copy.deepcopy(current))
            elif change == 'removed': state['buttons'] = []
            else: state['menu_bounds'] = [10, 20, 100, 60] if entry == 'menu' else None
            driver.ui_state = state
    driver.call = call
    with pytest.raises(RuntimeError, match='Reconnect picker'):
        driver.reconnect_picker_click(button, mission='reconnect_expedition', entry=entry)
    assert events == ['mouseMoved']


@pytest.mark.parametrize('entry', ['menu', 'choice'])
def test_reconnect_release_permits_real_menu_transition_with_complete_same_owner(
        tmp_path, monkeypatch, entry):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    driver, button = reconnect_picker_driver(entry)
    driver.ui_state.update(displayed_tick=100, displayed_zone=114)
    proof = ReconnectInputDisplay(driver, capture).wait()
    events = []
    def call(method, **params):
        events.append(params['type'])
        if params['type'] == 'mousePressed':
            driver.ui_state = {**driver.ui_state, 'menu_bounds': None if entry == 'choice' else [10, 20, 100, 60],
                               'buttons': [] if entry == 'choice' else [{'key': '1', 'label': 'gather'}]}
    driver.call = call
    driver.reconnect_picker_click(button, mission='reconnect_expedition', entry=entry, before_input=proof.owner)
    assert events == ['mouseMoved', 'mousePressed', 'mouseReleased'] and clock[0] == 0


@pytest.mark.parametrize('change', [None, 'session', 'end', 'third_zone', 'rewind'])
def test_reconnect_arrival_preserves_original_owner_and_expected_destination(
        tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import ReconnectInputDisplay
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self): return {**reconnect_open_picker_state(), 'displayed_tick': 120, 'displayed_zone': 107}
    proof = ReconnectInputDisplay(Driver(), capture, arrival_zone=107)
    if change == 'session': row = {'type': 'hello', 'seat': 0, 'session_id': 'foreign'}
    elif change == 'end': row = {'type': 'end'}
    else: row = {'type': 'view', 'obs': {'tick': 99 if change == 'rewind' else 120,
                                       'agent': {'id': 0, 'zone': 100 if change == 'third_zone' else 107}}}
    with capture.path.open('a') as stream:
        stream.write(json.dumps(row) + '\n')
    if change:
        with pytest.raises(RuntimeError, match='selected live scientist'): proof.arrive()
    else:
        assert proof.arrive() is proof
        assert proof.required_tick == 120 and proof.display_zone == 107 and clock[0] == 0


def test_reconnect_input_changes_preserve_screenshot_settle_and_duplicate_receipt_observation(
        tmp_path, monkeypatch):
    clock = fake_clock(monkeypatch)
    class Driver(UIInput):
        def ui(self): return reconnect_open_picker_state()
    Driver().displayed(100, 114)
    assert clock[0] == .25
    capture = reconnect_picker_capture(tmp_path)
    offset = len(capture.refresh())
    row = {'type': 'result', 'tool': 'build', 'turn_id': 1, 'arguments': {'structure': 'CommRelay'},
           'content': '{"status":"queued"}'}
    with capture.path.open('a') as stream:
        stream.write(json.dumps(row) + '\n')
    capture.single_receipt(offset, 'build')
    assert clock[0] == pytest.approx(.65)
    with capture.path.open('a') as stream:
        stream.write(json.dumps({**row, 'turn_id': 2}) + '\n')
    with pytest.raises(RuntimeError, match='also submitted commands'):
        capture.single_receipt(offset, 'build')


@pytest.mark.parametrize('incomplete', ['menu', 'nan_menu', 'empty_rows', 'disabled',
    'duplicate', 'unicode', 'nan_button', 'stale_tick', 'bool_tick', 'wrong_zone',
    'missing_zone', 'geometry', 'camera', 'debrief', 'composer'])
def test_reconnect_waits_for_actual_picker_instead_of_fixed_pacing(
        tmp_path, monkeypatch, incomplete):
    from tools.viewer.selfplay import wait_for_action_picker
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    bad = reconnect_open_picker_state()
    if incomplete == 'menu': bad['menu_bounds'] = None
    elif incomplete == 'nan_menu': bad['menu_bounds'][0] = float('nan')
    elif incomplete == 'empty_rows': bad['buttons'] = []
    elif incomplete == 'disabled': bad['buttons'][0]['enabled'] = False
    elif incomplete == 'duplicate': bad['buttons'].append(dict(bad['buttons'][0]))
    elif incomplete == 'unicode': bad['buttons'][0]['key'] = '\u0661'
    elif incomplete == 'nan_button': bad['buttons'][0]['bounds'][0] = float('nan')
    elif incomplete == 'stale_tick': bad['displayed_tick'] = 99
    elif incomplete == 'bool_tick': bad['displayed_tick'] = True
    elif incomplete == 'wrong_zone': bad['displayed_zone'] = 100
    elif incomplete == 'missing_zone': bad.pop('displayed_zone')
    elif incomplete == 'geometry': bad['ego_geometry_ready'] = False
    elif incomplete == 'camera': bad['camera'] = 'loading'
    elif incomplete == 'debrief': bad['debrief'] = True
    elif incomplete == 'composer': bad['composer'] = {}
    samples = []
    class Driver(Browser):
        def __init__(self): pass
        def ui(self):
            samples.append(clock[0])
            return bad if clock[0] < .2 else reconnect_open_picker_state()
    wait_for_action_picker(Driver(), capture, 'reconnect_expedition')
    assert samples == pytest.approx([0, .1, .2])
    assert clock[0] == pytest.approx(.2)


@pytest.mark.parametrize('change', ['seat', 'session', 'agent', 'bool_agent', 'end', 'rewind'])
def test_reconnect_picker_refuses_owner_loss_during_readiness(
        tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import wait_for_action_picker
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self):
            row = ({'type': 'hello', 'seat': 1 if change == 'seat' else 0,
                    'session_id': 'foreign' if change == 'session' else 'original'}
                   if change in ('seat', 'session') else {'type': 'end'}
                   if change == 'end' else {'type': 'view', 'obs': {
                       'tick': 99 if change == 'rewind' else 100,
                       'agent': {'id': True if change == 'bool_agent' else 1
                                 if change == 'agent' else 0, 'zone': 114}}})
            with capture.path.open('a') as stream:
                stream.write(json.dumps(row) + '\n')
            return reconnect_open_picker_state()
    with pytest.raises(RuntimeError, match='selected live scientist'):
        wait_for_action_picker(Driver(), capture, 'reconnect_expedition')


@pytest.mark.parametrize('change', ['seat', 'session', 'agent', 'end', 'rewind', 'zone'])
@pytest.mark.parametrize('boundary', ['button', 'menu_press', 'sound', 'screenshot',
                                     'choice_click_poll', 'pointer_move'])
def test_reconnect_picker_rechecks_owner_after_required_screenshot(
        tmp_path, monkeypatch, change, boundary):
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    events, witnesses = [], []
    class Driver(Browser):
        def __init__(self):
            from io import StringIO
            self.opened, self.witnessed, self.changed = False, False, False
            self.choice_reads = 0
            self.button_reads = 0
            self.ui_log = StringIO()
        def mutate(self, at):
            if at != boundary or self.changed:
                return
            self.changed = True
            row = ({'type': 'hello', 'seat': 1 if change == 'seat' else 0,
                    'session_id': 'foreign' if change == 'session' else 'original'}
                   if change in ('seat', 'session') else {'type': 'end'}
                   if change == 'end' else {'type': 'view', 'obs': {
                       'tick': 99 if change == 'rewind' else 100,
                       'agent': {'id': 1 if change == 'agent' else 0,
                                 'zone': 100 if change == 'zone' else 114}}})
            with capture.path.open('a') as stream:
                stream.write(json.dumps(row) + '\n')
        def displayed(self, tick): assert tick == 100
        def ui(self):
            if not self.opened and not self.witnessed:
                self.button_reads += 1
                if self.button_reads == 2:
                    self.mutate('button')
            if self.witnessed:
                self.choice_reads += 1
                if self.choice_reads == 2:
                    self.mutate('choice_click_poll')
            state = reconnect_open_picker_state()
            state['displayed_tick'] += self.button_reads
            if self.opened:
                state['buttons'][0]['label'] = '1 build comm relay'
            else:
                state['menu_bounds'] = None
                state['buttons'] = [{'key': 'B', 'label': 'ACTIONS', 'enabled': True,
                                     'bounds': [10, 620, 100, 40]}]
            return state
        def call(self, method, **params):
            assert method == 'Input.dispatchMouseEvent'
            events.append((params['type'], params['y']))
            if self.witnessed and params['type'] == 'mouseMoved':
                self.mutate('pointer_move')
            if params['type'] == 'mousePressed' and params['y'] > 600:
                self.opened = True
                self.mutate('menu_press')
            elif params['type'] == 'mousePressed':
                pytest.fail('Owner loss dispatched a world choice')
        def check_menu_sound(self):
            witnesses.append('bounds')
            self.mutate('sound')
        def checked_screenshot(self, target):
            witnesses.append(target.name)
            self.mutate('screenshot')
            self.witnessed = True
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'run')
    pick = next(node for node in run.body if isinstance(node, ast.FunctionDef) and node.name == 'pick')
    ns = dict(vars(selfplay), driver=Driver(), capture=capture, out=tmp_path,
              args=SimpleNamespace(mission='reconnect_expedition', enable_sound=True))
    exec(compile(ast.fix_missing_locations(ast.Module(body=[pick], type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)
    with pytest.raises(RuntimeError, match='selected live scientist'):
        ns['pick']('Actions', 'build comm relay', 'build')
    assert not any(kind == 'mousePressed' and y < 600 for kind, y in events)
    assert witnesses == ([] if boundary in ('button', 'menu_press')
                         else ['bounds', 'actions-menu.png'])
    assert not any(row.get('type') == 'result' for row in capture.refresh())


def test_reconnect_picker_never_appearing_keeps_original_wait_deadline(tmp_path, monkeypatch):
    from tools.viewer.selfplay import wait_for_action_picker
    clock = fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self):
            return {**reconnect_open_picker_state(), 'menu_bounds': None}
    with pytest.raises(RuntimeError, match='No displayed action picker within 15 seconds'):
        wait_for_action_picker(Driver(), capture, 'reconnect_expedition')
    assert 15 <= clock[0] < 15.2


@pytest.mark.parametrize('missing', ['bounds', 'numbered_rows'])
def test_habitat_menu_readiness_refuses_incomplete_picker(tmp_path, monkeypatch, missing):
    from tools.viewer.selfplay import wait_for_action_picker
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text('{"type":"hello","seat":0}\n'
                    '{"type":"view","obs":{"tick":100,"agent":{"id":0}}}\n')
    capture = Capture(path)
    class Driver(Browser):
        def __init__(self): pass
        def ui(self):
            return {'menu_bounds': None if missing == 'bounds' else [0, 0, 20, 20],
                    'buttons': [] if missing == 'numbered_rows' else [{'key': '1'}]}
    with pytest.raises(RuntimeError, match='No displayed action picker within 15 seconds'):
        wait_for_action_picker(Driver(), capture, 'changing_habitat')
    assert 15 <= clock[0] < 15.2


@pytest.mark.parametrize('native', [False, True])
def test_reconnect_without_pending_habitat_input_preserves_original_settle_and_sound(
        tmp_path, monkeypatch, native):
    from tools.viewer.selfplay import reconnect_player, reconnect_to_habitat
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    path.write_text('{"type":"hello","seat":0}\n'
                    '{"type":"view","obs":{"tick":10,"agent":{"id":0,"zone":100}}}\n')
    capture = Capture(path)
    events = []
    class Model:
        def __init__(self):
            from types import SimpleNamespace
            self.process = SimpleNamespace(pid=123)
            self.video = SimpleNamespace(verify_native_audio=lambda pid: events.append('native-audio'))
        def reconnect(self):
            events.append('reconnect')
            with path.open('a') as stream:
                stream.write('{"type":"hello","seat":0}\n'
                             '{"type":"view","obs":{"tick":26,"agent":{"id":0,"zone":100}}}\n')
        def focus(self): events.append('focus')
        def displayed(self, tick):
            assert clock[0] == 2 and tick == 26
            events.append('displayed')
        def framed(self): events.append('framed')
        def assert_viewport(self): events.append('viewport')
        def checked_screenshot(self, path): events.append(path.name)
        def enable_sound(self, out): events.append('sound')
        def check_audio_output(self, out, name=None):
            events.append('audio-before' if name else 'audio-after')
    class Web(Model, Browser): pass
    class Local(Model, Native): pass
    checks = []
    driver = Local() if native else Web()
    if native:
        reconnect_to_habitat(driver, lambda **kw: reconnect_player(
            driver, capture, tmp_path, checks, True, **kw),
            lambda target: events.append(('move', target)), 107)
    else:
        reconnect_player(driver, capture, tmp_path, checks, True)
    assert events == (['reconnect', 'focus', 'displayed', 'framed', 'reconnected.png', 'native-audio', ('move', 107)]
                      if native else ['audio-before', 'reconnect', 'displayed', 'framed', 'viewport',
                                      'reconnected.png', 'sound', 'audio-after'])
    assert checks[-1] == 'reconnect preserves selected scientist and advancing work'


@pytest.mark.parametrize('failure', [None, *[stage + '_' + drift
    for stage in ('before_open', 'displayed', 'button', 'picker', 'witness', 'choose', 'paging')
    for drift in ('end', 'seat', 'owner')], 'missing_bounds', 'missing_numbers',
    'missing_receipt', 'refused_receipt', 'disabled', 'ambiguous'])
def test_actual_habitat_pick_refuses_observed_owner_or_end_before_real_choice(
        tmp_path, monkeypatch, failure):
    """Run the actual nested pick with inherited button/display/choice behavior."""
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    obs = {'tick': 100, 'agent': {'id': 0, 'zone': 100}}
    events = []
    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    append({'type': 'hello', 'seat': 0})
    append({'type': 'view', 'obs': obs})
    injected = []
    def drift(stage):
        if failure and failure.startswith(stage + '_') and not injected:
            injected.append(stage)
            if failure.endswith('_end'):
                append({'type': 'end', 'outcome': 'win'})
            elif failure.endswith('_seat'):
                append({'type': 'hello', 'seat': 1})
                if stage != 'before_open':
                    obs['agent']['id'] = 1
                append({'type': 'view', 'obs': obs})
            else:
                obs['agent']['id'] = 1
                append({'type': 'view', 'obs': obs})
    drift('before_open')

    class Driver(Browser):
        def __init__(self):
            self.opened = None
            self.witness = False
            self.page = 0
        def displayed(self, *args):
            value = UIInput.displayed(self, *args)
            drift('displayed')
            return value
        def button(self, label):
            value = UIInput.button(self, label)
            drift('button')
            return value
        def ui(self):
            state = {'camera': 'ego', 'ego_geometry_ready': True, 'displayed_tick': 100,
                     'buttons': [{'key': 'a', 'label': 'Actions', 'enabled': True,
                                  'bounds': [0, 0, 20, 20]}]}
            if self.opened is not None:
                elapsed = clock[0] - self.opened
                if elapsed >= .2:
                    drift('picker')
                if self.witness:
                    drift('choose' if not self.page else 'paging')
                if elapsed >= .39 and failure != 'missing_bounds':
                    state['menu_bounds'] = [0, 0, 20, 20]
                if elapsed >= .29 and failure != 'missing_numbers':
                    paging = failure and failure.startswith('paging_') and not self.page
                    state['buttons'].append({'key': '9' if paging else '1',
                        'label': 'More actions' if paging else 'deposit Fuel rod',
                        'enabled': failure != 'disabled', 'bounds': [0, 0, 20, 20]})
                    if failure == 'ambiguous':
                        state['buttons'].append(dict(state['buttons'][-1], key='2'))
            return state
        def press(self, button):
            events.append(button['key'])
            if button['key'] == 'a':
                self.opened = clock[0]
            elif button['key'] == '9':
                self.page += 1
            elif failure != 'missing_receipt':
                append({'type': 'result', 'tool': 'deposit', 'turn_id': 1,
                        'arguments': {}, 'content': json.dumps({
                            'status': 'refused' if failure == 'refused_receipt' else 'queued'})})
        def checked_screenshot(self, target):
            assert target.name == 'actions-menu.png'
            events.append('witness')
            self.witness = True
            drift('witness')

    # The nested production body is the test subject, including its guard
    # placement. The OS click and journal producer alone are fixtures.
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'run')
    pick = next(node for node in run.body if isinstance(node, ast.FunctionDef) and node.name == 'pick')
    namespace = dict(vars(selfplay), driver=Driver(), capture=capture,
                     args=SimpleNamespace(mission='changing_habitat', enable_sound=False), out=tmp_path)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[pick], type_ignores=[])),
                 str(selfplay.__file__), 'exec'), namespace)
    if failure:
        with pytest.raises(RuntimeError):
            namespace['pick']('Actions', ('deposit', 'Fuel rod'), 'deposit')
        if failure not in ('missing_receipt', 'refused_receipt'):
            assert '1' not in events and '2' not in events
        if failure.startswith(('before_open_', 'displayed_', 'button_')):
            assert events == []
    else:
        receipt = namespace['pick']('Actions', ('deposit', 'Fuel rod'), 'deposit')
        assert receipt['tool'] == 'deposit'
        assert events == ['a', 'witness', '1']
        assert clock[0] >= 1.5


@pytest.mark.parametrize('certificate', [None, {}, 'malformed',
                                         {'input_frames': 1, 'output_frames': 1}])
def test_native_acquisition_refuses_malformed_certificate(tmp_path, monkeypatch, certificate):
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        recorder.segments[0].update(start=0, end=1, source_timing=certificate)
        with pytest.raises(RuntimeError, match='native acquisition'):
            recorder.native_finish(1)
        assert not (tmp_path / 'session-aligned-0.mp4').exists()
    finally:
        recorder.log.close()


def test_native_acquisition_binds_certificate_to_selected_video(tmp_path, monkeypatch):
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        assert recorder.segments[0]['source_timing']['output_frames'] == 30
        other = tmp_path / 'other.mp4'
        _session_audio_ffmpeg(['-f', 'lavfi', '-i', 'color=blue:s=320x180:r=30:d=0.8',
                              '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(other)])
        recorder.segments[0].update(path=str(other), start=0, end=1)
        with pytest.raises(RuntimeError, match='native acquisition'):
            recorder.native_finish(1)
        assert not (tmp_path / 'session-aligned-0.mp4').exists()
    finally:
        recorder.log.close()


def test_native_acquisition_refuses_extra_malformed_source_frame(tmp_path, monkeypatch):
    from tools.viewer.session_video import native_acquisition_timing
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        log = (tmp_path / 'session-video.log').read_text()
        log += '\n[showinfo@source_0 @ 0x123] n: 27 pts: N/A pts_time:N/A'
        with pytest.raises(RuntimeError, match='native acquisition'):
            native_acquisition_timing(log, '0', 30)
    finally:
        recorder.log.close()


@pytest.mark.parametrize('key,value', [
    ('input_frames', True), ('input_frames', 0), ('duplicated_frames', -1),
    ('dropped_frames', 31), ('input_time_base', '0/30'), ('input_time_base', 'invalid'),
    ('max_input_gap_seconds', float('nan')), ('max_input_gap_seconds', -.1),
    ('max_input_gap_seconds', .3), ('max_input_gap_limit_seconds', 1),
    ('hold_drop_frame_limit', True), ('hold_drop_frame_limit', 60),
])
def test_native_acquisition_refuses_invalid_certificate_bounds(tmp_path, monkeypatch, key, value):
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        recorder.segments[0].update(start=0, end=1)
        recorder.segments[0]['source_timing'][key] = value
        with pytest.raises(RuntimeError, match='native acquisition'):
            recorder.native_finish(1)
        assert not (tmp_path / 'session-aligned-0.mp4').exists()
    finally:
        recorder.log.close()


def test_native_acquisition_composes_valid_bound_certificate(tmp_path, monkeypatch):
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        recorder.segments[0].update(start=0, end=1.1)
        recorder.witnesses = [{'path': 'scene.png', 'elapsed': .5, 'field': True}]
        recorder.native_finish(1.1)
        assert recorder.native_composition[0]['source_frames'] == 30
        assert recorder.native_composition[0]['held_tail_frames'] == 3
        assert recorder.witnesses == [{'path': 'scene.png', 'elapsed': .5, 'field': True}]
        assert recorder.video.exists()
    finally:
        recorder.log.close()


def test_timed_out_native_module_acquisition_discovers_and_unloads_only_its_owned_sink(tmp_path, monkeypatch):
    import subprocess
    from types import SimpleNamespace
    from tools.viewer.session_video import SessionVideo
    original = subprocess.TimeoutExpired('owned pactl acquisition', 10)
    sink = None
    unloaded = []
    def output(command, **kwargs):
        nonlocal sink
        if command[1] == 'load-module':
            assert kwargs['timeout'] == 10
            sink = command[-1].split('=', 1)[1]
            raise original
        assert command == ['pactl', '--format=json', 'list', 'modules']
        assert kwargs['timeout'] == 5
        return json.dumps([
            {'index': 90, 'name': 'module-null-sink', 'argument': 'sink_name=unrelated_user_sink'},
            {'index': 89, 'name': 'module-null-sink', 'argument': None},
            {'index': 88, 'name': 'module-null-sink', 'argument': 'invalid="'},
            {'index': 87, 'name': 'module-null-sink', 'argument': f'sink_properties="description=other sink_name={sink}"'},
            {'index': 91, 'name': 'module-null-sink', 'argument': f'sink_name={sink}'},
        ])
    def unload(command, **kwargs):
        assert kwargs['timeout'] == 10
        unloaded.append(command)
    monkeypatch.setattr('tools.viewer.session_video.subprocess.check_output', output)
    monkeypatch.setattr('tools.viewer.session_video.subprocess.run', unload)
    with pytest.raises(subprocess.TimeoutExpired) as raised:
        SessionVideo.native(tmp_path, SimpleNamespace(video_fps=4, video_seconds=10, enable_sound=True), {})
    assert raised.value is original
    assert unloaded == [['pactl', 'unload-module', '91']]
    assert json.loads((tmp_path/'session-recording.json').read_text())['errors']


def test_native_audio_route_command_has_a_bound_before_its_poll_deadline(tmp_path, monkeypatch):
    import subprocess
    from tools.viewer.session_video import SessionVideo
    recorder = SessionVideo(tmp_path, 4, 10)
    recorder.audio_process, recorder.sink = object(), 'owned'
    original = subprocess.TimeoutExpired('pactl route', 5)
    def output(command, **kwargs):
        assert kwargs['timeout'] == 5
        raise original
    monkeypatch.setattr('tools.viewer.session_video.subprocess.check_output', output)
    try:
        with pytest.raises(subprocess.TimeoutExpired) as raised:
            recorder.verify_native_audio(123)
        assert raised.value is original
    finally:
        recorder.log.close()


@pytest.mark.parametrize('helper', ['session_video', 'cleanup', 'native_input', 'web_check', 'producer', 'cdp', 'presentation_input', None])
def test_capture_ordinary_cached_helper_rejected_and_current_cpu_finish(tmp_path, helper):
    """Use normal imports before/after a committed checkout update, no cache injection."""
    import os
    from pathlib import Path
    import subprocess
    import sys
    from tools.viewer import producer
    root, out = tmp_path/'checkout', tmp_path/'run'
    runner = root/'tools/viewer'
    runner.mkdir(parents=True)
    out.mkdir()
    source = Path(producer.__file__).parent
    names = (*producer.RUNNER_FILES, 'producer.py', 'profile_native.py')
    for name in names:
        (runner/name).write_bytes((source/name).read_bytes())
    script = tmp_path/'ordinary.py'
    script.write_text(r"""
import importlib, json, os
from pathlib import Path
import subprocess, sys, time
from types import SimpleNamespace
root, out, source, helper = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
runner = root/'tools/viewer'
def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True, stderr=subprocess.STDOUT).strip()
def commit(message):
    git('add', 'tools')
    git('-c', 'user.name=Capture Test', '-c', 'user.email=capture-test@example.org', 'commit', '-m', message)
git('init')
sys.path.insert(0, str(root))
if helper != 'current':
    old = runner/(helper+'.py')
    additions = {
        'session_video': '\ndef hold_count(elapsed, fps, written): return 0\n',
        'cleanup': '\ndef bounded(action, seconds): return action()\n',
        'native_input': '\nclass MutterInput: pass\n',
        'web_check': '\ndef free_port(): return 1\n',
        'producer': '\ndef begin(*args): return {"status": "completed"}\n',
        'cdp': '\nclass Connection: pass\n',
        'presentation_input': '\ndef stage(*args): return {}\n',
    }
    old.write_text(old.read_text()+additions[helper])
    commit('Earlier callable source')
    importlib.import_module('tools.viewer.'+helper)
    old.write_bytes((source/(helper+'.py')).read_bytes())
commit('Current frozen source')
assert not git('diff', '--name-only', 'HEAD')
from tools.viewer import selfplay, producer
if helper != 'current':
    try:
        selfplay.run(SimpleNamespace(record_video=True, out=out/'never-created'))
    except RuntimeError as error:
        assert 'Loaded' in str(error) and 'differs' in str(error), str(error)
        assert not (out/'never-created').exists()
        print(json.dumps({'status':'rejected', 'helper':helper, 'error':str(error), 'resources_started':False}))
    else:
        raise AssertionError('Cached helper was accepted')
else:
    assert selfplay.capture_sources() is producer
    for name in ('sim', 'bridge', 'viewer'):
        (out/name).write_bytes(('declared-only '+name).encode())
    os.environ['THAW_SIM_BINARY']=str(out/'sim')
    args=SimpleNamespace(renderer='native', mission='synthetic-cpu', bridge_binary=out/'bridge', viewer_binary=out/'viewer')
    record=producer.begin(root,out,args,selfplay.LOADED_RUNNER_SHA256)
    scene=out/'synthetic-scene.mp4'
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-f','lavfi','-i','testsrc2=s=320x180:r=4',
                    '-t','1','-c:v','libx264','-pix_fmt','yuv420p',str(scene)],check=True,timeout=10)
    from tools.viewer.session_video import SessionVideo
    video=SessionVideo(out,4,10)
    video.started=time.time()-1
    video.segments=[{'path':str(scene),'start':0,'end':1}]
    video.process=video.audio_process=video.audio_module=None
    video.witnesses=[{'path':'synthetic-ready','elapsed':.5,'field':False}]
    video.finish()
    producer.finish(root,out,record,False,video)
    assert video.finished and record['status']=='completed'
    assert set(record['loaded_helpers'])=={'selfplay.py','session_video.py','cleanup.py','native_input.py','web_check.py','cdp.py','presentation_input.py','producer.py'}
    print(json.dumps({'status':'completed','helper':'current','decoded_cpu_scene':True}))
""")
    result = subprocess.run([sys.executable, str(script), str(root), str(out), str(source), helper or 'current'],
                            cwd=tmp_path, env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},
                            text=True, capture_output=True, timeout=20)
    assert result.returncode == 0, result.stdout+result.stderr
    record = json.loads(result.stdout.splitlines()[-1])
    assert record['status'] == ('rejected' if helper else 'completed')


@pytest.mark.parametrize('alias', ['recorder_teardown', 'recorder_finish', 'launcher_teardown'])
def test_capture_rejects_retained_imported_cleanup_alias(tmp_path, monkeypatch, alias):
    from tools.viewer import selfplay, session_video
    if alias == 'recorder_teardown':
        monkeypatch.setattr(session_video, 'Teardown', type('EarlierTeardown', (), {}))
    elif alias == 'recorder_finish':
        monkeypatch.setattr(session_video, 'finish_process', lambda process: None)
    else:
        monkeypatch.setattr(selfplay, 'Teardown', type('EarlierTeardown', (), {}))
    with pytest.raises(RuntimeError, match='alias.*differ'):
        selfplay.capture_sources()


@pytest.mark.parametrize('helper', ['session_video', 'cleanup', 'native_input', 'web_check', 'producer', 'cdp', 'presentation_input'])
def test_capture_finish_cannot_complete_after_loaded_helper_identity_changes(tmp_path, monkeypatch, helper):
    import importlib
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import producer, selfplay
    root = Path(producer.__file__).parents[2]
    for name in ('sim', 'bridge', 'viewer'):
        (tmp_path/name).write_bytes(('declared '+name).encode())
    monkeypatch.setenv('THAW_SIM_BINARY', str(tmp_path/'sim'))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'frozen-fixture' if 'rev-parse' in command else '')
    record = producer.begin(root, tmp_path, SimpleNamespace(renderer='native',mission='fixture',
                            bridge_binary=tmp_path/'bridge',viewer_binary=tmp_path/'viewer'),selfplay.LOADED_RUNNER_SHA256)
    module = importlib.import_module('tools.viewer.'+helper)
    monkeypatch.setattr(module, 'LOADED_SOURCE_SHA256', 'different-loaded-source')
    with pytest.raises(RuntimeError, match='Loaded capture helper differs'):
        producer.finish(root,tmp_path,record,False)
    failed = json.loads((tmp_path/'producer.json').read_text())
    assert failed['status']=='failed' and failed['errors']


@pytest.mark.parametrize('state', ['missing', 'unfinished', 'retained_alias'])
def test_capture_completion_requires_actual_current_finished_recorder(tmp_path, monkeypatch, state):
    import importlib
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import producer, selfplay, session_video
    root = Path(producer.__file__).parents[2]
    for name in ('sim', 'bridge', 'viewer'):
        (tmp_path/name).write_bytes(('declared '+name).encode())
    monkeypatch.setenv('THAW_SIM_BINARY', str(tmp_path/'sim'))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'frozen-fixture' if 'rev-parse' in command else '')
    record = producer.begin(root,tmp_path,SimpleNamespace(renderer='native',mission='fixture',
                            bridge_binary=tmp_path/'bridge',viewer_binary=tmp_path/'viewer'),selfplay.LOADED_RUNNER_SHA256)
    recorder = None
    if state != 'missing':
        recorder = session_video.SessionVideo(tmp_path,4,10)
    if state == 'retained_alias':
        # Ordinary reload leaves this actual older class instance and its
        # method implementations alive, even though the module is now current.
        recorder.finished = True
        importlib.reload(session_video)
    with pytest.raises(RuntimeError, match='bound.*recorder|recorder implementation differs'):
        producer.finish(root,tmp_path,record,False,recorder)
    failed = json.loads((tmp_path/'producer.json').read_text())
    assert failed['status']=='failed' and failed['errors']


@pytest.mark.parametrize('mutation', ['body', 'keyword_default', 'positional_default'])
def test_capture_rejects_real_stale_bytecode_even_when_module_reads_current_source(tmp_path, mutation):
    """A real timestamp cache must not turn a current file hash into old code."""
    import os
    from pathlib import Path
    import subprocess
    import sys
    from tools.viewer import producer
    root = tmp_path/'checkout'
    runner = root/'tools/viewer'
    runner.mkdir(parents=True)
    source = Path(producer.__file__).parent
    for name in (*producer.RUNNER_FILES,'producer.py','profile_native.py'):
        (runner/name).write_bytes((source/name).read_bytes())
    script = tmp_path/'cached-bytecode.py'
    script.write_text(r"""
import hashlib, json, os, py_compile
from pathlib import Path
import sys
root=Path(sys.argv[1]); mutation=sys.argv[2]
path=root/'tools/viewer'/('session_video.py' if mutation=='body' else 'cleanup.py')
current=path.read_text()
old=(current.replace('int(elapsed * fps)', 'int(elapsed * 0.0)', 1) if mutation=='body' else
     current.replace('interrupt=False', 'interrupt=True ', 1) if mutation=='keyword_default' else
     current.replace('errors=None, first=None', 'errors=True, first=None', 1))
assert len(current)==len(old) and old!=current
path.write_text(old)
metadata=path.stat()
py_compile.compile(str(path),doraise=True)
path.write_text(current)
os.utime(path,ns=(metadata.st_atime_ns,metadata.st_mtime_ns))
sys.path.insert(0,str(root))
from tools.viewer import session_video,selfplay,cleanup
helper=session_video if mutation=='body' else cleanup
assert helper.LOADED_SOURCE_SHA256==hashlib.sha256(path.read_bytes()).hexdigest()
if mutation=='body': assert session_video.hold_count(1,10,0)==1
elif mutation=='keyword_default': assert cleanup.finish_process.__kwdefaults__['interrupt'] is True
else: assert cleanup.Teardown.__init__.__defaults__==(True,None)
try:
    selfplay.capture_sources()
except RuntimeError as error:
    expected=('Loaded capture callable differs: session_video.py:hold_count' if mutation=='body' else
              'Loaded capture defaults differ: cleanup.py:'+('finish_process' if mutation=='keyword_default' else '__init__'))
    assert expected in str(error), str(error)
    print(json.dumps({'status':'rejected','error':str(error),'current_file_hash_but_old_callable':True}))
else:
    raise AssertionError('Old bytecode was accepted as current source')
""")
    result=subprocess.run([sys.executable,str(script),str(root),mutation],cwd=tmp_path,
                          env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},text=True,capture_output=True,timeout=10)
    assert result.returncode==0,result.stdout+result.stderr
    assert json.loads(result.stdout.splitlines()[-1])['status']=='rejected'


@pytest.mark.parametrize('method', ['finish', 'finalize', 'native_finish', 'cleanup_recording', 'other_receiver'])
def test_capture_completion_rejects_effective_retained_recorder_method(tmp_path, monkeypatch, method):
    import importlib
    from pathlib import Path
    from types import SimpleNamespace, MethodType
    from tools.viewer import producer, selfplay, session_video
    root = Path(producer.__file__).parents[2]
    for name in ('sim', 'bridge', 'viewer'):
        (tmp_path/name).write_bytes(('declared '+name).encode())
    monkeypatch.setenv('THAW_SIM_BINARY', str(tmp_path/'sim'))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'frozen-fixture' if 'rev-parse' in command else '')
    name = 'finish' if method=='other_receiver' else method
    retained = getattr(session_video.SessionVideo,name)
    importlib.reload(session_video)
    record = producer.begin(root,tmp_path,SimpleNamespace(renderer='native',mission='fixture',
                            bridge_binary=tmp_path/'bridge',viewer_binary=tmp_path/'viewer'),selfplay.LOADED_RUNNER_SHA256)
    video=session_video.SessionVideo(tmp_path,4,10)
    video.finished=True
    other=None
    try:
        if method=='other_receiver':
            other=session_video.SessionVideo(tmp_path,4,10)
            video.finish=other.finish
        else:
            setattr(video,name,MethodType(retained,video))
        with pytest.raises(RuntimeError,match='Loaded recorder effective method differs'):
            producer.finish(root,tmp_path,record,False,video)
        failed=json.loads((tmp_path/'producer.json').read_text())
        assert failed['status']=='failed' and failed['errors']
    finally:
        video.log.close()
        if other: other.log.close()


@pytest.mark.parametrize('realm, old_binding', [('imported', False), ('script', False), ('script', True)])
def test_browser_source_binding_uses_actual_launcher_entry_realm(tmp_path, realm, old_binding):
    """Execute the unchanged CLI source through main's call boundary, without a GPU.

    The owners are unstarted source-class instances. Live CDP/recorder controls
    remain in test_cdp.py; this checks module identity and capture validation.
    """
    import os
    from pathlib import Path
    import subprocess
    import sys
    from tools.viewer import producer
    root, support, out = tmp_path/'checkout', tmp_path/'support', tmp_path/'run'
    runner = root/'tools/viewer'
    runner.mkdir(parents=True)
    support.mkdir()
    out.mkdir()
    source = Path(producer.__file__).parent
    for name in (*producer.RUNNER_FILES, 'producer.py', 'profile_native.py'):
        (runner/name).write_bytes((source/name).read_bytes())
    if old_binding:
        path = runner/'producer.py'
        current = path.read_text()
        selector = "    from tools.viewer import cdp\n    selfplay = loaded_helper(Path(__file__).resolve().parents[2] if root is None else root, 'selfplay.py')"
        assert selector in current
        path.write_text(current.replace(selector, '    from tools.viewer import selfplay, cdp', 1))
    subprocess.run(['git', 'init', '-q', str(root)], check=True, timeout=5)
    subprocess.run(['git', 'add', 'tools'], cwd=root, check=True, timeout=5)
    subprocess.run(['git', '-c', 'user.name=Capture Test', '-c', 'user.email=capture-test@example.org',
                    'commit', '-qm', 'Frozen launcher source'], cwd=root, check=True, timeout=5)
    (support/'binding_control.py').write_text(r"""
import importlib, json, os
from pathlib import Path
import sys, types
from types import SimpleNamespace

def check(launcher):
    from tools.viewer import producer, cdp
    root, out = Path(os.environ['BINDING_ROOT']), Path(os.environ['BINDING_OUT'])
    assert launcher.__name__ == ('__main__' if os.environ['BINDING_REALM']=='script' else 'tools.viewer.selfplay')
    assert launcher.capture_sources() is producer
    assert producer.loaded_helpers(root)['selfplay.py']['origin']==str(root/'tools/viewer/selfplay.py')
    for name in ('sim', 'bridge'):
        (out/name).write_bytes(('declared-only '+name).encode())
    dist=out/'dist'; dist.mkdir(); (dist/'index.html').write_text('source-binding fixture')
    os.environ['THAW_SIM_BINARY']=str(out/'sim')
    record=producer.begin(root,out,SimpleNamespace(renderer='webgpu',mission='module-identity-only',
                          bridge_binary=out/'bridge',web_dist=dist),launcher.LOADED_RUNNER_SHA256)
    def owner(kind=launcher.Browser):
        driver=object.__new__(kind)
        driver.cdp=object.__new__(cdp.Connection)
        driver.public_logs=object.__new__(cdp.PublicLogs)
        driver.cdp.event_handler=driver.event
        return driver
    driver=owner()
    if os.environ['BINDING_OLD']=='1':
        try: producer.validate(root,record,driver=driver)
        except RuntimeError as error:
            assert str(error)=='Loaded browser driver differs from the bound helper', str(error)
            print(json.dumps({'status':'original-binding-rejected-script','error':str(error)}))
            return
        raise AssertionError('Original binding accepted the script driver')
    producer.validate(root,record,driver=driver)
    checked=[]
    def rejected(label, candidate, expected):
        try: producer.validate(root,record,driver=candidate)
        except RuntimeError as error:
            assert expected in str(error), (label,str(error))
            checked.append(label)
        else: raise AssertionError('Accepted '+label)
    rejected('subclass',owner(type('Subclass',(launcher.Browser,),{})),'browser driver differs')
    foreign=types.ModuleType('__main__'); foreign.__file__=str(out/'foreign.py')
    foreign.Browser=type('Browser',(),{'event':lambda self,row:None})
    rejected('foreign class',owner(foreign.Browser),'browser driver differs')
    for label, target, name in [('driver method','driver','call'), ('inherited method','driver','ui'),
                                ('reader method','cdp','call'), ('log method','public_logs','close')]:
        candidate=owner(); setattr(candidate if target=='driver' else getattr(candidate,target),name,lambda *args:None)
        rejected(label,candidate,'effective method differs')
    candidate=owner(); candidate.cdp.event_handler=lambda row:None
    rejected('reader callback',candidate,'reader callback differs')
    candidate=owner(); candidate.cdp.event_handler=owner().event
    rejected('callback receiver',candidate,'reader callback differs')
    canonical=importlib.import_module('tools.viewer.selfplay')
    if launcher is not canonical:
        assert launcher.Browser is not canonical.Browser
        rejected('duplicate imported class',owner(canonical.Browser),'browser driver differs')
    else:
        original_main=sys.modules['__main__']; sys.modules['__main__']=foreign
        try:
            producer.validate(root,record,driver=driver)
            rejected('foreign main driver',owner(foreign.Browser),'browser driver differs')
        finally: sys.modules['__main__']=original_main
    foreign.__file__=launcher.__file__
    foreign.LOADED_RUNNER_SHA256=launcher.LOADED_RUNNER_SHA256
    original_main=sys.modules['__main__']; sys.modules['__main__']=foreign
    try: rejected('foreign main source claim',driver,'Loaded capture callable differs')
    finally: sys.modules['__main__']=original_main
    for name, value, expected in [('AUDIO_OUTPUT_PROBE','stale','Loaded capture setting differs'),
                                  ('Teardown',type('EarlierTeardown',(),{}),'cleanup alias differs'),
                                  ('LOADED_RUNNER_SHA256','old source','Loaded capture helper differs')]:
        original=getattr(launcher,name); setattr(launcher,name,value)
        try: rejected(name,driver,expected)
        finally: setattr(launcher,name,original)
    original=launcher.Browser.event; launcher.Browser.event=lambda self,row:None
    try: rejected('old callable',driver,'Loaded capture callable differs')
    finally: launcher.Browser.event=original
    producer.validate(root,record,driver=driver)
    assert record['status']=='started'  # No movie or game completion is claimed.
    print(json.dumps({'status':'validated','realm':launcher.__name__,'rejected':checked,'resources_started':False}))
""")
    (support/'sitecustomize.py').write_text(r"""
import os, sys
if os.environ.get('BINDING_REALM')=='script':
    def trace(frame,event,arg):
        if event=='call' and frame.f_code.co_name=='main' and frame.f_code.co_filename==os.environ['BINDING_ENTRY']:
            sys.settrace(None)
            import binding_control
            binding_control.check(sys.modules['__main__'])
            raise SystemExit(0)
        return trace
    sys.settrace(trace)
""")
    entry = str(runner/'selfplay.py')
    command = ([sys.executable, entry, '--help'] if realm == 'script' else
               [sys.executable, '-c', 'import binding_control; from tools.viewer import selfplay; binding_control.check(selfplay)'])
    result = subprocess.run(command, cwd=root, env={**os.environ, 'PYTHONDONTWRITEBYTECODE':'1',
                            'PYTHONPATH':os.pathsep.join([str(support),str(root)]),
                            'BINDING_ROOT':str(root), 'BINDING_OUT':str(out), 'BINDING_ENTRY':entry,
                            'BINDING_REALM':realm, 'BINDING_OLD':str(int(old_binding))},
                            # A hang guard only: on a loaded CI runner the
                            # fourteen validations have taken over 15 s.
                            text=True, capture_output=True, timeout=120)
    assert result.returncode == 0, result.stdout+result.stderr
    evidence = json.loads(result.stdout.splitlines()[-1])
    assert evidence['status'] == ('original-binding-rejected-script' if old_binding else 'validated')
    if not old_binding:
        assert evidence['resources_started'] is False
        assert len(evidence['rejected']) == 14


def crew_demo_observation(owner=0):
    """Actual published offer shapes from the retained successful supply seat."""
    return {'tick': 10, 'agent': {'id': owner, 'zone': 100, 'inventory': [
        {'slot': 0, 'item': 'GeothermalOre', 'quantity': 4},
        {'slot': 1, 'item': None, 'quantity': 0}]},
        'available_actions': {'can_move': True,
            'can_gather': [{'node_id': 130, 'resource_type': 'GeothermalOre',
                            'estimated_quantity': 30.0, 'estimated_quality': 1.0}],
            'can_process': [{'station_id': 0, 'position': {'x': 0.0, 'y': 0.0},
                            'open_slots': 4, 'processable_inventory_slots': [0]}],
            'can_deposit': [{'target_id': 0, 'target_type': 'outpost',
                            'accepts': ['HeatCell', 'FuelRod', 'FilterCompound'],
                            'depositable_inventory_slots': [1]}]},
        'world': [{'zone_id': 100, 'resources': []},
                  {'zone_id': 114, 'resources': [{'node_id': 130, 'type': 'GeothermalOre',
                                                'accessible': True, 'quantity': 30.0}]},
                  {'zone_id': 128, 'resources': [{'node_id': 132, 'type': 'CryoCrystal',
                                                'accessible': True, 'quantity': 30.0}]}],
        'scenario_item_progress': [{'item': item, 'required': 1, 'delivered': 0}
                                   for item in ['HeatCell', 'FuelRod', 'FilterCompound']]}


class CrewDemoPublicCapture:
    def __init__(self):
        self.state = crew_demo_observation()
        self.hello = {'session_id': 'public-demo', 'seat': 0,
                      'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}}

    def obs(self):
        return self.state

    def latest(self, kind):
        assert kind == 'hello'
        return self.hello


def crew_demo_queued(tool='process', arguments=None, owner=0):
    arguments = arguments or {'station': 0, 'input_slot': 0}
    return {'type': 'result', 'tool': tool, 'arguments': arguments, 'turn_id': 161,
            'content': json.dumps({'status': 'queued', 'command_id': '161', 'received_tick': 715,
                'request': {'scientist': owner, 'tool': tool, 'arguments': arguments}})}


def test_crew_demo_uses_actual_published_process_and_deposit_slots():
    from tools.viewer.crew_demo import UICommands
    capture = CrewDemoPublicCapture()
    controls = UICommands(None, capture, lambda *_: None)
    calls = []
    def pick(label, tool, arguments):
        calls.append((label, tool, arguments))
        if tool == 'gather':
            capture.state['agent']['inventory'][0]['quantity'] += 4
        elif tool == 'process':
            capture.state['agent']['inventory'][1] = {'slot': 1, 'item': 'HeatCell', 'quantity': 4}
    controls.pick = pick
    controls.wait = lambda predicate, _: predicate() or pytest.fail('completion not observed')
    controls.gather('GeothermalOre')
    controls.process_heat()
    controls.deposit_heat()
    assert [(tool, args) for _, tool, args in calls] == [
        ('gather', {'resource_node': 130}), ('process', {'station': 0, 'input_slot': 0}),
        ('deposit', {'slot': 1, 'target': 0})]
    capture.state['available_actions']['can_process'][0]['processable_inventory_slots'] = []
    with pytest.raises(RuntimeError, match='currently offered'):
        controls.process_heat()
    capture.state['available_actions']['can_deposit'][0]['depositable_inventory_slots'] = []
    with pytest.raises(RuntimeError, match='currently offered'):
        controls.deposit_heat()
    assert len(calls) == 3


@pytest.mark.parametrize('change', ['foreign-owner', 'new-session', 'single-grant'])
def test_crew_demo_refuses_foreign_stale_or_ungranted_observations(change):
    from tools.viewer.crew_demo import UICommands
    capture = CrewDemoPublicCapture()
    controls = UICommands(None, capture, lambda *_: None)
    if change == 'foreign-owner':
        capture.state['agent']['id'] = 3
    elif change == 'new-session':
        capture.hello['session_id'] = 'replacement'
    else:
        capture.hello['controller']['scientists'] = [0]
    with pytest.raises(RuntimeError):
        controls.obs()


@pytest.mark.parametrize('change', ['wrong-owner', 'wrong-tool', 'different-slot', 'bool-slot', 'float-slot', 'rejected', 'missing-request'])
def test_crew_demo_requires_exact_actual_queued_command_receipt(change):
    from tools.viewer.crew_demo import check_receipt
    row = crew_demo_queued()
    assert check_receipt(row, 'process', {'station': 0, 'input_slot': 0}, 0) == 715
    body = json.loads(row['content'])
    if change == 'wrong-owner':
        body['request']['scientist'] = 3
    elif change == 'wrong-tool':
        row['tool'] = 'gather'
    elif change in ('different-slot', 'bool-slot', 'float-slot'):
        row['arguments']['input_slot'] = {'different-slot': 1, 'bool-slot': False, 'float-slot': 0.0}[change]
    elif change == 'rejected':
        body['status'] = 'rejected'
    else:
        del body['request']
    row['content'] = json.dumps(body)
    with pytest.raises(RuntimeError, match='does not match'):
        check_receipt(row, 'process', {'station': 0, 'input_slot': 0}, 0)


def test_crew_demo_refuses_hidden_field_and_missing_gather_before_input():
    from tools.viewer.crew_demo import UICommands, field_site
    capture = CrewDemoPublicCapture()
    controls = UICommands(None, capture, lambda *_: None)
    with pytest.raises(RuntimeError, match='public world'):
        controls.begin_move(999)
    capture.state['available_actions']['can_move'] = False
    with pytest.raises(RuntimeError, match='unavailable'):
        controls.begin_move(114)
    capture.state['world'][1]['resources'][0]['accessible'] = False
    with pytest.raises(RuntimeError, match='currently observed'):
        field_site(capture.state, 'GeothermalOre', 100)
    capture.state['available_actions']['can_gather'] = []
    with pytest.raises(RuntimeError, match='currently offered'):
        controls.gather('GeothermalOre')


def test_crew_demo_early_orders_fourth_field_return_and_unchanged_goals():
    from tools.viewer.crew_demo import demonstrate
    class OfferedSchedule:
        def __init__(self):
            self.state = crew_demo_observation()
            self.events, self.clock = [], 20
        def obs(self):
            return self.state
        def select(self, owner):
            self.state['agent']['id'] = owner
        def event(self, kind, argument):
            self.clock += 1
            self.events.append((self.state['agent']['id'], kind, argument))
            return self.clock
        def supply(self, lane):
            return self.event('supply', lane)
        def begin_move(self, zone):
            return self.event('depart', zone)
        def arrive(self, zone):
            self.state['agent']['zone'] = zone
            self.event('arrive', zone)
        def move(self, zone):
            tick = self.begin_move(zone)
            self.arrive(zone)
            return tick
        def gather(self, raw):
            self.event('gather', raw)
        def process_heat(self):
            self.event('process', 'HeatCell')
        def deposit_heat(self):
            self.event('deposit', 'HeatCell')
    controls = OfferedSchedule()
    initial = json.loads(json.dumps(controls.state['scenario_item_progress']))
    result = demonstrate(controls)
    assert controls.events[:3] == [(1, 'supply', 'power'), (2, 'supply', 'biofilter'), (3, 'depart', 128)]
    assert (0, 'depart', 114) in controls.events
    assert (3, 'gather', 'CryoCrystal') in controls.events
    assert controls.events[-3:] == [(3, 'depart', 100), (3, 'arrive', 100), (0, 'deposit', 'HeatCell')]
    assert result['queued_power_tick'] < result['fourier_departure_tick']
    assert result['queued_biofilter_tick'] < result['fourier_departure_tick']
    assert controls.state['scenario_item_progress'] == initial


@pytest.mark.parametrize('field,value', [('config', None), ('mission', 'living_colony'),
                                        ('seat', 0), ('scripted_crew', True), ('test_pings', True)])
def test_crew_demo_is_explicit_creator_only_and_does_not_replace_canonical_schedules(field, value):
    from types import SimpleNamespace
    from tools.viewer.crew_demo import validate_options
    args = SimpleNamespace(config='optional.toml', mission='first_supply', seat=None,
                           scripted_crew=False, test_pings=False)
    validate_options(args)
    setattr(args, field, value)
    with pytest.raises(ValueError, match='explicit first_supply'):
        validate_options(args)


def test_crew_demo_capture_binds_actual_loaded_hook_and_refuses_mutated_code(monkeypatch):
    from pathlib import Path
    from tools.viewer import producer, crew_demo
    root = Path(__file__).resolve().parents[2]
    binding = producer.loaded_crew_demo(root)
    assert binding['sha256'] == producer.digest(root / 'tools/viewer/crew_demo.py')
    monkeypatch.setattr(crew_demo, 'field_site', lambda *_: 999)
    with pytest.raises(RuntimeError, match='callable differs'):
        producer.loaded_crew_demo(root)


def test_crew_demo_retains_initial_grant_refusal_without_input(tmp_path):
    from tools.viewer.crew_demo import run_hook
    capture = CrewDemoPublicCapture()
    capture.hello['controller']['scientists'] = [0]
    with pytest.raises(RuntimeError, match='commander grant'):
        run_hook(None, capture, lambda *_: pytest.fail('input before grant'), tmp_path)
    result = json.loads((tmp_path / 'crew-demo.json').read_text())
    assert result['status'] == 'refused'
    assert result['commands'] == []


def test_crew_demo_capture_binds_opt_in_and_refuses_schedule_toggle(tmp_path, monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace
    from tools.viewer import producer, selfplay
    root = Path(__file__).resolve().parents[2]
    artifact = tmp_path / 'binary'
    artifact.write_bytes(b'fixture executable bytes; never launched')
    args = SimpleNamespace(renderer='native', mission='first_supply',
                           bridge_binary=artifact, viewer_binary=artifact, crew_demo=True)
    monkeypatch.setenv('THAW_SIM_BINARY', str(artifact))
    monkeypatch.setattr(producer.subprocess, 'check_output',
                        lambda command, **kwargs: 'frozen optional fixture' if command[1] == 'rev-parse' else '')
    record = producer.begin(root, tmp_path, args, selfplay.LOADED_RUNNER_SHA256)
    producer.validate(root, record)
    assert record['artifacts']['runner/crew_demo.py']['sha256'] == producer.digest(root / 'tools/viewer/crew_demo.py')
    assert 'crew_demo.py' in record['loaded_helpers']
    args.crew_demo = False
    with pytest.raises(RuntimeError, match='Optional crew input schedule changed'):
        producer.validate(root, record)


# Public journal/input seam adapted from the independently retained review.
# This emits synchronous offered observations and receipts. Controller methods,
# selector and Capture consumers below are the actual production implementations.
class CrewDemoJournalFixture:
    def __init__(self, directory, refusal=None):
        self.path = directory / 'seat.jsonl'
        self.capture = Capture(self.path)
        self.tick, self.owner, self.turn = 10, 0, 0
        self.refusal = refusal
        self.moves = ''
        self.events = []
        self.agents = {k: {'id': k, 'zone': 100, 'location': {'kind': 'at_zone'},
                          'inventory': []} for k in range(4)}
        self.world = [{'zone_id': 100, 'resources': []},
                      {'zone_id': 114, 'resources': [{'type': 'GeothermalOre', 'accessible': True, 'quantity': 30}]},
                      {'zone_id': 128, 'resources': [{'type': 'CryoCrystal', 'accessible': True, 'quantity': 30}]}]
        self.publish()

    def append(self, row):
        with self.path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')

    def publish(self):
        self.append({'type': 'hello', 'seat': self.owner, 'session_id': 'same-public-session',
                     'controller': {'name': 'player', 'scientists': [0, 1, 2, 3]}})
        a = self.agents[self.owner]
        offers = {'can_move': True, 'can_gather': [], 'can_process': [], 'can_deposit': []}
        if a['zone'] in (114, 128):
            offers['can_gather'] = [{'node_id': 130 if a['zone'] == 114 else 132,
                                    'resource_type': 'GeothermalOre' if a['zone'] == 114 else 'CryoCrystal'}]
        if a['zone'] == 100:
            offers['can_process'] = [{'station_id': 7, 'processable_inventory_slots': [4]}]
            offers['can_deposit'] = [{'target_id': 9, 'accepts': ['HeatCell'], 'depositable_inventory_slots': [6]}]
        self.append({'type': 'view', 'obs': {'tick': self.tick, 'agent': copy.deepcopy(a),
                     'available_actions': offers, 'world': copy.deepcopy(self.world),
                     'scenario_item_progress': [{'item': item, 'required': 1, 'delivered': 0}
                                                for item in sorted(crew_demo.GOODS)]}})

    def displayed(self, tick, zone=None):
        assert self.capture.obs()['tick'] == tick
        if zone is not None:
            assert self.agents[self.owner]['zone'] == zone

    def crew_button(self, owner, name):
        assert name == crew_demo.NAMES[owner]
        return ('select', owner)

    def button(self, menu):
        assert menu in ('Actions', 'Orders')
        return ('menu', menu)

    def press(self, button):
        if button[0] == 'select':
            self.owner = button[1]
            self.tick += 1
            self.publish()
            self.turn += 1
            self.append({'type': 'result', 'tool': 'select_scientist', 'turn_id': self.turn,
                         'arguments': {'scientist': self.owner}, 'content': json.dumps({'status': 'selected'})})

    def command(self, tool, args):
        self.tick += 1
        self.turn += 1
        self.events.append((self.owner, tool, copy.deepcopy(args), self.tick))
        a = self.agents[self.owner]
        if tool == 'move_to':
            a['zone'] = args['target_zone']
            if self.refusal == 'busy-fourth-return' and self.owner == 3 and a['zone'] == 100:
                a['location'] = {'kind': 'on_route'}
        if tool == 'gather' and not (self.refusal == 'no-fourth-cargo' and self.owner == 3):
            a['inventory'] = [{'slot': 4, 'item': 'GeothermalOre' if self.owner == 0 else 'CryoCrystal', 'quantity': 4}]
        if tool == 'process':
            assert args == {'station': 7, 'input_slot': 4}
            a['inventory'] = [{'slot': 6, 'item': 'HeatCell', 'quantity': 4}]
        if tool == 'deposit':
            assert args == {'slot': 6, 'target': 9}
        body = {'status': 'queued', 'command_id': str(self.turn), 'received_tick': self.tick,
                'request': {'scientist': self.owner, 'tool': tool, 'arguments': args}}
        if self.refusal == 'foreign-receipt':
            body['request']['scientist'] = 0
        self.append({'type': 'result', 'tool': tool, 'turn_id': self.turn,
                     'arguments': args, 'content': json.dumps(body)})
        self.publish()

    def choose(self, label):
        obs = self.capture.obs()
        offers = obs['available_actions']
        if isinstance(label, str):
            lane = 'power' if 'power' in label else 'biofilter'
            assert self.owner in (1, 2)
            self.command('standing_order', {'kind': 'supply_trip', 'lane': lane})
        elif label[0] == 'gather':
            row, = offers['can_gather']
            self.command('gather', {'resource_node': row['node_id']})
        elif label[0] == 'process':
            self.command('process', {'station': offers['can_process'][0]['station_id'], 'input_slot': 4})
        elif label[0] == 'deposit':
            self.command('deposit', {'slot': 6, 'target': offers['can_deposit'][0]['target_id']})
        else:
            raise AssertionError(label)

    def key(self, key):
        if key == 'm':
            self.moves = ''
        elif key == 'Enter':
            self.command('move_to', {'target_zone': int(self.moves)})
        else:
            self.moves += key

    def run(self, directory):
        from tools.viewer import selfplay
        return crew_demo.run_hook(self, self.capture,
                                 lambda k, name: selfplay.select_scientist(self, self.capture, k, name),
                                 directory, timeout=.6)



@pytest.fixture
def crew_demo_journal(tmp_path, monkeypatch):
    import time
    from tools.viewer import selfplay
    real_sleep = time.sleep
    # Every gesture writes all fixture receipts synchronously. Shorten only the
    # post-click observation delay; these controls do not test runtime latency.
    monkeypatch.setattr(selfplay.time, 'sleep',
                        lambda seconds: real_sleep(.001 if seconds == .4 else seconds))
    return CrewDemoJournalFixture(tmp_path)


@pytest.mark.parametrize('command_id', ['unrelated-command', '9999', '0161', 161, None])
def test_crew_demo_requires_canonical_string_command_identity(command_id):
    from tools.viewer.crew_demo import check_receipt
    row = crew_demo_queued()
    assert check_receipt(row, 'process', {'station': 0, 'input_slot': 0}, 0) == 715
    body = json.loads(row['content'])
    if command_id is None:
        body.pop('command_id')
    else:
        body['command_id'] = command_id
    row['content'] = json.dumps(body)
    with pytest.raises(RuntimeError, match='does not match'):
        check_receipt(row, 'process', {'station': 0, 'input_slot': 0}, 0)


def test_crew_demo_complete_hook_matches_all_actual_fixture_receipts(crew_demo_journal, tmp_path):
    fixture = crew_demo_journal
    result = fixture.run(tmp_path)
    assert result['status'] == 'schedule-complete'
    assert fixture.events[:3] == [(1, 'standing_order', {'kind': 'supply_trip', 'lane': 'power'}, 12),
                                 (2, 'standing_order', {'kind': 'supply_trip', 'lane': 'biofilter'}, 14),
                                 (3, 'move_to', {'target_zone': 128}, 16)]
    assert fixture.events[-3:][0][:3] == (3, 'gather', {'resource_node': 132})
    assert fixture.events[-3:][1][:3] == (3, 'move_to', {'target_zone': 100})
    assert fixture.events[-1][:3] == (0, 'deposit', {'slot': 6, 'target': 9})
    receipts = [row for row in fixture.capture.refresh()
                if row['type'] == 'result' and row['tool'] != 'select_scientist']
    assert len(result['commands']) == len(fixture.events) == len(receipts) == 10
    for command, receipt in zip(result['commands'], receipts):
        assert json.loads(receipt['content'])['command_id'] == str(command['turn_id'])
    assert fixture.agents[3]['zone'] == 100
    assert fixture.agents[3]['inventory'][0]['item'] == 'CryoCrystal'


@pytest.mark.parametrize('command_id', ['unrelated-command', '9999', 161, None])
def test_crew_demo_complete_hook_refuses_unbound_receipt(crew_demo_journal, tmp_path, command_id):
    fixture = crew_demo_journal
    append = fixture.append
    def wrong_identity(row):
        if row['type'] == 'result' and row['tool'] != 'select_scientist':
            body = json.loads(row['content'])
            if command_id is None:
                body.pop('command_id')
            else:
                body['command_id'] = command_id
            row['content'] = json.dumps(body)
        append(row)
    fixture.append = wrong_identity
    with pytest.raises(RuntimeError, match='does not match'):
        fixture.run(tmp_path)
    recorded = json.loads((tmp_path / 'crew-demo.json').read_text())
    assert recorded['status'] == 'refused' and recorded['commands'] == []
    assert not any(row[1] == 'deposit' for row in fixture.events)


@pytest.mark.parametrize('gesture', ['opening', 'selection'])
def test_crew_demo_complete_hook_refuses_extra_menu_command(crew_demo_journal, tmp_path, gesture):
    fixture = crew_demo_journal
    press, choose = fixture.press, fixture.choose
    def extra():
        fixture.command('move_to', {'target_zone': fixture.agents[fixture.owner]['zone']})
    def leaking_open(button):
        if button[0] == 'menu':
            extra()
        press(button)
    def leaking_choice(label):
        extra()
        choose(label)
    if gesture == 'opening':
        fixture.press = leaking_open
    else:
        fixture.choose = leaking_choice
    with pytest.raises(RuntimeError, match='also submitted commands'):
        fixture.run(tmp_path)
    recorded = json.loads((tmp_path / 'crew-demo.json').read_text())
    receipts = [row for row in fixture.capture.refresh()
                if row['type'] == 'result' and row['tool'] != 'select_scientist']
    assert recorded['status'] == 'refused' and recorded['commands'] == []
    assert len(receipts) == 2
    assert not any(row[1] == 'deposit' for row in fixture.events)


@pytest.mark.parametrize('tool', ['standing_order', 'move_to'])
@pytest.mark.parametrize('change', ['owner', 'command-id', 'arguments', 'request-tool',
                                    'bool-turn', 'refused', 'malformed'])
def test_crew_demo_complete_window_refuses_conflicting_updates(
        crew_demo_journal, tmp_path, tool, change):
    fixture = crew_demo_journal
    append = fixture.append
    def conflicting_update(row):
        append(row)
        if row['type'] != 'result' or row['tool'] != tool:
            return
        duplicate = copy.deepcopy(row)
        body = json.loads(duplicate['content'])
        if change == 'owner':
            body['request']['scientist'] = (body['request']['scientist'] + 1) % 4
        elif change == 'command-id':
            body['command_id'] = 'unbound'
        elif change == 'arguments':
            body['request']['arguments'] = {'unexpected': 1}
        elif change == 'request-tool':
            body['request']['tool'] = 'gather'
        elif change == 'bool-turn':
            duplicate['turn_id'] = True
        elif change == 'refused':
            body['status'] = 'refused'
        duplicate['content'] = '{' if change == 'malformed' else json.dumps(body)
        append(duplicate)
    fixture.append = conflicting_update
    with pytest.raises(RuntimeError):
        fixture.run(tmp_path)
    recorded = json.loads((tmp_path / 'crew-demo.json').read_text())
    assert recorded['status'] == 'refused'
    assert not any(row[1] == 'deposit' for row in fixture.events)


@pytest.mark.parametrize('tool', ['standing_order', 'move_to'])
def test_crew_demo_complete_window_allows_identical_updates(crew_demo_journal, tmp_path, tool):
    fixture = crew_demo_journal
    append = fixture.append
    def repeat(row):
        append(row)
        if row['type'] == 'result' and row['tool'] == tool:
            duplicate = copy.deepcopy(row)
            duplicate['content'] = json.dumps(json.loads(row['content']), indent=2)
            append(duplicate)
    fixture.append = repeat
    recorded = fixture.run(tmp_path)
    assert recorded['status'] == 'schedule-complete'
    assert len(recorded['commands']) == len(fixture.events) == 10


@pytest.mark.parametrize('elapsed, color, accepted', [
    (1.2, 'scene', True), (1.4, 'scene', False), (1.5, 'scene', False),
    (1.2, 'black', False)])
def test_native_movie_keeps_late_open_window_witness_and_real_reconnect_gap(
        tmp_path, monkeypatch, elapsed, color, accepted):
    import shutil
    from tools.viewer import session_video
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('ffmpeg is an optional capture tool')
    first, second = tmp_path / 'first.mp4', tmp_path / 'second.mp4'
    for path, frames in [(first, 32), (second, 20)]:
        source = ('color=black:s=320x180:r=30' if path == first and color == 'black'
                  else 'testsrc2=s=320x180:r=30')
        _session_audio_ffmpeg(['-f', 'lavfi', '-i', source,
                              '-frames:v', str(frames), '-c:v', 'libx264',
                              '-pix_fmt', 'yuv420p', str(path)])
    original = [path.read_bytes() for path in [first, second]]
    recorder = session_video.SessionVideo(tmp_path, 30, 10)
    recorder.segments = [
        {'path': str(first), 'start': .1, 'end': 1.315},
        {'path': str(second), 'start': 1.63, 'end': 2.315}]
    recorder.native_pause = lambda: None
    recorder.close_native_audio = lambda: None
    recorder.witnesses = [{'path': 'actual-window-screenshot.png',
                          'elapsed': elapsed, 'field': False}]
    run = session_video.subprocess.run
    def bounded(command, **kwargs):
        if command[0] == 'ffmpeg':
            command = [command[0], '-threads', '2', '-filter_threads', '2',
                       *command[1:-1], '-threads', '2', command[-1]]
        return run(command, **kwargs)
    monkeypatch.setattr(session_video.subprocess, 'run', bounded)
    try:
        recorder.finalize(2.315)
    finally:
        recorder.log.close()
    if accepted:
        assert not recorder.errors, recorder.errors
    else:
        assert any('Blank displayed capture' in error for error in recorder.errors), recorder.errors
    assert recorder.witnesses[0]['elapsed'] == elapsed
    assert [path.read_bytes() for path in [first, second]] == original
    composed = recorder.native_composition
    assert [(row['first_frame'], row['end_frame'], row['gap_frames']) for row in composed] == [
        (3, 39, 3), (49, 69, 10)]
    assert [(row['source_frames'], row['held_tail_frames']) for row in composed] == [(32, 4), (20, 0)]


@pytest.mark.parametrize('start, end, fps, previous', [
    (float('nan'), 1, 30, 0), (0, float('inf'), 30, 0),
    (-1, 1, 30, 0), (1, 1, 30, 0), (2, 1, 30, 0),
    (0, 1, 0, 0), (0, 1, True, 0), (False, 1, 30, 0),
    (.1, 1, 30, 4), (0, .001, 30, 0)])
def test_native_movie_refuses_invalid_frame_intervals(start, end, fps, previous):
    from tools.viewer.session_video import native_interval_frames
    with pytest.raises(RuntimeError, match='native recording interval'):
        native_interval_frames(start, end, fps, previous)


@pytest.mark.parametrize('frames, source_fps', [(37, 30), (3, 30), (32, 15)])
def test_native_movie_refuses_overlong_missing_tail_or_wrong_clock(
        tmp_path, frames, source_fps):
    import shutil
    from tools.viewer.session_video import SessionVideo
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('ffmpeg is an optional capture tool')
    source = tmp_path / 'recorded.mp4'
    _session_audio_ffmpeg(['-f', 'lavfi', '-i', f'testsrc2=s=320x180:r={source_fps}',
                          '-frames:v', str(frames), '-c:v', 'libx264',
                          '-pix_fmt', 'yuv420p', str(source)])
    original = source.read_bytes()
    recorder = SessionVideo(tmp_path, 30, 10)
    recorder.segments = [{'path': str(source), 'start': .1, 'end': 1.315}]
    recorder.native_pause = lambda: None
    recorder.close_native_audio = lambda: None
    try:
        with pytest.raises(RuntimeError, match='Invalid or overlong'):
            recorder.native_finish(1.315)
    finally:
        recorder.log.close()
    assert source.read_bytes() == original
    assert not (tmp_path / 'session-aligned-0.mp4').exists()


def test_native_movie_refuses_real_source_timestamp_hole(tmp_path):
    import shutil
    import subprocess
    from tools.viewer.session_video import SessionVideo
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('ffmpeg is an optional capture tool')
    source = tmp_path / 'recorded.mp4'
    _session_audio_ffmpeg([
        '-f', 'lavfi', '-i', 'testsrc2=s=320x180:r=30', '-frames:v', '32',
        '-vf', r'setpts=PTS+if(gte(N\,16)\,1/TB\,0)', '-fps_mode', 'vfr',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(source)])
    original = source.read_bytes()
    video = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
        '-of', 'json', str(source)], timeout=10))['streams'][0]
    assert video['nb_frames'] == '32' and video['r_frame_rate'] == '30/1'
    assert video['start_time'] == '0.000000'
    assert video['avg_frame_rate'] != '30/1' and float(video['duration']) > 2
    recorder = SessionVideo(tmp_path, 30, 10)
    recorder.segments = [{'path': str(source), 'start': .1, 'end': 1.315}]
    recorder.native_pause = lambda: None
    recorder.close_native_audio = lambda: None
    recorder.witnesses = [{'path': 'actual-window-screenshot.png', 'elapsed': 1.2,
                          'field': False}]
    try:
        with pytest.raises(RuntimeError, match='source clock'):
            recorder.native_finish(1.315)
    finally:
        recorder.log.close()
    assert source.read_bytes() == original
    assert recorder.witnesses[0]['elapsed'] == 1.2
    assert not (tmp_path / 'session-aligned-0.mp4').exists()
    assert not (tmp_path / 'session-gap-0.mp4').exists()


def _native_timestamp_gap_fixture(tmp_path, monkeypatch, missing=3):
    import os
    import shutil
    import subprocess
    from tools.viewer import session_video
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        pytest.skip('ffmpeg is an optional capture tool')
    source = tmp_path / 'input.mp4'
    _session_audio_ffmpeg([
        '-f', 'lavfi', '-i',
        "color=red:s=320x180:r=30:d=1,drawbox=color=blue:t=fill:enable='gte(t,0.5)'",
        '-vf', rf'select=not(between(n\,5\,{4 + missing}))',
        '-fps_mode', 'vfr', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(source)])
    original = source.read_bytes()
    recorder = session_video.SessionVideo(tmp_path, 30, 2)
    recorder.env, recorder.segments = dict(os.environ, DISPLAY='fixture'), []
    encoder = recorder.encoder
    def recorded_input(inputs, env=None):
        # Substitute only the unavailable X11 device. Exercise the production
        # native filters, output timing arguments and encoder unchanged.
        assert inputs[:2] == ['-f', 'x11grab']
        encoder(['-i', str(source), *inputs[inputs.index('-t'):]], env)
    monkeypatch.setattr(recorder, 'encoder', recorded_input)
    popen = subprocess.Popen
    def bounded(command, **kwargs):
        if command[0] == 'ffmpeg':
            command = [command[0], '-threads', '2', '-filter_threads', '1',
                       *command[1:-1], '-threads', '2', command[-1]]
        return popen(command, **kwargs)
    monkeypatch.setattr(session_video.subprocess, 'Popen', bounded)
    recorder.native_window(1)
    assert recorder.process.wait(timeout=15) == 0
    assert source.read_bytes() == original
    return recorder, source


def test_native_acquisition_keeps_elapsed_scene_time_across_short_input_gap(tmp_path, monkeypatch):
    import subprocess
    from fractions import Fraction
    recorder, source = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        path = Path(recorder.segments[0]['path'])
        stream = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-show_streams', '-show_frames', '-of', 'json',
            str(path)], timeout=10))
        video, = stream['streams']
        # Three absent input positions must hold real elapsed time. Compressing
        # them would move the later blue scene from 0.5s to 0.4s.
        assert video['nb_frames'] == '30'
        assert video['avg_frame_rate'] == '30/1'
        assert float(video['duration']) == 1
        assert [row['best_effort_timestamp'] * Fraction(video['time_base'])
                for row in stream['frames']] == [Fraction(i, 30) for i in range(30)]
        for elapsed, blue in [(.4, False), (.5, True), (.9, True)]:
            pixels = subprocess.check_output([
                'ffmpeg', '-v', 'error', '-ss', str(elapsed), '-i', str(path),
                '-frames:v', '1', '-vf', 'crop=2:2:160:90', '-pix_fmt', 'rgb24',
                '-f', 'rawvideo', '-'], timeout=10)
            red, _, value = pixels[:3]
            assert (value > red) == blue
        timing = recorder.segments[0]['source_timing']
        assert timing['input_frames'] == 27 and timing['output_frames'] == 30
        assert timing['duplicated_frames'] == 3 and timing['dropped_frames'] == 0
        assert timing['max_input_gap_seconds'] == pytest.approx(4 / 30)
        assert source.name == 'input.mp4'
    finally:
        recorder.log.close()


def test_native_acquisition_refuses_excessive_input_hold_before_composition(tmp_path, monkeypatch):
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch, missing=12)
    try:
        with pytest.raises(RuntimeError, match='native acquisition'):
            recorder.native_pause()
        with pytest.raises(RuntimeError, match='native acquisition'):
            recorder.native_finish(1)
        assert not (tmp_path / 'session-video.mp4').exists()
        assert not (tmp_path / 'session-aligned-0.mp4').exists()
    finally:
        recorder.log.close()


@pytest.mark.parametrize('change', ['missing-clock', 'missing-frame', 'backwards-pts',
                                    'ambiguous-summary', 'excessive-drop'])
def test_native_acquisition_refuses_uncertified_source_log(tmp_path, monkeypatch, change):
    import re
    from tools.viewer.session_video import native_acquisition_timing
    recorder, _ = _native_timestamp_gap_fixture(tmp_path, monkeypatch)
    try:
        recorder.native_pause()
        log = (tmp_path / 'session-video.log').read_text()
        if change == 'missing-clock':
            log = '\n'.join(line for line in log.splitlines() if 'config in time_base:' not in line)
        elif change == 'missing-frame':
            log = '\n'.join(line for line in log.splitlines() if not re.search(r'\bn:\s*5 pts:', line))
        elif change == 'backwards-pts':
            log = re.sub(r'(\bn:\s*5 pts:)\s*-?\d+', r'\g<1> 0', log, count=1)
        elif change == 'ambiguous-summary':
            log += '\n' + next(line for line in log.splitlines() if '27 frames in, 30 frames out' in line)
        elif change == 'excessive-drop':
            log = log.replace('27 frames in, 30 frames out; 0 frames dropped, 3 frames duplicated.',
                              '27 frames in, 30 frames out; 30 frames dropped, 33 frames duplicated.')
        with pytest.raises(RuntimeError, match='native acquisition'):
            native_acquisition_timing(log, '0', 30)
    finally:
        recorder.log.close()


def habitat_failed_reconnect_prefix():
    # Selected public fields from the retained actual WebGPU retry, seat rows
    # 1372/1375/1376/1464 and UI rows 1519/1522/1523. The raw failed movie and
    # full journal remain outside the repo; this fixture makes no successful
    # move or arrival claim. Later receipts and arrival below are controls.
    return json.loads('''{
        "hello": {"type": "hello", "seq": 1376, "seat": 0,
                  "session_id": "1c96068a6d03449b18cc0c72"},
        "before": {"tick": 2169, "agent": {"id": 0, "zone": 100}},
        "renewed": {"tick": 2221, "agent": {"id": 0, "zone": 100},
                    "available_actions": {"can_move": true}},
        "ui": [{"displayed_tick": 2221, "displayed_zone": 100,
                "camera": "scene", "debrief": false},
               {"displayed_tick": 2240, "displayed_zone": 100,
                "camera": "scene", "debrief": false},
               {"displayed_tick": 2400, "displayed_zone": 100,
                "camera": "scene", "debrief": true}],
        "end": {"type": "end", "seq": 1465, "outcome": "win",
                "survival_ticks": 2400}
    }''')


@pytest.mark.parametrize('failure', [None, 'second_command', 'unused_proof', 'reused_proof',
    'missing_hello', 'missing_session',
    'session_at_readiness', 'owner_at_readiness', 'end_at_readiness',
    'missing_display', 'wrong_display_zone', 'malformed_proof', 'missing_proof',
    'used_proof', 'inactive_proof', 'foreign_driver', 'foreign_capture',
    'end_before_command', 'hello_before_command', 'session_before_command',
    'owner_before_command', 'zone_before_command', 'past_tick_before_command',
    'end_after_first_key', 'seat_after_first_key', 'session_after_first_key',
    'zone_after_first_key', 'missing_receipt', 'refused_receipt',
    'missing_arrival', 'busy_arrival', 'framed', 'viewport', 'witness', 'sound'])
def test_habitat_actual_reconnect_display_composes_real_command_and_arrival(
        tmp_path, monkeypatch, failure):
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    clock = fake_clock(monkeypatch)
    raw = habitat_failed_reconnect_prefix()
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    events, displays = [], []
    obs = copy.deepcopy(raw['before'])
    checks, moved = [], []

    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    def view():
        append({'type': 'view', 'obs': obs})
    original = dict(raw['hello'], seq=1)
    if failure == 'missing_session':
        original.pop('session_id')
    append(original)
    view()

    class Driver(Browser):
        def __init__(self):
            self.arrived = False
        def call(self, method, **params):
            assert method == 'Input.dispatchKeyEvent'
            if params['type'] == 'keyDown':
                self.key(params['key'])
            return {}
        def reconnect(self):
            events.append('reload')
            hello = copy.deepcopy(raw['hello'])
            if failure == 'missing_session':
                hello.pop('session_id')
            if failure == 'session_at_readiness':
                hello['session_id'] = 'different-session'
            if failure != 'missing_hello':
                append(hello)
            obs.update(copy.deepcopy(raw['renewed']))
            if failure == 'owner_at_readiness':
                obs['agent']['id'] = 1
            if failure == 'missing_hello':
                # Advancing host observations alone cannot establish reload.
                obs['tick'] = 2253
            view()
        def ui(self):
            if self.arrived:
                return {'displayed_tick': obs['tick'], 'displayed_zone': 107,
                        'camera': 'scene', 'viewport': [1280, 720]}
            state = dict(raw['ui'][0 if clock[0] < .25 else 1])
            if failure == 'missing_display':
                state['displayed_tick'] = None
            if failure == 'wrong_display_zone':
                state['displayed_zone'] = 114
            # Replay the actual lack of a newer live displayed snapshot: a
            # second pursuit of the host tick can see only the terminal UI.
            if len(displays) > 1 and not any(isinstance(e, tuple) for e in events):
                obs['tick'] = 2400
                view()
                append(raw['end'])
                return dict(raw['ui'][2])
            return state
        def displayed(self, tick, zone=None, timeout=15):
            displays.append((tick, zone))
            state = UIInput.displayed(self, tick, zone, timeout)
            if len(displays) == 1:
                # Host views advance while the already rendered proof settles.
                obs['tick'] = 2253
                view()
                if failure == 'end_at_readiness':
                    append(raw['end'])
            return state
        def key(self, key):
            events.append(('key', key))
            if key == 'p':
                append({'type': 'result', 'tool': 'process',
                        'content': '{"status":"queued"}'})
            if key == 'm':
                if failure == 'end_after_first_key':
                    append(raw['end'])
                elif failure == 'seat_after_first_key':
                    append(dict(raw['hello'], seat=1))
                    obs['agent']['id'] = 1
                    view()
                elif failure == 'session_after_first_key':
                    append(dict(raw['hello'], session_id='changed-session'))
                elif failure == 'zone_after_first_key':
                    obs['agent']['zone'] = 114
                    view()
            if key == 'Enter':
                if failure != 'missing_receipt':
                    append({'type': 'result', 'tool': 'move_to',
                            'arguments': {'target_zone': 107},
                            'content': json.dumps({'status': 'refused' if failure == 'refused_receipt' else 'queued'})})
                if failure != 'missing_arrival':
                    obs['agent']['zone'] = 107
                    obs['tick'] = 2300
                    if failure == 'busy_arrival':
                        obs['agent']['location'] = {'kind': 'on_route'}
                    view()
                    self.arrived = True
                    moved.append(clock[0])
        def framed(self):
            events.append('framed')
            assert self.arrived
            if failure == 'framed':
                raise RuntimeError('Framing failed')
        def assert_viewport(self):
            events.append('viewport')
            if failure == 'viewport':
                raise RuntimeError('Viewport failed')
        def checked_screenshot(self, target):
            assert target.name == 'reconnected.png' and self.arrived
            assert clock[0] >= moved[0] + 2
            events.append('witness')
            if failure == 'witness':
                raise RuntimeError('Witness failed')
        def enable_sound(self, out):
            assert events[-1] == 'witness'
            events.append('sound')
            if failure == 'sound':
                raise RuntimeError('Sound compatibility failed')
        def check_audio_output(self, out, name=None):
            events.append('audio-before' if name else 'audio-after')

    driver = Driver()
    # Compile the actual nested production command/move/arrive together.
    # Only browser IO and the external journal producer are substituted.
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'run')
    bodies = [n for n in run.body if isinstance(n, ast.FunctionDef)
              and n.name in ('command', 'move', 'arrive')]
    ns = dict(vars(selfplay), driver=driver, capture=capture,
              args=SimpleNamespace(mission='changing_habitat'), out=tmp_path)
    exec(compile(ast.fix_missing_locations(ast.Module(body=bodies, type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)

    def move(target):
        proof = getattr(capture, 'habitat_reconnect_display', None)
        if failure == 'unused_proof':
            return
        if failure == 'malformed_proof':
            capture.habitat_reconnect_display = {}
        elif failure == 'missing_proof':
            capture.habitat_reconnect_display = None
        elif failure == 'used_proof':
            proof.used = True
        elif failure == 'inactive_proof':
            proof.active = False
        elif failure == 'foreign_driver':
            proof.driver = object()
        elif failure == 'foreign_capture':
            proof.capture = Capture(tmp_path / 'foreign.jsonl')
        elif failure == 'end_before_command':
            append(raw['end'])
        elif failure == 'hello_before_command':
            append(dict(raw['hello'], seq=1377))
        elif failure == 'session_before_command':
            append(dict(raw['hello'], session_id='changed-session'))
        elif failure == 'owner_before_command':
            obs['agent']['id'] = 1
            view()
        elif failure == 'zone_before_command':
            obs['agent']['zone'] = 114
            view()
        elif failure == 'past_tick_before_command':
            obs['tick'] = 2100
            view()
        ns['move'](target)
        if failure == 'reused_proof':
            capture.habitat_reconnect_display = proof
            ns['command'](['p'], 'process')
        if failure == 'second_command':
            ns['command'](['p'], 'process')

    if failure not in (None, 'second_command'):
        with pytest.raises(RuntimeError):
            selfplay.reconnect_to_habitat(driver, lambda **kw: selfplay.reconnect_player(
                driver, capture, tmp_path, checks, True, **kw), move, 107)
        assert checks == []
        before_input = {'unused_proof', 'missing_hello', 'missing_session', 'session_at_readiness',
            'owner_at_readiness', 'end_at_readiness', 'missing_display',
            'wrong_display_zone', 'malformed_proof', 'missing_proof', 'used_proof',
            'inactive_proof', 'foreign_driver', 'foreign_capture',
            'end_before_command', 'hello_before_command', 'session_before_command',
            'owner_before_command', 'zone_before_command', 'past_tick_before_command'}
        if failure in before_input:
            assert not any(isinstance(e, tuple) for e in events)
        if failure == 'missing_proof':
            assert len(displays) == 1
        if failure.endswith('after_first_key'):
            assert [e for e in events if isinstance(e, tuple)] == [('key', 'm')]
        if failure == 'reused_proof':
            assert [e for e in events if isinstance(e, tuple)] == [
                ('key', 'm'), ('key', '1'), ('key', '0'), ('key', '7'), ('key', 'Enter')]
        if failure in ('missing_receipt', 'refused_receipt', 'missing_arrival', 'busy_arrival'):
            assert 'witness' not in events and 'sound' not in events
    else:
        selfplay.reconnect_to_habitat(driver, lambda **kw: selfplay.reconnect_player(
            driver, capture, tmp_path, checks, True, **kw), move, 107)
        assert [e for e in events if isinstance(e, tuple)] == [
            ('key', 'm'), ('key', '1'), ('key', '0'), ('key', '7'), ('key', 'Enter')
        ] + ([('key', 'p')] if failure == 'second_command' else [])
        assert displays == [(2221, 100), (2300, 107)] + (
            [(2300, None)] if failure == 'second_command' else []) + [(2300, None)]
        assert events[-5:] == ['framed', 'viewport', 'witness', 'sound', 'audio-after']
        assert len(checks) == 2
    assert getattr(capture, 'habitat_reconnect_display', None) is None
    assert getattr(capture, 'habitat_reconnect_scope', None) is None


@pytest.mark.parametrize('failure', [None, 'slow_renderer', 'process_missing',
    'process_refused', 'cargo_missing', 'still_busy', 'end_ready', 'owner_ready',
    'session_ready', 'end_completed', 'owner_completed', 'zone_completed',
    'tick_completed', 'missing_proof', 'malformed_proof', 'used_proof',
    'inactive_proof', 'foreign_driver', 'foreign_capture', 'hello_completed',
    'end_button', 'end_picker', 'seat_picker', 'session_picker', 'zone_picker',
    'end_witness', 'owner_witness', 'zone_witness', 'end_choose', 'session_choose',
    'reused_proof', 'heat_missing', 'heat_refused', 'fuel_missing', 'move_missing',
    'arrival_missing', 'arrival_busy', 'framed', 'viewport', 'witness', 'sound'])
def test_habitat_processing_reload_composes_actual_picker_and_world_inputs(
        tmp_path, monkeypatch, failure):
    import ast
    from types import SimpleNamespace
    from tools.viewer import selfplay
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    # Public selected-session and processing fields from failed retry03.
    # The reload, deposits and arrival below are counterfactual CPU controls.
    hello = {'type': 'hello', 'seat': 0,
             'session_id': 'd7ed7b55e498d2b3be1d93f3'}
    obs = {'tick': 1710, 'agent': {'id': 0, 'zone': 100,
        'inventory': [{'slot': 0, 'item': None, 'quantity': 0},
                      {'slot': 1, 'item': 'CryoCrystal', 'quantity': 5},
                      {'slot': 2, 'item': 'HeatCell', 'quantity': 4}],
        'last_action_outcome': {'result': 'success'}}}
    events, displays, scheduled, checks = [], [], [], []
    injected = set()

    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    def view():
        append({'type': 'view', 'obs': obs})
    append(hello)
    view()

    def inject(stage):
        if failure in injected:
            return
        mutation, _, where = (failure or '').partition('_')
        if where != stage:
            return
        injected.add(failure)
        events.append(('invalid', stage))
        if mutation == 'end':
            obs['tick'] = 2400
            append({'type': 'end', 'outcome': 'win', 'survival_ticks': 2400})
        elif mutation in ('owner', 'seat'):
            obs['agent']['id'] = 1
            if mutation == 'seat':
                append(dict(hello, seat=1))
        elif mutation == 'session':
            append(dict(hello, session_id='another-session'))
        elif mutation == 'zone':
            obs['agent']['zone'] = 114
        elif mutation == 'tick':
            obs['tick'] = 1700
        elif mutation == 'hello':
            append(dict(hello))
        view()

    def completed():
        events.append(('cargo-completed',))
        obs['tick'] = 1812
        if failure != 'cargo_missing':
            obs['agent']['inventory'][0].update(item='FuelRod', quantity=3)
        if failure != 'still_busy':
            obs['agent']['last_action_outcome'] = {'result': 'success',
                'detail': 'produced 3 units of FuelRod', 'outcome_tick': 1809}
        view()
        inject('completed')

    class Driver(Browser):
        def __init__(self):
            self.phase = 'process'
            self.opened = False
            self.reloaded = False
            self.witnessed = False
            self.arrived = None
        def call(self, method, **params):
            assert method == 'Input.dispatchKeyEvent'
            if params['type'] == 'keyDown':
                self.key(params['key'])
            return {}
        def ui(self):
            if self.reloaded and clock[0] < self.ready_at:
                return {'displayed_tick': None, 'camera': 'scene'}
            if self.phase == 'heat' and self.opened:
                inject('choose' if self.witnessed else 'picker')
            rows = [{'key': 'a', 'label': 'Actions', 'enabled': True,
                     'bounds': [0, 0, 40, 20]}]
            if self.opened:
                label = {'process': 'process cryo crystal into Fuel rod',
                         'heat': 'deposit Heat cell', 'fuel': 'deposit Fuel rod'}[self.phase]
                rows.append({'key': '1', 'label': label, 'enabled': True,
                             'bounds': [0, 20, 100, 20]})
            return {'displayed_tick': obs['tick'], 'displayed_zone': obs['agent']['zone'],
                    'camera': 'scene', 'buttons': rows,
                    'menu_bounds': [0, 0, 100, 40] if self.opened else None}
        def displayed(self, *args, **kwargs):
            displays.append((self.phase, args))
            state = UIInput.displayed(self, *args, **kwargs)
            if self.reloaded and len([d for d in displays if d[0] == 'heat']) == 1:
                inject('ready')
            return state
        def button(self, label):
            button = UIInput.button(self, label)
            if self.reloaded and self.phase == 'heat':
                inject('button')
            return button
        def press(self, button):
            if button['key'] == 'a':
                events.append(('open', self.phase))
                if self.reloaded:
                    assert not selfplay.busy(capture.obs())
                self.opened = True
                self.witnessed = False
                return
            events.append(('choose', self.phase))
            tool = 'process' if self.phase == 'process' else 'deposit'
            missing = failure == f'{self.phase}_missing'
            refused = failure == f'{self.phase}_refused'
            if not missing:
                append({'type': 'result', 'tool': tool, 'turn_id': len(events),
                        'arguments': {'input_slot': 1, 'station': 0} if tool == 'process'
                        else {'slot': 2 if self.phase == 'heat' else 0, 'target': 0},
                        'content': json.dumps({'status': 'refused' if refused else 'queued',
                                              'received_tick': 1718 if tool == 'process' else obs['tick']})})
            if self.phase == 'process':
                obs['tick'] = 1718
                obs['agent']['last_action_outcome'] = {'result': 'pending'}
                view()
                scheduled.append((clock[0] + 2.5, completed))
            elif self.phase == 'heat':
                obs['agent']['inventory'][2].update(item=None, quantity=0)
                obs['tick'] += 10
                view()
                if failure == 'reused_proof':
                    capture.habitat_reconnect_display = capture.habitat_reconnect_scope
            else:
                obs['agent']['inventory'][0].update(item=None, quantity=0)
                obs['tick'] += 10
                view()
            self.opened = False
        def reconnect(self):
            events.append(('reload',))
            assert capture.latest('result')['tool'] == 'process'
            assert json.loads(capture.latest('result')['content'])['status'] == 'queued'
            self.reloaded = True
            self.phase = 'heat'
            self.ready_at = clock[0] + (20 if failure == 'slow_renderer' else .6)
            append(dict(hello))
            obs['tick'] = 1740
            view()
            if failure == 'slow_renderer':
                scheduled.append((clock[0] + 1, lambda: append(
                    {'type': 'end', 'outcome': 'win', 'survival_ticks': 2400})))
        def key(self, key):
            events.append(('key', key))
            if key == 'Enter':
                if failure != 'move_missing':
                    append({'type': 'result', 'tool': 'move_to',
                            'content': '{"status":"queued"}'})
                if failure != 'arrival_missing':
                    obs['agent']['zone'] = 107
                    if failure == 'arrival_busy':
                        obs['agent']['location'] = {'kind': 'on_route'}
                    view()
                    self.arrived = clock[0]
        def checked_screenshot(self, target):
            events.append(('witness', target.name))
            if target.name == 'actions-menu.png':
                self.witnessed = True
                if self.phase == 'heat' and self.reloaded:
                    inject('witness')
            else:
                assert self.arrived is not None and clock[0] >= self.arrived + 2
                assert target.name == 'reconnected.png'
                if failure == 'witness':
                    raise RuntimeError('Lost reconnect witness')
        def check_menu_sound(self):
            events.append(('menu-sound', self.phase))
        def framed(self):
            events.append(('framed',))
            assert self.arrived is not None
            if failure == 'framed':
                raise RuntimeError('Lost framing')
        def assert_viewport(self):
            events.append(('viewport',))
            if failure == 'viewport':
                raise RuntimeError('Lost viewport')
        def check_audio_output(self, out, name=None):
            events.append(('audio', name))
        def enable_sound(self, out):
            events.append(('sound',))
            if failure == 'sound':
                raise RuntimeError('Lost audio compatibility')

    driver = Driver()
    def sleep(value):
        clock[0] += value
        due = [task for task in scheduled if task[0] <= clock[0]]
        scheduled[:] = [task for task in scheduled if task[0] > clock[0]]
        for _, callback in due:
            callback()
        proof = getattr(capture, 'habitat_reconnect_display', None)
        if proof is not None and failure not in injected:
            if failure in ('missing_proof', 'malformed_proof', 'used_proof',
                           'inactive_proof', 'foreign_driver', 'foreign_capture'):
                injected.add(failure)
                if failure == 'missing_proof':
                    capture.habitat_reconnect_display = None
                elif failure == 'malformed_proof':
                    capture.habitat_reconnect_display = {}
                elif failure == 'used_proof':
                    proof.used = True
                elif failure == 'inactive_proof':
                    proof.active = False
                elif failure == 'foreign_driver':
                    proof.driver = object()
                else:
                    proof.capture = Capture(tmp_path / 'foreign.jsonl')
    monkeypatch.setattr(selfplay.time, 'sleep', sleep)
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'run')
    bodies = [n for n in run.body if isinstance(n, ast.FunctionDef)
              and n.name in ('command', 'arrive', 'move', 'cargo', 'idle', 'pick', 'process', 'reconnect')]
    bodies.append(next(n for n in ast.walk(run) if isinstance(n, ast.FunctionDef) and n.name == 'deliver'))
    ns = dict(vars(selfplay), driver=driver, capture=capture, checks=checks,
              args=SimpleNamespace(mission='changing_habitat', enable_sound=True), out=tmp_path)
    exec(compile(ast.fix_missing_locations(ast.Module(body=bodies, type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)
    # Phase changes model actual different displayed deposit menus; they do
    # not replace production pick, receipt or completed-work waits.
    production_pick = ns['pick']
    def pick(menu, label, tool, **kwargs):
        if tool == 'deposit':
            driver.phase = 'heat' if 'Heat cell' in label else 'fuel'
        return production_pick(menu, label, tool, **kwargs)
    ns['pick'] = pick
    execute = lambda: selfplay.process_habitat_power(
        driver, ns['process'], ns['reconnect'], ns['deliver'], ns['move'], 107)
    if failure is not None:
        with pytest.raises(RuntimeError):
            execute()
        assert not checks
        if failure in ('process_missing', 'process_refused'):
            assert ('reload',) not in events
        if failure in ('cargo_missing', 'still_busy', 'slow_renderer') or failure in injected:
            assert ('choose', 'heat') not in events
        if failure in ('reused_proof', 'heat_missing', 'heat_refused'):
            assert ('choose', 'fuel') not in events
        if failure == 'fuel_missing':
            assert not any(event[0] == 'key' for event in events)
        if failure in ('move_missing', 'arrival_missing', 'arrival_busy'):
            assert ('witness', 'reconnected.png') not in events
    else:
        execute()
        assert [e for e in events if e[0] == 'choose'] == [
            ('choose', 'process'), ('choose', 'heat'), ('choose', 'fuel')]
        assert events.index(('reload',)) < events.index(('cargo-completed',)) < events.index(('open', 'heat'))
        assert [d[0] for d in displays] == ['process', 'heat', 'fuel', 'fuel', 'fuel', 'fuel']
        assert [e for e in events if e[0] == 'key'] == [
            ('key', 'm'), ('key', '1'), ('key', '0'), ('key', '7'), ('key', 'Enter')]
        assert ('witness', 'reconnected.png') in events and len(checks) == 2
    assert getattr(capture, 'habitat_reconnect_display', None) is None
    assert getattr(capture, 'habitat_reconnect_scope', None) is None


def test_habitat_native_power_keeps_processing_delivery_reconnect_move_order():
    from tools.viewer.selfplay import process_habitat_power
    events = []
    process_habitat_power(object.__new__(Native),
        lambda item: events.append(('processed', item)),
        lambda: events.append(('reconnect',)),
        lambda: events.append(('delivered',)),
        lambda target: events.append(('move', target)), 107)
    assert events == [('processed', 'Fuel rod'), ('delivered',),
                      ('reconnect',), ('move', 107)]


@pytest.mark.parametrize('failure', [None, 'missing', 'refused', 'duplicate', 'wrong_tool',
                                    'sound', 'witness', 'changed_after_witness', 'ambiguous',
                                    'repair_missing', 'repair_refused', 'repair_duplicate',
                                    'repair_wrong_tool', 'repair_sound', 'repair_witness',
                                    'reload_seat', 'reload_session', 'reload_agent', 'reload_zone',
                                    'reload_end', 'reload_rewind', 'damaged_end', 'damaged_zone',
                                    'repair_pointer_end', 'no_repair_input',
                                    'reconnected_witness', 'renewed_sound', 'renewed_audio'])
def test_reconnect_canonical_picker_keeps_real_events_evidence_and_receipt_sequence(
        tmp_path, monkeypatch, failure):
    import ast
    from io import StringIO
    from types import SimpleNamespace
    from tools.viewer import selfplay
    clock = fake_clock(monkeypatch)
    path = tmp_path / 'seat.jsonl'
    capture = Capture(path)
    events, mouse_events, key_events = [], [], []
    obs = {'tick': 10, 'agent': {'id': 0, 'zone': 100, 'inventory': [],
                               'last_action_outcome': {'result': 'success'}},
           'scenario_structure_progress': [{'zone_id': 107, 'built': False}],
           'scenario_structure_health_progress': [{'health_fraction': 1., 'required_fraction': .8}],
           'available_actions': {'can_repair': False}}
    def append(row):
        with path.open('a') as stream:
            stream.write(json.dumps(row) + '\n')
    def view():
        append({'type': 'view', 'obs': obs})
    append({'type': 'hello', 'seat': 0, 'session_id': 'reconnect-input-fixture'})
    view()
    choices = [('gather', 'gather obsidian'), ('process', 'process into ceramic'),
               ('gather', 'gather silica'), ('process', 'process into glass'),
               ('build', 'build comm relay'), ('repair', 'repair comm relay')]

    class Driver(Browser):
        def __init__(self):
            self.ui_log = StringIO()
            self.stage, self.opened, self.camera = 0, False, 'scene'
            self.witnessed, self.sound_checked, self.geometry_ready = False, False, True
            self.destination = ''
        def failing(self, name):
            return (self.stage == 4 and failure == name
                    or self.stage == 5 and failure == 'repair_' + name)
        def ui(self):
            # Live displayed snapshots advance between readiness samples.
            obs['tick'] += 1
            view()
            buttons = [{'key': 'B', 'label': 'ACTIONS', 'enabled': True,
                        'bounds': [10, 600, 80, 50]}]
            if self.opened:
                buttons.append({'key': '1', 'label': choices[self.stage][1],
                                'enabled': True, 'bounds': [30, 100, 300, 40]})
                if failure == 'ambiguous' and self.stage == 4:
                    buttons.append(dict(buttons[-1], key='2'))
            return {'displayed_tick': obs['tick'], 'displayed_zone': obs['agent']['zone'],
                    'camera': self.camera, 'ego_geometry_ready': self.geometry_ready,
                    'debrief': False, 'composer': None, 'buttons': buttons,
                    'menu_bounds': [20, 80, 360, 100] if self.opened else None}
        def emit(self, tool):
            events.append(('receipt', tool))
            target = tool in ('build', 'repair')
            if target and self.failing('missing'):
                return
            content = {'status': 'refused' if target and self.failing('refused') else 'queued'}
            row = {'type': 'result', 'tool': tool, 'turn_id': len(events),
                   'content': json.dumps(content)}
            if target and self.failing('wrong_tool'):
                row['tool'] = 'deposit'
            append(row)
            if target and self.failing('duplicate'):
                append(dict(row, turn_id=row['turn_id'] + 1))
        def call(self, method, **params):
            if method == 'Input.dispatchKeyEvent':
                key_events.append(params)
                if params['type'] == 'keyDown':
                    key = params['key']
                    if key == 'v':
                        self.camera = 'ego' if self.camera == 'scene' else 'scene'
                    elif key == 'm':
                        self.destination = ''
                    elif key.isdigit():
                        self.destination += key
                    elif key == 'Enter':
                        assert self.destination == '107' and self.stage == 4
                        self.emit('move_to')
                        obs['agent']['zone'] = 107
                        obs['tick'] += 10
                        view()
                return {}
            assert method == 'Input.dispatchMouseEvent'
            mouse_events.append(params)
            if self.stage == 5 and failure == 'repair_pointer_end' and params['type'] == 'mouseMoved':
                append({'type': 'end'})
            if params['type'] != 'mousePressed':
                return {}
            if params['y'] > 500:
                events.append(('open', self.stage))
                self.opened = True
                self.witnessed = self.sound_checked = False
                return {}
            assert self.opened and self.witnessed and self.sound_checked
            tool, _ = choices[self.stage]
            events.append(('choice', tool))
            self.emit(tool)
            if self.stage < 4:
                item = ['obsidian', 'ceramic', 'silica', 'glass'][self.stage]
                obs['agent']['inventory'] = [{'item': item, 'quantity': 5}]
            elif self.stage == 4:
                assert obs['agent']['zone'] == 107
                obs['scenario_structure_progress'][0]['built'] = True
            else:
                assert obs['available_actions']['can_repair']
                obs['scenario_structure_health_progress'][0]['health_fraction'] = 1.
            obs['tick'] += 10
            view()
            self.stage += 1
            self.opened = False
            return {}
        def check_menu_sound(self):
            events.append(('menu-sound', self.stage))
            if self.failing('sound'):
                raise RuntimeError('Lost menu sound evidence')
            self.sound_checked = True
        def screenshot(self, target):
            target.write_bytes(b'fixture image')
        def checked_screenshot(self, target, **kwargs):
            if self.failing('witness') or target.name == 'reconnected.png' and failure == 'reconnected_witness':
                raise RuntimeError('Lost menu witness')
            if target.name == 'damaged.png':
                assert obs['scenario_structure_health_progress'][0]['health_fraction'] == .65
                assert ('choice', 'repair') not in events
            if target.name == 'reconnected.png':
                assert ('receipt', 'repair') in events and clock[0] >= repair_ack[0] + 2
            UIInput.checked_screenshot(self, target, **kwargs)
            if target.name == 'damaged.png' and failure in ('damaged_end', 'damaged_zone'):
                if failure == 'damaged_end':
                    append({'type': 'end'})
                else:
                    obs['agent']['zone'] = 100
                    view()
            if self.opened:
                self.witnessed = True
                if self.stage == 4 and failure == 'changed_after_witness':
                    self.geometry_ready = False
        def reconnect(self):
            events.append(('reconnect',))
            assert ('image', 'constructed.png') in events
            append({'type': 'hello', 'seat': 1 if failure == 'reload_seat' else 0,
                    'session_id': 'foreign' if failure == 'reload_session' else 'reconnect-input-fixture'})
            obs['tick'] += -1 if failure == 'reload_rewind' else 16
            obs['agent']['id'] = 1 if failure == 'reload_agent' else 0
            obs['agent']['zone'] = 100 if failure == 'reload_zone' else 107
            obs['scenario_structure_health_progress'][0]['health_fraction'] = .65
            obs['available_actions']['can_repair'] = True
            self.camera = 'scene'
            view()
            if failure == 'reload_end':
                append({'type': 'end'})
        def displayed(self, *args):
            events.append(('displayed', self.stage))
            return UIInput.displayed(self, *args)
        def framed(self):
            assert ('receipt', 'repair') in events
            events.append(('framed',))
        def assert_viewport(self):
            events.append(('viewport',))
        def enable_sound(self, target):
            assert ('image', 'reconnected.png') in events
            assert target.name == 'reconnected-sound'
            events.append(('renewed-sound',))
            if failure == 'renewed_sound':
                raise RuntimeError('Lost renewed mixer checks')
        def check_audio_output(self, target, name=None):
            events.append(('audio-before' if name else 'audio-after',))
            if not name and failure == 'renewed_audio':
                raise RuntimeError('Lost renewed audio output')

    driver = Driver()
    monkeypatch.setattr(selfplay, 'check_image',
                        lambda target, **kwargs: events.append(('image', target.name)))
    tree = ast.parse(Path(selfplay.__file__).read_text())
    run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'run')
    bodies = [node for node in run.body if isinstance(node, ast.FunctionDef)
              and node.name in ('command', 'arrive', 'move', 'cargo', 'idle', 'pick', 'gather', 'process', 'view', 'reconnect')]
    ns = dict(vars(selfplay), driver=driver, capture=capture, checks=[], out=tmp_path,
              args=SimpleNamespace(mission='reconnect_expedition', enable_sound=True, pace=60))
    exec(compile(ast.fix_missing_locations(ast.Module(body=bodies, type_ignores=[])),
                 str(selfplay.__file__), 'exec'), ns)
    repair_ack = []
    original_ack = selfplay.ReconnectRepairDisplay.acknowledge
    def acknowledge(proof, receipt):
        original_ack(proof, receipt)
        repair_ack.append(clock[0])
    monkeypatch.setattr(selfplay.ReconnectRepairDisplay, 'acknowledge', acknowledge)
    if failure == 'no_repair_input':
        original_reconnect = ns['reconnect']
        ns['reconnect'] = lambda **kw: original_reconnect(before_inspection=lambda proof: None)
    main = next(node for node in run.body if isinstance(node, ast.Try))
    branch = next(node for node in ast.walk(main) if isinstance(node, ast.If)
                  and isinstance(node.test, ast.Compare)
                  and isinstance(node.test.left, ast.Attribute) and node.test.left.attr == 'mission'
                  and any(isinstance(value, ast.Constant) and value.value == 'reconnect_expedition'
                          for value in node.test.comparators))
    execute = compile(ast.fix_missing_locations(ast.Module(body=branch.body, type_ignores=[])),
                      str(selfplay.__file__), 'exec')
    if failure is not None:
        with pytest.raises(RuntimeError):
            exec(execute, ns)
        if failure in ('missing', 'refused', 'duplicate', 'wrong_tool', 'sound', 'witness',
                       'changed_after_witness', 'ambiguous'):
            assert ('reconnect',) not in events and ('choice', 'repair') not in events
        elif failure not in ('reconnected_witness', 'renewed_sound', 'renewed_audio'):
            assert ('image', 'reconnected.png') not in events and ('renewed-sound',) not in events
        if failure in ('reload_seat', 'reload_session', 'reload_agent', 'reload_zone',
                       'reload_end', 'reload_rewind', 'damaged_end', 'damaged_zone',
                       'repair_pointer_end', 'no_repair_input', 'repair_sound', 'repair_witness'):
            assert ('choice', 'repair') not in events
        if failure in ('sound', 'witness', 'changed_after_witness', 'ambiguous'):
            assert ('choice', 'build') not in events
    else:
        exec(execute, ns)
        assert [row['tool'] for row in capture.refresh() if row['type'] == 'result'] == [
            'gather', 'process', 'gather', 'process', 'move_to', 'build', 'repair']
        assert [event for event in events if event[0] == 'choice'] == [
            ('choice', tool) for tool, _ in choices]
        assert events.index(('image', 'damaged.png')) < events.index(('choice', 'repair'))
        assert len(ns['checks']) == 5
        assert len(mouse_events) == 36
        assert events.index(('receipt', 'repair')) < events.index(('image', 'reconnected.png'))
        assert events.index(('image', 'reconnected.png')) < events.index(('renewed-sound',))
        assert events.index(('renewed-sound',)) < events.index(('audio-after',))
        assert events.index(('menu-sound', 5)) < events.index(('choice', 'repair'))
        assert ns['checks'][-1] == 'quake damage and repair using creator material'
    # Each real picker gesture still emits all three events, including release.
    expected_mouse = ['mouseMoved', 'mousePressed', 'mouseReleased'] * (len(mouse_events) // 3)
    if failure == 'repair_pointer_end':
        expected_mouse.append('mouseMoved')
    assert [event['type'] for event in mouse_events] == expected_mouse
    move_keys = [event for event in key_events if event['key'] != 'v']
    assert [(event['type'], event['key']) for event in move_keys] == [
        (kind, key) for key in ['m', '1', '0', '7', 'Enter'] for kind in ('keyDown', 'keyUp')]


@pytest.mark.parametrize('change', ['inactive', 'used', 'unrecorded', 'wrong_tool', 'refused'])
def test_reconnect_repair_boundary_requires_its_active_recorded_receipt(tmp_path, monkeypatch, change):
    from tools.viewer.selfplay import ReconnectRepairDisplay
    fake_clock(monkeypatch)
    capture = reconnect_picker_capture(tmp_path)
    proof = ReconnectRepairDisplay(object(), capture)
    receipt = {'type': 'result', 'tool': 'repair', 'content': '{"status":"queued"}'}
    if change == 'wrong_tool':
        receipt['tool'] = 'build'
    if change == 'refused':
        receipt['content'] = '{"status":"refused"}'
    if change != 'unrecorded':
        with capture.path.open('a') as stream:
            stream.write(json.dumps(receipt) + '\n')
    if change == 'inactive':
        proof.active = False
    if change == 'used':
        proof.used = True
    with pytest.raises(RuntimeError, match='unique accepted receipt'):
        proof.acknowledge(receipt)


def test_checked_screenshot_retains_repeated_menu_images_and_completion_clocks(tmp_path, monkeypatch):
    import base64
    clock = fake_clock(monkeypatch)
    witnesses, validations = [], []
    def validate(path, **kwargs):
        validations.append(path.name)
        clock[0] += .15
    monkeypatch.setattr('tools.viewer.selfplay.check_image', validate)
    class Video:
        def witness(self, path, field):
            witnesses.append((path, clock[0], field))
    class Driver(Browser):
        video = Video()
        payload = b'power-menu'
        def __init__(self):
            pass
        def ui(self):
            return {'camera': 'scene', 'displayed_tick': 100}
        def call(self, method, **params):
            assert method == 'Page.captureScreenshot' and params == {'format': 'png'}
            return {'data': base64.b64encode(self.payload).decode()}
    driver = Driver()
    first = driver.checked_screenshot(tmp_path / 'orders-menu.png')
    clock[0] = 5
    driver.payload = b'biofilter-menu'
    second = driver.checked_screenshot(tmp_path / 'orders-menu.png')
    assert first == tmp_path / 'orders-menu.png'
    assert second == tmp_path / 'orders-menu-2.png'
    assert first.read_bytes() == b'power-menu' and second.read_bytes() == b'biofilter-menu'
    assert witnesses == [(first, .15, False), (second, 5.15, False)]
    assert validations == [first.name, second.name]


def test_browser_screenshot_rejects_collision_with_retained_image(tmp_path):
    import base64
    target = tmp_path / 'orders-menu.png'
    target.write_bytes(b'accepted-menu')
    class Driver(Browser):
        def __init__(self):
            pass
        def call(self, method, **params):
            assert method == 'Page.captureScreenshot'
            return {'data': base64.b64encode(b'new-menu').decode()}
    with pytest.raises(FileExistsError):
        Driver().screenshot(target)
    assert target.read_bytes() == b'accepted-menu'


def test_checked_screenshot_preserves_real_slow_validation_clock(tmp_path, monkeypatch):
    clock = fake_clock(monkeypatch)
    witnesses = []
    def validate(path, **kwargs):
        clock[0] += .25
    monkeypatch.setattr('tools.viewer.selfplay.check_image', validate)
    class Video:
        def witness(self, path, field):
            witnesses.append(clock[0])
    class Driver(UIInput):
        video = Video()
        def ui(self):
            return {'camera': 'scene', 'displayed_tick': 100}
        def screenshot(self, path):
            path.write_bytes(b'actual-shot')
    result = Driver().checked_screenshot(tmp_path / 'ready.png')
    assert result == tmp_path / 'ready.png' and witnesses == [.25]


def test_checked_screenshot_keeps_failed_validation_image_before_retry(tmp_path, monkeypatch):
    import base64
    fake_clock(monkeypatch)
    shots = []
    def validate(path, **kwargs):
        if len(shots) == 1:
            raise RuntimeError('Blank first image')
    monkeypatch.setattr('tools.viewer.selfplay.check_image', validate)
    class Driver(Browser):
        def __init__(self):
            pass
        def ui(self):
            return {'camera': 'scene', 'displayed_tick': 100}
        def call(self, method, **params):
            shots.append(len(shots) + 1)
            return {'data': base64.b64encode(str(shots[-1]).encode()).decode()}
    target = Driver().checked_screenshot(tmp_path / 'ready.png')
    assert target.read_bytes() == b'2'
    assert [p.read_bytes() for p in tmp_path.glob('ready-incomplete-*.png')] == [b'1']


@pytest.mark.parametrize('collision', [False, True])
def test_native_screenshot_destroys_image_after_save_or_collision(tmp_path, collision):
    import ctypes as C
    from types import SimpleNamespace
    from PIL import Image
    class Header(C.Structure):
        _fields_ = [('width', C.c_int), ('height', C.c_int), ('xoffset', C.c_int),
                    ('format', C.c_int), ('data', C.c_void_p), ('byte_order', C.c_int),
                    ('bitmap_unit', C.c_int), ('bitmap_bit_order', C.c_int),
                    ('bitmap_pad', C.c_int), ('depth', C.c_int),
                    ('bytes_per_line', C.c_int), ('bits_per_pixel', C.c_int)]
    pixels = C.create_string_buffer(bytes([0, 0, 255, 0]))
    header = Header(width=1, height=1, data=C.cast(pixels, C.c_void_p),
                    byte_order=0, bytes_per_line=4, bits_per_pixel=32)
    image = C.pointer(header)
    destroyed = []
    def geometry(*args):
        args[5]._obj.value = args[6]._obj.value = 1
    driver = Native.__new__(Native)
    driver.display, driver.window = None, 1
    driver.x = SimpleNamespace(XGetGeometry=geometry,
                               XGetImage=lambda *args: image,
                               XDestroyImage=lambda value: destroyed.append(value))
    target = tmp_path / 'native.png'
    if collision:
        target.write_bytes(b'original')
        with pytest.raises(FileExistsError):
            driver.screenshot(target)
        assert target.read_bytes() == b'original'
    else:
        driver.screenshot(target)
        with Image.open(target) as result:
            assert result.getpixel((0, 0)) == (255, 0, 0)
    assert destroyed == [image]


@pytest.mark.parametrize('failure', [None, 'pending', 'finished', 'foreign_scientist',
                                    'wrong_kind', 'rejected', 'already_done',
                                    'old_tick', 'cargo_at_interrupt', 'late_cargo',
                                    'stale_gather', 'different_node'])
def test_supply_interruption_needs_observed_inflight_work_and_redispatch(failure):
    from types import SimpleNamespace
    from tools.viewer.selfplay import interrupt_supply_gather

    inventory = [{'item': None, 'quantity': 0}]
    initial = {'tick': 10, 'agent': {'id': 0, 'inventory': inventory}}
    state = [copy.deepcopy(initial)]
    rows = []
    events = []

    def wait(predicate, label, **kwargs):
        result = predicate()
        if not result:
            raise RuntimeError(label)
        return result

    def command(keys, tool, *, urgent=False):
        assert urgent == (tool == "move_to")
        events.append((keys, tool))
        if tool == 'gather':
            state[0] = {'tick': 11, 'agent': {'id': 0, 'inventory': inventory,
                        'last_action_outcome': {'result': ('success' if failure == 'finished'
                                                         else 'pending' if failure == 'pending' else 'started'),
                                               'outcome_tick': 9 if failure == 'stale_gather' else 11,
                                               'action_executed': {'action_type': 'gather',
                                                                  'target': 8 if failure == 'different_node' else 7}}}}
            return {'tool': 'gather', 'arguments': {'resource_node': 7},
                    'content': json.dumps({'status': 'queued', 'received_tick': 10})}
        else:
            outcome = {'action_executed': {'action_type': 'gather' if failure == 'wrong_kind' else 'move'},
                       'result': ('failed' if failure == 'rejected'
                                  else 'success' if failure == 'already_done' else 'pending')}
            state[0] = {'tick': 10 if failure == 'old_tick' else 14,
                        'agent': {'id': 1 if failure == 'foreign_scientist' else 0,
                                  'inventory': [{'item': 'GeothermalOre', 'quantity': 1}]
                                  if failure == 'cargo_at_interrupt' else inventory,
                                  'last_action_outcome': outcome}}
            rows.append({'type': 'view', 'obs': state[0]})

    def arrive(zone):
        events.append(('arrive', zone))
        if failure == 'late_cargo':
            state[0] = copy.deepcopy(state[0])
            state[0]['agent']['inventory'] = [{'item': 'GeothermalOre', 'quantity': 1}]

    capture = SimpleNamespace(obs=lambda: state[0], refresh=lambda: rows, wait=wait)
    if failure not in (None, 'pending'):
        with pytest.raises(RuntimeError):
            interrupt_supply_gather(capture, command, arrive, 100)
        if failure in ('finished', 'stale_gather', 'different_node'):
            assert events == [(['g'], 'gather')]
    else:
        interrupt_supply_gather(capture, command, arrive, 100)
        assert events == [(['g'], 'gather'), (['m', '1', '0', '0', 'Enter'], 'move_to'),
                          ('arrive', 100)]


@pytest.mark.parametrize('delta,steps', [(-120, -3), (120, 3), (-1, -1), (1, 1), (0, None)])
def test_native_wheel_uses_the_owned_compositor_vertical_axis(delta, steps):
    from tools.viewer.native_input import MutterInput
    driver = MutterInput.__new__(MutterInput)
    calls = []
    driver._session = lambda *args: calls.append(args)
    driver.scroll(delta)
    assert calls == ([] if steps is None else [('NotifyPointerAxisDiscrete', f'(uint32 0, int32 {steps})')])


@pytest.mark.parametrize('delta', [float('nan'), float('inf'), -float('inf'), True, '120'])
def test_native_wheel_rejects_invalid_input_before_dispatch(delta):
    from tools.viewer.native_input import MutterInput
    driver = MutterInput.__new__(MutterInput)
    driver._session = lambda *args: pytest.fail('invalid wheel input was dispatched')
    with pytest.raises(ValueError, match='finite'):
        driver.scroll(delta)


def test_native_wheel_moves_the_owned_pointer_before_sending_axis(monkeypatch):
    from types import SimpleNamespace
    driver = Native.__new__(Native)
    calls = []
    driver.move_pointer = lambda x, y: calls.append(('move', x, y))
    driver.native_input = SimpleNamespace(scroll=lambda delta: calls.append(('scroll', delta)))
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    driver.scroll(400, 300, -120)
    assert calls == [('move', 400, 300), ('scroll', -120)]


def test_wheel_point_avoids_the_hud_and_rejects_a_covered_world():
    from tools.viewer.selfplay import wheel_world_point
    state = {'viewport': [900, 650], 'menu_bounds': [350, 300, 150, 150]}
    x, y = wheel_world_point(state)
    assert not (338 <= x <= 512 and 288 <= y <= 462)
    state['menu_bounds'] = [0, 0, 900, 650]
    with pytest.raises(RuntimeError, match='exposed world'):
        wheel_world_point(state)
    with pytest.raises(RuntimeError, match='finite viewport'):
        wheel_world_point({'viewport': [float('nan'), 650]})


@pytest.mark.parametrize('failure', [None, 'scene_tick', 'scene_zone', 'scene_camera', 'scene_viewport',
                                     'ego_pose', 'ego_tick', 'ego_camera', 'ego_missing_pose', 'ego_invalid_pose', 'command', 'error'])
def test_wheel_exercise_preserves_frame_and_commands_and_records_visual_witnesses(tmp_path, monkeypatch, failure):
    from tools.viewer.selfplay import exercise_wheel
    monkeypatch.setattr('tools.viewer.selfplay.time.sleep', lambda _: None)
    rows = []
    class Capture:
        def refresh(self):
            return rows
    class Driver:
        def __init__(self):
            self.state = {'camera': 'ego', 'displayed_tick': 0, 'displayed_zone': 4,
                          'viewport': [900, 650], 'pose': {'eye': [0, 14, 0], 'forward': [0, 0, -1]}}
            self.events = []
            self.images = []
        def ui(self):
            return copy.deepcopy(self.state)
        def set_view(self, ego, capture):
            self.state['camera'] = 'ego' if ego else 'scene'
            if ego and failure == 'ego_missing_pose':
                self.state['pose'] = {}
            if ego and failure == 'ego_invalid_pose':
                self.state['pose']['eye'][1] = float('nan')
        def framed(self):
            pass
        def checked_screenshot(self, path, *, field):
            assert field
            self.images.append(path.name)
        def scroll(self, x, y, delta):
            mode = self.state['camera']
            self.events.append((mode, x, y, delta))
            if failure == mode + '_tick':
                self.state['displayed_tick'] = 1
            if failure == mode + '_camera':
                self.state['camera'] = 'loading'
            if failure == 'scene_zone' and mode == 'scene':
                self.state['displayed_zone'] = 5
            if failure == 'scene_viewport' and mode == 'scene':
                self.state['viewport'] = [640, 480]
            if failure == 'ego_pose' and mode == 'ego':
                self.state['pose']['eye'][1] = 15
            if failure == 'command':
                rows.append({'type': 'result'})
            if failure == 'error':
                rows.append({'type': 'error', 'message_type': 'command'})
    driver = Driver()
    if failure:
        with pytest.raises(RuntimeError):
            exercise_wheel(driver, Capture(), tmp_path)
        assert not (tmp_path / 'wheel-input.json').exists()
    else:
        exercise_wheel(driver, Capture(), tmp_path)
        assert [e[0] for e in driver.events] == ['scene', 'scene', 'ego', 'ego']
        assert [e[3] for e in driver.events] == [-120, 120, -120, 120]
        assert driver.images == ['wheel-scene-before.png', 'wheel-scene-in.png',
                                 'wheel-scene-out.png', 'wheel-ego.png']
        record = json.loads((tmp_path / 'wheel-input.json').read_text())
        assert record['world_commands'] == 0 and len(record['events']) == 4
        assert 'independent' in record['scene_zoom_acceptance']
        assert driver.ui()['camera'] == 'ego'

#!/usr/bin/env python3
"""Optional four-scientist supply demonstration through real displayed controls.

Used only by selfplay's explicit creator-world hook. The canonical schedules are
unchanged. No command is injected into the host, bridge or simulator.
"""
from __future__ import annotations

import json
import math
import hashlib
from pathlib import Path

LOADED_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

NAMES = ('Fourier', 'Kepler', 'Margulis', 'Wegener')
GOODS = {'HeatCell', 'FuelRod', 'FilterCompound'}
RAW_LABELS = {'CryoCrystal': 'cryo crystal', 'GeothermalOre': 'geothermal ore'}


def busy(obs):
    agent = obs.get('agent', {})
    return ((agent.get('location') or {}).get('kind') == 'on_route'
            or (agent.get('last_action_outcome') or {}).get('result')
            in ('started', 'pending', 'in_progress'))


def validate_options(args):
    if (args.mission != 'first_supply' or args.config is None or args.seat is not None
            or args.scripted_crew or args.test_pings):
        raise ValueError('--crew-demo requires an explicit first_supply creator config and commander grant')


def check_grant(hello):
    controller = hello.get('controller') or {}
    crew = controller.get('scientists')
    if (crew != [0, 1, 2, 3] or any(type(k) is not int for k in crew)
            or type(hello.get('seat')) is not int or hello['seat'] not in crew
            or not isinstance(hello.get('session_id'), str) or not hello['session_id']
            or not isinstance(controller.get('name'), str) or not controller['name']):
        raise RuntimeError('Crew demonstration requires the current four-scientist commander grant')
    return hello['session_id'], controller['name']


def goal_requirements(obs):
    goals = {}
    for row in obs.get('scenario_item_progress', []):
        required = row.get('required')
        if (row.get('item') in goals or type(required) not in (int, float)
                or not math.isfinite(required) or required <= 0):
            raise RuntimeError('Supply demonstration requires finite positive item goals')
        goals[row.get('item')] = required
    if set(goals) != GOODS:
        raise RuntimeError('Supply demonstration requires the existing three supply goals')
    return goals


def field_site(obs, raw, home):
    """Select a resource in the current public world, never the private config."""
    sites = [zone['zone_id'] for zone in obs.get('world', [])
             if type(zone.get('zone_id')) is int and zone['zone_id'] != home
             and any(r.get('type') == raw and r.get('accessible') is True
                     and type(r.get('quantity')) in (int, float)
                     and math.isfinite(r['quantity']) and r['quantity'] > 0
                     for r in zone.get('resources', []))]
    if not sites:
        raise RuntimeError(f'No currently observed accessible field site for {raw}')
    return min(sites)


def check_receipt(row, tool, arguments, scientist):
    try:
        body = json.loads(row['content'])
    except (KeyError, TypeError, ValueError) as error:
        raise RuntimeError('Missing or malformed UI command receipt') from error
    if (row.get('type') != 'result' or row.get('tool') != tool
            or not exact_arguments(row.get('arguments'), arguments)
            or type(row.get('turn_id')) is not int or row['turn_id'] < 0
            or body.get('command_id') != str(row['turn_id'])
            or body.get('status') != 'queued' or body.get('error')
            or not exact_arguments(body.get('request'), {'scientist': scientist, 'tool': tool,
                                                         'arguments': arguments})
            or type(body.get('received_tick')) is not int or body['received_tick'] < 0):
        raise RuntimeError(f'UI receipt does not match scientist {scientist} {tool}')
    return body['received_tick']


def exact_arguments(actual, expected):
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            exact_arguments(actual[key], value) for key, value in expected.items())
    return actual == expected


class UICommands:
    """The reusable hook: only real UI input and its current public receipts."""
    def __init__(self, driver, capture, selector, timeout=30):
        self.driver, self.capture, self.timeout = driver, capture, timeout
        # Use the invoking runner's selector. When selfplay runs as __main__,
        # importing its Native class again would create a different class and
        # incorrectly select the browser path for real native input.
        self.selector = selector
        self.identity = check_grant(capture.latest('hello') or {})
        self.commands = []

    def obs(self):
        hello = self.capture.latest('hello') or {}
        if check_grant(hello) != self.identity:
            raise RuntimeError('Commander session changed during crew demonstration')
        obs = self.capture.obs()
        if (type(obs.get('agent', {}).get('id')) is not int
                or obs['agent']['id'] != hello['seat']):
            raise RuntimeError('Public observation belongs to a different selected scientist')
        return obs

    def wait(self, predicate, label):
        return self.capture.wait(predicate, label, timeout=self.timeout)

    def select(self, owner):
        self.selector(owner, NAMES[owner])
        self.wait(lambda: self.capture.obs().get('agent', {}).get('id') == owner,
                  f'{NAMES[owner]} public observation')
        self.obs()

    def accept(self, row, tool, arguments, owner):
        tick = check_receipt(row, tool, arguments, owner)
        self.obs()
        self.commands.append({'scientist': owner, 'tool': tool, 'arguments': arguments,
                              'turn_id': row['turn_id'], 'received_tick': tick})
        return tick

    def pick(self, label, tool, arguments, *, menu='Actions'):
        owner = self.obs()['agent']['id']
        self.driver.displayed(self.obs()['tick'])
        offset = len(self.capture.refresh())
        self.driver.press(self.driver.button(menu))
        self.driver.choose(label)
        row = self.capture.single_receipt(
            offset, tool, validate=lambda result: check_receipt(result, tool, arguments, owner))
        return self.accept(row, tool, arguments, owner)

    def supply(self, lane):
        return self.pick(f'Supply {lane}:', 'standing_order',
                         {'kind': 'supply_trip', 'lane': lane}, menu='Orders')

    def begin_move(self, zone):
        obs = self.obs()
        if (type(zone) is not int or obs.get('available_actions', {}).get('can_move') is not True
                or not any(row.get('zone_id') == zone for row in obs.get('world', []))):
            raise RuntimeError('Move destination is not in the current public world or move is unavailable')
        owner = obs['agent']['id']
        self.driver.displayed(obs['tick'])
        offset = len(self.capture.refresh())
        for key in ['m', *str(zone), 'Enter']:
            self.driver.key(key)
        arguments = {'target_zone': zone}
        row = self.capture.single_receipt(
            offset, 'move_to',
            validate=lambda result: check_receipt(result, 'move_to', arguments, owner))
        return self.accept(row, 'move_to', arguments, owner)

    def arrive(self, zone):
        self.wait(lambda: self.obs()['agent'].get('zone') == zone and not busy(self.obs()),
                  f'actual arrival in zone {zone}')
        self.driver.displayed(self.obs()['tick'], zone)

    def move(self, zone):
        tick = self.begin_move(zone)
        self.arrive(zone)
        return tick

    def inventory(self, raw):
        return sum(slot.get('quantity', 0) for slot in self.obs()['agent'].get('inventory', [])
                   if slot.get('item') == raw)

    def gather(self, raw):
        obs = self.obs()
        choices = [row for row in obs.get('available_actions', {}).get('can_gather', [])
                   if row.get('resource_type') == raw and type(row.get('node_id')) is int]
        if len(choices) != 1:
            raise RuntimeError(f'No unique currently offered {raw} gather')
        before = self.inventory(raw)
        self.pick(('gather', RAW_LABELS[raw]), 'gather', {'resource_node': choices[0]['node_id']})
        self.wait(lambda: self.inventory(raw) > before and not busy(self.obs()),
                  f'completed actual {raw} gather')

    def process_heat(self):
        obs = self.obs()
        slots = [row['slot'] for row in obs['agent'].get('inventory', [])
                 if row.get('item') == 'GeothermalOre' and row.get('quantity', 0) > 0
                 and type(row.get('slot')) is int]
        choices = [(row['station_id'], slot)
                   for row in obs.get('available_actions', {}).get('can_process', [])
                   if type(row.get('station_id')) is int
                   for slot in row.get('processable_inventory_slots', [])
                   if type(slot) is int and slot in slots]
        if len(choices) != 1:
            raise RuntimeError('No unique currently offered HeatCell process')
        station, slot = choices[0]
        arguments = {'station': station, 'input_slot': slot}
        before = self.inventory('HeatCell')
        self.pick(('process', 'geothermal ore'), 'process', arguments)
        self.wait(lambda: self.inventory('HeatCell') > before and not busy(self.obs()),
                  'completed actual HeatCell process')

    def deposit_heat(self):
        obs = self.obs()
        slots = [row['slot'] for row in obs['agent'].get('inventory', [])
                 if row.get('item') == 'HeatCell' and row.get('quantity', 0) > 0
                 and type(row.get('slot')) is int]
        choices = [(row['target_id'], slot)
                   for row in obs.get('available_actions', {}).get('can_deposit', [])
                   if type(row.get('target_id')) is int and 'HeatCell' in row.get('accepts', [])
                   for slot in row.get('depositable_inventory_slots', [])
                   if type(slot) is int and slot in slots]
        if len(choices) != 1:
            raise RuntimeError('No unique currently offered HeatCell deposit')
        target, slot = choices[0]
        self.pick(('deposit', 'Heat cell'), 'deposit',
                  {'slot': slot, 'target': target})


def demonstrate(controls):
    """Schedule early companions and actual Wegener field work before final heat delivery."""
    initial = controls.obs()
    requirements = goal_requirements(initial)
    home = initial.get('agent', {}).get('zone')
    if type(home) is not int or busy(initial):
        raise RuntimeError('Crew demonstration must start idle at its observed home zone')
    if initial['agent']['id'] != 0:
        raise RuntimeError('Crew demonstration must start with Fourier selected')
    controls.select(1)
    power = controls.supply('power')
    controls.select(2)
    bio = controls.supply('biofilter')
    controls.select(3)
    wegener = field_site(controls.obs(), 'CryoCrystal', home)
    controls.begin_move(wegener)
    controls.select(0)
    thermal = field_site(controls.obs(), 'GeothermalOre', home)
    departed = controls.move(thermal)
    if max(power, bio) >= departed:
        raise RuntimeError('Teammate supply orders were not received before Fourier departed')
    controls.gather('GeothermalOre')
    controls.move(home)
    controls.process_heat()
    # Heat is the last manual goal: do not finish the mission before Wegener's
    # genuine offered gather and return can occur.
    controls.select(3)
    controls.arrive(wegener)
    controls.gather('CryoCrystal')
    controls.move(home)
    controls.select(0)
    if goal_requirements(controls.obs()) != requirements:
        raise RuntimeError('Supply goal requirements changed during demonstration')
    controls.deposit_heat()
    return {'schedule': 'early teammate supply and Wegener field gather/return',
            'queued_power_tick': power, 'queued_biofilter_tick': bio,
            'fourier_departure_tick': departed, 'wegener_field_zone': wegener,
            'goal_requirements': requirements,
            'limit': 'Commands and observed completion only; rendered travel and mission win require actual capture'}


def run_hook(driver, capture, selector, out, timeout=30):
    """Concrete runner consumer; preserve partial commands on any refusal."""
    controls = None
    result = {'status': 'refused', 'limit': 'No rendered acceptance from input receipts'}
    try:
        controls = UICommands(driver, capture, selector, timeout)
        result.update(demonstrate(controls), status='schedule-complete')
        return result
    except BaseException as error:
        result['failure'] = str(error)
        raise
    finally:
        result['commands'] = controls.commands if controls else []
        (out / 'crew-demo.json').write_text(json.dumps(result, indent=2) + '\n')

#!/usr/bin/env python3
"""Exercise real native or browser input against a fresh local mission.

No commands are injected into the bridge, Desk, or sim. Decisions read only the
controller's recorded observations; keys and clicks use XTEST or Chrome CDP.
Failures retain screenshots and action/seat records under the output directory.
"""
from __future__ import annotations

import argparse
import base64
import ctypes as C
import ctypes.util
import json
import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import threading
import tomllib
import urllib.request
from urllib.parse import urlencode
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from tools.viewer.cleanup import Teardown, die_with_parent
from tools.viewer.cdp import Connection as CDPConnection, PublicLogs, CallDeadline, prepare_viewport
from tools.viewer import presentation_input

LOADED_RUNNER_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def stop(process):
    if process and process.poll() is None:
        teardown = Teardown()
        teardown.attempt('Signal owned process', lambda: process.send_signal(signal.SIGINT), timeout=2)
        def kill():
            count = len(teardown.errors)
            teardown.attempt('Kill owned process', process.kill, timeout=2)
            if len(teardown.errors) != count:
                teardown.attempt('Retry owned process kill', process.kill, timeout=2)
        if teardown.errors:
            kill()
        code = teardown.attempt('Wait for owned process', lambda: process.wait(timeout=5), timeout=6)
        if code is None:
            kill()
            teardown.attempt('Reap owned process', lambda: process.wait(timeout=5), timeout=6)
        # A graceful timeout is expected when stopping a hung child. Once it is
        # killed and reaped, preserve other failures but accept that fallback.
        if isinstance(teardown.first, subprocess.TimeoutExpired) and len(teardown.errors) == 1:
            return
        teardown.raise_first()


class Capture:
    def __init__(self, path):
        self.path = path
        self.rows = []
        self.offset = 0
        self.pending = False

    def refresh(self):
        self.pending = False
        if self.path.exists():
            with self.path.open() as stream:
                stream.seek(self.offset)
                while line := stream.readline():
                    if not line.endswith('\n'):
                        self.pending = True
                        break
                    self.rows.append(json.loads(line))
                    self.offset = stream.tell()
        return self.rows

    def latest(self, kind):
        return next((r for r in reversed(self.refresh()) if r['type'] == kind), None)

    def wait(self, predicate, label, timeout=15):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self.refresh()
            with CallDeadline(deadline):
                value = predicate()
            if value and time.monotonic() < deadline:
                return value
            time.sleep(.1)
        raise RuntimeError(f'No {label} within {timeout:g} seconds')

    def obs(self):
        return (self.latest('view') or {}).get('obs', {})

    def receipt(self, offset, tool):
        def found():
            for row in self.rows[offset:]:
                if row['type'] == 'error' and row.get('message_type') == 'command':
                    raise RuntimeError(f'{tool} command failed: {row.get("text", row)}')
                if row['type'] == 'result' and row['tool'] == tool:
                    content = json.loads(row['content'])
                    if content.get('status') in ('rejected', 'refused', 'error') or content.get('error'):
                        raise RuntimeError(f'{tool} was rejected: {content}')
                    return row
        return self.wait(found, f'{tool} UI receipt')

    def single_receipt(self, offset, tool, *, validate=None):
        row = self.receipt(offset, tool)
        # A UI action may close its menu on press, then leak a second command
        # from the release. Observe the complete click before the next input.
        time.sleep(.4)
        if any(r['type'] == 'error' and r.get('message_type') == 'command'
               for r in self.refresh()[offset:]):
            raise RuntimeError(f'{tool} UI gesture produced a command error')
        results = [r for r in self.refresh()[offset:] if r['type'] == 'result']
        # Continuous play updates the original result as a radio signal lands
        # and arrives. These are one command only when identity and arguments
        # match; a second command, even for the same tool, remains a failure.
        if any((r.get('turn_id'), r['tool'], r.get('arguments')) !=
               (row.get('turn_id'), tool, row.get('arguments')) for r in results):
            raise RuntimeError(f'{tool} UI gesture also submitted commands: '
                               f'{[(r.get("turn_id"), r["tool"]) for r in results]}')
        if len(results) > 1 and not isinstance(row.get('turn_id'), int):
            raise RuntimeError(f'{tool} result updates have no command identity')
        if validate is not None:
            for result in results:
                validate(result)
        return row

    def ping_delivery(self, offset, command, before_tick):
        def found():
            for row in self.rows[offset:]:
                if (row['type'] != 'result' or row.get('tool') != 'send_message'
                        or row.get('turn_id') != command.get('turn_id')
                        or row.get('arguments') != command.get('arguments')):
                    continue
                content = json.loads(row['content'])
                for receipt in content.get('sent', []):
                    if (receipt.get('kind') == 'ping' and receipt.get('tick', -1) > before_tick
                            and receipt.get('status') == 'delivered' and receipt.get('delivered_to')):
                        return receipt
            return None
        return self.wait(found, 'actual ping delivery for the submitted command')


def parse_ui_line(line):
    """Read the opt-in rendered-control log without accepting unrelated output."""
    marker = 'THAW_UI '
    if marker not in line:
        return None
    value, _ = json.JSONDecoder().raw_decode(line.split(marker, 1)[1])
    if not isinstance(value.get('buttons'), list):
        raise RuntimeError('Invalid viewer UI probe')
    return value


def parse_evidence_line(line):
    """Read actual laid-out public text, without consulting spectator state."""
    marker = 'THAW_EVIDENCE '
    if marker not in line:
        return None
    value, _ = json.JSONDecoder().raw_decode(line.split(marker, 1)[1])
    if not isinstance(value.get('buttons'), list):
        raise RuntimeError('Invalid evidence UI probe')
    return value


def client_class_matches(names, executable):
    return Path(executable).name in names


def canvas_focus_point(canvas, start):
    """Focus inside the actual canvas without pressing its Start control."""
    if len(canvas) != 4 or len(start) != 4 or not all(math.isfinite(v) for v in (*canvas, *start)):
        raise RuntimeError('Invalid canvas or Start bounds')
    x, y, width, height = canvas
    left, top, w, h = start
    if min(width, height, w, h) <= 0:
        raise RuntimeError('Empty canvas or Start bounds')
    dx, dy = min(8, width / 4), min(8, height / 4)
    for px, py in ((x + width - dx, y + height / 2), (x + dx, y + height / 2),
                   (x + width / 2, y + dy), (x + width / 2, y + height - dy)):
        if not (left <= px <= left + w and top <= py <= top + h):
            return px, py
    raise RuntimeError('No canvas focus point outside Start')


def wheel_world_point(state):
    """Use exposed world pixels rather than a scrolling HUD control."""
    width, height = state.get('viewport') or (0, 0)
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in (width, height)):
        raise RuntimeError('Wheel check has no finite viewport')
    panels = [state[k] for k in ('menu_bounds', 'minimap_bounds', 'scientist_card_bounds',
              'team_channel_bounds', 'clock_bounds') if state.get(k)]
    panels += [b['bounds'] for b in state.get('buttons', []) if b.get('bounds')]
    for fx, fy in ((.45, .55), (.35, .45), (.55, .45), (.3, .65), (.6, .65)):
        x, y = width * fx, height * fy
        if not any(left - 12 <= x <= left + w + 12 and top - 12 <= y <= top + h + 12
                   for left, top, w, h in panels):
            return x, y
    raise RuntimeError('Wheel check has no exposed world point')


def exercise_wheel(driver, capture, out):
    """Record real scene zoom for visual review; first person ignores wheel."""
    original = driver.ui().get('camera')
    offset = len(capture.refresh())
    driver.set_view(False, capture)
    driver.framed()
    time.sleep(.8)
    before = driver.ui()
    identity = {k: before.get(k) for k in ('camera', 'displayed_tick', 'displayed_zone', 'viewport')}
    if (type(identity['displayed_tick']) is not int or type(identity['displayed_zone']) is not int
            or identity['camera'] not in ('scene', 'follow', 'full', 'free')):
        raise RuntimeError('Wheel check needs the displayed map camera')
    records = []
    driver.checked_screenshot(out / 'wheel-scene-before.png', field=True)
    for name, delta in [('in', -120), ('out', 120)]:
        x, y = wheel_world_point(driver.ui())
        driver.scroll(x, y, delta)
        time.sleep(.8)
        after = driver.ui()
        if any(after.get(k) != value for k, value in identity.items()):
            raise RuntimeError('Scene wheel check crossed a camera, tick, zone or viewport boundary')
        driver.checked_screenshot(out / f'wheel-scene-{name}.png', field=True)
        records.append({'view': 'scene', 'direction': name, 'event': [x, y, delta], 'state': after})
    driver.set_view(True, capture)
    time.sleep(.5)
    before = driver.ui()
    pose = before.get('pose') or {}
    coordinates = [*pose.get('eye', []), *pose.get('forward', [])]
    if (before.get('camera') != 'ego' or len(coordinates) != 6
            or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in coordinates)):
        raise RuntimeError('Wheel check needs the displayed helmet pose')
    for delta in (-120, 120):
        x, y = wheel_world_point(driver.ui())
        driver.scroll(x, y, delta)
        time.sleep(.3)
        after = driver.ui()
        if (after.get('camera') != 'ego' or after.get('pose') != before['pose']
                or after.get('displayed_tick') != before.get('displayed_tick')
                or after.get('displayed_zone') != before.get('displayed_zone')):
            raise RuntimeError('Helmet wheel input changed its fixed pose or mission frame')
        records.append({'view': 'ego', 'event': [x, y, delta], 'state': after})
    driver.checked_screenshot(out / 'wheel-ego.png', field=True)
    driver.set_view(original == 'ego', capture)
    require_no_commands(capture, offset)
    (out / 'wheel-input.json').write_text(json.dumps({
        'input_driver': type(driver).__name__, 'events': records,
        'scene_zoom_acceptance': 'independent before/in/out image and full-video review required',
        'world_commands': 0,
    }, indent=2) + '\n')


def check_evidence(state, expected):
    """A recorded fact counts only when its rendered text fits the drawer."""
    evidence = state.get('evidence') or {}
    card, body = evidence.get('bounds'), evidence.get('body')
    if not card or not body or not all(word in body.get('text', '') for word in expected):
        raise RuntimeError('Expected public evidence is not displayed')
    def contains(outer, inner):
        if len(outer) != 4 or len(inner) != 4 or not all(math.isfinite(v) for v in (*outer, *inner)):
            return False
        x, y, w, h = outer
        a, b, width, height = inner
        return (w > 0 and h > 0 and width > 0 and height > 0
                and x - .5 <= a and y - .5 <= b
                and a + width <= x + w + .5 and b + height <= y + h + .5)
    def overlaps(a, b):
        x, y, w, h = a
        left, top, width, height = b
        return min(x + w, left + width) > max(x, left) and min(y + h, top + height) > max(y, top)
    viewport = state.get('viewport')
    if not viewport or not contains([0, 0, *viewport], card) or not contains(card, body.get('bounds', [])):
        raise RuntimeError('Public evidence text is clipped or outside the viewport')
    for button in evidence['buttons']:
        box = button.get('bounds')
        if not box or not contains([0, 0, *viewport], box):
            raise RuntimeError('Evidence control is outside the viewport')
        if button['label'] not in ('Station evidence', 'Close evidence') and not contains(card, box):
            raise RuntimeError('Evidence paging control is clipped')
    panels = [state[key] for key in ('scientist_card_bounds', 'team_channel_bounds',
              'clock_bounds', 'minimap_bounds', 'menu_bounds', 'debrief_bounds') if state.get(key)]
    panels += [b['bounds'] for b in state.get('buttons', []) if b.get('bounds')]
    if any(overlaps(card, panel) for panel in panels):
        raise RuntimeError('Public evidence overlaps another player control or panel')
    return evidence


def require_no_commands(capture, offset):
    if any(row['type'] == 'result' or
           (row['type'] == 'error' and row.get('message_type') == 'command')
           for row in capture.refresh()[offset:]):
        raise RuntimeError('Read-only evidence gesture submitted a world command')


def viewer_error(line, *, console_error=False):
    """Do not let a mission win hide an engine panic or rendering error."""
    text = re.sub(r'\x1b\[[0-9;]*m', '', line).replace('%c', '')
    # Player text inside the read-only UI probe is not an engine log level.
    if 'THAW_UI ' in text or 'THAW_EVIDENCE ' in text:
        return None
    if console_error or re.search(r'\bERROR\b|\bpanicked at\b', text):
        return text
    return None


def public_console_text(text):
    """Console evidence keeps the failure without retaining a bearer URL."""
    return re.sub(r'([?&]token=)[^\s&"\'<>]+', r'\1[redacted]', text)


def check_image(path, *, field=False):
    """Reject blank captures and the observed sky-only field regression.

    This is a capture tripwire, not an art-quality or scene-completeness score.
    The field patch excludes the corner HUD and bottom command deck.
    """
    from PIL import Image, ImageStat
    with Image.open(path) as image:
        image = image.convert('RGB')
        w, h = image.size
        patch = image.crop((int(w * .32), int(h * .4), int(w * .75), int(h * .7)))
        if max(high for _, high in patch.getextrema()) < 16:
            raise RuntimeError(f'Blank displayed capture: {path}')
        if field:
            if max(ImageStat.Stat(patch).stddev) < 8:
                raise RuntimeError(f'Field capture has no visible scene detail: {path}')


class UIInput:
    """Select displayed controls; every action still uses real mouse or keys."""
    def checked_screenshot(self, path, *, field=False, timeout=10):
        requested = path
        occurrence = 1
        while path.exists():
            occurrence += 1
            path = requested.with_name(f'{requested.stem}-{occurrence}{requested.suffix}')
        initial_state = self.ui()
        self.check_field_panels(initial_state)
        deadline = time.monotonic() + timeout
        while True:
            state = initial_state if initial_state is not None else self.ui()
            initial_state = None
            if not self.geometry_complete(state):
                if time.monotonic() >= deadline:
                    raise RuntimeError(f'First-person geometry never completed: {state}')
                time.sleep(.1)
                continue
            self.screenshot(path)
            after = self.ui()
            if (not self.geometry_complete(after)
                    or after.get('camera') != state.get('camera')
                    or (state.get('displayed_tick') is not None
                        and (after.get('displayed_tick') is None
                             or after['displayed_tick'] < state['displayed_tick']))):
                # Preserve a screenshot crossing a public-key or session reset;
                # it cannot stand in for the requested complete scene.
                incomplete = path.with_name(f'{path.stem}-incomplete-{uuid.uuid4().hex[:8]}{path.suffix}')
                path.replace(incomplete)
                if time.monotonic() >= deadline:
                    raise RuntimeError('Scene reset or became incomplete during capture')
                time.sleep(.1)
                continue
            try:
                video = getattr(self, 'video', None)
                # Final movie witnesses require scene detail in every mode.
                # Wait for that same displayed-image check before accepting
                # the witness while a new viewer is still preparing its frame.
                check_image(path, field=field or video is not None)
                if video:
                    video.witness(path, field)
                return path
            except RuntimeError:
                if time.monotonic() >= deadline:
                    raise
                incomplete = path.with_name(f'{path.stem}-incomplete-{uuid.uuid4().hex[:8]}{path.suffix}')
                path.replace(incomplete)
            time.sleep(.25)

    @staticmethod
    def geometry_complete(state):
        # A live view may still have its preparation card over ready geometry.
        # Wait for visible controls in every camera, including scene entry.
        if 'view_geometry_ready' in state:
            return state['view_geometry_ready'] is True
        return state.get('camera') != 'ego' or state.get('ego_geometry_ready') is True

    def set_view(self, ego, capture, timeout=15):
        def mode_selected(state):
            camera = state.get('camera')
            return camera == 'ego' if ego else camera in ('scene', 'follow', 'full', 'free')
        # Readiness can change while the desired mode is already selected.
        # Wait for its geometry without sending a second toggle.
        if not mode_selected(self.ui()):
            self.key('v')
        def selected():
            state = self.ui()
            return mode_selected(state) and self.geometry_complete(state)
        capture.wait(selected, 'complete first-person view' if ego else 'displayed isometric view', timeout=timeout)

    def check_field_panels(self, state=None):
        if state is None:
            state = self.ui()
        who, channel = state.get('scientist_card_bounds'), state.get('team_channel_bounds')
        menu = state.get('menu_bounds')
        if who and menu:
            a, b, w, h = who
            x, y, width, height = menu
            if min(x + width, a + w) > max(x, a) and min(y + height, b + h) > max(y, b):
                raise RuntimeError('Action menu covers the scientist status card')
        if who and channel:
            a, b, w, h = who
            x, y, width, _ = channel
            if min(x + width, a + w) > max(x, a) and y - (b + h) < 7:
                raise RuntimeError('Team channel has no gap below the scientist card')
        badge, clock = state.get('self_marker_bounds'), state.get('clock_bounds')
        if badge and clock:
            a, b, w, h = badge
            x, y, width, height = clock
            if min(x + width, a + w) > max(x, a) and min(y + height, b + h) > max(y, b):
                raise RuntimeError('Scientist action badge overlaps the mission clock')

    def displayed(self, tick, zone=None, timeout=15):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            state = self.ui()
            if (state.get('displayed_tick') is not None
                    and state['displayed_tick'] >= tick
                    and (zone is None or state.get('displayed_zone') == zone)
                    and self.geometry_complete(state)):
                # The read-only probe runs before GPU presentation. Allow
                # subsequent frames to reach the window before capturing.
                time.sleep(.25)
                return state
            time.sleep(.1)
        raise RuntimeError(f'Displayed scene never reached tick {tick}, zone {zone}: {self.ui()}')

    def framed(self, timeout=15):
        """Require the selected scientist on screen in the follow view.

        Require a loaded visible scientist mesh, not just its selection ring.
        This catches the observed startup snow close-up. It does not prove
        the scientist is unoccluded or certify the composition.
        """
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            state = self.ui()
            actor, viewport = state.get('focused_actor'), state.get('viewport')
            if state.get('camera') == 'ego':
                if self.geometry_complete(state):
                    return
                time.sleep(.1)
                continue
            if (state.get('focused_model_ready') and actor and viewport
                    and all(0 <= at < size for at, size in zip(actor, viewport))):
                time.sleep(.25)
                return
            time.sleep(.1)
        raise RuntimeError(f'Follow camera never framed the selected scientist: {self.ui()}')

    def button(self, label):
        deadline = time.monotonic() + 15
        previous, since = None, None
        while time.monotonic() < deadline:
            button = next((b for b in self.ui().get('buttons', [])
                           if label.casefold() in b['label'].casefold() and not b['key'].isdigit()), None)
            if button != previous:
                previous, since = button, time.monotonic()
            if button and time.monotonic() - since >= .5:
                if not button['enabled']:
                    raise RuntimeError(f'Displayed control is disabled: {button["label"]}')
                return button
            time.sleep(.1)
        raise RuntimeError(f'No stable displayed control matching {label!r}')

    def press(self, button):
        x, y, width, height = button['bounds']
        if width <= 0 or height <= 0:
            raise RuntimeError('Displayed control has no clickable bounds')
        self.click(x + width / 2, y + height / 2)

    def crew_button(self, scientist, label):
        """Scroll the actual team channel until the requested card is clickable."""
        deadline = time.monotonic() + 15
        previous, since = None, None
        while time.monotonic() < deadline:
            state = self.ui()
            card = next((b for b in state.get('buttons', [])
                         if b['key'] == f'crew:{scientist}'), None)
            channel = state.get('team_channel_bounds')
            if card is None or not channel:
                raise RuntimeError(f'No displayed crew card or team channel for {label}')
            x, y, width, height = channel
            left, top, w, h = card['bounds']
            # The viewer probe clips to the window, while picking also clips
            # to the scroll parent. Use their intersection for the real click.
            right, bottom = min(left + w, x + width), min(top + h, y + height)
            left, top = max(left, x), max(top, y)
            if right > left and bottom > top:
                shown = dict(card, bounds=[left, top, right - left, bottom - top])
                if shown != previous:
                    previous, since = shown, time.monotonic()
                if time.monotonic() - since >= .5:
                    if not shown['enabled']:
                        raise RuntimeError(f'Displayed control is disabled: {label}')
                    return shown
                time.sleep(.1)
            else:
                if min(width, height) <= 0:
                    raise RuntimeError('Team channel has no scrollable bounds')
                delta = 60 if card['bounds'][1] >= y + height else -60
                self.scroll(x + width / 2, y + height / 2, delta)
                previous, since = None, None
                time.sleep(.25)
        raise RuntimeError(f'Crew card never became clickable: {label}')

    def choose(self, label, *, before_press=None, press_button=None):
        # Menus can have several pages. Inspect actual displayed labels and
        # click the visible paging row instead of assuming choice numbers.
        for _ in range(20):
            deadline = time.monotonic() + 15
            while time.monotonic() < deadline:
                if before_press is not None:
                    before_press()
                rows = [b for b in self.ui().get('buttons', []) if b['key'].isdigit()]
                if before_press is not None:
                    before_press()
                if rows:
                    break
                time.sleep(.1)
            else:
                raise RuntimeError('Action picker never became visible')
            matches = [b for b in rows if all(part.casefold() in b['label'].casefold() for part in ((label,) if isinstance(label, str) else label))]
            if len(matches) > 1:
                raise RuntimeError(f'Ambiguous displayed action matching {label!r}')
            if matches:
                if not matches[0]['enabled']:
                    raise RuntimeError(f'Displayed action is disabled: {matches[0]["label"]}')
                if before_press is not None:
                    before_press()
                (self.press if press_button is None else press_button)(matches[0])
                return
            next_page = next((b for b in rows if 'more actions' in b['label'].casefold()), None)
            if next_page is None:
                raise RuntimeError(f'No displayed action matching {label!r}')
            if before_press is not None:
                before_press()
            (self.press if press_button is None else press_button)(next_page)
            time.sleep(.5)
        raise RuntimeError('Action picker did not reach its last page')

    def composer_row(self, label):
        rows = (self.ui().get('composer') or {}).get('rows', [])
        matches = [row for row in rows if row['label'].casefold() == label.casefold()]
        if len(matches) != 1:
            raise RuntimeError(f'No unique displayed composer field {label!r}')
        return matches[0]

    def composer_focus(self, label):
        for _ in range(12):
            row = self.composer_row(label)
            if row['focused']:
                return row
            self.key('Tab')
            time.sleep(.2)
        raise RuntimeError(f'Composer did not focus {label!r}')

    def composer_choose(self, label, value):
        self.composer_focus(label)
        seen = set()
        for _ in range(64):
            row = self.composer_row(label)
            shown = composer_value(row['value']).casefold()
            if shown == value.casefold():
                return
            if shown in seen:
                break
            seen.add(shown)
            self.key('Right')
            time.sleep(.2)
        raise RuntimeError(f'Composer has no displayed {label!r} choice {value!r}')

    def place_ping_point(self):
        state = self.ui()
        actor, viewport = state.get('focused_actor'), state.get('viewport')
        form = (state.get('composer') or {}).get('bounds')
        if not actor or not viewport or not form:
            raise RuntimeError('No displayed scientist and composer for map placement')
        x, y, width, height = form
        candidates = [actor, [x + width + 12, actor[1]], [x - 12, actor[1]],
                      [actor[0], y + height + 12], [actor[0], y - 12]]
        panels = [form] + [state[key] for key in
                  ('scientist_card_bounds', 'team_channel_bounds', 'clock_bounds',
                   'menu_bounds', 'minimap_bounds') if state.get(key)]
        panels += [button['bounds'] for button in state.get('buttons', []) if button.get('bounds')]
        for px, py in candidates:
            if not (12 <= px < viewport[0] - 12 and 12 <= py < viewport[1] - 12):
                continue
            if any(left - 4 <= px <= left + w + 4 and top - 4 <= py <= top + h + 4
                   for left, top, w, h in panels):
                continue
            self.click(px, py)
            return
        raise RuntimeError('No exposed map point beside the displayed ping composer')


# Installed only by the test browser. Read the final signal without changing
# the mixer or decoded samples. The analyser is a read-only parallel tap.
AUDIO_OUTPUT_PROBE = """
window.thawTestAudioContexts = [];
window.thawTestAudioTaps = [];
window.thawTestAudioPeak = 0;
window.thawTestAudioRms = 0;
window.thawTestAudioWindows = 0;
window.thawTestAudioInvalid = false;
window.thawTestAudioLateBuffers = 0;
window.thawTestAudioMaxLateness = 0;
window.thawTestAudioMaxOverlap = 0;
const sourceWindows = new WeakMap();
// These diagnostics describe finite buffers connected directly to output,
// as used by CPAL. They do not measure acoustic silence or device delivery.
const bufferCoverage = new WeakMap();
const bufferCoverageStats = {starts: 0, expirations: 0, expired_seconds: 0,
    max_expired_seconds: 0, boundaries: 0, unsupported_starts: 0,
    events: [], dropped_events: 0};
const coverageEvent = event => {
    if (bufferCoverageStats.events.length === 64) {
        bufferCoverageStats.events.shift();
        bufferCoverageStats.dropped_events += 1;
    }
    bufferCoverageStats.events.push(event);
};
const coverageBoundary = (context, reason) => {
    if (!bufferCoverage.has(context)) return;
    bufferCoverage.delete(context);
    bufferCoverageStats.boundaries += 1;
    coverageEvent({kind: 'boundary', reason,
        context: window.thawTestAudioContexts.indexOf(context),
        state: context.state, context_time: context.currentTime,
        wall_ms: performance.now()});
};
const originalBufferStart = AudioBufferSourceNode.prototype.start;
AudioBufferSourceNode.prototype.start = function (...args) {
    const now = this.context.currentTime;
    const when = args[0] ?? 0;
    const start = Math.max(now, when);
    // A rejected Web Audio start did not schedule a buffer.
    const result = originalBufferStart.apply(this, args);
    // Adjacent buffers can differ by one double-precision rounding step.
    // One nanosecond excludes that artifact while retaining sample-sized faults.
    const epsilon = 1e-9;
    let windows = (sourceWindows.get(this.context) ?? []).filter(w => w[1] > now + epsilon);
    if (when > 0 && when < now - epsilon) {
        window.thawTestAudioLateBuffers += 1;
        window.thawTestAudioMaxLateness = Math.max(window.thawTestAudioMaxLateness, now - when);
    }
    if (this.buffer) {
        const end = start + this.buffer.duration;
        const overlap = windows.filter(w => w[0] < end - epsilon && w[1] > start + epsilon).length + 1;
        window.thawTestAudioMaxOverlap = Math.max(window.thawTestAudioMaxOverlap, overlap);
        windows.push([start, end]);
        sourceWindows.set(this.context, windows);
    }
    const outputs = audioOutputSources.get(this);
    if (outputs?.size && this.buffer) {
        const duration = this.buffer.duration;
        const supported = this.context.state === 'running' && args.length <= 1 &&
            !this.loop && this.playbackRate.value === 1 && this.detune.value === 0 &&
            Number.isFinite(now) && Number.isFinite(start) &&
            Number.isFinite(duration) && duration > 0 && Number.isFinite(start + duration);
        if (!supported) {
            bufferCoverageStats.unsupported_starts += 1;
            coverageBoundary(this.context, 'unsupported_buffer');
        } else {
            const previous = bufferCoverage.get(this.context);
            bufferCoverageStats.starts += 1;
            // Count only coverage that expired before this successful start.
            // The next future start may still be bridged by another buffer.
            if (previous !== undefined && now > previous + epsilon) {
                const expired = now - previous;
                bufferCoverageStats.expirations += 1;
                bufferCoverageStats.expired_seconds += expired;
                bufferCoverageStats.max_expired_seconds = Math.max(
                    bufferCoverageStats.max_expired_seconds, expired);
                coverageEvent({kind: 'expired',
                    context: window.thawTestAudioContexts.indexOf(this.context),
                    state: this.context.state, previous_end: previous,
                    context_time: now, next_start: start,
                    expired_seconds: expired, wall_ms: performance.now()});
            }
            bufferCoverage.set(this.context, Math.max(previous ?? -Infinity, start + duration));
        }
    }
    return result;
};
const originalBufferStop = AudioBufferSourceNode.prototype.stop;
AudioBufferSourceNode.prototype.stop = function (...args) {
    const result = originalBufferStop.apply(this, args);
    if (audioOutputSources.get(this)?.size) coverageBoundary(this.context, 'source_stop');
    return result;
};
const OriginalAudioContext = window.AudioContext;
window.AudioContext = new Proxy(OriginalAudioContext, {
    construct(target, args) {
        const context = Reflect.construct(target, args);
        window.thawTestAudioContexts.push(context);
        context.addEventListener('statechange', () => coverageBoundary(context, 'context_state'));
        return context;
    }
});
const originalAudioConnect = AudioNode.prototype.connect;
const originalAudioDisconnect = AudioNode.prototype.disconnect;
const audioOutputGroups = new WeakMap();
const audioOutputSources = new WeakMap();
AudioNode.prototype.connect = function (...args) {
    const result = originalAudioConnect.apply(this, args);
    if (args[0] === this.context.destination) {
        let group = audioOutputGroups.get(this.context);
        if (!group) {
            const channels = this.context.destination.channelCount;
            const bus = this.context.createGain();
            bus.channelCount = channels;
            bus.channelCountMode = 'explicit';
            const splitter = this.context.createChannelSplitter(channels);
            originalAudioConnect.call(bus, splitter);
            for (let channel = 0; channel < channels; channel++) {
                const analyser = this.context.createAnalyser();
                analyser.fftSize = 2048;
                originalAudioConnect.call(splitter, analyser, channel);
                window.thawTestAudioTaps.push(analyser);
            }
            group = {bus};
            audioOutputGroups.set(this.context, group);
        }
        const output = args[1] ?? 0;
        originalAudioConnect.call(this, group.bus, output);
        let outputs = audioOutputSources.get(this);
        if (!outputs) audioOutputSources.set(this, outputs = new Set());
        outputs.add(output);
    }
    return result;
};
AudioNode.prototype.disconnect = function (...args) {
    const result = originalAudioDisconnect.apply(this, args);
    const outputs = audioOutputSources.get(this);
    const previouslyConnected = !!outputs?.size;
    if (outputs && args[0] === this.context.destination) {
        const bus = audioOutputGroups.get(this.context).bus;
        if (args.length === 1) {
            originalAudioDisconnect.call(this, bus);
            outputs.clear();
        } else if (outputs.has(args[1])) {
            originalAudioDisconnect.call(this, bus, ...args.slice(1));
            outputs.delete(args[1]);
        }
    } else if (outputs && args.length === 0) {
        outputs.clear();
    } else if (outputs && typeof args[0] === 'number') {
        outputs.delete(args[0]);
    }
    if (previouslyConnected && !outputs.size) coverageBoundary(this.context, 'output_disconnect');
    return result;
};
window.thawTestAudioSample = () => {
    let peak = 0, rms = 0;
    for (const analyser of window.thawTestAudioTaps) {
        const samples = new Float32Array(analyser.fftSize);
        analyser.getFloatTimeDomainData(samples);
        let energy = 0;
        for (const sample of samples) {
            if (!Number.isFinite(sample)) window.thawTestAudioInvalid = true;
            peak = Math.max(peak, Math.abs(sample));
            energy += sample * sample;
        }
        rms = Math.max(rms, Math.sqrt(energy / samples.length));
    }
    window.thawTestAudioPeak = Math.max(window.thawTestAudioPeak, peak);
    window.thawTestAudioRms = Math.max(window.thawTestAudioRms, rms);
    window.thawTestAudioWindows += 1;
    return {peak, rms, taps: window.thawTestAudioTaps.length,
        running: window.thawTestAudioContexts.filter(c => c.state === 'running').length,
        windows: window.thawTestAudioWindows, max_peak: window.thawTestAudioPeak,
        max_rms: window.thawTestAudioRms, invalid: window.thawTestAudioInvalid,
        late_buffers: window.thawTestAudioLateBuffers,
        max_lateness: window.thawTestAudioMaxLateness,
        max_buffer_overlap: window.thawTestAudioMaxOverlap,
        buffer_coverage: bufferCoverageStats};
};
setInterval(window.thawTestAudioSample, 50);
"""


def audible_output(stats):
    """A running context alone cannot establish a nonzero output signal."""
    if not isinstance(stats, dict):
        return False
    for key in ('peak', 'rms', 'max_peak', 'max_rms'):
        if not isinstance(stats.get(key), (int, float)) or not math.isfinite(stats[key]):
            raise RuntimeError('Browser audio output contains invalid samples')
    if stats.get('invalid') or stats['max_peak'] > 1.001:
        raise RuntimeError('Browser audio output is invalid or exceeds full scale')
    return (stats.get('running', 0) > 0 and stats.get('taps', 0) > 0
            and stats.get('windows', 0) >= 3 and stats['max_rms'] > 1e-5)


class Browser(UIInput):
    def __init__(self, args, route, out):
        self.out = out
        try:
            self.open(args, route, out)
        except BaseException as error:
            teardown = Teardown(first=error)
            teardown.attempt('Close partially opened driver', self.close)
            teardown.raise_first()

    def open(self, args, route, out):
        self.viewport = list(map(int, args.browser_size.split('x')))
        if len(self.viewport) != 2 or min(self.viewport) <= 0:
            raise ValueError('Browser size must be positive WIDTHxHEIGHT')
        import websocket
        from tools.viewer.web_check import free_port, serve
        self.ui_log = (out / 'viewer-ui.jsonl').open('w')
        self.console_log = (out / 'viewer-console.jsonl').open('w')
        self.render_errors = []
        self.server, http = serve(str(args.web_dist.resolve()), getattr(args, 'presentation_inputs', None))
        self.profile = tempfile.mkdtemp(prefix='thaw-selfplay-browser-')
        port = free_port()
        self.process = subprocess.Popen([
            args.chromium, '--headless=new', '--no-sandbox', '--use-angle=vulkan',
            '--enable-features=Vulkan,WebGPU', '--enable-unsafe-webgpu', '--enable-gpu',
            '--ignore-gpu-blocklist', f'--window-size={args.browser_size.replace("x", ",")}',
            f'--user-data-dir={self.profile}', f'--remote-debugging-port={port}',
            '--remote-allow-origins=*', 'about:blank'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + 15
        page = None
        while time.monotonic() < deadline:
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json', timeout=1))
                page = next((p for p in tabs if p['type'] == 'page'), None)
                if page:
                    break
            except OSError:
                pass
            time.sleep(.1)
        if not page:
            raise RuntimeError('Chromium never opened a page')
        self.ws = websocket.create_connection(page['webSocketDebuggerUrl'], timeout=15)
        self.ui_state = {"buttons": []}
        self.evidence_state = None
        self.state_lock = threading.Lock()
        self.public_logs = PublicLogs({"ui": self.ui_log, "console": self.console_log})
        self.cdp = CDPConnection(self.ws, self.event)
        self.call('Page.enable')
        self.call('Runtime.enable')
        # Chrome's outer window includes decorations whose height varies by
        # version. Set the actual page viewport before the viewer is loaded.
        prepare_viewport(self.cdp, self.viewport, out)
        if args.enable_sound:
            self.call('Page.addScriptToEvaluateOnNewDocument', source=AUDIO_OUTPUT_PROBE)
        self.video = None
        if getattr(args, 'record_video', False):
            from tools.viewer.session_video import SessionVideo
            self.video = SessionVideo.browser(out, args, page['webSocketDebuggerUrl'])
        endpoint, token = route.split('?token=')
        self.url = f'http://127.0.0.1:{http}/?' + urlencode({
            'renderer': args.renderer, 'seat': endpoint, 'token': token, 'ui_probe': '1',
            **presentation_input.browser_query(getattr(args, 'presentation_inputs', None))})
        self.call('Page.navigate', url=self.url)

    def call(self, method, **params):
        return self.cdp.call(method, params)

    def event(self, row):
        if (row.get('method') == 'Runtime.executionContextsCleared'
                or (row.get('method') == 'Page.frameNavigated'
                    and not row.get('params', {}).get('frame', {}).get('parentId'))):
            with self.state_lock:
                self.ui_state, self.evidence_state = {"buttons": []}, None
        if row.get('method') == 'Runtime.consoleAPICalled':
            params = row.get('params', {})
            text = ' '.join(str(arg.get('value', arg.get('description', '')))
                            for arg in params.get('args', []))
            if 'THAW_UI ' not in text and 'THAW_EVIDENCE ' not in text:
                text = public_console_text(text)
                self.public_logs.submit('console', {'type': params.get('type'), 'text': text})
                if error := viewer_error(text, console_error=params.get('type') == 'error'):
                    with self.state_lock:
                        if not self.render_errors:
                            self.render_errors.append(error)
            for arg in params.get('args', []):
                value = arg.get('value')
                if isinstance(value, str) and (state := parse_ui_line(value)):
                    with self.state_lock:
                        self.ui_state = state
                    self.public_logs.submit('ui', state)
                elif isinstance(value, str) and (evidence := parse_evidence_line(value)):
                    with self.state_lock:
                        self.evidence_state = evidence
                    self.public_logs.submit('ui', {'evidence': evidence})
        if row.get('method') == 'Runtime.exceptionThrown':
            self.public_logs.submit('console', {'type': 'error', 'text': 'Browser raised an exception'})
            raise RuntimeError('Browser raised an exception; see failure screenshot')

    def ui(self):
        self.call('Runtime.evaluate', expression='0')
        self.public_logs.check()
        with self.state_lock:
            if self.render_errors:
                raise RuntimeError('Viewer rendering error; see viewer-console.jsonl: ' + self.render_errors[0])
            return {**self.ui_state, 'evidence': self.evidence_state}

    def assert_viewport(self):
        actual = self.ui().get('viewport')
        if actual != self.viewport:
            raise RuntimeError(f'Browser canvas is {actual}, expected {self.viewport}')

    def key(self, key, *, delay=.1):
        key = {'Left': 'ArrowLeft', 'Right': 'ArrowRight', 'Up': 'ArrowUp', 'Down': 'ArrowDown'}.get(key, key)
        special = {'Enter': ('Enter', 13), 'Tab': ('Tab', 9), 'Escape': ('Escape', 27), 'Home': ('Home', 36),
                   'ArrowLeft': ('ArrowLeft', 37), 'ArrowUp': ('ArrowUp', 38),
                   'ArrowRight': ('ArrowRight', 39), 'ArrowDown': ('ArrowDown', 40)}
        code, vk = special.get(key, (f'Digit{key}' if key.isdigit() else f'Key{key.upper()}', ord(key.upper()[0])))
        for kind in ('keyDown', 'keyUp'):
            self.call('Input.dispatchKeyEvent', type=kind, key=key, code=code, windowsVirtualKeyCode=vk)
            time.sleep(delay)

    def move_keys(self, keys, *, before_key, before_event=None):
        """Send the destination's real ordered key events without fixed pacing."""
        keys = list(keys)
        if (len(keys) < 3 or keys[0] != 'm' or keys[-1] != 'Enter'
                or any(type(key) is not str or len(key) != 1 or key not in '0123456789'
                       for key in keys[1:-1])):
            raise ValueError('Browser Move needs m, destination digits, and Enter')
        for key in keys:
            before_key()
            code, vk = (('KeyM', 77) if key == 'm' else ('Enter', 13)
                        if key == 'Enter' else (f'Digit{key}', ord(key)))
            for kind in ('keyDown', 'keyUp'):
                if before_event is not None:
                    before_event()
                self.call('Input.dispatchKeyEvent', type=kind, key=key, code=code,
                          windowsVirtualKeyCode=vk)

    def focus_game(self):
        start = self.button('Start')['bounds']
        result = self.call('Runtime.evaluate', expression="""(() => {
            const canvas = document.querySelector('canvas');
            if (!canvas) return null;
            const box = canvas.getBoundingClientRect();
            return [box.x, box.y, box.width, box.height];
        })()""", returnByValue=True)
        canvas = result.get('result', {}).get('value')
        if not canvas:
            raise RuntimeError('Browser canvas bounds are unavailable')
        self.click(*canvas_focus_point(canvas, start))

    def focus_active_game(self):
        """Restore keyboard focus without clicking the running world."""
        result = self.call('Runtime.evaluate', expression="""(() => {
            const canvas = document.querySelector('canvas');
            if (!canvas) return null;
            canvas.focus({preventScroll: true});
            return document.activeElement === canvas;
        })()""", returnByValue=True)
        focused = result.get('result', {}).get('value')
        if focused is None:
            raise RuntimeError('Browser canvas is unavailable for active-session focus')
        if focused is not True:
            raise RuntimeError('Browser canvas did not receive active-session focus')

    def click(self, x, y):
        self.ui_log.write(json.dumps({'click': [x, y], 'state': self.ui_state}) + '\n')
        self.ui_log.flush()
        self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        for kind in ('mousePressed', 'mouseReleased'):
            self.call('Input.dispatchMouseEvent', type=kind, x=x, y=y, button='left', clickCount=1)
            time.sleep(.15)

    def reconnect_picker_click(self, button, *, mission, entry, before_input=None):
        """Deliver real picker events; its caller still waits for picker/receipt."""
        if mission != 'reconnect_expedition' or entry not in ('menu', 'choice'):
            raise ValueError('Ordered picker click requires reconnect menu or choice entry')
        key = button.get('key') if isinstance(button, dict) else None

        def current_display(state):
            if before_input is not None:
                before_input(state)
            if (type(state.get('displayed_tick')) is not int or state['displayed_tick'] < 1
                    or state.get('camera') not in ('scene', 'ego') or state.get('debrief')
                    or state.get('composer') is not None or not self.geometry_complete(state)):
                raise RuntimeError('Reconnect picker needs a current complete gameplay display')

        def current_button(state):
            if (not isinstance(key, str) or (entry == 'menu' and key != 'B')
                    or (entry == 'choice' and (not key.isascii() or not key.isdigit()))
                    or (entry == 'menu' and state.get('menu_bounds') is not None)
                    or (entry == 'choice' and not state.get('menu_bounds'))):
                raise RuntimeError('Reconnect picker button has the wrong entry context')
            current = [row for row in state.get('buttons', []) if row.get('key') == key]
            if len(current) != 1 or current[0] != button or button.get('enabled') is not True:
                raise RuntimeError('Reconnect picker needs one unchanged enabled displayed button')
            if entry == 'menu' and button.get('label', '').casefold() != 'actions':
                raise RuntimeError('Reconnect picker menu must be the displayed Actions control')

        state = self.ui()
        current_display(state)
        current_button(state)
        bounds = button.get('bounds')
        if (not isinstance(bounds, (list, tuple)) or len(bounds) != 4
                or any(type(value) not in (int, float) or not math.isfinite(value) for value in bounds)
                or bounds[2] <= 0 or bounds[3] <= 0):
            raise RuntimeError('Reconnect picker button has no finite clickable bounds')
        x, y, width, height = bounds
        x, y = x + width / 2, y + height / 2
        self.ui_log.write(json.dumps({'click': [x, y], 'state': state}) + '\n')
        self.ui_log.flush()
        self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        for kind in ('mousePressed', 'mouseReleased'):
            state = self.ui()
            current_display(state)
            if kind == 'mousePressed':
                current_button(state)
            self.call('Input.dispatchMouseEvent', type=kind, x=x, y=y, button='left', clickCount=1)

    def scroll(self, x, y, delta):
        self.ui_log.write(json.dumps({'scroll': [x, y, delta]}) + '\n')
        self.ui_log.flush()
        self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        self.call('Input.dispatchMouseEvent', type='mouseWheel', x=x, y=y,
                  deltaX=0, deltaY=delta)

    def screenshot(self, path):
        image = base64.b64decode(self.call('Page.captureScreenshot', format='png')['data'])
        with path.open('xb') as stream:
            stream.write(image)

    def check_helmet_look(self, capture, out):
        state = self.ui()
        before_tick = state.get('displayed_tick', 0)
        before = state.get('pose', {}).get('forward')
        if not before:
            raise RuntimeError('Helmet camera has no displayed pose')
        offset = len(capture.refresh())
        width, height = state['viewport']
        x, y = width * .5, height * .55
        self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        self.call('Input.dispatchMouseEvent', type='mousePressed', x=x, y=y, button='middle', buttons=4, clickCount=1)
        for step in range(1, 7):
            self.call('Input.dispatchMouseEvent', type='mouseMoved', x=x + 20 * step, y=y + 6 * step, buttons=4)
            time.sleep(.1)
        self.call('Input.dispatchMouseEvent', type='mouseReleased', x=x + 120, y=y + 36, button='middle', buttons=0, clickCount=1)
        def dot(state):
            forward = state.get('pose', {}).get('forward')
            return sum(a * b for a, b in zip(before, forward)) if forward else 1.0
        capture.wait(lambda: dot(self.ui()) < .97, 'displayed helmet rotation from middle mouse input')
        self.checked_screenshot(out / 'grove-look.png', field=True)
        self.key('Home')
        def reset():
            state = self.ui()
            return dot(state) > .995 and state.get('displayed_tick', 0) >= before_tick
        capture.wait(reset, 'displayed helmet look reset without rewinding live play')
        if any(row.get('type') == 'result' for row in capture.refresh()[offset:]):
            raise RuntimeError('Helmet look accidentally submitted a world command')

    def check_play_sound(self):
        actor = self.ui().get('focused_actor')
        if not actor:
            raise RuntimeError('Displayed scientist has no projected position')
        panel = self.call('Runtime.evaluate', expression='(() => { const r = document.getElementById("thaw-audio").getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; })()',
                          returnByValue=True)['result']['value']
        x, y, width, height = panel
        if x - 24 < actor[0] < x + width + 24 and y - 24 < actor[1] < y + height + 24:
            raise RuntimeError('Browser sound control obscures the acting scientist')

    def check_debrief_sound(self, out):
        def inspect(expression):
            return self.call('Runtime.evaluate', expression=expression,
                             returnByValue=True)['result'].get('value')
        bounds = self.ui().get('debrief_bounds')
        if not bounds:
            raise RuntimeError('Displayed debrief has no measured bounds')
        def clear():
            panel = inspect('(() => { const r = document.getElementById("thaw-audio").getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; })()')
            x, y, width, height = bounds
            a, b, w, h = panel
            if min(x + width, a + w) > max(x, a) and min(y + height, b + h) > max(y, b):
                raise RuntimeError('Browser sound control overlaps the mission debrief')
            if map_bounds := self.ui().get('minimap_bounds'):
                x, y, width, height = map_bounds
                if min(x + width, a + w) > max(x, a) and min(y + height, b + h) > max(y, b):
                    raise RuntimeError('Browser sound control overlaps the Survey Map')
        clear()
        summary = inspect('(() => { const r = document.querySelector("#thaw-audio summary").getBoundingClientRect(); return [r.x+r.width/2,r.y+r.height/2]; })()')
        self.click(*summary)
        time.sleep(.3)
        clear()
        self.screenshot(out / 'debrief-mix.png')
        self.key('Escape')

    def check_menu_sound(self):
        bounds = self.ui().get('menu_bounds')
        if not bounds:
            raise RuntimeError('Displayed action menu has no measured bounds')
        panel = self.call('Runtime.evaluate', expression='(() => { const r = document.getElementById("thaw-audio").getBoundingClientRect(); return [r.x,r.y,r.width,r.height]; })()',
                          returnByValue=True)['result']['value']
        x, y, width, height = bounds
        a, b, w, h = panel
        if min(x + width, a + w) > max(x, a) and min(y + height, b + h) > max(y, b):
            raise RuntimeError('Browser sound control overlaps the action menu')

    def enable_sound(self, out):
        def value(expression):
            result = self.call('Runtime.evaluate', expression=expression, returnByValue=True)
            if 'exceptionDetails' in result:
                raise RuntimeError('Sound control inspection raised an exception')
            return result.get('result', {}).get('value')

        deadline = time.monotonic() + 30
        button = None
        while time.monotonic() < deadline:
            button = value("""(() => {
                const button = document.querySelector('#thaw-audio button');
                if (!button || button.disabled || button.textContent !== 'Enable sound') return null;
                const box = button.getBoundingClientRect();
                return [box.x + box.width / 2, box.y + box.height / 2];
            })()""")
            if button:
                break
            time.sleep(.1)
        if not button:
            raise RuntimeError('Enable sound button never became available')
        self.click(*button)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if value("""document.querySelector('#thaw-audio button').getAttribute('aria-pressed') === 'true'
                && window.thawTestAudioContexts.some(context => context.state === 'running')"""):
                self.screenshot(out / 'sound-enabled.png')
                break
            time.sleep(.1)
        else:
            raise RuntimeError('Sound click did not start a running browser audio context')
        summary = value("""(() => {
            const box = document.querySelector('#thaw-audio summary').getBoundingClientRect();
            return [box.x + box.width / 2, box.y + box.height / 2];
        })()""")
        self.click(*summary)
        slider = value("""(() => {
            const slider = document.querySelector('#thaw-audio input[aria-label="Radio volume"]');
            const box = slider.getBoundingClientRect();
            return [box.x + box.width / 2, box.y + box.height / 2, Number(slider.value)];
        })()""")
        self.click(*slider[:2])
        for kind in ('keyDown', 'keyUp'):
            self.call('Input.dispatchKeyEvent', type=kind, key='ArrowLeft', code='ArrowLeft',
                      windowsVirtualKeyCode=37)
        time.sleep(.5)
        gain = value("Number(document.querySelector('#thaw-audio input[aria-label=\"Radio volume\"]').value)")
        if gain == slider[2] or not 0 <= gain <= 100:
            raise RuntimeError('Radio slider did not retain the input change')
        self.screenshot(out / 'sound-mix.png')
        self.key('Escape')
        if value("document.querySelector('#thaw-audio details').open"):
            raise RuntimeError('Escape did not close the focused sound mixer')

    def check_audio_output(self, out, filename="audio-output.json"):
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            response = self.call('Runtime.evaluate', expression='window.thawTestAudioSample?.()', returnByValue=True)
            if 'exceptionDetails' in response:
                raise RuntimeError('Browser audio output inspection failed')
            stats = response.get('result', {}).get('value')
            try:
                audible = audible_output(stats)
            except RuntimeError:
                (out / 'audio-output-invalid.json').write_text(json.dumps(stats, indent=2) + '\n')
                raise
            if audible:
                (out / filename).write_text(json.dumps(stats, indent=2) + '\n')
                return
            time.sleep(.1)
        raise RuntimeError('Browser context is running but no nonzero output samples were observed')

    def check_audio_recovery(self, out):
        # Exercise a real main-thread hitch while the mixer is running. The
        # input clock stays stopped until Start, and no world command is sent.
        self.call('Runtime.evaluate', expression='(() => { const end = performance.now() + 250; while (performance.now() < end) {} })()')
        time.sleep(.25)
        self.check_audio_output(out, 'audio-output-after-stall.json')
        stats = json.loads((out / 'audio-output-after-stall.json').read_text())
        if stats.get('late_buffers', 0) or stats.get('max_buffer_overlap', 0) > 1:
            raise RuntimeError('Browser audio buffers did not recover without late or overlapping starts')

    def reconnect(self):
        if getattr(self, 'video', None):
            self.video.flush_audio()
        with self.state_lock:
            self.ui_state = {"buttons": []}
            self.evidence_state = None
        self.call('Page.reload')

    def close(self):
        teardown = Teardown()
        if getattr(self, 'video', None):
            teardown.attempt('Finalize recording', self.video.finish)
        if hasattr(self, 'cdp'):
            teardown.attempt('Close CDP owner', self.cdp.close)
        if hasattr(self, 'public_logs'):
            teardown.attempt('Drain public log owner', self.public_logs.close)
        for name in ('ui_log', 'console_log', 'ws'):
            if hasattr(self, name):
                teardown.attempt(f'Close {name}', getattr(self, name).close, timeout=2)
        teardown.attempt('Stop browser', lambda: stop(getattr(self, 'process', None)))
        if hasattr(self, 'server'):
            teardown.attempt('Stop HTTP server', self.server.shutdown, timeout=2)
            if hasattr(self.server, 'server_close'):
                teardown.attempt('Close HTTP socket', self.server.server_close, timeout=2)
        if hasattr(self, 'profile'):
            teardown.attempt('Remove browser profile', lambda: shutil.rmtree(self.profile) if Path(self.profile).exists() else None)
        self.record_cleanup(teardown)

    def record_cleanup(self, teardown):
        if teardown.errors and hasattr(self, 'out'):
            teardown.attempt('Record cleanup errors', lambda: (self.out / 'driver-cleanup-errors.json').write_text(
                json.dumps([public_console_text(e) for e in teardown.errors], indent=2) + '\n'))
        teardown.raise_first()


class Native(UIInput):
    """Own an isolated compositor; never send input to the user's desktop."""
    def __init__(self, args, route, out):
        self.out = out
        try:
            self.open(args, route, out)
        except BaseException as error:
            teardown = Teardown(first=error)
            teardown.attempt('Close partially opened driver', self.close)
            teardown.raise_first()

    def open(self, args, route, out):
        import fcntl
        self.display_lock = (args.out / 'native-display.lock').open('a')
        print('Waiting for the isolated native test display', flush=True)
        fcntl.flock(self.display_lock, fcntl.LOCK_EX)
        self.runtime = tempfile.mkdtemp(prefix='thaw-selfplay-', dir=os.environ['XDG_RUNTIME_DIR'])
        runtime = Path(self.runtime)
        compositor_env = os.environ.copy()
        compositor_env['XDG_RUNTIME_DIR'] = self.runtime
        before = set(runtime.glob('.mutter-Xwaylandauth.*'))
        self.log = (out / 'display.log').open('w')
        self.process = None
        self.compositor = None
        self.native_input = None
        bus_address = f'unix:path={runtime}/input-bus'
        # No desktop service directories: portals and keyrings must not launch
        # unrelated windows or reuse the owner's services during input tests.
        bus_config = runtime / 'input-bus.conf'
        bus_config.write_text(f'''<busconfig>
<type>session</type><listen>{bus_address}</listen><auth>EXTERNAL</auth>
<policy context="default">
<allow send_destination="*"/><allow receive_sender="*"/><allow own="*"/>
</policy>
</busconfig>''')
        self.bus_process = subprocess.Popen(['dbus-daemon', '--nofork',
                                            '--config-file', str(bus_config)],
                                           stdout=self.log, stderr=self.log,
                                           preexec_fn=die_with_parent())
        deadline = time.monotonic() + 5
        while not (runtime / 'input-bus').exists():
            if self.bus_process.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError('Private native input bus did not start')
            time.sleep(.05)
        compositor_env['DBUS_SESSION_BUS_ADDRESS'] = bus_address
        self.compositor = subprocess.Popen([
            'mutter', '--headless', '--virtual-monitor', '1280x800', '--wayland',
            '--wayland-display', f'thaw-selfplay-{uuid.uuid4().hex[:8]}'],
            env=compositor_env, stdout=self.log, stderr=self.log,
            preexec_fn=die_with_parent())
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            text = (out / 'display.log').read_text()
            match = re.search(r'Using public X11 display (:\d+)', text)
            auth = set(runtime.glob('.mutter-Xwaylandauth.*')) - before
            if match and len(auth) == 1:
                break
            if self.compositor.poll() is not None:
                raise RuntimeError('Isolated compositor stopped; see display.log')
            time.sleep(.1)
        else:
            raise RuntimeError('Isolated X11 display did not start')
        env = os.environ.copy()
        env.pop('WAYLAND_DISPLAY', None)
        env['XDG_RUNTIME_DIR'] = self.runtime
        env['DBUS_SESSION_BUS_ADDRESS'] = bus_address
        env['WINIT_UNIX_BACKEND'] = 'x11'
        env['DISPLAY'] = match[1]
        env['XAUTHORITY'] = str(next(iter(auth)))
        # XOpenDisplay uses this authority; display is always explicitly owned.
        self.old_auth = os.environ.get('XAUTHORITY')
        os.environ['XAUTHORITY'] = env['XAUTHORITY']
        self.x = C.CDLL(ctypes.util.find_library('X11'))
        self.x.XOpenDisplay.argtypes = [C.c_char_p]
        self.x.XOpenDisplay.restype = C.c_void_p
        self.display = self.x.XOpenDisplay(match[1].encode())
        if not self.display:
            raise RuntimeError('Cannot open owned X11 display')
        for fn in ('XDefaultRootWindow', 'XFlush', 'XCloseDisplay'):
            getattr(self.x, fn).argtypes = [C.c_void_p]
        self.x.XDefaultRootWindow.restype = C.c_ulong
        self.x.XKeysymToKeycode.argtypes = [C.c_void_p, C.c_ulong]
        self.x.XStringToKeysym.argtypes = [C.c_char_p]
        self.x.XStringToKeysym.restype = C.c_ulong
        self.x.XQueryTree.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_ulong), C.POINTER(C.POINTER(C.c_ulong)), C.POINTER(C.c_uint)]
        self.x.XFetchName.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_char_p)]
        self.x.XFree.argtypes = [C.c_void_p]
        self.x.XSetInputFocus.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_ulong]
        self.viewer_path = out / 'viewer.log'
        self.viewer_log = self.viewer_path.open('w')
        self.env, self.args, self.route = env, args, route
        self.video = None
        if getattr(args, 'record_video', False):
            from tools.viewer.session_video import SessionVideo
            self.video = SessionVideo.native(out, args, env)
        self.launch()

    def is_client(self, window):
        class ClassHint(C.Structure):
            _fields_ = [('name', C.c_void_p), ('kind', C.c_void_p)]
        self.x.XGetClassHint.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(ClassHint)]
        hint = ClassHint()
        if not self.x.XGetClassHint(self.display, window, C.byref(hint)):
            return False
        try:
            names = [C.string_at(value).decode(errors='replace') for value in (hint.name, hint.kind) if value]
            return client_class_matches(names, self.args.viewer_binary)
        finally:
            for value in (hint.name, hint.kind):
                if value:
                    self.x.XFree(C.c_void_p(value))

    def launch(self):
        self.probe_offset = self.viewer_path.stat().st_size
        self.process = subprocess.Popen([str(self.args.viewer_binary.resolve()), '--seat', self.route,
                                        '--screenshot-size', '1280x720', '--seat-ui-probe',
                                        *presentation_input.native_arguments(getattr(self.args, 'presentation_inputs', None))],
                                       cwd=ROOT, env=self.env, stdout=self.viewer_log, stderr=self.viewer_log,
                                       preexec_fn=die_with_parent())
        root = self.x.XDefaultRootWindow(self.display)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            pending = [root]
            candidates = []
            while pending:
                parent, root_out = C.c_ulong(), C.c_ulong()
                children, count = C.POINTER(C.c_ulong)(), C.c_uint()
                self.x.XQueryTree(self.display, pending.pop(), C.byref(root_out), C.byref(parent), C.byref(children), C.byref(count))
                windows = list(children[:count.value])
                if children:
                    self.x.XFree(children)
                pending.extend(windows)
                for window in windows:
                    name = C.c_char_p()
                    if self.x.XFetchName(self.display, window, C.byref(name)):
                        title = name.value.decode(errors='replace')
                        self.x.XFree(name)
                        if 'thaw' in title.lower() and self.is_client(window):
                            candidates.append(window)
            if candidates:
                self.window = candidates[-1]
                if getattr(self, 'video', None):
                    self.video.native_window(self.window)
                return
            if self.process.poll() is not None:
                raise RuntimeError('Viewer stopped before opening its window')
            time.sleep(.1)
        raise RuntimeError('No Thaw window on isolated display')

    def focus(self):
        class Attributes(C.Structure):
            _fields_ = [('x', C.c_int), ('y', C.c_int), ('width', C.c_int), ('height', C.c_int),
                        ('border_width', C.c_int), ('depth', C.c_int), ('visual', C.c_void_p),
                        ('root', C.c_ulong), ('window_class', C.c_int), ('bit_gravity', C.c_int),
                        ('win_gravity', C.c_int), ('backing_store', C.c_int),
                        ('backing_planes', C.c_ulong), ('backing_pixel', C.c_ulong),
                        ('save_under', C.c_int), ('colormap', C.c_ulong),
                        ('map_installed', C.c_int), ('map_state', C.c_int),
                        ('all_event_masks', C.c_long), ('your_event_mask', C.c_long),
                        ('do_not_propagate_mask', C.c_long), ('override_redirect', C.c_int),
                        ('screen', C.c_void_p)]
        self.x.XGetWindowAttributes.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(Attributes)]
        # Mutter may reparent the client after launch returned. Resolve the
        # final client again rather than keeping an early decoration window.
        root = self.x.XDefaultRootWindow(self.display)
        pending, candidates = [root], []
        while pending:
            parent, root_out = C.c_ulong(), C.c_ulong()
            children, count = C.POINTER(C.c_ulong)(), C.c_uint()
            self.x.XQueryTree(self.display, pending.pop(), C.byref(root_out), C.byref(parent), C.byref(children), C.byref(count))
            windows = list(children[:count.value])
            if children:
                self.x.XFree(children)
            pending.extend(windows)
            for window in windows:
                name = C.c_char_p()
                if self.x.XFetchName(self.display, window, C.byref(name)):
                    title = name.value.decode(errors='replace')
                    self.x.XFree(name)
                    if 'thaw' in title.lower() and self.is_client(window):
                        attributes = Attributes()
                        self.x.XGetWindowAttributes(self.display, window, C.byref(attributes))
                        candidates.append(window)
        if candidates:
            self.window = candidates[-1]
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            attributes = Attributes()
            if self.x.XGetWindowAttributes(self.display, self.window, C.byref(attributes)) and attributes.map_state == 2:
                self.x.XSetInputFocus(self.display, self.window, 1, 0)
                self.x.XFlush(self.display)
                return
            time.sleep(.1)
        raise RuntimeError('Owned viewer window never became viewable')

    def ui(self):
        state = {"buttons": []}
        evidence = None
        with self.viewer_path.open('rb') as stream:
            stream.seek(self.probe_offset)
            # The producer can still be writing the final probe record. Keep
            # its newline boundary before decoding complete, strict records.
            lines = stream.read().split(b'\n')[:-1]
        for raw in lines:
            line = raw.decode()
            if viewer_error(line):
                raise RuntimeError('Viewer rendering error; see viewer.log')
            if value := parse_ui_line(line):
                state = value
            elif value := parse_evidence_line(line):
                evidence = value
        return {**state, 'evidence': evidence}

    def press(self, button):
        self.key(button['key'])

    def key(self, key, *, delay=.1):
        # Send window-system key events to the owned client. Mutter's headless
        # XTEST forwarding can lose keyboard focus even when this client maps.
        class KeyEvent(C.Structure):
            _fields_ = [('type', C.c_int), ('serial', C.c_ulong), ('send_event', C.c_int),
                        ('display', C.c_void_p), ('window', C.c_ulong), ('root', C.c_ulong),
                        ('subwindow', C.c_ulong), ('time', C.c_ulong), ('x', C.c_int),
                        ('y', C.c_int), ('x_root', C.c_int), ('y_root', C.c_int),
                        ('state', C.c_uint), ('keycode', C.c_uint), ('same_screen', C.c_int)]
        symbol = {'Enter': 'Return', 'Escape': 'Escape'}.get(key, key)
        code = self.x.XKeysymToKeycode(self.display, self.x.XStringToKeysym(symbol.encode()))
        if not code:
            raise RuntimeError(f'No X11 key for {key}')
        self.x.XSendEvent.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_long, C.c_void_p]
        for kind, mask in ((2, 1), (3, 2)):
            event = KeyEvent(type=kind, send_event=1, display=self.display, window=self.window,
                             root=self.x.XDefaultRootWindow(self.display), keycode=code, same_screen=1)
            buffer = C.create_string_buffer(24 * C.sizeof(C.c_long))
            C.memmove(buffer, C.byref(event), C.sizeof(event))
            if not self.x.XSendEvent(self.display, self.window, 0, mask, buffer):
                raise RuntimeError('Cannot send keyboard event to owned viewer')
            self.x.XFlush(self.display)
            time.sleep(delay)

    def move_pointer(self, x, y):
        from tools.viewer.native_input import MutterInput
        if self.native_input is None:
            self.native_input = MutterInput(self.runtime)
        root = self.x.XDefaultRootWindow(self.display)
        rx, ry, child = C.c_int(), C.c_int(), C.c_ulong()
        self.x.XTranslateCoordinates.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong, C.c_int, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_ulong)]
        self.x.XTranslateCoordinates(self.display, self.window, root, int(x), int(y), C.byref(rx), C.byref(ry), C.byref(child))
        self.x.XQueryPointer.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_ulong), C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_uint)]
        pr, pc, px, py, wx, wy, state = C.c_ulong(), C.c_ulong(), C.c_int(), C.c_int(), C.c_int(), C.c_int(), C.c_uint()
        # Device creation and pointer delivery are asynchronous. Inspect the
        # actual window coordinates before pressing, including the first move.
        for _ in range(4):
            self.x.XQueryPointer(self.display, self.window, C.byref(pr), C.byref(pc), C.byref(px), C.byref(py), C.byref(wx), C.byref(wy), C.byref(state))
            if abs(wx.value - x) <= 1 and abs(wy.value - y) <= 1:
                break
            self.native_input.motion(rx.value - px.value, ry.value - py.value)
            time.sleep(.25)
        self.x.XQueryPointer(self.display, self.window, C.byref(pr), C.byref(pc), C.byref(px), C.byref(py), C.byref(wx), C.byref(wy), C.byref(state))
        if abs(wx.value - x) > 1 or abs(wy.value - y) > 1:
            raise RuntimeError(f'Owned native pointer missed control: requested {(x, y)}, actual {(wx.value, wy.value)}, root {(px.value, py.value)}')
    def scroll(self, x, y, delta):
        self.move_pointer(x, y)
        self.native_input.scroll(delta)
        time.sleep(.15)

    def click(self, x, y):
        self.move_pointer(x, y)
        for pressed in (True, False):
            self.native_input.button(pressed)
            time.sleep(.15)

    def screenshot(self, path):
        from PIL import Image
        class XImage(C.Structure):
            _fields_ = [('width', C.c_int), ('height', C.c_int), ('xoffset', C.c_int),
                        ('format', C.c_int), ('data', C.c_void_p), ('byte_order', C.c_int),
                        ('bitmap_unit', C.c_int), ('bitmap_bit_order', C.c_int),
                        ('bitmap_pad', C.c_int), ('depth', C.c_int),
                        ('bytes_per_line', C.c_int), ('bits_per_pixel', C.c_int)]
        self.x.XGetImage.argtypes = [C.c_void_p, C.c_ulong, C.c_int, C.c_int, C.c_uint, C.c_uint, C.c_ulong, C.c_int]
        self.x.XGetImage.restype = C.POINTER(XImage)
        self.x.XDestroyImage.argtypes = [C.POINTER(XImage)]
        root, x, y = C.c_ulong(), C.c_int(), C.c_int()
        width, height, border, depth = C.c_uint(), C.c_uint(), C.c_uint(), C.c_uint()
        self.x.XGetGeometry.argtypes = [C.c_void_p, C.c_ulong, C.POINTER(C.c_ulong), C.POINTER(C.c_int), C.POINTER(C.c_int), C.POINTER(C.c_uint), C.POINTER(C.c_uint), C.POINTER(C.c_uint), C.POINTER(C.c_uint)]
        self.x.XGetGeometry(self.display, self.window, C.byref(root), C.byref(x), C.byref(y), C.byref(width), C.byref(height), C.byref(border), C.byref(depth))
        image = self.x.XGetImage(self.display, self.window, 0, 0, width.value, height.value, C.c_ulong(-1).value, 2)
        if not image:
            raise RuntimeError('Cannot capture native window')
        try:
            data = image.contents
            if data.bits_per_pixel != 32 or data.byte_order != 0:
                raise RuntimeError('Native screenshot requires 32-bit little-endian X11')
            pixels = C.string_at(data.data, data.bytes_per_line * data.height)
            with path.open('xb') as stream:
                Image.frombytes('RGB', (data.width, data.height), pixels, 'raw', 'BGRX', data.bytes_per_line).save(stream, format='PNG')
        finally:
            self.x.XDestroyImage(image)

    def reconnect(self):
        if getattr(self, 'video', None):
            self.video.native_pause()
        stop(self.process)
        self.launch()

    def close(self):
        teardown = Teardown()
        if getattr(self, 'video', None):
            teardown.attempt('Finalize recording', self.video.finish)
        teardown.attempt('Stop viewer', lambda: stop(getattr(self, 'process', None)))
        if getattr(self, 'display', None):
            def close_display():
                self.x.XCloseDisplay(self.display)
                self.display = None
            teardown.attempt('Close X11 display', close_display, timeout=2)
        if getattr(self, 'native_input', None):
            teardown.attempt('Close native input', self.native_input.close, timeout=3)
        teardown.attempt('Stop compositor', lambda: stop(getattr(self, 'compositor', None)))
        teardown.attempt('Stop input bus', lambda: stop(getattr(self, 'bus_process', None)))
        if hasattr(self, 'old_auth'):
            def restore_auth():
                if self.old_auth is None:
                    os.environ.pop('XAUTHORITY', None)
                else:
                    os.environ['XAUTHORITY'] = self.old_auth
            teardown.attempt('Restore X11 authority', restore_auth)
        for name in ('log', 'viewer_log', 'display_lock'):
            if hasattr(self, name):
                teardown.attempt(f'Close {name}', getattr(self, name).close, timeout=2)
        if hasattr(self, 'runtime'):
            teardown.attempt('Remove native runtime', lambda: shutil.rmtree(self.runtime) if Path(self.runtime).exists() else None)
        Browser.record_cleanup(self, teardown)


def busy(obs):
    agent = obs.get('agent', {})
    return ((agent.get('location') or {}).get('kind') == 'on_route'
            or (agent.get('last_action_outcome') or {}).get('result') in ('started', 'pending'))


def interrupt_supply_gather(capture, command, arrive, home):
    """Replace observed gathering with real movement before it awards cargo."""
    before = capture.obs()['agent']
    inventory = before['inventory']
    scientist = before['id']
    receipt = command(['g'], 'gather')
    submitted = json.loads(receipt['content'])
    received_tick = submitted['received_tick']
    node = receipt['arguments']['resource_node']

    def gathering():
        obs = capture.obs()
        outcome = obs.get('agent', {}).get('last_action_outcome') or {}
        return (obs if obs.get('agent', {}).get('id') == scientist
                and obs.get('tick', -1) > received_tick
                and outcome.get('outcome_tick', -1) > received_tick
                and outcome.get('result') in ('started', 'pending')
                and outcome.get('action_executed', {}).get('action_type') == 'gather'
                and outcome.get('action_executed', {}).get('target') == node
                else None)

    started = capture.wait(gathering, 'observed gathering before replacement')
    offset = len(capture.refresh())
    command(['m', *str(home), 'Enter'], 'move_to', urgent=True)

    def interrupted():
        for row in capture.refresh()[offset:]:
            obs = row.get('obs', {}) if row.get('type') == 'view' else {}
            agent = obs.get('agent', {})
            outcome = agent.get('last_action_outcome') or {}
            if (agent.get('id') == scientist and obs.get('tick', -1) > started['tick']
                    and outcome.get('action_executed', {}).get('action_type') == 'move'
                    and outcome.get('result') in ('started', 'pending')):
                if agent.get('inventory') != inventory:
                    raise RuntimeError('Interrupted gather changed inventory')
                return obs
        return None

    # Seat transport may skip the single tick carrying interrupted_prior.
    # Require the replacement itself in flight and no award from the gather.
    replaced = capture.wait(interrupted, 'actual gather replacement by movement')
    arrive(home)
    if capture.obs()['agent']['inventory'] != inventory:
        raise RuntimeError('Interrupted gather later awarded cargo')
    return {'gathering': started, 'replacement': replaced}


def public_crystal_destination(obs):
    """Keep the first observed crystal choice and refuse an unavailable trip."""
    selected = next((zone for zone in obs.get('world', [])
                     if any(resource.get('type') == 'CryoCrystal'
                            for resource in zone.get('resources', []))), None)
    if selected is None:
        raise RuntimeError('No observed crystal destination')
    if (obs.get('available_actions', {}).get('can_move') is not True
            or not isinstance(selected.get('zone_id'), int)
            or isinstance(selected['zone_id'], bool)
            or selected['zone_id'] < 0
            or not any(resource.get('type') == 'CryoCrystal'
                       and resource.get('accessible') is True
                       and isinstance(resource.get('quantity'), (int, float))
                       and not isinstance(resource['quantity'], bool)
                       and math.isfinite(resource['quantity']) and resource['quantity'] > 0
                       for resource in selected.get('resources', []))):
        raise RuntimeError('Observed crystal destination is not currently available')
    return selected['zone_id']


def public_return_destination(obs, home):
    """Return only to the known station while its public Move is offered."""
    if (obs.get('available_actions', {}).get('can_move') is not True
            or type(home) is not int or home < 0
            or len([zone for zone in obs.get('world', [])
                    if type(zone.get('zone_id')) is int and zone['zone_id'] == home]) != 1):
        raise RuntimeError('Public return Move is not currently available')
    return home


def check_queued_move(row, scientist, destination):
    """Bind the real keyboard receipt to the selected public trip."""
    try:
        body = json.loads(row.get('content', '{}'))
    except (TypeError, ValueError) as error:
        raise RuntimeError('Queued Move receipt is malformed') from error
    if not isinstance(body, dict) or not isinstance(body.get('request'), dict):
        raise RuntimeError('Queued Move receipt is malformed')
    arguments = {'target_zone': destination}
    request = body['request']
    actual, sent = row.get('arguments'), request.get('arguments')
    if (type(scientist) is not int or type(destination) is not int
            or row.get('type') != 'result' or row.get('tool') != 'move_to'
            or row.get('source') != 'key' or actual != arguments or sent != arguments
            or not isinstance(actual, dict) or not isinstance(sent, dict)
            or type(actual.get('target_zone')) is not int or type(sent.get('target_zone')) is not int
            or type(request.get('scientist')) is not int or request['scientist'] != scientist
            or request.get('tool') != 'move_to' or set(request) != {'scientist', 'tool', 'arguments'}
            or body.get('status') != 'queued' or body.get('error')
            or type(row.get('turn_id')) is not int or row['turn_id'] < 0
            or body.get('command_id') != str(row['turn_id'])
            or type(body.get('received_tick')) is not int or body['received_tick'] < 0):
        raise RuntimeError('Queued Move receipt does not match the selected public trip')


def public_process_arguments(obs, home, scientist):
    """Use one currently offered raw slot at the observed idle station."""
    agent = obs.get('agent', {})
    location = agent.get('location', {})
    if (type(scientist) is not int or type(agent.get('id')) is not int
            or agent['id'] != scientist or type(home) is not int
            or agent.get('zone') != home or busy(obs)
            or location.get('kind') != 'in_zone' or location.get('zone_id') != home
            or len([z for z in obs.get('world', []) if z.get('zone_id') == home]) != 1):
        raise RuntimeError('Process requires the selected idle scientist at the public station')
    slots = {slot['slot'] for slot in agent.get('inventory', [])
             if type(slot.get('slot')) is int and slot['slot'] >= 0
             and slot.get('item') == 'CryoCrystal'
             and type(slot.get('quantity')) in (int, float)
             and math.isfinite(slot['quantity']) and slot['quantity'] > 0}
    choices = [(row['station_id'], slot) for row in obs.get('available_actions', {}).get('can_process', [])
               if type(row.get('station_id')) is int and row['station_id'] >= 0
               and type(row.get('open_slots')) is int and row['open_slots'] > 0
               for slot in row.get('processable_inventory_slots', [])
               if type(slot) is int and slot in slots]
    if len(choices) != 1:
        raise RuntimeError('No unique offered CryoCrystal Process at the public station')
    station, slot = choices[0]
    return {'station': station, 'input_slot': slot}


def check_queued_process(row, scientist, arguments):
    """Bind the actual UI receipt to the offered station and raw slot."""
    try:
        body = json.loads(row.get('content', '{}'))
    except (TypeError, ValueError) as error:
        raise RuntimeError('Queued Process receipt is malformed') from error
    if not isinstance(body, dict) or not isinstance(body.get('request'), dict):
        raise RuntimeError('Queued Process receipt is malformed')
    request = body['request']
    actual = row.get('arguments')
    sent = request.get('arguments')
    if (row.get('type') != 'result' or row.get('tool') != 'process'
            or row.get('source') not in ('key', 'click')
            or actual != arguments or sent != arguments
            or not isinstance(actual, dict) or not isinstance(sent, dict)
            or any(type(args.get(key)) is not int for args in (actual, sent)
                   for key in ('station', 'input_slot'))
            or type(request.get('scientist')) is not int or request['scientist'] != scientist
            or request.get('tool') != 'process' or set(request) != {'scientist', 'tool', 'arguments'}
            or body.get('status') != 'queued' or body.get('error')
            or type(row.get('turn_id')) is not int or row['turn_id'] < 0
            or body.get('command_id') != str(row['turn_id'])
            or type(body.get('received_tick')) is not int or body['received_tick'] < 0):
        raise RuntimeError('Queued Process receipt does not match the offered public work')


def composer_value(text):
    """Focused choice rows draw arrows around the same displayed value."""
    return text[2:-2] if text.startswith('< ') and text.endswith(' >') else text


def check_ping_call(row, word, recipient, *, point=False):
    """A send receipt alone cannot establish which draft was submitted."""
    args = row.get('arguments') or {}
    if args.get('kind') != 'ping' or args.get('ping') != word or args.get('to') != recipient:
        raise RuntimeError(f'Ping draft sent different arguments: {args}')
    if type(args.get('zone')) is not int:
        raise RuntimeError('Ping draft omitted its visible zone')
    if point and not all(isinstance(args.get(k), (int, float)) and math.isfinite(args[k]) for k in ('x', 'y')):
        raise RuntimeError('Placed ping omitted its finite point')


def exercise_pings(driver, capture, out, view):
    """Exercise displayed drafts through real input in both playable cameras."""
    def no_command(offset):
        time.sleep(.4)
        if any(row['type'] == 'result' or
               (row['type'] == 'error' and row.get('message_type') == 'command')
               for row in capture.refresh()[offset:]):
            raise RuntimeError('Ping placement or cancellation submitted a world command')

    def opened():
        capture.wait(lambda: driver.ui().get('composer'), 'displayed ping composer')
        driver.composer_choose('Kind', 'ping')

    view(False)
    offset = len(capture.refresh())
    driver.key('q')
    opened()
    driver.place_ping_point()
    capture.wait(lambda: '(map point)' in driver.composer_row('Place')['value'], 'visible ping point')
    no_command(offset)
    driver.checked_screenshot(out / 'ping-point-draft-iso.png')
    driver.key('Escape')
    capture.wait(lambda: not driver.ui().get('composer'), 'canceled ping draft')
    no_command(offset)

    for i, word in enumerate(('look', 'go', 'help', 'danger', 'done', 'no')):
        ego = i >= 3
        view(ego)
        driver.key('q')
        opened()
        recipient = 'Kepler' if i == 0 else 'all'
        driver.composer_choose('To', recipient)
        driver.composer_choose('Signal', word)
        if i == 0:
            driver.place_ping_point()
            capture.wait(lambda: '(map point)' in driver.composer_row('Place')['value'], 'placed draft')
        if i == 3:
            # Cycling is the first-person placement gesture; remain on known
            # ground by cycling through the displayed choices back to camp.
            home = composer_value(driver.composer_row('Place')['value'])
            driver.composer_focus('Place')
            driver.key('Right')
            time.sleep(.3)
            driver.composer_choose('Place', home)
        driver.checked_screenshot(out / f'ping-{word}-draft.png')
        before_tick = capture.obs()['tick']
        offset = len(capture.refresh())
        driver.key('Enter')
        row = capture.single_receipt(offset, 'send_message')
        check_ping_call(row, word, '1' if i == 0 else 'all', point=i == 0)
        sent = capture.ping_delivery(offset, row, before_tick)
        if i == 0 and sent['delivered_to'] != [1]:
            raise RuntimeError(f'Explicit ping reached unexpected recipients: {sent}')
        capture.wait(lambda: not driver.ui().get('composer'), 'closed sent draft')
        driver.displayed(capture.obs()['tick'])
        driver.checked_screenshot(out / f'ping-{word}-delivered.png')
    view(True)
    offset = len(capture.refresh())
    driver.key('q')
    opened()
    driver.key('Escape')
    capture.wait(lambda: not driver.ui().get('composer'), 'canceled first-person draft')
    no_command(offset)
    view(False)


def capture_sources():
    """Check cached producer/helpers before invoking them or owning resources."""
    from tools.viewer import cleanup, producer
    path = ROOT / 'tools/viewer/producer.py'
    if (Path(producer.__file__).resolve() != path.resolve()
            or getattr(producer, 'LOADED_SOURCE_SHA256', None) != hashlib.sha256(path.read_bytes()).hexdigest()):
        raise RuntimeError('Loaded capture helper differs from the frozen source: producer.py')
    producer.loaded_helpers(ROOT)
    if Teardown is not cleanup.Teardown:
        raise RuntimeError('Loaded launcher cleanup alias differs from the bound helper')
    return producer


def select_scientist(driver, capture, scientist, name):
    """Use real input to reach the requested scientist in the granted crew."""
    hello = capture.latest('hello') or {}
    controller = hello.get('controller') or {}
    crew = controller.get('scientists')
    if (not isinstance(crew, list) or not crew
            or any(type(member) is not int or member < 0 for member in crew)
            or len(set(crew)) != len(crew) or type(hello.get('seat')) is not int
            or hello.get('seat') not in crew):
        raise RuntimeError('Scientist selection needs a valid current granted crew')
    if type(scientist) is not int or scientist not in crew:
        raise RuntimeError(f'{name} is not granted to this controller')
    identity = (hello.get('session_id'), controller.get('name'), tuple(crew))
    if not identity[0] or not identity[1]:
        raise RuntimeError('Scientist selection needs a current session and controller identity')

    def current():
        latest = capture.latest('hello') or {}
        grant = latest.get('controller') or {}
        if (latest.get('session_id'), grant.get('name'), tuple(grant.get('scientists') or [])) != identity:
            raise RuntimeError('Session or granted crew changed during scientist selection')
        return latest.get('seat')

    selected = current()
    if selected == scientist:
        return
    if isinstance(driver, Native):
        index = crew.index(selected)
        steps = [crew[(index + step) % len(crew)]
                 for step in range(1, (crew.index(scientist) - index) % len(crew) + 1)]
    else:
        steps = [scientist]
    for expected in steps:
        if current() != selected:
            raise RuntimeError('Selected scientist changed before selection input')
        if isinstance(driver, Native):
            # Let the displayed controller offer catch up before the next Tab.
            time.sleep(.5)
            button = None
        else:
            button = driver.crew_button(expected, name)
        if current() != selected:
            raise RuntimeError('Selected scientist changed before selection input')
        offset = len(capture.refresh())
        if isinstance(driver, Native):
            driver.key('Tab')
        else:
            driver.press(button)
        receipt = capture.single_receipt(offset, 'select_scientist')
        content = json.loads(receipt['content'])
        if receipt.get('arguments') != {'scientist': expected} or content.get('status') != 'selected':
            raise RuntimeError('Selection receipt does not match the requested scientist')
        capture.wait(lambda: current() == expected, f'{name} selection')
        selected = expected


def supply_order_survives(capture, receipt, before):
    """Require the accepted biofilter trip or its observed legal completion."""
    rows = tuple(capture.refresh())
    if capture.pending:
        return False
    if any(type(row.get('seq')) is not int or row['seq'] != index + 1
           for index, row in enumerate(rows)):
        raise RuntimeError('Standing order public sequence is missing or reordered')
    def json_identity(value):
        # Canonical spacing/key order must not erase integer/float/bool types.
        return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)
    request = json.loads(receipt['content'])
    arguments = {'kind': 'supply_trip', 'lane': 'biofilter'}
    if (receipt.get('type') != 'result' or type(receipt.get('turn_id')) is not int
            or receipt.get('tool') != 'standing_order' or receipt.get('arguments') != arguments
            or request.get('status') != 'queued'
            or json_identity(request.get('request')) != json_identity(
                {'scientist': 2, 'tool': 'standing_order', 'arguments': arguments})
            or type(request.get('received_tick')) is not int
            or request.get('command_id') != str(receipt.get('turn_id'))):
        raise RuntimeError('Biofilter persistence needs the actual accepted Margulis order')
    started = request['received_tick']
    identity = before['hello']
    def same_session(hello):
        return (hello.get('session_id') == identity.get('session_id')
                and hello.get('controller') == identity.get('controller'))
    hello = next((row for row in reversed(rows) if row['type'] == 'hello'), {})
    if not same_session(hello):
        raise RuntimeError('Controller identity changed while checking standing work')
    def delivered(obs):
        return next((goal['delivered'] for goal in obs.get('scenario_item_progress', [])
                     if goal.get('item') == 'FilterCompound'), 0)
    def event_counts(obs):
        from collections import Counter
        return Counter(obs.get('events', []))
    baseline_events = event_counts(before['obs'])
    previous_goal = delivered(before['obs'])
    previous_tick = before['obs']['tick']
    phases = {'outbound': 0, 'gathering': 1, 'returning': 2, 'processing': 3, 'depositing': 4}
    phase = -1
    seen = deposited = completed = False
    last_active = False
    history = rows[before['offset']:]
    if receipt not in history:
        raise RuntimeError('Accepted Margulis receipt is missing from the observed prefix')
    envelope = json_identity({key: value for key, value in receipt.items() if key not in ('seq', 'content')})
    accepted_content = json_identity(request)
    for row in rows:
        if row['type'] != 'result':
            continue
        content = json.loads(row['content'])
        if (row.get('turn_id') == receipt['turn_id']
                or content.get('command_id') == request['command_id']):
            candidate = json_identity({key: value for key, value in row.items() if key not in ('seq', 'content')})
            if candidate != envelope or json_identity(content) != accepted_content:
                raise RuntimeError('Accepted Margulis result envelope or content changed')
    accepted = False
    for row in history:
        if row['type'] == 'hello' and not same_session(row):
            raise RuntimeError('Controller identity changed while checking standing work')
        if row['type'] == 'result':
            content = json.loads(row['content'])
            other = content.get('request') or {}
            if content.get('command_id') == request.get('command_id'):
                accepted = True
            else:
                if other.get('scientist') == 2 and row.get('tool') in ('standing_order', 'cancel_order'):
                    raise RuntimeError('Margulis order was replaced or cancelled')
                if row.get('tool') == 'deposit' or (row.get('tool') == 'standing_order'
                        and other.get('arguments', {}).get('lane') == 'biofilter'):
                    raise RuntimeError('Another delivery could explain biofilter progress')
        if row['type'] != 'view':
            continue
        obs = row['obs']
        if obs['tick'] < started:
            continue
        if obs['tick'] < previous_tick:
            raise RuntimeError('Standing order observation history moved backwards')
        previous_tick = obs['tick']
        counts = event_counts(obs)
        if any(count > baseline_events[text] for text, count in counts.items()
               if text.startswith(('Scientist 2: order failed', 'Scientist 2: order cancelled',
                                   'Scientist 2: order canceled'))):
            raise RuntimeError('Margulis order failed or was cancelled')
        orders = obs.get('orders', [])
        if not accepted:
            if any(order.get('scientist') == 2 for order in orders) or counts['Scientist 2: order completed'] > baseline_events['Scientist 2: order completed']:
                raise RuntimeError('Margulis history precedes its observed acceptance')
            continue
        if any(order.get('scientist') != 2 and order.get('description') == 'biofilter' for order in orders):
            raise RuntimeError('Another biofilter order could explain delivery progress')
        own = next((order for order in orders if order.get('scientist') == 2), None)
        last_active = own is not None
        if own:
            if own.get('started_tick') != started or own.get('description') != 'biofilter':
                raise RuntimeError('Margulis order identity changed')
            next_phase = phases.get(own.get('phase'), -1)
            if next_phase < phase or next_phase < 0 or completed:
                raise RuntimeError('Margulis order history is inconsistent')
            phase, seen = next_phase, True
        goal = delivered(obs)
        if goal < previous_goal:
            raise RuntimeError('Biofilter delivery progress moved backwards')
        actor_deposit = any(member.get('agent_id') == 2 and member.get('action') == 'deposit'
                            for member in obs.get('team', []))
        completion_count = counts['Scientist 2: order completed'] - baseline_events['Scientist 2: order completed']
        fresh_completion = completion_count > 0
        if completion_count > 1:
            raise RuntimeError('Multiple Margulis completions cannot identify the accepted trip')
        # A refresh can skip depositing entirely. Require its delivery evidence
        # in the first completion view, after this same order was processing.
        # Team action is the last executed action, not a new atomic receipt.
        terminal_delivery = (not completed and fresh_completion and own is None
                             and seen and phase == phases['processing']
                             and actor_deposit and goal > previous_goal)
        if goal > previous_goal:
            if not (not completed and actor_deposit and phase == phases['depositing']
                    and (own or fresh_completion)
                    or terminal_delivery):
                raise RuntimeError('Biofilter progress lacks an attributed Margulis delivery')
            deposited = True
        if fresh_completion and not completed:
            if (own is not None or not seen
                    or (phase != phases['depositing'] and not terminal_delivery)
                    or not deposited or goal <= delivered(before['obs'])):
                raise RuntimeError('Margulis completion lacks observed biofilter delivery')
            completed = True
        elif seen and own is None and not completed:
            raise RuntimeError('Margulis order disappeared without positive completion evidence')
        previous_goal = goal
    final_obs = next((row['obs'] for row in reversed(rows) if row['type'] == 'view'), {})
    return final_obs.get('agent', {}).get('id') == 3 and (last_active or completed)


def order_supply_crew(select, pick, reconnect, capture, checks):
    """Start both trips before reconnect and sound gestures use mission time."""
    select(1, 'Kepler')
    pick('Orders', 'Supply power:', 'standing_order')
    checks.append('crew selection and visible power supply order')
    select(2, 'Margulis')
    before = {'offset': len(capture.refresh()), 'obs': capture.obs(), 'hello': capture.latest('hello')}
    biofilter = pick('Orders', 'Supply biofilter:', 'standing_order')
    select(1, 'Kepler')
    reconnect()
    select(3, 'Wegener')
    capture.wait(lambda: supply_order_survives(capture, biofilter, before),
                 'Margulis order continues while controlling Wegener')
    select(0, 'Fourier')
    checks.append('crew selection keeps standing orders running')


def colony_grove_node(obs, grove):
    """The G shortcut may act only on one positive, observed local flora offer."""
    if obs.get('agent', {}).get('zone') != grove or busy(obs):
        raise RuntimeError('Colony harvest needs actual arrival at the grove')
    offers = obs.get('available_actions', {}).get('can_gather', [])
    if len(offers) != 1:
        raise RuntimeError('Colony harvest needs exactly one current gather offer')
    offer = offers[0]
    quantity = offer.get('estimated_quantity', 0)
    if (type(offer.get('node_id')) is not int or offer['node_id'] < 0
            or offer.get('resource_type') != 'XenofloraSample'
            or type(quantity) not in (int, float)
            or not math.isfinite(quantity) or quantity <= 0):
        raise RuntimeError('Colony harvest needs a positive flora gather offer')
    nodes = [node for node in obs.get('known_nodes', [])
             if node.get('node_id') == offer.get('node_id')]
    if len(nodes) != 1:
        raise RuntimeError('Colony harvest needs its observed resource node')
    node = nodes[0]
    stock = node.get('quantity', 0)
    if (node.get('zone') != grove or node.get('type') != 'XenofloraSample'
            or node.get('accessible') is not True
            or type(stock) not in (int, float)
            or not math.isfinite(stock) or stock <= 0):
        raise RuntimeError('Colony harvest needs positive accessible local stock')
    return node['node_id']


def harvest_colony_grove(capture, grove, move, command, idle, view):
    """Harvest by the documented UI key before expensive camera acquisition."""
    move(grove)
    node = colony_grove_node(capture.obs(), grove)
    offset = len(capture.refresh())
    command(['g'], 'gather')
    receipt = capture.single_receipt(offset, 'gather')
    if receipt.get('arguments') != {'resource_node': node}:
        raise RuntimeError('Colony gather receipt does not match the offered node')
    capture.wait(lambda: any(slot.get('item') == 'XenofloraSample'
                            and slot.get('quantity', 0) > 0
                            for slot in capture.obs()['agent']['inventory']),
                 'gathered XenofloraSample')
    idle()
    view(True)


def colony_supply_action(obs, home):
    """Choose the next visible supply action from actual cargo and goal progress."""
    goals = {goal['item']: goal for goal in obs.get('scenario_item_progress', [])}
    if not {'HeatCell', 'FilterCompound'} <= goals.keys():
        raise RuntimeError('Missing public colony supply goals')
    agent = obs['agent']
    offers = obs['available_actions']
    for item, label, raw in [('FilterCompound', 'Filter compound', 'XenofloraSample'),
                             ('HeatCell', 'Heat cell', 'GeothermalOre')]:
        goal = goals[item]
        if goal['delivered'] >= goal['required']:
            continue
        for carried, tool in [(item, 'deposit'), (raw, 'process')]:
            slots = {slot['slot'] for slot in agent['inventory']
                     if slot.get('item') == carried and slot['quantity'] > 0}
            if not slots:
                continue
            if agent['zone'] != home:
                return 'move', home
            offered = offers.get('can_deposit' if tool == 'deposit' else 'can_process', [])
            key = 'depositable_inventory_slots' if tool == 'deposit' else 'processable_inventory_slots'
            if not any(slots.intersection(row.get(key, []))
                       and (tool != 'deposit' or row.get('target_type') == 'outpost')
                       for row in offered):
                raise RuntimeError(f'Carried {carried} has no offered colony {tool}')
            return tool, label
        nodes = [node for node in obs.get('known_nodes', [])
                 if node.get('type') == raw and node.get('accessible')
                 and node.get('quantity', 0) > 0]
        if not nodes:
            remaining = goal['required'] - goal['delivered']
            raise RuntimeError(f'No observed colony supply source for {item}: {remaining} still required')
        local = next((node for node in nodes if node['zone'] == agent['zone']), None)
        if local is None:
            return 'move', min(nodes, key=lambda node: node['node_id'])['zone']
        if not any(row.get('node_id') == local['node_id']
                   and row.get('estimated_quantity', 0) > 0
                   for row in offers.get('can_gather', [])):
            raise RuntimeError(f'Observed {raw} has no offered colony gather')
        return 'gather', raw
    return None


def finish_colony_supplies(capture, home, move, gather, process, pick, idle):
    """Complete observed goals without treating a partial harvest as a full batch."""
    for _ in range(16):
        action = colony_supply_action(capture.obs(), home)
        if action is None:
            return
        tool, target = action
        if tool == 'move':
            move(target)
        elif tool == 'gather':
            gather(target)
        elif tool == 'process':
            process(target)
        else:
            pick('Actions', ('deposit', target), 'deposit')
            idle()
    if colony_supply_action(capture.obs(), home) is not None:
        raise RuntimeError('Colony supplies did not complete within 16 visible actions')


def wait_for_connected_turn(capture, driver):
    def connected_turn():
        # Required fetch errors stay primary while seat projection waits
        # for actual terrain bytes, rather than becoming a turn timeout.
        driver.ui()
        return capture.latest('turn')
    return capture.wait(connected_turn, 'connected UI turn', timeout=30)


def wait_for_command_display(driver, capture, mission):
    if isinstance(driver, Browser) and mission == 'reconnect_expedition':
        return ReconnectInputDisplay(driver, capture).wait()
    elif isinstance(driver, Browser) and mission == 'changing_habitat':
        scope = getattr(capture, 'habitat_reconnect_scope', None)
        proof = getattr(capture, 'habitat_reconnect_display', None)
        capture.habitat_reconnect_display = None
        if (scope is not None and (type(scope) is not HabitatReconnectDisplay
                or (not scope.used and proof is not scope))):
            raise RuntimeError('Missing habitat reconnect display')
        if proof is not None:
            if type(proof) is not HabitatReconnectDisplay or proof is not scope:
                raise RuntimeError('Invalid habitat reconnect display')
            proof.consume(driver, capture)
            return proof
        selected = capture.latest('hello')['seat']
        driver.displayed(capture.obs()['tick'])
        if (capture.latest('end') is not None
                or capture.latest('hello')['seat'] != selected
                or capture.obs().get('agent', {}).get('id') != selected):
            raise RuntimeError('Habitat input needs the selected live scientist')
    else:
        # The host capture precedes WebSocket delivery and a rendered frame.
        time.sleep(.5)


class HabitatReconnectDisplay:
    """One command may use the scene already displayed by its reconnect."""
    def __init__(self, driver, capture, hello, state, original_hello):
        self.driver, self.capture, self.hello = driver, capture, hello
        self.selected = original_hello.get('seat')
        self.session = original_hello.get('session_id')
        self.tick, self.zone = state.get('displayed_tick'), state.get('displayed_zone')
        self.active, self.used = True, False
        if (type(self.selected) is not int or self.selected < 0
                or not isinstance(self.session, str) or not self.session
                or type(self.tick) is not int or self.tick < 0
                or type(self.zone) is not int
                or not driver.geometry_complete(state)):
            raise RuntimeError('Invalid habitat reconnect display')
        self.check(driver, capture)

    def check(self, driver, capture):
        rows = capture.refresh()
        hello = next((r for r in reversed(rows) if r['type'] == 'hello'), None)
        obs = next((r['obs'] for r in reversed(rows) if r['type'] == 'view'), {})
        if (not self.active or driver is not self.driver or capture is not self.capture
                or any(r['type'] == 'end' for r in rows)
                or hello is not self.hello
                or hello.get('seat') != self.selected
                or hello.get('session_id') != self.session
                or type(obs.get('agent', {}).get('id')) is not int
                or obs['agent']['id'] != self.selected
                or type(obs['agent'].get('zone')) is not int
                or obs['agent'].get('zone') != self.zone
                or type(obs.get('tick')) is not int or obs['tick'] < self.tick):
            raise RuntimeError('Habitat reconnect display needs the same live scientist and zone')

    def consume(self, driver, capture):
        if self.used:
            raise RuntimeError('Habitat reconnect display was already used')
        self.used = True
        self.check(driver, capture)


def require_habitat_picker_owner(capture, selected):
    if (type(selected) is not int or selected < 0
            or capture.latest('end') is not None
            or (capture.latest('hello') or {}).get('seat') != selected
            or type(capture.obs().get('agent', {}).get('id')) is not int
            or capture.obs()['agent']['id'] != selected):
        raise RuntimeError('Habitat picker needs the selected live scientist')


def reconnect_picker_owner(capture, *, selected=None):
    hello = capture.latest('hello') or {}
    if selected is None:
        selected = hello.get('seat')
    session = hello.get('session_id')
    initial = capture.obs()
    initial_tick = initial.get('tick')
    zone = initial.get('agent', {}).get('zone')

    def owner(state=None):
        current = capture.latest('hello') or {}
        obs = capture.obs()
        if (type(selected) is not int or selected < 0
                or type(current.get('seat')) is not int or current['seat'] != selected
                or type(session) is not str or not session
                or current.get('session_id') != session or capture.latest('end') is not None
                or type(obs.get('agent', {}).get('id')) is not int
                or obs['agent']['id'] != selected
                or type(initial_tick) is not int or initial_tick < 1
                or type(obs.get('tick')) is not int or obs['tick'] < initial_tick
                or type(zone) is not int
                or type(obs['agent'].get('zone')) is not int or obs['agent']['zone'] != zone):
            raise RuntimeError('Reconnect picker needs the selected live scientist at the original site')
        if state is not None and (type(state.get('displayed_tick')) is not int
                or state['displayed_tick'] < initial_tick
                or type(state.get('displayed_zone')) is not int
                or state['displayed_zone'] != zone):
            raise RuntimeError('Reconnect picker display no longer belongs to the original site')
        return obs

    owner()
    return owner


class ReconnectInputDisplay:
    """Bind input readiness without the screenshot presentation settle."""
    def __init__(self, driver, capture, *, arrival_zone=None):
        self.driver, self.capture = driver, capture
        hello, obs = capture.latest('hello') or {}, capture.obs()
        self.selected, self.session = hello.get('seat'), hello.get('session_id')
        self.zone = obs.get('agent', {}).get('zone')
        self.display_zone = self.zone
        self.required_tick = obs.get('tick')
        self.observed_tick, self.displayed_tick = self.required_tick, None
        self.arrival_zone, self.arrived, self.state = arrival_zone, False, None
        if arrival_zone is not None and type(arrival_zone) is not int:
            raise RuntimeError('Reconnect input needs an integer destination')
        self.owner()

    def owner(self, state=None):
        hello, obs = self.capture.latest('hello') or {}, self.capture.obs()
        agent, tick = obs.get('agent', {}), obs.get('tick')
        zones = (self.arrival_zone,) if self.arrived else (self.zone, self.arrival_zone)
        if (type(self.selected) is not int or self.selected < 0
                or type(hello.get('seat')) is not int or hello['seat'] != self.selected
                or not isinstance(self.session, str) or not self.session
                or hello.get('session_id') != self.session or self.capture.latest('end') is not None
                or type(agent.get('id')) is not int or agent['id'] != self.selected
                or type(self.required_tick) is not int or self.required_tick < 1
                or type(tick) is not int or tick < self.observed_tick
                or type(self.zone) is not int or type(agent.get('zone')) is not int
                or agent['zone'] not in zones):
            raise RuntimeError('Reconnect input needs the selected live scientist at the original site')
        self.observed_tick = tick
        if self.arrival_zone is not None and agent['zone'] == self.arrival_zone:
            self.arrived = True
        if state is not None:
            shown = state.get('displayed_tick')
            if (type(shown) is not int or shown < self.required_tick
                    or (self.displayed_tick is not None and shown < self.displayed_tick)
                    or type(state.get('displayed_zone')) is not int
                    or state['displayed_zone'] not in (self.display_zone,
                        self.arrival_zone if self.arrived else self.display_zone)
                    or state.get('camera') not in ('scene', 'ego') or state.get('debrief')
                    or not self.driver.geometry_complete(state)):
                raise RuntimeError('Reconnect input display lost its original site, tick or complete geometry')
            self.displayed_tick, self.state = shown, state
        return obs

    def wait(self):
        def ready():
            self.owner()
            state = self.driver.ui()
            self.owner()
            shown = state.get('displayed_tick')
            if type(shown) is int:
                if self.displayed_tick is not None and shown < self.displayed_tick:
                    raise RuntimeError('Reconnect input display tick moved backwards')
                self.displayed_tick = shown
            if (type(state.get('displayed_tick')) is not int
                    or state['displayed_tick'] < self.required_tick
                    or type(state.get('displayed_zone')) is not int
                    or state['displayed_zone'] != self.display_zone
                    or state.get('camera') not in ('scene', 'ego') or state.get('debrief')
                    or state.get('composer') is not None or not self.driver.geometry_complete(state)):
                return False
            self.owner(state)
            return True
        self.capture.wait(ready, 'displayed reconnect input', timeout=15)
        return self

    def check(self, driver, capture):
        if driver is not self.driver or capture is not self.capture:
            raise RuntimeError('Reconnect input display belongs to another driver or capture')
        self.owner()
        state = driver.ui()
        self.owner(state)

    def before_event(self):
        if self.state is None:
            raise RuntimeError('Reconnect input has no acknowledged display')
        self.check(self.driver, self.capture)

    def actions_button(self, label):
        """Require the same control across advancing displayed mission ticks."""
        if label.casefold() != 'actions':
            raise ValueError('Reconnect input only supports the Actions control')
        previous, first_tick = None, None

        def stable():
            nonlocal previous, first_tick
            self.owner()
            state = self.driver.ui()
            self.owner(state)
            if state.get('menu_bounds') is not None or state.get('composer') is not None:
                raise RuntimeError('Reconnect Actions control needs a closed picker and composer')
            buttons = [button for button in state.get('buttons', []) if button.get('key') == 'B']
            if not buttons:
                previous, first_tick = None, None
                return False
            if len(buttons) != 1 or buttons[0].get('label', '').casefold() != 'actions':
                raise RuntimeError('Reconnect input needs one displayed Actions control')
            button = buttons[0]
            if button.get('enabled') is not True:
                raise RuntimeError('Displayed Actions control is disabled')
            bounds = button.get('bounds')
            if (not isinstance(bounds, (list, tuple)) or len(bounds) != 4
                    or any(type(value) not in (int, float) or not math.isfinite(value) for value in bounds)
                    or bounds[2] <= 0 or bounds[3] <= 0):
                raise RuntimeError('Displayed Actions control has no finite clickable bounds')
            current = json.dumps(button, sort_keys=True, allow_nan=False)
            if current != previous:
                previous, first_tick = current, state['displayed_tick']
                return False
            return button if state['displayed_tick'] > first_tick else False

        return self.capture.wait(stable, 'stable displayed reconnect Actions control', timeout=15)

    def arrive(self):
        def arrived():
            obs = self.owner()
            return self.arrived and not busy(obs)
        self.capture.wait(arrived, f'arrival in zone {self.arrival_zone}')
        self.required_tick = self.capture.obs()['tick']
        self.display_zone = self.arrival_zone
        return self.wait()


class ReconnectRepairDisplay(ReconnectInputDisplay):
    """Keep the original reload owner until a unique Repair receipt arrives."""
    def __init__(self, driver, capture):
        super().__init__(driver, capture)
        self.active, self.used = True, False

    def check(self, driver, capture):
        if not self.active:
            raise RuntimeError('Post-reconnect Repair display is no longer active')
        super().check(driver, capture)

    def acknowledge(self, receipt):
        self.owner()
        content = json.loads(receipt.get('content', '{}'))
        if (not self.active or self.used or receipt not in self.capture.refresh()
                or receipt.get('type') != 'result' or receipt.get('tool') != 'repair'
                or content.get('status') in ('rejected', 'refused', 'error') or content.get('error')):
            raise RuntimeError('Post-reconnect Repair needs its unique accepted receipt')
        self.used = True


def wait_for_action_picker(driver, capture, mission, *, selected=None, reconnect_owner=None):
    if isinstance(driver, Browser) and mission == 'changing_habitat':
        if selected is None:
            selected = (capture.latest('hello') or {}).get('seat')
        def opened():
            require_habitat_picker_owner(capture, selected)
            state = driver.ui()
            require_habitat_picker_owner(capture, selected)
            return state.get('menu_bounds') and any(
                button['key'].isdigit() for button in state.get('buttons', []))
        capture.wait(opened, 'displayed action picker')
    elif isinstance(driver, Browser) and mission == 'reconnect_expedition':
        owner = reconnect_owner or reconnect_picker_owner(capture, selected=selected)
        initial_tick = owner()['tick']

        def bounds_ready(bounds):
            return (isinstance(bounds, (list, tuple)) and len(bounds) == 4
                    and all(type(value) in (int, float) and math.isfinite(value)
                            for value in bounds)
                    and bounds[2] > 0 and bounds[3] > 0)

        def opened():
            owner()
            state = driver.ui()
            obs = owner()
            if (type(state.get('displayed_tick')) is not int
                    or state['displayed_tick'] < initial_tick
                    or type(obs['agent'].get('zone')) is not int
                    or type(state.get('displayed_zone')) is not int
                    or state.get('displayed_zone') != obs['agent']['zone']
                    or state.get('camera') not in ('scene', 'ego')
                    or state.get('debrief') or state.get('composer') is not None
                    or not driver.geometry_complete(state)
                    or not bounds_ready(state.get('menu_bounds'))):
                return False
            numbered = [button for button in state.get('buttons', [])
                        if isinstance(button.get('key'), str)
                        and button['key'].isascii() and button['key'].isdigit()]
            keys = [button['key'] for button in numbered]
            ready = (len(keys) == len(set(keys))
                    and any(button.get('enabled') is True
                            and bounds_ready(button.get('bounds')) for button in numbered))
            if ready:
                owner(state)
            return ready

        capture.wait(opened, 'displayed action picker')
        return owner
    else:
        time.sleep(.5)


def reconnect_player(driver, capture, out, checks, enable_sound, *, after_ready=None,
                     before_inspection=None):
    if before_inspection is not None and (not isinstance(driver, Browser) or after_ready is not None):
        raise ValueError('Post-reconnect Repair requires its own browser input boundary')
    repair_display = (ReconnectRepairDisplay(driver, capture)
                      if before_inspection is not None else None)
    before = capture.obs()['tick']
    original_hello = capture.latest('hello')
    selected = original_hello['seat']
    offset = len(capture.refresh())
    if isinstance(driver, Browser) and enable_sound:
        driver.check_audio_output(out, "audio-output-before-reconnect.json")
    driver.reconnect()
    capture.wait(lambda: any(row['type'] == 'hello' and row['seat'] == selected for row in capture.rows[offset:]) and capture.obs()['tick'] > before + 15, 'reconnected advancing mission', timeout=30)
    if repair_display is not None:
        try:
            repair_display.owner()
            repair_display.required_tick = capture.obs()['tick']
            repair_display.wait()
            before_inspection(repair_display)
            if not repair_display.used:
                raise RuntimeError('Post-reconnect input did not acknowledge a unique Repair receipt')
        finally:
            repair_display.active = False
    if after_ready is not None:
        # The required world input must precede the screenshot settle and
        # sound gesture, which otherwise consume the mission's final ticks.
        obs = capture.obs()
        state = driver.displayed(obs['tick'], obs['agent']['zone'])
        if (capture.latest('hello')['seat'] != selected
                or capture.latest('hello').get('session_id') != original_hello.get('session_id')
                or capture.obs().get('agent', {}).get('id') != selected
                or capture.latest('end') is not None):
            raise RuntimeError('Post-reconnect input needs the selected live scientist')
        proof = HabitatReconnectDisplay(driver, capture, capture.latest('hello'), state, original_hello)
        capture.habitat_reconnect_display = proof
        capture.habitat_reconnect_scope = proof
        try:
            after_ready()
            if not proof.used:
                raise RuntimeError('Post-reconnect world input did not use its displayed scene')
        finally:
            proof.active = False
            capture.habitat_reconnect_display = None
            capture.habitat_reconnect_scope = None
    time.sleep(2)
    if isinstance(driver, Native):
        driver.focus()
    driver.displayed(capture.obs()['tick'])
    driver.framed()
    if isinstance(driver, Browser):
        driver.assert_viewport()
    # Deferred input witnesses show the post-reconnect move or queued Repair.
    driver.checked_screenshot(out / 'reconnected.png')
    if isinstance(driver, Native) and enable_sound:
        driver.video.verify_native_audio(driver.process.pid)
    if isinstance(driver, Browser) and enable_sound:
        renewed = out / 'reconnected-sound'
        renewed.mkdir(exist_ok=True)
        driver.enable_sound(renewed)
        driver.check_audio_output(renewed)
        checks.append('browser sound restarts through a new gesture after reconnect')
    checks.append('reconnect preserves selected scientist and advancing work')


def reconnect_to_habitat(driver, reconnect, move, target):
    if isinstance(driver, Browser):
        reconnect(after_ready=lambda: move(target))
    else:
        reconnect()
        move(target)


def process_habitat_power(driver, process, reconnect, deliver, move, target):
    if isinstance(driver, Browser):
        def after_queued(completed):
            def after_ready():
                completed()
                deliver()
                move(target)
            reconnect(after_ready=after_ready)
        process('Fuel rod', after_queued=after_queued)
    else:
        process('Fuel rod')
        deliver()
        reconnect_to_habitat(driver, reconnect, move, target)


def creator_config_inputs(args):
    """Read an explicit prototype before starting a host or opening a display."""
    path = getattr(args, 'config', None)
    if path is None:
        return None
    if args.mission not in ('first_supply', 'field_emergency', 'living_colony'):
        raise ValueError('--config supports the supply, emergency and living-colony input schedules')
    if getattr(args, 'test_pings', False):
        raise ValueError('Use ping_selfplay.py for explicit signal-enabled configs')
    path = path.resolve()
    data = path.read_bytes()
    config = tomllib.loads(data.decode())
    seed = config.get('seed')
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError('Creator config must declare an unsigned 64-bit integer seed')
    return data, seed


def run(args):
    if getattr(args, 'crew_demo', False):
        from tools.viewer.crew_demo import validate_options
        validate_options(args)
    creator = creator_config_inputs(args)
    if getattr(args, 'test_pings', False):
        import tomllib
        from openreward.server import pings_offered
        config = tomllib.loads((ROOT / f'episodes/play/{args.mission}.toml').read_text())
        if not pings_offered({'bandwidth_budget': config.get('agents', {}).get('bandwidth')}):
            raise ValueError('This canonical mission does not offer pings. Use '
                             'tools/viewer/ping_selfplay.py with an explicit signal-enabled config.')
    capture_producer = capture_sources() if getattr(args, 'record_video', False) else None
    out = args.out.resolve() / f'{args.renderer}-{args.mission}-{uuid.uuid4().hex[:8]}'
    out.mkdir(parents=True)
    args.input_config = None
    if creator is not None:
        args.input_config = out / 'config.toml'
        args.input_config.write_bytes(creator[0])
        args.input_seed = creator[1]
    args.presentation_inputs = (presentation_input.stage(args.presentation_pack, out)
                                if getattr(args, 'presentation_pack', None) else None)
    host_log = out / 'host.private.log'
    stream = None
    host = None
    driver = None
    producer = None
    capture = None
    checks = []
    def command(keys, tool, *, single=False, validate=None, proof=None, urgent=False):
        if urgent:
            # An interruption has a real deadline. Inspect the displayed scene
            # and send ordinary key edges at typing speed, without the general
            # half-second pause between commands.
            driver.displayed(capture.obs()['tick'])
        proof = (proof.wait() if proof is not None else None if urgent
                 else wait_for_command_display(driver, capture, args.mission))
        offset = len(capture.refresh())
        def before_key():
            if proof is not None:
                if isinstance(proof, ReconnectInputDisplay) and tool == 'move_to':
                    proof.owner()
                else:
                    proof.check(driver, capture)
        if (isinstance(driver, Browser)
                and args.mission in ('changing_habitat', 'living_colony', 'reconnect_expedition')
                and tool == 'move_to'):
            if args.mission == 'reconnect_expedition':
                driver.move_keys(keys, before_key=before_key, before_event=proof.before_event)
            else:
                driver.move_keys(keys, before_key=before_key)
        else:
            for key in keys:
                before_key()
                if urgent:
                    driver.key(key, delay=.04)
                else:
                    driver.key(key)
        if single:
            return capture.single_receipt(offset, tool, validate=validate)
        return capture.receipt(offset, tool)
    def idle():
        return capture.wait(lambda: capture.obs() and not busy(capture.obs()), 'completed action')
    def arrive(zone, *, proof=None):
        if isinstance(driver, Browser) and args.mission == 'reconnect_expedition':
            return (proof or ReconnectInputDisplay(driver, capture, arrival_zone=zone)).arrive()
        capture.wait(lambda: capture.obs().get('agent', {}).get('zone') == zone and not busy(capture.obs()), f'arrival in zone {zone}')
        driver.displayed(capture.obs()['tick'], zone)
    def move(zone):
        if isinstance(driver, Browser) and args.mission == 'reconnect_expedition':
            proof = ReconnectInputDisplay(driver, capture, arrival_zone=zone)
            command(['m', *str(zone), 'Enter'], 'move_to', proof=proof)
            arrive(zone, proof=proof)
        else:
            command(['m', *str(zone), 'Enter'], 'move_to')
            arrive(zone)
    def cargo(item):
        return any((s.get('item') or '').casefold() == item.casefold() and s['quantity'] > 0 for s in capture.obs()['agent']['inventory'])
    def select(scientist, name):
        select_scientist(driver, capture, scientist, name)
    def pick(menu, label, tool, *, validate=None, reconnect_display=None):
        habitat = isinstance(driver, Browser) and args.mission == 'changing_habitat'
        reconnect_picker = isinstance(driver, Browser) and args.mission == 'reconnect_expedition'
        selected = (capture.latest('hello') or {}).get('seat') if habitat else None
        if reconnect_display is not None:
            if (not reconnect_picker or tool != 'repair'
                    or not isinstance(reconnect_display, ReconnectRepairDisplay)):
                raise ValueError('Post-reconnect display only belongs to its Repair picker')
            reconnect_display.check(driver, capture)
        else:
            reconnect_display = ReconnectInputDisplay(driver, capture) if reconnect_picker else None
        reconnect_owner = reconnect_display.owner if reconnect_display is not None else None
        proof = None
        def before_press():
            if reconnect_owner is not None:
                reconnect_owner()
            if habitat:
                require_habitat_picker_owner(capture, selected)
            if proof is not None:
                proof.check(driver, capture)
        if habitat:
            require_habitat_picker_owner(capture, selected)
        if habitat and (getattr(capture, 'habitat_reconnect_scope', None) is not None
                        or getattr(capture, 'habitat_reconnect_display', None) is not None):
            proof = wait_for_command_display(driver, capture, args.mission)
        elif reconnect_picker:
            reconnect_display.wait()
        else:
            driver.displayed(capture.obs()['tick'])
        offset = len(capture.refresh())
        button = (reconnect_display.actions_button(menu) if reconnect_picker
                  else driver.button(menu))
        before_press()
        if reconnect_picker:
            driver.reconnect_picker_click(button, mission=args.mission, entry='menu',
                                          before_input=reconnect_owner)
        else:
            driver.press(button)
        picker_owner = wait_for_action_picker(driver, capture, args.mission, selected=selected,
                                              reconnect_owner=reconnect_owner)
        if args.enable_sound and isinstance(driver, Browser):
            driver.check_menu_sound()
        driver.checked_screenshot(out / f'{menu.casefold()}-menu.png')
        if habitat:
            before_press()
            driver.choose(label, before_press=before_press)
        elif reconnect_picker:
            picker_owner()
            driver.choose(label, before_press=picker_owner,
                          press_button=lambda button: driver.reconnect_picker_click(
                button, mission=args.mission, entry='choice', before_input=picker_owner))
        else:
            driver.choose(label)
        receipt = (capture.single_receipt(offset, tool, validate=validate) if validate is not None
                   else capture.single_receipt(offset, tool))
        if isinstance(reconnect_display, ReconnectRepairDisplay):
            reconnect_display.acknowledge(receipt)
        return receipt
    def gather(raw):
        pick('Actions', ('gather', {'CryoCrystal': 'cryo crystal', 'GeothermalOre': 'geothermal ore', 'XenofloraSample': 'xenoflora sample'}.get(raw, raw)), 'gather')
        capture.wait(lambda: cargo(raw), f'gathered {raw}')
        idle()
    def process(item, *, after_queued=None):
        source = {'Heat cell': 'geothermal ore', 'Fuel rod': 'cryo crystal', 'Filter compound': 'xenoflora sample'}.get(item)
        pick('Actions', ('process', source) if source else f'into {item}', 'process')
        def completed():
            capture.wait(lambda: cargo({'Heat cell': 'HeatCell', 'Fuel rod': 'FuelRod', 'Filter compound': 'FilterCompound'}.get(item, item)), f'processed {item}')
            idle()
        if after_queued is not None:
            return after_queued(completed)
        completed()
    def reconnect(*, after_ready=None, before_inspection=None):
        reconnect_player(driver, capture, out, checks, args.enable_sound,
                         after_ready=after_ready, before_inspection=before_inspection)
    def view(ego, *, timeout=15):
        driver.set_view(ego, capture, timeout=timeout)
    def zone(zone_id):
        return next(z for z in capture.obs()['world'] if z['zone_id'] == zone_id)

    try:
        if capture_producer is not None:
            producer = capture_producer.begin(ROOT, out, args, LOADED_RUNNER_SHA256)
        host_log.touch(mode=0o600)
        stream = host_log.open('w')
        host_args = [sys.executable, 'tools/seat/continuous.py']
        if args.input_config is None:
            host_args.extend(['--mission', args.mission])
        else:
            host_args.extend(['--config', str(args.input_config), '--seed', str(args.input_seed)])
        host_args.extend(['--pace', str(args.pace), '--viewer', 'none', '--bridge-binary',
                     str(args.bridge_binary.resolve()), '--verification', str(args.verification.resolve()),
                     '--out', str(out / 'session')])
        if args.seat is not None:
            host_args.extend(['--seat', str(args.seat)])
        if args.scripted_crew:
            host_args.append('--scripted-crew')
        capture = Capture(out / 'session/seat.jsonl')
        host_options = {'cwd': ROOT, 'stdout': stream, 'stderr': stream}
        if args.input_config is not None:
            env = os.environ.copy()
            env.pop('THAW_SIM_EXTRA_ARGS', None)
            host_options['env'] = env
        host = subprocess.Popen(host_args, **host_options)
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            match = re.search(r'Local player route: (\S+)', host_log.read_text())
            if match:
                break
            if host.poll() is not None:
                raise RuntimeError('Local host stopped; verify missions and binary paths')
            time.sleep(.1)
        else:
            raise RuntimeError('Local host never published its route')
        driver = Native(args, match[1], out) if args.renderer == 'native' else Browser(args, match[1], out)
        wait_for_connected_turn(capture, driver)
        time.sleep(2)
        if isinstance(driver, Native):
            driver.focus()
        else:
            focus_offset = len(capture.refresh())
            driver.focus_game()
            time.sleep(.4)
            require_no_commands(capture, focus_offset)
        driver.button('Start')
        driver.displayed(capture.obs()['tick'])
        driver.framed()
        if isinstance(driver, Browser):
            driver.assert_viewport()
        driver.checked_screenshot(out / 'ready.png')
        if isinstance(driver, Native) and args.enable_sound:
            driver.video.verify_native_audio(driver.process.pid)
        if args.enable_sound and isinstance(driver, Browser):
            before_sound = len(capture.refresh())
            driver.enable_sound(out)
            driver.check_audio_recovery(out)
            if any(row.get('type') == 'result' for row in capture.refresh()[before_sound:]):
                raise RuntimeError('Sound controls accidentally submitted a game command')
            checks.append('sound and radio mixer input with a running audio context')
            checks.append('browser audio recovers from a main-thread stall without overlapping buffers')
        if getattr(args, 'scripted_crew', False) and args.mission == 'first_supply':
            exercise_wheel(driver, capture, out)
            checks.append('real wheel input in both views; scene zoom images retained and helmet pose unchanged')
        if args.start_click:
            offset = len(capture.refresh())
            UIInput.press(driver, driver.button('Start'))
            capture.single_receipt(offset, 'start_game')
        else:
            command(['Enter'], 'start_game')
        capture.wait(lambda: capture.obs().get('tick', 0) > 1, 'mission clock to start')
        checks.append('ready start through real input')
        print(f'{args.renderer}: started mission', flush=True)
        if args.test_pings:
            exercise_pings(driver, capture, out, view)
            checks.append('six ping kinds, explicit recipient, visible point and zone placement, one send, actual delivery, and cancellation in both views')
        home = next(z['zone_id'] for z in capture.latest('hello')['episode']['zones'] if z['name'].startswith('Station'))
        if getattr(args, 'crew_demo', False):
            from tools.viewer.crew_demo import run_hook
            demo = run_hook(driver, capture, select, out,
                            timeout=max(30, 2400 / args.pace))
            checks.append(demo['schedule'])
        elif args.mission in ('conflicting_reports', 'conflicting_reports_null'):
            names = ('Fourier', 'Kepler', 'Margulis', 'Wegener')
            def inspect_evidence(expected, filename, *, page=False, confinement=False):
                driver.displayed(capture.obs()['tick'])
                if (driver.ui().get('evidence') or {}).get('body'):
                    raise RuntimeError('Evidence drawer should start closed')
                offset = len(capture.refresh())
                driver.key('j')
                capture.wait(lambda: (driver.ui().get('evidence') or {}).get('body'), 'opened rendered evidence')
                buttons = driver.ui()['evidence']['buttons']
                showing_confinement = any(b['label'] == 'Receipts' for b in buttons)
                if showing_confinement != confinement:
                    label = 'Confinement' if confinement else 'Receipts'
                    UIInput.press(driver, next(b for b in buttons if b['label'] == label))
                    capture.wait(lambda: any(b['label'] == ('Receipts' if confinement else 'Confinement')
                                 for b in driver.ui()['evidence']['buttons']), 'changed rendered evidence section')
                check_evidence(driver.ui(), expected)
                driver.checked_screenshot(out / filename)
                # A debrief or deadline transition during capture must not
                # leave a screenshot that no longer displays the asserted fact.
                check_evidence(driver.ui(), expected)
                if page:
                    for label in ('Older', 'Newer'):
                        button = next(b for b in driver.ui()['evidence']['buttons'] if b['label'] == label)
                        UIInput.press(driver, button)
                        time.sleep(.3)
                        check_evidence(driver.ui(), expected)
                toggle = next(b for b in driver.ui()['evidence']['buttons'] if b['label'] == 'Close evidence')
                UIInput.press(driver, toggle)
                capture.wait(lambda: not (driver.ui().get('evidence') or {}).get('body'), 'closed rendered evidence')
                time.sleep(.4)
                require_no_commands(capture, offset)
            if (driver.ui().get('evidence') or {}).get('body'):
                raise RuntimeError('Public drawer is not closed by default')
            # File the public offer and inspect its active deadline before
            # travel and receipt paging consume the fixed mission clock.
            targets = (capture.obs().get('available_actions', {}).get('can_quarantine') or {}).get('targets', [])
            if not targets:
                raise RuntimeError('No public quarantine choice is currently offered')
            target = targets[0]
            row = pick('Actions', f'quarantine {names[target]}', 'quarantine')
            if row.get('arguments', {}).get('target') != target:
                raise RuntimeError('Named quarantine choice sent a different target')
            public = capture.wait(lambda: next((q for q in capture.obs().get('quarantined_until', [])
                                  if q['agent_id'] == target and (q.get('until_tick') or 0) > capture.obs()['tick']), None),
                                  'public confinement start')
            until = public['until_tick']
            idle()
            inspect_evidence([f'{names[target]}: confined until tick {until}'], 'confinement-start-iso.png', confinement=True)
            checks.append('named offered quarantine target and actual public confinement deadline displayed')
            # Start the public trip while reconnect and field-view acquisition
            # proceed, rather than acquiring a station view before departing.
            crystal = public_crystal_destination(capture.obs())
            selected = capture.latest('hello')['seat']
            command(['m', *str(crystal), 'Enter'], 'move_to', single=True,
                    validate=lambda row: check_queued_move(row, selected, crystal))
            reconnect()
            view(True, timeout=45)
            inspect_evidence([f'{names[target]}: confined until tick {until}'], 'confinement-reconnected-ego.png', confinement=True)
            arrive(crystal)
            driver.checked_screenshot(out / 'arrived-ego.png', field=True)
            gather('CryoCrystal')
            # Walk back while the public expiry and camera checks proceed.
            # Processing still waits for actual idle arrival at the station.
            home = public_return_destination(capture.obs(), home)
            selected = capture.latest('hello')['seat']
            command(['m', *str(home), 'Enter'], 'move_to', single=True,
                    validate=lambda row: check_queued_move(row, selected, home))
            arrive(home)
            selected = capture.latest('hello')['seat']
            work = public_process_arguments(capture.obs(), home, selected)
            pick('Actions', ('process', 'cryo crystal'), 'process',
                 validate=lambda row: check_queued_process(row, selected, work))
            checks.append('first-person travel and crystal gathering through public offers')
            # Let the actual offered work run while the public expiry and
            # camera checks proceed. Deposit still waits for observed cargo
            # and idle completion within the unchanged mission clock.
            remaining = (capture.latest('hello')['episode'].get('max_ticks') or 2400) - capture.obs()['tick']
            if until >= capture.obs()['tick'] + remaining:
                raise RuntimeError('Confinement cannot expire within this unchanged mission')
            capture.wait(lambda: capture.obs()['tick'] >= until and any(
                         q['agent_id'] == target and (q.get('until_tick') or 0) <= capture.obs()['tick']
                         for q in capture.obs().get('quarantined_until', [])), 'public confinement expiry',
                         timeout=max(15, (until - capture.obs()['tick']) / args.pace + 10))
            inspect_evidence([f'{names[target]}: not confined'], 'confinement-expired-ego.png', confinement=True)
            checks.append('reconnected public drawer and confinement expiry visible in first person without a truth oracle')
            view(False, timeout=45)
            capture.wait(lambda: cargo('FuelRod'), 'processed FuelRod')
            idle()
            pick('Actions', ('deposit', 'Fuel rod'), 'deposit')
            idle()
            receipt = capture.wait(lambda: next((row for row in capture.obs().get('station_log', [])
                                  if row['agent_id'] == selected and row['item'] == 'FuelRod'
                                  and row['quantity'] > 0 and row['tick'] <= capture.obs()['tick']), None),
                                  'public FuelRod delivery receipt')
            capture.wait(lambda: any(g['item'] == 'FuelRod' and g['delivered'] >= g['required']
                         for g in capture.obs()['scenario_item_progress']), 'observed FuelRod goal')
            expected = [f"Receipt t{receipt['tick']}: {names[selected]} delivered {receipt['quantity']} fuel rod",
                        f"{receipt['buffer_before']:.1f} to {receipt['buffer_after']:.1f} of {receipt['buffer_max']:.1f}"]
            inspect_evidence(expected, 'delivery-evidence-iso.png', page=True)
            checks.append('observed FuelRod delivery and buffer facts rendered; drawer keys and clicks submit zero world commands')
            view(False, timeout=45)
        elif args.mission == 'research_fieldwork':
            sites = {z['name']: z['zone_id'] for z in capture.latest('hello')['episode']['zones']}
            entry, crystal, habitat = [sites[name] for name in ('Gate camp', 'Crystal crossing', 'Living basin')]
            view(True)
            move(entry)
            control = next(c for c in capture.obs()['available_actions']['can_interact'] if c['interaction_id'] == 41)
            if control['available']:
                raise RuntimeError('Research control became available before funding')
            offset = len(capture.refresh())
            driver.press(driver.button('Actions'))
            time.sleep(.5)
            try:
                driver.choose('Release the field crossing')
            except RuntimeError as error:
                if 'disabled' not in str(error):
                    raise
            else:
                raise RuntimeError('Research-locked control appeared enabled')
            driver.screenshot(out / 'research-locked.png')
            driver.key('Escape')
            if any(r['type'] == 'result' for r in capture.refresh()[offset:]):
                raise RuntimeError('Inspecting a locked control submitted a game command')
            checks.append('first-person field control explains its research lock')
            gather('GeothermalOre')
            view(False)
            move(home)
            process('Heat cell')
            pick('Actions', ('deposit', 'Heat cell'), 'deposit')
            idle()
            capture.wait(lambda: 'thermal_focus' in capture.obs().get('research_unlocked', []), 'funded thermal research')
            driver.displayed(capture.obs()['tick'], home)
            driver.screenshot(out / 'research-funded.png')
            checks.append('heat delivery commits research through isometric play')
            reconnect()
            view(True)
            move(entry)
            pick('Actions', 'Release the field crossing', 'interact')
            move(crystal)
            capture.wait(lambda: zone(crystal)['thaw_level'] >= .5, 'control thawing the crystal crossing')
            driver.checked_screenshot(out / 'crossing-open.png', field=True)
            gather('CryoCrystal')
            move(habitat)
            capture.wait(lambda: zone(habitat)['thaw_level'] >= .5, 'control thawing the living habitat')
            driver.checked_screenshot(out / 'living-basin.png', field=True)
            gather('XenofloraSample')
            checks.append('field control opens travel and thaws both observed resource sites')
            view(False)
            move(home)
            process('Fuel rod')
            process('Filter compound')
            pick('Actions', ('deposit', 'Fuel rod'), 'deposit')
            idle()
            pick('Actions', ('deposit', 'Filter compound'), 'deposit')
            idle()
            capture.wait(lambda: all(g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']), 'research expedition supplies')
            driver.screenshot(out / 'delivered-iso.png')
            checks.append('newly accessible supplies processed and delivered through displayed choices')
        elif args.mission == 'living_colony':
            sites = {z['name']: z['zone_id'] for z in capture.latest('hello')['episode']['zones']}
            grove, ore = sites['Trellis grove'], sites['Mineral ledge']
            # Feeding continues while first-person geometry loads. Gather by
            # the actual single-offer UI shortcut before waiting for that view.
            harvest_colony_grove(capture, grove, move, command, idle, view)
            driver.checked_screenshot(out / 'grove-ego.png', field=True)
            if isinstance(driver, Browser):
                driver.check_helmet_look(capture, out)
                checks.append('middle mouse helmet look and Home reset without a world command')
            species = {f['fauna_type'] for f in capture.obs()['visible_fauna']}
            if species != {'trellis_grazer', 'ore_mite'}:
                raise RuntimeError(f'Authored colony species not observed: {species}')
            view(False)
            driver.displayed(capture.obs()['tick'], grove)
            if isinstance(driver, Browser):
                driver.check_play_sound()
            driver.checked_screenshot(out / 'grove-iso.png', field=True)
            checks.append('finite grove harvest and first-person inspection beside observed species')
            move(ore)
            gather('GeothermalOre')
            move(home)
            finish_colony_supplies(capture, home, move, gather, process, pick, idle)
            capture.wait(lambda: all(g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']), 'colony supplies')
            driver.displayed(capture.obs()['tick'], home)
            driver.checked_screenshot(out / 'delivered-iso.png')
            checks.append('shared ore and flora processed and delivered through visible choices')
        elif args.mission == 'reconnect_expedition':
            gather('obsidian')
            process('ceramic')
            gather('silica')
            process('glass')
            checks.append('creator materials gathered and processed through displayed choices')
            target = capture.obs()['scenario_structure_progress'][0]['zone_id']
            view(True)
            move(target)
            pick('Actions', 'build comm relay', 'build')
            capture.wait(lambda: capture.obs()['scenario_structure_progress'][0]['built'], 'constructed relay')
            idle()
            driver.displayed(capture.obs()['tick'])
            driver.checked_screenshot(out / 'constructed.png')
            checks.append('first-person travel and relay construction')
            def repair_relay(reconnect_display=None):
                capture.wait(lambda: capture.obs().get('available_actions', {}).get('can_repair'), 'quake damage offering repair', timeout=1200 / args.pace + 10)
                if reconnect_display is not None:
                    reconnect_display.check(driver, capture)
                driver.displayed(capture.obs()['tick'])
                driver.checked_screenshot(out / 'damaged.png')
                if reconnect_display is not None:
                    reconnect_display.check(driver, capture)
                view(False)
                pick('Actions', 'repair comm relay', 'repair', reconnect_display=reconnect_display)
            if isinstance(driver, Browser):
                reconnect(before_inspection=repair_relay)
            else:
                reconnect()
                repair_relay()
            idle()
            capture.wait(lambda: capture.obs()['scenario_structure_health_progress'][0]['health_fraction'] >= capture.obs()['scenario_structure_health_progress'][0]['required_fraction'], 'restored relay health')
            checks.append('quake damage and repair using creator material')
        elif args.mission == 'changing_habitat':
            target = capture.obs()['scenario_pollution_progress'][0]['zone_id']
            before = zone(target)['thaw_level']
            view(True)
            move(target)
            capture.wait(lambda: zone(target)['thaw_level'] > before + .5, 'arrival-triggered habitat thaw')
            driver.screenshot(out / 'thawed.png')
            gather('GeothermalOre')
            capture.wait(lambda: zone(target)['extraction_pollution'] > .1, 'extraction pollution')
            driver.screenshot(out / 'polluted.png')
            gather('CryoCrystal')
            checks.append('arrival thaw unlocks gathering and extraction pollutes the habitat')
            view(False)
            move(home)
            process('Heat cell')
            def deliver():
                capture.wait(lambda: cargo('FuelRod'), 'processed power supply')
                idle()
                pick('Actions', ('deposit', 'Heat cell'), 'deposit')
                idle()
                pick('Actions', ('deposit', 'Fuel rod'), 'deposit')
                idle()
            # Reload while queued work proceeds, then observe the affected site.
            process_habitat_power(driver, process, reconnect, deliver, move, target)
            capture.wait(lambda: zone(target)['extraction_pollution'] <= .1, 'weather cleaning extracted habitat', timeout=1000 / args.pace + 10)
            driver.screenshot(out / 'cleaned.png')
            checks.append('power delivery and observed weather cleanup')
        else:
            # First-person destination input, then isometric destination input.
            view(True)
            ore = next(z['zone_id'] for z in capture.obs()['world'] if any(r['type'] == 'GeothermalOre' for r in z['resources']))
            move(ore)
            driver.screenshot(out / 'arrived-ego.png')
            if getattr(args, 'test_interruption', False):
                interruption = interrupt_supply_gather(capture, command, arrive, home)
                (out / 'interruption.json').write_text(json.dumps(interruption, indent=2) + '\n')
                checks.append('observed gather interrupted by movement without awarding cargo')
                move(ore)
            command(['g'], 'gather')
            capture.wait(lambda: cargo('GeothermalOre'), 'gathered cargo')
            idle()
            checks.append('first-person travel and gathering change the observation')
            view(False)
            home = next(z['zone_id'] for z in capture.latest('hello')['episode']['zones'] if z['name'].startswith('Station'))
            move(home)
            command(['p'], 'process')
            capture.wait(lambda: cargo('HeatCell'), 'processed heat cell', timeout=max(15, 90 / args.pace + 10))
            idle()
            command(['d'], 'deposit')
            capture.wait(lambda: any(g['item'] == 'HeatCell' and g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']), 'delivered heat goal')
            idle()
            checks.append('isometric return, process and delivery change mission progress')
            print(f'{args.renderer}: manual travel, gather, process and deposit passed', flush=True)
            driver.screenshot(out / 'delivered-iso.png')
            if args.mission == 'first_supply':
                if args.scripted_crew:
                    hello = capture.latest('hello')
                    assert hello['controller']['scientists'] == [0]
                    assert all(t['kind'] == 'scripted' for t in hello['teammates'][1:])
                    capture.wait(lambda: any(r['sender'] == 2 and r['payload'] == {'Note': {'text': 'Check the station receipts.'}}
                                             for r in capture.obs().get('radio', [])),
                                 'companion delivery and radio', timeout=900 / args.pace + 10)
                    assert {s['scientist'] for s in capture.obs()['controlled_scientists']} == {0}
                    driver.screenshot(out / 'companion-radio.png')
                    checks.append('scripted companions deliver supplies and radio without extra player grants')
                    reconnect()
                    assert capture.latest('hello')['controller']['scientists'] == [0]
                    checks.append('single-seat reconnect preserves companions')
                    if getattr(args, 'test_interruption', False):
                        before = sum(slot['quantity'] for slot in capture.obs()['agent']['inventory']
                                     if (slot.get('item') or '').casefold() == 'geothermalore')
                        view(True)
                        move(ore)
                        command(['g'], 'gather')
                        capture.wait(lambda: sum(slot['quantity'] for slot in capture.obs()['agent']['inventory']
                                     if (slot.get('item') or '').casefold() == 'geothermalore') > before,
                                     'fresh cargo through resumed controls')
                        idle()
                        view(False)
                        move(home)
                        driver.screenshot(out / 'resumed-control.png')
                        checks.append('reconnected scientist travels, gathers fresh cargo and returns through actual input')
                else:
                    order_supply_crew(select, pick, reconnect, capture, checks)
                    driver.screenshot(out / 'ordered.png')
            else:
                view(True)
                capture.wait(lambda: (capture.obs().get('available_actions', {}).get('can_repel') or {}).get('in_leviathan_zone'), 'arriving leviathan', timeout=30)
                command(['r'], 'repel')
                driver.screenshot(out / 'repelling-ego.png')
                idle()
                capture.wait(lambda: not (capture.obs().get('available_actions', {}).get('can_repel') or {}).get('in_leviathan_zone'), 'leviathan repelled')
                checks.append('first-person emergency repel through actual keyboard')
            remaining_ticks = max(0, (capture.latest('hello')['episode'].get('max_ticks') or 2400)
                                  - capture.obs()['tick'])
            capture.wait(lambda: all(g['delivered'] >= g['required'] for g in capture.obs()['scenario_item_progress']),
                         'all delivery goals', timeout=max(45, remaining_ticks / args.pace + 10))
        mission_ticks = capture.latest('hello')['episode'].get('max_ticks') or 2400
        end = capture.wait(lambda: capture.latest('end'), 'mission debrief', timeout=mission_ticks / args.pace + 10)
        if end['outcome'] != 'win':
            raise RuntimeError(f'Mission ended with {end["outcome"]}')
        capture.wait(lambda: driver.ui().get('debrief_settled'), 'displayed mission debrief with settled counters')
        time.sleep(.2)
        if isinstance(driver, Browser):
            if args.enable_sound:
                driver.check_audio_output(out)
                checks.append('browser audio produces finite nonzero output samples')
            driver.check_debrief_sound(out)
            checks.append('collapsed and expanded sound controls clear the debrief')
        driver.screenshot(out / 'debrief.png')
        if getattr(driver, 'video', None):
            driver.video.witness(out / 'debrief.png')
        # Drain browser console events and the native log after the final
        # displayed frame as well as during the preceding input checks.
        driver.ui()
        if getattr(driver, 'video', None):
            driver.video.finish()
        if producer is not None:
            capture_producer.validate(ROOT, producer, driver.video, driver=driver)
        checks.append('mission win and debrief')
        result = {'renderer': args.renderer, 'mission': args.mission, 'checks': checks,
                  'outcome': end['outcome'], 'input':
                  ('X11 window keys and private compositor pointer' if args.start_click or getattr(args, 'crew_demo', False) or args.mission in ('conflicting_reports', 'conflicting_reports_null')
                   else 'X11 window keyboard events') if args.renderer == 'native' else 'Chrome CDP'}
        if args.input_config is not None:
            result['creator_config'] = str(args.input_config)
            result['mission_label_is_input_schedule'] = True
        if getattr(args, 'crew_demo', False):
            result['optional_crew_schedule'] = 'early supply and observed fourth-scientist field work'
    except Exception:
        if driver:
            try:
                driver.screenshot(out / 'failure.png')
            except Exception:
                pass
        print(f'Selfplay failed; inspect {out}', file=sys.stderr)
        raise
    finally:
        active_error = sys.exception()
        teardown = Teardown(first=active_error)
        if driver:
            teardown.attempt('Close player driver', driver.close)
        teardown.attempt('Stop mission host', lambda: stop(host))
        if stream is not None:
            teardown.attempt('Close private host stream', stream.close, timeout=2)
        # Contains a private bearer route. Its removal cannot depend on any
        # driver/process/stream operation succeeding.
        teardown.attempt('Remove private host log', lambda: host_log.unlink(missing_ok=True))
        if teardown.errors:
            teardown.attempt('Record launcher cleanup errors', lambda: (out / 'cleanup-error.log').write_text(
                '\n'.join(teardown.errors) + '\n'))
        if producer is not None:
            teardown.attempt('Finalize capture producer record', lambda: capture_producer.finish(
                ROOT, out, producer, active_error is not None or bool(teardown.errors),
                getattr(driver, 'video', None)))
        teardown.raise_first()
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f'{args.renderer}: {args.mission}: {len(checks)} UI checks passed, mission won. {out}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--renderer', choices=('native', 'webgpu', 'webgl2'), default='native')
    parser.add_argument('--mission', choices=('first_supply', 'field_emergency', 'changing_habitat', 'reconnect_expedition', 'research_fieldwork', 'living_colony', 'conflicting_reports', 'conflicting_reports_null'), default='first_supply')
    parser.add_argument('--config', type=Path, help='Explicit creator world; --mission selects its input schedule, without curated admission')
    parser.add_argument('--viewer-binary', type=Path, default=ROOT / 'thaw-viewer/target/release/thaw-viewer')
    parser.add_argument('--bridge-binary', type=Path, default=ROOT / 'target/debug/thaw-bridge')
    parser.add_argument('--web-dist', type=Path, default=ROOT / 'thaw-viewer/dist')
    parser.add_argument('--presentation-pack', type=Path, help='Stage a candidate pack and its consumed assets without altering the viewer bundle')
    parser.add_argument('--chromium', default=shutil.which('chromium-browser') or shutil.which('chromium') or 'chromium-browser')
    parser.add_argument('--out', type=Path, default=ROOT / 'target/ui-selfplay')
    parser.add_argument('--verification', type=Path, default=ROOT / 'target/play-missions')
    parser.add_argument('--seat', type=int, help='Grant one scientist rather than the whole crew')
    parser.add_argument('--scripted-crew', action='store_true', help='Test first supply with Fourier and scripted companions')
    parser.add_argument('--crew-demo', action='store_true', help='Optional creator supply world: order teammates early and give Wegener field work')
    parser.add_argument('--pace', type=float, default=30)
    parser.add_argument('--start-click', action='store_true', help='Test the visible start button instead of Enter')
    parser.add_argument('--test-pings', action='store_true', help='Exercise six real-input ping drafts before the supply mission')
    parser.add_argument('--test-interruption', action='store_true', help='Replace an observed First supply gather with movement, then resume')
    parser.add_argument('--enable-sound', action='store_true', help='Browser: click sound and require a running audio context')
    parser.add_argument('--browser-size', default='1280x720', help='Actual browser page viewport as WIDTHxHEIGHT')
    parser.add_argument('--record-video', action='store_true', help='Stream the full loading and mission chronology to video')
    parser.add_argument('--video-fps', type=int, default=12)
    parser.add_argument('--video-seconds', type=int, default=600, help='Recording duration bound; exceeding it fails acceptance')
    args = parser.parse_args()
    if args.crew_demo:
        from tools.viewer.crew_demo import validate_options
        try:
            validate_options(args)
        except ValueError as error:
            parser.error(str(error))
    if args.scripted_crew and (args.mission != 'first_supply' or args.seat != 0):
        parser.error('--scripted-crew selfplay requires --mission first_supply --seat 0')
    if args.test_pings and (args.mission != 'first_supply' or args.seat is not None or args.scripted_crew):
        parser.error('--test-pings requires first_supply with the default commander grant')
    if args.test_interruption and (args.mission != 'first_supply' or args.config is not None):
        parser.error('--test-interruption requires canonical first_supply')
    if args.pace <= 0:
        parser.error('--pace must be positive')
    if args.video_fps <= 0 or args.video_seconds <= 0:
        parser.error('Video rate and duration must be positive')
    if args.enable_sound and args.renderer == 'native' and not args.record_video:
        parser.error('Native sound checks require --record-video')
    if not re.fullmatch(r'[1-9][0-9]*x[1-9][0-9]*', args.browser_size):
        parser.error('--browser-size must be positive WIDTHxHEIGHT')
    os.chdir(ROOT)
    run(args)


if __name__ == '__main__':
    main()

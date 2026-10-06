"""The UI runner must not pass on missing, partial, or rejected receipts."""
import json

import pytest

from tools.viewer.selfplay import Browser, Capture, UIInput, audible_output, check_image, parse_ui_line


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

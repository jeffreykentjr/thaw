"""The UI runner must not pass on missing, partial, or rejected receipts."""
import json

import pytest

from tools.viewer.selfplay import Capture, UIInput, parse_ui_line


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

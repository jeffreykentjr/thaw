"""The UI runner must not pass on missing, partial, or rejected receipts."""
import json

import pytest

from tools.viewer.selfplay import Capture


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

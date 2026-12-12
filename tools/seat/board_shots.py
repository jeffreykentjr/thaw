#!/usr/bin/env python3
"""Screenshots of the seat's storage, handoff and team board keys.

    tools/seat/board_shots.py BIN CAPTURE OUTDIR

CAPTURE is a seat capture from tools/seat/board_actions.py (seat_capture.jsonl
in its session directory), held at an open turn with the controls on
(--seat-play; a capture sends nothing) and scripted steps putting them in a
state, as tools/viewer/seat_input_shots.py does for the standing commands. BIN
is a thaw-viewer binary. The cuts are the scripted session's turns
(board_actions.BoardBrain): the note unclaimed at tick 3, claimed at tick 5,
cargo and a teammate in reach at tick 11, at the station with cargo at tick
285 and with the cache full at tick 287. Each cut is the message that opens the
turn at that tick, looked up in the capture, since the sequence numbers shift
with the session's pings. Exits 1 when a tick has no opening turn.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'viewer'))
from shot_list import capture, list_dir  # noqa: E402

# name, tick, steps
SHOTS = [
    ('board_keys_note_claim_share_t3', 3, ''),
    ('board_key_hover_share_t3', 3, 'hoverkey=share'),
    ('board_claim_picker_t3', 3, '/'),
    ('board_share_picker_t3', 3, ';'),
    ('board_note_card_t3', 3, 'n text=ore_at_the_ridge,_two_loads'),
    ('board_note_sent_t3', 3, 'n text=ore_at_the_ridge enter'),
    ('board_release_picker_t5', 5, '\\'),
    ('board_give_picker_t11', 11, 'u'),
    ('board_give_sent_t11', 11, 'u 1'),
    ('board_keys_store_t285', 285, ''),
    ('board_store_sent_t285', 285, 's'),
    ('board_keys_take_t287', 287, ''),
    ('board_actions_here_t287', 287, 'here'),
]


def turn_seq(session: Path, tick: int) -> int:
    """The sequence number of the message that opens the turn at a tick."""
    with open(session) as stream:
        for line in stream:
            message = json.loads(line)
            if message.get('type') == 'turn' and message.get('tick') == tick:
                return message['seq']
    raise SystemExit(f'no turn opens at tick {tick}')


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', metavar='BIN')
    parser.add_argument('capture', type=Path, metavar='CAPTURE')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    args = parser.parse_args(argv)
    session = args.capture.resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, tick, steps in SHOTS:
        seq = turn_seq(session, tick)
        if capture(args.binary, ['--seat-capture', str(session), '--at-seq', str(seq), '--seat-play',
                                 '--seat-keys', steps, '--screenshot',
                                 str(args.out / f'{name}.png')]) != 0:
            print(f'FAILED: {name}', flush=True)
    list_dir(args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())

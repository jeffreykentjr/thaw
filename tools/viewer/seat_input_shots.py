#!/usr/bin/env python3
"""The seat input screenshots (docs/reboot/human_seat_design.md section 20).

    tools/viewer/seat_input_shots.py BIN OUTDIR

The committed seat session fixture held at an open turn (the seat's turn 135
at tick 3273: at Zone 1 with three xenoflora slots), with the controls on
(--seat-play; a capture sends nothing) and scripted steps (--seat-keys, one a
frame) putting the controls in a state. Every gesture sends at once, so the
shots show what a click would send, what was just sent, the queue and the call
log. BIN is a thaw-viewer binary. The steps are the keys and clicks a person
would use, so two runs of one build give identical files. Prints FAILED: NAME
for a failed shot, then the files in OUTDIR.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import SESSION, shoot_all  # noqa: E402

AT = ['--at-seq', '3244']
FULL = ['--camera', 'full']
# name, extra viewer args, steps
SHOTS = [
    ('seat_input_action_bar_3273', [], ''),
    ('seat_input_move_target_3273', FULL, 'm 3'),
    ('seat_input_hover_move_3273', [], 'hover=4'),
    ('seat_input_sent_3273', [], 'zone=4'),
    ('seat_input_context_3273', [], 'here'),
    ('seat_input_composer_3273', [], 'c tab tab tab tab text=vent_at_zone_3,_heavy'),
    ('seat_input_claim_3273', [], 'c right'),
    ('seat_input_queue_3273', FULL, 'zone=4 shift+zone=0'),
    ('seat_input_log_3273', [], 'zone=4 shift+zone=0 h'),
    ('seat_input_wait_ticks_3273', [], 't bksp bksp bksp 4 0'),
]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    shoot_all(args.binary, [
        (name, ['--seat-capture', str(SESSION), *AT, *extra, '--seat-play', '--seat-keys', steps])
        for name, extra, steps in SHOTS], args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())

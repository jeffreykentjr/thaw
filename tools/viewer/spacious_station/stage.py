#!/usr/bin/env python3
"""Compose the optional station with retained physical sound; no paid calls."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.viewer import presentation_input  # noqa: E402


def stage(out: Path, *, rear_service_pads: bool = False, stable_aprons: bool = False,
          raised_consoles: bool = False) -> Path:
    if sum((rear_service_pads, stable_aprons, raised_consoles)) > 1:
        raise ValueError('Select one station candidate')
    out.mkdir(parents=True, exist_ok=False)
    candidate = Path(__file__).parent / 'candidate'
    audio = ROOT / 'tools/viewer/physical_audio/candidate'
    name = ('raised-console-pack.json' if raised_consoles else
            'stable-apron-pack.json' if stable_aprons else
            'rear-pad-pack.json' if rear_service_pads else 'pack.json')
    pack = presentation_input.document((candidate / name).read_text())
    sounds = presentation_input.document((audio / 'physical-pack.json').read_text())
    (out / 'assets/mesh').mkdir(parents=True)
    (out / 'assets/audio').mkdir()
    scene = pack['station_layout']['scene'].removesuffix('#Scene0')
    shutil.copyfile(candidate / 'assets' / scene, out / 'assets' / scene)
    pack['action_sounds'] = {}
    for phase, name in sounds['action_sounds'].items():
        shutil.copyfile(audio / name, out / 'assets/audio' / name)
        pack['action_sounds'][phase] = 'audio/' + name
    presentation_input.document(json.dumps(pack))
    path = out / 'pack.json'
    path.write_text(json.dumps(pack, indent=2) + '\n')
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir', type=Path, required=True)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--rear-service-pads', action='store_true',
                        help='Use the separately authored exterior work-stance candidate')
    options.add_argument('--stable-aprons', action='store_true',
                         help='Use the separate rich station with datum-level apron floors')
    options.add_argument('--raised-consoles', action='store_true',
                         help='Use apron floors and separately supported higher consoles')
    args = parser.parse_args()
    print(stage(args.out_dir, rear_service_pads=args.rear_service_pads,
                stable_aprons=args.stable_aprons, raised_consoles=args.raised_consoles))


if __name__ == '__main__':
    main()

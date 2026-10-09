#!/usr/bin/env python3
"""Bind completed build logs and actual inputs for the pacing consumer.

This records the operator's source declaration. It does not infer a new build
from old artifacts. Retain the actual build command and log on the pinned source.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.viewer import producer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', required=True)
    parser.add_argument('--fixture', type=Path, required=True)
    parser.add_argument('--build-log', type=Path, required=True)
    parser.add_argument('--viewer', type=Path)
    parser.add_argument('--dist', type=Path)
    args = parser.parse_args()
    if args.source != producer.source_revision(ROOT):
        parser.error('Source declaration differs from frozen checkout')
    if bool(args.viewer) == bool(args.dist) or not args.build_log.read_bytes():
        parser.error('Supply one actual viewer or bundle and a nonempty build log')
    artifacts = {'fixture': args.fixture.resolve()}
    if args.viewer:
        artifacts['binary/viewer'] = args.viewer.resolve()
    else:
        artifacts.update(producer.bundle_paths(args.dist.resolve()))
    record = {'source_commit': args.source, 'build_log': str(args.build_log.resolve()),
              'build_log_sha256': producer.digest(args.build_log),
              'artifacts': {name: producer.digest(path) for name, path in artifacts.items()},
              'limit': 'Operator source declaration with actual build log and bytes; no inherited performance claim.'}
    with args.output.open('x') as output:
        json.dump(record, output, indent=2)
        output.write('\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

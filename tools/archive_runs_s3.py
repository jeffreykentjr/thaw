#!/usr/bin/env python3
"""Archive the run files git does not hold to the project's S3 bucket.

    tools/archive_runs_s3.py CHECKOUT_DIR LABEL [--dry-run]

Copies model traces, logs and metrics from a checkout's rebuttal/runs and
prints what landed. Objects go to
s3://$THAW_RUNS_BUCKET/<LABEL>/rebuttal/runs/<batch>/... LABEL names the
machine and checkout, e.g. mac1-thaw-alt. Files git tracks are skipped (they
are already in the repository). Metrics logs of scripted cells (condition
directories starting with heuristic or dp_) are skipped: they are about 3 MB
each and regenerate exactly from the committed code.
docs/reboot/run_archive.md records what is where; update it after a run.

Needs AWS credentials that can write the bucket (the admin SSO profile:
AWS_PROFILE=AdminAccess-ACCOUNT_ID) and the aws CLI.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Sequence

DEFAULT_BUCKET = 'thaw-reboot-runs-ACCOUNT_ID'
SCRIPTED_METRICS = re.compile(r'/(heuristic|dp_)[^/]*/metrics/[^/]*\.bin$')


def untracked_run_files(checkout: Path) -> list[str]:
    """Untracked and ignored files under rebuttal/runs, minus scripted metrics."""
    found: set[str] = set()
    for extra in ([], ['-i']):
        proc = subprocess.run(['git', 'ls-files', '-o', *extra, '--exclude-standard', '-z',
                               'rebuttal/runs'], cwd=checkout, capture_output=True)
        found.update(name for name in proc.stdout.decode().split('\0') if name)
    return sorted(name for name in found if not SCRIPTED_METRICS.search(name))


def stage(checkout: Path, files: Sequence[str], into: Path) -> None:
    """Hard-link the files into a stage (copy across file systems)."""
    for relative in files:
        target = into / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(checkout / relative, target)
        except OSError:
            shutil.copy2(checkout / relative, target)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('checkout', type=Path, help='checkout whose rebuttal/runs to archive')
    parser.add_argument('label', help='machine and checkout label, e.g. mac1-thaw-alt')
    parser.add_argument('--dry-run', action='store_true',
                        help='print the count and the first 20 files; send nothing')
    args = parser.parse_args(argv)
    bucket = os.environ.get('THAW_RUNS_BUCKET') or DEFAULT_BUCKET
    checkout = args.checkout.resolve()
    files = untracked_run_files(checkout)
    print(f'files to archive from {checkout}: {len(files)}', flush=True)
    if not files:
        return 0
    if args.dry_run:
        print('\n'.join(files[:20]))
        return 0
    destination = f's3://{bucket}/{args.label}'
    with tempfile.TemporaryDirectory() as tmp:
        stage(checkout, files, Path(tmp))
        subprocess.run(['aws', 's3', 'sync', f'{tmp}/rebuttal/runs',
                        f'{destination}/rebuttal/runs', '--only-show-errors'], check=True)
    listing = subprocess.run(['aws', 's3', 'ls', f'{destination}/', '--recursive', '--summarize'],
                             check=True, capture_output=True, text=True).stdout
    print('\n'.join(listing.splitlines()[-2:]))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)

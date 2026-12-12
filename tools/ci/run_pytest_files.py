#!/usr/bin/env python3
"""Run each test file in its own pytest process, several at a time.

    python3 tools/ci/run_pytest_files.py FILE...

PYTEST_JOBS sets how many files run at once (default: the core count, two on
this private repository's GitHub-hosted runners) and PYTHON the interpreter
(default python). More files than cores starves the sims.

One process per file keeps the isolation the suites need (several mutate
sys.path or reuse top-level module names). Each file's output is captured and
printed as one group after all files finish, so concurrent output never
interleaves; a one-line result per file is printed as it completes. List the
slowest files first so they start first. Exits 1 when any file exits nonzero,
including pytest's 5 for a file that collected no tests.

Full-horizon playthroughs and research proofs carry local_validation. They
cannot execute here, even if a local-only file is accidentally listed; a file
with no remaining tests fails rather than silently satisfying the CI job.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import os
import subprocess
import sys
import tempfile
import threading
import time
from typing import Sequence


@dataclass
class Result:
    path: str
    returncode: int
    seconds: int | str
    output: str


_print_lock = threading.Lock()


def run_one(python: str, path: str) -> Result:
    start = time.monotonic()
    # As under the shell runner: no stdin, and output to a file rather than a
    # pipe, so a child that keeps a descriptor open cannot stall the file.
    with tempfile.TemporaryFile() as log:
        try:
            returncode = subprocess.run([python, '-m', 'pytest', path, '-q', '-m', 'not local_validation'],
                                        stdin=subprocess.DEVNULL, stdout=log,
                                        stderr=subprocess.STDOUT).returncode
        except OSError as error:
            returncode = 127
            log.write(f'{error}\n'.encode())
        log.seek(0)
        output = log.read().decode(errors='replace')
    seconds = int(time.monotonic() - start)
    with _print_lock:
        print(f'done {seconds:4d}s exit {returncode}  {path}', flush=True)
    return Result(path, returncode, seconds, output)


def default_jobs() -> int:
    """PYTEST_JOBS, else the usable cores as nproc counts them."""
    value = os.environ.get('PYTEST_JOBS')
    if value:
        return int(value)
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:  # macOS
        return os.cpu_count() or 2


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description='Run each pytest file in its own process, PYTEST_JOBS at a time.')
    parser.add_argument('files', nargs='*', metavar='FILE')
    args = parser.parse_args(argv)
    if not args.files:
        print(f'usage: {parser.prog} FILE...', file=sys.stderr)
        return 2
    python = os.environ.get('PYTHON', 'python')
    with ThreadPoolExecutor(max_workers=max(1, default_jobs())) as pool:
        results = list(pool.map(lambda path: run_one(python, path), args.files))
    failed = []
    for result in results:
        print(f'::group::pytest {result.path} ({result.seconds}s, exit {result.returncode})')
        print(result.output or '(no output)', end='' if result.output.endswith('\n') else '\n')
        print('::endgroup::')
        if result.returncode != 0:
            failed.append(result.path)
    for path in failed:
        print(f'::error::pytest failed: {path}')
    if failed:
        return 1
    print(f'All {len(args.files)} files passed.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

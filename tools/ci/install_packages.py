#!/usr/bin/env python3
"""Install Debian packages for CI, bounding stalled mirrors.

    python3 tools/ci/install_packages.py PACKAGE...

Packages dpkg already reports as installed are skipped; when all are, no
network call is made. Otherwise apt-get refreshes the indexes (failing on any
incomplete index, five-minute limit) and installs the missing packages without
recommends (fifteen-minute limit). Each apt-get runs under `timeout`, which
kills a stalled process and its children. The exit status is apt-get's, or
timeout's 124 or 137.

On GitHub Actions a hosted mirror can serve indexes but stall on every package
download, so the Azure and EC2 Ubuntu mirrors listed in /etc/apt/apt-mirrors*.txt
are replaced with Ubuntu's official HTTPS archive first. The signed-index
requirements stay the same and other sources are left alone.

Uses only the system Python, since it runs before any Python setup step.
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
from typing import Sequence

# A new machine may be installing its own updates; wait for it to finish.
APT_OPTIONS = ['-o', 'DPkg::Lock::Timeout=300',
               '-o', 'Acquire::Retries=2',
               '-o', 'Acquire::http::Timeout=30',
               '-o', 'Acquire::https::Timeout=30']
HOSTED = r'(azure\.archive\.ubuntu\.com|([a-z0-9-]+\.)?ec2\.archive\.ubuntu\.com)'
MIRROR_FILES = ('/etc/apt/apt-mirrors.txt', '/etc/apt/apt-mirrors-security.txt')


def status(returncode: int) -> int:
    """Map a signal death to the shell's 128+N convention."""
    return 128 - returncode if returncode < 0 else returncode


def is_installed(package: str) -> bool:
    proc = subprocess.run(['dpkg-query', '-W', '-f=${Status}', '--', package],
                          capture_output=True, text=True)
    return proc.returncode == 0 and proc.stdout == 'install ok installed'


def use_official_archive() -> None:
    for mirror in MIRROR_FILES:
        found = subprocess.run(['sudo', 'grep', '-Eq', HOSTED, mirror],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if found.returncode == 0:
            host = 'security.ubuntu.com' if mirror.endswith('-security.txt') else 'archive.ubuntu.com'
            subprocess.run(['sudo', 'sed', '-i', '-E',
                            f's#https?://{HOSTED}/ubuntu#https://{host}/ubuntu#g', mirror],
                           check=True)


def apt(limit: str, *args: str) -> int:
    return status(subprocess.run(['sudo', 'timeout', '--kill-after=15s', limit, 'apt-get',
                                  *APT_OPTIONS, *args]).returncode)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('packages', nargs='*', metavar='PACKAGE')
    args = parser.parse_args(argv)
    if not args.packages:
        print(f'usage: {parser.prog} PACKAGE...', file=sys.stderr)
        return 2
    missing = [package for package in args.packages if not is_installed(package)]
    if not missing:
        print(f"Required packages are already installed: {' '.join(args.packages)}", flush=True)
        return 0
    if os.environ.get('GITHUB_ACTIONS') == 'true':
        use_official_archive()
    rc = apt('5m', '-o', 'APT::Update::Error-Mode=any', 'update')
    if rc != 0:
        return rc
    return apt('15m', 'install', '-y', '--no-install-recommends', *missing)


if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    sys.exit(main())

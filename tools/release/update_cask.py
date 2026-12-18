"""Write the Homebrew cask for a desktop release and push it to the tap.

The tap is https://github.com/jeffreykentjr/homebrew-thaw, and players install
with `brew install --cask jeffreykentjr/thaw/thaw`. The cask points at the two
macOS zips on the GitHub release, one per architecture, and a postflight step
removes the quarantine attribute, because the app is ad hoc signed and not
notarized.

Subcommands:

    render  print the cask for a version, with hashes from SHA256SUMS
    push    clone the tap, write Casks/thaw.rb, commit and push when it changed
    check   confirm SHA256SUMS has both Mac zips and the tap is reachable
    install-check  on a Mac, install a built zip through the cask from a local
                   tap and check the quarantine flag is gone and the game runs

The release job runs `push` after the GitHub release is published. It reads
the tap's write deploy key from the HOMEBREW_TAP_DEPLOY_KEY environment
variable; without it, git uses the caller's own SSH setup. A version with a
suffix (0.2.0-rc.1) is a prerelease and leaves the cask alone. A manual
workflow run calls `check` instead, which tests the same inputs and key
without writing.

    python3 tools/release/update_cask.py render --version 0.1.0 --sums dist/SHA256SUMS
    python3 tools/release/update_cask.py push --version viewer-0.1.0 --sums dist/SHA256SUMS
"""
from __future__ import annotations

import argparse
import hashlib
import os
import platform
import shutil
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

TAP_URL = "git@github.com:jeffreykentjr/homebrew-thaw.git"
CASK_PATH = Path("Casks") / "thaw.rb"
REPO = "jeffreykentjr/thaw"
TAG_PREFIX = "viewer-"
RELEASE_RE = re.compile(r"^\d+\.\d+\.\d+$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
# GitHub's published SSH host key, so the push never trusts a key on first use.
GITHUB_HOST_KEY = ("github.com ssh-ed25519 "
                   "AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl")
COMMITTER = {"GIT_AUTHOR_NAME": "github-actions[bot]",
             "GIT_AUTHOR_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
             "GIT_COMMITTER_NAME": "github-actions[bot]",
             "GIT_COMMITTER_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com"}

CASK = """\
cask "thaw" do
  arch arm: "arm64", intel: "x86_64"

  version "{version}"
  sha256 arm:   "{arm}",
         intel: "{intel}"

  url "{url}"
  name "Thaw"
  desc "Cooperative expedition game on a thawing world"
  homepage "https://github.com/{repo}"

  livecheck do
    url :url
    regex(/^{prefix}v?(\\d+(?:\\.\\d+)+)$/i)
    strategy :github_latest
  end

  depends_on macos: :big_sur

  app "Thaw.app"

  # The app is ad hoc signed, not notarized, so Gatekeeper would block the
  # first launch of a quarantined copy.
  postflight_steps do
    run "/usr/bin/xattr",
        args: ["-dr", "com.apple.quarantine", "{{{{appdir}}}}/Thaw.app"]
  end

  zap trash: "~/Library/Application Support/thaw"
end
"""


def version_from(tag_or_version: str) -> str:
    """Accept `viewer-1.2.3`, `refs/tags/viewer-1.2.3` or `1.2.3`."""
    value = tag_or_version.removeprefix("refs/tags/").removeprefix(TAG_PREFIX)
    if not VERSION_RE.match(value):
        raise SystemExit(f"Version {tag_or_version!r} is not X.Y.Z or X.Y.Z-suffix")
    return value


def read_sums(text: str) -> dict[str, str]:
    """Parse sha256sum output (`<hash>  <name>`, `*` for binary mode) by name."""
    sums = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        digest, _, name = line.partition(" ")
        sums[name.strip().lstrip("*")] = digest.lower()
    return sums


def mac_hashes(sums: Mapping[str, str], version: str) -> tuple[str, str]:
    """The arm64 and x86_64 zip hashes for a version, or exit naming the gap."""
    found = []
    for arch in ("arm64", "x86_64"):
        name = f"Thaw-{version}-macos-{arch}.zip"
        digest = sums.get(name)
        if digest is None or not SHA_RE.match(digest):
            raise SystemExit(f"SHA256SUMS has no valid hash for {name}")
        found.append(digest)
    return found[0], found[1]


RELEASE_URL = (f"https://github.com/{REPO}/releases/download/{TAG_PREFIX}#{{version}}/"
               "Thaw-#{version}-macos-#{arch}.zip")


def render(version: str, arm: str, intel: str, url: str = RELEASE_URL) -> str:
    if not RELEASE_RE.match(version):
        raise ValueError(f"the cask takes a release version, not {version!r}")
    return CASK.format(version=version, arm=arm, intel=intel, repo=REPO, prefix=TAG_PREFIX,
                       url=url)


def git(*args: str, cwd: Path | None = None, env: Mapping[str, str] | None = None,
        capture: bool = False) -> str:
    print("+ git", " ".join(args), flush=True)
    result = subprocess.run(["git", *args], cwd=cwd, env=env, check=True, text=True,
                            capture_output=capture)
    return result.stdout if capture else ""


def ssh_env(work: Path, environ: Mapping[str, str]) -> dict[str, str]:
    """Git's environment, using the deploy key from the environment when set."""
    env = dict(environ)
    key = environ.get("HOMEBREW_TAP_DEPLOY_KEY")
    if key:
        key_file = work / "deploy_key"
        key_file.write_text(key.strip() + "\n", encoding="utf-8")
        key_file.chmod(0o600)
        hosts = work / "known_hosts"
        hosts.write_text(GITHUB_HOST_KEY + "\n", encoding="utf-8")
        env["GIT_SSH_COMMAND"] = (f"ssh -F /dev/null -i {key_file} -o IdentitiesOnly=yes "
                                  f"-o UserKnownHostsFile={hosts} -o StrictHostKeyChecking=yes")
    return env


def push(version: str, sums: Mapping[str, str], tap_url: str, branch: str = "main",
         environ: Mapping[str, str] = os.environ) -> bool:
    """Commit the cask to the tap. Returns True when a commit was pushed."""
    if not RELEASE_RE.match(version):
        print(f"{version} is a prerelease: the cask stays as it is")
        return False
    cask = render(version, *mac_hashes(sums, version))
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        env = ssh_env(work, environ)
        env.update(COMMITTER)
        checkout = work / "tap"
        git("clone", "--depth", "1", "--branch", branch, tap_url, str(checkout), env=env)
        target = checkout / CASK_PATH
        if target.is_file() and target.read_text(encoding="utf-8") == cask:
            print(f"{CASK_PATH} already describes {version}")
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(cask, encoding="utf-8")
        git("add", str(CASK_PATH), cwd=checkout, env=env)
        git("-c", "commit.gpgsign=false", "commit", "-m", f"thaw {version}", cwd=checkout, env=env)
        git("push", "origin", f"HEAD:{branch}", cwd=checkout, env=env)
    return True


def check(version: str, sums: Mapping[str, str], tap_url: str, branch: str = "main",
          environ: Mapping[str, str] = os.environ) -> str:
    """Validate the release hashes and reach the tap branch; returns its commit."""
    mac_hashes(sums, version)
    with tempfile.TemporaryDirectory() as temp:
        listed = git("ls-remote", "--exit-code", tap_url, f"refs/heads/{branch}",
                     env=ssh_env(Path(temp), environ), capture=True)
    commit = listed.split()[0]
    print(f"{tap_url} {branch} is at {commit}")
    return commit


def has_quarantine(path: Path) -> bool:
    return subprocess.run(["xattr", "-p", "com.apple.quarantine", str(path)],
                          capture_output=True).returncode == 0


def install_check(archive: Path, applications: Path = Path("/Applications")) -> None:
    """Install a built Mac zip through the cask from a throwaway local tap.

    The cask is the release cask with a file:// URL. Passing means Homebrew
    installed Thaw.app, no file in it keeps the quarantine flag and the
    installed game passes --check-expedition.
    """
    if platform.system() != "Darwin":
        raise SystemExit("install-check needs macOS and Homebrew")
    arch = "arm64" if platform.machine() == "arm64" else "x86_64"
    version = "0.0.0"
    tap, cask = "thaw-ci/local", "thaw-ci/local/thaw"
    env = dict(os.environ, HOMEBREW_NO_AUTO_UPDATE="1", HOMEBREW_NO_ANALYTICS="1")

    def brew(*args: str, capture: bool = False) -> str:
        print("+ brew", " ".join(args), flush=True)
        return subprocess.run(["brew", *args], env=env, check=True, text=True,
                              capture_output=capture).stdout

    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        local = work / f"Thaw-{version}-macos-{arch}.zip"
        shutil.copyfile(archive, local)
        digest = hashlib.sha256(local.read_bytes()).hexdigest()
        url = f"file://{work}/Thaw-#{{version}}-macos-#{{arch}}.zip"
        brew("tap-new", "--no-git", tap)
        try:
            tap_dir = Path(brew("--repository", tap, capture=True).strip())
            (tap_dir / "Casks").mkdir(exist_ok=True)
            (tap_dir / CASK_PATH).write_text(render(version, digest, digest, url=url))
            brew("install", "--cask", "--verbose", cask)
            cached = Path(brew("--cache", "--cask", cask, capture=True).strip())
            print(f"downloaded zip quarantined by Homebrew: {has_quarantine(cached)}")
            app = applications / "Thaw.app"
            if not app.is_dir():
                raise SystemExit(f"{app} was not installed")
            flagged = [p for p in [app, *app.rglob("*")] if has_quarantine(p)]
            if flagged:
                raise SystemExit(f"{len(flagged)} installed files keep the quarantine flag, "
                                 f"for example {flagged[0]}")
            subprocess.run([str(app / "Contents" / "MacOS" / "Thaw"), "--check-expedition"],
                           cwd=work, check=True, timeout=300)
            print("cask install check passed")
        finally:
            subprocess.run(["brew", "uninstall", "--zap", "--cask", cask], env=env)
            subprocess.run(["brew", "untap", tap], env=env)


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                  formatter_class=argparse.RawDescriptionHelpFormatter,
                                  epilog=__doc__.split("\n\n", 1)[1])
    sub = top.add_subparsers(dest="command", required=True)
    for name, text in (("render", "print the cask"), ("push", "commit the cask to the tap"),
                       ("check", "check the hashes and the tap key without writing")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--version", required=True, help="X.Y.Z or the viewer-X.Y.Z tag")
        p.add_argument("--sums", required=True, help="the release's SHA256SUMS file")
        if name != "render":
            p.add_argument("--tap", default=TAP_URL, help=f"tap git URL; default: {TAP_URL}")
            p.add_argument("--branch", default="main", help="tap branch; default: main")
    i = sub.add_parser("install-check", help="install a built Mac zip through the cask (macOS)")
    i.add_argument("--zip", required=True, help="a packaged Thaw-<v>-macos-<arch>.zip")
    return top


def main(argv: Sequence[str] | None = None) -> None:
    args = parser().parse_args(argv)
    if args.command == "install-check":
        install_check(Path(args.zip))
        return
    version = version_from(args.version)
    sums = read_sums(Path(args.sums).read_text(encoding="utf-8"))
    if args.command == "render":
        sys.stdout.write(render(version, *mac_hashes(sums, version)))
    elif args.command == "check":
        check(version, sums, args.tap, args.branch)
    else:
        push(version, sums, args.tap, args.branch)


if __name__ == "__main__":
    main()

"""Offline tests for the Homebrew cask update: rendering, hashes and the tap push.

The push tests use a fake release (two stand-in zips and their SHA256SUMS)
and a bare git repository on disk in place of the GitHub tap.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import package_viewer as pv  # noqa: E402
import update_cask as uc  # noqa: E402

GIT_ENV = dict(os.environ, **uc.COMMITTER, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def fake_release(folder: Path, version: str) -> Path:
    """Stand-in downloads for a release and the SHA256SUMS the publish step writes."""
    folder.mkdir(parents=True, exist_ok=True)
    files = []
    for name, body in ((f"Thaw-{version}-macos-arm64.zip", b"arm"),
                       (f"Thaw-{version}-macos-x86_64.zip", b"intel"),
                       (f"Thaw-{version}-linux-x86_64.tar.gz", b"linux")):
        (folder / name).write_bytes(body)
        files.append(folder / name)
    return pv.write_checksums(files, folder / "SHA256SUMS")


def git(*args: str, cwd: Path | None = None) -> str:
    return subprocess.run(["git", *args], cwd=cwd, env=GIT_ENV, check=True, text=True,
                          capture_output=True).stdout


class Render(unittest.TestCase):
    def test_cask_names_both_arches_and_the_release_url(self) -> None:
        cask = uc.render("0.3.0", "a" * 64, "b" * 64)
        self.assertIn('version "0.3.0"', cask)
        self.assertIn(f'sha256 arm:   "{"a" * 64}",\n         intel: "{"b" * 64}"', cask)
        self.assertIn('arch arm: "arm64", intel: "x86_64"', cask)
        self.assertIn("https://github.com/jeffreykentjr/thaw/releases/download/"
                      "viewer-#{version}/Thaw-#{version}-macos-#{arch}.zip", cask)
        self.assertIn('postflight_steps do\n    run "/usr/bin/xattr",', cask)
        self.assertIn('"-dr", "com.apple.quarantine", "{{appdir}}/Thaw.app"', cask)
        self.assertIn("depends_on macos: :big_sur", cask)
        self.assertIn('zap trash: "~/Library/Application Support/thaw"', cask)
        self.assertIn(r"regex(/^viewer-v?(\d+(?:\.\d+)+)$/i)", cask)

    def test_the_url_matches_the_packaged_zip_name(self) -> None:
        for arch in ("arm64", "x86_64"):
            self.assertEqual(pv.Target("macos", arch).stem("0.3.0") + ".zip",
                             f"Thaw-0.3.0-macos-{arch}.zip")

    def test_a_local_url_replaces_the_release_url(self) -> None:
        cask = uc.render("0.0.0", "a" * 64, "a" * 64, url="file:///tmp/Thaw-#{version}.zip")
        self.assertIn('  url "file:///tmp/Thaw-#{version}.zip"\n', cask)
        self.assertNotIn("releases/download", cask)

    def test_prerelease_is_not_rendered(self) -> None:
        with self.assertRaises(ValueError):
            uc.render("0.3.0-rc.1", "a" * 64, "b" * 64)

    def test_sums_parse_and_pick_the_mac_zips(self) -> None:
        sums = uc.read_sums(f"{'c' * 64}  Thaw-1.0.0-macos-arm64.zip\n"
                            f"{'D' * 64} *Thaw-1.0.0-macos-x86_64.zip\n"
                            f"{'e' * 64}  Thaw-1.0.0-linux-x86_64.tar.gz\n")
        self.assertEqual(uc.mac_hashes(sums, "1.0.0"), ("c" * 64, "d" * 64))

    def test_a_missing_arch_is_an_error(self) -> None:
        with self.assertRaises(SystemExit):
            uc.mac_hashes({"Thaw-1.0.0-macos-arm64.zip": "c" * 64}, "1.0.0")

    def test_deploy_key_sets_a_pinned_ssh_command(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            env = uc.ssh_env(Path(temp), {"HOMEBREW_TAP_DEPLOY_KEY": "-----BEGIN KEY-----\nx\n"})
            key = Path(temp) / "deploy_key"
            self.assertEqual(key.stat().st_mode & 0o777, 0o600)
            self.assertIn(f"-i {key}", env["GIT_SSH_COMMAND"])
            self.assertIn("StrictHostKeyChecking=yes", env["GIT_SSH_COMMAND"])
            self.assertEqual((Path(temp) / "known_hosts").read_text().strip(), uc.GITHUB_HOST_KEY)
        self.assertNotIn("GIT_SSH_COMMAND", uc.ssh_env(Path("/nonexistent"), {}))


class PushToFakeTap(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))
        self.tap = self.tmp / "homebrew-thaw.git"
        git("init", "--bare", "--initial-branch", "main", str(self.tap))
        seed = self.tmp / "seed"
        git("clone", str(self.tap), str(seed))
        (seed / "README.md").write_text("tap\n")
        git("add", "README.md", cwd=seed)
        git("-c", "commit.gpgsign=false", "commit", "-m", "seed", cwd=seed)
        git("push", "origin", "HEAD:main", cwd=seed)
        self.env = dict(GIT_ENV)

    def published_cask(self) -> str:
        return git("--git-dir", str(self.tap), "show", "main:Casks/thaw.rb")

    def push(self, tag: str) -> bool:
        version = uc.version_from(tag)
        sums = fake_release(self.tmp / "dist" / version, version)
        return uc.push(version, uc.read_sums(sums.read_text()), str(self.tap), environ=self.env)

    def test_release_writes_the_cask_once(self) -> None:
        self.assertTrue(self.push("viewer-0.1.0"))
        cask = self.published_cask()
        self.assertIn('version "0.1.0"', cask)
        self.assertIn(hashlib.sha256(b"arm").hexdigest(), cask)
        self.assertIn(hashlib.sha256(b"intel").hexdigest(), cask)
        self.assertEqual(git("--git-dir", str(self.tap), "log", "-1", "--format=%s%n%an", "main"),
                         "thaw 0.1.0\ngithub-actions[bot]\n")
        self.assertFalse(self.push("viewer-0.1.0"), "an unchanged cask makes no commit")
        self.assertEqual(git("--git-dir", str(self.tap), "rev-list", "--count", "main").strip(), "2")

    def test_next_release_replaces_the_version(self) -> None:
        self.push("viewer-0.1.0")
        self.push("viewer-0.2.0")
        cask = self.published_cask()
        self.assertIn('version "0.2.0"', cask)
        self.assertNotIn('version "0.1.0"', cask)

    def test_prerelease_leaves_the_tap_alone(self) -> None:
        self.assertFalse(self.push("viewer-0.2.0-rc.1"))
        self.assertEqual(git("--git-dir", str(self.tap), "rev-list", "--count", "main").strip(), "1")

    def test_check_reads_the_tap_without_writing(self) -> None:
        sums = uc.read_sums(fake_release(self.tmp / "dist", "0.0.0-dev").read_text())
        head = git("--git-dir", str(self.tap), "rev-parse", "main").strip()
        self.assertEqual(uc.check("0.0.0-dev", sums, str(self.tap), environ=self.env), head)
        with self.assertRaises(subprocess.CalledProcessError):
            uc.check("0.0.0-dev", sums, str(self.tmp / "missing.git"), environ=self.env)

    def test_cli_render_reads_the_sums_file(self) -> None:
        sums = fake_release(self.tmp / "dist", "0.4.0")
        out = subprocess.run([sys.executable, str(Path(uc.__file__)), "render",
                              "--version", "viewer-0.4.0", "--sums", str(sums)],
                             check=True, capture_output=True, text=True).stdout
        self.assertEqual(out, uc.render("0.4.0", hashlib.sha256(b"arm").hexdigest(),
                                        hashlib.sha256(b"intel").hexdigest()))


if __name__ == "__main__":
    unittest.main()

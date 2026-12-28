"""Offline tests for the desktop packager: names, layouts, archives and publishing.

Nothing here builds the viewer, signs an app or reaches the network. Commands
that would leave the machine are captured instead of run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import stat
import subprocess
import re
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import package_viewer as pv  # noqa: E402

class Credits(unittest.TestCase):
    """The credits players get hold what the licenses ask for and nothing else."""

    def setUp(self) -> None:
        self.text = pv.CREDITS.read_text(encoding="utf-8")

    def test_every_attribution_license_is_credited(self) -> None:
        owed: list[str] = []
        for row in (pv.ASSETS / "LICENSES.md").read_text(encoding="utf-8").splitlines():
            if row.startswith("| `music/"):
                source, author = (cell.strip() for cell in row.split(" | ")[1:3])
                title, page = source.rsplit(", ", 1)
                owed += [title.strip('"'), page, author]
        book = json.loads((pv.ROOT / "tools/viewer/world_sounds.json").read_text(encoding="utf-8"))
        for source in book["sources"].values():
            if "BY" in source["license"]:
                version = source["license"].removeprefix("CC BY ")
                owed += [source["title"], source["author"], source["page"],
                         f"https://creativecommons.org/licenses/by/{version}/"]
        self.assertGreater(len(owed), 70)
        self.assertEqual([word for word in owed if word not in self.text], [])

    def test_players_are_not_told_how_the_assets_were_made(self) -> None:
        for os_name in ("linux", "macos", "windows"):
            shipped = self.text + pv.player_readme(pv.parse_target(os_name, "x86_64" if os_name != "macos" else "arm64"))
            self.assertNotRegex(shipped, r"(?i)elevenlabs|openai|synthetic|\bgenerated\b|\bAI\b")


class Names(unittest.TestCase):
    def test_version_accepts_tags_and_plain_versions(self) -> None:
        self.assertEqual(pv.version_from("game-1.2.3"), "1.2.3")
        self.assertEqual(pv.version_from("refs/tags/game-0.1.0-rc.1"), "0.1.0-rc.1")
        self.assertEqual(pv.version_from("2.0.0"), "2.0.0")

    def test_version_rejects_other_tags(self) -> None:
        for bad in ("sim-1.0.0", "game-1.0", "v1.0.0", "game-1.0.0 rm"):
            with self.assertRaises(SystemExit, msg=bad):
                pv.version_from(bad)

    def test_bundle_version_is_numeric(self) -> None:
        self.assertEqual(pv.bundle_version("0.3.1-rc.2"), "0.3.1")

    def test_targets(self) -> None:
        self.assertEqual(pv.parse_target("macos", "aarch64"), pv.Target("macos", "arm64"))
        self.assertEqual(pv.parse_target("linux", "amd64"), pv.Target("linux", "x86_64"))
        self.assertEqual(pv.Target("linux", "arm64").stem("1.0.0"), "Thaw-1.0.0-linux-arm64")
        with self.assertRaises(SystemExit):
            pv.parse_target("macos", "x86_64")
        self.assertEqual(pv.parse_target("windows", "amd64"), pv.Target("windows", "x86_64"))
        for os_name, arch in (("plan9", "x86_64"), ("windows", "arm64")):
            with self.assertRaises(SystemExit, msg=os_name):
                pv.parse_target(os_name, arch)

    def test_windows_binary_has_the_exe_suffix(self) -> None:
        self.assertEqual(pv.default_binary(pv.Target("windows", "x86_64")).name, "thaw-viewer.exe")
        self.assertEqual(pv.default_binary(pv.Target("linux", "x86_64")).name, "thaw-viewer")


class Files(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))

    def test_every_lfs_file_of_the_game_is_fetched_and_checked(self) -> None:
        rules = [line.split()[0] for line in (pv.ROOT / ".gitattributes").read_text().splitlines()
                 if "filter=lfs" in line and line.startswith("thaw-viewer/")]
        workflow = (pv.ROOT / ".github" / "workflows" / "release-viewer.yml").read_text()
        fetched = re.search(r'LFS_ART: "(.*)"', workflow).group(1).split(",")
        checked = {folder.relative_to(pv.ROOT).as_posix(): Path(f"x{pattern}").suffix
                   for folder, pattern in pv.EMBEDDED_ART}
        self.assertTrue(rules)
        for rule in rules:
            folder, _, name = rule.rpartition("/")
            self.assertEqual(checked.get(folder), Path(f"x{name}").suffix, rule)
            self.assertTrue(any(rule.startswith(f.removesuffix("**")) for f in fetched), rule)

    def test_lfs_pointers_are_found(self) -> None:
        (self.tmp / "real.glb").write_bytes(b"glTF\x02\x00\x00\x00")
        (self.tmp / "pointer.glb").write_bytes(pv.LFS_POINTER + b"\noid sha256:abc\nsize 9\n")
        self.assertEqual(pv.lfs_pointers([(self.tmp, "*.glb")]), [self.tmp / "pointer.glb"])

    def test_checksums_match_sha256sum_format(self) -> None:
        a, b = self.tmp / "b.tar.gz", self.tmp / "a.zip"
        a.write_bytes(b"one")
        b.write_bytes(b"two")
        out = pv.write_checksums([a, b], self.tmp / "SHA256SUMS")
        self.assertEqual(out.read_text().splitlines(), [
            f"{hashlib.sha256(b'two').hexdigest()}  a.zip",
            f"{hashlib.sha256(b'one').hexdigest()}  b.tar.gz",
        ])

    def test_release_files_skip_metadata(self) -> None:
        for name in ("Thaw-1-linux-x86_64.tar.gz", "Thaw-1-x86_64.AppImage", "Thaw-1.json",
                     "SHA256SUMS", "Thaw-1-macos-arm64.zip"):
            (self.tmp / name).write_bytes(b"x")
        self.assertEqual([p.name for p in pv.release_files(self.tmp)],
                         ["Thaw-1-linux-x86_64.tar.gz", "Thaw-1-macos-arm64.zip",
                          "Thaw-1-x86_64.AppImage"])


class MacMetadata(unittest.TestCase):
    def test_info_plist(self) -> None:
        plist = plistlib.loads(pv.info_plist("1.4.0-rc.1"))
        self.assertEqual(plist["CFBundleIdentifier"], "dev.jeffreykent.thaw")
        self.assertEqual(plist["CFBundleExecutable"], "Thaw")
        self.assertEqual(plist["CFBundleShortVersionString"], "1.4.0")
        self.assertTrue(plist["NSHighResolutionCapable"])

    def test_player_notes_name_the_unsigned_paths(self) -> None:
        mac = pv.player_readme(pv.Target("macos", "arm64"))
        self.assertIn("Open Anyway", mac)
        self.assertIn("brew install --cask jeffreykentjr/thaw/thaw", mac)
        linux = pv.player_readme(pv.Target("linux", "x86_64"))
        self.assertIn("libxkbcommon-x11-0", linux)
        self.assertIn("--appimage-extract-and-run", linux)
        windows = pv.player_readme(pv.Target("windows", "x86_64"))
        self.assertIn("Run anyway", windows)
        self.assertIn("%APPDATA%\\thaw", windows)
        for notes in (mac, linux, windows):
            self.assertIn("https://jeffreykent.dev/docs/thaw/first-supply.html", notes)


class PackageLinux(unittest.TestCase):
    """Run the real layout code on a stand-in binary."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))
        self.binary = self.tmp / "thaw-viewer"
        self.binary.write_bytes(b"stand-in")
        self.binary.chmod(0o755)
        self.license = self.tmp / "LICENSE"
        self.license.write_text("MIT License\n")
        for patch in (mock.patch.object(pv, "check_art"),
                      mock.patch.object(pv, "strip_binary")):
            patch.start()
            self.addCleanup(patch.stop)

    def args(self, os_name: str, **extra: object) -> argparse.Namespace:
        values = dict(version="game-0.2.0", os=os_name, arch="x86_64", binary=str(self.binary),
                      out=str(self.tmp / "out"), license=str(self.license), appimagetool=None,
                      no_check=True)
        values.update(extra)
        return argparse.Namespace(**values)

    def test_linux_tarball_layout(self) -> None:
        pv.package(self.args("linux"))
        out = self.tmp / "out"
        with tarfile.open(out / "Thaw-0.2.0-linux-x86_64.tar.gz") as tar:
            names = set(tar.getnames())
            exe = tar.getmember("Thaw-0.2.0-linux-x86_64/Thaw")
        root = "Thaw-0.2.0-linux-x86_64/"
        for expected in ("Thaw", "thaw.desktop", "thaw.png", "LICENSE.txt", "README-player.txt",
                         "Credits/Assets.txt"):
            self.assertIn(root + expected, names)
        self.assertTrue(exe.mode & stat.S_IXUSR)
        self.assertTrue((out / "Thaw-0.2.0-linux-x86_64.json").is_file())
        self.assertEqual([p.name for p in out.iterdir() if p.is_dir()], [])

    def test_linux_runs_the_smoke_check_in_the_stage(self) -> None:
        with mock.patch.object(pv, "smoke_check") as check:
            pv.package(self.args("linux", no_check=False))
        program, cwd = check.call_args.args
        self.assertEqual(program.name, "Thaw")
        self.assertEqual(program.parent, cwd)
        self.assertNotIn(str(pv.ROOT), str(cwd))

    def test_appimage_uses_the_tool(self) -> None:
        calls: list[list[str]] = []

        def fake_run(*args: object, **kwargs: object) -> None:
            calls.append([str(a) for a in args])
            Path(str(args[-1])).write_bytes(b"appimage")
            appdir = Path(str(args[-2]))
            self.assertTrue((appdir / "AppRun").is_symlink())
            self.assertTrue((appdir / "thaw.desktop").is_file())
            self.assertTrue((appdir / "usr" / "bin" / "Thaw").is_file())

        with mock.patch.object(pv, "run", side_effect=fake_run):
            summary = pv.package(self.args("linux", appimagetool="/opt/appimagetool"))
        self.assertEqual(calls[0][0], "/opt/appimagetool")
        self.assertIn("Thaw-0.2.0-x86_64.AppImage", [f["name"] for f in summary["files"]])

    def test_missing_license_is_an_error(self) -> None:
        with self.assertRaises(SystemExit):
            pv.package(self.args("linux", license=str(self.tmp / "nope")))


class PackageWindows(PackageLinux):
    """The Windows zip, built from the same stand-in binary."""

    def test_windows_zip_layout(self) -> None:
        with mock.patch.object(pv, "smoke_check") as check:
            summary = pv.package(self.args("windows", no_check=False))
        program, cwd = check.call_args.args
        self.assertEqual(program.name, "Thaw.exe")
        self.assertEqual(program.parent, cwd)
        self.assertEqual([f["name"] for f in summary["files"]], ["Thaw-0.2.0-windows-x86_64.zip"])
        with zipfile.ZipFile(self.tmp / "out" / "Thaw-0.2.0-windows-x86_64.zip") as z:
            names = set(z.namelist())
            self.assertEqual(z.read("Thaw-0.2.0-windows-x86_64/Thaw.exe"), b"stand-in")
        root = "Thaw-0.2.0-windows-x86_64/"
        for expected in ("Thaw.exe", "LICENSE.txt", "README-player.txt", "Credits/Assets.txt"):
            self.assertIn(root + expected, names)
        self.assertTrue(all(n.startswith(root) for n in names))


class PackageMac(unittest.TestCase):
    """The macOS layout with the Apple tools replaced by stand-ins."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))
        self.binary = self.tmp / "thaw-viewer"
        self.binary.write_bytes(b"stand-in")
        self.binary.chmod(0o755)
        self.license = self.tmp / "LICENSE"
        self.license.write_text("MIT License\n")
        self.calls: list[list[str]] = []
        patch = mock.patch.object(pv, "check_art")
        patch.start()
        self.addCleanup(patch.stop)

    def fake_run(self, *args: object, **kwargs: object) -> None:
        call = [str(a) for a in args]
        self.calls.append(call)
        if call[0] == "iconutil":
            Path(call[-1]).write_bytes(b"icns")
        elif call[0] == "ditto":
            # Stand in for ditto -c -k SRC ZIP: the contents of SRC at the root.
            src = Path(call[-2])
            with zipfile.ZipFile(call[-1], "w") as z:
                for path in sorted(src.rglob("*")):
                    if path.is_file():
                        z.write(path, path.relative_to(src).as_posix())

    def test_zip_holds_the_signed_app_at_its_root(self) -> None:
        args = argparse.Namespace(version="game-0.2.0", os="macos", arch="arm64",
                                  binary=str(self.binary), out=str(self.tmp / "out"),
                                  license=str(self.license), appimagetool=None, no_check=False)
        with mock.patch.object(pv, "run", side_effect=self.fake_run):
            summary = pv.package(args)
        tools = [c[0] for c in self.calls]
        sign = self.calls[tools.index("codesign")]
        self.assertEqual(sign[1:4], ["--force", "--sign", "-"])
        self.assertTrue(sign[-1].endswith("Thaw.app"))
        check = next(c for c in self.calls if c[-1] == "--check-expedition")
        self.assertTrue(check[0].endswith("Thaw.app/Contents/MacOS/Thaw"))
        self.assertLess(self.calls.index(check), tools.index("ditto"))
        self.assertEqual(summary["files"][0]["name"], "Thaw-0.2.0-macos-arm64.zip")
        out = self.tmp / "out"
        with zipfile.ZipFile(out / "Thaw-0.2.0-macos-arm64.zip") as z:
            names = set(z.namelist())
        for expected in ("Thaw.app/Contents/MacOS/Thaw", "Thaw.app/Contents/Info.plist",
                         "Thaw.app/Contents/Resources/Thaw.icns", "README-player.txt",
                         "LICENSE.txt", "Credits/Assets.txt"):
            self.assertIn(expected, names)


class Publish(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)]))
        for name in ("Thaw-1.0.0-linux-x86_64.tar.gz", "Thaw-1.0.0-macos-arm64.zip"):
            (self.tmp / name).write_bytes(b"x")

    def publish(self, tag: str = "game-1.0.0") -> list[list[str]]:
        calls: list[list[str]] = []
        args = argparse.Namespace(tag=tag, dist=str(self.tmp))
        missing = subprocess.CompletedProcess([], 1)
        with mock.patch.object(pv, "run", side_effect=lambda *a, **k: calls.append(
                [str(x) for x in a])), \
                mock.patch.object(pv.subprocess, "run", return_value=missing):
            pv.publish(args)
        return calls

    def test_release_then_upload(self) -> None:
        calls = self.publish()
        self.assertEqual(calls[0][:4], ["gh", "release", "create", "game-1.0.0"])
        self.assertIn("--verify-tag", calls[0])
        upload = calls[1]
        self.assertEqual(upload[:4], ["gh", "release", "upload", "game-1.0.0"])
        self.assertTrue(upload[-1].endswith("SHA256SUMS"))

    def test_suffixed_version_is_a_prerelease(self) -> None:
        self.assertNotIn("--prerelease", self.publish()[0])
        (self.tmp / "Thaw-1.0.0-rc.1-linux-x86_64.tar.gz").write_bytes(b"x")
        self.assertIn("--prerelease", self.publish("game-1.0.0-rc.1")[0])

    def test_notes_mark_test_builds_and_windows(self) -> None:
        stable, test = pv.release_notes("1.0.0"), pv.release_notes("1.0.1-windows.1")
        self.assertNotIn("test build", stable)
        self.assertIn("Thaw 1.0.1-windows.1 is a test build", test)
        for notes in (stable, test):
            self.assertIn("Windows (experimental)", notes)
            self.assertIn("Run anyway", notes)


class Aur(unittest.TestCase):
    def test_pkgbuild_sources_match_the_tarball_names(self) -> None:
        text = (Path(pv.__file__).parent / "aur" / "thaw-bin" / "PKGBUILD").read_text()
        for aur_arch, arch in (("x86_64", "x86_64"), ("aarch64", "arm64")):
            stem = pv.Target("linux", arch).stem("${pkgver}")
            self.assertIn(f'source_{aur_arch}=("${{_release}}/{stem}.tar.gz")', text)
            self.assertIn(f'dir="{stem}"', text)
        self.assertIn(f'_release="https://github.com/jeffreykentjr/thaw/releases/download/'
                      f'{pv.TAG_PREFIX}${{pkgver}}"', text)


class Cli(unittest.TestCase):
    def test_help_runs(self) -> None:
        result = subprocess.run([sys.executable, str(Path(pv.__file__)), "--help"],
                                capture_output=True, text=True, check=True)
        for command in ("build", "package", "checksums", "publish"):
            self.assertIn(command, result.stdout)


if __name__ == "__main__":
    unittest.main()

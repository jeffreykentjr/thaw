"""Build, package and publish the playable Thaw desktop game.

The desktop game is the native viewer built with the `expedition` feature. It
embeds the simulator, the art, the sounds and the missions, so a player needs
only the packaged executable and the host graphics and audio drivers. This
script turns that executable into the per-platform downloads:

    linux    Thaw-<v>-linux-<arch>.tar.gz and, with appimagetool, an AppImage
    macos    Thaw-<v>-macos-<arch>.zip holding an ad hoc signed Thaw.app
    windows  Thaw-<v>-windows-<arch>.zip holding Thaw.exe (experimental)

The macOS `ditto` archive keeps the app's signature. That zip is the download
the Homebrew cask installs (tools/release/update_cask.py).

Subcommands:

    build      cargo build --release --features expedition in thaw-viewer/
    package    lay out, check and archive one platform's download
    checksums  write SHA256SUMS for a directory of downloads
    publish    upload the downloads and SHA256SUMS to a GitHub release

Run with the repository venv, for example:

    .venv/bin/python tools/release/package_viewer.py build
    .venv/bin/python tools/release/package_viewer.py package --version 0.1.0

docs/release/desktop.md has the maintainer steps and the player notes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path(__file__).resolve().parents[2]
VIEWER = ROOT / "thaw-viewer"
ASSETS = VIEWER / "assets"
CREDITS = Path(__file__).resolve().parent / "player_credits.txt"
ICON = ASSETS / "ui" / "portrait_surveyor.png"
DEFAULT_OUT = VIEWER / "target" / "desktop"
BUNDLE_ID = "dev.jeffreykent.thaw"
APP_NAME = "Thaw"
TAG_PREFIX = "game-"
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:[-+][0-9A-Za-z.-]+)?$")
LFS_POINTER = b"version https://git-lfs.github.com/spec/"
# Folders whose files the viewer embeds with include_bytes!. A Git LFS pointer
# is valid input there and would silently ship as broken art.
EMBEDDED_ART = ((ASSETS / "mesh", "*.glb"), (ASSETS / "ui", "*.png"),
                (ASSETS / "music", "*.ogg"), (ASSETS / "materials", "*.png"),
                (VIEWER / "src" / "expedition" / "scenes", "*.webp"))
ARCH_ALIASES = {"x86_64": "x86_64", "amd64": "x86_64", "x64": "x86_64",
                "arm64": "arm64", "aarch64": "arm64"}
TARGETS = {("linux", "x86_64"), ("linux", "arm64"), ("macos", "arm64"), ("windows", "x86_64")}

GUIDE = """Thaw

Open Thaw. Select First supply and keep Crew and Calm.
Press Enter or click Start shift. The clock starts when the field is ready.
Click Rime Shelf, gather with G and wait for the ore to appear in cargo.
Return to Station Nansen, process with P, then deliver with D.
For a quick replay press O then 1 to order the whole heat trip.
O then 3 sends the same scientist for filters. Kepler brings the power.
Try V for the helmet. Hold F to run time faster. Esc closes a choice or pauses.

Use the arrows to browse story missions. X opens the challenges.
If a challenge has several cases, press S to switch between them.
On the briefing screen C changes crew when available, P changes difficulty
and T toggles the field guide.

Tab changes scientist in Commander mode. Orders keep running after a switch.
B shows local actions. M moves by zone number. H opens sent commands.
Where snow is forecast, use O to choose whether to wait or take a detour.
R responds to a leviathan. J checks station evidence when reports conflict.

F9 toggles all sound. To change one part of the mix, select voices with F5,
effects with F6, ambience with F7 or music with F8. F10 lowers the volume
and F11 raises it. Launch with --mute to start quietly.

Save from the pause menu. Resume the saved shift with L on the title screen.
There is one save slot. A new save replaces the previous shift.
Completed missions are recorded separately. On the results screen W replays
your shift, R retries it and N returns to the expedition menu. A replay
does not change your save or your best time.

The full how-to-play guide is in the Thaw book:
https://jeffreykent.dev/docs/thaw/first-supply.html

The game runs locally. No service, account or network connection is needed.
Music and sound credits are in the Credits folder.
Source code, the paper and the research benchmark:
https://github.com/jeffreykentjr/thaw
"""

PLATFORM_NOTES = {
    "linux": """
Linux
Run ./Thaw from this folder, or the AppImage. The game needs a Vulkan driver
(Mesa or the vendor driver), ALSA or PipeWire for sound, Wayland or X11, and
glibc 2.39 or later (Ubuntu 24.04, Debian 13, Fedora 40 or newer).
On Ubuntu with X11 install libxkbcommon-x11-0. The AppImage needs FUSE
(fusermount from fuse3 or fuse); without it, run the AppImage with
--appimage-extract-and-run or use the tarball. To add a menu entry, copy
thaw.desktop to ~/.local/share/applications and set its Exec and Icon paths.
Saves live in $XDG_DATA_HOME/thaw, otherwise ~/.local/share/thaw.
""",
    "macos": """
macOS
The easiest install is Homebrew: brew install --cask jeffreykentjr/thaw/thaw
From this zip instead, move Thaw to Applications and open it. The app is not
notarized, so macOS says it cannot check it for malicious software the first
time: open System Settings, Privacy and Security, scroll to the message about
Thaw and click Open Anyway, then confirm. This is needed once per version.
Saves live in ~/Library/Application Support/thaw.
""",
    "windows": """
Windows (experimental)
Unzip this folder anywhere and run Thaw.exe. The game needs Windows 10 or 11
on x86_64 and a graphics driver with DirectX 12 or Vulkan. The build is not
signed, so the first launch may show "Windows protected your PC": choose
More info, then Run anyway.
Saves live in %APPDATA%\\thaw.
Report problems at https://github.com/jeffreykentjr/thaw/issues/1
""",
}

DESKTOP_ENTRY = """[Desktop Entry]
Type=Application
Name=Thaw
Comment=Cooperative expedition on a thawing world
Exec=Thaw
Icon=thaw
Terminal=false
Categories=Game;Simulation;
"""


@dataclass(frozen=True)
class Target:
    """One download: an operating system and a CPU architecture."""

    os: str
    arch: str

    def stem(self, version: str) -> str:
        return f"{APP_NAME}-{version}-{self.os}-{self.arch}"


def host_target() -> Target:
    """The target that matches this machine."""
    system = {"Linux": "linux", "Darwin": "macos", "Windows": "windows"}.get(platform.system())
    arch = ARCH_ALIASES.get(platform.machine().lower())
    if system is None or arch is None:
        raise SystemExit(f"Unsupported host {platform.system()} {platform.machine()}")
    return Target(system, arch)


def parse_target(os_name: str | None, arch: str | None) -> Target:
    """Fill a missing OS or architecture from the host and validate the pair."""
    host = host_target() if os_name is None or arch is None else None
    os_name = os_name or host.os  # type: ignore[union-attr]
    arch = ARCH_ALIASES.get((arch or host.arch).lower())  # type: ignore[union-attr]
    if arch is None or (os_name, arch) not in TARGETS:
        raise SystemExit(f"Unsupported target {os_name} {arch}")
    return Target(os_name, arch)


def version_from(tag_or_version: str) -> str:
    """Accept `game-1.2.3`, `refs/tags/game-1.2.3` or `1.2.3`."""
    value = tag_or_version.removeprefix("refs/tags/").removeprefix(TAG_PREFIX)
    if not VERSION_RE.match(value):
        raise SystemExit(f"Version {tag_or_version!r} is not X.Y.Z or X.Y.Z-suffix")
    return value


def bundle_version(version: str) -> str:
    """The numeric X.Y.Z that CFBundleShortVersionString requires."""
    match = VERSION_RE.match(version)
    if not match:
        raise ValueError(version)
    return ".".join(match.groups())


def lfs_pointers(folders: Iterable[tuple[Path, str]] = EMBEDDED_ART) -> list[Path]:
    """Embedded art files that are still Git LFS pointers."""
    found = []
    for folder, pattern in folders:
        for asset in sorted(folder.glob(pattern)):
            with asset.open("rb") as stream:
                if stream.read(len(LFS_POINTER)) == LFS_POINTER:
                    found.append(asset)
    return found


def check_art() -> None:
    pointers = lfs_pointers()
    if pointers:
        names = ", ".join(p.name for p in pointers[:5])
        raise SystemExit(f"{len(pointers)} embedded art files are Git LFS pointers ({names}). "
                         "Run git lfs pull for thaw-viewer and rebuild.")


def run(*args: object, **kwargs: object) -> subprocess.CompletedProcess:
    print("+", " ".join(str(a) for a in args), flush=True)
    return subprocess.run([str(a) for a in args], check=True, **kwargs)  # type: ignore[call-overload]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def player_readme(target: Target) -> str:
    return GUIDE + PLATFORM_NOTES[target.os]


def copy_notices(stage: Path, license_file: Path) -> None:
    """The code license, the credits asset licenses ask for, and the font licenses.

    assets/LICENSES.md stays in the repository as the full record of sources.
    """
    shutil.copyfile(license_file, stage / "LICENSE.txt")
    credits = stage / "Credits"
    credits.mkdir()
    shutil.copyfile(CREDITS, credits / "Assets.txt")
    for font_license in sorted((ASSETS / "fonts").glob("*/*.txt")):
        shutil.copyfile(font_license, credits / f"{font_license.parent.name}.txt")


def info_plist(version: str) -> bytes:
    return plistlib.dumps({
        "CFBundleName": APP_NAME,
        "CFBundleDisplayName": APP_NAME,
        "CFBundleExecutable": APP_NAME,
        "CFBundleIconFile": APP_NAME,
        "CFBundleIdentifier": BUNDLE_ID,
        "CFBundleInfoDictionaryVersion": "6.0",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": bundle_version(version),
        "CFBundleVersion": bundle_version(version),
        "LSApplicationCategoryType": "public.app-category.simulation-games",
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "NSHumanReadableCopyright": "Copyright (c) 2026 Jeffrey Kent. MIT license.",
    })


def make_icns(work: Path, dest: Path) -> None:
    iconset = work / f"{APP_NAME}.iconset"
    iconset.mkdir()
    for size in (16, 32, 128, 256, 512):
        for factor in (1, 2):
            px = str(size * factor)
            name = f"icon_{size}x{size}" + ("@2x" if factor == 2 else "") + ".png"
            run("sips", "-z", px, px, ICON, "--out", iconset / name, stdout=subprocess.DEVNULL)
    run("iconutil", "-c", "icns", iconset, "-o", dest)


def mac_app(stage: Path, binary: Path, version: str, work: Path) -> Path:
    app = stage / f"{APP_NAME}.app"
    contents = app / "Contents"
    (contents / "MacOS").mkdir(parents=True)
    (contents / "Resources").mkdir()
    shutil.copy2(binary, contents / "MacOS" / APP_NAME)
    run("strip", "-x", contents / "MacOS" / APP_NAME)
    make_icns(work, contents / "Resources" / f"{APP_NAME}.icns")
    (contents / "Info.plist").write_bytes(info_plist(version))
    return app


def package_macos(stage: Path, binary: Path, version: str, target: Target, out: Path,
                  work: Path, check: bool) -> list[Path]:
    """Thaw.app, ad hoc signed, zipped with ditto beside the player notes."""
    app = mac_app(stage, binary, version, work)
    run("codesign", "--force", "--sign", "-", app)
    run("codesign", "--verify", "--strict", app)
    if check:
        smoke_check(app / "Contents" / "MacOS" / APP_NAME, stage)
    archive = out / f"{target.stem(version)}.zip"
    # Without --keepParent the zip root holds Thaw.app and the notes, so the
    # cask names the app as "Thaw.app" and Finder unpacks into one folder.
    run("ditto", "-c", "-k", "--sequesterRsrc", stage, archive)
    return [archive]


def appimage(stage: Path, target: Target, version: str, out: Path, work: Path,
             tool: str) -> Path:
    """An AppDir with the game, icon and desktop entry, packed by appimagetool."""
    appdir = work / "Thaw.AppDir"
    (appdir / "usr" / "bin").mkdir(parents=True)
    shutil.copy2(stage / APP_NAME, appdir / "usr" / "bin" / APP_NAME)
    shutil.copy2(stage / "thaw.png", appdir / "thaw.png")
    shutil.copy2(stage / "thaw.desktop", appdir / "thaw.desktop")
    (appdir / ".DirIcon").symlink_to("thaw.png")
    apprun = appdir / "AppRun"
    apprun.symlink_to("usr/bin/Thaw")
    image = out / f"{APP_NAME}-{version}-{'x86_64' if target.arch == 'x86_64' else 'aarch64'}.AppImage"
    env = dict(os.environ, ARCH="x86_64" if target.arch == "x86_64" else "aarch64")
    # The runtime extracts itself when FUSE is missing, as on CI runners.
    env.setdefault("APPIMAGE_EXTRACT_AND_RUN", "1")
    run(tool, "--no-appstream", appdir, image, env=env)
    return image


def package_linux(stage: Path, version: str, target: Target, out: Path, work: Path,
                  appimagetool: str | None) -> list[Path]:
    shutil.copyfile(ICON, stage / "thaw.png")
    (stage / "thaw.desktop").write_text(DESKTOP_ENTRY, encoding="utf-8")
    tarball = out / f"{target.stem(version)}.tar.gz"
    with tarfile.open(tarball, "w:gz", compresslevel=6) as tar:
        tar.add(stage, arcname=stage.name)
    files = [tarball]
    if appimagetool:
        files.append(appimage(stage, target, version, out, work, appimagetool))
    else:
        print("appimagetool not found: skipping the AppImage", file=sys.stderr)
    return files


def package_windows(stage: Path, binary: Path, version: str, target: Target, out: Path,
                    check: bool) -> list[Path]:
    """Thaw.exe and the notes in one folder, zipped with that folder at the root."""
    program = stage / f"{APP_NAME}.exe"
    shutil.copy2(binary, program)
    if check:
        smoke_check(program, stage)
    archive = out / f"{target.stem(version)}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(stage.parent).as_posix())
    return [archive]


def smoke_check(program: Path, cwd: Path, timeout: int = 180) -> None:
    """Start every mission and finish First supply away from the source tree."""
    # Hand over the console streams explicitly: the Windows game is a GUI
    # program, which otherwise starts with none and the check's log is lost.
    run(program, "--check-expedition", cwd=cwd, timeout=timeout,
        stdout=sys.stdout, stderr=sys.stderr)


def strip_binary(program: Path, target: Target) -> None:
    """Drop symbols on Linux; the macOS bundle strips its own copy."""
    if target.os == "linux" and shutil.which("strip"):
        run("strip", program)


def default_binary(target: Target) -> Path:
    name = "thaw-viewer.exe" if target.os == "windows" else "thaw-viewer"
    return VIEWER / "target" / "release" / name


def package(args: argparse.Namespace) -> dict:
    target = parse_target(args.os, args.arch)
    version = version_from(args.version)
    binary = Path(args.binary) if args.binary else default_binary(target)
    if not binary.is_file():
        raise SystemExit(f"{binary} is missing; run the build subcommand first")
    license_file = Path(args.license)
    if not license_file.is_file():
        raise SystemExit(f"{license_file} is missing")
    check_art()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        stage = work / target.stem(version)
        stage.mkdir()
        (stage / "README-player.txt").write_text(player_readme(target), encoding="utf-8")
        copy_notices(stage, license_file)
        if target.os == "macos":
            files = package_macos(stage, binary, version, target, out, work,
                                  check=not args.no_check)
        elif target.os == "windows":
            files = package_windows(stage, binary, version, target, out,
                                    check=not args.no_check)
        else:
            program = stage / APP_NAME
            shutil.copy2(binary, program)
            strip_binary(program, target)
            if not args.no_check:
                smoke_check(program, stage)
            files = package_linux(stage, version, target, out, work, args.appimagetool)
    summary = {"target": f"{target.os}-{target.arch}",
               "version": version,
               "files": [{"name": f.name, "bytes": f.stat().st_size, "sha256": sha256(f)}
                         for f in files]}
    (out / f"{target.stem(version)}.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return summary


def build(args: argparse.Namespace) -> None:
    check_art()
    command = ["cargo", "build", "--release", "--features", "expedition",
               "--manifest-path", str(VIEWER / "Cargo.toml")]
    if args.target_triple:
        command += ["--target", args.target_triple]
    run(*command)


def release_files(dist: Path) -> list[Path]:
    keep = (".tar.gz", ".AppImage", ".zip")
    return sorted(p for p in dist.iterdir() if p.is_file() and p.name.endswith(keep))


def publish(args: argparse.Namespace) -> None:
    dist = Path(args.dist)
    version = version_from(args.tag)
    files = release_files(dist)
    if not files:
        raise SystemExit(f"No downloads in {dist}")
    sums = write_checksums(files, dist / "SHA256SUMS")
    exists = subprocess.run(["gh", "release", "view", args.tag], capture_output=True).returncode == 0
    if not exists:
        # A suffixed version (0.2.0-rc.1) is a prerelease, which keeps it off
        # the latest release that the Homebrew cask's livecheck follows.
        prerelease = ["--prerelease"] if "-" in version else []
        run("gh", "release", "create", args.tag, "--verify-tag", *prerelease,
            "--title", f"Thaw {version}", "--notes", release_notes(version))
    run("gh", "release", "upload", args.tag, "--clobber", *files, sums)


def write_checksums(files: Sequence[Path], out: Path) -> Path:
    """Write `<sha256>  <name>` lines, sorted by name, in the sha256sum format."""
    out.write_text("".join(f"{sha256(p)}  {p.name}\n" for p in sorted(files, key=lambda p: p.name)),
                   encoding="utf-8")
    return out


def release_notes(version: str) -> str:
    """Release text. A suffixed version is a test build, published as a prerelease."""
    if "-" in version:
        lead = (f"Thaw {version} is a test build. The latest release is the one to "
                "install for everyday play.\n\n")
    else:
        lead = f"Thaw {version}, the playable desktop game for Linux and macOS.\n\n"
    return (lead +
            "macOS: `brew install --cask jeffreykentjr/thaw/thaw`, or the zip "
            "for Apple silicon.\n"
            "Linux: the tar.gz or the AppImage for x86_64 or arm64.\n"
            "Windows (experimental): unzip the windows-x86_64 zip and run Thaw.exe. "
            "It is not signed, so on \"Windows protected your PC\" choose More info, "
            "then Run anyway. Report problems at "
            "https://github.com/jeffreykentjr/thaw/issues/1\n"
            "SHA256SUMS lists the checksums.\n\n"
            "Install notes, including the first launch of a zip download on macOS: "
            "https://github.com/jeffreykentjr/thaw/blob/main/docs/release/desktop.md\n")


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                  formatter_class=argparse.RawDescriptionHelpFormatter,
                                  epilog="See docs/release/desktop.md.")
    sub = top.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="build the release viewer with the expedition feature")
    b.add_argument("--target-triple", help="cargo --target, for example aarch64-apple-darwin")
    b.set_defaults(func=build)

    p = sub.add_parser("package", help="lay out and archive one platform's download")
    p.add_argument("--version", required=True, help="X.Y.Z or the game-X.Y.Z tag")
    p.add_argument("--os", choices=("linux", "macos", "windows"), help="default: this host")
    p.add_argument("--arch", help="x86_64 or arm64; default: this host")
    p.add_argument("--binary", help="the built viewer; default: thaw-viewer/target/release")
    p.add_argument("--out", default=str(DEFAULT_OUT), help=f"default: {DEFAULT_OUT}")
    p.add_argument("--license", default=str(ROOT / "LICENSE"), help="code license file")
    p.add_argument("--appimagetool", default=shutil.which("appimagetool"),
                   help="appimagetool path; default: from PATH, else no AppImage")
    p.add_argument("--no-check", action="store_true",
                   help="skip --check-expedition (for a binary this host cannot run)")
    p.set_defaults(func=package)

    c = sub.add_parser("checksums", help="write SHA256SUMS for the downloads in a directory")
    c.add_argument("dist")
    c.set_defaults(func=lambda a: print(write_checksums(release_files(Path(a.dist)),
                                                            Path(a.dist) / "SHA256SUMS")))

    u = sub.add_parser("publish", help="upload the downloads and SHA256SUMS to a GitHub release")
    u.add_argument("--tag", required=True, help="the game-X.Y.Z tag")
    u.add_argument("--dist", required=True, help="folder with the downloads")
    u.set_defaults(func=publish)
    return top


def main(argv: Sequence[str] | None = None) -> None:
    args = parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()

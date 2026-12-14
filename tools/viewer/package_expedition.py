"""Make a private desktop test archive from the native release in this checkout.

Run with the repository venv after building thaw-viewer with --features expedition.
The player needs only the extracted game and the host graphics and audio drivers.
"""
from __future__ import annotations

import platform
import plistlib
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

VIEWER = Path(__file__).resolve().parents[2] / "thaw-viewer"
ASSETS = VIEWER / "assets"
OUTPUT = VIEWER / "target" / "desktop"
GUIDE = """Thaw
Private playtest / Jeffrey Kent

Open Thaw. Select First supply and keep the three companions.
Press Enter to select Start shift. Press Enter again to start the clock.
Press O then 1 to give Fourier a thermal supply trip.
Try V for the helmet, then V again to return. Hold F to run time faster.

O opens orders. Tab changes scientist in Commander mode.
B shows local actions. M moves, G gathers, P processes, D delivers.
H opens the command log. Esc closes a choice or pauses play.
F9 toggles sound. Press F5 to select crew voices, then F10 or F11 to adjust volume.
Launch with --mute to start quietly.
Save from the pause menu. Resume the saved shift with L on the title screen.
There is one save slot. A new save replaces the previous shift.
Completed missions are recorded separately. N after a shift opens expeditions.

This preview runs locally. No service, sign-in or Python installation is needed.
It includes generated illustrations and synthetic voice performances.
"""


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def bundle(stage: Path, binary: Path) -> Path:
    """An ad hoc signature supports lab testing only. Public builds need notarization."""
    app = stage / "Thaw.app"
    contents = app / "Contents"
    executable = contents / "MacOS" / "Thaw"
    executable.parent.mkdir(parents=True)
    shutil.copy2(binary, executable)
    resources = contents / "Resources"
    resources.mkdir()
    icons = stage.parent / "Surveyor.iconset"
    icons.mkdir()
    for size in (16, 32, 128, 256, 512):
        for factor in (1, 2):
            px = str(size * factor)
            name = f"icon_{size}x{size}" + ("@2x" if factor == 2 else "") + ".png"
            run("sips", "-z", px, px, ASSETS / "ui/portrait_surveyor.png",
                "--out", icons / name, stdout=subprocess.DEVNULL)
    run("iconutil", "-c", "icns", icons, "-o", resources / "Surveyor.icns")
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleName": "Thaw", "CFBundleDisplayName": "Thaw",
        "CFBundleExecutable": "Thaw", "CFBundleIconFile": "Surveyor",
        "CFBundleIdentifier": "com.jeffreykent.thaw.preview",
        "CFBundlePackageType": "APPL", "CFBundleVersion": "1",
        "CFBundleShortVersionString": "0.1.0", "NSHighResolutionCapable": True,
    }))
    run("codesign", "--force", "--sign", "-", app)
    run("codesign", "--verify", "--strict", app)
    return executable


def main() -> None:
    name = (platform.system(), platform.machine())
    prefix = {("Linux", "x86_64"): "Thaw-Linux-x86_64",
              ("Darwin", "arm64"): "Thaw-macOS-arm64"}.get(name)
    if not prefix:
        raise SystemExit(f"Unsupported test host {name}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    binary = VIEWER / "target/release/thaw-viewer"
    with tempfile.TemporaryDirectory(dir=OUTPUT) as temp:
        stage = Path(temp) / "Thaw"
        stage.mkdir()
        mac = name[0] == "Darwin"
        if mac:
            program = bundle(stage, binary)
        else:
            program = stage / "Thaw"
            shutil.copy2(binary, program)
            run("strip", "--strip-debug", program)
        # Exercise the packaged binary away from the repository and its assets.
        run(program, "--check-expedition", cwd=stage, timeout=90)
        linux = "On Ubuntu with X11, the desktop needs libxkbcommon-x11-0.\n"
        (stage / "Start here.txt").write_text(GUIDE if mac else GUIDE + linux, encoding="utf-8")
        notices = stage / "Credits"
        notices.mkdir()
        shutil.copyfile(ASSETS / "LICENSES.md", notices / "Assets.txt")
        for license_file in (ASSETS / "fonts").glob("*/*.txt"):
            shutil.copyfile(license_file, notices / f"{license_file.parent.name}.txt")
        archive = OUTPUT / (prefix + (".zip" if mac else ".tar.gz"))
        pending = Path(temp) / archive.name
        if mac:
            run("ditto", "-c", "-k", "--keepParent", stage, pending)
        else:
            with tarfile.open(pending, "w:gz", compresslevel=4) as out:
                out.add(stage, arcname="Thaw")
        pending.replace(archive)
        print(archive)


if __name__ == "__main__":
    main()

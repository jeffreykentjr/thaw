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

Open Thaw. Select First supply and keep Crew and Learning pace.
Press Enter or click Start shift. The clock starts when the field is ready.
Click Basin Site 2, gather with G and wait for the ore to appear in cargo.
Return to Station Nansen, process with P, then deliver with D.
For a quick replay press O then 1 to order the whole heat trip.
Try V for the helmet. Hold F to run time faster. Esc closes a choice or pauses.

Use the arrows to browse eight story missions. X opens the challenges.
S switches between two repeatable seeds on each challenge.
On the briefing screen C changes crew when available, P changes pace
and T toggles the field guide. Each challenge seed tracks its own win.

Tab changes scientist in Commander mode. Orders keep running after a switch.
B shows local actions. M moves by zone number. H opens sent commands.
On The broken causeway, Three signals and The far shore use U to pass raw samples nearby
or S and K to store or collect a sample at the station.
R responds to a leviathan while it is overhead. J checks station evidence
when reports conflict.
To play The far shore, press Left once from First supply. In Crew, send
Fourier for heat with O then 1. When the shipment reaches Nansen, press M,
type 114 and press Enter for Vent Ridge. Use B there to open Glass Basin.
Kepler brings home the fuel. Go to Outer Ridge (128) and use B to open
Moss Hollow. Continue to Meltwater Basin (142) with Margulis. Press R
when the leviathan appears. After both signals, use O then 3 for samples.
In Commander, assign the fuel trip with O then 2. Stage two scientists
at Moss Hollow (135) before crossing. Signal with each on the shore.

F9 toggles sound. Press F5 to select crew voices, then F10 or F11 to adjust volume.
Launch with --mute to start quietly.
Save from the pause menu. Resume the saved shift with L on the title screen.
There is one save slot. A new save replaces the previous shift.
Completed missions are recorded separately. After a shift, R retries the same
case and N opens expeditions.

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


def check_art() -> None:
    # A pointer is valid input to include_bytes! and can silently ship in the app.
    for folder, pattern in ((ASSETS / "mesh", "*.glb"), (ASSETS / "ui", "*.png"),
                            (VIEWER / "src/expedition/scenes", "*.webp")):
        for asset in folder.glob(pattern):
            with asset.open("rb") as stream:
                if stream.read(64).startswith(b"version https://git-lfs.github.com/spec/"):
                    raise SystemExit(
                        f"{asset.name} is a Git LFS pointer. Run git lfs pull and rebuild the viewer."
                    )


def main() -> None:
    check_art()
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

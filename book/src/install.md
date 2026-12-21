# Install

## Download the game

The human-playable game runs on Linux (x86_64 and arm64) and on Apple silicon Macs. One download holds the simulator, the art and every mission, so it needs no server, account or network connection.

On a Mac, install it with [Homebrew](https://brew.sh):

```sh
brew install --cask jeffreykentjr/thaw/thaw
```

`brew upgrade --cask thaw` moves to a new release.

You can also download the [latest release](https://github.com/jeffreykentjr/thaw/releases/latest) directly:

| System | Download |
| --- | --- |
| Linux x86_64 | `Thaw-X.Y.Z-linux-x86_64.tar.gz` or `Thaw-X.Y.Z-x86_64.AppImage` |
| Linux arm64 | `Thaw-X.Y.Z-linux-arm64.tar.gz` or `Thaw-X.Y.Z-aarch64.AppImage` |
| macOS, Apple silicon | `Thaw-X.Y.Z-macos-arm64.zip` |

On macOS 11 or later, unzip the download, move Thaw to Applications and open it. The app isn’t notarized, so macOS blocks the first launch. Open System Settings, then Privacy and Security, and click Open Anyway beside the message about Thaw. On macOS 14 and earlier, Control-click the app in Finder and choose Open instead. You need to do this once per version, and Homebrew installs skip it.

On Linux, extract the tarball and run `./Thaw`, or make the AppImage executable with `chmod +x` and run it. The game needs a Vulkan driver, ALSA or PipeWire for sound, and glibc 2.39 or later (Ubuntu 24.04, Debian 13, Fedora 40 or newer). The [install notes](https://github.com/jeffreykentjr/thaw/blob/main/docs/release/desktop.md#installing) list the packages and what to do if the AppImage won’t start.

### Windows (experimental)

A test build for Windows 10 and 11 on x86_64 is available. It needs a graphics driver with DirectX 12 or Vulkan. Download `Thaw-0.1.1-windows.1-windows-x86_64.zip` from the [Windows test release](https://github.com/jeffreykentjr/thaw/releases/tag/game-0.1.1-windows.1), unzip it and run `Thaw.exe`. The game isn’t signed, so Windows may show “Windows protected your PC” on the first launch. Choose **More info**, then **Run anyway**. Saves are in `%APPDATA%\thaw`. Report problems on [the Windows issue](https://github.com/jeffreykentjr/thaw/issues/1).

The game opens at the expedition menu. Continue with [First supply](first-supply.md).

## Build the game from source

Start in a Thaw checkout. These instructions use Linux, a C++ build toolchain, CMake, rustup with the project’s pinned Rust toolchain, and Python 3.12 with venv support. Install pkg-config and the development libraries for udev, Wayland and ALSA. On Debian-family systems the packages are `pkg-config`, `libudev-dev`, `libwayland-dev` and `libasound2-dev`. Then fetch the game art with Git LFS and run the game:

```sh
git lfs install --local
git lfs pull --include="thaw-viewer/assets/**" --exclude=""
(cd thaw-viewer && cargo run --release --features expedition)
```

## Simulator and local tools

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cargo build --workspace
export THAW_SIM_BINARY="$PWD/target/debug/thaw-sim"
```

That’s enough for the [Python example](branches.md) and the [clock check](experiments.md#check-the-clock). Set the binary path again in a new shell if you have several builds. Keep the simulator, bridge and viewer on the same revision.

## Python seat launcher

The Python launcher plays a mission through the simulator and a separate viewer, for research sessions that record a human seat. It needs the simulator setup above and the viewer built with the build dependencies above:

```sh
(cd thaw-viewer && cargo build --release)
```

Run the launcher from the project root. The [missions page](missions.md#using-the-python-launcher) has the commands.

For the browser build and replay controls, see `thaw-viewer/README.md` in the checkout.

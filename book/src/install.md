# Build from source

Start in a Thaw checkout. These instructions use Linux, a C++ build toolchain, CMake, rustup with the project’s pinned Rust toolchain, and Python 3.12 with venv support. Keep the simulator, bridge and viewer on the same revision.

## Human-playable game

For the expedition menu under development, use the graphics dependencies listed [below](#add-the-player-view), then run this command from the checkout.

```sh
(cd thaw-viewer && cargo run --release --features expedition)
```

The [mission menu](missions.md) offers eight story chapters and six challenge cases. Choose **First supply** for the introduction or **The far shore** for a longer expedition. The following instructions cover the separate Python tools used in this guide.

## Simulator and local tools

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cargo build --workspace
export THAW_SIM_BINARY="$PWD/target/debug/thaw-sim"
```

That’s enough for the [Python example](branches.md) and the [clock check](experiments.md#check-the-clock). Set the binary path again in a new shell if you have several builds.

## Add the player view

Install pkg-config and development libraries for udev, Wayland and ALSA. On Debian-family systems the packages are `pkg-config`, `libudev-dev`, `libwayland-dev` and `libasound2-dev`. Use a graphical session and a working graphics driver.

```sh
(cd thaw-viewer && cargo build --release)
```

The viewer builds separately from the simulator. Start [First supply](first-supply.md) from the project root. If the launcher asks you to verify the mission again, use the same simulator build and the same mission name for verification and play.

For the browser build and replay controls, see `thaw-viewer/README.md` in the checkout.

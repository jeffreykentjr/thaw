# Desktop game releases

The playable desktop game is the viewer built with the `expedition` feature.
One executable holds the simulator, the art, the sounds, the eight missions
and the challenges, so nothing else is installed and no network connection is
needed. Releases cover Linux and macOS on x86_64 and arm64. Windows is not
supported yet.

Each `viewer-X.Y.Z` tag publishes:

- a **GitHub release** on `https://github.com/jeffreykentjr/thaw` with every
  download and a `SHA256SUMS` file;
- the **Homebrew cask** in
  [jeffreykentjr/homebrew-thaw](https://github.com/jeffreykentjr/homebrew-thaw),
  updated to the new version's Mac zips;
- the **itch.io** channels, pushed by the vendored itch-kit when the
  `ITCH_KEY_JEFFREY_KENT` secret is set. Otherwise the itch-ready zips are in
  the workflow artifacts for a manual upload.

## Downloads

| System | File | itch.io channel |
| --- | --- | --- |
| Linux x86_64 | `Thaw-X.Y.Z-linux-x86_64.tar.gz`, `Thaw-X.Y.Z-x86_64.AppImage` | `linux` |
| Linux arm64 | `Thaw-X.Y.Z-linux-arm64.tar.gz`, `Thaw-X.Y.Z-aarch64.AppImage` | `linux-arm64` |
| macOS, Apple silicon | `Thaw-X.Y.Z-macos-arm64.zip` | `mac-arm64` |
| macOS, Intel | `Thaw-X.Y.Z-macos-x86_64.zip` | `mac-x64` |

The Mac builds are separate per architecture rather than one universal app.
The art is compiled into the executable, so a universal binary would carry it
twice.

## Installing

### macOS

With [Homebrew](https://brew.sh):

```sh
brew install --cask jeffreykentjr/thaw/thaw
```

The cask picks the zip for the Mac's architecture and clears the quarantine
flag, so Thaw opens like any other app. `brew upgrade --cask thaw` moves to a
new release, and `brew uninstall --zap --cask thaw` also deletes the saves.

From the zip instead: unzip it, move Thaw to Applications and open it. macOS
11 or later is required. The app is ad hoc signed and not notarized, so the
first launch is blocked:

1. Open Thaw. macOS says it cannot verify the app. Click Done.
2. Open System Settings, then Privacy and Security.
3. Scroll to Security, find the message about Thaw and click Open Anyway.
4. Confirm with Open Anyway and your password.

This is needed once per version. On macOS 14 and earlier, Control-click the
app in Finder, choose Open and confirm instead.

Saves are in `~/Library/Application Support/thaw`.

### Linux

Extract the tarball and run `./Thaw` in the extracted folder, or mark the
AppImage executable (`chmod +x`) and run it. The game needs:

- a Vulkan driver and loader: Mesa or the vendor driver
  (`mesa-vulkan-drivers libvulkan1` on Debian and Ubuntu,
  `mesa-vulkan-drivers vulkan-loader` on Fedora);
- ALSA or PipeWire for sound (`libasound2`);
- Wayland or X11, with `libwayland-client` installed either way (desktop
  installs have it). On Ubuntu with X11, install `libxkbcommon-x11-0`;
- glibc 2.39 or later: Ubuntu 24.04, Debian 13, Fedora 40 or newer.

The AppImage mounts itself with FUSE (`fusermount` from `fuse3` or `fuse`).
Without it, run it with `--appimage-extract-and-run` or use the tarball. To
add a menu entry, copy `thaw.desktop` to `~/.local/share/applications` and set
its `Exec` and `Icon` lines to the extracted `Thaw` and `thaw.png`.

Saves are in `$XDG_DATA_HOME/thaw`, otherwise `~/.local/share/thaw`.

### Checking a download

```sh
sha256sum -c SHA256SUMS --ignore-missing      # Linux
shasum -a 256 -c SHA256SUMS --ignore-missing  # macOS
```

## Maintainer steps

### What runs

`.github/workflows/release-viewer.yml` runs on a `viewer-X.Y.Z` tag and on a
manual run. Both build the four targets on GitHub-hosted runners
(`ubuntu-24.04`, `ubuntu-24.04-arm`, `macos-15`, `macos-15-intel`), package
with [`tools/release/package_viewer.py`](../../tools/release/package_viewer.py),
and run `--check-expedition` on the packaged executable away from the source
tree. That check starts every mission and completes First supply. Each Mac
build also unzips its download, verifies the signature and saves a title
frame from the packaged app as the `title-macos-<arch>` artifact; that step
does not gate the release, because a hosted Mac's GPU may refuse to render.

A manual run stops there and keeps the downloads as workflow artifacts. A tag
then:

1. creates the GitHub release (a prerelease when the version has a suffix,
   such as `0.2.0-rc.1`), uploads the downloads and `SHA256SUMS`;
2. runs [`tools/release/update_cask.py`](../../tools/release/update_cask.py),
   which writes `Casks/thaw.rb` with the new version and the two Mac zip
   hashes and pushes it to the tap with the `HOMEBREW_TAP_DEPLOY_KEY` secret.
   A prerelease leaves the cask alone;
3. pushes the itch.io channels when `ITCH_KEY_JEFFREY_KENT` is set, and
   otherwise logs that it skipped them.

The tap's own CI runs `brew style` and `brew audit` on each cask change.

Git LFS bandwidth is billed to the owner's account. The workflow fetches the
viewer art once per run in a single job, caches the LFS objects keyed on their
ids (`git lfs ls-files -l`), and passes the files to the build jobs as a
one-day artifact. A run with an unchanged art set downloads nothing from LFS.

### Making a release

1. Run the workflow by hand from the Actions tab (Release desktop game, Run
   workflow) and try a download or two.
2. Tag and push:

   ```sh
   git tag -s viewer-0.1.0 -m "Thaw 0.1.0"
   git push origin viewer-0.1.0
   ```

3. Check the release page, then `brew install --cask jeffreykentjr/thaw/thaw`.

### The Homebrew tap deploy key

The release job pushes to `jeffreykentjr/homebrew-thaw` with an SSH deploy key
that has write access to that repository only. Its private half is the
`HOMEBREW_TAP_DEPLOY_KEY` secret on this repository. To replace it:

```sh
ssh-keygen -t ed25519 -N "" -C "thaw release cask" -f tap_key
gh repo deploy-key add tap_key.pub --repo jeffreykentjr/homebrew-thaw \
    --allow-write --title "thaw release job"
gh secret set HOMEBREW_TAP_DEPLOY_KEY --repo jeffreykentjr/thaw < tap_key
rm tap_key tap_key.pub
```

then delete the old key under the tap's Settings, Deploy keys.

### macOS signing

The Mac app is ad hoc signed. The cask clears quarantine for Homebrew
installs; zip downloads use the Open Anyway steps above. Signing with a
Developer ID and notarizing would remove that step and needs an Apple
Developer Program membership, which the project does not have.

### itch.io

The itch-ready zips (`itch/` in each `desktop-<os>-<arch>` workflow artifact)
keep the executable bit and, on macOS, the app's signature, so they upload by
hand as they are. On itch.io, mark each upload with its platform.

The release job pushes them with the itch-kit vendored from game-dev in
[`vendor/game-dev/itch-kit/`](../../vendor/game-dev/itch-kit/README.md) and
locked in `game-dev.lock`. It runs
`python3 vendor/game-dev/itch-kit/itch_release.py push --ci`, which reads
[`release/itch-publish.toml`](../../release/itch-publish.toml): the persona
`jeffrey-kent`, the target `jeffreykent/thaw`, the version from the
`viewer-X.Y.Z` tag, and one itch zip per channel (`linux`, `linux-arm64`,
`mac-arm64`, `mac-x64`). itch.io reads the platform from the channel name.

The target `jeffreykent/thaw` is a placeholder until the owner confirms the
itch.io username and creates the game page; correct it in
`release/itch-publish.toml` if either differs.

To turn the push on:

1. Logged in to itch.io as the account that owns the game, create an API key
   under Settings, API keys, named for example "github thaw release". Use a key
   made for this repository only, so it can be revoked on its own.
2. Set it as the repository secret. `gh` reads the value from stdin, so it
   stays out of the shell history:

   ```sh
   gh secret set ITCH_KEY_JEFFREY_KENT -R jeffreykentjr/thaw
   ```

The workflow exposes the secret to the push step as `BUTLER_API_KEY` and sets
`ITCH_PERSONA: jeffrey-kent` as a literal. Before any upload the kit asks the
itch.io API which account the key belongs to and refuses unless it is the
target's user and the game is in that account's list, then runs
`butler status` as a read-only probe. A key bound to any other account fails
the job there, before anything is uploaded. Each channel is then pushed with
`--userversion X.Y.Z --if-changed`, and `butler status` is read back.

When the secret is not set, the job skips itch.io and the rest of the release
goes ahead.

To update the kit, run `python3 tools/vendor.py itch-kit --game PATH` from a
game-dev checkout and commit the new `vendor/game-dev/itch-kit/` and
`game-dev.lock` together.

### AUR

[`tools/release/aur/thaw-bin/PKGBUILD`](../../tools/release/aur/thaw-bin/PKGBUILD)
installs the release tarball as `/usr/lib/thaw/Thaw` with a `thaw` command, a
menu entry and the icon. Nothing publishes it automatically. For a release,
on an Arch machine:

1. Set `pkgver` to the release version and `pkgrel=1`.
2. In that folder, run `updpkgsums`, then `makepkg --printsrcinfo > .SRCINFO`,
   then `makepkg -si` to build and try it.
3. Push `PKGBUILD` and `.SRCINFO` to `ssh://aur@aur.archlinux.org/thaw-bin.git`
   from an AUR account with an SSH key.

### Local packaging

On Linux or a Mac, with Git LFS art fetched:

```sh
.venv/bin/python tools/release/package_viewer.py build
.venv/bin/python tools/release/package_viewer.py package --version 0.1.0
```

The downloads land in `thaw-viewer/target/desktop/`. With `appimagetool` on
`PATH` (or `--appimagetool PATH`), Linux also gets an AppImage. On Fedora
without the Wayland and ALSA development packages, point `PKG_CONFIG_PATH` at
`.pc` stubs for `wayland-client` and `alsa`.

### Optional: a DOI

Connecting the public repository to Zenodo gives each GitHub release a DOI,
which makes a specific game version citable.

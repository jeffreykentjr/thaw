# Candidate packs in actual input capture

Use `--presentation-pack PATH` on `selfplay.py` to run the normal input route
with a candidate presentation pack. The native viewer consumes a staged pack
file. The browser consumes encoded JSON text and fetches its relative assets
from a private loopback mount. The shared browser bundle is not modified.

For example, with explicitly built simulator, bridge and viewer binaries:

```sh
THAW_SIM_BINARY=/path/to/thaw-sim .venv/bin/python tools/viewer/selfplay.py \
  --renderer native --mission first_supply --pace 12 \
  --viewer-binary /path/to/thaw-viewer --bridge-binary /path/to/thaw-bridge \
  --presentation-pack /path/to/candidate/pack.json \
  --record-video --enable-sound --out /path/to/captures
```

For browser capture, choose `--renderer webgpu` or `--renderer webgl2` and
provide the complete corresponding build through `--web-dist`. Preserve the
actual build records and source identities for all binaries and browser files.
A declared build revision does not establish a new build.

Each run creates its own `presentation-input/`. Staging preserves the original
pack's mappings, scale and contacts; only the effective asset root changes.
Referenced GLBs and external image/buffer dependencies retain their relative
layout. Embedded resources remain supplied by the bound viewer build. The
loader rejects source-root escapes, remote dependency URLs, missing/truncated
files and existing staging output. It bounds the pack to 1 MiB and unique
external asset bytes to 64 MiB. Staged-copy verification reads only the
expected bytes plus one; effective JSON and its browser query have a fixed
6 MiB plus 128-byte bound and must retain their staged digest. Failed partial
staging remains for diagnosis.
The bounded reads use directory descriptors and do not follow asset file or
subdirectory links. Materialize shared assets as regular files before capture.
Contact coordinates must remain finite in the viewer's f32 representation.
The private HTTP mount uses the same bounded descriptor reads, so a changed
staged link is rejected when the asset is requested. Producer start and
completion also require descriptor ownership for every presentation artifact.
Effective native/browser pack paths and the private mount must match the staged
inventory, including reconnect. The producer retains the live launcher arguments
in memory to detect redirected inputs; its JSON report remains an evidence
record rather than a replacement for those live owners.

The capture producer binds both the original and effective packs, every
consumed external asset and its staged copy. It rejects changes between
staging and capture start and before reporting completion. The private HTTP
mount publishes only staged assets; it does not expose unrelated output logs.
Native reconnect uses the same staged pack; browser navigation retains the
same encoded pack text. Without this option, the existing bundled appearance
and input route are retained.

This workflow enables candidate input testing. It does not accept a blockout,
contact, material, camera or sound. Fresh source/integration review, exact-head
green CI, newly bound input sessions and their complete decoded chronology,
whole-frame visual review and listening remain separate gates. The underlying
browser recorder transport repair must pass its own fresh review before runs.
Keep rejected captures and their original source/artifact bindings.

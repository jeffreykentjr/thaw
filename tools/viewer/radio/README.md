# Local radio bank

The owner authorized 16 short phrases in the accepted trailer cast, with at
most two takes per phrase and a hard cap of 5,000 ElevenLabs characters as
part of the richer-worlds plan. `generate.py` uses the lore repository's
capped client and records every call in `docs/play/radio_spend.jsonl`.
One take is the default. A second take requires an explicit phrase selector;
the ledger rejects a third. Existing files are reused, never regenerated on
launch. Raw takes stay under `target/art/radio/`.

Voice IDs and the API key stay in private files. The accepted Fourier,
Kepler, and Margulis voices come from the existing trailer casting file.
Wegener has captions and the ordinary message cue until separately cast.
Dewar's trailer voice is not reassigned to a scientist.

Runtime playback matches the actual delivered payload and sender. It does
not infer a phrase from a standing order, attempted send, or hidden world
state. These are a scientist's claims, not an authoritative report. Every
received claim keeps its text and age even if no voice clip matches.

Generate from the repository root:

```
.venv/bin/python tools/viewer/radio/generate.py
```

This is a paid authoring command. Runtime playback and all materials and
world generation run locally.

The completed batch contains 16 first takes and used 427 characters, including
all calls in the ledger. No second takes or failed generation calls occurred.
Cash spend is not inferred from characters on the grant account. Distribution
terms are recorded in `thaw-viewer/assets/LICENSES.md`.

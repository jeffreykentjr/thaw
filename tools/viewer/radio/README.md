# Local radio bank

The original 16 selectable phrases and six automatic reports use the
approved cast. The owner authorized the additional companion and trailer
recordings on December 15. They share the existing limit of two takes per
phrase and a cap of 5,000 ElevenLabs characters. `generate.py` uses a
capped ElevenLabs client and records every call in `docs/play/radio_spend.jsonl`.
One take is the default. A second take requires an explicit phrase selector;
the ledger rejects a third. Existing files are reused, never regenerated on
launch. Raw takes stay under `target/art/radio/`.

Voice IDs and the API key stay in private files. The accepted Fourier,
Kepler, and Margulis voices come from the casting file.
Wegener has captions and the ordinary message cue until separately cast.
Dewar's trailer voice is not reassigned to a scientist.

Runtime playback matches the actual delivered payload and sender. It does
not infer a phrase from a standing order, attempted send, or hidden world
state. These are a scientist's claims, not an authoritative report. Every
received claim keeps its text and age even if no voice clip matches.

Generate from the repository root:

```
.venv/bin/python tools/viewer/radio/generate.py --lore <dir> --cast <cast.env>
```

`--lore` is the directory holding `trailer/tools/eleven.py`, the capped
client, and `--cast` is a file of `THAW_VOICE_<NAME>=<voice id>` lines. The
`THAW_RADIO_LORE` and `THAW_RADIO_CAST` environment variables can stand in
for either flag.

This is a paid authoring command. Runtime playback and all materials and
world generation run locally.

The original 16 radio takes used 427 characters. On December 15 we
remastered the dry takes, then recorded six automatic reports and six
trailer lines (690 additional grant characters). The shared ledger now
covers 1,117 characters. All were first takes. The cast used Eleven v4.
No cash cost is inferred from the grant. See `thaw-viewer/assets/LICENSES.md`
for distribution terms.

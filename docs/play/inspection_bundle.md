# Assemble the human inspection bundle

The [approved review milestone](review_milestone_and_bevy_020.md) defines the
requested package. `tools/viewer/review_bundle.py` assembles curated material
into an offline HTML directory and an optional ZIP at or below 20 GiB. It
copies inputs instead of linking into build caches. Pending material is
visible; inclusion establishes no acceptance claim.

The local curation JSON is an editing input consumed by the assembler. Its
labels prevent a reviewer from mistaking a historical failure or scripted
replay for a new actual-input recording, or edited audio for live source sound.
It is not a new source registry or replacement for capture producer records.
Keep it, generated results and raw recordings outside build caches. The
prepared workspace is `~/Documents/scratch/thaw-restart-evidence/review-bundle-next`.

## Curate the material

A minimal curation input looks like this:

```json
{
  "title": "Thaw inspection",
  "notes": "Pending engineering reference. Independent review remains open.",
  "sections": [{
    "title": "Supply work",
    "items": [{
      "id": "supply",
      "title": "Supply work chapter",
      "status": "pending",
      "input": "pending",
      "audio": "pending",
      "notes": "Awaiting the new complete actual-input session and contextual listening.",
      "files": []
    }]
  }]
}
```

Use one session item for each of eight unchanged canonical missions on native,
WebGPU and WebGL2, plus First supply with companions on each renderer: 27
items. Each canonical session item must cover both playable cameras in its
complete loading-to-debrief chronology. The two cameras do not double the
session count. Keep aborted and failed attempts alongside the successful
material or in a separately linked audit archive.

When material arrives, replace a pending item's labels and add its files.
Allowed status labels are `current reference`, `experimental`, `known defect`,
`historical failure` and `pending`. Input labels are `actual input`,
`scripted replay`, `reference fixture`, `not applicable` and `pending`. Audio
labels are `live source`, `replay edit`, `silent`, `not applicable` and `pending`.
`current reference` means the selected comparison reference, not an art pass.
An experimental scanner stays experimental even if scoped contact checks pass.
Keep its suit collisions, chest-equipment crossings and incomplete housing
framing identified in one current defect entry.

Each file entry has `source`, a source path relative to the curation input or
absolute; `name`, its local destination name; and `kind`, one of `file`,
`image`, `video` or `audio`. A file-kind directory preserves its entire layout,
including browser assets and native executable permissions. Linked inputs and
special files are refused. Label every supplied video and listening file with
its media kind so `--decode` examines it. A video can request technical checks:

```json
{
  "source": "incoming/native-sizzle.mp4",
  "name": "native-sizzle.mp4",
  "kind": "video",
  "expect": {"size": [1280, 720], "fps": 30, "seconds": 90, "audio": true}
}
```

For stills, `size: [1920, 1080]` checks the supplied full-resolution image;
`size: [900, 506]` checks its 900-pixel comparison. Include current and
experimental pairs with matching inputs, tick, camera and Look, including the
four official full/follow/seat vent/seat camp views, vent mirror, HUD and
equipment. Existing `tools/worlds/showcase.py`, `tools/viewer/capture_pixels.py`
and `tools/viewer/commercial_review.py` provide capture and image checks. The
older showcase and `tools/viewer/promo/build_reel.py` use scripted material and
edited audio. Their results are not new actual-input or live-sound evidence.

Each item may include a plain `command` shown as a reproduction reference and
`external: [{"title": "Complete audit archive", "url": "https://example.org/audit.zip"}]`.
Use clean HTTPS links with no credentials, query strings or fragments. These
links are explicitly labeled outside the archive. The offline package must
contain the selected runnable native and browser references, consumed inputs,
recordings and commands; large full-session and failure audit material can
live separately. Retain the original capture producer bindings and commands
rather than inventing a second provenance registry.

## Cut the review movies

Select real start/end times only after examining the complete decoded new
sessions. Record each source, input mode, renderer, camera, times and audio
origin in the workspace notes. Keep the 90-second sizzle native at 720p30;
keep three roughly one-minute chapters for supply, geothermal emergency and
the living basin. Include work, damage, recovery and delivery, preserving the
failures that explain what a viewer sees.

The existing ffmpeg workflow can cut a source segment while retaining its
recorded audio. For example, substitute an inspected source and interval:

```sh
ffmpeg -nostdin -v error -xerror -threads 2 -ss START -i SOURCE -t DURATION \
  -map 0:v:0 -map 0:a:0 -vf 'scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=30' \
  -c:v libx264 -threads 2 -crf 18 -preset medium -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart SEGMENT.mp4
```

Normalize segments alike, then use the existing concat pattern in
`tools/worlds/showcase.py`. Preserve the selection list and commands. Do not
add old sound effects to establish live source continuity. If replay editing
adds audio, label it `replay edit` and retain separate live-source listening
examples. A decoded audio stream does not prove audibility, synchronization,
contact continuity, a normal-speed listening pass or absence of source gaps.
Run finite owned encoding jobs with the process/start/CPU and terminal closure
observations required by the team workflow.

## Assemble and review

```sh
.venv/bin/python tools/viewer/review_bundle.py /path/to/curation.json \
  --output /path/to/inspection --archive /path/to/inspection.zip --decode
```

Output and archive paths must be new and must not equal or contain each other.
The assembler escapes HTML, copies
regular files, checks supplied still dimensions, counts all copied bytes and
ZIP overhead against the cap, and scans curation and recognized text files
for obvious bearer tokens and credentials, including interpreted curation
strings and HTML entities, and checks the generated index before publication.
It refuses rather than sanitizes
private material. Remove session bearer routes before adding inputs; inspect
all selected files, including opaque archives and binaries, separately.
The text scan is a guard against common accidental leaks, not a general
secret detector. Do not package private host logs.

`--decode` probes and completely decodes each labeled video/audio file with
ffmpeg, including every audio and video stream, and writes a generated local
`media-decode.json`. It checks explicit dimensions, frame rate, duration and
presence of audio where requested. A video label requires an actual video
stream, and an audio label requires an actual audio stream. It does not review
listening or gameplay.
A failed decode prevents publication of that directory and ZIP. For long
sessions, use a finite supervised service and preserve actual process closure.
Review supplied stills, complete delivered movies, live-source contact,
environment and radio in context; use an independent complete decode and
bundle review before owner delivery. Review the extracted ZIP on a separate
path, including local links and runnable reference commands. Browser builds
need a local HTTP server; an offline HTML index alone does not launch a game.

A pending index or ZIP is useful preparation and remains visibly pending.
It does not complete the inspection milestone or authorize public release.

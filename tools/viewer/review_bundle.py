#!/usr/bin/env python3
"""Assemble a curated offline inspection directory and optional bounded ZIP.

Curation is a local editing input, not an acceptance record. Existing capture
producers retain the run identities, consumed inputs and failed attempts.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import quote, urlsplit
import zipfile

LIMIT = 20 * 1024**3
STATUSES = {"pending", "current reference", "experimental", "known defect", "historical failure"}
INPUTS = {"actual input", "scripted replay", "reference fixture", "not applicable", "pending"}
AUDIO = {"live source", "replay edit", "silent", "not applicable", "pending"}
TEXT = {".json", ".jsonl", ".txt", ".log", ".md", ".html", ".js", ".css", ".toml", ".sh", ".ron"}
SECRET = re.compile(r"(?:[?&]token=[^\s&\"'<>]+|Authorization\s*:\s*Bearer\s+\S+|\bAKIA[A-Z0-9]{16}\b)", re.I)
NOTICE = ("Inspection material only. Inclusion does not accept art, contact, sound, "
          "performance or gameplay. Pending items are missing material. Historical failures "
          "remain failures. Actual input and scripted replay have separate labels. "
          "Complete decoding is a technical check; contextual listening and independent "
          "visual review remain required.")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_text(text):
    require(not SECRET.search(text) and not SECRET.search(html.unescape(text)),
            "possible bearer route or credential in shareable text")
    return text


def safe_curation(value):
    """Check interpreted strings, including credentials hidden by JSON escapes."""
    if isinstance(value, str):
        safe_text(value)
    elif isinstance(value, dict):
        for key, child in value.items():
            safe_text(key)
            safe_curation(child)
    elif isinstance(value, list):
        for child in value:
            safe_curation(child)


def local_name(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value)
            and value not in {".", ".."}, f"unsafe local name: {value!r}")
    return value


def source_path(value, base):
    path = Path(value)
    path = path if path.is_absolute() else base / path
    # Reject linked source components, including linked directories.
    require(not any(part.is_symlink() for part in [path, *path.parents]),
            f"linked source is not shareable: {path}")
    require(path.exists(), f"missing source: {path}")
    return path


def run(command, timeout=3600):
    return subprocess.run(command, capture_output=True, text=True, check=True, timeout=timeout)


def decode_media(path, expect=None, kind=None):
    """Decode every video/audio stream. Probing headers alone is insufficient."""
    probe = run(["ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
                 "-show_streams", "-show_format", "-of", "json", str(path)], 60)
    info = json.loads(probe.stdout)
    streams = info.get("streams", [])
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    require(video or audio, f"no media streams: {path}")
    if kind == "video":
        require(video, f"missing video stream: {path}")
    elif kind == "audio":
        require(audio, f"missing audio stream: {path}")
    if expect:
        if "size" in expect:
            require(len(video) == 1 and [video[0]["width"], video[0]["height"]] == expect["size"],
                    f"wrong video dimensions: {path}")
        if "fps" in expect:
            require(len(video) == 1 and Fraction(video[0]["avg_frame_rate"]) == expect["fps"],
                    f"wrong frame rate: {path}")
        if "seconds" in expect:
            require(abs(float(info["format"]["duration"]) - expect["seconds"]) <= .25,
                    f"wrong duration: {path}")
        if expect.get("audio"):
            require(audio, f"missing audio stream: {path}")
    run(["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-threads", "2",
         "-protocol_whitelist", "file,pipe", "-i", str(path), "-map", "0:v?",
         "-map", "0:a?", "-f", "null", "-"])
    return {"file": str(path.name), "complete_decode": True,
            "video_streams": len(video), "audio_streams": len(audio)}


def files_under(source):
    if source.is_file():
        return [(source, Path(source.name))]
    require(source.is_dir(), f"not a regular file or directory: {source}")
    result = []
    for path in sorted(source.rglob("*")):
        require(not path.is_symlink(), f"linked artifact: {path}")
        if path.is_file():
            result.append((path, path.relative_to(source)))
        else:
            require(path.is_dir(), f"special artifact: {path}")
    require(result, f"empty source directory: {source}")
    return result


def render(data, sections, decoded):
    e = html.escape
    nav = " ".join(f'<a href="#section-{n}">{e(section["title"])}</a>'
                   for n, section in enumerate(data["sections"]))
    body = []
    for n, (section, cards) in enumerate(zip(data["sections"], sections)):
        body.append(f'<section id="section-{n}"><h2>{e(section["title"])}</h2>')
        for item, links in cards:
            body.append(f'<article><h3>{e(item["title"])}</h3><p class="label">'
                        f'{e(item["status"])} | {e(item["input"])} | audio: {e(item["audio"])}</p>')
            body.append(f'<p>{e(item["notes"])}</p>')
            for link, name, kind in links:
                href = quote(link, safe="/")
                if kind == "image":
                    body.append(f'<a href="{href}"><img src="{href}" alt="{e(name)}" loading="lazy"></a>')
                elif kind in {"video", "audio"}:
                    body.append(f'<{kind} controls preload="none" src="{href}"></{kind}>')
                body.append(f'<p><a href="{href}">{e(name)}</a></p>')
            for external in item.get("external", []):
                body.append(f'<p>Outside archive: <a href="{e(external["url"], quote=True)}">'
                            f'{e(external["title"])}</a></p>')
            if item.get("command"):
                body.append(f'<details><summary>Reproduction command</summary><pre>{e(item["command"])}</pre></details>')
            body.append('</article>')
        body.append('</section>')
    check = f'{len(decoded)} complete media decodes' if decoded else 'Complete media decoding has not run.'
    return ('<!doctype html><html lang="en"><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(data["title"])}</title><style>'
            'body{font:17px system-ui;max-width:1100px;margin:32px auto;padding:0 20px;'
            'background:#101820;color:#eee;line-height:1.5}a{color:#8fd8ef}nav a{display:inline-block;'
            'margin:6px 18px 6px 0}article{border:1px solid #566474;padding:20px;margin:20px 0}'
            '.label{font-weight:bold;color:#ffd590}img,video{max-width:100%;height:auto}'
            'audio{width:100%}pre{white-space:pre-wrap;overflow-wrap:anywhere}'
            '</style><body>' + f'<h1>{e(data["title"])}</h1><p>{e(NOTICE)}</p>'
            f'<p>{e(data["notes"])}</p><p>{e(check)}</p><nav>{nav}</nav>'
            + ''.join(body) + '</body></html>\n')


def assemble(curation, output, archive=None, decode=False, limit=LIMIT):
    require(0 < limit <= LIMIT, "size limit must be positive and at most 20 GiB")
    require(not output.exists() and not output.is_symlink(), f"output already exists: {output}")
    require(archive is None or (not archive.exists() and not archive.is_symlink()),
            f"archive already exists: {archive}")
    if archive is not None:
        output_path, archive_path = output.resolve(), archive.resolve()
        require(output_path != archive_path and output_path not in archive_path.parents
                and archive_path not in output_path.parents,
                "output and archive paths must not overlap")
    data = json.loads(safe_text(curation.read_text()))
    safe_curation(data)
    require(isinstance(data.get("sections"), list) and data["sections"], "missing sections")
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f'.{output.name}-', dir=output.parent))
    total, ids, sections, decoded = 0, set(), [], []
    archive_stage = None
    try:
        for section in data["sections"]:
            cards = []
            for item in section["items"]:
                ident = local_name(item["id"])
                require(ident not in ids, f"duplicate item: {ident}")
                ids.add(ident)
                require(item["status"] in STATUSES and item["input"] in INPUTS
                        and item["audio"] in AUDIO, f"missing or invalid labels: {ident}")
                entries = item.get("files", [])
                require(item["status"] == "pending" or entries or item.get("external"),
                        f"nonpending item has no material: {ident}")
                require(item["status"] != "pending" or not entries,
                        f"pending item must not present supplied material: {ident}")
                links, destinations, entry_roots = [], set(), set()
                for entry in entries:
                    kind = entry.get("kind", "file")
                    require(kind in {"file", "image", "video", "audio"}, f"invalid kind: {ident}")
                    source = source_path(entry["source"], curation.parent)
                    require(kind == "file" or source.is_file(), "media must be a file")
                    dest = Path("files") / ident / local_name(entry["name"])
                    require(dest not in entry_roots, f"duplicate destination: {ident}")
                    entry_roots.add(dest)
                    for original, relative in files_under(source):
                        target = stage / dest / relative if source.is_dir() else stage / dest
                        require(target not in destinations, f"duplicate destination: {ident}")
                        require(not target.exists(), f"occupied destination: {ident}")
                        destinations.add(target)
                        total += original.stat().st_size
                        require(total <= limit, "inspection inputs exceed archive size cap")
                        if original.suffix.lower() in TEXT:
                            safe_text(original.read_text())
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(original, target)
                    links.append((dest.as_posix(), entry["name"], kind))
                    if source.is_dir():
                        # Runnable web builds can expose their local index directly.
                        if (stage / dest / "index.html").is_file():
                            links.append(((dest / "index.html").as_posix(), 'Open local web build (serve over localhost)', 'file'))
                    if decode and kind in {"video", "audio"}:
                        result = decode_media(stage / dest, entry.get("expect"), kind)
                        result["file"] = dest.as_posix()
                        decoded.append(result)
                    if kind == "image":
                        from PIL import Image
                        with Image.open(stage / dest) as image:
                            image.load()
                            if entry.get("size"):
                                require(list(image.size) == entry["size"], f"wrong still dimensions: {ident}")
                for external in item.get("external", []):
                    url = urlsplit(external["url"])
                    require(url.scheme == "https" and url.netloc and not url.username
                            and not url.password and not url.query and not url.fragment,
                            f"external link must be a clean HTTPS URL: {ident}")
                cards.append((item, links))
            sections.append(cards)
        (stage / "index.html").write_text(safe_text(render(data, sections, decoded)))
        # This generated result is consumed by the reviewer, not committed or used as a CI gate.
        if decode:
            (stage / "media-decode.json").write_text(json.dumps(decoded, indent=2) + '\n')
        total = sum(p.stat().st_size for p in stage.rglob('*') if p.is_file())
        require(total <= limit, "inspection directory exceeds archive size cap")
        if archive:
            archive.parent.mkdir(parents=True, exist_ok=True)
            fd, name = tempfile.mkstemp(prefix=f'.{archive.name}-', dir=archive.parent)
            os.close(fd)
            archive_stage = Path(name)
            # Already-compressed media needs no additional compression or large CPU allocation.
            with zipfile.ZipFile(archive_stage, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as z:
                for path in sorted(stage.rglob('*')):
                    if path.is_file():
                        z.write(path, (Path(output.name) / path.relative_to(stage)).as_posix())
            require(archive_stage.stat().st_size <= limit, "ZIP including headers exceeds archive size cap")
        stage.rename(output)
        if archive_stage:
            archive_stage.rename(archive)
        return {"bytes": total, "items": len(ids), "decoded": len(decoded),
                "pending": sum(item["status"] == "pending" for s in data["sections"] for item in s["items"])}
    finally:
        if stage.exists():
            shutil.rmtree(stage)
        if archive_stage and archive_stage.exists():
            archive_stage.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("curation", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--decode", action="store_true", help="fully decode each supplied video and audio file")
    args = parser.parse_args()
    print(json.dumps(assemble(args.curation, args.output, args.archive, args.decode)))


if __name__ == "__main__":
    main()

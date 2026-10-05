"""Validate capture dimensions and lengths before comparing decoded pixels."""

import argparse
from pathlib import Path
import zlib

import numpy as np
from PIL import Image, PngImagePlugin


def compare_clip(paths, *, width, height, frames, tolerance_px=16, levels=8):
    """Compare complete RGBA clips, counting RGB pixels over the level limit."""
    expected = width * height * 4 * frames
    for path in paths:
        actual = Path(path).stat().st_size
        if actual != expected:
            raise ValueError(
                f"{path}: {actual} bytes, expected {expected} bytes "
                f"({frames} frames at {width}x{height} RGBA)"
            )
    # Read one frame at a time so a 15-second clip need not fit in memory.
    counts = []
    frame_bytes = width * height * 4
    with Path(paths[0]).open("rb") as left, Path(paths[1]).open("rb") as right:
        for _ in range(frames):
            a = np.frombuffer(left.read(frame_bytes), dtype=np.uint8).reshape(-1, 4)
            b = np.frombuffer(right.read(frame_bytes), dtype=np.uint8).reshape(-1, 4)
            delta = np.abs(a[:, :3].astype(np.int16) - b[:, :3].astype(np.int16))
            counts.append(int(np.count_nonzero(np.any(delta > levels, axis=1))))
    bad = [i for i, count in enumerate(counts) if count > tolerance_px]
    print(
        f"{Path(paths[0]).stem}: {frames} frames, {len(bad)} differ by more than "
        f"{tolerance_px} px of over {levels} levels {bad[:20]} "
        f"(max {max(counts)} px, {counts.count(0)} within level tolerance)"
    )
    return not bad


def validate_png_raster(image, path):
    """Check complete raster data using Pillow's parsed PNG layout and reader."""
    # Pillow's zip decoder reports success at zlib EOF even when rows remain
    # unwritten. Its parsed raw mode retains the bit depth, including packed
    # palette/grayscale samples and 16-bit channels.
    depth, color_type = next(
        layout for layout, (_, rawmode) in PngImagePlugin._MODES.items()
        if rawmode == image.tile[0][3]
    )
    bits = depth * {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    passes = (
        ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
         (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
        if image.info.get("interlace") else ((0, 0, 1, 1),)
    )
    expected = 0
    for x, y, dx, dy in passes:
        width = max(0, (image.width - x + dx - 1) // dx)
        height = max(0, (image.height - y + dy - 1) // dy)
        if width and height:
            expected += height * (1 + (width * bits + 7) // 8)

    image.load_prepare()
    decoder = zlib.decompressobj()
    actual = 0
    try:
        while compressed := image.load_read(65536):
            # PNG permits unused IDAT bytes after zlib EOF:
            # https://www.w3.org/TR/png-3/#11IDAT
            while compressed and not decoder.eof:
                # One excess byte is enough to reject an oversized raster.
                actual += len(decoder.decompress(compressed, min(65536, expected - actual + 1)))
                if actual > expected:
                    raise ValueError(f"{path}: PNG raster exceeds the expected {expected} bytes")
                compressed = decoder.unconsumed_tail
    except zlib.error as error:
        raise ValueError(f"{path}: invalid PNG raster: {error}") from error
    if actual != expected or not decoder.eof:
        raise ValueError(
            f"{path}: incomplete PNG raster ({actual} bytes, expected {expected}; "
            f"zlib EOF {'present' if decoder.eof else 'missing'})"
        )


def png_pixels(path, *, width, height):
    """Decode a single PNG of the requested size to canonical RGBA pixels."""
    with Image.open(path) as image:
        if image.format != "PNG":
            raise ValueError(f"{path}: expected PNG, got {image.format}")
        if image.size != (width, height):
            raise ValueError(f"{path}: {image.width}x{image.height}, expected {width}x{height}")
        if image.n_frames != 1:
            raise ValueError(f"{path}: {image.n_frames} frames, expected one still")
        validate_png_raster(image, path)
    # Reopen after consuming IDAT with the reader; Pillow initializes its
    # decoder and handles filters, palette, bit depths and interlace normally.
    with Image.open(path) as image:
        return np.array(image.convert("RGBA"))


def compare_stills(paths, *, width, height, tolerance_bytes=16):
    """Keep the still gate's allowance in differing channel bytes, without filters."""
    shots = [png_pixels(path, width=width, height=height) for path in paths]
    worst = max(int(np.count_nonzero(shot != shots[0])) for shot in shots)
    same = worst <= tolerance_bytes
    print(
        f"{Path(paths[0]).stem}: {len(shots)} stills, up to {worst} bytes differ "
        f"-> {'ok' if same else 'DIFFER'}"
    )
    return same


def positive(value):
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return parsed


def nonnegative(value):
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be nonnegative")
    return parsed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="kind", required=True)
    clip = subparsers.add_parser("clip", help="compare two complete raw RGBA clips")
    clip.add_argument("paths", nargs=2, type=Path)
    clip.add_argument("--frames", required=True, type=positive)
    clip.add_argument("--tolerance-px", type=nonnegative, default=16)
    clip.add_argument("--level-tolerance", type=nonnegative, default=8)
    still = subparsers.add_parser("still", help="compare decoded PNG stills")
    still.add_argument("paths", nargs="+", type=Path)
    still.add_argument("--tolerance-bytes", type=nonnegative, default=16)
    for command in (clip, still):
        command.add_argument("--width", required=True, type=positive)
        command.add_argument("--height", required=True, type=positive)
    args = parser.parse_args(argv)
    if args.kind == "still" and len(args.paths) < 2:
        parser.error("still requires at least two PNGs")
    try:
        if args.kind == "clip":
            ok = compare_clip(
                args.paths, width=args.width, height=args.height, frames=args.frames,
                tolerance_px=args.tolerance_px, levels=args.level_tolerance,
            )
        else:
            ok = compare_stills(
                args.paths, width=args.width, height=args.height,
                tolerance_bytes=args.tolerance_bytes,
            )
    except (OSError, ValueError) as error:
        print(f"CAPTURE_FAIL: {error}")
        return 1
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

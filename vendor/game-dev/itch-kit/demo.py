#!/usr/bin/env python3
"""Run itch-release preflight on a throwaway world: fake personas, a fake itch API and a fake butler.

    python3 capabilities/itch-kit/demo.py              # passes all eight checks (exit 0)
    python3 capabilities/itch-kit/demo.py --negative   # the build carries a forbidden name (exit 1)

Nothing here reads the real ~/.config/itch or reaches the network.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "fixtures"))
from fake_itch import FORBIDDEN, World, make_zip  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=__doc__.split("\n\n", 1)[1])
    parser.add_argument("--negative", action="store_true", help="plant a forbid-list entry in the build")
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory() as temporary, World(Path(temporary)) as world:
        if args.negative:
            make_zip(world.game / "dist" / "pen-game-1.2.3-html5.zip",
                     {"index.html": "<title>Pen Game</title>", "credits.txt": f"made by {FORBIDDEN}"})
        done = world.run("preflight")
        sys.stdout.write(done.stdout.replace(temporary, "$DEMO"))
        sys.stderr.write(done.stderr.replace(temporary, "$DEMO"))
        return done.returncode


if __name__ == "__main__":
    sys.exit(main())

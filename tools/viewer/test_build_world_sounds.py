"""Offline checks of the field-recording recipe: sources, credits and joins."""
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_world_sounds as world

BOOK = json.loads((world.HERE / "world_sounds.json").read_text())
VIEWER = world.HERE.parents[1] / "thaw-viewer"


class WorldSoundsTest(unittest.TestCase):
    def test_every_recording_is_free_to_use_and_used(self):
        used = {layer["source"] for sound in BOOK["sounds"].values() for layer in sound["layers"]}
        self.assertEqual(used, set(BOOK["sources"]))
        for key, source in BOOK["sources"].items():
            self.assertIn(source["license"], {"CC0 1.0", "CC BY 3.0", "CC BY 4.0", "public domain"}, key)

    def test_the_licenses_and_the_game_name_who_must_be_named(self):
        licenses = (VIEWER / "assets" / "LICENSES.md").read_text()
        for row in world.license_rows(BOOK).splitlines():
            self.assertIn(row, licenses)
        credits = (VIEWER / "src" / "audio" / "music.rs").read_text()
        for source in BOOK["sources"].values():
            self.assertIn(source["author"], credits)

    def test_a_loop_closes_on_itself(self):
        t = np.arange(4 * world.RATE) / world.RATE
        y = world.loop(np.sin(2 * np.pi * 50 * t), world.RATE)
        self.assertEqual(len(y), 3 * world.RATE)
        self.assertLess(abs(y[0] - y[-1]), 0.02)

    def test_layers_land_at_their_offsets(self):
        y = world.mix([(0, np.ones(10)), (0.001, np.ones(10))])
        self.assertEqual(len(y), 54)
        self.assertEqual(y[44], 1)

    def test_a_patch_covers_only_its_stretch(self):
        y = np.concatenate([np.zeros(world.RATE), np.ones(world.RATE)])
        out = world.patch(y, 0.2, 0.8, 1.2, edge=0.15)
        self.assertEqual(out[world.RATE // 2], 1)
        np.testing.assert_array_equal(out[:world.RATE // 5], 0)
        np.testing.assert_array_equal(out[world.RATE * 4 // 5:], y[world.RATE * 4 // 5:])


if __name__ == "__main__":
    unittest.main()

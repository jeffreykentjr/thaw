"""Offline checks of the music edit: joins, fades, leveling and the tables."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_score as score


class ScoreTest(unittest.TestCase):
    def test_a_join_keeps_level_and_length(self):
        noise = np.random.default_rng(1).normal(0, 0.1, (40 * score.RATE, 2))
        x = score.join(noise, ((0, 12), (20, 32)), crossfade=4)
        self.assertEqual(len(x), 20 * score.RATE)
        seam = np.sqrt(np.mean(x[8 * score.RATE:12 * score.RATE] ** 2))
        self.assertAlmostEqual(seam, 0.1, delta=0.005)

    def test_fades_start_and_end_in_silence(self):
        x = score.fade(np.ones((4 * score.RATE, 2)), 0.5, 1)
        self.assertEqual(x[0, 0], 0)
        self.assertLess(x[-1, 0], 1e-6)
        self.assertEqual(x[2 * score.RATE, 0], 1)

    def test_leveling_lifts_a_quiet_opening_only(self):
        x = np.random.default_rng(2).normal(0, 0.1, (60 * score.RATE, 2))
        x[:20 * score.RATE] *= 0.1
        y = score.level(x, 0.5)
        lift = lambda a, b: 20 * np.log10(np.std(y[a * score.RATE:b * score.RATE]) / np.std(x[a * score.RATE:b * score.RATE]))
        self.assertAlmostEqual(lift(2, 14), 9, delta=0.6)
        self.assertLess(lift(30, 55), 0.1)

    def test_the_table_is_what_ships(self):
        names = [p.name for p in score.PIECES]
        self.assertEqual(len(names), len(set(names)))
        rust = (score.VIEWER / "src" / "audio" / "score.rs").read_text()
        self.assertEqual(rust, score.rust(score.PIECES))
        licenses = (score.VIEWER / "assets" / "LICENSES.md").read_text()
        for row in score.license_rows(score.PIECES).splitlines():
            self.assertIn(row, licenses)
        for piece in score.PIECES:
            self.assertTrue((score.VIEWER / "assets" / "music" / f"{piece.name}.ogg").exists())


if __name__ == "__main__":
    unittest.main()

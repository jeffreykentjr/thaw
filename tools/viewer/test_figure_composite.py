"""Offline tests for tools/viewer/figure_composite.py."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_composite  # noqa: E402


class ComposeTest(unittest.TestCase):
    def test_two_hd_panels_give_the_iclr_size_with_a_white_gap(self) -> None:
        left = Image.new('RGB', (1920, 1080), (200, 0, 0))
        right = Image.new('RGB', (1920, 1080), (0, 0, 200))
        out = figure_composite.compose([left, right], 450, 12)
        self.assertEqual(out.size, (1612, 450))
        self.assertEqual(out.getpixel((805, 200)), (255, 255, 255))
        self.assertEqual(out.getpixel((400, 200)), (200, 0, 0))
        self.assertEqual(out.getpixel((1200, 200)), (0, 0, 200))

    def test_crop_applies_before_resize(self) -> None:
        image = Image.new('RGB', (100, 100), (0, 0, 0))
        image.paste((0, 255, 0), (0, 0, 50, 100))
        out = figure_composite.compose([image], 50, 0, [(0, 0, 50, 100)])
        self.assertEqual(out.size, (25, 50))
        self.assertEqual(out.getpixel((12, 25)), (0, 255, 0))

    def test_cli_output_is_byte_stable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new('RGB', (64, 36), (10, 20, 30)).save(root / 'a.png')
            Image.new('RGB', (64, 36), (30, 20, 10)).save(root / 'b.png')
            for name in ('x.png', 'y.png'):
                figure_composite.main([str(root / name), str(root / 'a.png'), str(root / 'b.png'),
                                       '--panel-height', '18', '--gap', '2'])
            self.assertEqual((root / 'x.png').read_bytes(), (root / 'y.png').read_bytes())
            with Image.open(root / 'x.png') as out:
                self.assertEqual(out.size, (66, 18))

    def test_bad_crop_box_is_rejected(self) -> None:
        with self.assertRaises(Exception):
            figure_composite.parse_box('10,10,5,20')


if __name__ == '__main__':
    unittest.main()

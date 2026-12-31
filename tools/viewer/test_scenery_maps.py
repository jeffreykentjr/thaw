"""The scenery check's maps are the game's own and up to date."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import scenery_maps  # noqa: E402

FIXTURE = scenery_maps.ROOT / "thaw-viewer/tests/art_fixtures/scenery_maps.json"


class SceneryMaps(unittest.TestCase):
    def test_the_file_the_viewer_reads_is_current(self) -> None:
        self.assertEqual(json.loads(FIXTURE.read_text()), scenery_maps.maps())

    def test_every_map_has_a_station_and_its_routes_join_its_zones(self) -> None:
        for item in scenery_maps.maps():
            with self.subTest(item["name"]):
                zones = item["map"]["zones"]
                self.assertEqual(sum(zone["is_outpost"] for zone in zones), 1)
                places = [[zone["x"], zone["y"]] for zone in zones]
                for route in item["map"]["routes"]:
                    self.assertIn(route["a"], places)
                    self.assertIn(route["b"], places)


if __name__ == "__main__":
    unittest.main()

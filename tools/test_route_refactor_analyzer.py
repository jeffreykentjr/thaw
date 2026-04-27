"""Route-refactor analyzer tests.

Verifies that config_feasibility and feasibility_functions correctly model
the point-zones graph topology (route length = center-to-center distance,
route terrain, no zone radius).

Originally written against episodes/route_minimal.toml and
episodes/route_standard.toml. Those configs were retired alongside the
overlap-zone validator (they were design-time fixtures specifically for
this test). Tests now run against episodes/route_phased.toml -- the
remaining always-feasible point-zones config -- with property-based
assertions instead of coordinate-hardcoded ones, so the file works
regardless of incremental tuning of route_phased's geometry.
"""

import math
import unittest
from pathlib import Path

import config_feasibility as cf
import feasibility_functions as ff


EPISODE_PATH = (
    Path(__file__).parent.parent / "episodes" / "route_phased.toml"
)


class RoutePhasedAnalyzerTest(unittest.TestCase):
    """Generic point-zones invariants on the route_phased episode."""

    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(EPISODE_PATH)
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)

    def test_zones_are_distinct(self):
        """Distinct-position validator's invariant: no two zones overlap."""
        zones = list(self.episode.zones.values())
        for i, za in enumerate(zones):
            for zb in zones[i + 1:]:
                d = math.hypot(
                    za.position.x - zb.position.x,
                    za.position.y - zb.position.y,
                )
                self.assertGreater(
                    d, 1.0,
                    f"zones {za.zone_id} and {zb.zone_id} too close ({d:.2f})",
                )

    def test_all_routes_have_positive_length(self):
        for r in self.episode.routes:
            self.assertGreater(
                r.length, 0.0, f"route {r.route_id} has zero length",
            )

    def test_route_length_equals_euclidean_center_distance(self):
        """Point-zones invariant: route.length == distance(zone_a, zone_b)."""
        zones = self.episode.zones
        for r in self.episode.routes:
            za = zones[r.zone_a].position
            zb = zones[r.zone_b].position
            expected = math.hypot(za.x - zb.x, za.y - zb.y)
            self.assertAlmostEqual(
                r.length, expected, places=4,
                msg=(
                    f"route {r.route_id} ({r.zone_a}->{r.zone_b}): "
                    f"length {r.length:.4f} != euclidean {expected:.4f}"
                ),
            )

    def test_outpost_zone_distance_is_zero(self):
        outpost = self.episode.outpost_zone_id
        d = cf.shortest_path_distance(self.episode, outpost, 0, self.resolved)
        self.assertAlmostEqual(d, 0.0)

    def test_shortest_path_picks_direct_route_when_present(self):
        """If zone X is connected to outpost by a direct route, the shortest
        path's physical length equals that route's length (not a multi-hop
        sum, which would be larger by triangle inequality)."""
        outpost = self.episode.outpost_zone_id
        direct_routes = [
            r for r in self.episode.routes
            if (r.zone_a == outpost or r.zone_b == outpost)
            and r.initial_traversable
        ]
        self.assertGreater(
            len(direct_routes), 0,
            "test setup expected at least one direct route from outpost",
        )
        for r in direct_routes:
            target = r.zone_b if r.zone_a == outpost else r.zone_a
            d = cf.shortest_path_distance(self.episode, target, 0, self.resolved)
            self.assertIsNotNone(d, f"no path to zone {target}")
            self.assertLessEqual(
                d, r.length + 1e-3,
                msg=(
                    f"shortest path to zone {target} ({d:.2f}) longer than "
                    f"direct route {r.route_id} ({r.length:.2f})"
                ),
            )

    def test_triangle_inequality_holds_on_shortest_paths(self):
        """Under physical-length-return Dijkstra the shortest path between any
        two zones is <= any one direct edge between them. Verify by spot
        check on a few zone pairs that have direct edges available."""
        zones = list(self.episode.zones.keys())
        for r in self.episode.routes:
            if not r.initial_traversable:
                continue
            # Distance from one endpoint to the other can't exceed the
            # direct edge's length.
            for zid in zones:
                d_a = cf.shortest_path_distance(
                    self.episode, r.zone_a, 0, self.resolved,
                )
                d_b = cf.shortest_path_distance(
                    self.episode, r.zone_b, 0, self.resolved,
                )
                if d_a is None or d_b is None:
                    continue
                # |d_a - d_b| should be <= r.length (triangle inequality).
                self.assertLessEqual(
                    abs(d_a - d_b), r.length + 1e-3,
                    msg=(
                        f"|d({r.zone_a}) - d({r.zone_b})| = {abs(d_a - d_b):.2f} "
                        f"exceeds direct route length {r.length:.2f}"
                    ),
                )
                break  # spot-check is enough

    def test_verdict_is_feasible(self):
        report = cf.analyze_episode(self.episode)
        self.assertEqual(report.verdict, "feasible", msg=report.failures)


class RoutePhasedTerrainTest(unittest.TestCase):
    """worst_case_terrain_cost considers route terrain, not just zone terrain."""

    @classmethod
    def setUpClass(cls):
        cls.episode = cf.load_episode(EPISODE_PATH)
        cls.resolved, _ = cf.resolve_deterministic_disasters(cls.episode)

    def test_frozen_path_terrain_is_1x(self):
        """Every route in route_phased starts as frozen (multiplier 1.0)."""
        # Pick any zone reachable from outpost as the target.
        outpost = self.episode.outpost_zone_id
        target = next(
            zid for zid in self.episode.zones
            if zid != outpost
            and cf.shortest_path_distance(self.episode, zid, 0, self.resolved) is not None
        )
        mult = ff.worst_case_terrain_cost(
            self.episode, target, 0, self.resolved,
        )
        self.assertAlmostEqual(mult, 1.0, places=6)


if __name__ == "__main__":
    unittest.main()

"""Offline tests for the body check's reading of the viewer's log."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import body_check  # noqa: E402


def frame(tick, *hits, **over):
    return {'tick': tick, 'bodies': [{}], 'ground': True, 'unread': [],
            'hits': [dict(a=a, b=b, depth=d, span=s) for a, b, d, s in hits], **over}


class BodyCheck(unittest.TestCase):
    def test_a_stretch_is_one_overlap_with_its_worst_moment(self):
        found = body_check.overlaps([
            frame(10, ('grazer 1', 'grazer 2', 0.6, 0.1)),
            frame(13, ('grazer 1', 'grazer 2', 4.0, 0.3)),
            frame(16, ('grazer 1', 'grazer 2', 0.2, 0.0)),
            frame(19),
            frame(22, ('grazer 1', 'grazer 2', 2.0, 0.0))])
        self.assertEqual([(o.first, o.last, o.looks, o.depth, o.deepest_at, o.span) for o in found],
                         [(10, 16, 3, 4.0, 13, 0.3), (22, 22, 1, 2.0, 22, 0.0)])

    def test_a_hidden_overlap_still_counts_and_a_touch_does_not(self):
        found = body_check.overlaps([
            frame(1, ('grazer 1', 'crystal 3,4', 1.0, 0.0), ('scientist 0', 'ground', 0.4, 0.2))])
        self.assertEqual([o.a for o in found], ['grazer 1'])

    def test_two_parts_of_one_thing_are_one_pair(self):
        found = body_check.overlaps([
            frame(1, ('grazer 1', 'plant', 1.0, 0.2), ('grazer 1', 'plant', 3.0, 0.1))])
        self.assertEqual([(o.depth, o.span, o.looks) for o in found], [(3.0, 0.2, 1)])

    def test_a_log_that_missed_something_is_not_a_pass(self):
        self.assertTrue(body_check.problems([]))
        self.assertTrue(body_check.problems([frame(1, unread=['grazer 4'])]))
        self.assertTrue(body_check.problems([frame(1, ground=False)]))
        self.assertTrue(body_check.problems([frame(1, bodies=[])]))
        self.assertEqual(body_check.problems([frame(1)]), [])

    def test_the_first_hunt_is_found_past_the_other_lines(self):
        def view(tick, state):
            return json.dumps({'type': 'view', 'tick': tick,
                               'obs': {'visible_fauna': [{'behavior_state': state}]}})
        lines = [json.dumps({'type': 'hello'}), view(5, 'alert'), view(6, 'hunting')]
        self.assertEqual(body_check.first_hunt(body_check.views(lines)), 6)
        self.assertIsNone(body_check.first_hunt([]))


if __name__ == '__main__':
    unittest.main()

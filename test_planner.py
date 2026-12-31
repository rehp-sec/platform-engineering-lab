import unittest
from itertools import permutations

from planner import plan


def node(asset, domain="a", **extra):
    return dict({"asset": asset, "domain": domain, "os": "linux", "ready": True}, **extra)


class PlannerTest(unittest.TestCase):
    def test_order_invariance(self):
        for rows in permutations([node("b"), node("a"), node("c", "b", os="windows")]):
            self.assertEqual(plan(rows)["waves"], [["a", "c"], ["b"]])

    def test_capacity(self):
        self.assertEqual(plan([node("a"), node("b", "b")], 1)["waves"], [["a"], ["b"]])

    def test_collision_holds_both_records(self):
        self.assertEqual(plan([node("a"), node(" A ", "b")]),
                         {"held": {"a": "duplicate identity"}, "waves": []})

    def test_unknowns(self):
        rows = [node("a", ready=1), node("b", " "), node("c", os="other")]
        self.assertEqual(set(plan(rows)["held"]), {"a", "b", "c"})

    def test_unidentifiable_record_stops_plan(self):
        with self.assertRaises(ValueError):
            plan([node("good"), {}])

    def test_bad_capacity(self):
        for value in (0, False, -1, 1.5):
            with self.assertRaises(ValueError):
                plan([], value)

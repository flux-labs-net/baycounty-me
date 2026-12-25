import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guard_shrink import count, verdict  # noqa: E402


class GuardShrinkTest(unittest.TestCase):
    def test_count(self):
        self.assertEqual(count([1, 2, 3]), 3)
        self.assertEqual(count({'place_id': 'fl-bay', 'zones': [1] * 36}), 36)
        self.assertEqual(count({'zones': []}), 0)
        self.assertEqual(count({'a': {'rows': [1, 2]}, 'b': {'rows': [3]}}), 3)
        self.assertIsNone(count({'fetched': 'x'}))

    def test_empty_is_held_back(self):  # the 2026-12-08 school zones case
        self.assertIn('empty', verdict(36, 0))

    def test_big_drop_is_held_back(self):
        self.assertIn('shrank', verdict(100, 40))

    def test_normal_changes_pass(self):
        self.assertIsNone(verdict(100, 60))
        self.assertIsNone(verdict(100, 130))
        self.assertIsNone(verdict(2, 1))   # tiny files only trip on empty
        self.assertIsNone(verdict(0, 0))
        self.assertIsNone(verdict(None, 5))


if __name__ == '__main__':
    unittest.main()

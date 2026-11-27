import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
from calc.arrays import shuffle


class ShuffleTests(unittest.TestCase):
    def test_composition_and_seed(self):
        for original in ([], [1], [2, 2, 2], [2, 2, -1, 5], list(range(20))):
            with self.subTest(original=original):
                first, second = original[:], original[:]
                self.assertIsNone(shuffle(first, seed=1))
                shuffle(second, seed=1)
                self.assertEqual(first, second)
                self.assertEqual(sorted(first), sorted(original))

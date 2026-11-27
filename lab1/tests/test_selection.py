import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
from calc.selection import statistic


class StatisticTests(unittest.TestCase):
    def test_all_ranks(self):
        for original in ([12, 71, 35, 80, 61, 50, 87, 11, 20], [5, 2, 2, 9], [1], [-3, -2, 0], [3, 2, 1], [4, 4, 4]):
            for k in range(1, len(original) + 1):
                for seed in (0, 1, 42):
                    with self.subTest(original=original, k=k, seed=seed):
                        values = list(original)
                        self.assertEqual(statistic(values, k, seed), sorted(original)[k - 1])
                        self.assertEqual(sorted(values), sorted(original))

    def test_invalid_ranks(self):
        for values, k in (([], 1), ([1], 0), ([1], -1), ([1], 2), ([1], 1.5), ([1], True)):
            with self.subTest(values=values, k=k), self.assertRaises(ValueError):
                statistic(values, k)

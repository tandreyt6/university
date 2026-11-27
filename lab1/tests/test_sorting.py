import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import unittest
from modules.sort import Module


class SortingTests(unittest.TestCase):
    def test_methods(self):
        module = Module(argparse.ArgumentParser())
        args = argparse.Namespace(minimum=None, maximum=None)
        for name, method in module.METHODS.items():
            for original in ([1], [2, 2, -1, 5], [-2, 0, 3], [3, 0, -2], [4, 4, 4]):
                for descending in (False, True):
                    with self.subTest(name=name, values=original, descending=descending):
                        values = list(original)
                        result = method(values, descending)
                        self.assertIsNone(result)
                        self.assertEqual(values, sorted(original, reverse=descending))

    def test_counting_with_custom_bounds(self):
        method = Module(argparse.ArgumentParser())._counting
        args = argparse.Namespace(minimum=-3, maximum=5)
        values = [5, -3, 0, -3]
        method(values, False, args)
        self.assertEqual(values, [-3, -3, 0, 5])
        with self.assertRaises(ValueError):
            method([6], False, args)

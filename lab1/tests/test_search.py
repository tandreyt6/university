import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import unittest
from modules.search import Module


class SearchTests(unittest.TestCase):
    def test_search(self):
        search = Module(argparse.ArgumentParser())._search
        values = [-2, 0, 0, 5]
        for target in (-2, 0, 5):
            index = search(values, target)
            self.assertIsNotNone(index)
            self.assertEqual(values[index], target)
        self.assertIsNone(search(values, 3))

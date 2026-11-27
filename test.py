import argparse
import io
import math
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent / "lab1"))

import AbsClass
import arrays_io
import benchmark
import loader
import mathtool
from calc.arrays import shuffle
from calc.selection import statistic
from calc.sorting import heap, merge, quick
from modules.fill import Module as FillModule
from modules.integrate import Module as IntegrateModule
from modules.search import Module as SearchModule
from modules.select import Module as SelectModule
from modules.series import Module as SeriesModule
from modules.shuffle import Module as ShuffleModule
from modules.solve import Module as SolveModule
from modules.sort import Module as SortModule
from modules.stats import Module as StatsModule


class TestAbsClass(unittest.TestCase):
    def test_init_raises_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            AbsClass.Module(argparse.ArgumentParser())

    def test_methods_raise_not_implemented(self):
        instance = object.__new__(AbsClass.Module)
        with self.assertRaises(NotImplementedError):
            instance.register()
        with self.assertRaises(NotImplementedError):
            instance.run(SimpleNamespace())


class TestArraysIO(unittest.TestCase):
    def test_check_count_valid(self):
        arrays_io.check_count(1)
        arrays_io.check_count(arrays_io.MAX_COUNT)

    def test_check_count_invalid(self):
        for bad in (0, -5, arrays_io.MAX_COUNT + 1):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                arrays_io.check_count(bad)

    def test_check_values_valid(self):
        arrays_io.check_values([arrays_io.MIN_VALUE, 0, arrays_io.MAX_VALUE])

    def test_check_values_invalid(self):
        for bad in ([], [arrays_io.MIN_VALUE - 1], [arrays_io.MAX_VALUE + 1]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                arrays_io.check_values(bad)

    def test_read_values_from_file(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8-sig") as tmp:
            tmp.write("10, -5 0\n42")
            path = tmp.name
        try:
            self.assertEqual(arrays_io.read_values(path), [10, -5, 0, 42])
        finally:
            os.remove(path)

    def test_read_values_invalid_content(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write("1 abc 3")
            path = tmp.name
        try:
            with self.assertRaises(ValueError):
                arrays_io.read_values(path)
        finally:
            os.remove(path)

    def test_read_values_missing_file(self):
        with self.assertRaises(OSError):
            arrays_io.read_values("missing_file_xyz_123.txt")

    def test_read_values_from_stdin(self):
        with patch("builtins.input", side_effect=["1 2", "3, 4", ""]), redirect_stderr(io.StringIO()):
            self.assertEqual(arrays_io.read_values(None), [1, 2, 3, 4])

    def test_read_values_from_stdin_eof(self):
        with patch("builtins.input", side_effect=["7 8", EOFError]), redirect_stderr(io.StringIO()):
            self.assertEqual(arrays_io.read_values(None), [7, 8])

    def test_write_values_to_file_and_stdout(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            path = tmp.name
        try:
            with redirect_stdout(io.StringIO()):
                arrays_io.write_values([1, 2, 3], path)
            self.assertEqual(Path(path).read_text(encoding="utf-8"), "1 2 3\n")
        finally:
            os.remove(path)

        out = io.StringIO()
        with redirect_stdout(out):
            arrays_io.write_values([4, 5], None)
        self.assertEqual(out.getvalue().strip(), "4 5")


class TestLoader(unittest.TestCase):
    def test_load_valid_module(self):
        path = str(Path(__file__).parent / "lab1" / "modules" / "search.py")
        cls = loader.load_file(path)
        self.assertTrue(issubclass(cls, AbsClass.Module))

    def test_load_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            loader.load_file("nonexistent_module_12345.py")


class TestCalcAlgorithms(unittest.TestCase):
    def test_shuffle(self):
        for original in ([], [1], [2, 2, -1, 5], list(range(20))):
            with self.subTest(original=original):
                a, b = original[:], original[:]
                self.assertIsNone(shuffle(a, seed=42))
                shuffle(b, seed=42)
                self.assertEqual(a, b)
                self.assertEqual(sorted(a), sorted(original))

    def test_statistic_all_ranks(self):
        for original in ([12, 71, 35, 80, 61], [5, 2, 2, 9], [1], [-3, -2, 0]):
            for k in range(1, len(original) + 1):
                with self.subTest(original=original, k=k):
                    values = list(original)
                    self.assertEqual(statistic(values, k, seed=1), sorted(original)[k - 1])
                    self.assertEqual(sorted(values), sorted(original))

    def test_statistic_invalid(self):
        for values, k in (([], 1), ([1], 0), ([1], -1), ([1], 2), ([1], 1.5), ([1], True)):
            with self.subTest(values=values, k=k), self.assertRaises(ValueError):
                statistic(values, k)

    def test_calc_sorting_methods(self):
        for func in (quick, merge, heap):
            for original in ([], [1], [2, 2, -1, 5], [5, 4, 3, 2, 1], [1, 2, 3, 4]):
                for desc in (False, True):
                    with self.subTest(func=func.__name__, original=original, desc=desc):
                        values = list(original)
                        func(values, desc)
                        self.assertEqual(values, sorted(original, reverse=desc))


class TestFillModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = FillModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-c", "5", "--min", "-10", "--max", "10", "--seed", "3"])
        self.assertEqual((args.count, args.min, args.max, args.seed), (5, -10, 10, 3))

    def test_fill_bounds_and_seed(self):
        v1 = self.module._fill(10, low=-5, high=5, seed=99)
        v2 = self.module._fill(10, low=-5, high=5, seed=99)
        self.assertEqual(len(v1), 10)
        self.assertEqual(v1, v2)
        self.assertTrue(all(-5 <= x <= 5 for x in v1))

    def test_run_success(self):
        args = SimpleNamespace(count=3, min=1, max=5, seed=1, output=None)
        out = io.StringIO()
        with redirect_stdout(out):
            code = self.module.run(args)
        self.assertEqual(code, 0)
        nums = [int(x) for x in out.getvalue().split()]
        self.assertEqual(len(nums), 3)

    def test_run_invalid_cases(self):
        bad_cases = [
            SimpleNamespace(count=0, min=0, max=10, seed=1, output=None),
            SimpleNamespace(count=5, min=10, max=5, seed=1, output=None),
            SimpleNamespace(count=5, min=arrays_io.MIN_VALUE - 1, max=5, seed=1, output=None),
            SimpleNamespace(count=5, min=0, max=arrays_io.MAX_VALUE + 1, seed=1, output=None),
        ]
        for args in bad_cases:
            with self.subTest(args=args), redirect_stderr(io.StringIO()):
                self.assertEqual(self.module.run(args), 1)


class TestIntegrateModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = IntegrateModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["--func", "ratio", "--from", "0", "--to", "5", "--steps", "100"])
        self.assertEqual((args.func, args.start, args.end, args.steps), ("ratio", 0.0, 5.0, 100))

    def test_elementary_functions_and_solve(self):
        self.assertEqual(self.module._ratio(1), 0.5)
        self.assertEqual(self.module._root(0), 1.0)
        self.assertEqual(self.module._da(1), 1)
        self.assertAlmostEqual(self.module._solve(lambda x: x, 0, 2, 1000), 2.0, places=2)

    def test_run_valid_functions(self):
        valid_cases = [
            SimpleNamespace(func="ratio", start=0.0, end=20.0, steps=100),
            SimpleNamespace(func="root", start=-4.0, end=4.0, steps=100),
            SimpleNamespace(func="da", start=0.0, end=1.0, steps=100),
        ]
        for args in valid_cases:
            with self.subTest(func=args.func), redirect_stdout(io.StringIO()):
                self.assertEqual(self.module.run(args), 0)

    def test_run_invalid_cases(self):
        bad_cases = [
            SimpleNamespace(func="ratio", start=float("nan"), end=1.0, steps=10),
            SimpleNamespace(func="ratio", start=1.0, end=float("inf"), steps=10),
            SimpleNamespace(func="ratio", start=5.0, end=5.0, steps=10),
            SimpleNamespace(func="ratio", start=5.0, end=1.0, steps=10),
            SimpleNamespace(func="ratio", start=0.0, end=5.0, steps=0),
            SimpleNamespace(func="ratio", start=0.0, end=5.0, steps=100001),
            SimpleNamespace(func="ratio", start=-1.0, end=5.0, steps=10),
            SimpleNamespace(func="root", start=-5.0, end=0.0, steps=10),
            SimpleNamespace(func="root", start=0.0, end=5.0, steps=10),
            SimpleNamespace(func="da", start=-1.0, end=1.0, steps=10),
        ]
        for args in bad_cases:
            with self.subTest(args=args), redirect_stderr(io.StringIO()):
                self.assertEqual(self.module.run(args), 1)


class TestSearchModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = SearchModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-v", "5", "-i", "in.txt"])
        self.assertEqual((args.value, args.input), (5, "in.txt"))

    def test_search_cases(self):
        values = [-5, 0, 0, 7, 10]
        self.assertEqual(self.module._search(values, -5), 0)
        self.assertEqual(self.module._search(values, 10), 4)
        idx = self.module._search(values, 0)
        self.assertIn(idx, (1, 2))
        self.assertIsNone(self.module._search(values, 3))
        self.assertIsNone(self.module._search([], 1))

    @patch("modules.search.read_values", return_value=[10, 20, 30])
    def test_run_found(self, mock_read):
        out = io.StringIO()
        with redirect_stdout(out):
            code = self.module.run(SimpleNamespace(value=20, input="f.txt"))
        self.assertEqual(code, 0)
        self.assertIn("2", out.getvalue())

    @patch("modules.search.read_values", return_value=[10, 20, 30])
    def test_run_not_found(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(value=25, input="f.txt")), 1)

    @patch("modules.search.read_values", return_value=[30, 10, 20])
    def test_run_unsorted(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(value=10, input="f.txt")), 1)

    def test_run_value_exceeds_max_search(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(value=1001, input=None)), 1)
            self.assertEqual(self.module.run(SimpleNamespace(value=-1001, input=None)), 1)

    @patch("modules.search.read_values", side_effect=OSError("no file"))
    def test_run_os_error(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(value=10, input="bad.txt")), 1)


class TestSelectModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = SelectModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-k", "2", "-i", "in.txt", "--seed", "7"])
        self.assertEqual((args.rank, args.input, args.seed), (2, "in.txt", 7))

    @patch("modules.select.read_values", return_value=[10, 40, 20, 30])
    def test_run_success(self, mock_read):
        out = io.StringIO()
        with redirect_stdout(out):
            code = self.module.run(SimpleNamespace(input=None, rank=2, seed=1))
        self.assertEqual(code, 0)
        self.assertIn("20", out.getvalue())

    @patch("modules.select.read_values", return_value=[10])
    def test_run_invalid_rank(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(input=None, rank=5, seed=1)), 1)

    @patch("modules.select.read_values", side_effect=OSError("err"))
    def test_run_os_error(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(input="x.txt", rank=1, seed=1)), 1)


class TestSeriesModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = SeriesModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["--func", "third", "--terms", "5"])
        self.assertEqual((args.func, args.terms, args.eps), ("third", 5, None))
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.parser.parse_args(["--func", "third", "--terms", "5", "--eps", "0.0001"])

    def test_f_all_functions_and_eps(self):
        total, n = self.module._f(SimpleNamespace(func="third", terms=1, eps=None))
        self.assertEqual(n, 1)
        self.assertAlmostEqual(total, 1 / 3)

        total, n = self.module._f(SimpleNamespace(func="sqplus", terms=2, eps=None))
        self.assertEqual(n, 2)
        self.assertAlmostEqual(total, 0.5 - 0.2)

        total, n = self.module._f(SimpleNamespace(func="test", terms=1, eps=None))
        self.assertEqual(n, 1)
        self.assertAlmostEqual(total, -1 / 11)

        total, n = self.module._f(SimpleNamespace(func="test", terms=None, eps=0.0001))
        self.assertGreater(n, 1)
        self.assertTrue(math.isfinite(total))

    def test_f_unknown_func_raises(self):
        with self.assertRaises(ValueError):
            self.module._f(SimpleNamespace(func="unknown", terms=1, eps=None))

    def test_run_valid_and_invalid(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(func="third", terms=5, eps=None)), 0)
            self.assertEqual(self.module.run(SimpleNamespace(func="test", terms=None, eps=0.0001)), 0)

        bad_cases = [
            SimpleNamespace(func="third", terms=0, eps=None),
            SimpleNamespace(func="third", terms=10001, eps=None),
            SimpleNamespace(func="third", terms=None, eps=0.0),
            SimpleNamespace(func="third", terms=None, eps=-0.0001),
            SimpleNamespace(func="third", terms=None, eps=0.001),
            SimpleNamespace(func="third", terms=None, eps=float("nan")),
        ]
        for args in bad_cases:
            with self.subTest(args=args), redirect_stdout(io.StringIO()):
                self.assertEqual(self.module.run(args), 1)


class TestShuffleModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = ShuffleModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-i", "a.txt", "-o", "b.txt", "--seed", "4"])
        self.assertEqual((args.input, args.output, args.seed), ("a.txt", "b.txt", 4))

    @patch("modules.shuffle.write_values")
    @patch("modules.shuffle.read_values", return_value=[1, 2, 3, 4])
    def test_run_success(self, mock_read, mock_write):
        with redirect_stdout(io.StringIO()):
            code = self.module.run(SimpleNamespace(input=None, output=None, seed=42))
        self.assertEqual(code, 0)
        written = mock_write.call_args[0][0]
        self.assertEqual(sorted(written), [1, 2, 3, 4])

    @patch("modules.shuffle.read_values", side_effect=OSError("fail"))
    def test_run_error(self, mock_read):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(input="bad.txt", output=None, seed=1)), 1)


class TestSolveModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = SolveModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-a", "1", "-b", "0", "-c", "-1"])
        self.assertEqual((args.a, args.b, args.c), (1, 0, -1))

    def test_solve_cases(self):
        self.assertEqual(self.module._solve(SimpleNamespace(a=1, b=0, c=-1)), (1.0, -1.0, 4))
        self.assertEqual(self.module._solve(SimpleNamespace(a=1, b=-2, c=1)), (1.0, 1.0, 0))
        self.assertEqual(self.module._solve(SimpleNamespace(a=1, b=0, c=1)), (None, None, -4))

    def test_solve_errors(self):
        for args in (
            SimpleNamespace(a=None, b=1, c=1),
            SimpleNamespace(a=1, b=None, c=1),
            SimpleNamespace(a=1, b=1, c=None),
            SimpleNamespace(a=3, b=0, c=0),
            SimpleNamespace(a=0, b=-3, c=0),
            SimpleNamespace(a=0, b=0, c=3),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.module._solve(args)

    def test_run(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.module.run(SimpleNamespace(a=1, b=0, c=-1)), 0)
            self.assertEqual(self.module.run(SimpleNamespace(a=1, b=0, c=1)), 0)
            self.assertEqual(self.module.run(SimpleNamespace(a=5, b=0, c=0)), 1)


class TestSortModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = SortModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-m", "quick", "--order", "desc", "--minimum", "0", "--maximum", "10"])
        self.assertEqual((args.method, args.order, args.minimum, args.maximum), ("quick", "desc", 0, 10))

    def test_all_methods_all_cases(self):
        args = SimpleNamespace(minimum=None, maximum=None)
        for name, method in self.module.METHODS.items():
            for original in ([], [1], [2, 2, -1, 5], [5, 4, 3, 2, 1], [-10, 0, 10]):
                for desc in (False, True):
                    with self.subTest(method=name, original=original, desc=desc):
                        data = list(original)
                        if name == "counting":
                            method(data, desc, args)
                        else:
                            method(data, desc)
                        self.assertEqual(data, sorted(original, reverse=desc))

    def test_counting_bounds_and_errors(self):
        data = [4, -1, 2, -1]
        self.module._counting(data, True, SimpleNamespace(minimum=-1, maximum=4))
        self.assertEqual(data, [4, 2, -1, -1])

        for values, lo, hi in (([1, 2], 5, 1), ([0], 1, 5), ([6], 1, 5)):
            with self.subTest(values=values, lo=lo, hi=hi), self.assertRaises(ValueError):
                self.module._counting(values, False, SimpleNamespace(minimum=lo, maximum=hi))

    @patch("modules.sort.write_values")
    @patch("modules.sort.read_values", return_value=[3, 1, 2])
    def test_run_success_and_counting(self, mock_read, mock_write):
        for method in ("bubble", "counting", "quick"):
            with self.subTest(method=method), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                args = SimpleNamespace(method=method, order="asc", input=None, output=None, minimum=1, maximum=3)
                self.assertEqual(self.module.run(args), 0)

    @patch("modules.sort.read_values", side_effect=OSError("bad"))
    def test_run_os_error(self, mock_read):
        args = SimpleNamespace(method="bubble", order="asc", input="x.txt", output=None, minimum=None, maximum=None)
        with redirect_stderr(io.StringIO()):
            self.assertEqual(self.module.run(args), 1)


class TestStatsModule(unittest.TestCase):
    def setUp(self):
        self.parser = argparse.ArgumentParser()
        self.module = StatsModule(self.parser)
        self.module.register()

    def test_register_args(self):
        args = self.parser.parse_args(["-i", "nums.txt"])
        self.assertEqual(args.input, "nums.txt")

    def test_get_num_line_missing_file(self):
        with self.assertRaises(FileExistsError):
            self.module.get_num_line("nonexistent_file_12345.txt")

    def test_get_num_line_reads_numbers(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write("1 2 3 4")
            path = tmp.name
        try:
            self.assertEqual(self.module.get_num_line(path), [[1, 2, 3, 4]])
        finally:
            os.remove(path)

    def test_run_from_file_multiple_and_single(self):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write("2 4 6")
            path_multi = tmp.name
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write("5")
            path_single = tmp.name
        try:
            out_multi = io.StringIO()
            with redirect_stdout(out_multi):
                self.module.run(SimpleNamespace(input=path_multi))
            text = out_multi.getvalue()
            self.assertIn("Сумма: 12", text)
            self.assertIn("Ср. арифм.: 4.000", text)
            self.assertIn("Станд. отклонение: 2.000", text)

            out_single = io.StringIO()
            with redirect_stdout(out_single):
                self.module.run(SimpleNamespace(input=path_single))
            self.assertIn("Станд. отклонение: не определено", out_single.getvalue())
        finally:
            os.remove(path_multi)
            os.remove(path_single)

    def test_run_from_stdin(self):
        out = io.StringIO()
        with patch("builtins.input", side_effect=["1 3", ""]), redirect_stdout(out):
            self.module.run(SimpleNamespace(input=None))
        self.assertIn("Сумма: 4", out.getvalue())


class TestEntrypoints(unittest.TestCase):
    def test_mathtool_main_solve(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["mathtool.py", "solve", "-a", "1", "-b", "0", "-c", "-1"]), redirect_stdout(out):
            with self.assertRaises(SystemExit) as cm:
                mathtool.main()
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("D = 4", out.getvalue())

    def test_mathtool_main_unknown_command(self):
        with patch.object(sys, "argv", ["mathtool.py", "nonexistent"]), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                mathtool.main()
        self.assertEqual(cm.exception.code, 2)

    def test_benchmark_main(self):
        out = io.StringIO()
        with patch.object(sys, "argv", ["benchmark.py", "-c", "10", "--seed", "1"]), redirect_stdout(out):
            code = benchmark.main()
        self.assertEqual(code, 0)
        self.assertIn("Количество элементов: 10", out.getvalue())

    def test_benchmark_main_invalid_count(self):
        with patch.object(sys, "argv", ["benchmark.py", "-c", "0"]), redirect_stderr(io.StringIO()):
            self.assertEqual(benchmark.main(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

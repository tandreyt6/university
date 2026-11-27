import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA = Path(__file__).resolve().parent / 'benchmark_data'
METHODS = ('bubble', 'selection', 'insertion', 'counting', 'quick', 'merge', 'heap')
SIZES = (1000, 3000, 10000)


def run(*args):
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    return subprocess.run(
        [sys.executable, str(ROOT / 'mathtool.py'), *args],
        capture_output=True, text=True, encoding='utf-8', env=env, check=True
    )


def main():
    results = {}
    for size in SIZES:
        source = DATA / f'data_{size}.txt'
        run('fill', '-c', str(size), '--min', '-100', '--max', '100',
            '--seed', '1', '-o', str(source))
        expected = None
        results[size] = []
        print(f'\nКоличество элементов: {size}', flush=True)
        print(f"{'Метод':<12}{'t1, с':>12}{'t2, с':>12}{'t3, с':>12}{'Среднее, с':>14}", flush=True)
        print('-' * 62, flush=True)
        for method in METHODS:
            times = []
            for _ in range(3):
                output = DATA / f'result_{method}.txt'
                result = run('sort', '-m', method, '-i', str(source), '-o', str(output))
                times.append(float(result.stderr.split(':')[-1].split()[0]))
                contents = output.read_text(encoding='utf-8')
                if expected is None:
                    expected = contents
                elif contents != expected:
                    raise ValueError(f'Результат {method} не совпадает с другими методами')
            average = sum(times) / 3
            results[size].append((method, average))
            print(f'{method:<12}{times[0]:>12.6f}{times[1]:>12.6f}{times[2]:>12.6f}{average:>14.6f}', flush=True)

    print('\nСортировки от самой быстрой к самой медленной:')
    for size, methods in results.items():
        print(f'\nКоличество элементов: {size}')
        for place, (method, average) in enumerate(sorted(methods, key=lambda item: item[1]), 1):
            print(f'{place}. {method:<12} {average:.6f} с')


if __name__ == '__main__':
    main()

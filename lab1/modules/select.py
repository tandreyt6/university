import argparse
import sys
from AbsClass import Module
from arrays_io import read_values
from calc.selection import statistic


class Module(Module):
    def __init__(self, parser: argparse.ArgumentParser):
        self.parser = parser

    def register(self):
        self.parser.add_argument('-k', '--rank', type=int, required=True)
        self.parser.add_argument('-i', '--input')
        self.parser.add_argument('--seed', type=int)

    def run(self, args):
        try:
            values = read_values(args.input)
            result = statistic(values, args.rank, args.seed)
        except (ValueError, OSError) as e:
            print('ОШИБКА:', e, file=sys.stderr)
            return 1
        print(f'Значение порядковой статистики: {result}')
        return 0



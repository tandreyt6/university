import argparse
import sys
from AbsClass import Module
from arrays_io import read_values, write_values
from calc.arrays import shuffle


class Module(Module):
    def __init__(self, parser: argparse.ArgumentParser):
        self.parser = parser

    def register(self):
        self.parser.add_argument('-i', '--input')
        self.parser.add_argument('-o', '--output')
        self.parser.add_argument('--seed', type=int)

    def run(self, args):
        try:
            values = read_values(args.input)
            shuffle(values, args.seed)
            write_values(values, args.output)
        except (ValueError, OSError) as e:
            print('ОШИБКА:', e, file=sys.stderr)
            return 1
        print('Массив перемешан.')
        return 0

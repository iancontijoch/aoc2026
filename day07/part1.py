from __future__ import annotations

import argparse
import os.path

import pytest
from collections import defaultdict
from functools import cache

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')

Coords = dict[str, tuple[int, ...]]

def compute(s: str) -> str:
    lines = s.splitlines()
    locations_lines = [line for line in lines if 'at' in line]
    locations = {
        line.split()[0]: tuple(map(int, line.split()[-1].split(',')))
        for line in locations_lines
    }
    
    def _between(x1, y1, x2, y2) -> tuple[int, int]:
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2
        return (mx, my)
    
    def _offset(x, y, dx, dy) -> tuple[int, int]:
        return (x + dx, y + dy)
    
    instr = defaultdict()
    
    for line in lines:
        parts = line.split()
        if 'between' in line:
            reg1, reg2, reg3 = parts[0], parts[-3], parts[-1]
            instr[reg1] = (_between, reg1, reg2, reg3)
        elif 'at' in line:
            pass
        elif 'from' in line:
            reg1, offset, reg2 = parts[0], tuple(map(int, parts[2].split(','))), parts[-1]
            instr[reg1] = (_offset, reg1, reg2, *offset)
        else:
            raise NotImplementedError(f'unexpected line: {line}')
    
    @cache
    def _do(reg_s: str, locations=locations):
        if reg_s in locations:
            return locations[reg_s]

        op, reg, *args = instr[reg_s]
        if op == _between:
            arg1, arg2 = args        
            locations[reg] = _between(*_do(arg1), *_do(arg2))
        elif op == _offset:
            reg2, *offset = args
            locations[reg] = _offset(*_do(reg2), *offset)
        else:
            raise NotImplementedError('something weird')
        return locations[reg]

    start = 'SHOVEL'
    x, y = _do(start)
    return f'{x},{y}'


INPUT_S = '''\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
'''
EXPECTED = '10185,13797'


@pytest.mark.parametrize(
    ('input_s', 'expected'),
    (
        (INPUT_S, EXPECTED),
    ),
)
def test(input_s: str, expected: int) -> None:
    assert compute(input_s) == expected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('data_file', nargs='?', default=INPUT_TXT)
    args = parser.parse_args()

    with open(args.data_file) as f, support.timing():
        print(compute(f.read()))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())

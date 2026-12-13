from __future__ import annotations

import argparse
import os.path

import pytest
from collections import defaultdict, deque
import re
from functools import cache
import z3

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')

Coords = dict[str, tuple[int, ...]]

def compute(s: str, start_s: str) -> str:
    lines = s.splitlines()
    locs = set(re.findall(r'[A-Z]+', s))  
        
    regs = {
        loc: (z3.Real(f'{loc}_x'), z3.Real(f'{loc}_y')) 
        for loc in locs
    }
    sol = z3.Solver()
        
    for line in lines:
        parts = line.split()
        if 'between' in line:
            reg1, reg2, reg3 = parts[0], parts[-3], parts[-1]
            
            x1, y1 = regs[reg1]
            x2, y2 = regs[reg2]
            x3, y3 = regs[reg3]
            
            sol.add(2 * x1 == x2 + x3)
            sol.add(2 * y1 == y2 + y3)
         
        elif 'at' in line:
            reg, pos = parts[0], tuple(map(int, parts[3].split(',')))

            x, y = regs[reg]
            loc_x, loc_y = pos
            sol.add(x == loc_x)
            sol.add(y == loc_y)
            
        elif 'from' in line:
            reg1, offset, reg2 = parts[0], tuple(map(int, parts[2].split(','))), parts[-1]
            
            dx, dy = offset    
            x1, y1 = regs[reg1]
            x2, y2 = regs[reg2]
            
            sol.add(x1 == x2 + dx)
            sol.add(y1 == y2 + dy)
        else:
            raise NotImplementedError(f'unexpected line: {line}')

    
    if sol.check() == z3.sat:
        m = sol.model()
        x, y = regs[start_s]
        ret_x, ret_y = m[x].as_long(), m[y].as_long()
        return f'{ret_x},{ret_y}'
    
    return 'fail'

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
    ('input_s', 'start_s', 'expected'),
    (
        (INPUT_S, 'SHOVEL', EXPECTED),
    ),
)
def test(input_s: str, start_s: str, expected: int) -> None:
    assert compute(input_s, start_s) == expected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('data_file', nargs='?', default=INPUT_TXT)
    args = parser.parse_args()

    with open(args.data_file) as f, support.timing():
        print(compute(f.read(), 'X'))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())

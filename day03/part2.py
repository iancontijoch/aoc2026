from __future__ import annotations

import argparse
import os.path

import pytest

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    coords = support.parse_coords(s)
    total = 0
    
    trees = [pos for pos in coords if coords[pos] == '#']
    for pos in trees:
        x1, y1 = pos
        tr = [
            (x2, y2) 
            for (x2, y2) in trees 
            if y2 >= y1 and (x2, y2) != pos and x2 > x1
        ]
        
        for pt in tr:
            x2, y2 = pt
            dx = abs(x2 - x1)
            dy = abs(y2 - y1)
            cand_sq = (
                pos,
                pt,
                support.Direction4.LEFT.apply(*support.Direction4.DOWN.apply(*pt, n=dx), n=dy),
                support.Direction4.LEFT.apply(*support.Direction4.DOWN.apply(*pos, n=dx), n=dy), # dx and dy are switched
            )
            
            is_valid = all(p in trees for p in cand_sq)
            total += is_valid
                    
    return total


INPUT_S = '''\
#######
#######
#######
#######
#######
#######
#######
'''
EXPECTED = 196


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

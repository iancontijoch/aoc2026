from __future__ import annotations

import argparse
import os.path

import pytest
import itertools

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    line = s.splitlines()[0]
    colors = 'roygbv'
    pos = {c: i for i, c in enumerate(colors)}
    
    def dist(a, b, pos):
        max_len = len(pos)
        a_pos, b_pos = pos[a], pos[b]
        if b_pos <= a_pos:
            return (max_len - a_pos) + (b_pos)
        return b_pos - a_pos
    
    dists = {
        (a, b): dist(a, b, pos)
        for a in colors
        for b in colors
    }
    return sum(dists[(x, y)] for x, y in itertools.pairwise('r' + line))


INPUT_S = '''\
obbvb
'''
EXPECTED = 16


@pytest.mark.parametrize(
    ('input_s', 'expected'),
    (
        (INPUT_S, EXPECTED),
        ('roygbv', 11),
        ('vbgyor', 30),
        ('vvvvvv', 35)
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

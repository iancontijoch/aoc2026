from __future__ import annotations

import argparse
import itertools
import math
import os.path

import pytest

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    lines = s.splitlines()
    total = 0
    
    def eq(s1, s2):
        assert len(s1) == len(s2)
        
        return all(
            s1[i] in (s2[i], '?')
            for i in range(len(s1))
        )        

    for line in lines:
        found = False
        shortest = len(line)
        stem = ''.join({c for c in line if c != '?'})
        
        if len(stem) == 0:
            total += 1
            continue
        
        for n in range(1, len(line)):            
            perms = itertools.product(stem, repeat=n)
            for perm in perms:
                n_fills = math.ceil(len(line) / len(perm))
                cand = ''.join(perm * n_fills)[:len(line)]
                
                if eq(line, cand) and len(perm) < shortest:
                    shortest = len(perm)
                    found = True
            if found:
                break

        total += shortest
    return total


INPUT_S = '''\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
'''



EXPECTED = 16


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

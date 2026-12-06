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
    line = ''.join(lines)
       
    def _eq(s1, s2):
        assert len(s1) == len(s2)
        
        return all(
            s2[i] == s1[i] or 
            s1[i] == '?' or s2[i] == '?'
            for i in range(len(s2))
        )        

    for i in range(1, len(line)):
        part = line[:i]
        n_fills = math.ceil(len(line) / len(part))
        cand = ''.join(part * n_fills)[:len(line)]
        
        if _eq(line, cand) and set(cand) != {'?'}:
            return len(part)
    
    return len(line)
        


INPUT_S = '''\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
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

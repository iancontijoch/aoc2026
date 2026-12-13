from __future__ import annotations

import argparse
import os.path

import pytest

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> str:
    lines = s.splitlines()
    seed = lines[0].split(': ')[-1]
    pwd_start = int(lines[1].split(': ')[-1])
    pwd_len = int(lines[2].split(': ')[-1])
    
    ret = seed
    n = 1
    while len(ret) < pwd_len + pwd_start:
        add = ret[n - 1: (n - 1) + n][::-1]
        ret += ''.join(add)
        n += 1

    return ret[pwd_start - 1: pwd_start - 1 + pwd_len]


INPUT_S = '''\
Seed: abcde
Password start: 60
Password length: 8
'''
EXPECTED = 'dceacbed'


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

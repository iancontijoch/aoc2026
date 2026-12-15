from __future__ import annotations

import argparse
import os.path

import pytest
import math

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')

OFFSET = 100000000000000


def compute(s: str) -> str:
    lines = s.splitlines()
    seed = lines[0].split(': ')[-1]
    pwd_start = OFFSET + int(lines[1].split(': ')[-1])
    pwd_len = int(lines[2].split(': ')[-1])
    
    SEED_LEN = len(seed)
    def hop(tgt_idx: int):
        sent = -1
        i = 0    
        while sent < tgt_idx:
            i += 1
            sent = (i / 2) * (i + 1) + SEED_LEN - 1
        
        rng_start = sent - i + 1
        offset = tgt_idx - rng_start
        caus_idx = 2 * (i - 1) - offset
        return int(caus_idx)

    def find_idx(tgt_idx: int):
        while tgt_idx >= SEED_LEN:
            tgt_idx = hop(tgt_idx)
        return tgt_idx
    

    tgt_rng = range(pwd_start - 1, pwd_start - 1 + pwd_len)    
    ret = ''.join([seed[find_idx(x)] for x in tgt_rng])
    return ret


INPUT_S = '''\
Seed: abcde
Password start: 60
Password length: 8
'''
EXPECTED = 'edebcaac'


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

from __future__ import annotations

import argparse
import os.path

import pytest
import operator

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')
OP = {
    '-': operator.sub,
    '+': operator.add,
    '>': operator.gt,
    '<': operator.lt,
}


def compute(s: str, item: int) -> int:
    lines = s.splitlines()
    acc = item
    for line in lines:
        _, part = line.split(' = ')
        if 'if' in part:
            inst, cond = part.split(' if ')
        else:
            inst, cond = part, None
        a, op_s, b = inst.split()
        
        a = acc if a == 'acc' else int(a) 
        b = acc if b == 'acc' else int(b)
        
        if cond is not None:
            _, c_op_s, c = cond.split()
        
        if cond is None or OP[c_op_s](acc, int(c)):
            acc = OP[op_s](a, b)
        
    return acc


INPUT_S = '''\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
'''
EXPECTED = 3545
ITEM = 2026


@pytest.mark.parametrize(
    ('input_s', 'item', 'expected'),
    (
        (INPUT_S, ITEM, EXPECTED),
    ),
)
def test(input_s: str, item: int, expected: int) -> None:
    assert compute(input_s, item) == expected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('data_file', nargs='?', default=INPUT_TXT)
    args = parser.parse_args()

    with open(args.data_file) as f, support.timing():
        print(compute(f.read(), item=2026))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())

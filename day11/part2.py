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

GOAL = 2026

def compute(s: str, item: int) -> int:
    lines = s.splitlines()    
    def reverse_instruction(line: str, interval: tuple[int, int]):
        start, end = interval
        _, part = line.split(' = ')
        if 'if' in part:
            inst, cond = part.split(' if ')
        else:
            inst, cond = part, None
        a, op_s, b = inst.split()

        if op_s == '+':
            lo, hi = start - int(b), end - int(b)
        else:
            lo, hi = int(a) - end, int(a) - start
            
        if not cond:
            return [(lo, hi)]
        
        _, c_op_s, c = cond.split()
        c = int(c)
        
        if c_op_s == '<':
            executed = (lo, min(hi, c - 1))
            skipped = (max(start, c), end)
        else:
            executed = (max(lo, c + 1), hi)
            skipped = (start, min(end, c))
        
        return [
            (l, h) for l, h in (executed, skipped)
            if l <= h
        ]
        return (start, end)
    
    def merge_intervals(intervals):
        merged = []

        for lo, hi in sorted(intervals):
            if merged and lo <= merged[-1][1] + 1:
                prev_lo, prev_hi = merged[-1]
                merged[-1] = (prev_lo, max(prev_hi, hi))
            else:
                merged.append((lo, hi))

        return merged
    
    intervals = [(GOAL, GOAL)]
    for line in reversed(lines):
        next_intervals = []
        
        for interval in intervals:
            next_intervals.extend(
                reverse_instruction(line, interval)
            )
            
        intervals = merge_intervals(next_intervals)
    
    return sum(hi - lo + 1 for lo, hi in intervals)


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
EXPECTED = 40
ITEM = 412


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

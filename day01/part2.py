from __future__ import annotations

import argparse
import os.path

import pytest

import support
from collections import Counter
import math

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    numbers = support.parse_numbers_split(s)
    least_common = (n for (n, _) in Counter(numbers).most_common()[-3:])
    return math.prod(least_common)


INPUT_S = '''\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
'''
EXPECTED = 193050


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

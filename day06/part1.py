from __future__ import annotations

import argparse
import os.path
from collections import defaultdict, deque

import pytest
import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    lines = s.splitlines()
    G = defaultdict(set)
    for line in lines:
        v_id, neighbor_ids_s = line.split('-')
        neighbor_ids = set(neighbor_ids_s.split(','))
        for neighbor in neighbor_ids:
            G[v_id].add(neighbor)
            G[neighbor].add(v_id)
        
    corner = next(v for (v, n) in G.items() if len(n) == 2)
    side = int(len(G) ** 0.5 - 1)
    n_hops_to_middle = side // 2
    
    # get midpoint
    seen = set()
    todo = deque([(corner, 0)])
    midpoint = None    
    while todo:
        pos, d = todo.pop()
        if pos in seen:
            continue
        if d == n_hops_to_middle:
            midpoint = pos
            break
        seen.add(pos)
        for neighbor in G[pos]:
            if neighbor not in seen and len(G[neighbor]) < 4:
                todo.append((neighbor, d + 1))


    # travel s/2 away from midpoint to get to middle
    if midpoint is not None:
        todo = deque([(midpoint, 0)])
        seen = set()
        while todo:
            pos, d = todo.popleft()
            if pos in seen:
                continue
            seen.add(pos)
            if d == side // 2:
                return pos
            for neighbor in G[pos]:
                todo.append((neighbor, d + 1))
    return 0

INPUT_S = '''\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
'''
EXPECTED = 6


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

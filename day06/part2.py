from __future__ import annotations

import argparse
import os.path
from collections import defaultdict, deque

import z3

import pytest
import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str, point: str, points: tuple[tuple[str, int, int], ...]) -> str:
    lines = s.splitlines()
    G = defaultdict(set)
    for line in lines:
        v_id, neighbor_ids_s = line.split('-')
        neighbor_ids = set(neighbor_ids_s.split(','))
        for neighbor in neighbor_ids:
            G[v_id].add(neighbor)
            G[neighbor].add(v_id)
       
    def _bfs(start, end, G) -> list[str] | int | None:
        todo = deque([(start, 0)])
        seen = set()
        parents = {start: None}
        path = []
        while todo:
            pos, d = todo.popleft()
            if pos in seen:
                continue
            if pos == end:
                parent = end
                while parent is not None:
                    path.append(parent)
                    parent = parents[parent]
                return d
            seen.add(pos)
            
            for neighbor in G[pos]:
                if neighbor not in seen:
                    parents[neighbor] = pos
                    todo.append((neighbor, d + 1))
        return None
    
    sol = z3.Solver()
    px, py = z3.Int('px'), z3.Int('py')
    
    sol.add(px >= 0, py >=0)
    for p, x, y in points:
        d = _bfs(p, point, G)
        sol.add(abs(x - px) + abs(y - py) == d)
    
    if sol.check() == z3.sat:
        m = sol.model()
        mpx, mpy = m.eval(px).as_long(), m.eval(py).as_long()
        return f'{mpx},{mpy}'
    
    return ''

INPUT_S = '''\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
'''
EXPECTED = '12,22'


@pytest.mark.parametrize(
    ('input_s', 'point_s', 'points', 'expected'),
    (
        (INPUT_S, '7', (('1', 11, 20), ('2', 10, 22), ('3', 12, 20)), EXPECTED),
    ),
)
def test(input_s: str, point_s: str, points: tuple[tuple[str, int, int]], expected: int) -> None:
    assert compute(input_s, point_s, points) == expected


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('data_file', nargs='?', default=INPUT_TXT)
    args = parser.parse_args()

    with open(args.data_file) as f, support.timing():
        print(compute(f.read(), '2026', (('1', 47, 30), ('2', 29, 59), ('3', 56, 35))))

    return 0


if __name__ == '__main__':
    raise SystemExit(main())

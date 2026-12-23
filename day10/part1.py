from __future__ import annotations

import argparse
import os.path

import pytest
import math
from collections import deque

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')

Coords = dict[tuple[int, int], str]
def compute(s: str) -> int:
            
    def _dijkstra(start: tuple[int, int], coords: Coords) -> int:
        ds = {d: math.inf for d in coords}
        ds[start] = 0
        todo = deque([(start, 0)])
        seen = set()
        
        while todo:
            pos, d = todo.popleft()
            
            if pos in seen:
                continue
            seen.add(pos)
            
            ds[pos] = min(ds[pos], d)
            
            if coords[pos] == 'S':
                return ds[pos]
            
            for adj in support.adjacent_4(*pos):
                if adj in coords and coords[adj] in '.S' and adj not in seen:
                    todo.append((adj, d + 1))
        return -1
    
    regions = s.split('\n\n')
    
    totals = []
    for region in regions:
        coords = support.parse_coords(region)        
        robots = tuple(pos for pos in coords if coords[pos] == '@')
        totals.append(sum(_dijkstra(robot, coords) for robot in robots))
     
    return math.prod(totals)


INPUT_S = '''\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
'''
EXPECTED = 48384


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

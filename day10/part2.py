from __future__ import annotations

import argparse
import os.path

import pytest
import math
from collections import deque, defaultdict
import heapq

import support
from support import Direction4

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')

Coords = dict[tuple[int, int], str]
DIRECTIONS = tuple(Direction4)
UP, RIGHT, DOWN, LEFT = DIRECTIONS
DIR_C = {
    UP: 'U',
    RIGHT: 'R',
    DOWN: 'D',
    LEFT: 'L'
}

C_DIR = {v: k for k, v in DIR_C.items()}

def compute(s: str) -> int:
    def _move(pos: tuple[int, int], dir: Direction4):
        try:
            cand = dir.apply(*pos)
        except:
            breakpoint()
        if coords[cand] == '#':
            return pos
        else:
            return cand

   
    def _dists(shelter, coords):
        dists = {shelter: 0}
        todo = deque([shelter])
        
        while todo:
            pos = todo.popleft()
            for d in DIRECTIONS:
                cand = d.apply(*pos)
                
                if cand not in coords or coords[cand] == '#' or cand in dists:
                    continue
                dists[cand] = dists[pos] + 1
                todo.append(cand)
        return dists
    

    def heuristic(robots: tuple[tuple[int, int], ...], dists, coords: Coords):
        return max(dists[r] for r in robots)


    def _a_star(coords, dists):
        start = tuple(pos for pos in coords if coords[pos] == '@')
        end = tuple(pos for pos in coords if coords[pos] == 'S')

        best_g = {start: 0}
        todo = [(heuristic(start, dists, coords), 0, start)]
        
        while todo:      
            _, g, robots = heapq.heappop(todo)
            
            if g > best_g[robots]:
                continue
            
            if robots == end:
                return g
            
            for d in DIRECTIONS:               
                next_robots = tuple(_move(r, d) for r in robots)
                next_g = g + 1
                
                if next_g >= best_g.get(next_robots, math.inf):
                    continue
                
                best_g[next_robots] = next_g
                next_h = heuristic(next_robots, dists, coords)
                
                heapq.heappush(todo, (next_g + next_h, next_g, next_robots))
                

    regions = s.split('\n\n')    
    totals = []
    for region in regions:
        coords = support.parse_coords(region)    
        shelters = tuple(pos for pos in coords if coords[pos] == 'S')
        dists = {}
        for shelter in shelters:
            dists.update(_dists(shelter, coords))
        totals.append(_a_star(coords, dists))
     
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
EXPECTED = 21 * 16 * 34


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

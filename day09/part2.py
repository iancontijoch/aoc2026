from __future__ import annotations

import argparse
import os.path

import pytest
from collections import defaultdict, deque, Counter
from functools import cache

import support
from support import Direction4


Coords = dict[tuple[int, int], str]

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')
UP, RIGHT, DOWN, LEFT = (d for d in support.Direction4)


BASE = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
    '#': 0,
    '.': 0,
}
VALID_DIRS = {
    '|': tuple(sorted((UP, DOWN))),
    '-': tuple(sorted((LEFT, RIGHT))),
    'F': tuple(sorted((DOWN, RIGHT))),
    'J': tuple(sorted((LEFT, UP))),
    'L': tuple(sorted((UP, RIGHT))),
    '7': tuple(sorted((LEFT, DOWN))),
    '.': tuple(sorted((UP, RIGHT, DOWN, LEFT)))
}
VALID_TRACES = {
    UP: ('|', 'F', '7', '.'),
    RIGHT: ('-', 'J', '7'),
    DOWN: ('|', 'J', 'L'),
    LEFT: ('L', '-', 'F'),
}
DIRECTIONS = tuple(Direction4)
MOVES = {
    '|': {UP: UP, DOWN: DOWN},
    '-': {RIGHT: RIGHT, LEFT: LEFT},
    '7': {RIGHT: DOWN, UP: LEFT},
    'F': {UP: RIGHT, LEFT: DOWN},
    'J': {RIGHT: UP, DOWN: LEFT},
    'L': {DOWN: RIGHT, LEFT: UP},
}


def compute(s: str) -> int:
    coords = support.parse_coords(s)
    
    def _is_valid(pos: tuple[int, int], pos_c: str, comps, graph, 
                  coords: Coords=coords, goal_d = 0, comp_sizes=None):        
        for d in DIRECTIONS:
            cand = d.apply(*pos)
            needs_connection = d in VALID_DIRS[pos_c]
            
            if needs_connection:
                comp_id = comps.get(pos)
                same_comp = comp_id is not None and comp_id == comps.get(cand)
                new_conn = cand not in graph.get(pos, set())
                is_short = comp_sizes[comp_id] < goal_d
                
                if same_comp and new_conn and is_short:
                    return False

            if cand not in coords or coords[cand] == '#':
                if needs_connection:
                    return False
            elif coords[cand] == '.':
                continue
            else:
                cand_c = coords[cand]
                compatible = (
                    needs_connection == (cand_c in VALID_TRACES[d])
                )
                if not compatible:
                    return False
        return True  


    def _build_graph(coords):
        graph = defaultdict(set)
        for pos, pos_c in coords.items():
            if pos_c in '.#':
                continue
            for d in VALID_DIRS[pos_c]:
                cand = d.apply(*pos)
                
                graph[pos].add(cand)
                graph[cand].add(pos)
        return graph

            
    def _build_ccs(graph):
        ret = {}
        comp_id = 0
        seen = set()
        
        for start in graph:
            if start in seen:
                continue
            
            seen.add(start)
            ret[start] = comp_id
            todo = deque([start])
            
            while todo:
                pos = todo.popleft()
                
                for neighbor in graph[pos]:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        ret[neighbor] = comp_id
                        todo.append(neighbor)
            
            comp_id += 1
    
        return ret
    
    
    def _pos_factor(x: int, y: int, coords: Coords = coords):
            c = coords[(x, y)]
            return BASE[c] * (1 + y + 1000 * x)
    
    
    def dfs(start=(0,0), coords=coords):
        seen = set()
        direction = next(iter(MOVES[coords[start]]))
        todo = [(start, direction, 0, seen)]
        
        while todo:
            pos, dir, d, seen = todo.pop()
            
            if pos not in coords:
                continue
            
            pos_c = coords[pos]
            
            if pos_c == '#':
                continue
            
            if pos_c == '.':
                return None
        
            if pos == start and d > 0:
                return d
            
            if pos in seen:
                continue
            
            seen.add(pos)
            
            if dir not in MOVES[pos_c]:
                continue
    
            next_dir = MOVES[pos_c][dir]
            next_pos = next_dir.apply(*pos)
            todo.append((next_pos, next_dir, d + 1, seen))
            
        return False
  

    def _solve(coords: Coords):
        missing = {pos for pos, c in coords.items() if c == '#'}
        goal_d = len(coords) - len(missing)
        toggle = True
        while toggle:
            toggle = False
            
            graph = _build_graph(coords)
            comps = _build_ccs(graph)
            comp_sizes = Counter(comps.values())
            
            for pos, pos_c in coords.items():
                if pos_c != '.':
                    continue  
                possible_traces = [
                    c for c in '|-JF7L'
                    if _is_valid(pos, c, comps, graph, coords, goal_d, comp_sizes)
                ]
                if len(possible_traces) == 0:
                    return coords, {}, False
                elif len(possible_traces) == 1:
                    coords[pos] = possible_traces.pop()
                    toggle = True
                else:
                    continue
                
        possibles = {
            pos: [c for c in '|-JF7L' if _is_valid(pos, c, comps, graph, coords, goal_d, comp_sizes)]
            for pos in coords if coords[pos] == '.'
        }
        return coords, possibles, True
  
  
    def propagate(coords):
        todo = [coords]
        
        missing = {pos for pos, c in coords.items() if c == '#'}
        goal_d = len(coords) - len(missing)
        start = next(pos for pos, c in coords.items() if c != '#')
        while todo:
            coords = todo.pop()
            coords, possibles, is_valid = _solve(coords)
            
            if not is_valid:
                continue
            
            elif '.' not in coords.values():
                if dfs(start=start, coords=coords) == goal_d:
                    return coords
            else: 
                pos = min(possibles, key=lambda x: len(possibles[x]))
                for p in possibles[pos]:                    
                    coords_copy = coords.copy()
                    coords_copy[pos] = p
                    loop_len = dfs(start=pos, coords=coords_copy)
                    if loop_len is None:
                        todo.append(coords_copy)
                    elif loop_len < goal_d:
                        continue
                    elif loop_len == goal_d:
                        return coords_copy
                    else:
                        raise NotImplementedError
    
    coords = propagate(coords)
    print()
    support.print_coords(coords)
    
    total = sum(_pos_factor(x, y, coords) for x, y in coords)
    return total


INPUT_S_S = '''\
...#..
......
F...F.
L..7..
......
...#..
'''
EXPECTED_S = 662985

INPUT_S_L = '''\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
'''

EXPECTED_L = 2663193

@pytest.mark.parametrize(
    ('input_s', 'expected'),
    (
        (INPUT_S_S, EXPECTED_S),
        (INPUT_S_L, EXPECTED_L),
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

from __future__ import annotations

import argparse
import os.path

import pytest
from collections import defaultdict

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

CONNS = {
    '|': (UP, DOWN),
    '-': (LEFT, RIGHT),
    'F': (DOWN, RIGHT),
    'J': (LEFT, UP),
    'L': (UP, RIGHT),
    '7': (LEFT, DOWN),
}

def compute(s: str) -> int:
    coords = support.parse_coords(s)
    
    conns = defaultdict(set)
    
    def _place(pos: tuple[int, int], conns: dict[tuple[int, int], set[Direction4]], 
                   coords: Coords = coords) -> Coords:
            
        wired_conns = conns[pos]
        if len(wired_conns) > 2:
            raise ValueError('Too many possible connections.')
    
        if wired_conns == {DOWN, RIGHT}:
            coords[pos] = 'F'
        elif wired_conns == {DOWN, LEFT}:
            coords[pos] = '7'
        elif wired_conns == {UP, LEFT}:
            coords[pos] = 'J'
        elif wired_conns == {UP, RIGHT}:
            coords[pos] = 'L'
        elif wired_conns == {DOWN, UP}:
            coords[pos] = '|'
        elif wired_conns == {LEFT, RIGHT}:
            coords[pos] = '-'
        else:
            raise ValueError
        
        return coords
            

    def _connect(pos: tuple[int, int], d: Direction4, 
                 conns: dict[tuple[int, int], set[Direction4]], 
                 coords: Coords =coords) -> dict[set[str]]:
        next_pos = d.apply(*pos)
        if next_pos not in coords:
            raise ValueError(f'{next_pos} invalid')
        
        conns[pos].add(d)
        conns[next_pos].add(d.opposite)
        
        return conns
    
    def _connect_existing(pos: tuple[int, int], coords: Coords = Coords, conns=conns):
        if pos not in coords:
            raise ValueError(f'{pos} not in coords')
        
        trace = coords[pos]
        for d in CONNS[trace]:
            conns = _connect(pos, d, conns, coords)
        return conns

    
    def _deduce(pos: tuple[int, int], coords: Coords = coords, conns=conns):
        
        # only two connections
        if len(conns[pos]) == 2:
            coords = _place(pos, conns, coords)
            return conns, coords
        
        cands = [
            (d, d.apply(*pos))
            for d in Direction4
            if d.apply(*pos) in coords
        ]
        
        cands = [(d, cand) for d, cand in cands if coords[cand] == '.']
        if coords[pos] not in '.#':
            cands = [(d, cand) for d, cand in cands if id in CONNS[coords[pos]]]
        
        if len(cands) + len(conns[pos]) == 2:
            for d, adj in cands:
                conns = _connect(pos, d, conns=conns, coords=coords)
    
            if len(conns[pos]) == 2:
                coords = _place(pos, conns=conns, coords=coords)
                conns = defaultdict(set)
                for p in coords:
                    if coords[p] in CONNS:
                        conns = _connect_existing(p, coords, conns)
        return conns, coords
    
    
    seen = set()
    id = hash(frozenset(coords.items()))
    while id not in seen:
        seen.add(id)
        for pos in coords:
            if coords[pos] != '#':
                conns, coords = _deduce(pos, coords, conns)
        id = hash(frozenset(coords.items()))
    
    # print()
    # support.print_coords(coords)
    
    
    def _pos_factor(x: int, y: int, coords: Coords = coords):
        c = coords[(x, y)]
        return BASE[c] * (1 + y + 1000 * x)    
    total = sum(_pos_factor(x, y) for x, y in coords)

    return total


INPUT_S = '''\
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
EXPECTED = 1853455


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

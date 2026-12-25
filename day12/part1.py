from __future__ import annotations

import argparse
import os.path

import pytest
from collections import deque, defaultdict
from typing import NamedTuple
from functools import cache
from itertools import count
import heapq

import support

Coords = dict[tuple[int, int], str]
INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')
DIRECTIONS = tuple(support.Direction4)
UP, RIGHT, DOWN, LEFT = DIRECTIONS
OPPOSITE = {d: d.opposite for d in support.Direction4}


class Room(NamedTuple):
    name: str
    rec: str
    mun: str

def compute(s: str) -> int:
    parts = s.split('\n\n\n')
    
    def _trace(room: str, depth=1, dir=LEFT, offset=2):
        pass
    
    
    templates = {}
    for part in parts:
        subparts = part.split('\n\n')
        room_name = subparts[0][-3]
        recursive = support.parse_coords(subparts[1])
        mundane = support.parse_coords(subparts[2])
        
        templates[room_name] = Room(name=room_name, rec=recursive, mun=mundane)
       
    def _connections(coords):
        size = int(len(coords) ** 0.5)
        doors = {}
        
        for (x, y), c in coords.items():
            if c != '.':
                continue
            
            if x == 0:
                doors[LEFT] = (x, y)
            if x == size - 1:
                doors[RIGHT] = (x, y)
            if y == 0:
                doors[UP] = (x, y)
            if y == size - 1:
                doors[DOWN] = (x, y)
            
        connections = {}
        
        for side, start in doors.items():
            dists = {start: 0}
            todo = deque([start])
            
            while todo:
                pos = todo.popleft()
                
                for d in DIRECTIONS:
                    cand = d.apply(*pos)
                    
                    if coords.get(cand) != '.' or cand in dists:
                        continue
                    
                    dists[cand] = dists[pos] + 1
                    todo.append(cand)
            
            connections[side] = [
                (exit_side, dists[pos])
                for exit_side, pos in doors.items()
                if exit_side != side and pos in dists
            ]
        return connections
   
 
    def _add_edge(graph, u, v, weight):
        weight = min(graph[u].get(v, weight), weight)

        graph[u][v] = weight
        graph[v][u] = weight


    def _dijkstra(graph, start):
        best = {start: 0}
        counter = count()

        todo = [(0, next(counter), start)]

        while todo:
            d, _, node = heapq.heappop(todo)

            if d != best[node]:
                continue

            for neighbor, weight in graph[node].items():
                nd = d + weight

                if nd < best.get(neighbor, float('inf')):
                    best[neighbor] = nd

                    heapq.heappush(
                        todo,
                        (nd, next(counter), neighbor),
                    )

        return best    

    @cache
    def _summary(room, depth):

        # Base case: mundane room
        if depth == 0:
            return {
                (side, 0): [
                    ((other, 0), distance)
                    for other, distance in exits
                ]
                for side, exits in base[room].items()
                if exits
            }

        template = templates[room].rec

        # Number of doorway positions per child side
        span = size ** (depth - 1)

        graph = defaultdict(dict)
        outer = {}

        # --------------------------------------
        # Construct each child's internal edges
        # --------------------------------------

        for (x, y), child in template.items():

            connections = _summary(child, depth - 1)

            for (side, j), exits in connections.items():
                u = (x, y, side, j)

                for (other, k), distance in exits:
                    v = (x, y, other, k)

                    _add_edge(graph, u, v, distance)

        # --------------------------------------
        # Connect adjacent children and identify
        # the parent's exterior doorways
        # --------------------------------------

        for u in list(graph):
            x, y, side, j = u

            nx, ny = side.apply(x, y)

            if (nx, ny) not in template:

                # Convert child offset to parent offset
                index = y if side in (LEFT, RIGHT) else x
                parent_offset = index * span + j

                outer[side, parent_offset] = u

            else:

                # Neighbor's matching doorway
                v = (nx, ny, OPPOSITE[side], j)

                if v in graph:
                    _add_edge(graph, u, v, 1)

        # --------------------------------------
        # Compress the graph into shortest paths
        # between exterior doorways
        # --------------------------------------

        result = {}

        for port, u in outer.items():
            dists = _dijkstra(graph, u)

            exits = [
                (other, dists[v])
                for other, v in outer.items()
                if other != port and v in dists
            ]

            # Discard dead-end doorways
            if exits:
                result[port] = exits

        return result

    # ------------------------------------------
    # Find the shortest west-to-east path
    # ------------------------------------------

    room = templates['T'].rec
    size = int(len(room) ** 0.5)
    
    base = {
        name: _connections(room.mun)
        for name, room in templates.items()
    }  

    result = _summary('T', 9)

    return min(
        distance
        for (side, _), exits in result.items()
        if side == LEFT
        for (other, _), distance in exits
        if other == RIGHT
    ) 


INPUT_S = '''\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
'''
EXPECTED = 19472200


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

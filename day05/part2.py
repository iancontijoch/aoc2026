from __future__ import annotations

import argparse
import os.path
import re
import itertools
from collections import deque

import pytest

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')
MAX_LEN = 4

def compute(s: str) -> int:
    buttons = s.split()
    screen = ['0']
    
    def _append(s: str, screen: list[str]):
        if screen == ['0']:
            return [s]
        # screen.insert(0, s)
        if len(screen) < MAX_LEN:
            screen.append(s)
        return screen
    
    def _mult(s: str, screen: list[str]):
        val = int(''.join(screen)) * int(s)
        val_s = str(val)
        if len(val_s) <= MAX_LEN:
            screen = list(val_s)
        return screen

    def _div(s: str, screen: list[str]):
        val = int(''.join(screen)) // int(s)
        screen = list(str(val))
        return screen
        
    def _replace(orig: str, s: str, screen: list[str]):
        return [x if x != orig else s for x in screen]
    
    def _oct(screen: list[str]):
        cand_screen = list(oct(int(''.join(screen)))[2:])
        if len(cand_screen) <= MAX_LEN:
            return cand_screen
        return screen
    
    def _bksp(screen: list[str]):
        screen = screen[:-1]
        if len(screen) == 0:
            return ['0']
        return screen
    
    def _parse(s: str, screen: list[str]) -> list[str]: 
        m_append = re.match(r'\[(\d+)\]', s)
        if m_append:
            screen = _append(*m_append.groups(), screen=screen)
            return screen
        
        m_mult = re.match(r'\[\*(\d+)\]', s)
        if m_mult:
            screen = _mult(*m_mult.groups(), screen=screen)
            return screen
        
        m_div = re.match(r'\[\/(\d+)\]', s)
        if m_div:
            screen = _div(*m_div.groups(), screen=screen)
            return screen
        
        m_repl = re.match(r'\[(\d+)->(\d+)\]', s)
        if m_repl:
            screen = _replace(*m_repl.groups(), screen=screen)
        
        if s == '[oct]':
            screen = _oct(screen)
        
        if s == '[bksp]':
            screen = _bksp(screen)    
        
        return screen
    
    def _do(button: str, screen) -> list[str]:
        screen = _parse(button, screen)
        return screen

    def _bfs(start_button: str, buttons: list[str]):
        start_screen = ['0']
        todo = deque([(start_button, start_screen)])
        seen_states = set()
        seen_numbers = {0}
    
        while todo:
            button, screen = todo.popleft()
            if (button, tuple(screen)) in seen_states:
                continue
            
            seen_states.add((button, tuple(screen)))
            new_screen = _do(button, screen)
            
            if len(new_screen) > MAX_LEN:
                continue

            number = int(''.join(new_screen))           
            seen_numbers.add(number)

            for button in buttons:
                todo.append((button, new_screen))    
        
        return seen_numbers
    
    seen_numbers = {0}
    for button in buttons:
        seen_numbers.update(_bfs(button, buttons))
    return sum(seen_numbers)


INPUT_S = '''\
[9] [*9] [/2] [1->9] [oct] [bksp]
'''
EXPECTED = 35332647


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

from __future__ import annotations

import argparse
import os.path
import re
import itertools

import pytest

import support

INPUT_TXT = os.path.join(os.path.dirname(__file__), 'input.txt')


def compute(s: str) -> int:
    buttons = s.split()
    screen = ['0']
    
    def _append(s: str, screen: list[str]):
        if screen == ['0']:
            return [s]
        # screen.insert(0, s)
        screen.append(s)
        return screen
    
    def _mult(s: str, screen: list[str]):
        val = int(''.join(screen)) * int(s)
        screen = list(str(val))
        return screen

    def _div(s: str, screen: list[str]):
        val = int(''.join(screen)) // int(s)
        screen = list(str(val))
        return screen
        
    def _replace(orig: str, s: str, screen: list[str]):
        return [x if x != orig else s for x in screen]
    
    def _oct(screen: list[str]):
        return list(oct(int(''.join(screen)))[2:])
    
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

    def _do(sequence: tuple[str, ...], screen) -> int:
        screen = screen.copy()
        for press in sequence:
            screen = _parse(press, screen)
        return int(''.join(screen))
        
    seen = {0}
    for r in range(1, 4):
        for seq in itertools.product(buttons, repeat=r):
            seen.add(_do(seq, screen))
                    
    return sum(seen)


INPUT_S = '''\
[9] [*9] [/2] [1->9] [oct] [bksp]
'''
EXPECTED = 4268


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

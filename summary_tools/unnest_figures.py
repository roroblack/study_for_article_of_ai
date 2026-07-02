#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repair figures that got nested inside another <figure> (e.g. a duplicate
placed inside a caption <details>). Moves each inner figure out to be a sibling
right after the outer figure's close. Idempotent.

Usage: python unnest_figures.py <file.html> [<file2.html> ...]
"""
import re, io, sys


def find_match(t, start):
    depth = 0; i = start
    while i < len(t):
        if re.match(r'<figure\b', t[i:]):
            depth += 1; i += 7
        elif t.startswith('</figure>', i):
            depth -= 1; i += 9
            if depth == 0:
                return i
        else:
            i += 1
    return -1


def unnest(t):
    moved = 0
    while True:
        toks = [(m.start(), 'O' if m.group(0)[1] != '/' else 'C')
                for m in re.finditer(r'<figure\b|</figure>', t)]
        oo = None
        for i in range(len(toks) - 1):
            if toks[i][1] == 'O' and toks[i + 1][1] == 'O':
                oo = (toks[i][0], toks[i + 1][0]); break
        if not oo:
            break
        outer_open, inner_open = oo
        inner_end = find_match(t, inner_open)
        outer_end = find_match(t, outer_open)
        inner_block = t[inner_open:inner_end]
        t = t[:inner_open] + t[inner_end:]
        oe = outer_end - len(inner_block)
        t = t[:oe] + '\n' + inner_block + '\n' + t[oe:]
        moved += 1
    return t, moved


def main():
    for f in sys.argv[1:]:
        t = io.open(f, encoding='utf-8').read()
        t2, n = unnest(t)
        if n:
            io.open(f, 'w', encoding='utf-8').write(t2)
        bal = len(re.findall(r'<figure\b', t2)) == t2.count('</figure>')
        print('%s: un-nested %d | figure-balanced=%s' % (f.split('\\')[-1].split('/')[-1], n, bal))


if __name__ == '__main__':
    main()

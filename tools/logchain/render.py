#!/usr/bin/env python3
"""Rebuild the markdown source from a logchain record.

Usage: render.py RECORD.json OUT.md
Uses only the record, never the source file.
"""
import json, sys


def render(rec):
    node = {n['id']: n['text'] for n in rec['nodes']}
    chunk = {c['id']: c for c in rec['chunks']}
    out = []
    for b in rec['layout']:
        if b['type'] == 'layout':
            out.append(b['text'])
        elif b['type'] == 'chunk-heading':
            c = chunk[b['chunk']]
            out.append(f"# {c['id'].replace('Part', 'Part ')} — {c['title']}")
        elif b['type'] == 'point':
            lines = [f"**{b['n']}. {node[b['id'] + '.0']}**  "]
            lines.append('\n\n'.join(' '.join(node[i] for i in p) for p in b['paragraphs']))
            out.append('\n'.join(lines))
        if b.get('blank_after'):
            out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    rec = json.load(open(sys.argv[1], encoding='utf-8'))
    open(sys.argv[2], 'w', encoding='utf-8').write(render(rec))

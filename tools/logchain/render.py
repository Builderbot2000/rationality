#!/usr/bin/env python3
"""Rebuild the markdown source from a logchain record alone.

Usage: render.py RECORD.json OUT.md
"""
import json, sys


def render(rec):
    s = {x['id']: x['text'] for x in rec['sentences']}
    chunk = {c['id']: c for c in rec['chunks']}
    out = []
    for b in rec['layout']:
        t = b['type']
        if t == 'layout':
            out.append(b['text'])
        elif t == 'chunk-heading':
            c = chunk[b['chunk']]
            out.append(f"# {c['id'].replace('Part', 'Part ')} — {c['title']}")
        elif t == 'point':
            out.append(f"**{b['n']}. {s[b['id'] + '.0']}**  \n" +
                       '\n\n'.join(' '.join(s[i] for i in p) for p in b['paragraphs']))
        elif t == 'section':
            out.append('\n\n'.join(' '.join(s[i] for i in p) for p in b['paragraphs']))
        elif t == 'item':
            out.append(f"{b['n']}. " + ' '.join(s[i] for i in b['sentences']))
        if b.get('blank_after'):
            out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    open(sys.argv[2], 'w', encoding='utf-8').write(render(json.load(open(sys.argv[1], encoding='utf-8'))))

#!/usr/bin/env python3
"""Parse a semantic kernel (.lc) and attach it to a logchain record.

Usage: kernel.py RECORD.json KERNEL.lc [VIEW.md]

Writes the parsed kernel into RECORD.json under "kernel", and, if VIEW.md is
given, renders the kernel alone (no source prose) as readable markdown.
"""
import json, re, sys

TERM = re.compile(r'^term (\S+) \| (author|reconstruction) \| \[([^\]]*)\]: (.+)$')
ATOM = re.compile(r'^atom (\S+) (\w+)/(\w+) \| \[([^\]]*)\]: (.+)$')
SUPP = re.compile(r'^supplied (\S+) (\w+)/(\w+): (.+)$')
DERV = re.compile(r'^derive (.+?) -> (\S+) \| (\w+) \| (author|reconstruction)(?: \| "(.+)")?$')
REL = re.compile(r'^rel (\w+) (\S+) (\S+)$')


def parse(path):
    k = {'terms': [], 'atoms': [], 'derivations': [], 'relations': [], 'points': []}
    point = None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line or line.startswith('#'):
            continue
        if line.startswith('@'):
            point = line[1:]; k['points'].append(point); continue
        if m := TERM.match(line):
            k['terms'].append({'id': m[1], 'by': m[2], 'sources': m[3].split(), 'reading': m[4]})
        elif m := ATOM.match(line):
            k['atoms'].append({'id': m[1], 'point': point, 'sphere': m[2], 'kind': m[3],
                               'by': 'author', 'sources': m[4].split(), 'text': m[5]})
        elif m := SUPP.match(line):
            k['atoms'].append({'id': m[1], 'point': point, 'sphere': m[2], 'kind': m[3],
                               'by': 'reconstruction', 'sources': [], 'text': m[4]})
        elif m := DERV.match(line):
            k['derivations'].append({'id': f'K{len(k["derivations"]) + 1}', 'premises': m[1].split(),
                                     'conclusion': m[2], 'kind': m[3], 'by': m[4],
                                     'cue': m[5], 'status': 'open'})
        elif m := REL.match(line):
            k['relations'].append({'type': m[1], 'from': m[2], 'to': m[3]})
        else:
            sys.exit(f'{path}:{n}: cannot parse: {line}')
    return k


def view(rec):
    k = rec['kernel']
    atoms = {a['id']: a for a in k['atoms']}
    out = [f"# {rec['title']}: semantic kernel", '',
           f"Generated from `record.json` alone, without the source prose. Covers points {', '.join(k['points'])}.",
           'Items marked *supplied* were added by reconstruction and are not the author\'s.', '', '## Terms', '']
    for t in k['terms']:
        out.append(f"- **{t['id']}**{' *(supplied)*' if t['by'] == 'reconstruction' else ''}: {t['reading']}")
    for p in k['points']:
        out += ['', f'## {p}', '']
        for a in (x for x in k['atoms'] if x['point'] == p):
            sup = ' *(supplied)*' if a['by'] == 'reconstruction' else ''
            out.append(f"- `{a['id']}` {a['sphere']}/{a['kind']}{sup}: {a['text']}")
        ds = [d for d in k['derivations'] if atoms.get(d['conclusion'], {}).get('point') == p]
        if ds:
            out.append('')
            for d in ds:
                cue = f' (text: "{d["cue"]}")' if d['cue'] else ''
                out.append(f"  - `{d['conclusion']}` ← {', '.join('`'+x+'`' for x in d['premises'])}: {d['kind']}, {d['by']}{cue}")
        rs = [r for r in k['relations'] if atoms.get(r['from'], {}).get('point') == p]
        for r in rs:
            out.append(f"  - `{r['from']}` {r['type']} `{r['to']}`")
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    rec = json.load(open(sys.argv[1], encoding='utf-8'))
    rec['kernel'] = parse(sys.argv[2])
    with open(sys.argv[1], 'w', encoding='utf-8') as f:
        json.dump(rec, f, ensure_ascii=False, indent=1); f.write('\n')
    if len(sys.argv) > 3:
        open(sys.argv[3], 'w', encoding='utf-8').write(view(rec))

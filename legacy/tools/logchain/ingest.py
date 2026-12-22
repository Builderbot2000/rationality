#!/usr/bin/env python3
"""S1, ingest: turn a logchain in markdown into the source part of its record.

Usage: ingest.py SOURCE.md RECORD.json

Writes source, sentences, chunks and layout. If RECORD.json already exists,
its reconstruction (nodes and derivations, S2 to S4) is kept unchanged.

- Every numbered point becomes sentences P<n>.0 (the bold headline),
  P<n>.1, P<n>.2 ... (the body).
- The opening question becomes sentences Q.0 ..., and the numbered
  "Important distinctions" become X1.0 ... X6.n.
- Parts become chunks.
- Everything else (title, headings, the terminology table, references) is
  kept verbatim as layout, so the record can rebuild the source exactly.
"""
import hashlib, json, os, re, sys

POINT = re.compile(r'^\*\*(\d+)\. (.+?)\*\*  $')
PART = re.compile(r'^# (Part [IVX]+) — (.+)$')
ITEM = re.compile(r'^(\d+)\. (.+)$')
SPLIT = re.compile(r'(?:(?<=[.?!])|(?<=[.?!]\*\*))\s(?=[A-Z“*])')
OPENING = '## The ordinary question that starts the chain'
DISTINCTIONS = '## Important distinctions'


def split(par):
    parts = SPLIT.split(par)
    assert ' '.join(parts) == par, par
    return parts


def main(src, out):
    raw = open(src, 'rb').read()
    lines = raw.decode('utf-8').split('\n')
    sentences, blocks, chunks, buf = [], [], [], []

    def flush():
        if buf == [''] and blocks and blocks[-1]['type'] != 'layout':
            blocks[-1]['blank_after'] = True
        elif buf:
            blocks.append({'type': 'layout', 'text': '\n'.join(buf)})
        buf.clear()

    def add(unit, texts, start=0):
        ids = []
        for k, t in enumerate(texts, start):
            sentences.append({'id': f'{unit}.{k}', 'unit': unit, 'text': t})
            ids.append(f'{unit}.{k}')
        return ids

    def body(j):
        """Paragraphs from line j to the next point, heading or rule."""
        paras = []
        while j < len(lines) and not (POINT.match(lines[j]) or lines[j].startswith('#') or lines[j] == '---'):
            if lines[j]:
                paras.append(lines[j])
            j += 1
        return paras

    i, chunk, mode = 0, None, None
    while i < len(lines):
        line = lines[i]
        if line in (OPENING, DISTINCTIONS):
            mode = line
            buf.append(line); i += 1
            if line == OPENING:
                buf.append(''); i += 1
                flush()
                paras = body(i)
                n, ps = 0, []
                for p in paras:
                    ids = add('Q', split(p), n); n += len(ids); ps.append(ids)
                blocks.append({'type': 'section', 'id': 'Q', 'paragraphs': ps})
                i += 2 * len(paras) - 1
            continue
        if mode == DISTINCTIONS and (m := ITEM.match(line)):
            flush()
            unit = f'X{m[1]}'
            blocks.append({'type': 'item', 'id': unit, 'n': int(m[1]), 'sentences': add(unit, split(m[2]))})
            i += 1
            continue
        if m := PART.match(line):
            flush()
            cid = m[1].replace(' ', '')
            chunk = {'id': cid, 'title': m[2], 'members': []}
            chunks.append(chunk)
            blocks.append({'type': 'chunk-heading', 'chunk': cid})
            i += 1
            continue
        if m := POINT.match(line):
            flush()
            unit = f'P{m[1]}'
            add(unit, [m[2]])
            paras = body(i + 1)
            n, ps = 1, []
            for p in paras:
                ids = add(unit, split(p), n); n += len(ids); ps.append(ids)
            blocks.append({'type': 'point', 'id': unit, 'n': int(m[1]), 'paragraphs': ps})
            if chunk:
                chunk['members'].append(unit)
            i += 1 + 2 * len(paras) - 1
            continue
        buf.append(line)
        i += 1
    flush()
    chunks.insert(0, {'id': 'Opening', 'title': 'The ordinary question that starts the chain', 'members': ['Q']})
    chunks.append({'id': 'Distinctions', 'title': 'Important distinctions',
                   'members': [b['id'] for b in blocks if b['type'] == 'item']})

    old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
    record = {
        'format': 'logchain/0.2',
        'id': 'holonic-practical-reasoning',
        'title': 'Holonic Practical Reasoning',
        'source': {'path': src, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)},
        'chunks': chunks,
        'sentences': sentences,
        'nodes': old.get('nodes', []),
        'derivations': old.get('derivations', []),
        'layout': blocks,
    }
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(record, f, ensure_ascii=False, indent=1); f.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:])

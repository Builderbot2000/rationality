#!/usr/bin/env python3
"""Turn a logchain written in markdown into a logchain record (JSON).

Usage: ingest.py SOURCE.md DERIVATIONS.json OUT.json

The record keeps every character of the source: numbered points become
nodes (one per sentence for now), Parts become chunks, and everything else
(front matter, headings, the terminology table, references) is kept
verbatim as layout blocks. Derivations are authored by hand in
DERIVATIONS.json and merged in.
"""
import hashlib, json, re, sys

POINT = re.compile(r'^\*\*(\d+)\. (.+?)\*\*(  )$')          # "**12. Headline.**  "
PART = re.compile(r'^# (Part [IVX]+) — (.+)$')
# A sentence ends at . ? or ! (optionally followed by a closing * or ”)
# and is followed by one space and the start of the next sentence.
SPLIT = re.compile(r'(?<=[.?!])\s(?=[A-Z“*])')


def split_sentences(par):
    parts = SPLIT.split(par)
    assert ' '.join(parts) == par, par
    return parts


def main(src, deriv_path, out):
    raw = open(src, 'rb').read()
    text = raw.decode('utf-8')
    lines = text.split('\n')
    blocks, nodes, chunks = [], [], []
    buf = []                       # pending verbatim lines

    def flush():
        if buf == [''] and blocks and blocks[-1]['type'] != 'layout':
            blocks[-1]['blank_after'] = True   # the usual single blank line
            buf.clear()
        elif buf:
            blocks.append({'type': 'layout', 'text': '\n'.join(buf)})
            buf.clear()

    i, chunk = 0, None
    while i < len(lines):
        line = lines[i]
        m = PART.match(line)
        if m:
            flush()
            cid = m.group(1).replace('Part ', 'Part')
            chunk = {'id': cid, 'title': m.group(2), 'members': [], 'summary': None}
            chunks.append(chunk)
            blocks.append({'type': 'chunk-heading', 'chunk': cid})
            i += 1
            continue
        m = POINT.match(line)
        if m:
            flush()
            n = int(m.group(1)); pid = f'P{n}'
            nodes.append({'id': f'{pid}.0', 'point': pid, 'role': 'headline',
                          'text': m.group(2), 'sphere': None, 'kind': None})
            # body: following non-empty lines; a blank line ends a paragraph,
            # and the point ends at the next heading, point, or "---".
            paras, j = [], i + 1
            while j < len(lines):
                l = lines[j]
                if POINT.match(l) or l.startswith('#') or l == '---':
                    break
                if l != '':
                    paras.append(l)
                j += 1
            # trailing blank lines belong to layout, not the point
            k = 1
            para_ids = []
            for p in paras:
                ids = []
                for s in split_sentences(p):
                    nid = f'{pid}.{k}'; k += 1
                    nodes.append({'id': nid, 'point': pid, 'role': 'body',
                                  'text': s, 'sphere': None, 'kind': None})
                    ids.append(nid)
                para_ids.append(ids)
            blocks.append({'type': 'point', 'id': pid, 'n': n, 'paragraphs': para_ids})
            if chunk:
                chunk['members'].append(pid)
            # consumed lines: headline + paragraphs separated by single blanks
            consumed = i + 1 + sum(1 for _ in paras) + (len(paras) - 1)
            i = consumed
            continue
        buf.append(line)
        i += 1
    flush()

    derivs = json.load(open(deriv_path))
    record = {
        'format': 'logchain/0.1',
        'id': 'holonic-practical-reasoning',
        'title': 'Holonic Practical Reasoning',
        'source': {'path': src, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)},
        'chunks': chunks,
        'nodes': nodes,
        'derivations': derivs,
        'layout': blocks,
    }
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(record, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:])

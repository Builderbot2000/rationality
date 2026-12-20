#!/usr/bin/env python3
"""Check that a logchain record retains its source.

Usage: check.py RECORD.json SOURCE.md

1. Text: the markdown rebuilt from the record alone is byte-identical to
   the source, and its SHA-256 matches the one the record stored.
2. Structure: every node, chunk member and derivation reference resolves,
   every derivation's quoted cue appears verbatim in its conclusion point,
   and the derivation graph has no cycles.
3. Coverage: how much of the source text sits in nodes (claims) and how
   much is kept only as layout (headings, tables, references).
"""
import hashlib, json, sys
from render import render

rec = json.load(open(sys.argv[1], encoding='utf-8'))
src = open(sys.argv[2], 'rb').read()
ok = True

def report(good, msg):
    global ok
    ok &= good
    print(('OK   ' if good else 'FAIL ') + msg)

out = render(rec).encode('utf-8')
report(out == src, f'round trip: rebuilt {len(out)} bytes, source {len(src)} bytes, identical={out == src}')
report(hashlib.sha256(src).hexdigest() == rec['source']['sha256'], 'source fingerprint matches record')

ids = {n['id'] for n in rec['nodes']}
points = {n['point'] for n in rec['nodes']}
text_of = {}
for n in rec['nodes']:
    text_of.setdefault(n['point'], []).append(n['text'])
report(points == {f'P{i}' for i in range(1, 93)}, f'{len(points)} points, {len(ids)} nodes')
members = [m for c in rec['chunks'] for m in c['members']]
report(sorted(members) == sorted(points), f"{len(rec['chunks'])} chunks cover every point exactly once")

bad = []
for d in rec['derivations']:
    for p in d['premises'] + [d['conclusion']]:
        if p not in points: bad.append(f"{d['id']}: unknown {p}")
    if d.get('cue') and d['cue'] not in ' '.join(text_of.get(d['conclusion'], [])):
        bad.append(f"{d['id']}: cue {d['cue']!r} not in {d['conclusion']}")
    if d['kind'] not in ('strict', 'defeasible', 'analogical', 'motivational'):
        bad.append(f"{d['id']}: kind {d['kind']}")
    if d['by'] not in ('author', 'reconstruction'):
        bad.append(f"{d['id']}: by {d['by']}")
report(not bad, f"{len(rec['derivations'])} derivations resolve" + ('' if not bad else ': ' + '; '.join(bad)))

edges = {}
for d in rec['derivations']:
    edges.setdefault(d['conclusion'], set()).update(d['premises'])
state = {}
def cyc(v):
    if state.get(v) == 1: return True
    if state.get(v) == 2: return False
    state[v] = 1
    r = any(cyc(w) for w in edges.get(v, ()))
    state[v] = 2
    return r
report(not any(cyc(v) for v in list(edges)), 'derivation graph has no cycles')

in_nodes = sum(len(n['text'].encode()) for n in rec['nodes'])
print(f"INFO {in_nodes} of {len(src)} source bytes ({100*in_nodes/len(src):.0f}%) are claim text in nodes; the rest is markup and layout kept verbatim")
by = {}
for d in rec['derivations']:
    by[(d['by'], d['kind'])] = by.get((d['by'], d['kind']), 0) + 1
print('INFO derivations by source and kind: ' + ', '.join(f'{a}/{b}={n}' for (a, b), n in sorted(by.items())))
roots = sorted(points - set(edges), key=lambda p: int(p[1:]))
print(f"INFO {len(roots)} points have no derivation into them (taken as premises): {' '.join(roots)}")
sys.exit(0 if ok else 1)

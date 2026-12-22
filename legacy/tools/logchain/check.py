#!/usr/bin/env python3
"""Check a logchain record against stage A of the MVP spec (S1 to S4).

Usage: check.py RECORD.json SOURCE.md

S1  The record rebuilds the source byte for byte, and its fingerprint matches.
S2  Every sentence of the argument is used by at least one node (claim), and
    every node names the sentences it comes from.
S3  Every node has a sphere and a kind from the agreed lists.
S4  Every derivation's premises and conclusion exist, every quoted cue appears
    in the text of the conclusion's unit, supplied premises carry no source
    sentences, and no claim rests on itself.
"""
import hashlib, json, sys
from render import render

SPHERES = {'commitment', 'belief', 'commentary'}
KINDS = {'definition', 'stipulation', 'factual', 'analogy', 'hypothesis', 'disclaimer',
         'reference', 'open-question', 'norm'}
DKINDS = {'strict', 'defeasible', 'analogical', 'motivational'}

rec = json.load(open(sys.argv[1], encoding='utf-8'))
src = open(sys.argv[2], 'rb').read()
ok = True


def report(good, msg):
    global ok
    ok &= bool(good)
    print(('OK   ' if good else 'FAIL ') + msg)


out = render(rec).encode('utf-8')
report(out == src, f'S1 rebuilt source is identical ({len(out)} of {len(src)} bytes)')
report(hashlib.sha256(src).hexdigest() == rec['source']['sha256'], 'S1 source fingerprint matches')
sent = {s['id']: s for s in rec['sentences']}
units = {s['unit'] for s in rec['sentences']}
report({f'P{i}' for i in range(1, 93)} <= units, f'S1 all 92 points ingested ({len(units)} units, {len(sent)} sentences)')

nodes = {n['id']: n for n in rec['nodes']}
used = {s for n in nodes.values() for s in n['sources']}
unused = [s for s in sent if s not in used]
report(not unused, f'S2 every sentence is used by a claim ({len(nodes)} claims)' + (f'; unused: {unused}' if unused else ''))
badsrc = [n['id'] for n in nodes.values() if any(s not in sent for s in n['sources'])
          or (n['by'] == 'author') != bool(n['sources'])]
report(not badsrc, 'S2 author claims cite their sentences; supplied ones cite none' + (f'; bad: {badsrc}' if badsrc else ''))
badlab = [n['id'] for n in nodes.values() if n['sphere'] not in SPHERES or n['kind'] not in KINDS]
report(not badlab, 'S3 every claim has a sphere and a kind' + (f'; bad: {badlab}' if badlab else ''))

bad = []
text = {}
for s in rec['sentences']:
    text[s['unit']] = text.get(s['unit'], '') + ' ' + s['text']
for d in rec['derivations']:
    for x in d['premises'] + [d['conclusion']]:
        if x not in nodes and x not in units:
            bad.append(f"{d['id']}: unknown {x}")
    if d['conclusion'] not in nodes:
        bad.append(f"{d['id']}: conclusion must be a claim")
    elif d['cue'] and d['cue'] not in text[nodes[d['conclusion']]['unit']]:
        bad.append(f"{d['id']}: cue {d['cue']!r} not in {nodes[d['conclusion']]['unit']}")
    if d['kind'] not in DKINDS or d['by'] not in ('author', 'reconstruction'):
        bad.append(f"{d['id']}: label")
report(not bad, f"S4 {len(rec['derivations'])} derivations resolve" + (f": {bad}" if bad else ''))

edges = {}
for d in rec['derivations']:
    edges.setdefault(d['conclusion'], set()).update(d['premises'])
state, cycles = {}, []
def visit(v, path):
    if state.get(v) == 1:
        cycles.append(path[path.index(v):] + [v]); return
    if state.get(v) == 2: return
    state[v] = 1
    for w in edges.get(v, ()):
        visit(w, path + [v])
    state[v] = 2
for v in list(edges):
    visit(v, [])
report(not cycles, 'S4 no claim rests on itself' + (f': {cycles}' if cycles else ''))

sup = sum(n['by'] == 'reconstruction' for n in nodes.values())
db = {}
for d in rec['derivations']:
    db[d['by']] = db.get(d['by'], 0) + 1
print(f"INFO {sup} supplied premises; derivations stated by the author: {db.get('author', 0)}, supplied by reconstruction: {db.get('reconstruction', 0)}")
sys.exit(0 if ok else 1)

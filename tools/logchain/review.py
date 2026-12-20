#!/usr/bin/env python3
"""S5, review page: the reconstruction in plain language, for the owner.

Usage: review.py RECORD.json OUT.md

Generated from the record alone. For each point it shows the claims, what
each is, and how they connect, with links the text states kept apart from
links supplied by reconstruction.
"""
import json, sys

VERB = {'strict': 'follows necessarily from', 'defeasible': 'is supported by',
        'analogical': 'is drawn by comparison with', 'motivational': 'is motivated by'}
KIND = {'definition': 'definition', 'stipulation': 'stipulation of the model', 'analogy': 'analogy',
        'hypothesis': 'hypothesis', 'disclaimer': 'disclaimer', 'reference': 'reference to literature',
        'open-question': 'open question', 'norm': 'norm', 'factual': ''}
UNIT = lambda u: 'the opening question' if u == 'Q' else (f'distinction {u[1:]}' if u.startswith('X') else f'point {u[1:]}')


def main(path, out):
    rec = json.load(open(path, encoding='utf-8'))
    nodes = {n['id']: n for n in rec['nodes']}
    num = {}
    for n in rec['nodes']:
        if n['by'] == 'author':
            num[n['id']] = str(sum(1 for m in rec['nodes'] if m['unit'] == n['unit'] and m['by'] == 'author'
                                   and rec['nodes'].index(m) <= rec['nodes'].index(n)))
    for n in rec['nodes']:
        if n['by'] != 'author':
            num[n['id']] = 'U' + n['id'].split('.s')[1]
    sents = {}
    for s in rec['sentences']:
        sents.setdefault(s['unit'], []).append(s['text'].replace('**', ''))

    def name(x, unit):
        if x not in nodes:
            return f'all of {UNIT(x)}'
        n = nodes[x]
        c = f'claim {num[x]}' if n['by'] == 'author' else f'unstated premise {num[x]}'
        return c if n['unit'] == unit else f'{UNIT(n["unit"])}, {c}'

    def names(xs, unit):
        xs = [name(x, unit) for x in xs]
        return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]

    o = ['# Review: Holonic Practical Reasoning, reconstructed', '',
         'This page is generated from the stored record alone. It is for your review (spec S5): for each point, '
         'check that the claims say what the text says, one thing each, and that the connections are right.', '',
         '**How to read it.** Each point is split into numbered claims, labelled *belief* (what is taken to be so), '
         '*commitment* (a rule, standard or goal held to) or *commentary* (remarks about the text itself). '
         'Connections marked **text** are stated in the source, with the word that states them. Connections marked '
         '**my reading** are supplied by me and are the ones most worth checking. An *unstated premise* is a claim the '
         'text needs but does not say; it is mine, not the author\'s.', '',
         f"Totals: {sum(n['by'] == 'author' for n in rec['nodes'])} claims, "
         f"{sum(n['by'] != 'author' for n in rec['nodes'])} unstated premises, "
         f"{sum(d['by'] == 'author' for d in rec['derivations'])} connections stated in the text, "
         f"{sum(d['by'] != 'author' for d in rec['derivations'])} supplied by my reading."]
    for c in rec['chunks']:
        o += ['', f"## {c['id'].replace('Part', 'Part ')}: {c['title']}"]
        for u in c['members']:
            o += ['', f"### {UNIT(u)[0].upper() + UNIT(u)[1:]}", '', '> ' + ' '.join(sents[u]), '']
            for n in (x for x in rec['nodes'] if x['unit'] == u):
                k = KIND[n['kind']]
                lab = f"{n['sphere']}, {k}" if k else n['sphere']
                if n['by'] == 'author':
                    o.append(f"{num[n['id']]}. {n['text']} *({lab})*")
                else:
                    o.append(f"- **Unstated premise {num[n['id']]}** (mine): {n['text']} *({lab})*")
            ds = [d for d in rec['derivations'] if nodes[d['conclusion']]['unit'] == u]
            if ds:
                o += ['', 'Connections:']
                for d in ds:
                    src = f'**text**, "{d["cue"]}"' if d['by'] == 'author' else '**my reading**'
                    c_ = name(d['conclusion'], u)
                    o.append(f"- {c_[0].upper() + c_[1:]} {VERB[d['kind']]} {names(d['premises'], u)}. ({src})")
    open(out, 'w', encoding='utf-8').write('\n'.join(o) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:])

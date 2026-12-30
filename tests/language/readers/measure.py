"""How far graphs of one text agree. Run: python tests/language/readers/measure.py JUDGE-ANSWERS GRAPH GRAPH ...

Counts what the judge called the same, whether or not the language then merges it. The answers to the question are the same
for everyone, so they are left out of the claims. Steps from a source to a claim are left out of the steps.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[3]))

from language import merge as M                                      # noqa: E402
from language.form import owner, read                               # noqa: E402


def measure(graphs, judged):
    g = M.merge(*graphs)
    M.answer(g, judged)
    pairs = {tuple(sorted((r.reasons[0], r.aim))): n for n, r in g.of('rule').items() if r.sort == 'same'}
    pairs = [p for p, n in pairs.items() if sum(g.faith[M.READER, n][:2]) >= 100]
    near = pairs + [(r.reasons[0], r.aim) for n, r in g.rules.items() if owner(n) == M.READER and r.sort == 'so'
                    and sum(g.faith[M.READER, n][:2]) >= 100]
    at = M.Groups(g, pairs)
    who = [a for a in g.of('agent') if a != M.READER]
    steps, links = {a: set() for a in who}, {a: set() for a in who}
    for n, r in g.rules.items():
        if owner(n) == M.READER or any(g.nodes[x].role == 'source' for x in r.reasons):
            continue
        a, unsaid = owner(n), r.text.lower().startswith('unsaid:')
        steps[a].add((str(M.key(g, at, n)), unsaid))
        links[a] |= {((at[x], *map(str, M.bearing(g, at, r, x))), unsaid) for x in r.reasons}
    out = {}
    for a in who:
        mine = [n for n in g.of('claim') if owner(n) == a]
        some = lambda ps: sum(any(n in p and owner(p[0]) != owner(p[1]) for p in ps) for n in mine)
        row = {'claims': (some(pairs), len(mine)), 'claims, or nearly': (some(near), len(mine))}
        for name, kind in (('steps', steps), ('links', links)):
            others = {s for b in who if b != a for s, _ in kind[b]}
            for part, want in (('', None), (', said', False), (', unsaid', True)):
                own = {s for s, u in kind[a] if want in (None, u)}
                row[name + part] = len(own & others), len(own)
        out[a] = row
    return out, (len(M.matches(g)), len(pairs))


if __name__ == '__main__':
    load = lambda f: pathlib.Path(f).read_text(encoding='utf-8')
    rows, merged = measure([read(load(f)) for f in sys.argv[2:]], load(sys.argv[1]))
    for a, row in rows.items():
        print(a + ': ' + '; '.join(f'{k} {x}/{n}' for k, (x, n) in row.items()))
    print(f'{merged[0]} of {merged[1]} same pairs count as one')

"""The accuracy bench: scores readings against answers written down beforehand (cases.json), by fixed rules.

  python tests/readings/score.py STORE.db ...                          readings made just now
  python tests/readings/score.py tests/readings/recorded/*.json         the recorded ones, read into the engine again

Each file holds one reader's readings of the texts in cases.json. A reading that the reader replaced does not count.
A text with several points can have several readings; the one that fits the written answer best is scored.
Readers choose their own words, so exact forms are not compared. What is compared does not depend on them:
which of the writer's words became the point and the reasons, and what proves the point.
"""
import json
import sys
from pathlib import Path

import z3

sys.path.insert(0, str(Path(__file__).parents[2]))
from engine.__main__ import load                            # noqa: E402
from engine import exact                                    # noqa: E402
from engine.machine import Machine, _flat                   # noqa: E402

CASES = json.loads((Path(__file__).parent / 'cases.json').read_text(encoding='utf-8'))
CHECKS = {
    'point': 'the main point is the right one',
    'reasons': "every one of the writer's reasons is there",
    'nothing extra': "nothing else is presented as the writer's reason",
    'proved': 'the reasons, with the added ones, prove the point',
    'needed': "that proof needs every one of the writer's reasons",
    'link': "the writer's own reasons are enough, or not, as they should be",
    'against': 'what the writer grants against the point is recorded as speaking against it',
    'answered': "where the writer's own reasons answer it, it is recorded as answered",
    'agree': 'the reasons for the point do not contradict each other',
}


def alike(a, b):
    """Do two quotes point at the same words: does one hold most of the words of the shorter one, in one piece?"""
    a, b = (_flat(x).strip('.,;: ') for x in (a, b))
    short, long = sorted((a, b), key=len)
    return short in long and len(short.split()) >= min(3, len(long.split())) or \
        len(set(short.split()) & set(long.split())) >= 0.75 * len(set(long.split()))


def failed(result):
    return [k for k, ok in result['checks'].items() if not ok]


def score(machine, case):
    text = next((t for t in machine.store.all('SELECT * FROM texts') if _flat(t['body']) == _flat(case['text'])), None)
    args = machine.store.all('SELECT * FROM arguments WHERE text_id=? AND NOT replaced ORDER BY id DESC', text['id']) if text else []
    return min((score_one(machine, case, a) for a in args), key=lambda r: len(failed(r)), default=None)


def score_one(machine, case, arg):
    items = machine.store.all('SELECT * FROM items WHERE argument_id=?', arg['id'])
    st = machine._parsed()
    steps = machine._steps(arg['id'])
    quotes = machine._wordings(arg['point'], arg)
    mine = [i for i in items if i['kind'] == 'writer']
    granted = {r for s in steps if s['against'] for r in s['reasons']}
    every, steps = steps, [s for s in steps if not s['against']]
    in_steps = {r for s in steps for r in s['reasons']}
    used = [i for i in mine if i['statement_id'] in in_steps]
    circle = arg['point'] in machine._circle(steps)
    said = [w for s in in_steps for w in machine._wordings(s, arg)]
    pool = {i['id']: st[i['statement_id']] for i in items if i['statement_id'] in in_steps}
    proofs = exact.smallest_sets(pool, st[arg['point']])
    needed = set().union(*proofs) if proofs else set()
    needed_quotes = [w for i in items if i['id'] in needed for w in [i['words'], *machine._wordings(i['statement_id'], arg)]]
    own = exact.proves([st[i['statement_id']] for i in used], st[arg['point']])
    link = 'circle' if circle else 'forces' if own else 'lifts'
    out = {
        'point': any(alike(q, p) for q in quotes for p in case['point']),
        'reasons': all(any(alike(q, w) for w in said) for q in case['reasons']),
        'nothing extra': all(any(alike(i['words'], q) for q in case['reasons'] + case['allowed']) for i in used),
        'link': case['link'] in (link, 'either'),
        'agree': not exact.proves([st[r] for r in in_steps], z3.BoolVal(False)),
    }
    if case.get('against'):
        out['against'] = all(any(alike(q, w) for s in granted for w in machine._wordings(s, arg)) for q in case['against'])
        out['answered'] = case['answered'] in (None, all(
            bool(machine._answered(s, every, st, machine._added(arg['id']))) for s in every if s['against']))
    if case['link'] != 'circle':
        out['proved'] = bool(proofs)
        out['needed'] = all(any(alike(q, w) for w in needed_quotes) for q in case['reasons'])
    return {'argument': arg['id'], 'checks': out, 'added': sum(i['kind'] == 'added' for i in items)}


def open_readings(path):
    if Path(path).suffix != '.json':
        return Machine(path)
    machine = Machine(':memory:')
    load(machine, path)
    return machine


def main(paths):
    readers = [(Path(p).stem, open_readings(p)) for p in paths]
    good = total = 0
    for name, m in readers:
        if not m.store.all('SELECT id FROM texts'):
            sys.exit(f'{name} holds no texts.')
    print(f"{'text':<16}" + ''.join(f'{n:<34}' for n, _ in readers))
    for case in CASES:
        row = []
        for _, m in readers:
            r = score(m, case)
            if r is None:
                row.append('-')
                continue
            bad = failed(r)
            good, total = good + (not bad), total + 1
            row.append(('all right' if not bad else 'not: ' + ', '.join(bad)) + f" ({r['added']} added)")
        print(f"{case['id']:<16}" + ''.join(f'{x:<34}' for x in row))
    print(f'\n{good} of {total} readings pass every check.')


if __name__ == '__main__':
    main(sys.argv[1:])

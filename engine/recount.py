"""Agda counts a small map again, with the rules in rules/Rules.agda, and is compared with the machine's answer."""
import itertools
import math
import os
import re
import shutil
import subprocess
import tempfile
from fractions import Fraction

RULES = os.path.join(os.path.dirname(__file__), 'rules', 'Rules.agda')
MOST_ITEMS, MOST_COUNTS = 10, 256


def recount(result):
    """Says in words whether Agda agrees. Agda is given the smallest proving sets; that Z3 found all of them
    and that each really proves its point is not checked here."""
    if not result:
        return 'There is no map yet. Work it out first.'
    if result['status'] == 'not worked out':
        return 'There is no answer to recount.'
    if not shutil.which('agda'):
        return 'Agda is not installed, so nothing was recounted.'
    p = result['proofs']
    ranges = {int(k): v for k, v in p['ranges'].items()}
    ranged = [k for k, (l, h) in ranges.items() if l != h]
    if len(ranges) > MOST_ITEMS or 2 ** len(ranged) > MOST_COUNTS:
        return f'Too large for Agda to count: {len(ranges)} items, {len(ranged)} of them with a range.'
    number = {k: n for n, k in enumerate(ranges)}
    total = 100 * math.lcm(*[Fraction(str(x)).denominator for r in ranges.values() for x in r])
    ends = list(itertools.product(*[sorted(set(r)) for r in ranges.values()]))
    counts = _run([number[k] for k in ranges], total, ends,
                  [[[number[k] for k in s] for s in p[part]] for part in ('clashes', 'proving', 'opposing')],
                  [(number[int(k)], [number[j] for j in s]) for k, sets in p.get('against', {}).items() for s in sets])
    left = [(pro, con, every) for pro, con, every in counts if every]
    if not left:
        agda = None
    else:
        agda = [100 * min(Fraction(a, n) for a, _, n in left), 100 * (1 - min(Fraction(b, n) for _, b, n in left))]
    told = result.get('faith')
    if agda is None or told is None:
        agree = agda is None and told is None
    else:                       # the machine rounds outwards to one decimal
        agree = 0 <= agda[0] - Fraction(str(told[0])) < Fraction(1, 10) and 0 <= Fraction(str(told[1])) - agda[1] < Fraction(1, 10)
    said = 'no combination is left' if agda is None else f'{float(agda[0]):.3f} to {float(agda[1]):.3f}%'
    return f"{'Agda agrees' if agree else 'AGDA DISAGREES'}: {said}, over {len(ends)} counts."


def _run(items, total, ends, sets, against):
    def lst(xs):
        return '(' + ' ∷ '.join([*map(str, xs), '[]']) + ')'
    clashes, proving, opposing = (lst([lst(s) for s in part]) for part in sets)
    doubts = lst([f'({i} , {lst(s)})' for i, s in against])
    rows = [lst([f'({i} , {int(Fraction(str(p)) * total / 100)})' for i, p in zip(items, e)]) for e in ends]
    code = ('{-# OPTIONS --safe --without-K #-}\nmodule Recount where\nopen import Rules\nopen import Agda.Builtin.List\n'
            f'answers = map (Faith.count {total} {doubts} {clashes} {proving} {opposing})\n  {lst(rows)}\n')
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(RULES, d)
        with open(os.path.join(d, 'Recount.agda'), 'w', encoding='utf-8') as f:
            f.write(code)
        ask = 'IOTCM "Recount.agda" None Indirect (Cmd_load "Recount.agda" [])\n' \
              'IOTCM "Recount.agda" None Indirect (Cmd_compute_toplevel DefaultCompute "answers")\n'
        out = subprocess.run(['agda', '--interaction'], input=ask, cwd=d, capture_output=True, text=True,
                             encoding='utf-8', timeout=300, env={**os.environ, 'LC_ALL': 'C.UTF-8'}).stdout
    normal = re.search(r'\*Normal Form\*" "((?:[^"\\]|\\.)*)"', out)
    if not normal:
        raise RuntimeError(f'Agda did not answer:\n{out[-2000:]}')
    found = [tuple(map(int, t)) for t in re.findall(r'(\d+) , (?:\()?(\d+) , (\d+)', normal.group(1).replace('\\n', ' '))]
    if len(found) != len(ends):
        raise RuntimeError(f'Agda gave {len(found)} answers for {len(ends)} questions.')
    return found

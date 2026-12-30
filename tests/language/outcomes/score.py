"""Scores the verdicts against what happened. The plan it follows is in README.md, written before any outcome was opened.

    python tests/language/outcomes/score.py open PATH-TO-forecastbench-datasets     writes outcomes.json, once every chain is in
    python tests/language/outcomes/score.py report
"""
import json
import random
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]

from language.form import read                      # noqa: E402
from language.passes import Pass, learn             # noqa: E402
from packet import QUESTIONS, whole                 # noqa: E402

ROUNDS = 'abcd'
SHUFFLES, RESAMPLES = 200, 10000


def open_outcomes(folder, rounds=ROUNDS):
    """An outcome counts if it is settled as yes or no by the last day of its round. The others are left out and counted."""
    from choose import ROUNDS as DAYS
    out = {}
    for r in rounds:
        day, last = DAYS[r][:2]
        rows = json.loads((Path(folder) / f'datasets/resolution_sets/{day}_resolution_set.json').read_text())['resolutions']
        for code, q in QUESTIONS.items():
            if code[0] != r:
                continue
            fits = [x for x in rows if x['id'] == q['id'] and x['source'] == q['source'] and x['resolved']
                    and (x['resolution_date'] <= last if q['kind'] == 'market' else x['resolution_date'] == q['known_by'])]
            out[code] = int(fits[0]['resolved_to']) if len(fits) == 1 and fits[0]['resolved_to'] in (0, 1) else None
    return out


# ---------- verdicts

@lru_cache(None)
def text(code):
    return whole(code)


def graph(code, records):
    g = read(text(code))
    g.records = {n: v for n, v in records.items() if n in g.nodes}
    return g


def verdict(code, records):
    a = Pass(graph(code, records), focus={'yes'}).of('yes')
    return (a.low, a.high) if a else (0., 1.)


def carry(outcomes, codes, records):
    """The records after one round. Only the general rules come back in later questions, so only their records are carried."""
    general = [n for n in read(text(codes[0])).rules if n in RULES]
    now = dict(records)
    for c in codes:
        if outcomes.get(c) is None:
            continue
        g = graph(c, records)                       # one round is learned from together: its questions were open at the same time
        before = dict(g.records)
        learn(g, 'yes', 100 * outcomes[c], 100 * outcomes[c])
        for n in general:
            was, new = before.get(n, (0., 0.)), g.records.get(n, (0., 0.))
            old = now.get(n, (0., 0.))
            now[n] = old[0] + new[0] - was[0], old[1] + new[1] - was[1]
    return now


def in_turn(outcomes, rounds):
    """Each round's verdicts, given only what earlier rounds taught."""
    records, out = {}, {}
    for r in rounds:
        for c in rounds[r]:
            out[c] = verdict(c, records)
        records = carry(outcomes, rounds[r], records)
    return out, records


# ---------- scores

mid = lambda v: (v[0] + v[1]) / 2
brier = lambda p, y: (p - y) ** 2
mean = lambda xs: sum(xs) / len(xs)


def spread(values, codes):
    """95% of the means when whole events, not single questions, are drawn again."""
    groups = {}
    for c in codes:
        groups.setdefault(QUESTIONS[c]['event'] if QUESTIONS[c]['kind'] == 'market' else c, []).append(values[c])
    groups, draw, means = list(groups.values()), random.Random(1), []
    for _ in range(RESAMPLES):
        got = [v for g in draw.choices(groups, k=len(groups)) for v in g]
        means.append(mean(got))
    means.sort()
    return means[RESAMPLES // 40], means[-RESAMPLES // 40]


def holds(verdicts, outcomes, codes):
    """Do the ranges hold? The share of yes must lie between the mean low end and the mean high end, give or take two standard errors."""
    if not codes:
        return None
    low, high, share = (mean([x(c) for c in codes]) for x in (lambda c: verdicts[c][0], lambda c: verdicts[c][1], lambda c: outcomes[c]))
    error = 2 * mean([mid(verdicts[c]) * (1 - mid(verdicts[c])) for c in codes]) ** .5 / len(codes) ** .5
    return dict(n=len(codes), low=low, high=high, yes=share, give=error, holds=low - error <= share <= high + error)


def report():
    global RULES
    RULES = set(read('agent claude ""\n' + (HERE / 'rules.txt').read_text(encoding='utf-8')).rules)
    outcomes = json.loads((HERE / 'outcomes.json').read_text())
    direct = {c: float(p) / 100 for f in sorted((HERE / 'direct').glob('*.txt')) for c, p in (x.split()[:2] for x in f.read_text().splitlines() if x.strip())}
    rounds = {r: [c for c in QUESTIONS if c[0] == r and (HERE / f'chains/{c}.txt').exists()] for r in ROUNDS}
    codes = [c for r in ROUNDS for c in rounds[r] if outcomes.get(c) is not None]
    later = [c for c in codes if c[0] != 'a']
    fresh = {c: verdict(c, {}) for r in rounds for c in rounds[r]}
    learned, records = in_turn(outcomes, rounds)
    print(len(codes), 'questions settled;', sum(len(v) for v in rounds.values()) - len(codes), 'left out')

    def line(name, p, among):
        ps = {c: brier(p[c], outcomes[c]) for c in among}
        lo, hi = spread(ps, among)
        print(f'  {name:28} {mean(list(ps.values())):.3f}  ({lo:.3f} to {hi:.3f})  n={len(among)}')
        return ps

    print('\n1. Do the verdicts hold up? Brier score, lower is better, 0.25 is a coin')
    a = line('chains, midpoint', {c: mid(fresh[c]) for c in codes}, codes)
    b = line('same AI, one number', direct, codes)
    kinds = {}
    for c in codes:                                 # how often this kind came out yes in earlier rounds, starting from a half
        seen = [outcomes[x] for x in codes if x[0] < c[0] and QUESTIONS[x]['kind'] == QUESTIONS[c]['kind']]
        kinds[c] = (sum(seen) + 1) / (len(seen) + 2)
    line('how often this kind is yes', kinds, codes)
    market = [c for c in codes if QUESTIONS[c]['kind'] == 'market']
    if market:
        line('markets only: price', {c: float(QUESTIONS[c]['value']) for c in market}, market)
        line('markets only: chains', {c: mid(fresh[c]) for c in market}, market)
        line('markets only: one number', direct, market)
    print('  chains minus one number: {:+.3f} ({:+.3f} to {:+.3f})'.format(mean([a[c] - b[c] for c in codes]), *spread({c: a[c] - b[c] for c in codes}, codes)))
    for name, group in (('all', codes), ('leaning yes', [c for c in codes if mid(fresh[c]) > .5]), ('leaning no', [c for c in codes if mid(fresh[c]) < .5])):
        print('  ranges,', name, holds(fresh, outcomes, group))

    print('\n2. Does learning help? Rounds b to d')
    f = line('without learning', {c: mid(fresh[c]) for c in later}, later)
    g = line('with learning', {c: mid(learned[c]) for c in later}, later)
    gain = mean([g[c] - f[c] for c in later])
    print('  with minus without: {:+.4f} ({:+.4f} to {:+.4f})'.format(gain, *spread({c: g[c] - f[c] for c in later}, later)))
    for name, group in (('all', later), ('leaning yes', [c for c in later if mid(learned[c]) > .5]), ('leaning no', [c for c in later if mid(learned[c]) < .5])):
        print('  ranges after learning,', name, holds(learned, outcomes, group))
    draw, worse = random.Random(2), 0
    for _ in range(SHUFFLES):                       # the same outcomes, dealt out at random within each round
        mixed = {}
        for r in rounds:
            mine = [c for c in rounds[r] if outcomes.get(c) is not None]
            mixed.update(zip(mine, draw.sample([outcomes[c] for c in mine], len(mine))))
        other, _ = in_turn(mixed, rounds)
        worse += mean([brier(mid(other[c]), outcomes[c]) - f[c] for c in later]) > gain
    print(f'  better than learning from shuffled outcomes in {100 * worse / SHUFFLES:.0f}% of {SHUFFLES} shuffles')
    print('\nRecords of the general rules')
    for n, (h, x) in sorted(records.items()):
        print(f'  {n:12} {h:.1f} held, {x:.1f} failed')


RULES = set()

if __name__ == '__main__':
    if sys.argv[1] == 'open':
        missing = [c for c in QUESTIONS if c[0] in ROUNDS and not (HERE / f'chains/{c}.txt').exists()]
        if missing:
            sys.exit(f'{len(missing)} chains are still missing. Outcomes stay closed until every chain is in.')
        (HERE / 'outcomes.json').write_text(json.dumps(open_outcomes(sys.argv[2]), indent=1) + '\n')
    else:
        report()

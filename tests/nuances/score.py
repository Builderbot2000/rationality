"""Scores runs in which an argument grew by one factor at a time, against what `ladders.json` expected beforehand.

    python tests/nuances/score.py                   score every run in runs/
    python tests/nuances/score.py runs/NAME.json    show one run, factor by factor
    python tests/nuances/score.py --replay          put every recorded call into the engine as it is now, and score that
    python tests/nuances/score.py --types           score by type of remark; can go with --replay

A run holds, for each step, what the reader called (`calls`, where that was recorded), the answer, and what was
undone by hand. Step 0 is the text alone; step 3 is the answer after the third factor."""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from engine.exact import Refused                            # noqa: E402
from engine.machine import Machine                          # noqa: E402

LADDERS = json.loads((HERE / 'ladders.json').read_text(encoding='utf-8'))
WON_BACK = 0.6                  # the least share of a loss that taking its cause away must win back
CLOSE = 0.05                    # ranges are given to one decimal, so this is "no change at all"


def ladder(name):
    return next(l for l in LADDERS['ladders'] if l['id'] == name)


def commitments(ladder):
    return LADDERS['commitments'] + ladder.get('commitments', [])


def went(before, after):
    return 'same' if abs(after - before) <= CLOSE else 'up' if after > before else 'down'


def fits(expected, way):
    return way != expected[4:] if expected.startswith('not ') else way == expected


def won_back(there, before, after):
    """The share of what was lost that came back, at the end of the range that had lost most."""
    end = max((0, 1), key=lambda e: abs(there[e] - before[e]))
    lost = there[end] - before[end]
    return 1.0 if abs(lost) <= CLOSE else (after[end] - before[end]) / lost


def score(run):
    """For each factor, the list of what went wrong. An empty list is a pass."""
    steps, out = run['steps'], []
    for k, factor in enumerate(ladder(run['ladder'])['factors'], 1):
        wrong, now, before = [], steps[k] if k < len(steps) else {}, steps[k - 1] if k <= len(steps) else {}
        if now.get('by_hand'):
            wrong.append('by hand')
        if not now.get('faith'):
            out.append(wrong + ['no answer'])
            continue
        if not before.get('faith'):
            out.append(wrong + ['nothing to compare with'])
            continue
        ways = [went(b, a) for b, a in zip(before['faith'], now['faith'])]
        wrong += [f'{end} went {way}, expected {factor[end]}' for end, way in zip(('low', 'high'), ways) if not fits(factor[end], way)]
        if factor.get('moves') and ways == ['same', 'same']:
            wrong.append('nothing moved')
        there = steps[factor['back_to']].get('faith') if 'back_to' in factor else None
        if there and won_back(there, before['faith'], now['faith']) < WON_BACK:
            wrong.append(f"won back only {won_back(there, before['faith'], now['faith']):.0%}")
        out.append(wrong)
    return out


def replay(run, until=None):
    """The same calls, put into a fresh store of the engine as it is now."""
    machine, l, steps = Machine(':memory:'), ladder(run['ladder']), []
    for c in commitments(l):
        machine.declare_commitment(c['words'], c['low'], c['high'], 'the user', covers=c.get('covers'))
    machine.take_in(text=l['text'], title=l['title'])
    for step in run['steps'][:until]:
        for what, given in step['calls']:
            try:
                getattr(machine, what)(**given)
            except Refused:
                pass                                        # refused then, too: the reader tried again
        found = machine.work_out(machine.overview()['arguments'][0]['id'])
        steps.append({**step, 'status': found['status'], 'faith': found.get('faith')})
    return {**run, 'steps': steps}


def show(run):
    says = ['The text alone', *[f['say'] for f in ladder(run['ladder'])['factors']]]
    for k, (say, wrong) in enumerate(zip(says, [[], *score(run)])):
        faith = run['steps'][k].get('faith') if k < len(run['steps']) else None
        print(f"{k:>3}  {'{:g} to {:g}%'.format(*faith) if faith else 'no answer':<16} {say}" + (f"\n{'':22}WRONG: {'; '.join(wrong)}" if wrong else ''))


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('--')]
    right, tried = Counter(), Counter()
    for path in [Path(n) for n in names] or sorted((HERE / 'runs').glob('*.json')):
        run = json.loads(path.read_text(encoding='utf-8'))
        if '--replay' in sys.argv:
            if 'calls' not in run['steps'][0]:
                continue
            run = replay(run)
        results = score(run)
        types = [f['type'] for f in ladder(run['ladder'])['factors']]
        tried.update(types)
        right.update(t for t, wrong in zip(types, results) if not wrong)
        print(f"{path.stem:<32} {sum(not w for w in results):>2} of {len(results)} factors right")
        if names:
            show(run)
    if '--types' in sys.argv:
        for t in LADDERS['types']:
            print(f"{t['id']:<14}{right[t['id']]:>3} of {tried[t['id']]:<4}{t['means']}")


if __name__ == '__main__':
    main()

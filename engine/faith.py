"""Degrees of faith (probabilistic argumentation). Serves jobs 7 to 10.

Each item either can be relied on or cannot, with a chance given as a range. Every combination of items is one
possible situation. Within one situation:
  - an item is set aside when other items speak against relying on it, unless those are set aside themselves.
    This is Dung's grounded semantics: what stands is what can be defended, starting from what nothing attacks;
  - if the items that are left clash, the situation is thrown out.
Faith in a point is then:
  low  = the lowest chance that the items that are left prove the point,
  high = 1 minus the lowest chance that they prove its opposite.
Nothing travels step by step: situations are counted, so there is one answer in any order.

A "set" below is a smallest set of items that proves something. `against` maps an item to the sets that prove
that it cannot be relied on. The situations are not listed one by one but held in a decision diagram, a known way
to write down a yes-or-no function so that situations that end alike are kept once (`dd`).
"""
import time
from functools import lru_cache, reduce

import numpy as np
from dd.bdd import BDD

from .exact import NotWorkedOut

SECONDS = 20             # for one question
PIECES = 200_000         # of one diagram
EXACT = 1e-14            # what rounding may be off by


def near(start, clashes, against):
    """The items that can bear on the start items: what speaks against them, and the clashes they share an item
    with, directly or through others. The rest is independent of the question, so it cancels out."""
    def behind(items):
        items, left = set(items), list(items)
        while left:
            for s in against.get(left.pop(), ()):
                left += s - items
                items |= s
        return items
    reach, left = behind(start), [behind(c) for c in clashes]
    while True:
        more = [c for c in left if c & reach]
        if not more:
            return reach
        reach = reach.union(*more)
        left = [c for c in left if c not in more]


TOO_MANY = ('The chances could not be worked out within the limits: too many uncertain items bear on the point at once. '
            'Fewer of them, or some held as certain, would help.')


def lowest_chance(sets, clashes, ranges, against={}):
    """The lowest chance, over every setting inside the ranges, that some set can be relied on in full.
    Returns None if no setting leaves a possible situation."""
    sets = [s for s in sets if not any(c <= s for c in clashes)]
    if not sets:
        return 0.0
    items = sorted(near(set().union(*sets), clashes, against))
    try:
        diagram = _diagram(tuple(items), frozenset(sets), frozenset(c for c in clashes if c <= set(items)),
                           frozenset((i, frozenset(against[i])) for i in items if against.get(i)))
    except RuntimeError as full:                            # dd gives up at PIECES
        raise NotWorkedOut(TOO_MANY) from full
    return _lowest_share(diagram, np.array([ranges[i] for i in items], float))


@lru_cache(maxsize=256)
def _diagram(items, sets, clashes, against):
    """Every situation, sorted into three: the items left prove the point (1), they do not (2), they clash (0).
    Returns rows (item, row if it cannot be relied on, row if it can), each after the rows it names. Rows 0 to 2
    are the three endings, and the last row is where to start."""
    d, against = BDD(), dict(against)
    d.max_nodes = PIECES
    d.declare(*map(str, items))
    true, false = d.true, d.false                           # the opposite of a function is its number with a minus
    on = {i: d.var(str(i)) for i in items}

    def holds(groups, live):
        whole = [reduce(lambda a, i: d.apply('and', a, live[i]), s, true) for s in groups]
        return reduce(lambda a, b: d.apply('or', a, b), whole, false)

    def safe(live):
        return {i: d.apply('and', on[i], -holds(against[i], live)) if i in against else on[i] for i in on}
    live = {i: false if i in against else on[i] for i in on}
    while (after := safe(safe(live))) != live:              # Dung's rounds, from what nothing attacks
        live = after
    possible, proved = -holds(clashes, live), holds(sets, live)
    rows, known = [None] * 3, {}

    def row(yes, no):
        if yes == true or no == true or yes == no == false:
            return 1 if yes == true else 2 if no == true else 0
        if (yes, no) not in known:
            level = min(d.succ(yes)[0], d.succ(no)[0])
            ways = [[f, f] if d.succ(f)[0] > level else [g if f > 0 else -g for g in d.succ(f)[1:]] for f in (yes, no)]
            down, up = map(row, *ways)
            rows.append((level, down, up))
            known[yes, no] = len(rows) - 1
        return known[yes, no]
    return rows, row(d.apply('and', possible, proved), d.apply('and', possible, -proved))


def _lowest_share(diagram, ranges):
    """The lowest share of the possible situations that prove the point.

    The share is a ratio of two sums, each linear in one item's chance taken alone, so its lowest value lies where
    every item is at an end of its range. A first good setting is found item by item. Then every other setting is
    ruled out in whole boxes (branch and bound): a box is split until its bound shows that it holds nothing lower."""
    rows, start = diagram
    if start < 3:
        return [None, 1.0, 0.0][start]

    def share(chances):                                     # one setting in each column
        value = [np.zeros((2, chances.shape[1])) for _ in range(3)] + [None] * (len(rows) - 3)
        value[1][0], value[2][1] = 1, 1
        for n, (i, down, up) in enumerate(rows[3:], 3):
            value[n] = value[down] + chances[i] * (value[up] - value[down])
        proved, not_proved = value[start]
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(proved + not_proved > 0, proved / (proved + not_proved), np.inf)

    def bound(low, high, best):
        """For each box, no setting in it brings (1 - best) * proved - best * not proved below this. Also the item to
        split on, or -1 when one setting reaches the bound, and that setting."""
        boxes = np.arange(low.shape[1])
        value = [np.full(len(boxes), v) for v in (0.0, 1 - best, -best)] + [None] * (len(rows) - 3)
        pull = np.zeros((2, *low.shape))                    # how much each item's low and high end are wanted
        for n, (i, down, up) in enumerate(rows[3:], 3):
            step = value[up] - value[down]
            value[n] = value[down] + np.where(step < 0, high[i], low[i]) * step
            pull[0, i] += np.maximum(step, 0)
            pull[1, i] += np.maximum(-step, 0)
        torn = np.where(high > low, pull.min(axis=0), 0)
        split = torn.argmax(axis=0)
        return value[start], np.where(torn[split, boxes] > 0, split, -1), np.where(pull[1] > pull[0], high, low)

    at = ranges.mean(axis=1)
    best = share(at[:, None])[0]
    if best == np.inf:
        return None
    while True:
        for i in range(len(ranges)):
            tries = np.repeat(at[:, None], 2, axis=1)
            tries[i] = ranges[i]
            at = tries[:, share(tries).argmin()]
        if (now := share(at[:, None])[0]) >= best - EXACT:
            break
        best = now
    best, stop = min(best, now), time.monotonic() + SECONDS
    boxes, at_once = [(ranges[:, :1], ranges[:, 1:])], max(1, min(4096, 4_000_000 // len(rows)))
    while boxes:
        if time.monotonic() > stop:
            raise NotWorkedOut(TOO_MANY)
        low, high = boxes.pop()
        if low.shape[1] > at_once:
            boxes.append((low[:, at_once:], high[:, at_once:]))
            low, high = low[:, :at_once], high[:, :at_once]
        least, split, setting = bound(low, high, best)
        best = min(best, share(setting).min())
        left = (least < -EXACT) & (split >= 0)
        if left.any():
            low, high, split = low[:, left], high[:, left], split[left]
            here = np.arange(len(split))
            below, above = high.copy(), low.copy()
            below[split, here], above[split, here] = low[split, here], high[split, here]
            boxes.append((np.hstack([low, above]), np.hstack([below, high])))
    return float(min(1.0, max(0.0, best)))


def certain_clash(clashes, ranges, against={}):
    """The clashes in which every item is indisputable and is sure to stand."""
    return [c for c in clashes if all(ranges[i][0] == 1 for i in c)
            and lowest_chance([c], [], ranges, against) > 1 - 1e-9]


def faith(proving, opposing, clashes, ranges, against={}):
    """(low, high), or None when indisputable items clash and no situation is left."""
    low = lowest_chance(proving, clashes, ranges, against)
    high = lowest_chance(opposing, clashes, ranges, against)
    return None if low is None or high is None else (low, 1 - high)

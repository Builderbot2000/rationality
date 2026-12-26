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

Before counting, items that act as one are taken together, which changes no answer (`_smaller`).

A "set" below is a smallest set of items that proves something. `against` maps an item to the sets that prove
that it cannot be relied on. Small maps are counted by listing every situation, large ones by Ganak.
"""
import itertools
from functools import lru_cache
from graphlib import CycleError, TopologicalSorter

import numpy as np

try:
    from pyganak import WeightedCounter
except ImportError:            # Ganak has no Windows package
    WeightedCounter = None

from .exact import NotWorkedOut

LIST_UP_TO = 22          # uncertain items left after `_smaller`; each one doubles the list of situations
MOST_ENDS = 12           # for Ganak: items tried at both ends of their range; each one doubles the number of counts


def _uncertain(item, ranges):
    return ranges[item] not in ((0, 0), (1, 1))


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
        left = [c for c in left if not c & reach]


def lowest_chance(sets, clashes, ranges, against={}):
    """The lowest chance, over every setting inside the ranges, that some set can be relied on in full.

    The lowest value lies at the ends of the ranges: the share is a ratio of two sums, each linear in one item's
    chance taken alone. Ends that leave no possible situation are skipped; next to them the share is constant
    along each range, so nothing is missed. Returns None if every setting is impossible."""
    sets = [s for s in sets if not any(c <= s for c in clashes)]
    if not sets:
        return 0.0
    items = near(set().union(*sets), clashes, against)
    items, sets, clashes, ranges, against = _smaller(items, sets, [c for c in clashes if c <= items], ranges, against)
    count = _by_listing if sum(_uncertain(i, ranges) for i in items) <= LIST_UP_TO else _by_ganak
    found = [proven / possible for proven, possible in count(items, sets, clashes, ranges, against) if possible > 0]
    return min(1.0, max(0.0, min(found))) if found else None


# ---- fewer items, same answer ----

def _smaller(items, sets, clashes, ranges, against):
    """Take items together that act as one. These are the usual reductions for the reliability of a network:
      in a row:     items that only ever occur together hold when all of them do;
      side by side: items that can stand in for each other everywhere hold when any of them does;
      a dead end:   what speaks against one item only, and does nothing else, is worked into that item's chance.
    Each is exact, and a product or its complement is lowest and highest at the ends of the ranges."""
    ranges = {i: tuple(ranges[i]) for i in items}
    groups = {'sets': set(sets), 'clashes': set(clashes), **{i: set(against[i]) for i in items if against.get(i)}}

    def together(found, joined):
        first, *rest = sorted(found)
        for r in rest:
            ranges[first] = tuple(joined(a, b) for a, b in zip(ranges[first], ranges.pop(r)))
        return set(rest)

    while True:
        free = [i for i in ranges if i not in groups]
        row, side = {}, {}
        for i in free:
            row.setdefault(frozenset((g, s) for g, ss in groups.items() for s in ss if i in s), []).append(i)
            side.setdefault(frozenset((g, s - {i}) for g, ss in groups.items() for s in ss if i in s), []).append(i)
        gone = next((together(f, lambda a, b: a * b) for f in row.values() if len(f) > 1), None)
        if gone:
            for g in groups:
                groups[g] = {s - gone for s in groups[g]}
            continue
        gone = next((together(f, lambda a, b: 1 - (1 - a) * (1 - b)) for f in side.values() if len(f) > 1), None)
        if gone:
            for g in groups:
                groups[g] = {s for s in groups[g] if not s & gone}
            continue
        for d in [g for g in groups if g not in ('sets', 'clashes')]:
            doubters = set().union(*groups[d])
            if not any(i in groups for i in doubters) and not any(s & doubters for g, ss in groups.items() if g != d for s in ss):
                most, least = ([held / every for held, every in _by_listing(
                    sorted(doubters), groups[d], [], {i: (ranges[i][end],) * 2 for i in doubters}, {})][0] for end in (1, 0))
                ranges[d] = (ranges[d][0] * (1 - most), ranges[d][1] * (1 - least))
                for i in doubters:
                    del ranges[i]
                del groups[d]
                break
        else:
            return (sorted(ranges), list(groups.pop('sets')), list(groups.pop('clashes')), ranges, groups)


# ---- small maps: list every situation ----

def _holds(sets, live, nothing):
    out = nothing
    for s in sets:
        out = out | np.logical_and.reduce([live[i] for i in s])
    return out


def _left_standing(on, against, nothing):
    def safe(live):
        return {i: on[i] & ~_holds(against.get(i, ()), live, nothing) for i in on}
    live = {i: nothing if against.get(i) else on[i] for i in on}
    while True:
        after = safe(safe(live))
        if all((after[i] == live[i]).all() for i in on):
            return live
        live = after


@lru_cache(maxsize=64)
def _situations(items, sets, clashes, against):
    """Two tables over every situation, one axis for each item (0: not to be relied on, 1: to be relied on):
    where the items left prove the point, and where they prove nothing about it but do not clash either. With
    them, for each item, which end of its range gives the lowest share: 0, 1, or None if both must be tried."""
    n = len(items)
    row = np.arange(2 ** n)
    nothing = np.zeros(len(row), bool)
    live = _left_standing({i: (row >> k) & 1 == 1 for k, i in enumerate(reversed(items))}, dict(against), nothing)
    possible, proven = ~_holds(clashes, live, nothing), _holds(sets, live, nothing)
    proven, rest = (t.reshape((2,) * n) for t in (possible & proven, possible & ~proven))

    def end(axis):
        (p0, p1), (r0, r1) = ((t.take(0, axis), t.take(1, axis)) for t in (proven, rest))
        if (p0 <= p1).all() and (r1 <= r0).all():
            return 0                    # relying on it only ever helps
        return 1 if (p1 <= p0).all() and (r0 <= r1).all() else None
    return proven, rest, [end(a) for a in range(n)]


def _by_listing(items, sets, clashes, ranges, against):
    proven, rest, best = _situations(tuple(items), frozenset(sets), frozenset(clashes),
                                     frozenset((i, frozenset(s)) for i, s in against.items()))

    def add_up(best):                   # one total for each way to set the ranges at the ends to be tried
        ends = [sorted(set(ranges[i])) if b is None else [ranges[i][b]] for i, b in zip(items, best)]
        totals, left = [proven.astype(float), rest.astype(float)], list(range(len(items)))
        for axis in sorted(left, key=lambda a: len(ends[a])):       # one end first: that halves the tables
            at = left.index(axis)
            left.remove(axis)
            totals = [np.stack([(1 - p) * t.take(0, at) + p * t.take(1, at) for p in ends[axis]], -1) for t in totals]
        return [(p, p + r) for p, r in zip(*(t.ravel().tolist() for t in totals))]
    found = add_up(best)
    # An end that leaves no possible situation says nothing. If that is all there is, try every end.
    return found if any(every > 0 for _, every in found) else add_up([None] * len(items))


# ---- large maps: the same situations, written as clauses for Ganak ----

def _clauses(items, against):
    """Clauses that say which items are left standing. Returns them, the literal of each item, and the last number."""
    number = {i: n for n, i in enumerate(items, 1)}
    clauses, new = [], itertools.count(len(items) + 1)

    def stands(i, literal):
        me, hit = next(new), []
        for s in against[i]:
            whole = next(new)
            clauses.extend([[-whole, literal[j]] for j in s] + [[whole, *[-literal[j] for j in s]], [-me, -whole]])
            hit.append(whole)
        clauses.extend([[-me, number[i]], [me, -number[i], *hit]])
        return me
    doubted = {i: {j for s in against[i] for j in s if against.get(j)} for i in items if against.get(i)}
    literal = dict(number)
    try:
        for i in TopologicalSorter(doubted).static_order():
            literal[i] = stands(i, literal)
    except CycleError:              # items that speak against each other in a ring: Dung's rounds, from below
        never = next(new)
        clauses.append([-never])
        literal = {**number, **dict.fromkeys(doubted, never)}
        for _ in range(2 * len(doubted)):
            literal = {**number, **{i: stands(i, literal) for i in doubted}}
    return clauses, literal, next(new) - 1


def _by_ganak(items, sets, clashes, ranges, against):
    if not WeightedCounter:
        raise NotWorkedOut(f'More than {LIST_UP_TO} uncertain items bear on the answer, which needs Ganak, and Ganak is not installed.')
    stirring = set().union(*clashes, *[s for i in items for s in against.get(i, ())], [i for i in items if against.get(i)])
    both = [i for i in items if i in stirring and ranges[i][0] != ranges[i][1]]
    if len(both) > MOST_ENDS:
        raise NotWorkedOut(f'{len(items)} separate uncertainties bear on the answer. Up to {LIST_UP_TO} can always be worked out, more only when '
                           f'few of them clash. Items switched off by the user, or held as certain, no longer count towards this.')
    base, literal, last = _clauses(items, {i: against[i] for i in items if against.get(i)})

    def none_of(groups, chances):
        c = WeightedCounter()
        c.new_vars(last)
        c.add_clauses(base + [[-literal[i] for i in s] for s in groups]
                      + [[n if chances[i] else -n] for n, i in enumerate(items, 1) if chances[i] in (0, 1)])
        for n in range(1, last + 1):
            p = chances[items[n - 1]] if n <= len(items) else 0
            c.set_lit_weight(n, p if 0 < p < 1 else 1.0)
            c.set_lit_weight(-n, 1 - p if 0 < p < 1 else 1.0)
        return c.count()
    chances = {i: ranges[i][0] for i in items}          # an item that is in no clash and no doubt can only help
    for ends in itertools.product(*[ranges[i] for i in both]):
        chances.update(zip(both, ends))
        possible = none_of(clashes, chances)
        yield possible - none_of([*clashes, *sets], chances), possible


def certain_clash(clashes, ranges, against={}):
    """The clashes in which every item is indisputable and is sure to stand."""
    return [c for c in clashes if all(ranges[i][0] == 1 for i in c)
            and lowest_chance([c], [], ranges, against) > 1 - 1e-9]


def faith(proving, opposing, clashes, ranges, against={}):
    """(low, high), or None when indisputable items clash and no situation is left."""
    low = lowest_chance(proving, clashes, ranges, against)
    high = lowest_chance(opposing, clashes, ranges, against)
    return None if low is None or high is None else (low, 1 - high)

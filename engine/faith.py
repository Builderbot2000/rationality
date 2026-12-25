"""Degrees of faith (probabilistic argumentation), counted by Ganak. Serves jobs 7 to 10.

Each item either can be relied on or cannot, with a chance given as a range. A combination of items that
clashes is thrown out. Faith in a point is then:
  low  = the lowest chance that the items that can be relied on prove the point,
  high = 1 minus the lowest chance that they prove its opposite.
Nothing travels step by step: combinations are counted, so there is one answer in any order.

A "set" below is a smallest set of items that proves something. `chances` maps an item to a number.
"""
import itertools

try:
    from pyganak import WeightedCounter
except ImportError:            # Ganak has no Windows package; the plain count below is exact too, only slower
    WeightedCounter = None

from .exact import NotWorkedOut

GANAK_FROM = 20                # below this many items the plain count is faster than starting Ganak
MOST_ENDS = 12                 # ranged items in clashes; each one doubles the number of counts


def _simplest(sets, chances):
    """Leave out items that are certain, sets that cannot happen, and sets that contain a smaller one."""
    live = {frozenset(i for i in s if chances[i] < 1) for s in sets if all(chances[i] > 0 for i in s)}
    return frozenset(s for s in live if not any(o < s for o in live))


def _plain_count(sets, chances, seen):
    if not sets:
        return 1.0
    if frozenset() in sets:
        return 0.0
    if sets not in seen:
        every = [i for s in sets for i in s]
        i = max(sorted(set(every)), key=every.count)
        without = frozenset(s for s in sets if i not in s)
        cut = {s - {i} for s in sets}
        with_i = frozenset(s for s in cut if not any(o < s for o in cut))
        seen[sets] = (chances[i] * _plain_count(with_i, chances, seen)
                      + (1 - chances[i]) * _plain_count(without, chances, seen))
    return seen[sets]


def _ganak_count(sets, chances):
    ids = sorted({i for s in sets for i in s})
    number = {i: n for n, i in enumerate(ids, 1)}
    c = WeightedCounter()
    c.new_vars(len(ids))
    c.add_clauses([[-number[i] for i in s] for s in sets])
    for i in ids:
        c.set_lit_weight(number[i], chances[i])
        c.set_lit_weight(-number[i], 1 - chances[i])
    return c.count()


def chance_of_none(sets, chances):
    """The chance that no set can be relied on in full."""
    sets = _simplest(sets, chances)
    if not sets or frozenset() in sets:
        return 0.0 if sets else 1.0
    if WeightedCounter and len({i for s in sets for i in s}) >= GANAK_FROM:
        return _ganak_count(sets, chances)
    return _plain_count(sets, chances, {})


def touching(start, clashes):
    """The clashes that share an item with the start sets, directly or through other clashes.
    The rest are independent of the question, so they cancel out of the answer."""
    reach, keep = set().union(*start), []
    left = list(clashes)
    while True:
        more = [c for c in left if c & reach]
        if not more:
            return keep
        keep += more
        left = [c for c in left if c not in more]
        reach = reach.union(*more)


def lowest_chance(sets, clashes, ranges):
    """The lowest chance, over every setting inside the ranges, that some set can be relied on in full.

    The lowest value lies at the ends of the ranges: the share is a ratio of two sums, each linear in one
    item's chance taken alone. Items in no clash can only help, so they stay at their low end; the others are
    tried at both. Ends that leave no possible combination are skipped; next to them the share is constant
    along each range, so nothing is missed. Returns None if every setting is impossible."""
    sets = [s for s in sets if not any(c <= s for c in clashes)]
    if not sets:
        return 0.0
    clashes = touching(sets, clashes)
    both = sorted({i for c in clashes for i in c if ranges[i][0] != ranges[i][1]})
    if len(both) > MOST_ENDS:
        raise NotWorkedOut(f'{len(both)} uncertain items take part in clashes; the limit is {MOST_ENDS}.')
    chances = {i: ranges[i][0] for s in [*sets, *clashes] for i in s}
    best = None
    for ends in itertools.product(*[ranges[i] for i in both]):
        chances.update(zip(both, ends))
        possible = chance_of_none(clashes, chances)
        if possible > 0:
            share = 1 - chance_of_none([*clashes, *sets], chances) / possible
            best = share if best is None else min(best, share)
    return None if best is None else min(1.0, max(0.0, best))


def certain_clash(clashes, ranges):
    """The clashes in which every item is indisputable."""
    return [c for c in clashes if all(ranges[i][0] == 1 for i in c)]


def faith(proving, opposing, clashes, ranges):
    """(low, high), or None when indisputable items clash and no combination is left."""
    low = lowest_chance(proving, clashes, ranges)
    against = lowest_chance(opposing, clashes, ranges)
    return None if low is None or against is None else (low, 1 - against)

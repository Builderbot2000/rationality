"""Exact statements (first-order logic), decided by Z3. Serves jobs 3, 4, 5 and 9.

An exact statement is one formula in SMT-LIB notation, e.g. (=> (Rained road) (Wet road)).
It may use only and, or, not, =>, =, forall, exists and the words in the store's word list.
There is one kind of thing, `Thing`. Nothing numeric is allowed.

One more word is built in for every item in the store: `Item7` says that item 7 can be relied on here. It may only
be denied, as in (not Item7) or (=> Roofed (not Item7)). So a statement can speak against relying on an item,
and never the other way round: that an item is in the store is no reason to doubt what speaks against it.
"""
import re
import time
from dataclasses import dataclass

import z3

THING = z3.DeclareSort('Thing')
CHECK_MS = 5_000          # longest single question put to Z3
SEARCH_SECONDS = 60       # longest search for all the smallest sets
RESERVED = {'and', 'or', 'not', 'forall', 'exists', 'true', 'false', 'let', 'ite', 'xor', 'distinct',
            'assert', 'as', 'par', 'Thing', 'Bool', 'Int', 'Real', 'Array', 'String', 'match'}


ITEM = re.compile(r'Item([0-9]+)')


class Refused(ValueError):
    """The input breaks a rule of the engine. The message says which, in plain words."""


class NotWorkedOut(Exception):
    """The answer was not found within the limits. It must be reported, never read as 'not proven'."""


@dataclass(frozen=True)
class Word:
    name: str       # used inside exact statements
    kind: str       # 'thing' (names one thing) or 'claim' (says something, true or false)
    places: int     # how many things a claim is about; 0 for a thing
    reading: str    # plain words, with {0}, {1}... where the things go

    def check(self):
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', self.name) or self.name in RESERVED:
            raise Refused(f"'{self.name}' cannot be used as a word: use letters, digits and _, and no logic keyword.")
        if ITEM.fullmatch(self.name):
            raise Refused(f"'{self.name}' already stands for an item in the store.")
        if self.kind not in ('thing', 'claim'):
            raise Refused(f"The word '{self.name}' must be of kind 'thing' or 'claim'.")
        if self.places < 0 or (self.kind == 'thing' and self.places):
            raise Refused(f"The word '{self.name}' has a wrong number of places.")
        slots = set(re.findall(r'\{(.*?)\}', self.reading))
        if slots != {str(i) for i in range(self.places)}:
            raise Refused(f"The reading of '{self.name}' must mention " +
                          (', '.join(f'{{{i}}}' for i in range(self.places)) or 'no places') + '.')

    def symbol(self):
        if self.kind == 'thing':
            return z3.Const(self.name, THING)
        return z3.Function(self.name, *[THING] * self.places, z3.BoolSort())


def parse(text, words):
    """Turn one formula into a Z3 statement, refusing anything outside plain first-order logic."""
    if not re.fullmatch(r'[A-Za-z0-9_()=>\s?!\-]+', text):
        raise Refused(f'Not an exact statement (unexpected character): {text}')
    depth, body = 0, text.strip()
    for i, c in enumerate(body):
        depth += (c == '(') - (c == ')')
        if depth < 0 or (depth == 0 and i < len(body) - 1 and (c == ')' or c.isspace())):
            raise Refused(f'Write exactly one formula: {text}')
    if depth:
        raise Refused(f'Unbalanced brackets: {text}')
    decls = {w.name: w.symbol() if w.places or w.kind == 'thing' else z3.Bool(w.name) for w in words}
    decls |= {t: z3.Bool(t) for t in re.findall(r'\w+', body) if ITEM.fullmatch(t)}
    try:
        found = z3.parse_smt2_string(f'(assert {body})', sorts={'Thing': THING}, decls=decls)
    except z3.Z3Exception as e:
        raise Refused(f'Z3 cannot read {text}: {_message(e)}. Is every word in the word list?') from None
    if len(found) != 1:
        raise Refused(f'Write exactly one formula: {text}')
    _allow(found[0], set(decls))
    if not _only_denied(found[0]):
        raise Refused(f'An item may only be denied, as in (not Item7) or (=> Reason (not Item7)): {text}')
    return found[0]


def _message(e):
    raw = e.args[0] if e.args else e
    return (raw.decode() if isinstance(raw, bytes) else str(raw)).strip()


def item_word(id):
    """The claim that this item can be relied on."""
    return z3.Bool(f'Item{id}')


def items_in(a):
    """The ids of the items that a statement speaks against."""
    return {int(m[1]) for m in map(ITEM.fullmatch, claims_in(a)) if m}


def _only_denied(a, denied=False):
    if not items_in(a):
        return True
    k, sub = a.decl().kind() if z3.is_app(a) else None, a.children()
    if k == z3.Z3_OP_UNINTERPRETED:
        return denied
    if k == z3.Z3_OP_NOT:
        return _only_denied(sub[0], not denied)
    if k == z3.Z3_OP_IMPLIES:
        return _only_denied(sub[0], not denied) and _only_denied(sub[1], denied)
    if z3.is_quantifier(a) or k in (z3.Z3_OP_AND, z3.Z3_OP_OR):
        return all(_only_denied(c, denied) for c in ([a.body()] if z3.is_quantifier(a) else sub))
    return False                    # "exactly when" says it both ways


LOGIC = {z3.Z3_OP_AND, z3.Z3_OP_OR, z3.Z3_OP_NOT, z3.Z3_OP_IMPLIES, z3.Z3_OP_EQ, z3.Z3_OP_IFF,
         z3.Z3_OP_TRUE, z3.Z3_OP_FALSE}


def _allow(a, names):
    if z3.is_quantifier(a):
        if a.is_lambda() or any(a.var_sort(i) != THING for i in range(a.num_vars())):
            raise Refused('"Every" and "some" may range over things only.')
        return _allow(a.body(), names)
    if z3.is_var(a):
        return
    if a.decl().kind() not in LOGIC and a.decl().name() not in names:
        raise Refused(f"'{a.decl().name()}' is not allowed in an exact statement.")
    for c in a.children():
        _allow(c, names)


def names_in(a):
    """Every word from the word list that a statement uses, things as well as claims."""
    if z3.is_quantifier(a):
        return names_in(a.body())
    own = {a.decl().name()} if z3.is_app(a) and a.decl().kind() == z3.Z3_OP_UNINTERPRETED else set()
    return own.union(*[names_in(c) for c in a.children()])


def claims_in(a):
    """The claim words a statement uses, plus '=' if it uses equality between things."""
    if z3.is_quantifier(a):
        return claims_in(a.body())
    if z3.is_var(a):
        return set()
    out = set().union(*[claims_in(c) for c in a.children()])
    if a.decl().kind() == z3.Z3_OP_UNINTERPRETED and z3.is_bool(a):
        out.add(a.decl().name())
    if z3.is_eq(a) and not z3.is_bool(a.arg(0)):
        out.add('=')
    return out


def read_back(a, words, items={}):
    """Say an exact statement in plain words. Fixed rules, so it shows what was really written down.
    `items` gives the words of the items it may speak of."""
    reading = {w.name: w.reading for w in words}

    def say(x, bound, inner=False):
        wrap = (lambda s: f'({s})') if inner else (lambda s: s)
        if z3.is_quantifier(x):
            names = [x.var_name(i) for i in range(x.num_vars())]
            start = 'for every ' if x.is_forall() else 'for some '
            return wrap(f"{start}{', '.join(names)}: {say(x.body(), bound + names)}")
        if z3.is_var(x):
            return bound[-1 - z3.get_var_index(x)]
        k, sub = x.decl().kind(), x.children()
        if k == z3.Z3_OP_UNINTERPRETED and items_in(x) and not sub:
            return f'"{items[min(items_in(x))]}" can be relied on here'
        if k == z3.Z3_OP_UNINTERPRETED:
            return reading[x.decl().name()].format(*[say(c, bound) for c in sub])
        if k == z3.Z3_OP_TRUE:
            return 'something always true'
        if k == z3.Z3_OP_FALSE:
            return 'something always false'
        if k == z3.Z3_OP_NOT and items_in(sub[0]) and not sub[0].children():
            return say(sub[0], bound).replace(' can be relied', ' cannot be relied')
        if k == z3.Z3_OP_NOT:
            return f'it is not so that {say(sub[0], bound, True)}'
        if k == z3.Z3_OP_IMPLIES:
            return wrap(f'if {say(sub[0], bound, True)}, then {say(sub[1], bound, True)}')
        if k in (z3.Z3_OP_AND, z3.Z3_OP_OR):
            return wrap((', and ' if k == z3.Z3_OP_AND else ', or ').join(say(c, bound, True) for c in sub))
        link = ' exactly when ' if z3.is_bool(sub[0]) else ' is the same as '
        return wrap(link.join(say(c, bound, True) for c in sub))
    return say(a, [])


def _ask(solver, *switches):
    answer = solver.check(*switches)
    if answer == z3.unknown:
        raise NotWorkedOut(f'Z3 could not decide a question within {CHECK_MS // 1000} seconds.')
    return answer == z3.unsat


def _solver():
    s = z3.Solver()
    s.set('timeout', CHECK_MS)
    return s


def proves(reasons, point):
    """Do the reasons force the point: does every world with all the reasons have the point too?"""
    s = _solver()
    s.add(*reasons, z3.Not(point))
    return _ask(s)


def same_meaning(a, b):
    return a.eq(b) or (proves([a], b) and proves([b], a))


def linked(start, statements):
    """The ids of statements that could take part in a proof about `start`: those sharing a claim word with
    it, directly or through others. Anything left out shares no word, so it cannot change what is proved.
    A statement that uses '=' is always kept, because equality reaches every word."""
    words = {k: claims_in(a) for k, a in statements.items()}
    reach, keep = set().union(*map(claims_in, start)), set()
    while True:
        more = {k for k, w in words.items() if k not in keep and (w & reach or '=' in w or not w)}
        if not more:
            return keep
        keep |= more
        reach |= set().union(*[words[k] for k in more])


def smallest_sets(statements, goal, apart_from=()):
    """Every smallest set of the given statements that proves the goal, whatever order they come in.
    Sets that hold one of `apart_from` are not looked at.

    The search is the published MARCO method: a second solver proposes sets not yet covered; each one is
    either shrunk to a smallest proving set or grown to a largest non-proving one, and then ruled out."""
    ids = sorted(statements)
    on = {k: z3.Bool(f'use!{k}') for k in ids}
    s = _solver()
    s.add(z3.Not(goal), *[z3.Implies(on[k], statements[k]) for k in ids])
    unseen, found, stop = z3.Solver(), [], time.monotonic() + SEARCH_SECONDS
    unseen.add(*[z3.Or([z3.Not(on[k]) for k in a]) for a in apart_from if all(k in on for k in a)])
    while unseen.check() == z3.sat:
        if time.monotonic() > stop:
            raise NotWorkedOut(f'There were too many ways to prove things to list in {SEARCH_SECONDS} seconds.')
        m = unseen.model()
        seed = [k for k in ids if not z3.is_false(m.eval(on[k]))]
        if _ask(s, *[on[k] for k in seed]):
            core = {str(c) for c in s.unsat_core()}
            seed = [k for k in seed if str(on[k]) in core]
            for k in list(seed):
                rest = [j for j in seed if j != k]
                if _ask(s, *[on[j] for j in rest]):
                    seed = rest
            found.append(frozenset(seed))
            unseen.add(z3.Or([z3.Not(on[k]) for k in seed]))
        else:
            for k in ids:
                if k not in seed and not _ask(s, *[on[j] for j in seed + [k]]):
                    seed.append(k)
            unseen.add(z3.Or([on[k] for k in ids if k not in seed]))
    return sorted(found, key=lambda f: (len(f), sorted(f)))

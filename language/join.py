"""One chain out of several. A reader who sees all chains, but not whose they are, draws the steps that join them: what a claim of
one means for a claim or a step of another. The federation then weighs all of it, and `together` tells what is left standing."""
import hashlib
import re

from .form import Node, Rejected, Rule, check, owner
from .merge import READER, START, Groups
from .passes import Pass
from .say import SHOWN, clean, pct
from .words import full, in_order, letters


# ---------- what the reader sees, and what the reader draws

def labels(g):
    """A number for every claim and a letter for every step under it. The chains come in an order that gives nothing away,
    and what a reader has added changes no label. That something was heard from a source is left out: it would show whose chain it is."""
    who = sorted({owner(n) for n in g.nodes} - {'', READER}, key=lambda a: hashlib.sha256(a.encode()).digest())
    rules = {n: r for n, r in g.rules.items() if owner(n) != READER}
    asks = [a for _, x in g.questions.values() for a in x]
    groups = [list(dict.fromkeys(asks))] + [
        in_order([n for n in g.of('claim') if owner(n) == a and n not in asks], {n: r for n, r in rules.items() if owner(n) == a}) for a in who]
    label = {n: str(i) for i, n in enumerate((n for x in groups for n in x), 1)}
    below = {}
    for n, r in rules.items():
        end = end_of(g, r.aim, label)
        if end in label and any(g.nodes[x].role == 'claim' for x in r.reasons):
            below.setdefault(end, []).append(n)
    for end, names in below.items():
        for i, n in enumerate(names):
            label[n] = label[end] + letters(i)
    return label, groups, below


def end_of(g, aim, claims):
    """The claim that a step bears on in the end, or the source."""
    while True:
        aim = aim[1] if isinstance(aim, tuple) else aim
        if g.nodes[aim].role != 'rule' or aim in claims:
            return aim
        aim = g.nodes[aim].aim


ASK = """\
Below are several chains of reasoning, drawn apart from each other. Make one richer chain of them: keep the strong part of each
and take the force out of the weak part of each. No chain is the judge of the others. Go through every claim and every step, also
the steps to the answers, and ask what the other chains hold that backs it, explains it, sets a limit to it or speaks against it.

One line each:
  12 so 30 70-90 "why"             12 is a reason for 30
  12 + 14 so not 30 60-85 "why"    12 and 14 together are a reason against 30
  12 so not 30b 60-85 "why"        where 12 holds, step 30b does not carry. For a condition, an exception, or a gap in the step
  not 12 so 30 60-85 "why"         that 12 does not hold is a reason for 30
  claim n1 "text"                  what only shows when the chains are taken together. It needs a step that leads to it from their claims
  claim n2 60-85 "text"            what is wrong with a step, when no claim says it: it takes one thing for another, proves nothing,
                                   or is beside the question. It may only be used like this: n2 so not 30b
Your steps are j1, j2 and so on, not counting the claim lines, and can be spoken against too. The range on a step says how often it holds, given its reasons.

- What only shows together matters most. If the best answer is none of the answers as they stand, for example one of them without
  a part that did not hold up, write it as a claim and draw the steps that lead to it.
- Test every step that leads far, in all chains alike: does it follow, or does it only sound as if? Bring in no new facts.
- Two claims that say exactly the same: write a line each way, 12 so 30 95-100 and 30 so 12 95-100. If they only nearly say the
  same, give the range that fits.
- Look for the difference that lets both be right before you write that one speaks against the other: another time, place, group or
  degree. If a claim names that difference, use it against the step and not the claim.
- "12 so not 30" also speaks for 30 against 12, so one line is enough.
- One claim may serve several others if each time it is a matter of its own. A limit that holds for many steps is one claim, used
  against each of them. Do not lower the ranges for it as well.
- A claim marked * leads nowhere in its own chain. Ask where it belongs.
- That a claim is about the same thing is no reason. As few steps as carry the matter.
"""


def listing(g):
    """All chains with their steps, without who drew them, how far they are believed, or where anything was heard."""
    label, groups, below = labels(g)
    used = {x for r in below.values() for n in r for x in g.nodes[n].reasons} | g.answers
    out = [f'Question: {text}' for text, _ in g.questions.values()]
    for i, names in enumerate(groups):
        out += ['', f'CHAIN {i}' if i else 'ANSWERS']
        for n in names:
            out.append(f'{label[n]}. {"(should be) " if g.nodes[n].must else ""}{clean(g.nodes[n].text)}{"" if n in used else " *"}')
            out += [f'   {label[r]}: {step(g, r, label)}' for r in below.get(n, ())]
    return '\n'.join(out)


def step(g, n, label):
    r = g.nodes[n]
    given = ' + '.join('not ' * (x in r.without) + label.get(x, 'a source') for x in r.reasons)
    aim = f'one agent\'s faith in {label.get(r.aim[1], "a source")}' if isinstance(r.aim, tuple) else label.get(r.aim, 'the source of this')
    return f'{given} {"tells" if r.tells else r.sort} {aim}' + (f' "{re.sub(r"^unsaid: *", "", clean(r.text), flags=re.I)}"' if r.text else '')


RANGE = r'(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)'
JOINT = re.compile(rf'((?:not )?\w+(?: \+ (?:not )?\w+)*) (so not|so) (\w+)(?: {RANGE})?(?: "([^"]*)")?$')
CLAIM = re.compile(rf'claim (n\d+)(?: {RANGE})? "([^"]+)"$')


def take(g, text):
    """Draw what the reader wrote, one line each: 12 + not 30 so not 4b 70-90 "why", or claim n1 "text". The steps are j1, j2 and so
    on in their order, so that one can also speak against another.

    The reader joins and does not argue a case. So a new claim either follows from claims of the chains, or it names what is wrong with
    a step. Only of the second kind the reader says how far it holds."""
    rows = [x for x in map(str.strip, text.splitlines()) if x]
    first = 1 + sum(n.startswith(f'{READER}.j') for n in g.nodes)
    mine = lambda n: f'{READER}.{n}'
    claims = [m for m in map(CLAIM.match, rows) if m]
    rows = [x for x in rows if not CLAIM.match(x)]
    name = {v: k for k, v in labels(g)[0].items()} | {f'j{i}': mine(f'j{i}') for i in range(1, first + len(rows))}
    name |= {m[1]: mine(m[1]) for m in claims} | {n[len(READER) + 1:]: n for n in g.of('claim') if owner(n) == READER}
    g.nodes.setdefault(READER, Node('agent', 'Judges what the texts of the chains have to do with each other, without knowing who wrote them'))
    g.declared.setdefault(READER, START)
    faults = []

    def believe(n, low, high, row):
        if not low <= high <= 100:
            faults.append(f'not a range: {row}')
        g.faith[READER, n] = (low, high, '')
    for m in claims:
        if mine(m[1]) in g.nodes:
            faults.append(f'{m[1]} is already a claim')
            continue
        g.nodes[mine(m[1])] = Node('claim', m[4])
        if m[2]:
            believe(mine(m[1]), float(m[2]), float(m[3]), m[0])
    for i, row in enumerate(rows, first):
        m = JOINT.match(row)
        parts = m[1].split(' + ') if m else []
        lost = [x for x in (*(x.removeprefix('not ') for x in parts), m[3]) if x not in name] if m else []
        if not m or lost:
            faults.append(f'cannot be read as a step: {row}' + (f' (no {", ".join(lost)} here)' if lost else ''))
            continue
        g.nodes[mine(f'j{i}')] = Rule('rule', m[6] or '', '', '', tuple(name[x.removeprefix('not ')] for x in parts), m[2], name[m[3]],
                                      without=frozenset(name[x[4:]] for x in parts if x.startswith('not ')))
        believe(mine(f'j{i}'), *((float(m[4]), float(m[5])) if m[4] else (90., 100.)), row)
    for n in [] if faults else [n for n in g.of('claim') if owner(n) == READER]:
        into = [r for r in g.rules.values() if r.aim == n and r.sort == 'so']
        if (READER, n) in g.faith:
            if into or any(n in r.reasons and not (r.sort == 'so not' and g.nodes[r.aim].role == 'rule') for r in g.rules.values()):
                faults.append(f'{n[len(READER) + 1:]} has a range, so it may only say what is wrong with a step')
        elif not grounded(g, n):
            faults.append(f'{n[len(READER) + 1:]} needs a step that leads to it from claims of the chains')
    faults += [] if faults else check(g)
    if faults:
        raise Rejected(faults)
    return g


def grounded(g, n, seen=()):
    """Whether a claim of the reader's follows from claims of the chains, if need be by way of others."""
    return n not in seen and any(all(owner(x) != READER or grounded(g, x, (*seen, n)) for x in r.reasons)
                                 for r in g.rules.values() if r.aim == n and r.sort == 'so')


# ---------- what is left standing, told as one chain

LEAST = .1          # a reason that carries in fewer than a tenth of the cases is only counted, not told
MOST = 3            # and so are the weaker ones where a claim has more than three
SAME = 90           # two claims are told as one if each follows from the other in at least so many of 100 cases


class Together:
    """Every chain beside the one they make together. A claim or step stands if more speaks for it than against it, and a step
    only if it is not set aside in most cases. That is the whole difference between strong and weak: no other judge is asked."""
    def __init__(self, g, question, full=False):
        self.g, self.full, (self.text, self.asks) = g, full, g.questions[question]
        self.found = [n for n in g.of('claim') if owner(n) == READER and (READER, n) not in g.faith]      # what only shows together
        self.p = p = Pass(g, focus=[*self.asks, *self.found])
        self.who = sorted({a for a, _ in g.faith} - {READER})
        everything = [n for n, x in g.nodes.items() if x.role != 'agent']
        self.alone = {a: Pass(g, who=a, focus=everything) for a in self.who}
        firm = {(r.reasons[0], r.aim) for n, r in p.rules.items() if owner(n) == READER and r.sort == 'so' and len(r.reasons) == 1
                and not r.without and g.faith[READER, n][0] >= SAME}
        one = Groups(g, [*p.match, *((a, b) for a, b in firm if (b, a) in firm)])      # two that each follow from the other are told as one
        groups = {}
        for n in g.nodes:
            groups.setdefault(one[n], []).append(n)
        self.names = {n: sorted(ns, key=lambda m: m not in self.asks) for ns in groups.values() for n in ns}
        self.into = {}
        for n, r in p.rules.items():
            self.into.setdefault(r.aim[1] if isinstance(r.aim, tuple) else r.aim, []).append(n)

    def carries(self, n):
        """In what share of the cases a step does its work: it holds, is not set aside, and so do its reasons. Counted before the cases
        that contradict themselves are left out, for an objection does most of its work in just those."""
        p, r = self.p, self.g.nodes[n]
        off = lambda x: p.d.no(p.aside.get(x, 0))
        return p.d.chance(p.d.all(p.T[n], off(n), *(p.d.both((p.F if x in r.without else p.T)[x], off(x)) for x in r.reasons)))

    def stands(self, n, p=None):
        p = p or self.p
        a = p.of(n)
        return a is not None and a.low > 1 - a.high + 1e-9 and (p.share(p.aside.get(n, 0)) or 0) < .5

    def steps(self, n):
        """The steps into a claim, or the objections to a step: those that carry enough to be told, the strongest first, and the rest."""
        got = sorted(((self.carries(r), r) for m in self.names[n] for r in self.into.get(m, ())
                      if not set(self.g.nodes[r].reasons) <= set(self.names[n])), key=lambda x: (-round(x[0], 9), x[1]))
        told = [x for i, x in enumerate(got) if x[0] >= LEAST and (self.full or i < MOST)]
        return told, got[len(told):]

    def is_joined(self, n, seen=None):
        """Whether the reader's steps bear on a claim, or on anything it rests on."""
        seen = set() if seen is None else seen
        if n in seen:
            return False
        seen.update(self.names[n])
        return any(owner(r) == READER or self.is_joined(r, seen) or any(self.is_joined(x, seen) for x in self.g.nodes[r].reasons)
                   for m in self.names[n] for r in self.into.get(m, ()))

    def idle(self):
        """Claims that hold up and lead nowhere, neither in their own chain nor by a step of the reader's, the firmest first."""
        g = self.g
        used = {m for r in g.rules.values() for x in r.reasons for m in self.names[x]} | g.answers
        out = [(self.alone[owner(n)].of(n).low, n) for n in g.of('claim') if n not in used and owner(n) in self.alone and self.stands(n, self.alone[owner(n)])]
        return [n for _, n in sorted(out, key=lambda x: (-round(x[0], 9), x[1]))]

    def drew(self, n):
        return ' and '.join(sorted({owner(m) for m in self.names[n]} - {READER, ''}))

    def sources(self, n):
        """The sources a claim was heard from, if that is all it rests on. Else nothing."""
        steps = [r for m in self.names[n] for r in self.into.get(m, ())]
        found = [x for r in steps for x in self.g.nodes[r].reasons]
        plain = found and all(self.g.nodes[x].role == 'source' for x in found) and not any(r in self.into for r in steps)
        return list(dict.fromkeys(found)) if plain and n not in self.g.answers else []

    def gave_way(self):
        """What someone's chain holds up alone, and all together do not: [(agent, name)], the largest fall first. A step only if
        something speaks against the step itself."""
        fall = lambda x: self.alone[x[0]].of(x[1]).low - self.p.of(x[1]).low
        return sorted(((a, n) for a in self.who for n in self.g.nodes if owner(n) == a and self.g.nodes[n].role in ('claim', 'rule')
                       and n in self.p.here and self.stands(n, self.alone[a]) and not self.stands(n)
                       and (self.g.nodes[n].role == 'claim' or self.steps(n)[0])), key=lambda x: (-round(fall(x), 9), x))


def together(g, question, down=2, whole=False):
    """The joined chain in ordinary words, from the answer `down` so many steps towards what it rests on, and then what gave way.
    What the reader's steps do not touch is told in one line, unless `whole`."""
    t = Together(g, question, whole)
    down = float('inf') if whole else down
    p, number, books, body, left, depth = t.p, {}, {}, [], [], {}
    text = lambda n: clean(g.nodes[n].text)

    def ref(n, at=0):
        """A claim by its number if it is told on its own, else in its own words with its sources."""
        n = t.names[n][0]
        if t.sources(n):
            return f'"{text(n)}" ({t.drew(n)}, {", ".join(book(x) for x in t.sources(n))})'
        if n not in number:
            if at > down or at and not whole and n not in t.found and not t.is_joined(n):
                return f'"{text(n)}" ({t.drew(n) or "both together"}, {pct(p.of(n))}{", rests on more" if t.steps(n)[0] else ""})'
            number[n], depth[n] = len(number) + 1, at
            left.append(n)
        return str(number[n])

    def book(x):
        return f'S{books.setdefault(text(x), len(books) + 1)}'

    def tell_step(c, n, word, at, deep=1):
        r = g.nodes[n]
        given = ' together with '.join('not ' * (x in r.without) + (ref(x, at + 1) if g.nodes[x].role == 'claim' else book(x)) for x in r.reasons)
        why = re.sub(r'^unsaid: *', '', r.text, flags=re.I)
        out = [f'{"   " * deep}- {word} {given}.{" " + full(why[:1].upper() + why[1:]) if why else ""} '
               f'[{"joins the chains" if owner(n) == READER else owner(n)}, {100 * c:.0f}%]']
        for c2, m in t.steps(n)[0] if deep < 4 else ():
            out += tell_step(c2, m, 'Not where this holds:' if g.nodes[m].sort == 'so not' else 'Backed by', at, deep + 1)
        return out

    new = [n for n in t.found if t.stands(n)]
    for a in [*new, *t.asks]:
        ref(a)
    while left:
        n = left.pop(0)
        body.append(f'{number[n]}. **{full(text(n))}** {pct(p.of(n))}')
        others = list(dict.fromkeys(f'"{text(m)}"' for m in t.names[n][1:] if text(m) != text(n)))
        if others:
            body.append('   Also put as: ' + '; '.join(others))
        was = [f'{a} alone {pct(q.of(m))}' for a, q in t.alone.items() for m in t.names[n]
               if m in q.here and (owner(m) == a or m in g.answers) and (q.of(m) is None or q.of(m).low > 0 or q.of(m).high < 1)]
        steps, few = t.steps(n)
        heard = [a for (a, x) in g.faith if x in t.names[n] and a != READER]
        body.append('   ' + ' '.join([*([f'From {t.drew(n)}.'] if t.drew(n) else ['Only shows when the chains are taken together.'] if n in t.found else []), *([full('; '.join(dict.fromkeys(was)))] if was else []),
                                      *([f'Taken on the word of {" and ".join(sorted(set(heard)))}.'] if heard else [])]))
        for c, r in steps:
            body += tell_step(c, r, 'Because' if g.nodes[r].sort == 'so' else 'Against it:', depth[n])
        if few:
            body.append(f'   - {len(few)} more that carr{"ies" if len(few) == 1 else "y"} less.')
    lost = []
    gave = t.gave_way()
    for a, n in gave[:SHOWN]:
        x = g.nodes[n]
        lost.append(f'- {full(chr(34) + text(n) + chr(34)) if x.role == "claim" else "The step from " + " and ".join(chr(34) + text(y) + chr(34) for y in x.reasons) + " to " + chr(34) + text(end_of(g, x.aim, ())) + chr(34) + "."}'
                    f' {a} alone {pct(t.alone[a].of(n))}, together {pct(p.of(n))}.')
        against = [(c, r) for c, r in t.steps(n)[0] if g.nodes[r].sort == 'so not']
        for c, r in against:
            lost += tell_step(c, r, 'Against it:', down)
        if not against:
            lost.append('   - Nothing speaks against it directly. What would follow from it is spoken against.')
    if len(gave) > SHOWN:
        lost.append(f'- {len(gave) - SHOWN} more.')
    short = lambda ns: [f'- {full(text(n))} {pct(p.of(n))}' for n in ns]
    out = [f'# {t.text}', '', *(['What only shows when the chains are taken together:', '', *short(new), '', 'The answers that were given:', ''] if new else []),
           *short(t.asks), '', '## How it comes about', '', 'A percentage after a step says how often it carries. "Joins the chains" marks steps between chains, drawn by the reader.', '', *body]
    if lost:
        out += ['', '## What gave way', '', *lost]
    idle = t.idle()
    if idle:
        out += ['', '## Holds up, but leads to nothing yet', '']
        out += [f'- {text(n)} ({owner(n)}, {pct(t.alone[owner(n)].of(n))})' for n in (idle if whole else idle[:SHOWN])]
        out += [f'- {len(idle) - SHOWN} more.'] if len(idle) > SHOWN and not whole else []
    if books:
        out += ['', '## Sources', ''] + [f'- S{i}: {x}' for x, i in books.items()]
    return '\n'.join(out)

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
    and what a reader has added changes no label."""
    who = sorted({owner(n) for n in g.nodes} - {'', READER}, key=lambda a: hashlib.sha256(a.encode()).digest())
    rules = {n: r for n, r in g.rules.items() if owner(n) != READER}
    asks = [a for _, x in g.questions.values() for a in x]
    groups = [list(dict.fromkeys(asks))] + [
        in_order([n for n in g.of('claim') if owner(n) == a and n not in asks], {n: r for n, r in rules.items() if owner(n) == a}) for a in who]
    label = {n: str(i) for i, n in enumerate((n for x in groups for n in x), 1)}
    below = {}
    for n, r in rules.items():
        below.setdefault(end_of(g, r.aim, label), []).append(n)
    for end, names in below.items():
        for i, n in enumerate(names):
            label[n] = label.get(end, 'S') + letters(i)
    return label, groups, below


def end_of(g, aim, claims):
    """The claim that a step bears on in the end, or the source."""
    while True:
        aim = aim[1] if isinstance(aim, tuple) else aim
        if g.nodes[aim].role != 'rule' or aim in claims:
            return aim
        aim = g.nodes[aim].aim


ASK = """\
Below are several chains of reasoning, drawn apart from each other. Draw the steps that join them: what a claim of one chain
means for a claim or a step of another. Go through every claim and every step of the first chain, ask what in the others speaks
for it, against it, or sets a limit to it, and then the same the other way round.

One step a line, from numbers to a number, with a range in percent and the reason:
  12 so 30 70-90 "why"             12 is a reason for 30
  12 + 14 so not 30 60-85 "why"    12 and 14 together are a reason against 30
  12 so not 30b 60-85 "why"        where 12 holds, step 30b does not carry. For a condition, an exception, or a gap in the step
  not 12 so 30 60-85 "why"         that 12 does not hold is a reason for 30
Your own lines are j1, j2 and so on, and can be spoken against too. The range says how often the step holds, given its reasons.

- Join only what stands below. Add no claim of your own. If a step needs one that is in neither chain, leave it out or go lower.
- Two claims that say the same in other words: write a line each way, 12 so 30 and 30 so 12.
- Look for the difference that lets both be right before you write that one speaks against the other: another time, place, group or
  degree. If a claim below names that difference, use it to speak against the step and not the claim.
- One fact is one reason. Do not draw it again from every claim that repeats it.
- Join parts of different chains only, and as few as carry the matter. That a claim is about the same thing is no reason.
"""


def listing(g):
    """All chains with their steps, without who drew them, how far they are believed, or where anything was heard."""
    label, groups, below = labels(g)
    out = [f'Question: {text}' for text, _ in g.questions.values()]
    for i, names in enumerate(groups):
        out += ['', f'CHAIN {i}' if i else 'ANSWERS']
        for n in names:
            out.append(f'{label[n]}. {"(should be) " if g.nodes[n].must else ""}{clean(g.nodes[n].text)}')
            out += [f'   {label[r]}: {step(g, r, label)}' for r in below.get(n, ())]
    return '\n'.join(out)


def step(g, n, label):
    r = g.nodes[n]
    if all(g.nodes[x].role == 'source' for x in r.reasons):
        given = 'a source'
    else:
        given = ' + '.join('not ' * (x in r.without) + label.get(x, 'a source') for x in r.reasons)
    aim = f'one agent\'s faith in {label.get(r.aim[1], "a source")}' if isinstance(r.aim, tuple) else label.get(r.aim, 'a source')
    return f'{given} {"tells" if r.tells else r.sort} {aim}' + (f' "{clean(r.text)}"' if r.text else '')


JOINT = re.compile(r'((?:not )?\w+(?: \+ (?:not )?\w+)*) (so not|so) (\w+)(?: (\d+(?:\.\d+)?)-(\d+(?:\.\d+)?))?(?: "([^"]*)")?$')


def take(g, text):
    """Draw the reader's steps, one per line: 12 + not 30 so not 4b 70-90 "why". The lines are j1, j2 and so on in their order,
    so that one can also speak against another."""
    rows = [x for x in map(str.strip, text.splitlines()) if x]
    first = 1 + sum(n.startswith(f'{READER}.j') for n in g.nodes)
    name = {v: k for k, v in labels(g)[0].items()} | {f'j{i}': f'{READER}.j{i}' for i in range(1, first + len(rows))}
    g.nodes.setdefault(READER, Node('agent', 'Judges what the texts of the chains have to do with each other, without knowing who wrote them'))
    g.declared.setdefault(READER, START)
    faults = []
    for i, row in enumerate(rows, first):
        m = JOINT.match(row)
        parts = m[1].split(' + ') if m else []
        lost = [x for x in (*(x.removeprefix('not ') for x in parts), m[3]) if x not in name] if m else []
        if not m or lost:
            faults.append(f'cannot be read as a step: {row}' + (f' (no {", ".join(lost)} here)' if lost else ''))
            continue
        low, high = (float(m[4]), float(m[5])) if m[4] else (90., 100.)
        if not low <= high <= 100:
            faults.append(f'not a range: {row}')
        g.nodes[f'{READER}.j{i}'] = Rule('rule', m[6] or '', '', '', tuple(name[x.removeprefix('not ')] for x in parts), m[2], name[m[3]],
                                         without=frozenset(name[x[4:]] for x in parts if x.startswith('not ')))
        g.faith[READER, f'{READER}.j{i}'] = (low, high, '')
    faults += [] if faults else check(g)
    if faults:
        raise Rejected(faults)
    return g


# ---------- what is left standing, told as one chain

LEAST = .1          # a reason that carries in fewer than a tenth of the cases is only counted, not told


class Together:
    """Every chain beside the one they make together. A claim or step stands if more speaks for it than against it, and a step
    only if it is not set aside in most cases. That is the whole difference between strong and weak: no other judge is asked."""
    def __init__(self, g, question):
        self.g, (self.text, self.asks) = g, g.questions[question]
        self.p = p = Pass(g, focus=self.asks)
        self.who = sorted({a for a, _ in g.faith} - {READER})
        everything = [n for n, x in g.nodes.items() if x.role != 'agent']
        self.alone = {a: Pass(g, who=a, focus=everything) for a in self.who}
        firm = {(r.reasons[0], r.aim) for n, r in p.rules.items() if owner(n) == READER and r.sort == 'so' and len(r.reasons) == 1
                and not r.without and sum(g.faith[READER, n][:2]) >= 100}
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
        return [x for x in got if x[0] >= LEAST], [x for x in got if x[0] < LEAST]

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


def together(g, question, down=3):
    """The joined chain in ordinary words, from the answer `down` so many steps towards what it rests on, and then what gave way."""
    t = Together(g, question)
    p, number, books, body, left, depth = t.p, {}, {}, [], [], {}
    text = lambda n: clean(g.nodes[n].text)

    def ref(n, at=0):
        """A claim by its number if it is told on its own, else in its own words with its sources."""
        n = t.names[n][0]
        if t.sources(n):
            return f'"{text(n)}" ({t.drew(n)}, {", ".join(book(x) for x in t.sources(n))})'
        if n not in number:
            if at > down:
                return f'"{text(n)}" ({t.drew(n)}, {pct(p.of(n))}{", rests on more" if t.steps(n)[0] else ""})'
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

    for a in t.asks:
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
        body.append('   ' + ' '.join([*([f'From {t.drew(n)}.'] if t.drew(n) else []), *([full('; '.join(dict.fromkeys(was)))] if was else []),
                                      *([f'Taken on the word of {" and ".join(sorted(set(heard)))}.'] if heard else [])]))
        for c, r in steps:
            body += tell_step(c, r, 'Because' if g.nodes[r].sort == 'so' else 'Against it:', depth[n])
        if few:
            body.append(f'   - {len(few)} more that carr{"ies" if len(few) == 1 else "y"} less than {100 * LEAST:.0f}%.')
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
    out = [f'# {t.text}', '', 'A percentage after a step says how often it carries. "Joins the chains" marks steps between chains, drawn by the reader.', '', *body]
    if lost:
        out += ['', '## What gave way', '', *lost]
    if books:
        out += ['', '## Sources', ''] + [f'- S{i}: {x}' for x, i in books.items()]
    return '\n'.join(out)

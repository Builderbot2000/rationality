"""Merging: which nodes of separately drawn graphs are one.

Graphs are laid side by side and joined by match nodes, so each agent's own graph can always be read back out.
Two claims are one if a reader finds that each follows from the other, AND their places in the graphs agree.
The place is judged by shortest description, computed afresh each time, so later connections can strengthen or undo a match.
"""
import hashlib
import re
from dataclasses import replace
from difflib import SequenceMatcher
from itertools import combinations
from math import log2

from .form import Graph, Node, Rule, Rejected, check, owner

START = (90., 99., 'where every agent starts')     # a declared opinion: merge() writes it into the text, where it can be changed
WORD = (60., 95., 'how far a claim counts that rests on somebody\'s word alone')      # another: how firmly something is said is not how often it holds
READER = 'reader'
LOOK = 0.25                                       # how much wording two claims share before a reader is asked


# ---------- laying graphs side by side

def merge(*graphs):
    """One graph out of many. Questions and their answers are shared; every other name is prefixed with its agent."""
    out = Graph()
    shared = {a for g in graphs for a in g.answers}
    faults = []
    for g in graphs:
        agents = list(g.of('agent'))
        single = len(agents) == 1 and not any(owner(n) for n in g.nodes)
        if not single and any(not owner(n) and n not in shared and x.role != 'agent' and not is_behind(g, n)
                              for n, x in g.nodes.items()):
            faults.append('a graph to merge must have exactly one agent, or be a federation already')
            continue
        new = {n: f'{agents[0]}.{n}' if single and n not in shared and x.role != 'agent' and not is_behind(g, n) else n
               for n, x in g.nodes.items()}
        go = lambda x: (x[0], new.get(x[1], x[1])) if isinstance(x, tuple) else new.get(x, x)
        for n, x in g.nodes.items():
            if x.role == 'rule':
                x = replace(x, reasons=tuple(map(go, x.reasons)), aim=go(x.aim), by=go(x.by) if x.by else '', without=frozenset(map(go, x.without)))
            if out.nodes.setdefault(new[n], x) != x:
                faults.append(f'"{new[n]}" is not the same in every graph')
        for q, (text, asks) in g.questions.items():                 # a reader may have put an answer right in one of them
            have = out.questions.get(q, (text, asks))
            plain = lambda x: [a for a in x if owner(a) != READER]
            if have[0] != text or plain(have[1]) != plain(asks):
                faults.append(f'"{q}" is not the same in every graph')
            out.questions[q] = text, (*have[1], *(a for a in asks if a not in have[1]))
        parts = [(out.faith, {go(k): v for k, v in g.faith.items()})]
        parts += [(getattr(out, p), {go(k): v for k, v in getattr(g, p).items()}) for p in ('declared', 'outcomes', 'records')]
        for into, more in parts:
            for k, v in more.items():
                if into.setdefault(k, v) != v:
                    faults.append(f'"{k}" is not the same in every graph')
    for a in out.of('agent'):
        out.declared.setdefault(a, START)
    out.declared.setdefault('word', WORD)
    faults += check(out)
    if faults:
        raise Rejected(faults)
    return out


def is_behind(g, name):
    return any(a.behind == name for a in g.of('agent').values())


# ---------- asking a reader

def stems(text):
    return {w[:4] for w in re.findall(r'\w+', text.lower()) if len(w) > 2 and w not in ('the', 'and', 'that', 'was', 'are', 'has')}


def pairs_to_ask(g):
    """Pairs worth a look: close in wording, or bearing on the same thing. Neither decides anything."""
    asked = {frozenset(r.reasons + (r.aim,)) for r in g.of('rule').values()
             if r.sort == 'same' or owner_is_reader(r, g)}
    near = {}
    for r in g.rules.values():
        for x in r.reasons:
            near.setdefault((r.sort, r.aim if r.aim in g.answers else None), set()).add(x)
    out = []
    for role in ('claim', 'source'):
        for a, b in combinations([n for n in g.of(role) if n not in g.answers], 2):
            if g.nodes[a].must != g.nodes[b].must or frozenset((a, b)) in asked or same_text(g, a, b) and role == 'source':
                continue
            s, t = stems(g.nodes[a].text), stems(g.nodes[b].text)
            close = len(s & t) / max(1, len(s | t))
            beside = owner(a) != owner(b) and any(k[1] and a in v and b in v for k, v in near.items())
            if close >= LOOK or beside:
                a, b = sorted((a, b), key=lambda n: hashlib.sha256(n.encode()).digest())   # the order gives nothing away
                out.append((a, b))
    return sorted(out, key=lambda p: hashlib.sha256('|'.join(p).encode()).digest())


def owner_is_reader(r, g):
    return any(x is r and owner(n) == READER for n, x in g.nodes.items())


def ask(g):
    """What the reader sees: two texts and nothing about who wrote them or how far they are believed."""
    return [f'{code(p)}  "{g.nodes[p[0]].text}"  |  "{g.nodes[p[1]].text}"' for p in pairs_to_ask(g)]


def code(pair):
    return hashlib.sha256('|'.join(pair).encode()).hexdigest()[:6]


def answer(g, text):
    """Take in the reader's answers, one per line: CODE same|first|second|clash|neither [LOW-HIGH]."""
    pairs = {code(p): p for p in pairs_to_ask(g)}
    g.nodes.setdefault(READER, Node('agent', 'Judges whether two texts say the same, without knowing who wrote them'))
    g.declared.setdefault(READER, START)
    faults = []
    for row in filter(None, map(str.strip, text.splitlines())):
        m = re.match(r'(\w{6}) (same|first|second|clash|neither)(?: (\d+(?:\.\d+)?)-(\d+(?:\.\d+)?))?(?:\s.*)?$', row)
        if not m or m[1] not in pairs:
            faults.append(f'cannot be read as an answer: {row}')
            continue
        a, b = pairs[m[1]]
        sort, a, b = {'first': ('so', a, b), 'second': ('so', b, a), 'clash': ('so not', a, b)}.get(m[2], ('same', a, b))
        low, high = (0., 0.) if m[2] == 'neither' else (float(m[3]), float(m[4])) if m[3] else (90., 100.)
        if not low <= high <= 100:
            faults.append(f'not a range: {row}')
        name = f'{READER}.{m[1]}' if m[1][0].isalpha() else f'{READER}.m{m[1]}'
        g.nodes[name] = Rule('rule', '', '', '', (a,), sort, b)
        g.faith[READER, name] = (low, high, '')
    if faults:
        raise Rejected(faults)
    return g


# ---------- judging the place

def same_text(g, a, b):
    return ' '.join(g.nodes[a].text.lower().split()) == ' '.join(g.nodes[b].text.lower().split())


class Groups:
    """Which names stand for one node."""
    def __init__(self, g, pairs):
        self.up = {}
        src = list(g.of('source'))
        for a, b in list(pairs) + [(a, b) for a, b in combinations(src, 2) if same_text(g, a, b)]:
            a, b = sorted((self[a], self[b]))
            if a != b:
                self.up[b] = a

    def __getitem__(self, n):
        while n in self.up:
            n = self.up[n]
        return n


def key(g, at, n):
    """A node as its neighbours see it. A rule is what it joins, so rules never need a reader."""
    if isinstance(n, tuple):
        return ('faith', n[0], key(g, at, n[1]))
    x = g.nodes[n]
    if x.role != 'rule':
        return at[n]
    return ('rule', 'tells' if x.tells else x.sort, tuple(sorted(str((at[r], 'not') if r in x.without else at[r]) for r in x.reasons)), str(key(g, at, x.aim)))


def bearing(g, at, r, x=None):
    """What a rule speaks for or against in the end. Whether an objection was aimed at a claim or at a step towards it
    is a choice in the drawing, not a difference in what is meant. A reason `x` taken in with "not" bears the other way."""
    sort, aim = flipped(r.sort) if x in r.without else r.sort, r.aim
    while not isinstance(aim, tuple) and g.nodes[aim].role == 'rule':
        sort = 'so' if sort == g.nodes[aim].sort else 'so not'
        aim = g.nodes[aim].aim
    return sort, key(g, at, aim)


def flipped(sort):
    return {'so': 'so not', 'so not': 'so'}[sort]


def places(g, at, only=None):
    """For every claim and source: its connections, and those it reaches the long way, through further steps.
    {name: {connection: the first steps that lead there}}. `only`: as drawn by one agent."""
    near = {n: {} for n in g.nodes}
    rules = [r for n, r in g.rules.items() if owner(n) != READER and only in (None, owner(n))]
    for r in rules:
        for x in r.reasons:
            c = ('bears on', *bearing(g, at, r, x))
            near[x].setdefault(c, set()).add((c, r.aim if r.sort == 'so' and x not in r.without and r.aim in near else None))
            if r.aim in near:
                c = ('rests on', flipped(r.sort) if x in r.without else r.sort, at[x])
                near[r.aim].setdefault(c, set()).add((c, x))
    out = {n: {c: {c} for c in cs} for n, cs in near.items()}
    for n, cs in near.items():
        for c, first in cs.items():
            left, seen = [t for _, t in first if t], set()
            while left:
                m = left.pop()
                if m in seen or m == n:
                    continue
                seen.add(m)
                for far, more in near[m].items():
                    if far[0] == c[0]:
                        out[n].setdefault(far, set()).add(c)
                        left += [t for _, t in more if t]
    return out


def compared(a, b, sources, kin=()):
    """The connections two nodes share, and those only one of them has.
    Shared also counts a step that one draws in one go and the other the long way round. And an agent who draws nothing
    behind a node, or nothing beyond it, stopped there: that is "I don't say", not a difference. Nor is hearing the same
    thing from different sources: a shared source speaks for one node, but another source does not speak for two. Nor is a
    neighbour that only says a little more or less than the other's, which the reader shows by "first" or "second" (`kin`)."""
    shared, used = set(), set()
    for x, y in ((a, b), (b, a)):
        for c in direct(x) & set(y):
            shared.add(c)
            used |= {c} | y[c]
    ways = {c[0] for c in direct(a)} & {c[0] for c in direct(b)}
    close = lambda c, d: c[:2] == d[:2] and frozenset((c[2], d[2])) in kin
    return shared, {c for x, y in ((a, b), (b, a)) for c in direct(x) - direct(y) - used
                    if c[0] in ways and c[2] not in sources and not any(close(c, d) for d in direct(y))}


def direct(connections):
    return {c for c, first in connections.items() if c in first}


def guess(hits, n):
    """The Krichevsky-Trofimov estimate, the usual one when lengths of descriptions are compared."""
    return (hits + .5) / (n + 1)


def usual_sharing(g, pairs, kin=()):
    """How much of a node's surroundings two agents share when it is certainly the same node for both:
    the answers to the question, and sources given in the same words."""
    at = Groups(g, pairs)
    who = sorted({owner(n) for n in g.nodes if owner(n) not in ('', READER)})
    by = {w: places(g, at, w) for w in who}
    sure = {}
    for n, x in g.nodes.items():
        if n in g.answers or x.role == 'source':
            sure.setdefault(n if n in g.answers else ' '.join(x.text.lower().split()), []).append(n)
    sources = {at[n] for n in g.of('source')}
    hits = n = 0
    for names in sure.values():
        for v, w in combinations(who, 2):
            a, b = ({c: first for x in names for c, first in by[o][x].items()} for o in (v, w))
            shared, apart = compared(a, b, sources, kin)
            hits, n = hits + len(shared), n + len(shared) + len(apart)
    return guess(hits, n)


def read_at(g, at):
    """For every claim, where it was read: {claim: {(source, original words)}}. A claim that a step leads to carries its own
    words but no source, so any source of the same agent may be the one."""
    told = [(n, r) for n, r in g.rules.items() if owner(n) != READER]
    of = {}
    for n, r in told:
        of.setdefault(owner(n), set()).update(at[x] for x in r.reasons if g.nodes[x].role == 'source')
    out = {}
    for n, x in g.of('claim').items():
        heard = [(at[s], r.words or x.words) for _, r in told if r.aim == n for s in r.reasons if g.nodes[s].role == 'source']
        heard = heard or [(s, x.words) for s in of.get(owner(n), ())]
        out[n] = {(s, tuple(re.findall(r'\w+', part.lower()))) for s, words in heard for part in re.split(r'\.\.\.|…', words)}
    return out


def one_passage(a, b):
    """Whether two claims were read at one place of one source: half of the shorter quote or more, and at least three words."""
    for s, v in a:
        for t, w in b:
            if s == t and min(len(v), len(w)) >= 3:
                size = SequenceMatcher(None, v, w, False).find_longest_match(0, len(v), 0, len(w)).size
                if size >= max(3, min(len(v), len(w)) / 2):
                    return True
    return False


def saving(g, a, b, at, hoped, usual, place, places_hoped, kin=(), read=None):
    """Bits saved by writing a and b as one node plus a note of the differences, instead of as two nodes.
    A shared connection saves more the rarer it is; an unshared one costs more the more is usually shared.
    `at` is what counts as one so far, `hoped` what would if every pair the reader called the same did. A connection that
    `hoped` would make shared is still open: it speaks neither for nor against. Having been read in the same passage of the same source (`read`) is a connection too, and a
    rare one: it is what holds a claim in place that a text states without joining it to anything."""
    others = [n for n in g.of(g.nodes[a].role) if at[n] not in (at[a], at[b]) and n not in g.answers]
    shared, _ = compared(place[a], place[b], ())
    _, apart = compared(places_hoped[a], places_hoped[b], {hoped[n] for n in g.of('source')}, kin)

    def chance(c, where, look):                                     # how often some other node has it too
        return guess(sum(c in look(where[n]) for n in others), len(others))
    bits = 0.
    for c in shared:
        both_direct = c in direct(place[a]) and c in direct(place[b])
        bits += max(0., log2(usual / chance(c, place, direct if both_direct else set)))
    if read and a in read and b in read and one_passage(read[a], read[b]):
        bits += max(0., log2(usual / guess(sum(one_passage(read[a], read[n]) for n in others if owner(n) != owner(a)), len(others))))
    for c in apart:
        bits += min(0., log2((1 - usual) / (1 - chance(c, places_hoped, direct))))
    return bits


def matches(g):
    """The claims (and differently worded sources) that count as one: {(a, b): (match node, bits saved)}.
    Starts from what is certainly shared and works outwards, all pairs at once, so the order of merging has no effect."""
    asked = {}
    for n, r in g.of('rule').items():
        if r.sort == 'same':
            says = [(v[0] + v[1]) / 2 for (_, x), v in g.faith.items() if x == n]
            if says and sum(says) / len(says) >= 50:
                asked[tuple(sorted((r.reasons[0], r.aim)))] = n
    if not asked:
        return {}
    hoped = Groups(g, asked)
    kin = {frozenset((hoped[r.reasons[0]], hoped[r.aim])) for n, r in g.rules.items()
           if owner(n) == READER and r.sort == 'so' and len(r.reasons) == 1 and not r.without and g.nodes[r.aim].role == 'claim' and sum(g.faith.get((READER, n), (0, 0))[:2]) >= 100}
    usual, places_hoped, got, read = usual_sharing(g, asked, kin), places(g, hoped), set(), read_at(g, hoped)

    def score(got):
        at = Groups(g, got)
        place = places(g, at)
        return {p: saving(g, *p, at, hoped, usual, place, places_hoped, kin, read) for p in asked}

    while True:                                                     # outwards from what is certain
        more = got | {p for p, bits in score(got).items() if bits > 0}
        if more == got:
            break
        got = more
    while True:                                                     # then drop what no longer pays, or does not hang together
        bits = score(got)
        keep = all_agree({p for p in got if bits[p] > 0})
        if keep == got:
            return {p: (asked[p], bits[p]) for p in sorted(got)}
        got = keep


def all_agree(pairs):
    """If A matches B and B matches C but A does not match C, B stays apart."""
    near = {}
    for a, b in pairs:
        near.setdefault(a, set()).add(b)
        near.setdefault(b, set()).add(a)
    torn = {n for n, others in near.items() for a, b in combinations(sorted(others), 2) if b not in near[a]}
    return {(a, b) for a, b in pairs if a not in torn and b not in torn}


def longer_paths(g, at):
    """A step one agent draws in one go, where another agent draws the way in several: {step: rules of the longer path}."""
    rules = {n: r for n, r in g.rules.items() if owner(n) != READER and not r.without and not r.tells}
    into = {}
    for n, r in rules.items():
        into.setdefault((r.sort, str(key(g, at, r.aim))), []).append(n)

    def ways(name, ends, mine, seen):
        """Ways to open rule `name` so that it starts from `ends` only."""
        found = [(name,)]
        for x in rules[name].reasons:
            if at[x] in ends:
                continue
            more = [w for s in into.get(('so', at[x]), []) if owner(s) != mine and s not in seen and len(seen) < 6
                    for w in ways(s, ends, mine, seen | {s})]
            found = [f + w for f in found for w in more]
        return found

    def starts(way):
        ends = {at[rules[w].aim] for w in way[1:]}
        return {at[x] for w in way for x in rules[w].reasons} - ends

    out = {}
    for n, r in rules.items():
        ends = {at[x] for x in r.reasons}
        options = [w for last in into[r.sort, str(key(g, at, r.aim))] if owner(last) != owner(n)
                   for w in ways(last, ends, owner(n), {last}) if len(w) > 1 and starts(w) == ends]
        if options:
            out[n] = min(options, key=lambda w: (len(w), w))
    return out

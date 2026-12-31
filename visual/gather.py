"""What the page shows about a chain, worked out by the language. The page itself works nothing out: it only draws.

Everything is given for each way of looking at a chain: all agents together, and each agent alone.
"""
import os
import time
from contextlib import contextmanager
from copy import deepcopy
from multiprocessing import get_context

from language import diagram, passes
from language.form import owner
from language.lesson import partings
from language.merge import READER
from language.passes import Pass, learn

ROUGH = {'SAMPLES': 100_000, 'LIMIT': 30_000}      # for each "what if", where the whole graph is too big to work out exactly


class Less(Pass):
    """The same pass as if some steps had not been drawn, and nobody had put faith in some claims and sources."""
    def __init__(self, g, less, **how):
        self.less = less
        super().__init__(g, **how)

    def trim(self):
        self.rules = {n: r for n, r in self.rules.items() if n not in self.less}
        super().trim()

    def weights(self, n):
        return {} if n in self.less else super().weights(n)


@contextmanager
def rougher(when):
    """Fewer random cases, and a shorter try at counting every case, for the many passes that only show what one step does."""
    was = {k: getattr(diagram, k) for k in ROUGH}

    def put(new):
        diagram.SAMPLES, diagram.LIMIT, passes.SAMPLES = new['SAMPLES'], new['LIMIT'], new['SAMPLES']
    try:
        put(ROUGH if when else was)
        yield
    finally:
        put(was)


def pair(a):
    """A range in percent, or None if everything contradicts everything."""
    return None if a is None else [round(100 * a.low, 1), round(100 * a.high, 1)]


class Chain:
    """One question of one graph."""
    def __init__(self, g, question):
        self.g, (self.text, asks) = g, g.questions[question]
        self.asks = tuple(asks)
        self.whole = Pass(g, focus=self.asks)
        self.big = isinstance(self.whole.d, diagram.Sampled)
        self.id = {n: first for first, names in self.whole.members.items() for n in names}      # name -> the node it is part of
        self.group = self.whole.members
        self.agents = [a for a in g.of('agent') if a != READER]
        self.passes = {None: self.whole, **{a: Pass(g, who=a, focus=self.asks) for a in self.agents if len(self.agents) > 1}}

    def who(self, name):
        return owner(name) or (self.agents[0] if len(self.agents) == 1 and name not in self.g.answers else '')

    def aim(self, r):
        """(the node a rule points at, the agent whose faith it sets aside, if only that)"""
        return (self.id.get(r.aim[1], r.aim[1]), r.aim[0]) if isinstance(r.aim, tuple) else (self.id.get(r.aim, r.aim), None)

    # ---------- the nodes, the same for every way of looking

    def nodes(self):
        g, p, out = self.g, self.whole, {}
        for n, names in self.group.items():
            x = g.nodes[n]
            out[n] = node = {'role': x.role, 'said': [
                {'who': self.who(m), 'text': g.nodes[m].text, 'words': g.nodes[m].words} for m in names]}
            if x.role == 'rule':
                aim, only = self.aim(x)
                node.update(sort=x.sort, reasons=[self.id[r] for r in x.reasons], aim=aim)
                if only:
                    node['only'] = only
                if x.tells:
                    node['tells'] = True
                if x.without:
                    node['without'] = [self.id[r] for r in x.without]
                if x.by:
                    node['by'] = p.root(n)
                ways = [w for m in names for w in p.long.get(m, ())]
                if ways:
                    node['longer'] = list(dict.fromkeys(self.id[w] for w in ways if w in self.id))
            if x.must:
                node['must'] = True
            faith = [(a, *v) for m in names for (a, y), v in g.faith.items() if y == p.base(m)]
            if faith:
                node['faith'] = [{'who': a, 'range': [low, high], 'why': why} for a, low, high, why in dict.fromkeys(faith)]
            if any(p.record(n)):
                node['record'] = [round(v, 2) for v in p.record(n)]
            if n in g.outcomes:
                node['turned'] = list(g.outcomes[n])
        for (a, b), (m, bits) in p.match.items():
            if a in self.id and self.id[a] == self.id.get(b):
                out[self.id[a]].setdefault('one', []).append(
                    {'range': list(g.faith[READER, m][:2]), 'place': round(100 * (1 - 2 ** -bits), 1)})
        for m, r in g.of('rule').items():                           # called the same by the reader, but the places differ
            a, b = r.reasons[0], r.aim
            if r.sort == 'same' and sum(g.faith.get((READER, m), (0, 0))[:2]) >= 100 and a in self.id and b in self.id \
                    and self.id[a] != self.id[b]:
                for x, y in ((a, b), (b, a)):
                    out[self.id[x]].setdefault('apart', []).append(self.id[y])
        return out

    # ---------- one way of looking

    def answers(self, p):
        return [pair(p.of(a)) for a in self.asks]

    def seen(self, who):
        return {self.id[n] for n in self.passes[who].here if n in self.id}

    def movable(self, who):
        """The nodes that carry faith of their own, so that leaving them out means something."""
        p = self.passes[who]
        return [n for n in self.group if n in self.seen(who) and any(p.weights(m) for m in self.group[n] if m in p.here)]

    def ranges(self, p, ids):
        """How far each node is believed. Where wordings of one node differ, because the match is not certain, the best known one."""
        out = {}
        for n in ids:
            all_ = [p.of(m) for m in self.group[n] if m in p.here]
            all_ = [a for a in all_ if a] or [None]
            out[n] = pair(min(all_, key=lambda a: a.high - a.low if a else 0))
        return out

    def order(self, who, effect):
        """The steps in the order in which the verdict builds up: a branch at a time, reasons first, objections after what they hit."""
        p = self.passes[who]
        rules = {self.id[n]: p.g.nodes[n] for n in p.rules if n in self.id and p.weights(n)}
        into = {}
        for n in sorted(rules, key=lambda n: (rules[n].sort != 'so', -effect.get(n, 0))):
            into.setdefault(self.aim(rules[n])[0], []).append(n)
        out, seen = [], set()

        def visit(n):
            if n in seen:
                return
            seen.add(n)
            before = [self.id[x] for x in rules[n].reasons] if n in rules else into.get(n, [])
            for x in before:
                visit(x)
            if n in rules:
                out.append(n)
                for x in into.get(n, []):
                    visit(x)
        for a in self.asks:
            visit(a)
        return out

    def names(self, ids):
        return {m for n in ids for m in self.group[n]}

    # ---------- what the page needs passes for, each on its own so that they can run side by side

    def without(self, who, n):
        with rougher(self.big):
            return self.answers(Less(self.g, self.names([n]), who=who, focus=self.asks, like=self.passes[who]))

    def upto(self, who, steps, k):
        """The state after the first k steps: how far each node reached so far is believed."""
        with rougher(self.big):
            p = Less(self.g, self.names(steps[k:]), who=who, focus=self.passes[who].here, like=self.passes[who])      # also what is not joined to an answer yet
            return self.ranges(p, {*self.asks} | {self.id[n] for n in p.here if n in self.id}), pair_one(p.clash)

    def parting(self, me, other):
        with rougher(self.big):
            now, all_ = partings(self.g, me, other)
        row = lambda v: [pair(v[a]) for a in self.asks]
        return {'now': row(now), 'partings': [
            {'kind': p.kind, 'node': self.id[p.node], 'mine': p.mine, 'theirs': p.theirs, 'after': row(p.after), 'moves': round(100 * p.moves, 1)}
            for p in all_ if p.node in self.id]}

    def turned(self, claim, high):
        """Who and what would be to blame if this were the outcome."""
        g = deepcopy(self.g)
        try:
            told = learn(g, claim, high, high)
        except ValueError:
            return None
        return {self.id.get(n, n): [round(v, 2) for v in t] for n, t in told.items()}


def pair_one(x):
    return round(100 * x, 1)


here = None           # the chain that this worker looks at


def start(g, question):
    global here
    here = Chain(g, question)


def work(job):
    return getattr(here, job[0])(*job[1:])


def many(g, question, jobs, slow, say):
    """Do jobs side by side if they take long enough to be worth it."""
    if not slow or len(jobs) < 4:
        start(g, question)
        return [work(j) for j in jobs]
    out = []
    with get_context('spawn').Pool(min(len(jobs), os.cpu_count() or 1), start, (g, question)) as pool:      # the same on every system
        for i, r in enumerate(pool.imap(work, jobs), 1):
            out.append(r)
            say(f'  {i} of {len(jobs)}')
    return out


def gather(g, question, name='', say=lambda text: None):
    """Everything the page shows about one question."""
    began = time.time()
    c = Chain(g, question)
    slow = time.time() - began > .4
    views = list(c.passes)
    jobs = [('without', w, n) for w in views for n in c.movable(w)]
    jobs += [('parting', a, b) for a in c.agents for b in c.agents if a != b]
    results = [(a, 100.) for a in c.asks] + ([(c.asks[0], 0.)] if len(c.asks) == 1 else [])
    jobs += [('turned', *r) for r in results if not g.outcomes.keys() & set(c.asks)]
    if slow:
        say(f'{name}: seeing what each step does')
    got = dict(zip(jobs, many(g, question, jobs, slow, say)))
    out = {'name': name, 'question': c.text, 'asks': list(c.asks), 'agents': {
        a: {'text': g.nodes[a].text, 'behind': g.nodes[g.nodes[a].behind].text if g.nodes[a].behind else '',
            'counts': list(g.declared[a][:2]) if a in g.declared else None} for a in g.of('agent')},
        'nodes': c.nodes(), 'views': {}, 'pairs': {}, 'turned': []}
    later = []
    for w in views:
        p = c.passes[w]
        full = c.answers(p)
        without = {n: got['without', w, n] for n in c.movable(w)}
        moves = {n: change(full, v) for n, v in without.items()}
        steps = c.order(w, moves)
        later += [('upto', w, steps, k) for k in range(len(steps) + 1)]
        out['views'][w or ''] = {
            'range': c.ranges(p, sorted(c.seen(w))), 'clash': pair_one(p.clash), 'give': pair_one(p.give),
            'less': {n: {'after': v, 'moves': moves[n]} for n, v in without.items()}, 'steps': steps, 'states': []}
    if slow:
        say(f'{name}: playing the verdict step by step')
    for (_, w, _, _), (ranges, clash) in zip(later, many(g, question, later, slow, say)):
        out['views'][w or '']['states'].append({'range': ranges, 'clash': clash})
    for v in out['views'].values():                                 # keep only what each step changes
        last = {}
        for s in v['states']:
            s['range'], last = {n: r for n, r in s['range'].items() if last.get(n, 0) != r}, s['range']
    out['pairs'] = {f'{j[1]}|{j[2]}': r for j, r in got.items() if j[0] == 'parting'}
    out['turned'] = [{'claim': j[1], 'result': j[2], 'told': r} for j, r in got.items() if j[0] == 'turned' and r]
    out['elsewhere'] = [x.text for n, x in g.nodes.items() if x.role in ('claim', 'source') and n not in c.id and x.text]
    return out


def change(before, after):
    """By how many points the answers move, both ends of every answer added up. The same measure as in a lesson."""
    return round(sum(abs(x - y) for a, b in zip(before, after) for x, y in zip(a or [0, 0], b or [100, 100])), 1)

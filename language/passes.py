"""The one pass that runs both ways, by the theory of hints.

Every faith is a hint: a range 80-95 proves the thing in 80 of 100 draws, disproves it in 5, and says nothing in 15.
Proofs flow from node to node through the rules. How far a claim is believed is the share of draws that prove it,
out of the draws that do not contradict themselves. An outcome is one more hint, so blame is the same pass once more.
"""
import copy
from dataclasses import dataclass
from itertools import combinations, product

from .diagram import SAMPLES, Draws, Sampled, TooBig
from .form import owner
from .merge import READER, Groups, longer_paths, matches

FIRM = 0.01        # the narrowest range a rule, source or agent is taken to have: a hundred cases. So none is ever quite certain


def cases(low, high):
    """A range as a record of cases (Walley's formula with one unknown case): 80-95 is 5.3 held and 0.3 failed."""
    if high - low < FIRM:
        mid = min(max((low + high) / 2, FIRM / 2), 1 - FIRM / 2)
        low, high = mid - FIRM / 2, mid + FIRM / 2
    return low / (high - low), (1 - high) / (high - low)


def as_range(held, failed):
    n = held + failed + 1
    return held / n, 1 - failed / n


@dataclass
class Answer:
    low: float
    high: float


class Pass:
    """One forward pass.

    who     only this agent's graph, taken at their word
    arrows  use exactly these faiths {(agent, name): (low, high)}, taken at their word, with matches taken as certain
    wider   how much wider (in points) the answer may get in exchange for skipping weak branches
    like    a pass over the same graph and for the same `who`: what counts as one there counts as one here, and if it took random
            draws, so does this one. That saves most of the time
    """
    def __init__(self, g, who=None, arrows=None, wider=0, focus=None, like=None):
        self.g, self.d = g, Draws()
        self.trusting = who is not None or arrows is not None
        given = arrows if arrows is not None else {k: v[:2] for k, v in g.faith.items() if who in (None, k[0])}
        self.arrows = {k: (v[0] / 100, v[1] / 100) for k, v in given.items()}
        self.match = like.match if like else {} if who is not None else matches(g)
        self.at = like.at if like else Groups(g, self.match)
        self.long = like.long if like else {} if who is not None else longer_paths(g, self.at)
        self.focus = set(focus or g.answers)
        self.big = like is not None and isinstance(like.d, Sampled)
        self.rules = {n: r for n, r in g.rules.items() if who is None or self.is_used(n)}
        self.skipped, self.slack = [], 0.
        self.trim()
        if wider and not self.trusting:
            self.skip(wider / 100)
        self.work_out()

    def work_out(self):
        try:
            if self.big:
                raise TooBig
            self.build()
            self.solve()
            self.d.limit = float('inf')                             # reading off the result adds little
        except TooBig:                                              # then by a million random draws instead of exactly
            self.d = Sampled()
            self.__dict__.pop('outcome_draw', None)
            self.build()
            self.solve()

    @property
    def give(self):
        """How far a shown number may be off, in shares: 0 if it was worked out exactly, else four standard errors."""
        if not isinstance(self.d, Sampled):
            return 0.
        kept = [(self.d.chance(e), w) for e, w in self.kept]
        return 2 / (self.d.size * max(sum(c * w for c, w in kept) ** 2 / max(sum(c * w * w for c, w in kept), 1e-12), 1e-6)) ** .5

    # ---------- what matters for the question

    def is_used(self, n):
        return any(x == n or x == self.g.nodes[n].by for _, x in self.arrows)

    def touching(self, rules, start):
        """Everything joined to `start` by rules and matches. Agents are left out: what they say elsewhere has no bearing here."""
        near = {}

        def join(*ns):
            for a in ns:
                near.setdefault(a, set()).update(ns)
        for n, r in rules.items():
            join(n, *r.reasons, r.aim[1] if isinstance(r.aim, tuple) else r.aim)
        for a, b in self.match:
            join(a, b)
        for _, asks in self.g.questions.values():
            join(*asks)
        for a, b in combinations(self.g.of('source'), 2):
            if self.at[a] == self.at[b]:
                join(a, b)
        for q, way in self.long.items():
            if q in rules:
                join(q, *way)
        seen, left = set(), list(start)
        while left:
            x = left.pop()
            if x not in seen:
                seen.add(x)
                left += near.get(x, ())
        return seen

    def trim(self):
        self.here = self.touching(self.rules, self.focus)
        self.rules = {n: r for n, r in self.rules.items() if n in self.here}

    def most(self):
        """For every node, the most faith that can come through to prove it."""
        g, held = self.g, {}
        for (a, x), (low, high) in self.arrows.items():
            held[x] = max(held.get(x, 0), *(v[0] for v in self.weights(x).values()))
        for n in self.rules:
            held.setdefault(n, max([v[0] for v in self.weights(n).values()], default=0))
        up = {n: 1. for n in self.here}
        for _ in range(len(up) + 1):
            new = {}
            for n in up:
                group = [m for m in up if self.at[m] == self.at[n]]
                got = sum(held.get(m, 0) for m in group) + sum(
                    min([up[r]] + [up[x] for x in rule.reasons if x not in rule.without]) for r, rule in self.rules.items()
                    if rule.sort == 'so' and rule.aim in group)
                new[n] = 1. if n in g.answers or n in g.outcomes or g.nodes[n].role == 'rule' and (
                    n in self.long or any(n in w for w in self.long.values())) else min(1., got)
            if new == up:
                break
            up = new
        return {r: min([up[r]] + [up[x] for x in rule.reasons if x not in rule.without]) for r, rule in self.rules.items()}

    def skip(self, budget):
        """The cut-off: leave out the branches through which least faith can come, and remember how much that was."""
        while True:
            for size, r in sorted((v, k) for k, v in self.most().items()):
                if self.slack + size > budget:
                    return
                rest = {n: x for n, x in self.rules.items() if n != r}
                branch = self.touching(rest, self.rules[r].reasons)
                if branch & self.focus or r in self.long or any(r in w for w in self.long.values()) or any(
                        self.at[n] == self.at[r] for n in rest) or branch & set(self.g.outcomes):
                    continue
                clash = self.clash_within(branch, rest)
                if self.slack + size + clash > budget:
                    continue
                self.slack += size + clash
                self.skipped.append(r)
                self.rules = {n: x for n, x in rest.items() if n not in branch}
                self.here -= branch | {r}
                break
            else:
                return

    def clash_within(self, branch, rules):
        """How often the skipped branch contradicts itself, which would also have shifted the answer a little."""
        part = object.__new__(Pass)
        part.__dict__.update(self.__dict__)
        part.d, part.here, part.focus = Draws(), set(branch), set(branch)
        part.rules = {n: r for n, r in rules.items() if n in branch}
        part.slack = 0.
        part.work_out()
        return part.clash

    # ---------- draws

    def base(self, n):
        """The rule whose weight this one uses."""
        while n in self.g.nodes and self.g.nodes[n].role == 'rule' and self.g.nodes[n].by and not any(x == n for _, x in self.arrows):
            n = self.g.nodes[n].by
        return n

    def record(self, n):
        if self.trusting:
            return 0., 0.
        g = self.g
        root = self.at[self.root(n)] if g.nodes[n].role != 'agent' else n
        same = [v for m, v in g.records.items() if
                (m == n or g.nodes[m].role == g.nodes[n].role != 'agent' and self.same(self.root(m), self.root(n), root))]
        return sum(v[0] for v in same), sum(v[1] for v in same)

    def root(self, n):
        while self.g.nodes[n].role == 'rule' and self.g.nodes[n].by:
            n = self.g.nodes[n].by
        return n

    def same(self, a, b, _=None):
        """Whether two rules or two sources are one node."""
        if a == b:
            return True
        x, y = self.g.nodes[a], self.g.nodes[b]
        if x.role != y.role or x.role != 'rule':
            return self.at[a] == self.at[b]
        if (x.sort, x.tells) != (y.sort, y.tells) or x.sort == 'same' or READER in (owner(a), owner(b)):
            return False
        aims = (x.aim, y.aim)
        if any(isinstance(z, tuple) for z in aims):
            alike = x.aim == y.aim
        else:
            alike = self.same(*aims) if all(self.g.nodes[z].role == 'rule' for z in aims) else self.at[x.aim] == self.at[y.aim]
        seen = lambda z: sorted((self.at[r], r in z.without) for r in z.reasons)
        return alike and seen(x) == seen(y)

    def weights(self, n):
        """What each agent's faith in a node comes to, once the record of cases is added. None is the record alone."""
        role = self.g.nodes[n].role
        out = {a: v for (a, x), v in self.arrows.items() if x == self.base(n)}
        if role == 'claim':
            return out
        rec = self.record(n)
        if not self.trusting:
            out = {a: as_range(*(s + r for s, r in zip(cases(*v), rec))) for a, v in out.items()}
        if any(rec):
            out[None] = as_range(*rec)
        return out

    def declared(self, n):
        low, high, _ = self.g.declared[n]
        return as_range(*(s + r for s, r in zip(cases(low / 100, high / 100), self.record(n))))

    def build(self):
        g, d = self.g, self.d
        self.counts = {}
        speaking = sorted({a for a, x in self.arrows})
        for a in speaking:                                          # an agent counts, or does not; all it says hangs on that
            if self.trusting or a not in g.declared:                # an agent alone in a graph is taken at their word
                self.counts[a] = d.full
                continue
            stands = g.nodes[a].behind
            if stands and stands not in self.counts:
                p = self.declared(stands)[0]
                self.counts[stands] = d.when(d.draw((p, 1 - p)), {0})
            p = self.declared(a)[0]
            self.counts[a] = d.both(d.when(d.draw((p, 1 - p)), {0}), self.counts.get(stands, d.full))
        order, left = [], sorted(self.focus)                        # one draw per node, each branch kept together
        while left:
            x = left.pop(0)
            if x in order or x not in self.here:
                continue
            order.append(x)
            left = [*getattr(g.nodes[x], 'reasons', ()), *(
                n for n, r in sorted(self.rules.items()) if r.aim == x or isinstance(r.aim, tuple) and r.aim[1] == x), *left]
        order += sorted(self.here - set(order))
        self.members = {}
        for n in order:                                             # agents who look at the same node share its draw
            for first in self.members:
                if self.same(first, n):
                    self.members[first].append(n)
                    break
            else:
                self.members[n] = [n]
        self.carried = {}                                           # faith in a step drawn in one go, carried onto the longer path
        for q, way in self.long.items():
            if q in self.rules and all(w in self.rules for w in way):
                for a, (low, high) in self.weights(q).items():
                    for w in way:
                        self.carried.setdefault(w, []).append((a, low ** (1 / len(way)), high ** (1 / len(way)), q))
        self.hints = {}                                             # node -> [(agent, proves, disproves, carried from)]
        for first, names in self.members.items():
            said = {n: [(a, *v, None) for a, v in self.weights(n).items()] + self.carried.get(n, []) for n in names}
            cuts = sorted({0., 1.} | {round(v, 12) for vs in said.values() for _, low, high, _ in vs for v in (low, high)})
            parts = list(zip(cuts, cuts[1:]))
            u = d.draw(b - a for a, b in parts) if any(said.values()) else None
            for n, vs in said.items():
                self.hints[n] = [(a, d.when(u, {i for i, p in enumerate(parts) if p[1] <= low + 1e-11}),
                                  d.when(u, {i for i, p in enumerate(parts) if p[0] >= high - 1e-11}), q) for a, low, high, q in vs]
        self.joined, self.alike = {}, []                            # when two names are one node
        for (a, b), (m, bits) in self.match.items():
            if a not in self.here or b not in self.here:
                continue
            if self.trusting:
                self.joined[a, b] = d.full
                continue
            proves = d.any(*(d.both(d.when(d.draw((v[0], 1 - v[0])), {0}), self.counts[who]) for who, v in self.weights(m).items()))
            place = 1 - 2 ** -bits                                  # a length as a range, by the published conversion
            self.joined[a, b] = d.both(proves, d.when(d.draw((place, 1 - place)), {0}))
        for names in self.members.values():
            for a, b in combinations(names, 2):
                self.alike.append((a, b, self.one(a, b)))
        self.opened = {q: (way, self.path_joined(q, way)) for q, way in self.long.items()
                       if q in self.rules and all(w in self.rules for w in way)}

    def one(self, a, b):
        """When two names stand for one node: at once for shared names, by its reasons and aim for a rule."""
        if a == b:
            return self.d.full
        x, y = self.g.nodes[a], self.g.nodes[b]
        if x.role != 'rule':
            return self.joined.get(tuple(sorted((a, b))), self.d.full if x.role == 'source' else 0)
        parts = [self.d.full if x.aim == y.aim else self.one(x.aim, y.aim)]
        parts += [self.one(r, s) for r in x.reasons for s in y.reasons if self.at[r] == self.at[s]]
        return self.d.all(*parts)

    def path_joined(self, q, way):
        g, parts = self.g, [self.one(self.g.nodes[q].aim, self.g.nodes[way[0]].aim)]
        for r in g.nodes[q].reasons:
            parts += [self.one(r, s) for w in way for s in g.nodes[w].reasons if self.at[s] == self.at[r]]
        return self.d.all(*parts)

    # ---------- proofs

    def solve(self):
        """Proofs under the well-founded reading: a rule that is spoken against is set aside only if the objection stands."""
        targets = {r.aim for r in self.rules.values() if r.sort == 'so not' and self.is_set_aside(r.aim)}
        if targets:
            sure = self.run(dict.fromkeys(self.with_twins(targets), self.d.full))[1]
            while True:
                maybe = self.run(sure)[1]
                more = self.run(maybe)[1]
                if more == sure:
                    break
                sure = more
            self.run(maybe)
            self.aside = maybe
        else:
            self.run({})
            self.aside = {}
        d = self.d
        self.clash_event = d.any(*(d.all(self.T[n], self.F[n], d.no(self.aside.get(n, 0))) for n in self.here))
        self.clash = d.chance(self.clash_event)
        self.kept = self.weighed()

    def weighed(self):
        """The draws that do not contradict themselves, in parts, each with its weight.

        Whoever reports two sources that disagree is no less reliable for it. Without weights they would be blamed: the draws in which
        they do not count contradict nothing, so the more an agent reads, the more of the draws left over would be ones without them,
        and every verdict would drift to "I don't know". So what each agent contradicts alone is made up for before asking who counts,
        as in the usual order: first each one's own evidence, then how far they count, then all together. Contradictions between agents
        and with an outcome still speak against them."""
        d, free = self.d, self.d.no(self.clash_event)
        torn = {}
        if not self.trusting and self.clash_event != 0:
            for a in sorted({a for a, _ in self.arrows}):
                own = d.no(self.clash_alone(a))
                if d.chance(own) < 1:
                    torn[a] = own
        out = []
        for who in product((True, False), repeat=len(torn)):
            here = d.all(free, *(self.counts[a] if yes else d.no(self.counts[a]) for a, yes in zip(torn, who)))
            whole = d.chance(d.all(*(own for own, yes in zip(torn.values(), who) if yes)))
            if d.chance(here) > 0 and whole > 1e-12:
                out.append((here, 1 / whole))
        return out

    def clash_alone(self, a):
        """The draws in which one agent's own graph contradicts itself, before any outcome, if nobody else spoke."""
        q = copy.copy(self)
        q.trusting, q.counts = True, {x: self.d.full if x == a else 0 for x in self.counts}
        ours = {n for n, hints in self.hints.items() if any(who in (a, None) for who, *_ in hints)}
        q.rules = {n: r for n, r in self.rules.items() if n in ours}
        q.here = ours | {x for r in q.rules.values() for x in (*r.reasons, r.aim) if x in self.here} | {
            x for _, asks in self.g.questions.values() for x in asks if x in self.here}
        q.hints = {n: v for n, v in self.hints.items() if n in ours}
        q.alike = [(x, y, when) for x, y, when in self.alike if x in q.here and y in q.here]
        q.solve()
        return q.clash_event

    def is_set_aside(self, aim):
        return isinstance(aim, tuple) or self.g.nodes[aim].role != 'claim'

    def with_twins(self, targets):
        out = set(targets)
        for names in self.members.values():
            if out & set(names):
                out |= set(names)
        for q, way in self.long.items():
            if q in out:
                out |= {way[0], *next((ns for ns in self.members.values() if way[0] in ns), ())}
        return out

    def run(self, aside):
        """Least set of proofs, given what is set aside. Also keeps apart what an outcome itself shows, directly or
        backwards through a rule. What it only makes likely by running a rule forwards is not counted as shown."""
        g, d, one, some = self.g, self.d, self.d.all, self.d.any
        off = lambda n: d.no(aside.get(n, 0))
        T, F = {n: 0 for n in self.here}, {n: 0 for n in self.here}
        for n, hints in self.hints.items():
            gates = []
            for a, proves, disproves, q in hints:
                if a is None:
                    continue
                gate = one(self.counts[a], off((a, q or self.base(n))))
                if q:
                    gate = one(gate, off(q), self.opened[q][1])
                gates.append(gate)
                T[n], F[n] = some(T[n], one(gate, proves)), some(F[n], one(gate, disproves))
            for a, proves, disproves, q in hints:
                if a is None:
                    alone = one(*(d.no(x) for x in gates))
                    T[n], F[n] = some(T[n], one(alone, proves)), some(F[n], one(alone, disproves))
        seenT, seenF = dict.fromkeys(self.here, 0), dict.fromkeys(self.here, 0)      # proofs that use an outcome
        for n, (low, high, _) in g.outcomes.items():
            if n in self.here and not self.trusting:
                if n not in self.__dict__.setdefault('outcome_draw', {}):
                    self.outcome_draw[n] = d.draw((low / 100, (high - low) / 100, 1 - high / 100))
                u = self.outcome_draw[n]
                seenT[n], seenF[n] = d.when(u, {0}), d.when(u, {2})
                T[n], F[n] = some(T[n], seenT[n]), some(F[n], seenF[n])
        live = {n: one(off(n), *(d.no(self.opened[n][1]) for _ in (0,) if n in self.opened)) for n in self.here}

        def add(store, n, premises, seen=None, shown=0):
            """premises: events that together prove n. shown: the one among them that the outcome shows, if any."""
            whole, changed = one(*premises), False
            for where, what in ((store, whole), (seen, one(shown, whole))) if seen else ((store, whole),):
                new = some(where[n], what)
                changed |= new != where[n]
                where[n] = new
            return changed

        moving = True
        while moving:
            moving = False
            for n, r in self.rules.items():
                if isinstance(r.aim, tuple) or r.sort == 'so not' and self.is_set_aside(r.aim):
                    continue
                works = one(T[n], live[n])
                has = {x: one((F if x in r.without else T)[x], off(x)) for x in r.reasons}
                moving |= add(T if r.sort == 'so' else F, r.aim, [works, *has.values()])
                if g.nodes[r.aim].role == 'claim':                                     # the same rule, backwards
                    denied, shown = (F[r.aim], seenF[r.aim]) if r.sort == 'so' else (T[r.aim], seenT[r.aim])
                    for x in r.reasons:
                        no, seen = (T, seenT) if x in r.without else (F, seenF)
                        moving |= add(no, x, [works, denied] + [v for y, v in has.items() if y != x], seen, shown)
                    moving |= add(F, n, [live[n], denied, *has.values()], seenF, shown)
                if r.tells:                                                            # where it fails, the opposite holds
                    fails = one(F[n], live[n])
                    moving |= add(F, r.aim, [fails, *has.values()])
                    for x in r.reasons:
                        no, seen = (T, seenT) if x in r.without else (F, seenF)
                        moving |= add(no, x, [fails, T[r.aim]] + [v for y, v in has.items() if y != x], seen, seenT[r.aim])
                    moving |= add(T, n, [live[n], T[r.aim], *has.values()], seenT, seenT[r.aim])
            for _, asks in g.questions.values():
                if len(asks) > 1 and asks[0] in self.here:                             # exactly one of the answers holds
                    for a in asks:
                        rest = [b for b in asks if b != a]
                        for b in rest:
                            moving |= add(F, b, [T[a]], seenF, seenT[a])
                        moving |= add(T, a, [F[b] for b in rest], seenT, some(*(seenF[b] for b in rest)))
            for a, b, when in self.alike:
                for x, y in ((a, b), (b, a)):
                    moving |= add(T, x, [when, T[y]], seenT, seenT[y])
                    moving |= add(F, x, [when, F[y]], seenF, seenF[y])
        self.T, self.F, self.seenT, self.seenF, self.live = T, F, seenT, seenF, live
        hit = {}
        for n, r in self.rules.items():
            if r.sort == 'so not' and self.is_set_aside(r.aim):
                fires = one(T[n], live[n], *(one((F if x in r.without else T)[x], off(x)) for x in r.reasons))
                hit[r.aim] = some(hit.get(r.aim, 0), fires)
        for a, b, when in self.alike:
            if a in hit or b in hit:
                was = hit.get(a, 0), hit.get(b, 0)
                hit[a], hit[b] = some(was[0], one(when, was[1])), some(was[1], one(when, was[0]))
        for q, (way, when) in self.opened.items():
            if q in hit:                                                               # an objection to the short step meets the long way
                hit[way[0]] = some(hit.get(way[0], 0), one(when, hit[q]))
        return T, hit

    # ---------- reading the result

    def share(self, event):
        """The chance of an event among the draws that do not contradict themselves."""
        whole = sum(w * self.d.chance(e) for e, w in self.kept)
        return sum(w * self.d.chance(self.d.both(event, e)) for e, w in self.kept) / whole if whole > 1e-12 else None

    def of(self, n):
        """The range of faith in a node, or None if everything contradicts everything."""
        if n not in self.here:
            return Answer(0., 1.)
        low, down = self.share(self.T[n]), self.share(self.F[n])
        if low is None:
            return None
        if self.slack:                                                                 # what was skipped could have landed anywhere
            most = max(w for _, w in self.kept)                                        # and might have changed the weights too
            k, e = sum(w * self.d.chance(x) for x, w in self.kept) / most, self.slack
            more = max(0., 1 - e * most) if most > 1 else 1.
            low, down = (max(0., min((v * k - e) / k, v * k / (k + e)) * more) for v in (low, down))
        return Answer(min(1., max(0., low)), min(1., max(low, 1 - down)))

    def case(self, n):
        """What the outcome says about a rule: (held, failed), each a share of one case. The rest is "can't tell"."""
        r = self.g.nodes[n]
        if n not in self.here or self.is_set_aside(r.aim):
            return 0., 0.
        d, off = self.d, lambda x: self.d.no(self.aside.get(x, 0))
        ready = d.all(off(n), *(d.both((self.F if x in r.without else self.T)[x], off(x)) for x in r.reasons))
        good, bad = (self.seenT, self.seenF) if r.sort == 'so' else (self.seenF, self.seenT)
        return self.share(d.both(ready, good[r.aim])) or 0., self.share(d.both(ready, bad[r.aim])) or 0.

    def case_of_source(self, s, n):
        """The same for a source, by way of one rule that rests on it."""
        r = self.g.nodes[n]
        if n not in self.here or self.is_set_aside(r.aim):
            return 0., 0.
        d, off = self.d, lambda x: self.d.no(self.aside.get(x, 0))
        ready = d.all(self.T[n], off(n), off(s), *(d.both((self.F if x in r.without else self.T)[x], off(x)) for x in r.reasons if x != s))
        good, bad = (self.seenT, self.seenF) if r.sort == 'so' else (self.seenF, self.seenT)
        return self.share(d.both(ready, good[r.aim])) or 0., self.share(d.both(ready, bad[r.aim])) or 0.

    def shown(self, n):
        """How far the outcome shows a claim to hold, and to fail."""
        return (self.share(self.seenT[n]) or 0., self.share(self.seenF[n]) or 0.) if n in self.here else (0., 0.)


def one_case(held, failed):
    """However often something was used on the way to an outcome, one outcome is one case of it at most."""
    size = max(1., held + failed)
    return held / size, failed / size


def learn(g, claim, low, high, why=''):
    """The backward pass: take in an outcome, share out one case of praise or blame, and add it to the records.
    A half-certain case adds only the parts that are certain: "can't tell" adds nothing.
    Returns {name: (held, failed)}."""
    if claim in g.outcomes:
        raise ValueError(f'the outcome of "{claim}" has already been taken in')
    g.outcomes[claim] = (low, high, why)
    now = Pass(g, focus={claim})
    told, seen = {}, {}
    rule_groups = [ns for ns in ([n for n in names if n in now.rules] for names in now.members.values()) if ns]
    for names in rule_groups:
        got = max((now.case(n) for n in names), key=sum)
        seen.update(dict.fromkeys(names, got))
        name = now.root(names[0])                                                      # every use of a rule goes to the same record
        told[name] = tuple(map(sum, zip(told.get(name, (0., 0.)), got)))
    told = {n: one_case(*v) for n, v in told.items()}
    for first, names in now.members.items():
        if g.nodes[first].role == 'source':
            each = [max((now.case_of_source(s, n) for n in ns for s in g.nodes[n].reasons if s in names), key=sum, default=(0., 0.))
                    for ns in rule_groups]
            got = one_case(*map(sum, zip(*each))) if each else (0., 0.)
            seen.update(dict.fromkeys(names, got))
            told[first] = got
    for a in sorted(g.of('agent')):
        held = failed = shown = 0.
        for (who, x), (l, h, _) in g.faith.items():
            if who != a or x not in now.here:
                continue
            true, false = now.shown(x) if g.nodes[x].role == 'claim' else seen.get(x, (0., 0.))
            true, false = one_case(true, false)
            pro, con = l / 100, 1 - h / 100
            miss = true * con ** 2 + false * pro ** 2                                  # Brier's score: an honest range does best
            shown += true + false
            held, failed = held + (true + false) * (pro + con) - miss, failed + miss
        size = max(1., shown)                                                          # one case, by what was shown and not by what they said
        told[a] = held / size, failed / size
    told = {n: v for n, v in told.items() if sum(v) > 1e-9}
    for n, (held, failed) in told.items():
        old = g.records.get(n, (0., 0.))
        g.records[n] = round(old[0] + held, 4), round(old[1] + failed, 4)
    return told

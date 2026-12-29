"""Decision diagrams over independent draws with any number of outcomes. They give exact chances without listing every case."""

LIMIT = 1_500_000


class TooBig(Exception):
    """The question hangs together too much to be worked out exactly."""


class Draws:
    """Events are whole numbers: 0 never, 1 always, others are nodes (draw, one event per outcome)."""
    def __init__(self):
        self.chances = []                            # per draw: the chance of each outcome
        self.node = [None, None]
        self.known, self.memo, self.weight = {}, {}, {0: 0., 1: 1.}

    def draw(self, chances):
        self.chances.append(tuple(chances))
        return len(self.chances) - 1

    def make(self, var, kids):
        if all(k == kids[0] for k in kids):
            return kids[0]
        k = (var, kids)
        if k not in self.known:
            if len(self.node) > LIMIT:
                raise TooBig()
            self.known[k] = len(self.node)
            self.node.append(k)
        return self.known[k]

    def when(self, var, outcomes):
        return self.make(var, tuple(int(i in outcomes) for i in range(len(self.chances[var]))))

    def both(self, a, b):
        if a == b or b == 1:
            return a
        if a == 1:
            return b
        if not a or not b:
            return 0
        k = (a, b) if a < b else (b, a)
        if k not in self.memo:
            (v, x), (w, y) = self.node[a], self.node[b]
            top = min(v, w)
            size = len(self.chances[top])
            x, y = x if v == top else (a,) * size, y if w == top else (b,) * size
            self.memo[k] = self.make(top, tuple(map(self.both, x, y)))
        return self.memo[k]

    def no(self, a):
        if a < 2:
            return 1 - a
        if (a,) not in self.memo:
            v, x = self.node[a]
            self.memo[a,] = self.make(v, tuple(map(self.no, x)))
        return self.memo[a,]

    def all(self, *events):
        out = 1
        for e in events:
            out = self.both(out, e)
        return out

    def any(self, *events):
        return self.no(self.all(*map(self.no, events)))

    def chance(self, a):
        if a not in self.weight:
            v, x = self.node[a]
            self.weight[a] = sum(p * self.chance(k) for p, k in zip(self.chances[v], x) if p)
        return self.weight[a]

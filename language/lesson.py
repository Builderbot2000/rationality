"""Where two chains part, and how much each parting matters: the note of differences, read as a lesson."""
from dataclasses import dataclass, field

from .form import owner
from .merge import READER
from .passes import Pass


@dataclass
class Parting:
    kind: str                    # step | faith
    node: str                    # the other's rule, or the node both put faith in
    mine: object                 # my faith, for kind "faith"
    theirs: object
    after: dict = field(default_factory=dict)      # my answers if I took this over
    moves: float = 0.


def joints(g):
    """The steps a reader drew between the chains. They are nobody's own, so whoever takes over a claim takes them along."""
    return {(READER, n): g.faith[READER, n][:2] for n, r in g.rules.items() if owner(n) == READER and (READER, n) in g.faith}


def own(g, me):
    return {k: v[:2] for k, v in g.faith.items() if k[0] == me}


def partings(g, me, other):
    """What `me` would learn from `other`: (my answers now, partings with the largest effect first).
    Every parting is tried alone on my own graph, with my own faith everywhere else."""
    for a in (me, other):
        if a not in g.of('agent'):
            raise ValueError(f'"{a}" is not an agent here')
    mine, theirs = own(g, me), own(g, other) | joints(g)
    whose = {x: k for k in theirs for x in k[1:]}
    base = Pass(g, arrows=mine)
    answers = lambda p: {a: p.of(a) for a in sorted(g.answers)}
    now = answers(base)
    group = {n: ns for ns in Pass(g, arrows={**mine, **theirs}, like=base).members.values() for n in ns}

    def drawn(who, faiths):
        """What an agent has in their graph: what they put faith in, and what their rules join."""
        out = {x for _, x in faiths}
        for n in list(out):
            if n in g.rules:
                out |= {*g.nodes[n].reasons, g.nodes[n].aim}
        return out

    have = drawn(me, mine)
    known = lambda n: any(m in have for m in group.get(n, [n]) if not isinstance(m, tuple))
    held = lambda n: next((mine[me, m] for m in group.get(n, [n]) if (me, m) in mine), None)
    heard = drawn(other, own(g, other))
    their_rules = [x for a, x in theirs if x in g.rules and (a != READER or all(known(n) or n in heard for n in g.nodes[x].reasons))]
    folded = {w for q, way in base.long.items() if (me, q) in mine for w in way}
    folded |= {q for q, way in base.long.items() if all((me, w) in mine for w in way)}

    def behind(n, seen):
        """A step with everything the other has behind it, as far as it is new to me."""
        if n in seen or known(n) and seen:
            return seen
        seen.add(n)
        for x in g.nodes[n].reasons if n in g.rules else ():
            behind(x, seen)
        for r in their_rules:
            if g.nodes[r].aim == n:
                behind(r, seen)
        return seen

    out = []
    for r in their_rules:
        aim = g.nodes[r].aim
        aim = aim[1] if isinstance(aim, tuple) else aim
        if known(r) or r in folded or not (known(aim) or aim in folded):
            continue                                               # shared already, or only part of a longer new branch
        new = behind(r, set())
        out.append((Parting('step', r, None, theirs[whose[r]]), {**mine, **{whose[x]: theirs[whose[x]] for x in new if x in whose}}))
    done = set()
    for (_, x), v in theirs.items():
        first = group.get(x, [x])[0]
        m = held(x)
        if first in done or m is None or m == v:
            continue
        done.add(first)
        swapped = {k: (v if k[1] in group.get(x, [x]) else w) for k, w in mine.items()}
        out.append((Parting('faith', x, m, v), swapped))
    for p, arrows in out:
        p.after = answers(Pass(g, arrows=arrows, like=base))
        p.moves = sum(abs(p.after[a].low - now[a].low) + abs(p.after[a].high - now[a].high) if p.after[a] and now[a] else 2.
                      for a in now)
    return now, sorted((p for p, _ in out), key=lambda p: (-round(p.moves, 9), p.node))

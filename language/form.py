"""The written form: reading it, writing it back, and rejecting what is badly formed.

A graph is a set of nodes in four roles (claim, source, rule, agent) and the arrows between them.
Which role may point at which is fixed by JOINS, the way a type checker fixes what fits where.
What a claim says is never looked at here.
"""
import re
from dataclasses import dataclass, field

NAME = r'[A-Za-z][\w-]*(?:\.[A-Za-z][\w-]*)*'
TEXT = r'"([^"]*)"'
WORDS = {'question', 'claim', 'must', 'source', 'agent', 'rule', 'declared', 'outcome', 'record', 'so', 'tells', 'not', 'same', 'on', 'by',
         'from', 'asks', 'word'}

# (what points, in which way) -> roles it may point at, or take in
JOINS = {
    ('rule', 'takes'): {'claim', 'source'},
    ('rule', 'so'): {'claim', 'source', 'rule'},
    ('rule', 'so not'): {'claim', 'source', 'rule', 'faith'},
    ('agent', 'faith'): {'claim', 'source', 'rule'},
    ('declared', 'faith'): {'agent', 'source'},
    ('outcome', 'faith'): {'claim'},
    ('record', 'faith'): {'agent', 'source', 'rule'},
}


class Rejected(Exception):
    """The text is not a well-formed graph. Carries every fault found, not only the first."""
    def __init__(self, faults):
        self.faults = faults
        super().__init__('\n'.join(faults))


@dataclass
class Node:
    role: str
    text: str = ''
    words: str = ''              # the original words this was read from
    behind: str = ''             # agent only: a source the agent as a whole stands on
    must: bool = field(default=False, kw_only=True)        # claim only: says what should be, not what is


@dataclass
class Rule(Node):
    reasons: tuple = ()
    sort: str = 'so'             # so | so not | same
    aim: object = None           # a name, or (agent, name) for that agent's faith in it
    by: str = ''                 # another rule of which this is one more use
    tells: bool = False          # a sort of "so": where the rule fails, the claim fails too
    without: frozenset = frozenset()     # those of the reasons it takes in as not holding


@dataclass
class Graph:
    nodes: dict = field(default_factory=dict)       # name -> Node or Rule
    questions: dict = field(default_factory=dict)   # name -> (text, answers)
    faith: dict = field(default_factory=dict)       # (agent, name) -> (low, high, why), in percent
    declared: dict = field(default_factory=dict)    # name -> (low, high, why)
    outcomes: dict = field(default_factory=dict)    # claim -> (low, high, why)
    records: dict = field(default_factory=dict)     # name -> (cases held, cases failed)

    def of(self, role):
        return {n: x for n, x in self.nodes.items() if x.role == role}

    @property
    def rules(self):
        return {n: x for n, x in self.nodes.items() if x.role == 'rule' and x.sort != 'same'}

    @property
    def answers(self):
        return {a for _, asks in self.questions.values() for a in asks}


def owner(name):
    """The agent whose graph a name belongs to: "ana.rain" is Ana's. Shared names have no owner."""
    return name.rsplit('.', 1)[0] if '.' in name else ''


RANGE = r'(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)'
LINES = {
    'question': re.compile(rf'question ({NAME}) {TEXT} asks ({NAME}(?:, *{NAME})*)$'),
    'claim': re.compile(rf'(?:claim|must) ({NAME}) {TEXT}(?: {TEXT})?$'),
    'source': re.compile(rf'source ({NAME}) {TEXT}(?: {TEXT})?$'),
    'agent': re.compile(rf'agent ({NAME})(?: {TEXT})?(?: from ({NAME}))?$'),
    'rule': re.compile(rf'rule ({NAME})(?: by ({NAME}))?: *((?:not )?{NAME}(?: \+ (?:not )?{NAME})*) (so not|so|same|tells) '
                       rf'({NAME})(?: on ({NAME}))?(?: {TEXT})?(?: {TEXT})?$'),
    'record': re.compile(rf'record: ({NAME}) (\d+(?:\.\d+)?) held (\d+(?:\.\d+)?) failed$'),
    'faith': re.compile(rf'({NAME}): *({NAME}) (?:{RANGE}|(yes|no|open))(?: {TEXT})?$'),
}


def read(text):
    g, faults = Graph(), []

    def put(no, name, node):
        if name in WORDS:
            faults.append(f'line {no}: "{name}" is a word of the language and cannot be a name')
        elif name in g.nodes and g.nodes[name] != node:
            faults.append(f'line {no}: "{name}" is already something else')
        else:
            g.nodes[name] = node

    for no, row in enumerate(text.splitlines(), 1):
        row = row.strip()
        if not row or row.startswith('#'):
            continue
        kind = row.split(None, 1)[0].rstrip(':')
        must, kind = kind == 'must', 'claim' if kind == 'must' else kind
        kind = kind if kind in ('question', 'claim', 'source', 'agent', 'rule', 'record') else 'faith'
        m = LINES[kind].match(row)
        if not m:
            faults.append(f'line {no}: cannot be read: {row}')
        elif kind == 'question':
            new = (m[2], tuple(re.split(r', *', m[3])))
            if g.questions.setdefault(m[1], new) != new:
                faults.append(f'line {no}: the question "{m[1]}" is already asked in another way')
        elif kind in ('claim', 'source'):
            put(no, m[1], Node(kind, m[2], m[3] or '', must=must))
        elif kind == 'agent':
            put(no, m[1], Node('agent', m[2] or '', behind=m[3] or ''))
        elif kind == 'rule':
            aim = (m[5], m[6]) if m[6] else m[5]
            reasons = m[3].split(' + ')
            put(no, m[1], Rule('rule', m[7] or '', m[8] or '', '', tuple(x.removeprefix('not ') for x in reasons),
                               'so' if m[4] == 'tells' else m[4], aim, m[2] or '', m[4] == 'tells',
                               frozenset(x[4:] for x in reasons if x.startswith('not '))))
        elif kind == 'record':
            if m[1] in g.records:
                faults.append(f'line {no}: "{m[1]}" already has a record')
            g.records[m[1]] = (float(m[2]), float(m[3]))
        else:
            low, high = {'yes': (100., 100.), 'no': (0., 0.), 'open': (0., 100.)}.get(m[5]) or (float(m[3]), float(m[4]))
            if not low <= high <= 100:
                faults.append(f'line {no}: {low:g}-{high:g} is not a range within 0-100')
            where, key = {'declared': (g.declared, m[2]), 'outcome': (g.outcomes, m[2])}.get(m[1], (g.faith, (m[1], m[2])))
            if key in where:
                faults.append(f'line {no}: {m[1]} already has a faith in "{m[2]}"')
            where[key] = (low, high, m[6] or '')
    faults += check(g)
    if faults:
        raise Rejected(faults)
    return g


def check(g):
    """Every arrow must join roles that fit. Returns the faults in plain words."""
    out = []

    def fits(who, way, name, at):
        role = 'faith' if isinstance(name, tuple) else g.nodes[name].role if name in g.nodes else None
        if role is None:
            out.append(f'{at} points at "{name}", which is not in the graph')
        elif role not in JOINS[who, way]:
            out.append(f'{at}: {"an" if who[0] in "ao" else "a"} {who} cannot {"take in" if way == "takes" else "point at"} '
                       f'{"an" if role == "agent" else "a"} {role} here ("{name}")')
        elif role == 'rule' and g.nodes[name].sort == 'same' and way == 'so':
            out.append(f'{at}: a match can be spoken against, but not made by a rule ("{name}")')

    for n, r in g.of('rule').items():
        at = f'rule {n}'
        if r.sort == 'same':
            ends = [g.nodes[x].role if x in g.nodes else None for x in r.reasons + (r.aim,)]
            if r.without:
                out.append(f'{at}: "same" joins two claims as they stand, without "not"')
            if len(ends) != 2 or ends[0] != ends[1] or ends[0] not in ('claim', 'source') or r.reasons[0] == r.aim:
                out.append(f'{at}: "same" joins two different claims, or two different sources')
            elif g.nodes[r.reasons[0]].must != g.nodes[r.aim].must:
                out.append(f'{at}: what is and what should be are never the same claim')
            continue
        for x in r.reasons:
            fits('rule', 'takes', x, at)
            if x in r.without and x in g.nodes and g.nodes[x].role != 'claim':
                out.append(f'{at}: only a claim can be taken in with "not" ("{x}")')
        if len(set(r.reasons)) < len(r.reasons):
            out.append(f'{at} takes in the same reason twice')
        fits('rule', r.sort, r.aim, at)
        if r.tells and r.aim in g.nodes and g.nodes[r.aim].role != 'claim':
            out.append(f'{at}: "tells" leads to a claim ("{r.aim}")')
        if isinstance(r.aim, tuple) and r.aim not in g.faith:
            out.append(f'{at} speaks against a faith nobody holds ({r.aim[0]} on {r.aim[1]})')
        if r.aim == n or r.aim in r.reasons:
            out.append(f'{at} points back at itself or at its own reason')
        seen, b = {n}, r.by
        while b:
            if b in seen or b not in g.rules:
                out.append(f'{at}: "by" must lead to another rule ("{b}")')
                break
            seen.add(b)
            b = g.nodes[b].by
    for (a, x), _ in g.faith.items():
        if a not in g.of('agent'):
            out.append(f'"{a}" puts faith in "{x}", but is not an agent in the graph')
        else:
            fits('agent', 'faith', x, a)
    for way, where in (('declared', g.declared), ('outcome', g.outcomes), ('record', g.records)):
        for x in where:
            if (way, x) != ('declared', 'word'):                     # how far a claim counts that rests on somebody's word alone
                fits(way, 'faith', x, way)
    out += [f'outcome: "{x}" says what should be, so nothing that happens can settle it' for x in g.outcomes
            if x in g.nodes and g.nodes[x].must]
    if len(g.of('agent')) > 1:
        out += [f'"{a}": with several agents in one graph, how far each counts must be declared' for a in g.of('agent')
                if a not in g.declared]
    behind = {a.behind for a in g.of('agent').values() if a.behind}
    for s in behind:
        if s not in g.of('source'):
            out.append(f'an agent stands on "{s}", which is not a source in the graph')
        elif s not in g.declared:
            out.append(f'agents stand on "{s}", so its faith must be declared')
        elif any(x == s for _, x in g.faith) or any(r.aim == s for r in g.rules.values()):
            out.append(f'agents stand on "{s}", so its faith can only be declared')
    for s in g.declared:
        if s in g.of('source') and s not in behind:
            out.append(f'"{s}": only agents, and sources that agents stand on, take a declared faith')
    for q, (_, asks) in g.questions.items():
        for a in asks:
            if a not in g.of('claim'):
                out.append(f'question {q} asks "{a}", which is not a claim in the graph')
    return out


def notes(g):
    """What is well formed but worth a second look: a "should" drawn out of nothing but an "is"."""
    out = []
    for n, r in g.rules.items():
        if r.sort == 'so' and g.nodes[r.aim].must and r.aim not in g.answers and all(
                g.nodes[x].role == 'claim' and not g.nodes[x].must for x in r.reasons):
            out.append(f'rule {n}: says what should be on the strength of what is, alone. The aim behind it is left unsaid')
    return out


def num(x):
    return f'{round(x, 4):.10g}'


def write(g):
    """The same graph as text. Reading it back gives an equal graph."""
    rng = lambda v: ('open' if tuple(v[:2]) == (0, 100) else f'{num(v[0])}-{num(v[1])}') + (f' "{v[2]}"' if v[2] else '')
    out = [f'question {n} "{t}" asks {", ".join(a)}' for n, (t, a) in g.questions.items()]
    for role in ('source', 'agent', 'claim'):
        for n, x in g.of(role).items():
            text = (f' "{x.text}"' if x.text or role != 'agent' else '') + (f' "{x.words}"' if x.words else '')
            out.append(f'{"must" if x.must else role} {n}{text}' + (f' from {x.behind}' if x.behind else ''))
    for n, r in g.of('rule').items():
        aim = ' on '.join(r.aim) if isinstance(r.aim, tuple) else r.aim
        out.append(f'rule {n}' + (f' by {r.by}' if r.by else '') + f': {" + ".join("not " * (x in r.without) + x for x in r.reasons)} {"tells" if r.tells else r.sort} {aim}'
                   + (f' "{r.text}" "{r.words}"' if r.words else f' "{r.text}"' if r.text else ''))
    out += [f'{a}: {x} {rng(v)}' for (a, x), v in g.faith.items()]
    out += [f'declared: {x} {rng(v)}' for x, v in g.declared.items()]
    out += [f'outcome: {x} {rng(v)}' for x, v in g.outcomes.items()]
    out += [f'record: {x} {num(s)} held {num(f)} failed' for x, (s, f) in g.records.items()]
    return '\n'.join(out) + '\n'

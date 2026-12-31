"""Back into ordinary language, and into a picture."""
from .form import owner
from .merge import READER
from .passes import Pass


SHOWN, SMALL = 7, .005      # a lesson names at most seven partings, each moving the answer by half a point or more


def pct(a):
    if a is None:
        return 'no answer: everything said here contradicts itself'
    f = lambda x: f'{100 * x:.1f}'.rstrip('0').rstrip('.')
    return f'{f(a.low)} to {f(a.high)}%'


def clean(text):
    return text.strip().rstrip('.')


def says(g, n):
    """A node in words. A rule is said by what it joins."""
    if isinstance(n, tuple):
        return f"{n[0]}'s faith in: {says(g, n[1])}"
    x = g.nodes[n]
    if x.role != 'rule':
        return f'"{clean(x.text)}"' if x.text else n
    link = 'which tells whether' if x.tells else {'so': 'so', 'so not': 'so not', 'same': 'is the same as'}[x.sort]
    aim = says(g, x.aim)
    if x.sort == 'so not' and (isinstance(x.aim, tuple) or g.nodes[x.aim].role != 'claim'):
        link = 'which sets aside'
        aim = f'({aim})' if not isinstance(x.aim, tuple) and g.nodes[x.aim].role == 'rule' else aim
    return f'{" and ".join("not " * (r in x.without) + says(g, r) for r in x.reasons)}, {link} {aim}'


def verdict(g, question, wider=0):
    text, asks = g.questions[question]
    p = Pass(g, wider=wider, focus=asks)
    out = [text]
    out += [f'  {says(g, a)}: {pct(p.of(a))}' for a in asks]
    if p.clash > 5e-4:
        out.append(f'  The reasons contradict {"each other or the outcome" if g.outcomes else "each other"} in {pct_one(p.clash)} of cases. Those cases are left out.')
    if p.give:
        out.append(f'  Too much hangs together to count every case. These numbers come from a million random cases and may be off by {max(p.give * 100, .1):.1f} points.')
    if p.skipped:
        out.append(f'  Skipped {len(p.skipped)} weak {"branch" if len(p.skipped) == 1 else "branches"}. The range allows for what could have come through.')
    who = sorted({a for a, _ in g.faith} - {READER})
    if len(who) > 1:
        out.append('Each alone:')
        for w in who:
            q = Pass(g, who=w, focus=asks)
            out.append(f'  {w}: ' + '; '.join(f'{says(g, a) + " " if len(asks) > 1 else ""}{pct(q.of(a))}' for a in asks))
    bare = [n for n in sorted(p.rules) if not p.weights(n)]
    if bare:
        out.append('Drawn, but nobody has put faith in it, so it does not count:')
        out += [f'  {says(g, n)}' for n in bare]
    return '\n'.join(out)


def pct_one(x):
    return f'{100 * x:.1f}'.rstrip('0').rstrip('.') + '%'


def lesson(g, me, other, now, partings):
    out = [f'{me} now: ' + '; '.join(f'{says(g, a)} {pct(v)}' for a, v in now.items())]
    if not partings:
        out.append(f'{me} and {other} do not part anywhere.')
    shown = [p for p in partings if p.moves > SMALL][:SHOWN]
    for i, p in enumerate(shown, 1):
        if p.kind == 'step':
            line = f'{i}. ' + (f'What {other} says also bears on it' if owner(p.node) == READER else f'{other} also draws') + f': {says(g, p.node)}.'
        else:
            f = lambda v: f'{v[0]:g} to {v[1]:g}%'
            line = f'{i}. Both have {says(g, p.node)}. {me} gives it {f(p.mine)}, {other} gives it {f(p.theirs)}.'
        after = '; '.join(f'{says(g, a) + " " if len(now) > 1 else ""}{pct(v)}' for a, v in p.after.items())
        out += [line, f'   Taking this over would give {me} {after}.']
    if len(partings) > len(shown):
        rest = len(partings) - len(shown)
        out.append(f'{rest} {"other parting matters" if rest == 1 else "other partings matter"} less, or not at all.')
    return '\n'.join(out)


def blame(g, claim, told):
    low, high, _ = g.outcomes[claim]
    turned = {(100, 100): 'yes', (0, 0): 'no'}.get((low, high), f'{low:g} to {high:g}%')
    out = [f'Outcome of {says(g, claim)}: {turned}. One case, shared out as held and failed (the rest is "can\'t tell"):']
    for n, (held, failed) in sorted(told.items(), key=lambda kv: -kv[1][1]):
        name = n if g.nodes[n].role == 'agent' else says(g, n)
        out.append(f'  {name}: held {held:.2f}, failed {failed:.2f}')
    return '\n'.join(out)


def draw(g):
    """The graph as a Mermaid diagram, with matched claims as one box. Mermaid is what GitHub draws by itself."""
    p = Pass(g)
    ids, L = {}, ['flowchart BT']
    group = {n: ns[0] for ns in p.members.values() for n in ns}
    name = lambda n: ids.setdefault(group.get(n, n), f'n{len(ids)}')
    esc = lambda t: t.replace('"', '&quot;').replace('<', '&lt;')
    done = set()
    for n, x in g.nodes.items():
        if x.role not in ('claim', 'source') and n not in p.rules or group.get(n, n) in done:
            continue
        done.add(group.get(n, n))
        a = p.of(n)
        words = esc(clean(x.text)) if x.role != 'rule' else 'tells' if x.tells else x.sort
        label = f'{words}<br/>{pct(a)}' if n in p.here else words
        L.append(f'  {name(n)}' + {'claim': f'["{label}"]', 'source': f'[("{label}")]', 'rule': f'(["{label}"])'}[x.role])
    lines = []
    for n, r in p.rules.items():
        if owner(n) == READER and r.sort == 'same':
            continue
        lines += [f'  {name(x)} {"-- not -->" if x in r.without else "-->"} {name(n)}' for x in r.reasons]
        aim = r.aim[1] if isinstance(r.aim, tuple) else r.aim
        lines.append(f'  {name(n)} {"-->" if r.sort == "so" else "-. not .->"} {name(aim)}')
    return '\n'.join(L + list(dict.fromkeys(lines)))

"""Out of the language and into it: a graph told in ordinary words, and a graph held against the text it was drawn from."""
import re
from string import ascii_lowercase

from .form import num, owner
from .merge import READER
from .passes import Pass
from .say import clean, pct

UNSAID = 'unsaid:'


# ---------- a graph in ordinary words

def tell(g, who):
    """One agent's whole graph in numbered points. Every claim, step, objection, reason why and range is in it, so whoever
    reads it can draw the same graph again. Nothing is made smoother than it was drawn."""
    faith = {x: v for (a, x), v in g.faith.items() if a == who}
    alone = [a for a in g.of('agent') if a != READER] == [who]
    ours = lambda n: alone and owner(n) != READER or owner(n) == who or n in faith
    rules = {n: r for n, r in g.rules.items() if ours(n)}
    used = set(faith) | {x for r in rules.values() for x in (*r.reasons, r.aim if isinstance(r.aim, str) else r.aim[1])}
    mine = lambda role: [n for n in g.of(role) if ours(n) or n in used or n in g.answers]
    label = {n: f'S{i}' for i, n in enumerate(mine('source'), 1)}
    label |= {n: str(i) for i, n in enumerate(in_order(mine('claim'), rules), 1)}
    below = {}
    for n, r in rules.items():                                      # a step stands under the claim or source it bears on in the end
        end, seen = r.aim, {n}
        while True:
            end = end[1] if isinstance(end, tuple) else end
            if end in label or end in seen:
                break
            seen.add(end)
            end = g.nodes[end].aim
        below.setdefault(end, []).append(n)
    for end, names in below.items():
        for i, n in enumerate(names):
            label[n] = label.get(end, '?') + letters(i)

    def step(n):
        r = rules[n]
        heard = len(r.reasons) == 1 and g.nodes[r.reasons[0]].role == 'source'
        given = ' together with '.join(f'{label[x]} not holding' if x in r.without else label[x] for x in r.reasons)
        when = ' and '.join(f'{label[x]} does not hold' if x in r.without else f'{label[x]} holds' for x in r.reasons)
        aim = r.aim
        if isinstance(aim, tuple):
            line = f'{aim[0]}\'s faith in {label.get(aim[1], aim[1])} does not count if {when}.'
        elif g.nodes[aim].role != 'claim' and r.sort == 'so not':
            line = f'{label[aim]} does not count if {when}.'
        elif r.tells:
            line = f'{given} tells how often this holds. Where it does not, the opposite holds.'
        elif heard:
            line = f'{given} says so.' if r.sort == 'so' else f'{given} speaks against it.'
        else:
            line = f'{"Follows from" if r.sort == "so" else "Spoken against by"} {given}.'
        if r.by:
            line += f' This is one more use of {label.get(r.by, r.by)}, and holds as often.'
        if r.text:
            line += f' {full(r.text)}'
        if r.words:
            line += f' In the original: “{r.words}”'
        return f'   - {label[n]}. {line}' + ('' if r.by and n not in faith else ' ' + firm(faith.get(n), "Holds"))

    out = []
    for text, asks in g.questions.values():
        out += [f'# {text}', '', 'Possible answers: ' + ', '.join(label[a] for a in asks) + '.' if len(asks) > 1
                else f'A yes or no question: does {label[asks[0]]} hold?', '']
    about = g.nodes[who]
    out += [f'Told by {who}' + (f': {full(about.text)}' if about.text else '.'), '']
    for role in ('source', 'claim'):
        for n in sorted((x for x in label if x in g.nodes and g.nodes[x].role == role), key=lambda x: int(label[x].lstrip('S'))):
            x = g.nodes[n]
            out.append(f'**{label[n]}. {full(x.text)}**' + (' (What should be, not what is.)' if x.must else '')
                       + (' (In the original words.)' if x.words and plain(x.words).rstrip('.') == plain(x.text).rstrip('.') else f' In the original: “{x.words}”' if x.words else '')
                       + (f' {firm(faith[n], "Reliable" if role == "source" else "Taken to hold")}' if n in faith else ''))
            out += [step(r) for r in below.get(n, ())] + ['']
    out += ['What it comes to:'] + [f'- {full(g.nodes[a].text)} {pct(Pass(g, who=who).of(a))}' for _, asks in g.questions.values() for a in asks]
    return '\n'.join(out)


def full(text):
    text = text.strip()
    return text if not text or text[-1] in '.?!' else text + '.'


def letters(i):
    return ('' if i < 26 else letters(i // 26 - 1)) + ascii_lowercase[i % 26]


def firm(v, word):
    if v is None:
        return 'Drawn, but no faith is put in it.'
    low, high, why = v
    said = 'Left open: only considered, neither held nor denied.' if (low, high) == (0, 100) else \
        f'{word} in {num(low)} to {num(high)} of 100 cases.' if low != high else f'{word} in {num(low)} of 100 cases.'
    return said + (f' {full(why)}' if why else '')


def in_order(claims, rules):
    """As drawn, but reasons before what follows from them."""
    out, on = [], set()

    def put(n):
        if n in out or n in on:
            return
        on.add(n)
        for r in rules.values():
            if r.aim == n:
                for x in r.reasons:
                    if x in claims:
                        put(x)
        out.append(n)
    for n in claims:
        put(n)
    return out


# ---------- a graph beside the text it was drawn from

def plain(text):
    """The words of a text without its markup, so that a quote can be found in it."""
    text = re.sub(r'[*_#>`]+', ' ', text)
    text = re.sub('[“”"‘’]', "'", text).replace('–', '-').replace('—', '-')
    return ' '.join(text.split()).lower()


def trace(g, text):
    """What of the text the graph holds on to: {fault: lines}. Looks only at the original words, never at what they mean."""
    whole = plain(text)
    held = [False] * len(whole)
    lost, bare, bridge = [], [], []

    def find(n, words):
        for part in re.split(r'\s*(?:\.\.\.|…)\s*', words):
            part = plain(part).strip(' .')
            at = whole.find(part) if part else 0
            if at < 0:
                lost.append(f'{n}: "{part}"')
            while part and at >= 0:
                held[at:at + len(part)] = [True] * len(part)
                at = whole.find(part, at + 1)
    for n, x in g.nodes.items():
        if owner(n) == READER or x.role in ('agent', 'source') or n in g.answers:
            continue
        if x.words:
            find(n, x.words)
        elif x.role == 'claim':
            bare.append(f'{n}: "{clean(x.text)}"')
        elif x.sort != 'same' and not x.by and not all(g.nodes[r].role == 'source' for r in x.reasons):
            if not x.text.lower().startswith(UNSAID):
                bare.append(f'{n}: a step')
            elif x.aim not in g.answers:
                bridge.append(n)
    left, at = [], 0
    for s in re.split(r'(?<=[.!?:]) ', whole):
        got = sum(held[at:at + len(s)])
        if len(s) > 20 and got < len(s) / 3:
            left.append(s)
        at += len(s) + 1
    share = sum(held) / max(1, len(held))
    return {'Original words that are not in the text': lost,
            'Neither original words nor "Unsaid:"': bare,
            'Unsaid, though it does not end at an answer': bridge,
            'Sentences of the text that nothing in the graph quotes': left}, share


def told(found, share):
    out = [f'{100 * share:.0f}% of the text is quoted in the graph.']
    for fault, lines in found.items():
        if lines:
            out += [f'{fault}:'] + [f'  {x}' for x in lines]
    return '\n'.join(out)

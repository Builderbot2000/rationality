"""The verdict in ordinary words, and followed back from each answer to the words of its sources."""
import copy
import re

from language import say
from language.form import owner
from language.merge import READER
from language.passes import Pass

from . import keep as K

WEAK = .02                                          # a step that works in fewer than 2 of 100 cases is counted, not shown
MOVES = .01                                         # nor is a source shown that moves no answer by a point


def of_answer(p, a):
    v = p.of(a)
    return (0., 1.) if v is None else (v.low, v.high)


def verdict(g):
    return say.verdict(g, 'q')


class Trail:
    """Walks a federation from an answer down to the sources."""
    def __init__(self, run, g):
        self.run, self.g, self.p, self.kept = run, g, Pass(g), K.all_kept(run.path)
        self.names = {n: ns for ns in self.p.members.values() for n in ns}
        self.told, self.shown, self.weak = {}, set(), 0

    def group(self, n):
        return self.names.get(n, [n])

    def works(self, n):
        """How often a step works: it holds, nothing sets it aside, and its reasons hold."""
        p, d = self.p, self.p.d
        return p.share(d.all(p.T[n], p.live[n], *(d.both(p.T[x], d.no(p.aside.get(x, 0))) for x in p.rules[n].reasons))) or 0.

    def steps(self, n):
        """The steps that bear on a node, those that work most often first, each with all who draw it."""
        here, done = set(self.group(n)), set()
        rules = [(r, x) for r, x in self.p.rules.items() if (x.aim[1] if isinstance(x.aim, tuple) else x.aim) in here and owner(r) != READER]
        for r, x in sorted(rules, key=lambda k: (-self.works(k[0]), k[0])):
            if r not in done:
                done |= set(self.group(r))
                yield r, x, self.works(r)

    def quote(self, n):
        r = self.p.rules[n]
        texts = [self.g.nodes[x].text for x in r.reasons if self.g.nodes[x].role == 'source']
        record = next((self.kept[t] for t in texts if t in self.kept), None)
        if not record:
            return None
        link = f'[{record["title"].rstrip(".")}]({record["place"]})' if record['place'].startswith('http') else record['title']
        when = f', {record["date"][:4]}' if record['date'] else ''
        how = {'copy': '', 'seen': ' (words as an AI read them; no copy kept)'}.get(K.where_from(self.run.path, record, r.words), ' (words not found)')
        return f'"{r.words}" {link}, {record["by"]}{when}{how}'

    def write(self, n, depth=0):
        out = []
        for r, x, works in self.steps(n):
            if works < WEAK:
                self.weak += 1
                continue
            tab, who = '  ' * depth + '- ', ', '.join(sorted({owner(m) for m in self.group(r)}))
            for_it = x.sort == 'so'
            aim = x.aim[1] if isinstance(x.aim, tuple) else x.aim
            word = ('Because' if for_it else 'Against it:') if self.g.nodes[aim].role == 'claim' else 'Supported by' if for_it else 'Unless'
            said = self.quote(r)
            if said:
                out.append(f'{tab}{"" if for_it else "Against it: "}{said}')
                out += self.write(r, depth + 1)
                continue
            reasons = [y for y in x.reasons if self.g.nodes[y].role == 'claim'] or list(x.reasons)
            told = ' **and** '.join(f'{say.clean(self.g.nodes[y].text)} ({say.pct(self.p.of(y))})' for y in reasons)
            out.append(f'{tab}{word} {told}. *{who}*' + (f' Why: {say.clean(x.text)}.' if x.text else ''))
            out += self.write(r, depth + 1)
            for y in reasons:
                first = self.group(y)[0]
                if first in self.shown:
                    if any(True for _ in self.steps(y)):
                        out.append(f'{"  " * (depth + 1)}- (What this rests on is shown above.)')
                    continue
                self.shown.add(first)
                below = self.write(y, depth + 1)
                out += below or ([f'{"  " * (depth + 1)}- No source: the word of {who} alone.'] if self.g.nodes[y].role == 'claim' else [])
        return out


def without(g, texts):
    """The same graph with nobody believing these sources."""
    out = copy.copy(g)
    out.faith = {(a, x): v for (a, x), v in g.faith.items() if g.nodes[x].text not in texts}
    return out


def as_one(run, g):
    """The same graph with sources that name each other counted as one: how firm the verdict is if they rest on the same facts."""
    pairs = run.repeats(g=g)
    if not pairs:
        return None
    up = {}

    def top(t):
        while t in up:
            t = up[t]
        return t
    for a, b in pairs:
        a, b = sorted((top(a), top(b)))
        if a != b:
            up[b] = a
    out = copy.deepcopy(g)
    for x in out.of('source').values():
        x.text = top(x.text)
    return out


def leaning(run, g, p):
    """[(source, answers without it)], the one that matters most first."""
    now = {a: of_answer(p, a) for a in g.answers}
    kept, out = K.all_kept(run.path), []
    for t in sorted({g.nodes[n].text for n in p.here if g.nodes[n].role == 'source'} & set(kept)):
        q = Pass(without(g, {t}))
        then = {a: of_answer(q, a) for a in g.answers}
        moves = max(abs(then[a][i] - now[a][i]) for a in now for i in (0, 1))
        if moves >= MOVES:
            out.append((moves, t, then))
    return [(kept[t], then) for _, t, then in sorted(out, key=lambda x: (-x[0], x[1]))]


def report(run, g):
    trail = Trail(run, g)
    p, asks = trail.p, g.questions['q'][1]
    rng = lambda v: f'{100 * v[0]:.0f} to {100 * v[1]:.0f}%'
    best = sorted(asks, key=lambda a: tuple(-x for x in of_answer(p, a)))
    L = [f'# {run.question}', '', f'{len(run.agents)} agents looked and reasoned alone, and their chains were then merged. All are {run.about["model"]}. '
         'A range says how far the answer is supported, up to how far nothing speaks against it. The space between is "I don\'t know".', '',
         '## Verdict', '', '| Answer | All together | ' + ' | '.join(run.agents) + ' |', '|---' * (2 + len(run.agents)) + '|']
    alone = {w: Pass(g, who=w, focus=asks) for w in run.agents}
    for a in best:
        L.append(f'| {g.nodes[a].text} | **{rng(of_answer(p, a))}** | ' + ' | '.join(rng(of_answer(alone[w], a)) for w in run.agents) + ' |')
    L.append('')
    if p.clash > 5e-4:
        L += [f'The reasons contradict each other in {say.pct_one(p.clash)} of cases, which are left out.', '']
    one = as_one(run, g)
    if one:
        q = Pass(one)
        L += ['Some of the sources name each other, so they may rest on the same facts. If those count as one source: '
              + '; '.join(f'{say.clean(g.nodes[a].text)} {rng(of_answer(q, a))}' for a in best) + '.', '']
    if p.give:
        L += [f'Worked out from a million random cases, so the numbers may be off by {max(p.give * 100, .1):.1f} points.', '']
    L += ['## How it got there', '', 'Each answer, what speaks for and against it, and so on down to the exact words of the sources.', '']
    for a in best:
        L += [f'### {g.nodes[a].text} {rng(of_answer(p, a))}', '']
        L += trail.write(a) or ['Nothing found bears on this.']
        L.append('')
    if trail.weak:
        L += [f'{trail.weak} {"step that hardly ever works is" if trail.weak == 1 else "steps that hardly ever work are"} left out here, but counted.', '']
    lean = leaning(run, g, p)
    L += ['## The sources that matter most', '']
    if lean:
        L += ['| Without this source | ' + ' | '.join(say.clean(g.nodes[a].text) for a in best) + ' |', '|---' * (1 + len(best)) + '|']
        L += [f'| [{r["title"]}]({r["place"]}) | ' + ' | '.join(rng(then[a]) for a in best) + ' |' for r, then in lean[:10]]
    else:
        L.append('No single source moves an answer by a point or more.')
    L += ['', '## What was found but bears on nothing', '']
    idle = []
    for w in run.agents:
        own = run.graph(w, 'graph.txt')
        used = {x for r in own.rules.values() for x in r.reasons}
        idle += [f'- {own.nodes[r.aim].text} *{w}*' for n, r in own.rules.items() if n in run.finds(own) and r.aim not in used | own.answers]
    L += list(dict.fromkeys(idle)) or ['Nothing: every find has a place in the reasoning.']
    kept = K.all_kept(run.path)
    cited = {x.text for x in g.of('source').values()} & set(kept)
    quotes, judged = run.quotes(), run.judged()
    copied = sum(K.where_from(run.path, q['record'], q['words']) == 'copy' for q in quotes.values())
    searches = [(w, row) for w in run.agents for row in (run.file(w, 'searches.txt').read_text(encoding='utf-8').splitlines()
                                                         if run.file(w, 'searches.txt').exists() else []) if row.strip()]
    L += ['', '## How far this was checked', '',
          f'- **Sources:** {len(cited)} cited, of {len(kept)} kept. ' + (f'Nothing later than {run.until} was allowed in.' if run.until else ''),
          f'- **Quotes:** {len(quotes)}. The words of {copied} stand in an untouched copy. The other {len(quotes) - copied} were read by an AI from a page '
          'that could not be copied.',
          f'- **Meaning:** a fresh AI reader, who did not know who wrote what, found that the words say the claim in '
          f'{sum(1 for c in quotes if judged.get(c) == "")} of {len(quotes)}.'
          + (f' In {len(run.unseen & set(quotes))} of these, the claim also names the study by its place or school, which the words alone do not show.'
             if run.unseen & set(quotes) else ''),
          f'- **Searches:** {len(searches)}. What a search puts first is not a fair sample of what exists.']
    warn = [f'- **Warning:** {kept[t]["title"]}: {kept[t]["notes"]}.' for t in sorted(cited) if kept[t]['notes']]
    L += warn + [''] + [f'  - {w}: {re.sub("^searched ", "", row.strip())}' for w, row in searches]
    return '\n'.join(L).rstrip() + '\n'

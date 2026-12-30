"""The verdict in ordinary words, and followed back from each answer to the words of its sources."""
import copy
import re
from concurrent.futures import ProcessPoolExecutor

from language import say
from language.diagram import Sampled
from language.form import owner
from language.merge import READER
from language.passes import Pass

from . import keep as K

WEAK = .02                                          # a step that works in fewer than 2 of 100 cases is counted, not shown
FEWER = 200_000                                     # random draws for solving the verdict again without each source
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
                if not below and self.g.nodes[y].role == 'claim':
                    below = [f'{"  " * (depth + 1)}- ' + ('The reasons for this hardly ever hold beside all the rest.' if any(True for _ in self.steps(y))
                                                          else f'No source: the word of {who} alone.')]
                out += below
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
    """[(source, answers without it)], the one that matters most first. The verdict is solved again without each source in turn, on the
    same draws, and on fewer of them where it was worked out from random draws."""
    kept, out = K.all_kept(run.path), []
    p = copy.copy(p)
    if isinstance(p.d, Sampled):
        p.d = Sampled(FEWER)
        p.__dict__.pop('outcome_draw', None)
        p.build()
        p.solve()
    now = {a: of_answer(p, a) for a in g.answers}
    groups = [(names, next((g.nodes[n].text for n in names if g.nodes[n].text in kept), '')) for names in p.members.values()
              if g.nodes[names[0]].role == 'source']
    groups = [x for x in groups if x[1]]
    if isinstance(p.d, Sampled):                                    # this takes a second for each, so several at a time
        with ProcessPoolExecutor(initializer=hold, initargs=(p,)) as pool:
            thens = list(pool.map(answers_without, [names for names, _ in groups]))
    else:
        hold(p)
        thens = [answers_without(names) for names, _ in groups]
    for (_, text), then in zip(groups, thens):
        moves = max(abs(then[a][i] - now[a][i]) for a in now for i in (0, 1))
        if moves >= MOVES:
            out.append((moves, text, then))
    return [(kept[t], then) for _, t, then in sorted(out, key=lambda x: (-x[0], x[1]))]


def hold(p):
    global HELD
    HELD = p


def answers_without(names):
    """The verdict of the pass in hand if nobody believed these sources."""
    q = copy.copy(HELD)
    q.hints = {**HELD.hints, **{n: [] for n in names}}
    q.solve()
    return {a: of_answer(q, a) for a in q.g.answers}


def torn(p):
    """[(how often, claim)]: the claims for which reasons for and against hold at once, the most torn first. Every such case is left out
    of the verdict, so this says where the verdict loses them."""
    d, g, out = p.d, p.g, []
    works = {n: d.all(p.T[n], p.live[n], *(p.F[x] if x in r.without else p.T[x] for x in r.reasons)) for n, r in p.rules.items()}
    for first, names in p.members.items():
        if g.nodes[first].role == 'claim':
            by = {sort: d.any(*(works[n] for n, r in p.rules.items() if r.sort == sort and r.aim in names)) for sort in ('so', 'so not')}
            out.append((d.chance(d.both(by['so'], by['so not'])), first))
    return sorted((x for x in out if x[0] >= WEAK), key=lambda x: (-x[0], x[1]))


def report(run, g):
    trail = Trail(run, g)
    p, asks = trail.p, g.questions['q'][1]
    rng = lambda v: f'{100 * v[0]:.0f} to {100 * v[1]:.0f}%'
    best = sorted(asks, key=lambda a: tuple(-x for x in of_answer(p, a)))
    short = dict(zip(best, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'))
    alone = {w: Pass(g, who=w, focus=asks) for w in run.agents}
    columns = {'All together': p, **alone}
    one = as_one(run, g)
    if one:
        columns['Repeats as one'] = Pass(one)
    L = [f'# {run.question}', '', f'{len(run.agents)} agents looked and reasoned alone, and their chains were then merged. All are {run.about["model"]}. '
         'A range says how far the answer is supported, up to how far nothing speaks against it. The space between is "I don\'t know".', '',
         '## Verdict', '', '| | Answer | ' + ' | '.join(columns) + ' |', '|---' * (2 + len(columns)) + '|']
    for a in best:
        L.append(f'| {short[a]} | {g.nodes[a].text} | ' + ' | '.join(f'**{rng(of_answer(q, a))}**' if q is p else rng(of_answer(q, a))
                                                                    for q in columns.values()) + ' |')
    L.append('')
    if one:
        L += ['Some of the sources name each other, so they may rest on the same facts. The last column counts those as one source.', '']
    if p.give:
        L += [f'Worked out from a million random cases, so the numbers may be off by {max(p.give * 100, .1):.1f} points.', '']
    if p.clash > 5e-4:
        L += ['## Where the reasons disagree', '',
              f'In {say.pct_one(p.clash)} of cases, reasons for and against one claim or another hold at once. Such a case cannot be so and is left out. '
              'This share grows with every source read, so it is no mark of how good the chains are. What counts is where it happens:', '']
        L += [f'- {say.clean(g.nodes[n].text)}: {say.pct_one(share)}' for share, n in torn(p)[:6]] or ['- Nowhere in particular.']
        L.append('')
    L += ['## How it got there', '', 'Each answer, what speaks for and against it, and so on down to the exact words of the sources.', '']
    for a in best:
        L += [f'### {short[a]}. {g.nodes[a].text} {rng(of_answer(p, a))}', '']
        L += trail.write(a) or ['Nothing found bears on this.']
        L.append('')
    if trail.weak:
        L += [f'{trail.weak} {"step that hardly ever works is" if trail.weak == 1 else "steps that hardly ever work are"} left out here, but counted.', '']
    lean = leaning(run, g, p)
    L += ['## The sources that matter most', '']
    if lean:
        L += ['| Without this source | ' + ' | '.join(short[a] for a in best) + ' |', '|---' * (1 + len(best)) + '|']
        L += [f'| [{r["title"]}]({r["place"]}) | ' + ' | '.join(rng(then[a]) for a in best) + ' |' for r, then in lean[:10]]
    else:
        L.append('No single source moves an answer by a point or more.')
    L += ['', '## What was found but not used in the reasoning', '']
    idle = []
    for w in run.agents:
        own = run.graph(w, 'graph.txt')
        used = {x for r in own.rules.values() for x in r.reasons}
        idle += [f'- {own.nodes[r.aim].text} *{w}*' for n, r in own.rules.items() if n in run.finds(own) and r.aim not in used | own.answers]
    L += list(dict.fromkeys(idle)) or ['Nothing: every find has a place in it.']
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
          + (f' In at least {len(run.unseen & set(quotes))} of these, the claim also names the study by its place or school, which the words alone do not show.'
             if run.unseen & set(quotes) else ''),
          f'- **Searches:** {len(searches)}. What a search puts first is not a fair sample of what exists.']
    warn = [f'- **Warning:** {kept[t]["title"]}: {kept[t]["notes"]}.' for t in sorted(cited) if kept[t]['notes']]
    L += warn + [''] + [f'  - {w}: {re.sub("^searched ", "", row.strip())}' for w, row in searches]
    return '\n'.join(L).rstrip() + '\n'

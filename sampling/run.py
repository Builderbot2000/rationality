"""One question from start to verdict, as a folder. `jobs` says what an AI still has to do, and everything else is done here.

RUN/run.json               the question, the agents and the limits
RUN/copies/                the untouched copies of all sources, shared so that one source has one name
RUN/AGENT/finds.txt        what this agent's sources say, written before any answer
RUN/AGENT/searches.txt     what it searched for
RUN/AGENT/answers.txt      the answers its finds lead to, if the question came without answers
RUN/answers.txt            the question with its possible answers, the same for all
RUN/AGENT/graph.txt        the agent's chain: its finds, and its reasoning from them to the answers
RUN/audit-1.txt, ...       fresh readers' judgements of whether the words say what was made of them
RUN/alike.txt              a fresh reader's judgement of which claims say the same
RUN/federation.txt         all graphs merged
RUN/report.md              the verdict, followed back to the words of its sources
"""
import hashlib
import json
import re
from pathlib import Path

from language import merge as M
from language.form import Rejected, read, write

from . import keep as K

HERE = Path(__file__).parent
SHELVES = {                                         # a declared opinion: three collections of unlike sources
    'papers': 'research papers, and reviews of them',
    'records': 'official statistics, laws, data and reports of public bodies',
    'voices': 'news, practitioners, critics and the people concerned',
}


AT_ONCE = 80                                        # how many quotes one reader judges at a time


def load(path):
    return Path(path).read_text(encoding='utf-8') if Path(path).exists() else None


class Run:
    def __init__(self, path):
        self.path = Path(path).resolve()
        about = load(self.path / 'run.json')
        if about is None:
            raise K.Refused(f'{path} is not a run. Begin one with: python -m sampling start')
        self.about = json.loads(about)
        self.question, self.agents, self.until = self.about['question'], self.about['agents'], self.about['until']

    @staticmethod
    def start(path, question, answers=(), agents=None, until='', sources=10, searches=12, model='one AI model', given=''):
        path = Path(path)
        if (path / 'run.json').exists():
            raise K.Refused(f'{path} already holds a run.')
        path.mkdir(parents=True, exist_ok=True)
        about = dict(question=K.one_line(question), agents=agents or SHELVES, until=until, sources=sources, searches=searches, model=model,
                     given=given)
        (path / 'run.json').write_text(json.dumps(about, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        if answers:
            text = f'question q "{about["question"]}" asks {", ".join(n for n, _ in answers)}\n'
            text += ''.join(f'claim {n} "{K.one_line(t)}"\n' for n, t in answers)
            read(text)
            (path / 'answers.txt').write_text(text, encoding='utf-8')
        return Run(path)

    def file(self, *names):
        return self.path.joinpath(*names)

    # ---------- an agent's own files

    def head(self, agent):
        """The lines every graph starts with: the question, the agent, what all copies of one AI model stand on, and what was given."""
        model = self.about['model']
        return (load(self.file('answers.txt')) or '') + (
            f'agent {agent} "{model}, reading {K.one_line(self.agents[agent])}" from model\n'
            f'source model "What {model} learned in training"\n'
            'declared: model 90-99\n') + self.about['given']

    def graph(self, agent, name):
        text = load(self.file(agent, name))
        return None if text is None else read(text)

    def finds(self, g):
        """The steps that carry a source's words to a claim: {rule: the kept source, or None}."""
        kept, out = K.all_kept(self.path), {}
        for n, r in g.rules.items():
            from_sources = [x for x in r.reasons if g.nodes[x].role == 'source']
            if from_sources and not isinstance(r.aim, tuple) and g.nodes[r.aim].role == 'claim':
                cited = [kept[g.nodes[x].text] for x in from_sources if g.nodes[x].text in kept]
                out[n] = cited[0] if len(cited) == 1 else None
        return out

    def faults(self, agent, name):
        """What is wrong with an agent's finds or graph, as far as this can be settled without judgement."""
        text = load(self.file(agent, name))
        if text is None:
            return [f'{name} is not there yet']
        try:
            g = read(text)
        except Rejected as e:
            return e.faults
        out, kept = [], K.all_kept(self.path)
        for n, r in self.finds(g).items():
            rule = g.nodes[n]
            if r is None:
                out.append(f'rule {n}: a step from a source takes in the two names that `keep` printed for one kept source')
                continue
            if not rule.words:
                out.append(f'rule {n} has no exact words. Write them as the second text: rule {n}: ... so ... "" "exact words"')
            elif not K.where_from(self.path, r, rule.words):
                out.append(f'rule {n}: these words are not in {r["place"]}: "{rule.words}"')
            if K.too_late(r['date'], self.until):
                out.append(f'{r["place"]} may be later than {self.until}')
        for n, x in g.of('source').items():
            if n != 'model' and x.text not in kept and x.text not in {K.one_line(r['by']) for r in kept.values()} and x.text not in self.about['given']:
                if not any(n in r.reasons and g.nodes[r.aim].role == 'source' for r in g.rules.values() if not isinstance(r.aim, tuple)):
                    out.append(f'source {n} was not kept. If you only read about it elsewhere, let it be a reason for the source where you read it')
        if name == 'finds.txt':
            behind = {n for n, r in g.rules.items() if not isinstance(r.aim, tuple) and all(g.nodes[x].role == 'source' for x in (r.aim, *r.reasons))}
            out += [f'{n} is an answer or reasoning. Finds only hold what sources say' for n in g.rules if n not in self.finds(g) and n not in behind]
            out += ['no finds yet'] if not self.finds(g) else []
            out += [f'claim {n} has no source' for n in g.of('claim') if not any(r.aim == n for r in g.rules.values())]
            return out
        head = read(self.head(agent))
        for n, x in head.nodes.items():
            if g.nodes.get(n) != x:
                out.append(f'"{n}" must be exactly as in the lines you were given')
        if g.questions != head.questions or any(g.declared.get(k) != v for k, v in head.declared.items()):
            out.append('the question and the declared lines must be exactly as in the lines you were given')
        out += [f'"{a}" is another agent. Your graph has only you' for a in g.of('agent') if a != agent]
        before = self.graph(agent, 'finds.txt')
        lost = [n for n, x in before.nodes.items() if g.nodes.get(n) != x]
        if lost:
            out.append('these finds are missing or changed, though every find stays in the graph: ' + ', '.join(lost))
        rests = {r.aim for r in g.rules.values()} | {(r.aim[1] if isinstance(r.aim, tuple) else None) for r in g.rules.values()}
        out += [f'no reason of yours reaches the answer {a}, for or against' for a in g.answers if len(g.answers) == 1 and a not in rests]
        used = {x for r in g.rules.values() for x in r.reasons}
        for n in g.nodes:
            role = g.nodes[n].role
            bare = (agent, n) not in g.faith
            if role == 'rule' and bare and not g.nodes[n].by or role == 'source' and n in used and n != 'model' and bare and n not in rests:
                out.append(f'you put no range on {role} {n}')
        return out

    def repeats(self, agent=None, g=None):
        """Pairs of cited sources of which one names the other. They may rest on the same facts, which must count once."""
        g = g or self.graph(agent, 'graph.txt') or self.graph(agent, 'finds.txt')
        kept = K.all_kept(self.path)
        cited = {x.text: kept[x.text] for x in g.of('source').values() if x.text in kept}
        return [(a, b) for a in cited for b in cited if a != b and K.cites(self.path, cited[a], cited[b])]

    # ---------- whether the words say it

    def quotes(self):
        """Everything made of a source's words, by a code that stays the same until the words or the claim change."""
        out = {}
        for agent in self.agents:
            g = self.graph(agent, 'graph.txt')
            for n, r in (self.finds(g) if g else {}).items():
                rule, claim = g.nodes[n], g.nodes[g.nodes[n].aim].text
                code = hashlib.sha256(f'{r["id"]}|{rule.words}|{rule.sort}|{claim}'.encode()).hexdigest()[:6]
                out.setdefault(code, dict(record=r, words=rule.words, sort=rule.sort, claim=claim, where=[]))['where'].append((agent, n))
        return out

    def judged(self):
        """{code: '' if the words say it, else the reader's reason why not}. The names of studies that no one could check are in `unseen`."""
        text = '\n'.join(f.read_text(encoding='utf-8') for f in sorted(self.path.glob('audit*.txt')))
        rows = re.findall(r'^\s*(\w{6}) (yes|no|label)\b[ :,-]*(.*)$', text, re.M)
        self.unseen = {code for code, said, _ in rows if said == 'label'}
        return {code: '' if said != 'no' else why.strip(' "') or 'the words do not say this' for code, said, why in rows}

    # ---------- what is left to do

    def jobs(self):
        """[(name, brief)] for everything that an AI can do now, all at once and without seeing each other's work."""
        blank = not self.file('answers.txt').exists()
        out = []
        for a in self.agents:
            wrong = self.faults(a, 'finds.txt')
            if blank and not wrong and not load(self.file(a, 'answers.txt')):
                wrong = ['answers.txt is not there yet']
            if not blank and not self.file(a, 'graph.txt').exists() and wrong:
                out.append((f'chain-{a}', self.brief('search', a) + '\n' + self.brief('draw', a)))
            elif wrong:
                out.append((f'search-{a}', self.brief('search', a) + self.still(wrong, self.file(a, 'finds.txt'))))
        if out:
            return out
        if blank:
            return [('settle', self.brief('settle'))]
        for a in self.agents:
            wrong = self.faults(a, 'graph.txt')
            if not self.file(a, 'graph.txt').exists():
                out.append((f'draw-{a}', self.brief('draw', a)))
            elif wrong:
                out.append((f'mend-{a}', self.brief('mend', a) + self.still(wrong)))
        if out:
            return out
        judged, quotes = self.judged(), self.quotes()
        open_ = sorted(c for c in quotes if c not in judged)
        if open_:
            size, first = -(-len(open_) // -(-len(open_) // AT_ONCE)), len(list(self.path.glob('audit*.txt'))) + 1
            return [(f'audit-{i}', self.brief('audit', quotes={c: quotes[c] for c in open_[k:k + size]}, number=i))
                    for i, k in enumerate(range(0, len(open_), size), first)]
        for a in self.agents:
            bad = [f'rule {n}: a fresh reader found that the words do not say the claim: {judged[c]}' for c, q in quotes.items()
                   if judged[c] for who, n in q['where'] if who == a]
            if bad:
                out.append((f'mend-{a}', self.brief('mend', a) + self.still(bad)))
        if out:
            return out
        if len(self.agents) > 1 and self.listed()[1] not in (load(self.file('alike.txt')) or ''):
            return [('alike', self.brief('alike'))]
        return []

    def still(self, wrong, file=None):
        if file and not file.exists():
            return ''
        return '\n## Not finished yet\n\nSomeone began this. Keep what is good and mend this:\n\n' + '\n'.join(f'- {w}' for w in wrong) + '\n'

    # ---------- which claims say the same

    def listed(self):
        """What the reader who compares claims sees: ({code: text}, the line that says which list this was). In a list everything can be
        compared with everything, which would take thousands of questions in pairs."""
        g = M.merge(*(self.graph(a, 'graph.txt') for a in self.agents))
        short = lambda t: hashlib.sha256(' '.join(t.lower().split()).encode()).hexdigest()[:5]
        out = {('s' if x.role == 'source' else 'c') + short(x.text): x.text for n, x in g.nodes.items()
               if n not in g.answers and x.role in ('claim', 'source') and n != 'model'}
        out = dict(sorted(out.items()))
        return out, 'list ' + short(' '.join(out))

    def merged(self):
        """All graphs side by side, with the reader's judgements."""
        g = M.merge(*(self.graph(a, 'graph.txt') for a in self.agents))
        texts, _ = self.listed()
        named = {}
        for n, x in g.nodes.items():
            if x.role in ('claim', 'source') and n not in g.answers:
                named.setdefault(x.text, []).append(n)
        said = {}
        for word, codes, sure in re.findall(r'^\s*(same|first|clash)((?: [cs]\w{5})+)(?: (\d+-\d+))?\s*$', load(self.file('alike.txt')) or '', re.M):
            if word != 'same' and sure:                 # what cannot both be true is a matter of words: a guess at it does not count
                continue
            codes = [c for c in codes.split() if c in texts]
            for i, c in enumerate(codes):
                for d in codes[i + 1:]:
                    for a in named.get(texts[c], []):
                        for b in named.get(texts[d], []):
                            if (b, a) not in said:          # the first word on a pair counts; later lines add others to a group
                                said.setdefault((a, b), (word, sure))
        for ns in named.values():                                   # the same words in two chains need no reader
            said.update({(a, b): ('same', '') for i, a in enumerate(ns) for b in ns[i + 1:] if g.nodes[a].role == 'claim'})
        rows = []
        for a, b in M.pairs_to_ask(g):
            word, sure = said.get((a, b)) or said.get((b, a)) or ('', '')
            if word:
                word = 'second' if word == 'first' and (b, a) in said else word
                rows.append(f'{M.code((a, b))} {word} {sure}'.strip())
        self.lost = len(said) - len(rows)                           # judged alike, but the language does not take such a pair up
        return M.answer(g, '\n'.join(rows)) if rows else g

    def brief(self, kind, agent='', quotes=None, number=''):
        text = (HERE / 'briefs' / f'{kind}.md').read_text(encoding='utf-8')
        fill = dict(RUN=self.path, QUESTION=self.question, AGENT=agent, SHELF=self.agents.get(agent, ''), REPO=HERE.parent,
                    SOURCES=self.about['sources'], SEARCHES=self.about['searches'],
                    MORE=max(2, self.about['searches'] // 3), HEAD='', ANSWERS='', QUOTES='', LIST='', MARK='', NUMBER=number, UNTIL='', BLANK='')
        if self.until:
            fill['UNTIL'] = (f'\nUse nothing published after {self.until}. If a search result gives away what happened later, say so in searches.txt '
                             'and leave it out.\n')
        blank = not self.file('answers.txt').exists()
        if kind == 'search' and blank:
            fill['BLANK'] = ('\n8. Only now write answers.txt: every answer to the question that your finds lead to, one full sentence per line. Include '
                             'answers that only a few finds point to, and any you did not expect.\n')
        if kind in ('draw', 'mend'):
            fill['HEAD'] = self.head(agent)
        if kind == 'settle':
            rows = {r.strip() for a in self.agents for r in load(self.file(a, 'answers.txt')).splitlines() if r.strip()}
            fill['ANSWERS'] = '\n'.join(f'- {r}' for r in sorted(rows, key=lambda r: hashlib.sha256(r.encode()).digest()))
        if kind == 'audit':
            fill['QUOTES'] = '\n\n'.join(self.shown(c, q) for c, q in quotes.items())
        if kind == 'alike':
            texts, fill['MARK'] = self.listed()
            fill['LIST'] = '\n'.join(f'{c}  {t}' for c, t in texts.items())
        for k, v in fill.items():
            text = text.replace('{' + k + '}', str(v))
        return text

    def shown(self, code, q):
        setting = K.around(self.path, q['record'], q['words'])
        link = 'speaks against' if q['sort'] == 'so not' else 'says'
        copy = K.folder(self.path) / f'{q["record"]["id"]}.txt'
        return (f'{code}\n  source: {q["record"]["cite"]}' + (f'\n  copy: {copy}' if copy.exists() else '')
                + f'\n  words: "{q["words"]}"' + (f'\n  in their setting: {setting}' if setting else '') + f'\n  {link}: "{q["claim"]}"')


def finish(run):
    """Merge, and write the federation and the report."""
    from .follow import report
    g = run.merged()
    run.file('federation.txt').write_text(write(g), encoding='utf-8')
    text = report(run, g)
    run.file('report.md').write_text(text, encoding='utf-8')
    return text

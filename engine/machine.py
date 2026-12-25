"""The ten jobs, as operations on one store. The page, the command line and the AI app all call these same
operations, so the user and the AI work the same machine. `via` records which of them made a change."""
import json
import math
import re

import z3

from . import exact, faith
from .exact import NotWorkedOut, Refused, Word
from .store import Store

# Kinds of item. The first two come from a text; the rest are put in the store directly.
KINDS = {
    'writer': "a reason the writer gives",
    'added': "a reason the reading added, because the writer left it unsaid",
    'seen': "something someone saw",
    'common sense': "general knowledge",
    'commitment': "something someone declares they go by",
}
FALSE = z3.BoolVal(False)
# Left out of a search, because they would match nearly every statement.
SMALL_WORDS = set('a an and are at be by every for has have if in is it no not of on or so some that the then to was x y'.split())


def percent(low, high):
    """A range in percent, rounded outwards to one decimal, so rounding never claims more than was found."""
    return [math.floor(low * 1000 + 1e-6) / 10, math.ceil(high * 1000 - 1e-6) / 10]


class Machine:
    def __init__(self, path):
        self.store = Store(path)

    # ---- the word list and the exact statements (jobs 3 and 4) ----

    def words(self):
        return [Word(**w) for w in self.store.all('SELECT * FROM words ORDER BY name')]

    def _add_words(self, words):
        known = {w.name: w for w in self.words()}
        for raw in words:
            w = Word(raw['name'], raw['kind'], int(raw.get('places', 0)), raw['reading'])
            w.check()
            if w.name in known and known[w.name] != w:
                raise Refused(f"The word '{w.name}' is already in the word list as \"{known[w.name].reading}\". "
                              'Use it with that meaning, or pick another name.')
            if w.name not in known:
                self.store.add('words', name=w.name, kind=w.kind, places=w.places, reading=w.reading)
                known[w.name] = w

    def _parsed(self, ids=None):
        words = self.words()
        rows = self.store.all('SELECT * FROM statements')
        return {r['id']: exact.parse(r['exact'], words) for r in rows if ids is None or r['id'] in ids}

    def _statement(self, text):
        """The id of this statement. If the store already holds one with the same meaning, that one is used."""
        words = self.words()
        new = exact.parse(text, words)
        claims = exact.claims_in(new)
        for id, old in self._parsed().items():
            if old.eq(new) or (exact.claims_in(old) & claims and self._same(old, new)):
                return id
        plain = exact.read_back(new, words)
        id = self.store.add('statements', exact=' '.join(text.split()), plain=plain)
        self.store.add('search', plain=plain, statement_id=id)
        return id

    @staticmethod
    def _same(a, b):
        try:
            return exact.same_meaning(a, b)
        except NotWorkedOut:
            return False       # kept apart; both stay on the map, so nothing is lost

    def _rewrite(self, words, statement_id, via, text_id=None, added=False):
        self.store.add('rewrites', text_id=text_id, words=words, statement_id=statement_id, added=int(added), via=via)
        self.store.add('search', plain=words, statement_id=statement_id)

    # ---- job 1: take the words in ----

    def take_in(self, text=None, file=None, title=None, via='user'):
        if (text is None) == (file is None):
            raise Refused('Give either the text itself or a file.')
        if file is not None:
            from markitdown import MarkItDown       # slow to load, so only when a file is taken in
            text = MarkItDown().convert_local(file).text_content
        if not text.strip():
            raise Refused('There are no words in it.')
        title = title or ' '.join(text.split())[:60]
        with self.store.change(via, 'took in a text', {'title': title, 'file': file}):
            id = self.store.add('texts', title=title, source=file or 'typed in', body=text)
        return {'text_id': id, 'title': title, 'body': text}

    # ---- jobs 2 to 4: take over a reading, after checking all that fixed rules can check ----

    def record_reading(self, text_id, statements, steps, point, words=(), title=None, via='user'):
        """statements: [{key, words, exact, added}]; steps: [{reasons: [key], point: key}]; point: key.
        `words` in a statement is a verbatim quote, or for an added reason the reason in plain words."""
        text = self.store.one('SELECT * FROM texts WHERE id=?', text_id)
        if not text:
            raise Refused(f'There is no text {text_id}.')
        body, by_key = _flat(text['body']), {}
        for s in statements:
            if s['key'] in by_key:
                raise Refused(f"Two statements have the key '{s['key']}'.")
            by_key[s['key']] = s
            if not s.get('added') and _flat(s['words']) not in body:
                raise Refused(f"These words are not in the text: \"{s['words']}\". Quote it exactly, or mark it as added.")
        for k in [point, *[k for st in steps for k in [*st['reasons'], st['point']]]]:
            if k not in by_key:
                raise Refused(f"No statement has the key '{k}'.")
        if any(not st['reasons'] for st in steps):
            raise Refused('A step needs at least one reason.')
        with self.store.change(via, 'recorded a reading', {'text_id': text_id, 'point': by_key[point]['words']}):
            self._add_words(words)
            ids = {}
            for k, s in by_key.items():
                ids[k] = self._statement(s['exact'])
                self._rewrite(s['words'], ids[k], via, text_id, bool(s.get('added')))
            arg = self.store.add('arguments', title=title or text['title'], text_id=text_id, point=ids[point])
            for n, st in enumerate(steps, 1):
                reasons = sorted({ids[k] for k in st['reasons']})
                if ids[st['point']] in reasons:
                    raise Refused(f"Step {n} gives its own point as a reason: \"{by_key[st['point']]['words']}\".")
                self.store.add('steps', argument_id=arg, n=n, point=ids[st['point']], reasons=json.dumps(reasons))
            concluded = {ids[st['point']] for st in steps}
            held = set()
            for k, s in by_key.items():
                if ids[k] in concluded or ids[k] in held or ids[k] == ids[point]:
                    continue
                held.add(ids[k])
                kind = 'added' if s.get('added') else 'writer'
                self.store.add('items', statement_id=ids[k], words=s['words'], kind=kind, argument_id=arg,
                               source='added by the reading' if s.get('added') else f"the text \"{text['title']}\"")
        return {'argument_id': arg, 'remarks': self.check_reading(arg), 'read_back': [
            {'key': k, 'words': s['words'], 'added': bool(s.get('added')),
             'exact_form_says': self.store.one('SELECT plain FROM statements WHERE id=?', ids[k])['plain'],
             'same_as': [j for j in by_key if j != k and ids[j] == ids[k]]} for k, s in by_key.items()]}

    def check_reading(self, argument_id):
        """What fixed rules can say about a reading. Remarks do not block it; they say what is missing."""
        st, added = self._parsed(), self._added(argument_id)
        out = []
        for s in self._steps(argument_id):
            n, reasons = s['n'], s['reasons']
            own = [r for r in reasons if r not in added]
            try:
                if exact.proves([st[r] for r in reasons], FALSE):
                    out.append(f'Step {n}: its reasons contradict each other.')
                elif not exact.proves([st[r] for r in reasons], st[s['point']]):
                    out.append(f'Step {n}: the reasons do not prove the point. A reason is missing.')
                elif not exact.proves([st[r] for r in own], st[s['point']]):
                    bridge = z3.Implies(z3.And([st[r] for r in own]), st[s['point']])
                    if own and any(exact.same_meaning(st[r], bridge) for r in reasons if r in added):
                        out.append(f'Step {n}: an added reason only says "if these reasons, then this point". '
                                   'Say why they would support it, so that a rival can count against it.')
            except NotWorkedOut as e:
                out.append(f'Step {n}: not checked. {e}')
        return out

    def _not_needed(self, argument_id):
        """Reasons the writer gives for a step that no proof of that step needs."""
        st, added, out = self._parsed(), self._added(argument_id), []
        for s in self._steps(argument_id):
            proofs = exact.smallest_sets({r: st[r] for r in s['reasons']}, st[s['point']])
            if proofs:
                out += [r for r in s['reasons'] if r not in added and r not in set().union(*proofs)]
        return sorted(set(out))

    def _steps(self, argument_id):
        return [{**s, 'reasons': json.loads(s['reasons'])}
                for s in self.store.all('SELECT * FROM steps WHERE argument_id=? ORDER BY n', argument_id)]

    def _added(self, argument_id):
        return {i['statement_id'] for i in self.store.all(
            "SELECT statement_id FROM items WHERE argument_id=? AND kind='added'", argument_id)}

    # ---- the store: commitments and items ----

    def declare_commitment(self, words, low, high, declared_by, covers=None, commitment_id=None, via='user'):
        """Declare a commitment, or change one by giving its id. With `covers`, it backs every item of that
        kind that names no commitment of its own."""
        low, high = float(low), float(high)
        if not 0 <= low <= high <= 100:
            raise Refused('A range runs from 0 to 100, with the low end first.')
        if not words.strip() or not declared_by.strip():
            raise Refused('A commitment needs its words and who declares it.')
        if covers is not None and covers not in KINDS:
            raise Refused(f"'covers' must be one of: {', '.join(KINDS)}.")
        if covers and self.store.one('SELECT id FROM commitments WHERE covers=? AND NOT withdrawn AND id IS NOT ?',
                                     covers, commitment_id):
            raise Refused(f"Another commitment already covers items of the kind '{covers}'. Change or withdraw that one.")
        row = dict(words=words, low=low, high=high, declared_by=declared_by, covers=covers)
        with self.store.change(via, 'declared a commitment', {'id': commitment_id, **row}):
            if commitment_id is None:
                commitment_id = self.store.add('commitments', **row)
            else:
                self._need('commitments', commitment_id)
                self.store.set('commitments', commitment_id, **row, withdrawn=0)
        return {'commitment_id': commitment_id, **row}

    def withdraw_commitment(self, commitment_id, via='user'):
        self._need('commitments', commitment_id)
        with self.store.change(via, 'withdrew a commitment', {'id': commitment_id}):
            self.store.set('commitments', commitment_id, withdrawn=1)
        return {'withdrawn': commitment_id}

    def add_item(self, kind, source, words=None, exact_form=None, statement_id=None, opposite=False,
                 commitment_id=None, new_words=(), via='user'):
        """Put something in the store: either a new statement (words and exact_form), or one the store already
        holds (statement_id), or that one's opposite. Whether an item may be doubted is its commitment's matter."""
        if kind not in KINDS or kind in ('writer', 'added'):
            raise Refused(f"The kind must be one of: {', '.join(k for k in KINDS if k not in ('writer', 'added'))}.")
        if (statement_id is None) == (exact_form is None):
            raise Refused('Give either an exact form or the id of a statement in the store.')
        if commitment_id is not None:
            self._need('commitments', commitment_id)
        with self.store.change(via, 'added an item', {'words': words, 'statement_id': statement_id, 'source': source}):
            self._add_words(new_words)
            if statement_id is not None:
                exact_form = self._need('statements', statement_id)['exact']
            sid = self._statement(f'(not {exact_form})' if opposite else exact_form)
            plain = self.store.one('SELECT plain FROM statements WHERE id=?', sid)['plain']
            self._rewrite(words or plain, sid, via)
            id = self.store.add('items', statement_id=sid, words=words or plain, kind=kind, source=source, commitment_id=commitment_id)
        return {'item_id': id, 'statement_id': sid, 'exact_form_says': plain}

    def change_item(self, item_id, used=None, commitment_id=None, via='user'):
        """Switch an item off or on, or name the commitment that backs it (0 for none of its own)."""
        self._need('items', item_id)
        row = {}
        if used is not None:
            row['used'] = int(bool(used))
        if commitment_id is not None:
            if commitment_id:
                self._need('commitments', commitment_id)
            row['commitment_id'] = commitment_id or None
        if not row:
            raise Refused('Say what to change.')
        with self.store.change(via, 'changed an item', {'id': item_id, **row}):
            self.store.set('items', item_id, **row)
        return {'item_id': item_id, **row}

    def keep_argument(self, argument_id, via='user'):
        """Hold an argument in the store: from now on its reasons count for every question. Its point is not
        stored as a fact of its own; it is proved again from those reasons, so its doubts travel with it."""
        self._need('arguments', argument_id)
        with self.store.change(via, 'kept an argument', {'id': argument_id}):
            self.store.db.execute('UPDATE items SET kept=1 WHERE argument_id=?', (argument_id,))
        return {'kept': argument_id}

    def _need(self, table, id):
        row = self.store.one(f'SELECT * FROM {table} WHERE id=?', id)
        if not row:
            raise Refused(f"There is no {table.rstrip('s')} {id}.")
        return row

    def find(self, words, limit=10):
        """Search by words. It only suggests: an item counts on the map only through a proof."""
        terms = [t for t in re.findall(r'\w+', words) if t.lower() not in SMALL_WORDS]
        if not terms:
            return []
        hits = self.store.all(
            'SELECT statement_id AS id, min(rank) AS best FROM search WHERE search MATCH ? GROUP BY statement_id ORDER BY best LIMIT ?',
            ' OR '.join(f'"{t}"' for t in terms), limit)
        return [{**self.store.one('SELECT id AS statement_id, exact, plain FROM statements WHERE id=?', h['id']),
                 'items': self.store.all('SELECT id, kind, source FROM items WHERE statement_id=? AND used', h['id'])}
                for h in hits]

    def overview(self):
        s = self.store
        texts = s.all('SELECT id, title, source, length(body) AS length, body FROM texts ORDER BY id')
        read = {a['text_id'] for a in s.all('SELECT text_id FROM arguments')}
        for t in texts:
            t['read'] = t['id'] in read
        return {'texts': texts, 'arguments': s.all(
                    'SELECT a.id, a.title, a.text_id, p.plain AS point FROM arguments a JOIN statements p ON p.id=a.point ORDER BY a.id'),
                'commitments': s.all('SELECT * FROM commitments WHERE NOT withdrawn ORDER BY id'),
                'items': [{**i, 'range': self._backing(i)['range'], 'commitment': self._backing(i)['commitment']} for i in s.all(
                    'SELECT i.*, t.plain, t.exact FROM items i JOIN statements t ON t.id=i.statement_id ORDER BY i.id')],
                'words': s.all('SELECT * FROM words ORDER BY name'), 'kinds': KINDS,
                'statements': s.all('SELECT id, plain, exact FROM statements ORDER BY id')}

    # ---- job 7: starting faith, from a declared commitment only ----

    def _backing(self, item):
        c = (self.store.one('SELECT * FROM commitments WHERE id=? AND NOT withdrawn', item['commitment_id'])
             or self.store.one('SELECT * FROM commitments WHERE covers=? AND NOT withdrawn', item['kind']))
        return {'range': [c['low'], c['high']] if c else [0, 100], 'commitment': c}

    # ---- jobs 5 to 10: draw the map, add the store, count, and answer ----

    def work_out(self, argument_id, via='user'):
        arg = self._need('arguments', argument_id)
        try:
            result = self._map(arg)
        except NotWorkedOut as e:                  # job 8b: say so instead of picking an answer
            result = {'status': 'not worked out', 'why': str(e)}
        result = {'argument': {'id': arg['id'], 'title': arg['title']},
                  'point': self.store.one('SELECT plain FROM statements WHERE id=?', arg['point'])['plain'], **result}
        with self.store.change(via, 'worked out a map', {'argument_id': argument_id, 'status': result['status']}):
            result['map_id'] = self.store.add('maps', argument_id=argument_id, result=json.dumps(result, ensure_ascii=False))
        return result

    def latest_map(self, argument_id):
        row = self.store.one('SELECT id, at, result FROM maps WHERE argument_id=? ORDER BY id DESC LIMIT 1', argument_id)
        return {**json.loads(row['result']), 'map_id': row['id'], 'at': row['at']} if row else None

    def maps(self, argument_id):
        """Every map of one argument, oldest first, each with what had changed in the store since the one before."""
        out, before = [], 0
        for row in self.store.all('SELECT id, at, result FROM maps WHERE argument_id=? ORDER BY id', argument_id):
            until = self.store.one("SELECT id FROM changes WHERE what='worked out a map' ORDER BY id LIMIT 1 OFFSET ?", row['id'] - 1)['id']
            since = self.store.all("SELECT via, what, detail FROM changes WHERE id>? AND id<? AND what!='worked out a map' ORDER BY id",
                                   before, until)
            out.append({**json.loads(row['result']), 'map_id': row['id'], 'at': row['at'],
                        'since': [{**c, 'detail': json.loads(c['detail'])} for c in since]})
            before = until
        return out

    def _map(self, arg):
        steps, point = self._steps(arg['id']), arg['point']
        items = {i['id']: {**i, **self._backing(i)} for i in self.store.all(
            'SELECT * FROM items WHERE used AND (argument_id IS NULL OR kept OR argument_id=?)', arg['id'])}
        own = {k for k, i in items.items() if i['argument_id'] == arg['id']}
        shown = {point, *[x for s in steps for x in [s['point'], *s['reasons']]], *[items[k]['statement_id'] for k in own]}
        st = self._parsed(shown | {i['statement_id'] for i in items.values()})

        # An item with no commitment behind it is shown and flagged, but it is not counted: it has no number at
        # all, so it can neither prove nor weaken anything. Job 6: of the rest, only items that could take part
        # in a proof about this map are looked at.
        backed = {k: st[i['statement_id']] for k, i in items.items() if i['commitment']}
        near = exact.linked([st[x] for x in shown], backed)
        pool = {k: st[items[k]['statement_id']] for k in near}
        clashes = exact.smallest_sets(pool, FALSE)
        proving, opposing = {}, {}

        def look_up(d):
            if d not in proving:
                proving[d] = [s for s in exact.smallest_sets(pool, st[d]) if s not in clashes]
                opposing[d] = [s for s in exact.smallest_sets(pool, z3.Not(st[d])) if s not in clashes]
        for d in shown:
            look_up(d)
        counted = (own & pool.keys()).union(*proving[point], *opposing[point])
        clashes = faith.touching([counted], clashes)
        counted = counted.union(*clashes)
        # An uncounted item is still shown where it says the same as a dot on the map.
        on_map = counted | {k for k, i in items.items() if k not in pool and i['statement_id'] in shown}
        for k in counted:
            look_up(items[k]['statement_id'])

        ranges = {k: (items[k]['range'][0] / 100, items[k]['range'][1] / 100) for k in pool}
        of = {k: i['statement_id'] for k, i in items.items()}
        dots = sorted({of[k] for k in on_map} | shown)
        added = {of[k] for k in on_map if items[k]['kind'] == 'added'}
        lines = self._lines(st, steps, dots, proving, opposing, clashes, of, items, added)

        def about(d):
            return [self._item_view(items[k]) for k in sorted(on_map) if of[k] == d]
        result = {
            'dots': [{'id': d, 'plain': self.store.one('SELECT plain FROM statements WHERE id=?', d)['plain'],
                      'wordings': self._wordings(d, arg), 'exact': self.store.one('SELECT exact FROM statements WHERE id=?', d)['exact'],
                      'is_point': d == point, 'items': about(d)} for d in dots],
            'lines': lines,
            'proofs': {'proving': _lists(proving[point]), 'opposing': _lists(opposing[point]), 'clashes': _lists(clashes),
                       'ranges': {k: items[k]['range'] for k in sorted(counted)}},
        }
        # Job 9: indisputable items that clash stop the machine.
        certain = faith.certain_clash(clashes, ranges)
        if certain:
            first = sorted(dots, key=lambda d: (d != point, d not in {s['point'] for s in steps}, d))
            return {'status': 'clash', 'clash': [self._sides(c, first, proving, opposing) for c in certain], **result}
        # Job 8: settled faith on each dot. Job 10: the answer and its journey.
        for d in result['dots']:
            d['faith'] = percent(*faith.faith(proving[d['id']], opposing[d['id']], clashes, ranges))
        answer = faith.faith(proving[point], opposing[point], clashes, ranges)
        return {'status': 'answered', 'faith': percent(*answer),
                'journey': self._journey(arg, answer, proving[point], opposing[point], clashes, ranges, items, on_map, counted),
                **result}

    def _item_view(self, i):
        c = i['commitment']
        return {'id': i['id'], 'words': i['words'], 'kind': i['kind'], 'source': i['source'], 'range': i['range'], 'commitment':
                {k: c[k] for k in ('id', 'words', 'low', 'high', 'declared_by')} if c else None}

    def _wordings(self, d, arg):
        """How the text itself puts this statement. Empty if the text does not mention it."""
        return [r['words'] for r in self.store.all(
            'SELECT words FROM rewrites WHERE statement_id=? AND text_id=? GROUP BY words ORDER BY min(id)', d, arg['text_id'])]

    def _lines(self, st, steps, dots, proving, opposing, clashes, of, items, added):
        """Job 5. A line forces when reasons that were actually given prove its point. It lifts when the proof
        needs an added reason, or when no proof was found. A clash is two dots, or two groups, that cannot both
        hold. It is a rival when it goes through an added reason, such as "nothing else explains it"."""
        lines, seen = [], set()

        def draw(kind, reasons, point, by, **more):
            key = (kind in ('forces', 'lifts'), frozenset(reasons), point)
            if key not in seen:
                seen.add(key)
                lines.append({'kind': kind, 'reasons': sorted(reasons), 'point': point, 'by': by, **more})

        def kind_of(reasons, d):
            return 'forces' if exact.proves([st[r] for r in reasons if r not in added], st[d]) else 'lifts'

        def empty(reasons, point):
            # "If a then b" also follows from b alone, or from "not a". Such a link says nothing about a and b.
            return z3.is_implies(point) and (exact.proves([st[r] for r in reasons], point.arg(1))
                                             or exact.proves([st[r] for r in reasons], z3.Not(point.arg(0))))

        for s in steps:
            proved = exact.proves([st[r] for r in s['reasons']], st[s['point']])
            draw(kind_of(s['reasons'], s['point']), s['reasons'], s['point'], 'the text', proved=proved)
        # Links the text did not draw: a set of items that proves a dot, unless it only does so by way of another dot.
        for d in dots:
            for m in proving[d]:
                group = {of[k] for k in m}
                if not m or d in group or any(g['point'] == d and (group <= set(g['reasons']) or set(g['reasons']) <= group)
                                              for g in lines) or empty(group, st[d]):
                    continue
                by_way = any(e != d and e not in group and a < m and exact.proves(
                    [st[e], *[st[of[k]] for k in m - a]], st[d]) for e in dots for a in proving[e])
                if not by_way:
                    draw(kind_of(group, d), group, d, 'the store', proved=True)
        points = {l['point'] for l in lines}
        for c in clashes:
            head_on = [(d, of[k]) for d in points for k in c
                       if exact.proves([st[of[k]]], z3.Not(st[d])) and any(p <= c - {k} for p in proving[d])]
            extra = [k for k in c if items[k]['kind'] == 'added']
            if head_on:
                draw('clash', [head_on[0][1]], head_on[0][0], 'the store')
            elif extra:
                draw('rival', {of[k] for k in c if k != extra[0]}, of[extra[0]], 'the store')
            else:
                last = max(c)
                draw('clash', {of[k] for k in c if k != last} or {of[last]}, of[last], 'the store')
        return lines

    def _sides(self, clash, dots, proving, opposing):
        """Report a clash as two sides where it splits into one: this side proves a dot, that side its opposite."""
        for d in dots:
            for a in proving[d]:
                if a < clash and (clash - a) in opposing[d]:
                    return {'about': d, 'for': sorted(a), 'against': sorted(clash - a)}
        return {'about': None, 'cannot_all_hold': sorted(clash)}

    def _journey(self, arg, answer, proving, opposing, clashes, ranges, items, on_map, counted):
        """What raised the answer and what lowered it: each item is left out in turn and the answer counted again."""
        moved = []
        for k in sorted(counted):
            without = faith.faith(proving, opposing, clashes, {**ranges, k: (0.0, 0.0)})
            low, high = (round((a - b) * 100, 1) + 0.0 for a, b in zip(answer, without))
            effect = ('raised' if min(low, high) >= 0 and max(low, high) > 0 else
                      'lowered' if max(low, high) <= 0 and min(low, high) < 0 else
                      'widened' if low < 0 < high else 'narrowed' if high < 0 < low else 'no effect')
            moved.append({'item': k, 'effect': effect, 'low': low, 'high': high, 'without': percent(*without)})
        busy = set().union(*proving, *opposing, *clashes)
        used = {items[k]['commitment']['id']: items[k]['commitment'] for k in sorted(counted & busy)}
        near = {i['statement_id'] for k, i in items.items() if k in on_map}
        point = self.store.one('SELECT plain FROM statements WHERE id=?', arg['point'])['plain']
        return {
            'moved': moved,
            'commitments': [{k: c[k] for k in ('id', 'words', 'low', 'high', 'declared_by')} for c in used.values()],
            'unbacked': [k for k in sorted(on_map) if not items[k]['commitment']],
            'given_but_not_needed': self._not_needed(arg['id']),
            'maybe_related': [f for f in self.find(point) if f['items'] and f['statement_id'] not in near
                              and f['statement_id'] != arg['point']],
        }


def _flat(s):
    """Compare quotes without regard to line breaks, markdown emphasis or kinds of quotation mark."""
    for a, b in (('“', '"'), ('”', '"'), ('’', "'"), ('‘', "'")):
        s = s.replace(a, b)
    return ' '.join(re.sub(r'[*_`]', '', s).split()).casefold()


def _lists(sets):
    return [sorted(s) for s in sets]

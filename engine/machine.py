"""The ten jobs, as operations on one store. The page, the command line and the AI app all call these same
operations, so the user and the AI work the same machine. `via` records which of them made a change."""
import itertools
import json
import math
import re

import z3

from . import exact, faith
from .exact import NotWorkedOut, Refused, Word
from .store import Store

# Kinds of item. A reading of a text makes the first two; all of them can be put in the store directly.
KINDS = {
    'writer': "something the writer says",
    'added': "a reason that whoever did the reading added, because it was left unsaid",
    'seen': "something someone saw",
    'common sense': "general knowledge",
    'commitment': "something someone declares they go by",
}
FALSE = z3.BoolVal(False)
# Left out of a search, because they would match nearly every statement.
SMALL_WORDS = set('''a an and are as at be been by can could did do does every for from had has have he her his i if in is it its may me
    must my no not of on or our she should so some that the their then there these they this those to us was we were will with
    would x y you your'''.split())


def percent(low, high):
    """A range in percent, rounded outwards to one decimal, so rounding never claims more than was found."""
    return [math.floor(low * 1000 + 1e-6) / 10, math.ceil(high * 1000 - 1e-6) / 10]


def in_words(found):
    """What a range says, without the reader having to know how its two ends come about."""
    low, high = found
    return (f'At least {low:g}% speaks for it and at least {round(100 - high, 1):g}% against it; '
            f'the rest, {round(high - low, 1):g}%, is open.')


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

    def correct_word(self, name, reading, via='user'):
        """Put a word's reading better. Every statement that uses the word is said again with the new reading."""
        old = next((w for w in self.words() if w.name == name), None)
        if not old:
            raise Refused(f"There is no word '{name}'.")
        Word(name, old.kind, old.places, reading).check()
        changed = []
        with self.store.change(via, 'corrected a word', {'name': name, 'from': old.reading, 'to': reading}):
            self.store.db.execute('UPDATE words SET reading=? WHERE name=?', (reading, name))
            words, items = self.words(), self._item_words()
            for id, a in self._parsed().items():
                plain, before = exact.read_back(a, words, items), self._need('statements', id)['plain']
                if plain != before:
                    self.store.set('statements', id, plain=plain)
                    self.store.db.execute('UPDATE search SET plain=? WHERE statement_id=? AND plain=?', (plain, id, before))
                    changed.append({'statement_id': id, 'exact_form_says': plain})
        return {'name': name, 'changed': changed}

    def _parsed(self, ids=None):
        words = self.words()
        rows = self.store.all('SELECT * FROM statements')
        return {r['id']: exact.parse(r['exact'], words) for r in rows if ids is None or r['id'] in ids}

    def _item_words(self):
        return {i['id']: i['words'].strip(' .') for i in self.store.all('SELECT id, words FROM items')}

    def _statement(self, text):
        """The id of this statement. If the store already holds one with the same meaning, that one is used."""
        words, items = self.words(), self._item_words()
        new = exact.parse(text, words)
        for k in exact.items_in(new) - items.keys():
            raise Refused(f'There is no item {k}.')
        claims = exact.claims_in(new)
        for id, old in self._parsed().items():
            if old.eq(new) or (exact.claims_in(old) & claims and self._same(old, new)):
                return id
        plain = exact.read_back(new, words, items)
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

    def record_reading(self, text_id, statements, steps, point, words=(), title=None, replaces=None, via='user'):
        """statements: [{key, words, exact, added}]; steps: [{reasons: [key], point: key, against}]; point: key.
        `words` in a statement is a verbatim quote, or for an added reason the reason in plain words.
        `replaces` is the id of an earlier reading of the same text that this one takes the place of."""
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
        if replaces is not None and self._need('arguments', replaces)['text_id'] != text_id:
            raise Refused(f'Argument {replaces} is not a reading of text {text_id}.')
        if any(not st['reasons'] for st in steps):
            raise Refused('A step needs at least one reason.')
        with self.store.change(via, 'recorded a reading', {'text_id': text_id, 'point': by_key[point]['words']}):
            self._add_words(words)
            if replaces is not None:
                self.store.set('arguments', replaces, replaced=1)
                self.store.db.execute('UPDATE items SET kept=0 WHERE argument_id=?', (replaces,))
            ids, item = {}, {}
            for k, s in by_key.items():
                ids[k] = self._statement(s['exact'])
                self._rewrite(s['words'], ids[k], via, text_id, bool(s.get('added')))
            arg = self.store.add('arguments', title=title or text['title'], text_id=text_id, point=ids[point])
            for n, st in enumerate(steps, 1):
                reasons = sorted({ids[k] for k in st['reasons']})
                self.store.add('steps', argument_id=arg, n=n, point=ids[st['point']], reasons=json.dumps(reasons),
                               against=int(bool(st.get('against'))))
            concluded = {ids[st['point']] for st in steps if not st.get('against')}
            given, held = {ids[k] for st in steps for k in st['reasons']}, set()
            for k, s in by_key.items():
                if ids[k] not in given or ids[k] in concluded or ids[k] in held or ids[k] == ids[point]:
                    continue
                held.add(ids[k])
                kind = 'added' if s.get('added') else 'writer'
                item[ids[k]] = self.store.add('items', statement_id=ids[k], words=s['words'], kind=kind, argument_id=arg, source=(
                    'added by the reading' if s.get('added') else f"the text \"{text['title']}\""))
        remarks, proved = self.check_reading(arg)
        aside = [s['words'] for k, s in by_key.items() if ids[k] not in given | concluded | {ids[point]}]
        lost = self._still_doubted(replaces) if replaces is not None else []
        if lost:
            remarks.append('Items in the store still speak against these items of the replaced reading, and no longer do anything: '
                           + '; '.join(f'item {k}, "{w}"' for k, w in lost) + '. Say it again about the new items.')
        if aside:
            remarks.append('In no step, so they count for nothing: ' + '; '.join(f'"{w}"' for w in aside) + '. '
                           'That is right for an aside. A reason needs a step, also one that speaks against the point.')
        return {'argument_id': arg, 'remarks': remarks, 'proved': proved, 'read_back': [
            {'key': k, 'words': s['words'], 'added': bool(s.get('added')),
             'exact_form_says': self.store.one('SELECT plain FROM statements WHERE id=?', ids[k])['plain'],
             'item_id': item.get(ids[k]),
             'same_as': [j for j in by_key if j != k and ids[j] == ids[k]]} for k, s in by_key.items()]}

    def _still_doubted(self, argument_id):
        st = self._parsed()
        spoken = set().union(*[exact.items_in(st[i['statement_id']]) for i in self.store.all(
            'SELECT statement_id FROM items WHERE used AND (argument_id IS NULL OR kept)')])
        return [(i['id'], i['words']) for i in self.store.all('SELECT id, words FROM items WHERE argument_id=?', argument_id)
                if i['id'] in spoken]

    def check_reading(self, argument_id):
        """What fixed rules can say about a reading: remarks on what is missing, which do not block it, and which
        steps were found to prove their point."""
        st, added, steps = self._parsed(), self._added(argument_id), self._steps(argument_id)
        out, proved, circle = [], [], self._circle(steps)
        held = [st[r] for r in self._for_the_point(steps) if r not in added]
        for s in steps:
            n, reasons = s['n'], s['reasons']
            if s['point'] in circle:
                out.append(f'Step {n}: its point is, by way of the other steps or directly, a reason for itself. '
                           'If the writer does argue in a circle, leave it so; a circle earns no faith.')
                continue
            own = [r for r in reasons if r not in added]
            goal, aim = (z3.Not(st[s['point']]), 'the opposite of the point') if s['against'] else (st[s['point']], 'the point')
            try:
                if exact.proves([st[r] for r in reasons], FALSE):
                    out.append(f'Step {n}: its reasons contradict each other.')
                elif any(exact.proves([*held, st[r]], FALSE) for r in reasons if r in added):
                    out.append(f"Step {n}: what you added contradicts the writer's own reasons for the point.")
                elif s['against'] and (answer := self._answered(s, steps, st, added)):
                    proved.append(f"Step {n}: speaks against the point, and is answered by "
                                  + ' and '.join(f'"{self._need("statements", r)["plain"]}"' for r in answer) + '.')
                elif not exact.proves([st[r] for r in reasons], goal):
                    if s['against']:
                        proved.append(f'Step {n}: speaks against the point, but does not prove the opposite, so by itself it takes nothing from it.')
                    else:
                        out.append(f'Step {n}: the reasons do not prove {aim}. A reason is missing.')
                elif exact.proves([st[r] for r in own], goal):
                    proved.append(f"Step {n}: the writer's own reasons prove {aim}.")
                else:
                    bridge = z3.Implies(z3.And([st[r] for r in own]), goal)
                    plain = own and any(exact.same_meaning(st[r], bridge) for r in reasons if r in added)
                    proved.append(f'Step {n}: the reasons prove {aim}, with the help of what was added.' + (
                        ' It names nothing that could stop this step, which is right if nothing could.' if plain else ''))
            except NotWorkedOut as e:
                out.append(f'Step {n}: not checked. {e}')
        return out, proved

    @staticmethod
    def _for_the_point(steps):
        return sorted({r for s in steps if not s['against'] for r in s['reasons']})

    def _answered(self, step, steps, st, added):
        """The writer's own reasons that answer a reason they grant against the point: it would prove the opposite,
        were it not for them. Empty if it does prove the opposite, or would not in any case."""
        reasons, goal = [st[r] for r in step['reasons']], z3.Not(st[step['point']])
        if exact.proves(reasons, goal):
            return []
        return [r for r in self._for_the_point(steps) if r not in added and r not in step['reasons']
                and not exact.proves([*reasons, z3.Not(st[r])], FALSE) and exact.proves([*reasons, z3.Not(st[r])], goal)]

    @staticmethod
    def _circle(steps):
        """The points that the steps lead back to themselves."""
        under = {}
        for s in (s for s in steps if not s['against']):
            under.setdefault(s['point'], set()).update(s['reasons'])

        def reached(start):
            seen, left = set(), [start]
            while left:
                for r in under.get(left.pop(), ()):
                    if r not in seen:
                        seen.add(r)
                        left.append(r)
            return seen
        return {p for p in under if p in reached(p)}

    def _not_needed(self, argument_id):
        """Reasons the writer gives for a step that no proof of that step needs."""
        st, added, out = self._parsed(), self._added(argument_id), []
        for s in self._steps(argument_id):
            goal = z3.Not(st[s['point']]) if s['against'] else st[s['point']]
            proofs = exact.smallest_sets({r: st[r] for r in s['reasons']}, goal)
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
        holds (statement_id), or that one's opposite. Whether an item may be doubted is its commitment's matter.
        A source that says the same thing twice is still one source, so it counts once."""
        if kind not in KINDS:
            raise Refused(f"The kind must be one of: {', '.join(KINDS)}.")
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
            twice = next((i for i in self.store.all('SELECT id, source FROM items WHERE statement_id=? AND used AND argument_id IS NULL', sid)
                          if i['source'].strip().lower() == source.strip().lower()), None)
            if twice:
                return {'item_id': twice['id'], 'statement_id': sid, 'exact_form_says': plain,
                        'note': 'This source already says this in the store, so nothing was added: it counts once.'}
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
        gone = self._gone()
        return [{**self.store.one('SELECT id AS statement_id, exact, plain FROM statements WHERE id=?', h['id']),
                 'items': self.store.all('SELECT id, kind, source, (argument_id IS NULL OR kept) AS counts_everywhere\n'
                                         '  FROM items WHERE statement_id=? AND used', h['id'])}
                for h in hits if h['id'] not in gone]

    def _gone(self):
        """The statements that only a replaced reading used. They stay in the store, but are no longer offered."""
        used = {0: set(), 1: set()}
        for i in self.store.all('SELECT i.statement_id, coalesce(a.replaced, 0) AS gone FROM items i LEFT JOIN arguments a ON a.id=i.argument_id'):
            used[i['gone']].add(i['statement_id'])
        for a in self.store.all('SELECT id, point, replaced FROM arguments'):
            used[a['replaced']].update({a['point']}, *[{s['point'], *s['reasons']} for s in self._steps(a['id'])])
        return used[1] - used[0]

    def overview(self):
        s = self.store
        texts = s.all('SELECT id, title, source, length(body) AS length, body FROM texts ORDER BY id')
        read = {a['text_id'] for a in s.all('SELECT text_id FROM arguments WHERE NOT replaced')}
        for t in texts:
            t['read'] = t['id'] in read
        gone, names = self._gone(), {k: exact.names_in(a) for k, a in self._parsed().items()}
        idle = set().union(*[names[k] for k in gone]) - set().union(*[n for k, n in names.items() if k not in gone])
        return {'texts': texts, 'arguments': s.all(
                    'SELECT a.id, a.title, a.text_id, p.plain AS point FROM arguments a JOIN statements p ON p.id=a.point WHERE NOT a.replaced ORDER BY a.id'),
                'commitments': s.all('SELECT * FROM commitments WHERE NOT withdrawn ORDER BY id'),
                'items': [{**i, 'range': self._backing(i)['range'], 'commitment': self._backing(i)['commitment']} for i in s.all(
                    'SELECT i.*, t.plain, t.exact FROM items i JOIN statements t ON t.id=i.statement_id\n'
                    '  LEFT JOIN arguments a ON a.id=i.argument_id WHERE NOT coalesce(a.replaced, 0) ORDER BY i.id')],
                'words': [w for w in s.all('SELECT * FROM words ORDER BY name') if w['name'] not in idle], 'kinds': KINDS,
                'statements': [x for x in s.all('SELECT id, plain, exact FROM statements ORDER BY id') if x['id'] not in gone]}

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
        near = set()
        while True:
            more = exact.linked([st[x] for x in shown] + [exact.item_word(k) for k in near | own], backed)
            if more == near:
                break
            near = more
        pool = {k: st[items[k]['statement_id']] for k in near}
        clashes, find = self._finder(pool, {k: items[k]['statement_id'] for k in pool})
        # What speaks against relying on an item, apart from sets that clash and so prove anything at all.
        doubted = set().union(*[exact.items_in(a) for a in pool.values()]) & pool.keys()
        against = {k: find(z3.Not(exact.item_word(k))) for k in doubted}
        proving, opposing = {}, {}

        def look_up(d):
            if d not in proving:
                proving[d], opposing[d] = find(st[d]), find(z3.Not(st[d]))
        for d in shown:
            look_up(d)
        counted = (own & pool.keys()).union(*proving[point], *opposing[point])
        counted = faith.near(counted, clashes, against)
        clashes = [c for c in clashes if c <= counted]
        # An uncounted item is still shown where it says the same as a dot on the map, or speaks against an item there.
        on_map = counted | {k for k, i in items.items() if not i['commitment']
                            and (i['statement_id'] in shown or exact.items_in(st[i['statement_id']]) & counted)}
        for k in on_map:
            look_up(items[k]['statement_id'])

        ranges = {k: (items[k]['range'][0] / 100, items[k]['range'][1] / 100) for k in pool}
        of = {k: i['statement_id'] for k, i in items.items()}
        dots = sorted({of[k] for k in on_map} | shown)
        added = {of[k] for k in on_map if items[k]['kind'] == 'added'}
        lines = self._lines(st, steps, dots, proving, opposing, clashes,
                            {k: against[k] for k in counted & against.keys()}, of, items, added)

        def about(d):
            return [self._item_view(items[k]) for k in sorted(on_map) if of[k] == d]
        result = {
            'dots': [{'id': d, 'plain': self.store.one('SELECT plain FROM statements WHERE id=?', d)['plain'],
                      'wordings': self._wordings(d, arg), 'exact': self.store.one('SELECT exact FROM statements WHERE id=?', d)['exact'],
                      'is_point': d == point, 'items': about(d)} for d in dots],
            'lines': lines,
            'proofs': {'proving': _lists(proving[point]), 'opposing': _lists(opposing[point]), 'clashes': _lists(clashes),
                       'against': {k: _lists(against[k]) for k in sorted(counted & against.keys())},
                       'ranges': {k: items[k]['range'] for k in sorted(counted)}},
        }
        # Job 9: indisputable items that clash stop the machine.
        certain = faith.certain_clash(clashes, ranges, against)
        if certain:
            first = sorted(dots, key=lambda d: (d != point, d not in {s['point'] for s in steps}, d))
            return {'status': 'clash', 'clash': [self._sides(c, first, proving, opposing) for c in certain], **result}
        # Job 8: settled faith on each dot. Job 10: the answer and its journey.
        for d in result['dots']:
            d['faith'] = percent(*faith.faith(proving[d['id']], opposing[d['id']], clashes, ranges, against))
        answer = faith.faith(proving[point], opposing[point], clashes, ranges, against)
        return {'status': 'answered', 'faith': percent(*answer),
                'journey': self._journey(arg, answer, proving[point], opposing[point], clashes, against, ranges, items, on_map, counted),
                **result}

    @staticmethod
    def _finder(pool, says):
        """The smallest sets of items that clash, and a search for the smallest sets that prove a goal without
        clashing. Two things keep the search short, and neither changes what is found: items that say the same are
        looked at as one, and statements that share no word with the question, even through others, are left out."""
        who = {}
        for k in sorted(pool):
            who.setdefault(says[k], []).append(k)
        said = {d: pool[k[0]] for d, k in who.items()}

        def items(sets):
            return [frozenset(c) for s in sets for c in itertools.product(*[who[d] for d in sorted(s)])]
        clashes, left = [], set(said)
        while left:
            d = min(left)
            group = exact.linked([said[d]], said) | {d}
            clashes += exact.smallest_sets({k: said[k] for k in group}, FALSE)
            left -= group

        def find(goal):
            return items(exact.smallest_sets({k: said[k] for k in exact.linked([goal], said)}, goal, clashes))
        return items(clashes), find

    def _item_view(self, i):
        c = i['commitment']
        return {'id': i['id'], 'words': i['words'], 'kind': i['kind'], 'source': i['source'], 'range': i['range'], 'commitment':
                {k: c[k] for k in ('id', 'words', 'low', 'high', 'declared_by')} if c else None}

    def _wordings(self, d, arg):
        """How the text itself puts this statement. Empty if the text does not mention it."""
        return [r['words'] for r in self.store.all(
            'SELECT words FROM rewrites WHERE statement_id=? AND text_id=? GROUP BY words ORDER BY min(id)', d, arg['text_id'])]

    def _lines(self, st, steps, dots, proving, opposing, clashes, against, of, items, added):
        """Job 5. A line forces when reasons that were actually given prove its point. It lifts when the proof
        needs an added reason, or when no proof was found. A line is granted when the writer grants a reason against
        the point that does not prove the opposite, for instance because the writer also gives what stops it. A clash
        is two dots, or two groups, that cannot both hold. It is a rival when it goes through an added reason, such as
        "nothing else explains it". A clash with `on_items` goes one way: its reasons speak against relying on those
        items of the dot, and nothing speaks back."""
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
            if s['point'] in s['reasons']:
                continue                 # it says the same thing twice; the journey names it as a circle
            if s['against']:
                proved = exact.proves([st[r] for r in s['reasons']], z3.Not(st[s['point']]))
                draw('clash' if proved else 'granted', s['reasons'], s['point'], 'the text', proved=proved)
                continue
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
        doubts = {}
        for k in sorted(against):
            for s in against[k]:
                doubts.setdefault((frozenset(of[j] for j in s), of[k]), []).append(k)
        for (reasons, d), hit in doubts.items():
            lines.append({'kind': 'clash', 'reasons': sorted(reasons), 'point': d, 'by': 'the store', 'on_items': hit})
        points = {l['point'] for l in lines}
        for c in clashes:
            if any(l['kind'] == 'clash' and 'on_items' not in l and set(l['reasons']) <= {of[k] for k in c} for l in lines if l['by'] == 'the text'):
                continue                 # the text itself already draws this clash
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

    def _journey(self, arg, answer, proving, opposing, clashes, against, ranges, items, on_map, counted):
        """What raised the answer and what lowered it: each item is left out in turn and the answer counted again."""
        moved = []
        for k in sorted(counted):
            without = faith.faith(proving, opposing, clashes, {**ranges, k: (0.0, 0.0)}, against)
            if without is None:                    # it is what keeps two indisputable items from clashing
                moved.append({'item': k, 'effect': 'kept it from stopping', 'low': None, 'high': None, 'without': None})
                continue
            low, high = (round((a - b) * 100, 1) + 0.0 for a, b in zip(answer, without))
            effect = ('raised' if min(low, high) >= 0 and max(low, high) > 0 else
                      'lowered' if max(low, high) <= 0 and min(low, high) < 0 else
                      'widened' if low < 0 < high else 'narrowed' if high < 0 < low else 'no effect')
            moved.append({'item': k, 'effect': effect, 'low': low, 'high': high, 'without': percent(*without)})
        busy = set().union(*proving, *opposing, *clashes, *[s for k in counted for s in against.get(k, ())])
        used = {items[k]['commitment']['id']: items[k]['commitment'] for k in sorted(counted & busy)}
        near = {i['statement_id'] for k, i in items.items() if k in on_map}
        point = self.store.one('SELECT plain FROM statements WHERE id=?', arg['point'])['plain']
        st, added, steps = self._parsed(), self._added(arg['id']), self._steps(arg['id'])
        return {
            'moved': moved,
            'commitments': [{k: c[k] for k in ('id', 'words', 'low', 'high', 'declared_by')} for c in used.values()],
            'unbacked': [k for k in sorted(on_map) if not items[k]['commitment']],
            'given_but_not_needed': self._not_needed(arg['id']),
            'circle': sorted(self._circle(steps)),
            'granted': [{'reasons': [r for r in s['reasons'] if r not in added], 'answered_by': self._answered(s, steps, st, added)}
                        for s in steps if s['against']],
            'maybe_related': [f for f in self.find(point) if f['statement_id'] not in near and f['statement_id'] != arg['point']
                              and any(i['counts_everywhere'] for i in f['items'])],
        }


def _flat(s):
    """Compare quotes without regard to line breaks, markdown emphasis or kinds of quotation mark."""
    for a, b in (('“', '"'), ('”', '"'), ('’', "'"), ('‘', "'")):
        s = s.replace(a, b)
    return ' '.join(re.sub(r'[*_`]', '', s).split()).casefold()


def _lists(sets):
    return [sorted(s) for s in sets]

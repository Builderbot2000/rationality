"""Tests of the engine. Run from the repository root: python -m pytest tests/engine"""
import asyncio
import itertools
import json
import shutil
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest
import z3
from hypothesis import given, settings, strategies as some

from engine import exact, faith
from engine.__main__ import load, tell
from engine.exact import NotWorkedOut, Refused, Word
from engine.machine import Machine, percent
from engine.recount import recount

EXAMPLES = Path(__file__).parents[2] / 'examples'
WET = [{'name': 'Rained', 'kind': 'claim', 'reading': 'it rained'}, {'name': 'Wet', 'kind': 'claim', 'reading': 'the road is wet'}]


@pytest.fixture
def machine(tmp_path):
    return Machine(tmp_path / 'store.db')


def read_wet_road(m, text_id=None, **changes):
    text = {'text_id': text_id} if text_id else m.take_in(text='If it rained, the road is wet. It rained. So the road is wet.')
    reading = {'words': WET, 'point': 'wet', 'steps': [{'reasons': ['rule', 'rain'], 'point': 'wet'}], 'statements': [
        {'key': 'rule', 'words': 'If it rained, the road is wet', 'exact': '(=> Rained Wet)'},
        {'key': 'rain', 'words': 'It rained', 'exact': 'Rained'},
        {'key': 'wet', 'words': 'the road is wet', 'exact': 'Wet'}], **changes}
    return m.record_reading(text['text_id'], **reading)


# ---- the worked examples, against the numbers found by hand on 2026-12-25 ----

def test_wet_road(machine):
    alone, rain, dry = [r for _, r in load(machine, EXAMPLES / 'wet-road.json')]
    assert alone['faith'] == [0, 100]
    assert rain['faith'] == [72, 100]
    assert dry['faith'] == [20.4, 93.1]                 # 20.45 and 93.02, rounded outwards
    assert next(d for d in dry['dots'] if d['plain'] == 'it rained')['faith'] == [28.5, 94.5]   # doubt flows back
    assert [l['kind'] for l in dry['lines']] == ['forces', 'clash']
    assert {m['item']: m['effect'] for m in dry['journey']['moved']} == {3: 'raised', 4: 'raised', 5: 'lowered'}
    assert '20.4 to 93.1%' in tell(dry)


def test_wet_road_reversed(machine):
    seen, cleaner = [r for _, r in load(machine, EXAMPLES / 'wet-road-reversed.json')]
    assert seen['faith'] == [70, 100] and cleaner['faith'] == [0, 100]
    assert [l['kind'] for l in cleaner['lines']] == ['lifts', 'rival']
    assert len(seen['journey']['given_but_not_needed']) == 1


def test_a_piece_of_the_owners_chain(machine):
    alone, backed, doubted = [r for _, r in load(machine, EXAMPLES / 'keeping-options-open.json')]
    assert alone['faith'] == [0, 100] and backed['faith'] == [16, 100] and doubted['faith'][0] < 16
    assert [l['kind'] for l in backed['lines']] == ['forces', 'lifts', 'forces', 'lifts']
    nobody = next(d for d in backed['dots'] if 'no actor observes the whole landscape' in d['wordings'])
    assert 'Each actor sees a partial representation' in nobody['wordings']      # two wordings, one dot


def test_certain_clash_stops_and_reports_both_sides(machine):
    arg = read_wet_road(machine)['argument_id']
    c = machine.declare_commitment('Certain', 100, 100, 'test', covers='writer')['commitment_id']
    machine.add_item('seen', 'me', 'I saw it dry', exact_form='(not Wet)', commitment_id=c)
    r = machine.work_out(arg)
    assert r['status'] == 'clash' and 'faith' not in r
    assert r['clash'] == [{'about': r['dots'][2]['id'], 'for': [1, 2], 'against': [3]}]
    assert 'STOP' in tell(r)


def test_a_reason_with_no_commitment_does_not_count(machine):
    arg = read_wet_road(machine)['argument_id']
    c = machine.declare_commitment('Fairly sure', 60, 90, 'test')['commitment_id']
    machine.add_item('seen', 'me', 'I saw it dry', exact_form='(not Wet)', commitment_id=c)
    r = machine.work_out(arg)
    assert r['faith'] == [0, 40] and r['journey']['unbacked'] == [1, 2]


def test_a_time_out_is_reported_and_never_read_as_not_proven(machine, monkeypatch):
    arg = read_wet_road(machine)['argument_id']
    machine.declare_commitment('Likely', 80, 90, 'test', covers='writer')

    def slow(*a):
        raise NotWorkedOut('too slow')
    monkeypatch.setattr(exact, 'smallest_sets', slow)
    assert machine.work_out(arg)['status'] == 'not worked out'


def test_a_kept_argument_is_proved_again_with_its_doubts(machine):
    first = read_wet_road(machine)['argument_id']
    machine.declare_commitment('Likely', 80, 90, 'test', covers='writer')
    text = machine.take_in(text='The road is wet. If the road is wet, it is slippery. So it is slippery.')
    second = machine.record_reading(
        text['text_id'], words=[{'name': 'Slippery', 'kind': 'claim', 'reading': 'the road is slippery'}], point='s', statements=[
            {'key': 'w', 'words': 'The road is wet', 'exact': 'Wet'}, {'key': 's', 'words': 'it is slippery', 'exact': 'Slippery'},
            {'key': 'r', 'words': 'If the road is wet, it is slippery', 'exact': '(=> Wet Slippery)'}],
        steps=[{'reasons': ['w', 'r'], 'point': 's'}])['argument_id']
    assert machine.work_out(second)['faith'][0] == 64
    machine.keep_argument(first)
    r = machine.work_out(second)
    assert r['faith'][0] == pytest.approx(100 * .8 * (1 - .2 * (1 - .64)), abs=.1)
    assert {(l['by'], l['kind']) for l in r['lines']} == {('the text', 'forces'), ('the store', 'forces')}


# ---- what the machine refuses and remarks on ----

def test_a_quote_must_be_in_the_text(machine):
    with pytest.raises(Refused, match='not in the text'):
        read_wet_road(machine, statements=[{'key': 'wet', 'words': 'The road is dry', 'exact': 'Wet'}], steps=[])
    assert machine.overview()['arguments'] == [] and machine.overview()['words'] == []


def test_remarks_on_a_missing_reason_and_on_an_empty_one(machine):
    said = [{'key': 'rain', 'words': 'It rained', 'exact': 'Rained'}, {'key': 'wet', 'words': 'the road is wet', 'exact': 'Wet'}]
    step = {'reasons': ['rain'], 'point': 'wet'}
    assert 'A reason is missing' in read_wet_road(machine, statements=said, steps=[step])['remarks'][0]
    said.append({'key': 'x', 'words': 'If it rained the road is wet', 'exact': '(or Wet (not Rained))', 'added': True})
    step = {'reasons': ['rain', 'x'], 'point': 'wet'}
    read = read_wet_road(machine, statements=said, steps=[step])
    assert read['remarks'] == [] and 'names nothing that could stop' in read['proved'][0]


def test_a_circle_is_recorded_and_earns_nothing(machine):
    machine.declare_commitment('Likely', 80, 90, 'test', covers='writer')
    said = [{'key': 'rain', 'words': 'It rained', 'exact': 'Rained'}, {'key': 'wet', 'words': 'the road is wet', 'exact': 'Wet'}]
    for steps in ([{'reasons': ['wet'], 'point': 'wet'}],
                  [{'reasons': ['wet'], 'point': 'rain'}, {'reasons': ['rain'], 'point': 'wet'}]):
        read = read_wet_road(machine, statements=said if len(steps) > 1 else said[1:], steps=steps)
        assert any('a reason for itself' in x for x in read['remarks'])
        r = machine.work_out(read['argument_id'])
        assert r['faith'] == [0, 100] and r['journey']['circle'] and 'circle' in tell(r)


def test_reasons_granted_against_the_point(machine):
    """"The bus is mostly full on Mondays, and it was Monday. But the school was closed, so it was not full.\""""
    text = machine.take_in(text='The bus is mostly full on Mondays, and it was Monday. But the school was closed, so it was not full.')
    words = [{'name': n, 'kind': 'claim', 'reading': r} for n, r in
             (('Monday', 'it was Monday'), ('Full', 'the bus was full'), ('SchoolClosed', 'the school was closed'))]
    reading = {'words': words, 'point': 'not', 'steps': [
        {'reasons': ['closed', 'link'], 'point': 'not'}, {'reasons': ['mostly', 'monday'], 'point': 'not', 'against': True}], 'statements': [
        {'key': 'mostly', 'words': 'The bus is mostly full on Mondays', 'exact': '(=> Monday Full)'},
        {'key': 'monday', 'words': 'it was Monday', 'exact': 'Monday'},
        {'key': 'closed', 'words': 'the school was closed', 'exact': 'SchoolClosed'},
        {'key': 'link', 'words': 'With the school closed, the bus was not full', 'exact': '(=> SchoolClosed (not Full))', 'added': True},
        {'key': 'not', 'words': 'it was not full', 'exact': '(not Full)'}]}
    read = machine.record_reading(text['text_id'], **reading)
    assert read['proved'][1] == "Step 2: the writer's own reasons prove the opposite of the point."
    machine.declare_commitment('Likely', 80, 90, 'test', covers='writer')
    machine.declare_commitment('Mostly', 70, 80, 'test', covers='added')
    r = machine.work_out(read['argument_id'])
    assert [l['kind'] for l in r['lines'] if l['by'] == 'the text'] == ['lifts', 'clash']
    # by hand: .56 * .19 / (1 - .56 * .81), and 1 - .64 * .28 / (1 - .64 * .72)
    assert r['faith'] == [19.4, 66.8]
    del reading['words'], reading['steps'][1]['reasons'][0], reading['statements'][0]   # a mere fact, with no link to the point
    read = machine.record_reading(text['text_id'], **reading)
    assert read['remarks'] == [] and 'takes nothing from it' in read['proved'][1]
    assert machine.work_out(read['argument_id'])['faith'] == [56, 100]


def test_a_reason_granted_and_answered(machine):
    """The writer's own reason stops the granted one, so the two do not contradict each other and the point loses nothing."""
    text = machine.take_in(text='I came late, but a friend kept my seat, so I will sit.')
    words = [{'name': n, 'kind': 'claim', 'reading': r} for n, r in
             (('Late', 'I came late'), ('SeatKept', 'a friend kept my seat'), ('Sit', 'I will sit'))]

    def reading(link):
        return dict(point='sit', steps=[{'reasons': ['kept', 'why'], 'point': 'sit'}, {'reasons': ['late', 'link'], 'point': 'sit', 'against': True}],
                    statements=[{'key': 'late', 'words': 'I came late', 'exact': 'Late'}, {'key': 'kept', 'words': 'a friend kept my seat', 'exact': 'SeatKept'},
                                {'key': 'sit', 'words': 'I will sit', 'exact': 'Sit'}, {'key': 'link', 'words': 'Who comes late does not sit', 'exact': link, 'added': True},
                                {'key': 'why', 'words': 'Whoever has a kept seat sits', 'exact': '(=> SeatKept Sit)', 'added': True}])
    machine.declare_commitment('Likely', 80, 90, 'test', covers='writer')
    machine.declare_commitment('Mostly', 70, 80, 'test', covers='added')
    wrong = machine.record_reading(text['text_id'], words=words, **reading('(and (=> (and Late (not SeatKept)) (not Sit)) (not SeatKept))'))
    assert "contradicts the writer's own reasons" in wrong['remarks'][0]
    read = machine.record_reading(text['text_id'], replaces=wrong['argument_id'], **reading('(=> (and Late (not SeatKept)) (not Sit))'))
    assert read['remarks'] == [] and 'is answered by "a friend kept my seat"' in read['proved'][1]
    r = machine.work_out(read['argument_id'])
    assert r['faith'] == [56, 100] and [l['kind'] for l in r['lines']] == ['lifts', 'granted']
    assert 'is granted by the writer' in tell(r) and 'the writer grants "I came late", and answers it with "a friend kept my seat"' in tell(r)
    assert r['journey']['maybe_related'] == []                     # the replaced reading is not offered
    assert len(machine.overview()['statements']) == 5              # the link that only the replaced reading used is gone


def backed(m, *covers):
    for kind in covers or ('writer', 'added', 'seen', 'common sense'):
        m.declare_commitment(f'Mostly so: {kind}', 80, 90, 'test', covers=kind)


def faith_in(result, plain):
    return next(d['faith'] for d in result['dots'] if d['plain'] == plain)


def test_an_exception_lowers_the_point_and_costs_nothing_else(machine):
    """A roof speaks against relying on the link from rain to a wet road. Nothing speaks against the roof or the rain."""
    arg = read_wet_road(machine)['argument_id']
    backed(machine)
    before = machine.work_out(arg)
    rule = next(i['id'] for d in before['dots'] for i in d['items'] if i['words'].startswith('If'))
    roofed = [{'name': 'Roofed', 'kind': 'claim', 'reading': 'there is a roof over the road'}]
    roof = machine.add_item('seen', 'me', 'There is a roof', exact_form='Roofed', new_words=roofed)['item_id']
    machine.add_item('common sense', 'everyone', 'A roof keeps the rain off', exact_form=f'(=> Roofed (not Item{rule}))')
    with_roof = machine.work_out(arg)
    assert before['faith'] == [64, 100] and with_roof['faith'] == [12.1, 100]                 # .8 * .8 * (1 - .9 * .9)
    assert faith_in(with_roof, 'there is a roof over the road') == [80, 100] == faith_in(with_roof, 'it rained')
    line = next(l for l in with_roof['lines'] if 'on_items' in l)
    assert line['kind'] == 'clash' and line['on_items'] == [rule] and 'speaks against relying on' in tell(with_roof)
    # The roof is gone, so the reason to rely on it is gone too, and the point comes back.
    machine.add_item('seen', 'me', 'The roof was taken down', exact_form=f'(not Item{roof})')
    back = machine.work_out(arg)
    assert back['faith'] == [53.6, 100]                                                        # .64 * (1 - .9 * .9 * (1 - .8))
    assert not shutil.which('agda') or recount(back).startswith('Agda agrees')


def test_two_who_call_each_other_unreliable_both_fall_silent(machine):
    arg = read_wet_road(machine)['argument_id']
    backed(machine, 'seen')
    lies = [{'name': f'{n}Lies', 'kind': 'claim', 'reading': f'{n} is lying'} for n in ('Ann', 'Bob')]
    ann = machine.add_item('seen', 'Ann', 'The road is wet and Bob is lying', exact_form='(and Wet BobLies)', new_words=lies)['item_id']
    bob = machine.add_item('seen', 'Bob', 'Ann is lying', exact_form='AnnLies')['item_id']
    machine.add_item('seen', 'me', 'Do not rely on Ann if she is lying', exact_form=f'(=> AnnLies (not Item{ann}))')
    assert machine.work_out(arg)['faith'] == [15.2, 100]                                       # .8 * (1 - .9 * .9)
    machine.add_item('seen', 'me', 'Do not rely on Bob if he is lying', exact_form=f'(=> BobLies (not Item{bob}))')
    assert machine.work_out(arg)['faith'] == [15.2, 100]              # Ann cannot clear herself by calling Bob a liar


def test_an_item_may_only_be_denied(machine):
    read_wet_road(machine)
    for form in ('Item1', '(= Wet Item1)', '(not (not Item1))', '(or Wet Item1)'):
        with pytest.raises(Refused, match='only be denied'):
            machine.add_item('seen', 'me', 'x', exact_form=form)
    with pytest.raises(Refused, match='no item 99'):
        machine.add_item('seen', 'me', 'x', exact_form='(not Item99)')
    with pytest.raises(Refused, match='already stands for an item'):
        machine.add_item('seen', 'me', 'x', exact_form='Item3', new_words=[{'name': 'Item3', 'kind': 'claim', 'reading': 'x'}])


def test_one_source_counts_once(machine):
    arg = read_wet_road(machine)['argument_id']
    backed(machine)
    machine.add_item('seen', 'A neighbour', 'saw it rain', exact_form='Rained')
    once = machine.work_out(arg)['faith']
    assert 'counts once' in machine.add_item('seen', 'a neighbour', 'says it again', exact_form='Rained')['note']
    assert machine.work_out(arg)['faith'] == once
    machine.add_item('seen', 'the postman', 'saw it too', exact_form='Rained')
    assert machine.work_out(arg)['faith'][0] > once[0]


def test_a_better_reading_replaces_the_first(machine):
    first, other = read_wet_road(machine), machine.take_in(text='It rained.')
    second = read_wet_road(machine, machine.overview()['arguments'][0]['text_id'], replaces=first['argument_id'], words=[])
    look = machine.overview()
    assert [a['id'] for a in look['arguments']] == [second['argument_id']]
    assert {i['argument_id'] for i in look['items']} == {second['argument_id']}
    with pytest.raises(Refused, match='not a reading of text'):
        machine.record_reading(other['text_id'], replaces=first['argument_id'], point='a', steps=[],
                               statements=[{'key': 'a', 'words': 'It rained', 'exact': 'Rained'}])


def test_an_aside_counts_for_nothing(machine):
    text = machine.take_in(text='If it rained, the road is wet. It rained. So the road is wet. Rain is lovely.')
    said = [('rule', 'If it rained, the road is wet', '(=> Rained Wet)'), ('rain', 'It rained', 'Rained'), ('wet', 'the road is wet', 'Wet'),
            ('aside', 'Rain is lovely', 'Lovely')]
    read = machine.record_reading(text['text_id'], words=WET + [{'name': 'Lovely', 'kind': 'claim', 'reading': 'rain is lovely'}],
                                  statements=[dict(zip(('key', 'words', 'exact'), s)) for s in said],
                                  steps=[{'reasons': ['rule', 'rain'], 'point': 'wet'}], point='wet')
    assert any('count for nothing: "Rain is lovely"' in x for x in read['remarks'])
    assert [i['words'] for i in machine.overview()['items']] == ['If it rained, the road is wet', 'It rained']


def test_a_drawback_weighs_what_the_user_says(machine):
    machine.declare_commitment('the writer', 80, 95, 'test', covers='writer')
    size = machine.declare_commitment('Extra cost counts a little', 20, 30, 'test')['commitment_id']
    arg = read_wet_road(machine)['argument_id']             # stands in for "we should take the taxi, because..."
    before = machine.work_out(arg)
    machine.add_item('writer', 'the user', 'it is dearer', exact_form='Dearer',
                     new_words=[{'name': 'Dearer', 'kind': 'claim', 'reading': 'it is dearer'}])
    link = machine.add_item('commitment', 'the user', 'that it is dearer speaks against it', exact_form='(=> Dearer (not Item1))')['item_id']
    unsized = machine.work_out(arg)
    assert unsized['faith'] == before['faith'] and unsized['journey']['unbacked'] == [link]
    machine.change_item(link, commitment_id=size)
    sized = machine.work_out(arg)
    assert before['faith'] == [64, 100] and sized['faith'] == [percent(.64 * (1 - .95 * .3), 1)[0], 100]
    assert 'At least 45.7% speaks for it and at least 0% against it; the rest, 54.3%, is open.' in tell(sized)


def test_a_word_can_be_put_better(machine):
    read_wet_road(machine)
    out = machine.correct_word('Rained', 'it rained last night')
    assert [c['exact_form_says'] for c in out['changed']] == ['if it rained last night, then the road is wet', 'it rained last night']
    assert machine.find('last night')
    read_wet_road(machine, 1, replaces=1, words=[{'name': 'Poured', 'kind': 'claim', 'reading': 'it poured'}, {'name': 'Slick', 'kind': 'claim', 'reading': 'the road is wet'}], statements=[
        {'key': 'rule', 'words': 'If it rained, the road is wet', 'exact': '(=> Poured Slick)'}, {'key': 'rain', 'words': 'It rained', 'exact': 'Poured'},
        {'key': 'wet', 'words': 'the road is wet', 'exact': 'Slick'}])
    assert [w['name'] for w in machine.overview()['words']] == ['Poured', 'Slick'] and not machine.find('last night')
    with pytest.raises(Refused, match='no word'):
        machine.correct_word('Snowed', 'it snowed')


def test_a_failed_change_leaves_nothing_behind(machine):
    with pytest.raises(Refused, match='at least one reason'):
        read_wet_road(machine, steps=[{'reasons': [], 'point': 'wet'}])
    look = machine.overview()
    assert look['arguments'] == look['items'] == look['words'] == look['statements'] == []


def test_a_word_keeps_its_meaning(machine):
    read_wet_road(machine)
    with pytest.raises(Refused, match='already in the word list'):
        machine.add_item('seen', 'me', 'x', exact_form='Wet', new_words=[{'name': 'Wet', 'kind': 'claim', 'reading': 'the dog is wet'}])


@pytest.mark.parametrize('text', ['(> 1 2)', 'Wet Rained', 'Wet) (assert false', '(Dry road)', '(and Wet', '"Wet"', '(+ 1 1)',
                                  '(forall ((x Bool)) x)', 'Wet ; Rained', ''])
def test_only_plain_logic_is_read(text):
    with pytest.raises(Refused):
        exact.parse(text, [Word(**w, places=0) for w in WET])


# ---- the rules themselves, on many random cases ----

NAMES = 'abcd'
ATOMS = {n: z3.Bool(n) for n in NAMES}
literal = some.tuples(some.sampled_from(NAMES), some.booleans()).map(lambda t: ATOMS[t[0]] if t[1] else z3.Not(ATOMS[t[0]]))
statement = some.lists(literal, min_size=1, max_size=3).map(lambda ls: z3.Or(ls) if len(ls) > 1 else ls[0])


def holds(a, world):
    return z3.is_true(z3.simplify(z3.substitute(a, *[(ATOMS[n], z3.BoolVal(v)) for n, v in world.items()])))


@settings(max_examples=60, deadline=None)
@given(some.lists(statement, min_size=1, max_size=5), literal)
def test_smallest_sets_match_trying_every_world(statements, goal):
    items = dict(enumerate(statements))
    worlds = [dict(zip(NAMES, v)) for v in itertools.product([True, False], repeat=len(NAMES))]
    true_in = {k: {i for i, w in enumerate(worlds) if holds(a, w)} for k, a in items.items()}
    goal_in = {i for i, w in enumerate(worlds) if holds(goal, w)}
    every = [frozenset(c) for n in range(len(items) + 1) for c in itertools.combinations(items, n)]
    proving = [s for s in every if set(range(16)).intersection(*[true_in[k] for k in s]) <= goal_in]
    assert set(exact.smallest_sets(items, goal)) == {s for s in proving if not any(o < s for o in proving)}


@settings(max_examples=60, deadline=None)
@given(some.lists(statement, min_size=1, max_size=6), literal)
def test_the_short_cuts_in_the_search_change_nothing(statements, goal):
    pool = dict(enumerate(statements))
    clashes, find = Machine._finder(pool, {k: str(a) for k, a in pool.items()})
    every = set(exact.smallest_sets(pool, z3.BoolVal(False)))
    assert set(clashes) == every and len(clashes) == len(every)
    assert set(find(goal)) == {s for s in exact.smallest_sets(pool, goal) if not any(c <= s for c in every)}


a_set = some.frozensets(some.integers(0, 5), min_size=1, max_size=3)
a_chance = some.integers(0, 10).map(lambda n: n / 10)
a_range = some.tuples(a_chance, a_chance).map(lambda t: tuple(sorted(t)))


some_doubts = some.dictionaries(some.integers(0, 5), some.lists(a_set, min_size=1, max_size=2), max_size=4)


def standing(on, against):
    """Dung's grounded semantics, by labelling: in when every attack on it is broken, out when some attack stands."""
    label = {i: 'out' for i in range(6) if i not in on}
    while True:
        new = {i: ('in' if all(any(label.get(j) == 'out' for j in s) for s in against.get(i, ())) else
                   'out' if any(all(label.get(j) == 'in' for j in s) for s in against.get(i, ())) else None)
               for i in on if i not in label}
        new = {i: l for i, l in new.items() if l}
        if not new:
            return {i for i, l in label.items() if l == 'in'}
        label |= new


def by_hand(sets, clashes, chances, against):
    """Count every situation one by one. None if the clashes leave none."""
    good = total = 0
    for w in itertools.product([0, 1], repeat=len(chances)):
        p = 1
        for i, on in enumerate(w):
            p *= chances[i] if on else 1 - chances[i]
        on = standing({i for i, x in enumerate(w) if x}, against)
        if not any(c <= on for c in clashes):
            total += p
            good += p * any(s <= on for s in sets)
    return good / total if total > 1e-12 else None


@settings(max_examples=150, deadline=None)
@given(some.lists(a_set, max_size=4), some.lists(a_set, max_size=3), some.lists(a_range, min_size=6, max_size=6),
       some.lists(some.floats(0, 1), min_size=6, max_size=6), some_doubts)
def test_the_lowest_chance_is_the_lowest(sets, clashes, ranges, where, against):
    found = faith.lowest_chance(sets, clashes, ranges, against)
    ends = [by_hand(sets, clashes, e, against) for e in itertools.product(*ranges)]
    ends = [e for e in ends if e is not None]
    assert found is not None or not ends
    if ends:
        assert found == pytest.approx(min(ends), abs=1e-9)
        inside = by_hand(sets, clashes, [l + (h - l) * w for (l, h), w in zip(ranges, where)], against)
        assert inside is None or inside >= found - 1e-6


def test_a_clash_counts_when_it_is_reached_through_another_clash():
    clashes = [frozenset({0, 1}), frozenset({1, 2})]
    assert faith.lowest_chance([frozenset({0})], clashes, dict.fromkeys(range(3), (0.1, 0.1))) == pytest.approx(0.09 / 0.981)


def test_a_large_map_gets_the_answer_that_a_formula_gives():
    """Fifteen reasons for the point and fifteen against it, each a fact and a link, with nothing in common."""
    ranges = {i: (0.8, 0.95) if i % 2 else (0.1, 0.4) for i in range(60)}
    pairs = [frozenset({i, i + 1}) for i in range(0, 60, 2)]
    proving, opposing = pairs[:15], pairs[15:]
    clashes = [a | b for a in proving for b in opposing]
    least, most = 1 - (1 - 0.1 * 0.8) ** 15, 1 - (1 - 0.4 * 0.95) ** 15
    assert faith.lowest_chance(proving, clashes, ranges) == pytest.approx(least * (1 - most) / (1 - least * most), abs=1e-9)


@settings(max_examples=15, deadline=None)
@given(some.permutations(range(4)))
def test_the_order_of_the_store_does_not_change_the_answer(order):
    m = Machine(':memory:')
    arg = read_wet_road(m)['argument_id']
    c = [m.declare_commitment(f'c{i}', l, h, 'test')['commitment_id'] for i, (l, h) in enumerate([(80, 95), (90, 100), (60, 90), (30, 50)])]
    things = [('Rained', c[0]), ('(=> Rained Wet)', c[1]), ('(not Wet)', c[2]), ('(not Rained)', c[3])]
    for i in order:
        m.add_item('seen', f's{i}', f'thing {i}', exact_form=things[i][0], commitment_id=things[i][1])
    r = m.work_out(arg)
    assert r['faith'] == EXPECTED.setdefault('answer', r['faith'])
    assert sorted(x['kind'] for x in r['lines']) == EXPECTED.setdefault('lines', sorted(x['kind'] for x in r['lines']))


EXPECTED = {}


def test_rounding_never_claims_more_than_was_found():
    assert percent(.2045454, .9302325) == [20.4, 93.1] and percent(.72, 1.0) == [72, 100] and percent(0.0, 0.0) == [0, 0]


@pytest.mark.skipif(not shutil.which('agda'), reason='Agda is not installed')
@pytest.mark.parametrize('example', ['wet-road.json', 'wet-road-reversed.json'])
def test_agda_counts_the_same(machine, example):
    for _, r in load(machine, EXAMPLES / example):
        assert recount(r).startswith('Agda agrees')
        if r['faith'] != [0, 100]:
            assert recount({**r, 'faith': [r['faith'][0] + 5, 100]}).startswith('AGDA DISAGREES')


# ---- the controls: the AI app and the page work the same machine ----

def test_an_ai_app_can_read_and_work_out(machine):
    from mcp import Client
    from engine.joint import build

    async def app():
        async with Client(build(machine)) as c:
            async def call(tool, **given):
                r = await c.call_tool(tool, given)
                text = r.content[0].text
                return (r.is_error, text if r.is_error else json.loads(text))
            assert 'From effect to cause' in (await c.call_tool('reading_rules', {})).content[0].text
            _, text = await call('take_in', text='It rained. If it rained, the road is wet. So the road is wet.')
            reading = dict(text_id=text['text_id'], words=[{**w, 'places': 0} for w in WET], point='wet', statements=[
                {'key': 'rain', 'words': 'It rained', 'exact': 'Rained'}, {'key': 'wet', 'words': 'the road is wet', 'exact': 'Wet'},
                {'key': 'rule', 'words': 'If it rained, the road is wet', 'exact': '(=> Rained Wet)'}],
                steps=[{'reasons': ['rain', 'rule'], 'point': 'wet'}])
            bad, why = await call('record_reading', **{**reading, 'point': 'dry'})
            assert bad and "key 'dry'" in why
            _, read = await call('record_reading', **reading)
            assert read['remarks'] == []
            _, answer = await call('work_out', argument_id=read['argument_id'])
            assert answer['faith'] == [0, 100] and answer['in_words'].endswith('the rest, 100%, is open.')
            _, better = await call('correct_word', name='Wet', reading='this road is wet')
            assert len(better['changed']) == 2 and len((await call('look'))[1]['words']) == 2
    asyncio.run(app())
    assert {c['via'] for c in machine.store.all('SELECT via FROM changes')} == {'AI app'}


def test_the_page_answers_this_computer_only(machine):
    from engine import page
    load(machine, EXAMPLES / 'wet-road.json')
    threading.Thread(target=page.serve, args=(machine, 8799, False), daemon=True).start()

    def ask(path, body=None, **headers):
        r = urllib.request.Request(f'http://127.0.0.1:8799{path}', data=body and json.dumps(body).encode(), headers=headers)
        for _ in range(50):
            try:
                with urllib.request.urlopen(r, timeout=5) as f:
                    return f.status, f.read().decode()
            except urllib.error.HTTPError as e:
                return e.code, e.read().decode()
            except urllib.error.URLError:
                threading.Event().wait(.05)
        raise AssertionError('the page did not start')
    js = {'Content-Type': 'application/json'}
    assert ask('/')[0] == 200
    assert ask('/state', Host='elsewhere.example')[0] == 403
    assert ask('/do', {'do': 'work_out', 'argument_id': 1}, **{'Content-Type': 'text/plain'})[0] == 400
    assert ask('/do', {'do': '_add_words', 'words': []}, **js)[0] == 400
    assert json.loads(ask('/do', {'do': 'change_item', 'item_id': 5, 'used': False}, **js)[1]) == {'item_id': 5, 'used': 0}
    assert json.loads(ask('/do', {'do': 'work_out', 'argument_id': 1}, **js)[1])['faith'] == [72, 100]
    assert len(json.loads(ask('/state')[1])['maps']['1']) == 4


def test_a_saved_page_cannot_be_broken_out_of(machine, tmp_path):
    from engine import page
    machine.take_in(text='x</script><script>alert(1)</script>')
    page.save(machine, tmp_path / 'p.html')
    assert '</script><script>alert' not in (tmp_path / 'p.html').read_text(encoding='utf-8')


def test_a_file_is_taken_in(machine, tmp_path):
    (tmp_path / 'a.html').write_text('<h1>Road</h1><p>It rained.</p>', encoding='utf-8')
    assert 'It rained.' in machine.take_in(file=str(tmp_path / 'a.html'))['body']

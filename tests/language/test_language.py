"""Tests of the common language. Run: python -m pytest tests/language (needs only pytest)."""
import itertools
import pathlib
import random

import pytest

from language import merge as M
from language.form import Rejected, read, write
from language.lesson import partings
from language.passes import Pass, as_range, cases, learn
from language.__main__ import main

EXAMPLES = pathlib.Path(__file__).parents[2] / 'language' / 'examples'
Q = 'question q "?" asks z\nclaim z "Z."\n'


def near(answer, low, high):
    assert answer.low == pytest.approx(low, abs=1e-6) and answer.high == pytest.approx(high, abs=1e-6), answer


def federation(name, graphs=None):
    files = sorted((EXAMPLES / name).glob('*.txt'))
    g = M.merge(*(graphs or [read(f.read_text()) for f in files]))
    return M.answer(g, (EXAMPLES / name / 'reader-answers').read_text())


# ---------- the written form

@pytest.mark.parametrize('file', sorted(EXAMPLES.glob('*/*.txt')), ids=lambda f: f'{f.parent.name}/{f.stem}')
def test_nothing_is_lost_in_writing(file):
    g = read(file.read_text())
    assert read(write(g)) == g
    assert write(read(write(g))) == write(g)


def test_a_federation_with_everything_in_it_survives_writing():
    g = federation('wet-road')
    learn(g, 'wet', 10, 20, 'half seen')
    assert read(write(g)) == g


BASE = Q + 'agent ann\nclaim a "A."\nrule r: a so z\nann: a 80-95\nann: r 90-100\n'


@pytest.mark.parametrize('line, fault', [
    ('agent bob\nann: bob 80-90', 'cannot point at an agent'),
    ('a so z', 'cannot be read'),
    ('rule s: a so nowhere', 'not in the graph'),
    ('rule s: a so', 'cannot be read'),
    ('eve: a 10-20', 'not an agent'),
    ('declared: a 80-90', 'cannot point at a claim'),
    ('ann: z 90-80', 'not a range'),
    ('ann: a 10-20', 'already has a faith'),
    ('claim a "Something else."', 'already something else'),
    ('rule s: r so z', 'cannot take in a rule'),
    ('rule s: a so not ann on z', 'nobody holds'),
    ('source s "S."\nrule t: a same s', 'two different claims'),
    ('rule s: a so a', 'points back'),
])
def test_badly_formed_graphs_are_rejected(line, fault):
    with pytest.raises(Rejected, match=fault):
        read(BASE + line)


# ---------- the forward pass

def test_faith_runs_through_rules():
    near(Pass(read(BASE), who='ann').of('z'), .72, 1)


def test_a_circle_holds_nothing_up():
    g = read(Q + 'agent ann\nclaim a "A."\nrule r: a so z\nrule s: z so a\nann: r 95-100\nann: s 95-100')
    near(Pass(g, who='ann').of('z'), 0, 1)


def test_an_objection_sets_a_rule_aside_and_falls_with_its_own_objection():
    g = read(BASE + 'claim b "B."\nrule o: b so not r\nann: b 100-100\nann: o 100-100')
    near(Pass(g, who='ann').of('z'), 0, 1)
    near(Pass(g, who='ann').of('a'), .8, .95)                      # the reason itself is not doubted
    g = read(write(g) + 'claim c "C."\nrule p: c so not o\nann: c 100-100\nann: p 100-100')
    near(Pass(g, who='ann').of('z'), .72, 1)


def test_an_objection_can_hit_one_faith_only():
    g = read(BASE + 'claim b "B."\nrule o: b so not ann on a\nann: b 100-100\nann: o 100-100')
    near(Pass(g, who='ann').of('a'), 0, 1)


def test_exactly_one_answer_holds():
    g = read('question q "?" asks x, y\nclaim x "X."\nclaim y "Y."\nagent ann\nann: x 70-90')
    p = Pass(g, who='ann')
    near(p.of('x'), .7, .9)
    near(p.of('y'), .1, .3)


def test_agents_on_one_node_do_not_add_up_but_separate_sources_do():
    text = Q + 'agent ann\nagent bob\ndeclared: ann 99-100\ndeclared: bob 99-100\n'
    same = Pass(read(text + 'ann: z 80-100\nbob: z 80-100')).of('z').low
    apart = Pass(read(text + 'source s "S."\nsource t "T."\nrule r: s so z\nrule u: t so z\n'
                      'ann: s 80-100\nann: r 99-100\nbob: t 80-100\nbob: u 99-100')).of('z').low
    assert same < .8 + 1e-9 < .93 < apart


def test_a_source_counts_once_however_many_use_it():
    one = 'question q "?" asks z\nclaim z "Z."\nagent {0}\nsource s "The Daily News, 3 May"\nrule r: s so z\n{0}: s 80-95\n{0}: r 95-100'
    names = ['ann', 'bob', 'cat', 'dan', 'eve']
    many = Pass(M.merge(*(read(one.format(n)) for n in names))).of('z').low
    assert many < .8


def test_agents_who_stand_on_the_same_thing_fail_together():
    head = Q + 'source s "S."\nsource t "T."\nrule r: s so z\nrule u: t so z\nann: s 99-100\nann: r 99-100\nbob: t 99-100\nbob: u 99-100\n'
    free = read(head + 'agent ann\nagent bob\ndeclared: ann 80-100\ndeclared: bob 80-100')
    tied = read(head + 'source web "The same texts"\nagent ann from web\nagent bob from web\n'
                       'declared: web 80-100\ndeclared: ann 99-100\ndeclared: bob 99-100')
    assert Pass(tied).of('z').low < .82 < .92 < Pass(free).of('z').low


def by_hand(g):
    """One agent's answer by listing every draw and following the rules with plain sets: a second, separate way to the same number."""
    rules, held = g.rules, {x: (v[0] / 100, v[1] / 100) for (_, x), v in g.faith.items()}
    names = sorted(g.nodes)
    soft = [n for n in names if n in held]
    set_aside_able = {r.aim for r in rules.values() if r.sort == 'so not' and g.nodes[r.aim].role == 'rule'}

    def close(draw, aside):
        true = {n for n, v in draw.items() if v == 1}
        false = {n for n, v in draw.items() if v == -1}
        while True:
            size = len(true) + len(false)
            for n, r in rules.items():
                if n in aside:
                    continue
                into, against = (true, false) if r.sort == 'so' else (false, true)
                if r.aim in set_aside_able and r.sort == 'so not':
                    continue
                if n in true and set(r.reasons) <= true:
                    into.add(r.aim)
                if g.nodes[r.aim].role == 'claim' and r.aim in against:
                    for x in r.reasons:
                        if n in true and set(r.reasons) - {x} <= true:
                            false.add(x)
                    if set(r.reasons) <= true:
                        false.add(n)
            if len(true) + len(false) == size:
                break
        hit = {r.aim for n, r in rules.items() if r.sort == 'so not' and r.aim in set_aside_able
               and n in true and n not in aside and set(r.reasons) <= true}
        return true, false, hit

    total = {}
    whole = 0.
    for vals in itertools.product((1, 0, -1), repeat=len(soft)):
        p = 1.
        for n, v in zip(soft, vals):
            low, high = held[n]
            p *= {1: low, 0: high - low, -1: 1 - high}[v]
        if not p:
            continue
        draw_ = dict(zip(soft, vals))
        sure = close(draw_, set_aside_able)[2]
        while True:
            maybe = close(draw_, sure)[2]
            more = close(draw_, maybe)[2]
            if more == sure:
                break
            sure = more
        true, false, _ = close(draw_, maybe)
        if (true & false) - maybe:
            continue
        whole += p
        for n in names:
            t = total.setdefault(n, [0., 0.])
            t[0] += p * (n in true)
            t[1] += p * (n in false)
    return {n: (t / whole, 1 - f / whole) for n, (t, f) in total.items()}


def some_graph(rng, claims=4, rules=4, agent='ann', undercuts=True):
    names = ['z'] + [f'c{i}' for i in range(claims - 1)]
    lines = [Q, f'agent {agent}'] + [f'claim {n} "{n} of {agent}."' for n in names[1:]]
    faith = lambda: '{}-{}'.format(*sorted(rng.choices([0, 10, 30, 60, 80, 90, 100], k=2)))
    made, joined = [], set()      # the same step twice would count once, which listing every draw does not know
    for i in range(rules):
        reasons = rng.sample(names, rng.choice([1, 1, 2]))
        aims = [n for n in names if n not in reasons and (frozenset(reasons), n) not in joined]
        if not aims:
            continue
        if undercuts and made and rng.random() < .35:
            hit = rng.choice(made)
            if (frozenset(reasons), hit) in joined:
                continue
            joined.add((frozenset(reasons), hit))
            lines.append(f'rule r{i}: {" + ".join(reasons)} so not {hit}')
        else:
            aim = rng.choice(aims)
            joined.add((frozenset(reasons), aim))
            lines.append(f'rule r{i}: {" + ".join(reasons)} {rng.choice(["so", "so", "so not"])} {aim}')
        made.append(f'r{i}')
        lines.append(f'{agent}: r{i} {faith()}')
    lines += [f'{agent}: {n} {faith()}' for n in names if rng.random() < .7]
    return read('\n'.join(lines))


@pytest.mark.parametrize('seed', range(120))
def test_the_pass_agrees_with_listing_every_draw(seed):
    g = some_graph(random.Random(seed))
    try:
        want = by_hand(g)
    except ZeroDivisionError:
        want = None
    p = Pass(g, who='ann', focus=set(g.nodes) - {'ann'})
    for n in g.of('claim'):
        got = p.of(n)
        if not want:
            assert got is None
        else:
            near(got, *want[n])


@pytest.mark.parametrize('name', ['wet-road', 'law', 'options'])
def test_random_draws_come_close_to_the_exact_answer(name, monkeypatch):
    g = federation(name)
    exact = Pass(g)
    monkeypatch.setattr('language.diagram.LIMIT', 5)
    drawn, again = Pass(g), Pass(g)
    assert exact.give == 0 < drawn.give < .005
    for a in g.answers:
        x, y = exact.of(a), drawn.of(a)
        assert abs(x.low - y.low) < drawn.give and abs(x.high - y.high) < drawn.give
        assert y == again.of(a)


# ---------- merging

def test_each_graph_can_be_read_back_out():
    for name in ('wet-road', 'law', 'options'):
        g = federation(name)
        for f in (EXAMPLES / name).glob('*.txt'):
            alone = read(f.read_text())
            who = next(iter(alone.of('agent')))
            for a in alone.answers:
                x, y = Pass(alone, who=who).of(a), Pass(g, who=who).of(a)
                near(x, y.low, y.high)


def test_the_order_of_merging_makes_no_difference():
    for name in ('wet-road', 'options'):
        graphs = [read(f.read_text()) for f in (EXAMPLES / name).glob('*.txt')]
        seen = [federation(name, list(order)) for order in itertools.permutations(graphs)]
        for a in seen[0].answers:
            x, y = Pass(seen[0]).of(a), Pass(seen[1]).of(a)
            near(x, y.low, y.high)


def test_two_senses_of_one_word_stay_apart_even_if_the_reader_says_same():
    assert M.matches(federation('law')) == {}


def test_one_claim_in_two_wordings_becomes_one():
    assert set(M.matches(federation('wet-road'))) == {('ana.rain', 'bo.rain')}
    assert set(M.matches(federation('options'))) == {('claude.surprise', 'text.unforeseen')}


def test_a_place_alone_does_not_make_a_match():
    g = M.merge(*(read(Q + f'agent {a}\nclaim x "{t}"\nrule r: x so z\n{a}: x 80-90\n{a}: r 90-95')
                  for a, t in (('ann', 'It rained.'), ('bob', 'It never rained.'))))
    assert len(M.pairs_to_ask(g)) == 1
    M.answer(g, f'{M.ask(g)[0][:6]} clash')
    assert M.matches(g) == {}
    assert Pass(g).clash > .3


def test_b_stays_apart_when_its_two_partners_do_not_match():
    assert M.all_agree({('a', 'b'), ('b', 'c')}) == set()
    assert M.all_agree({('a', 'b'), ('b', 'c'), ('a', 'c'), ('d', 'e')}) == {('a', 'b'), ('b', 'c'), ('a', 'c'), ('d', 'e')}


def test_the_reader_is_not_told_who_wrote_what():
    g = federation('options', None)
    fresh = M.merge(*(read(f.read_text()) for f in (EXAMPLES / 'options').glob('*.txt')))
    for line in M.ask(fresh):
        assert 'claude' not in line and 'text.' not in line and '-1' not in line
    assert not M.pairs_to_ask(g)


def test_a_step_drawn_in_one_go_is_not_a_second_reason():
    one = Q + 'agent ann\nsource s "S."\nrule r: s so z\nann: s 100-100\nann: r 81-100'
    two = Q + 'agent bob\nsource s "S."\nclaim m "M."\nrule r: s so m\nrule t: m so z\nbob: s 100-100\nbob: r 90-100\nbob: t 90-100'
    both = M.merge(read(one), read(two))
    assert M.longer_paths(both, M.Groups(both, {})) == {'ann.r': ('bob.t', 'bob.r')}
    assert Pass(both).of('z').low <= .81


# ---------- the cut-off

@pytest.mark.parametrize('seed', range(40))
def test_skipping_never_moves_the_answer_out_of_the_shown_range(seed):
    rng = random.Random(seed)
    g = M.merge(some_graph(rng, 4, 3, 'ann'), some_graph(rng, 4, 3, 'bob'))
    full = Pass(g).of('z')
    for wider in (5, 20, 40):
        p = Pass(g, wider=wider)
        cut = p.of('z')
        assert p.slack <= wider / 100 + 1e-9
        if full:
            assert cut.low <= full.low + 1e-9 and cut.high >= full.high - 1e-9


def test_a_weak_branch_is_skipped():
    g = M.merge(read(BASE + 'claim b "B."\nclaim c "C."\nrule s: b so z\nrule t: c so b\nann: c 3-100\nann: s 90-100\nann: t 90-100'))
    p = Pass(g, wider=5)
    assert p.skipped and 'ann.c' not in p.here
    assert Pass(g).of('z').low - .06 < p.of('z').low <= Pass(g).of('z').low


# ---------- the backward pass

def test_a_range_is_a_record_of_cases():
    held, failed = cases(.8, .95)
    assert held + failed == pytest.approx(5.667, abs=.001)
    assert as_range(held, failed) == pytest.approx((.8, .95))
    assert cases(0, 1) == (0, 0)


def test_an_outcome_moves_the_weights_the_right_way():
    for result, moves in ((0, -1), (100, 1)):
        g = M.merge(read(BASE))
        before = Pass(g).weights('ann.r')['ann']
        told = learn(g, 'z', result, result)
        after = Pass(g).weights('ann.r')['ann']
        assert (after[0] - before[0]) * moves > 0
        assert sum(told['ann.r']) <= 1


def test_an_exception_takes_the_blame_off_the_rule():
    plain, roofed = M.merge(read(BASE)), M.merge(read(BASE + 'claim b "B."\nrule o: b so not r\nann: b 95-100\nann: o 95-100'))
    assert learn(roofed, 'z', 0, 0)['ann.r'][1] < learn(plain, 'z', 0, 0)['ann.r'][1] / 3


def test_cannot_tell_adds_nothing_and_half_certain_adds_less():
    g = M.merge(read(BASE))
    assert learn(g, 'z', 0, 100) == {}
    full, half = M.merge(read(BASE)), M.merge(read(BASE))
    a, b = learn(full, 'z', 0, 0)['ann.r'][1], learn(half, 'z', 0, 50)['ann.r'][1]
    assert 0 < b < a


def test_a_rule_used_on_a_new_case_keeps_what_it_learned():
    text = BASE + ('question p "Again?" asks z2\nclaim z2 "Z, another day."\nclaim a2 "A, another day."\n'
                   'rule r2 by r: a2 so z2\nann: a2 80-95')
    g = M.merge(read(text))
    before = Pass(g, focus={'z2'}).of('z2').low
    learn(g, 'z', 0, 0)
    assert Pass(g, focus={'z2'}).of('z2').low < before
    assert list(n for n in g.records if '.r' in n) == ['ann.r']


def test_an_outcome_is_taken_in_once():
    g = M.merge(read(BASE))
    learn(g, 'z', 0, 0)
    with pytest.raises(ValueError):
        learn(g, 'z', 0, 0)


@pytest.mark.parametrize('chance', [.1, .5, .7])
def test_an_agent_does_best_by_saying_what_they_believe(chance):
    def failed(said):
        out = 0.
        for result, p in ((100, chance), (0, 1 - chance)):
            g = M.merge(read(Q + f'agent ann\nann: z {said}-{said}'))
            out += p * learn(g, 'z', result, result).get('ann', (0, 0))[1]
        return out
    assert min(range(0, 101, 10), key=failed) == round(chance * 100)


# ---------- the lesson

def test_the_lesson_names_the_step_that_matters_most_first():
    g = federation('wet-road')
    now, parts = partings(g, 'ana', 'bo')
    assert parts[0].node == 'bo.shelter'
    assert parts[0].after['wet'].low < .25 < now['wet'].low
    near(now['wet'], .684, 1)


def test_nothing_to_learn_from_oneself():
    g = M.merge(read(BASE), read(BASE.replace('ann', 'bob')))
    M.answer(g, '\n'.join(f'{x[:6]} same' for x in M.ask(g)))
    assert partings(g, 'ann', 'bob')[1] == []


# ---------- the commands

def test_the_commands_run_from_graph_to_outcome(tmp_path, capsys):
    f = str(tmp_path / 'f.txt')
    files = [str(x) for x in sorted((EXAMPLES / 'wet-road').glob('*.txt'))]
    for args in (['check', files[0]], ['merge', f, *files], ['ask', f], ['answer', f, str(EXAMPLES / 'wet-road' / 'reader-answers')],
                 ['verdict', f], ['compare', f, 'ana', 'bo'], ['draw', f], ['outcome', f, 'wet', 'no']):
        assert main(args) == 0, args
    assert 'Is the road wet?' in capsys.readouterr().out
    assert main(['outcome', f, 'wet', 'no']) == 1


# ---------- graphs drawn by separate readers: see readers/README.md

READERS = pathlib.Path(__file__).parent / 'readers'


@pytest.mark.parametrize('part, same, one', [('part-1', 42, 28), ('part-2', 14, 14)])
def test_graphs_by_separate_readers_merge(part, same, one):
    g = M.merge(*(read(f.read_text()) for f in sorted((READERS / part).glob('*.txt'))))
    M.answer(g, (READERS / part / 'judge-answers').read_text())
    says = [n for n, r in g.of('rule').items() if r.sort == 'same' and g.faith[M.READER, n][1] > 50]
    assert (len(says), len(M.matches(g))) == (same, one)


def test_two_drifting_words_do_not_vouch_for_each_other():
    text = Q + 'agent {0}\nclaim law "This is a law."\nclaim order "There is order."\nclaim x "{1}"\nrule r: law so order\nrule s: x so law\n' \
               'claim y "{2}"\nrule t: order so y\n{0}: x 80-90\n{0}: r 90-95\n{0}: s 90-95\n{0}: t 90-95'
    g = M.merge(read(text.format('ann', 'A parliament voted.', 'Courts can punish.')),
                read(text.format('bob', 'Measurements agree.', 'Planets keep their paths.')))
    M.answer(g, '\n'.join(f'{x[:6]} ' + ('same' if x.count('law') == 2 or x.count('order') == 2 else 'neither') for x in M.ask(g)))
    assert M.matches(g) == {}


def test_an_agent_alone_needs_no_declared_weight():
    near(Pass(read(BASE)).of('z'), .72, 1)
    with pytest.raises(Rejected, match='must be declared'):
        read(BASE + 'agent bob')

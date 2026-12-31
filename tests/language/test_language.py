"""Tests of the common language. Run: python -m pytest tests/language (needs only pytest)."""
import itertools
import pathlib
import random
import re

import pytest

from language import join as J, merge as M, words as W
from language.form import Rejected, notes, read, write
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
                has = lambda x: x in (false if x in r.without else true)
                if n in true and all(map(has, r.reasons)):
                    into.add(r.aim)
                if r.tells:
                    if n in false and all(map(has, r.reasons)):
                        false.add(r.aim)
                    if r.aim in true:
                        for x in r.reasons:
                            if n in false and all(has(y) for y in r.reasons if y != x):
                                (true if x in r.without else false).add(x)
                        if all(map(has, r.reasons)):
                            true.add(n)
                if g.nodes[r.aim].role == 'claim' and r.aim in against:
                    for x in r.reasons:
                        if n in true and all(has(y) for y in r.reasons if y != x):
                            (true if x in r.without else false).add(x)
                    if all(map(has, r.reasons)):
                        false.add(n)
            if len(true) + len(false) == size:
                break
        hit = {r.aim for n, r in rules.items() if r.sort == 'so not' and r.aim in set_aside_able
               and n in true and n not in aside and all(x in (false if x in r.without else true) for x in r.reasons)}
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


def some_graph(rng, claims=4, rules=4, agent='ann', undercuts=True, denied=0.):
    names = ['z'] + [f'c{i}' for i in range(claims - 1)]
    lines = [Q, f'agent {agent}'] + [f'claim {n} "{n} of {agent}."' for n in names[1:]]
    faith = lambda: '{}-{}'.format(*sorted(rng.choices([0, 10, 30, 60, 80, 90, 100], k=2)))
    said = lambda n: 'not ' * (denied > 0 and rng.random() < denied) + n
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
            lines.append(f'rule r{i}: {" + ".join(map(said, reasons))} so not {hit}')
        else:
            aim = rng.choice(aims)
            joined.add((frozenset(reasons), aim))
            lines.append(f'rule r{i}: {" + ".join(map(said, reasons))} {rng.choice(["so", "so", "so not"] + ["tells"] * (denied > 0))} {aim}')
        made.append(f'r{i}')
        lines.append(f'{agent}: r{i} {faith()}')
    lines += [f'{agent}: {n} {faith()}' for n in names if rng.random() < .7]
    return read('\n'.join(lines))


@pytest.mark.parametrize('denied', [0, .4])
@pytest.mark.parametrize('seed', range(120))
def test_the_pass_agrees_with_listing_every_draw(seed, denied):
    g = some_graph(random.Random(seed), denied=denied)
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
    assert Pass(g).clash > .1


def disagreeing(n):
    """One agent who read n pairs of sources, each pair for and against one claim that bears on the answer."""
    lines = [Q, 'agent ann']
    for i in range(n):
        lines += [f'source y{i} "Yes {i}"', f'source n{i} "No {i}"', f'claim c{i} "C{i}."', f'rule a{i}: y{i} so c{i}', f'rule b{i}: n{i} so not c{i}',
                  f'rule r{i}: c{i} so z', *(f'ann: {x}{i} 70-95' for x in 'ynab'), f'ann: r{i} 40-80']
    return M.merge(read('\n'.join(lines)))


@pytest.mark.parametrize('n', [1, 3, 7])
def test_who_reports_sources_that_disagree_is_no_less_reliable_for_it(n):
    """Their own evidence first, then how far they count: a tenth goes to "I don't know", however much of what they read disagrees."""
    g = disagreeing(n)
    alone, merged = Pass(g, who='ann'), Pass(g)
    assert merged.clash > .9 * (1 - .8 ** n)
    a, m = alone.of('z'), merged.of('z')
    off = 2 * merged.give + 2 * alone.give + 1e-9
    assert abs(m.low - .9 * a.low) < off and abs(m.high - (1 - .9 * (1 - a.high))) < off


def test_agents_who_contradict_each_other_both_lose_by_it():
    g = M.merge(*(read(Q + f'agent {a}\n{a}: z {r}') for a, r in (('ann', '90-100'), ('bob', '0-10'))))
    del g.declared['word']
    both, one = .9 * .9, .9 * .1                                    # both count, or only this one; they look at one claim, so share its draw
    low = both * .5 + one * .9                                      # where both count, only the draws that suit both are left, half for either
    near(Pass(g).of('z'), low, 1 - low)


def test_what_rests_on_somebodys_word_alone_counts_for_less_in_every_chain_alike():
    g = M.merge(read(Q + 'agent ann\nclaim x "It rained."\nann: x 90-98'), read(Q + 'agent bob\nsource s "S"\nclaim y "It snowed."\nrule r: s so y\nbob: s 90-98\nbob: r 100-100'))
    near(Pass(g, focus=['ann.x']).of('ann.x'), .9 * .6 * .9, 1 - .9 * .6 * .02)
    near(Pass(g, focus=["bob.y"]).of("bob.y"), .9 * .9 * .99, 1)
    near(Pass(g, who='ann', focus=['ann.x']).of('ann.x'), .9, .98)  # alone, each is taken at their word
    assert read(write(g)) == g


def test_a_contradiction_costs_only_the_claims_it_is_about():
    """Ann says one thing nobody disputes, and she and Bob contradict each other on n others."""
    def undisputed(n):
        g = M.merge(*(read(Q + f'agent {a}\nsource s "{a}"\n' + (f'rule r: s so z\n{a}: s 90-95\n{a}: r 80-95\n' if a == 'ann' else f'{a}: s open\n') +
                           ''.join(f'claim c{i} "C{i}."\nrule q{i}: c{i} so z\n{a}: q{i} open\n{a}: c{i} {v}\n' for i in range(n))) for a, v in (('ann', '80-90'), ('bob', '80-90'))))
        M.answer(g, '\n'.join(f'{M.code(p)} clash' for p in M.pairs_to_ask(g) if p[0].split('.')[1] == p[1].split('.')[1] != 's'))
        return Pass(g)
    alone, torn = undisputed(0), undisputed(3)
    assert torn.clash > .3
    near(torn.of('z'), alone.of('z').low, torn.of('z').high)


def test_an_outcome_still_speaks_against_whoever_it_contradicts():
    g = M.merge(*(read(Q + f'agent {a}\n{a}: z {r}') for a, r in (('ann', '90-100'), ('bob', '0-10'))))
    g.outcomes['z'] = (100, 100, '')
    p = Pass(g)
    assert p.share(p.counts['ann']) > p.share(p.counts['bob']) + .05


def test_two_works_can_be_judged_to_be_the_same():
    g = M.merge(*(read(Q + f'agent {a}\nsource s "{t}"\nclaim c "It rained in May."\nrule r: s so c "" "it rained in May"\nrule q: c so z\n'
                       f'{a}: s 80-90\n{a}: r 90-95\n{a}: q 60-90')
                  for a, t in (('ann', 'Weather in May'), ('bob', 'The weather in May, 2nd printing'))))
    M.answer(g, '\n'.join(f'{M.code(p)} same' for p in M.pairs_to_ask(g)))
    assert ('ann.s', 'bob.s') in M.matches(g)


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
    assert learn(roofed, 'z', 0, 0)['ann.r'][1] < learn(plain, 'z', 0, 0)['ann.r'][1] / 2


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


def test_one_outcome_is_one_case_at_most_however_often_a_source_or_rule_was_used():
    g = M.merge(*(read(f.read_text()) for f in sorted((READERS / 'part-1').glob('*.txt'))))
    M.answer(g, (READERS / 'part-1' / 'judge-answers').read_text())
    told = learn(g, 'commit', 100, 100)
    assert max(map(sum, told.values())) <= 1 + 1e-9
    uses = ''.join(f'claim c{i} "C{i}."\nrule r{i} by usual: s so c{i}\nrule t{i}: c{i} so z\nann: t{i} 99-100\n' for i in range(3))
    g = M.merge(read(Q + 'claim u "U."\nclaim v "V."\nsource s "S."\nagent ann\nrule usual: u so v\nann: usual 50-60\nann: s 90-95\n' + uses))
    told = learn(g, 'z', 0, 0)
    assert .5 < sum(told['ann.usual']) <= 1 and sum(told['ann.s']) <= 1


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
                 ['words', f], ['verdict', f], ['compare', f, 'ana', 'bo'], ['draw', f], ['outcome', f, 'wet', 'no']):
        assert main(args) == 0, args
    assert 'Is the road wet?' in capsys.readouterr().out
    assert main(['outcome', f, 'wet', 'no']) == 1


# ---------- graphs drawn by separate readers: see readers/README.md

READERS = pathlib.Path(__file__).parent / 'readers'


@pytest.mark.parametrize('part, same, one', [('part-1', 42, 36), ('part-2', 14, 14), ('part-4/old-guide', 14, 14), ('part-4/new-guide', 78, 78),
                                              ('mill/old-guide', 6, 6), ('mill/new-guide', 21, 21)])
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


# ---------- there and back: see readers/README.md

def shape(g):
    """A graph without its names: what is claimed, what is joined to what, and how firmly."""
    said = lambda n: W.plain(g.nodes[n].text).rstrip('.') if g.nodes[n].role != 'rule' else step(n)
    step = lambda n: (tuple(sorted((said(x), x in g.nodes[n].without) for x in g.nodes[n].reasons)), g.nodes[n].sort,
                      g.nodes[n].tells, said(g.nodes[n].aim))
    return ({(said(n), x.must) for n, x in g.of('claim').items()}, {step(n) for n in g.rules},
            {(said(n), *v[:2]) for (_, n), v in g.faith.items()})


@pytest.mark.parametrize('name, faiths_lost', [('part-4', 1), ('mill', 0)])
def test_a_reader_drew_the_same_graph_from_the_telling(name, faiths_lost):
    first, again = (shape(read((READERS / 'there-and-back' / f'{name}-{x}.txt').read_text())) for x in ('first', 'again'))
    assert first[:2] == again[:2]
    assert again[2] <= first[2] and len(first[2] - again[2]) == faiths_lost


RICH = Q + '''must keep "Promises must be kept." "one must keep one's word"
claim a "A."
claim b "B."
claim c "C."
source s "S, 1900"
agent ann
rule hear: s so a "" "a is the case"
rule keeps: a + not b so z "Together."
rule stop: c so not keeps
rule back: b so not stop
rule should: a so keep
rule often: a tells c
rule more by often: b tells c
rule doubt: c so not s
ann: s 90-98
ann: hear 80-95
ann: keeps 90-98 "as I see it"
ann: stop 10-40
ann: back 70-90
ann: should 60-90
ann: often 30-32
ann: b open
'''


def test_the_telling_holds_everything_in_the_graph():
    g = read(RICH)
    told = W.tell(g, 'ann')
    for x in g.nodes.values():
        assert x.text in told and x.words in told
    for low, high, why in g.faith.values():
        assert why in told and ((low, high) == (0, 100) or f'{low:g} to {high:g} of 100' in told)
    for line in ('does not hold', 'Left open', 'What should be', 'one more use of', 'tells how often', 'does not count if'):
        assert line in told or line == 'does not hold' and 'not holding' in told
    labels = re.findall(r'^   - (\w+)\.', told, re.M)
    assert len(labels) == len(set(labels)) == len(g.rules)


def test_the_trace_finds_what_was_left_out_or_made_up():
    g = read(Q + 'claim a "It rained." "It rained"\nclaim b "It snowed." "It snowed"\nclaim c "C."\nagent ann\n'
                 'rule r: a so z "Unsaid: wet"\nrule s: a so b\nrule t: a so c "Unsaid: no"')
    lost, bare, bridge, left = W.trace(g, '**It rained**, all day. The *cat* stayed indoors all morning.')[0].values()
    assert [len(lost), len(bare), bridge] == [1, 2, ['t']]
    assert left == ['the cat stayed indoors all morning.']


# ---------- forms added so that more of a text can be written

def test_what_should_be_never_becomes_one_with_what_is():
    g = M.merge(read(BASE), read(BASE.replace('ann', 'bob').replace('claim a', 'must a')))
    assert M.pairs_to_ask(g) == []
    with pytest.raises(Rejected, match='never the same'):
        read(BASE + 'must m "A."\nrule t: a same m')
    with pytest.raises(Rejected, match='settle'):
        read(BASE + 'must m "M."\noutcome: m yes')
    assert notes(read(BASE + 'must m "M."\nrule t: a so m')) and not notes(read(BASE))


def test_the_more_the_more_runs_both_ways():
    text = 'question q "?" asks z\nclaim z "Z."\nclaim a "A."\nagent ann\nrule up: a so z\nrule down by up: not a so not z\nann: up 90-100\nann: a {}'
    near(Pass(read(text.format('100-100')), who='ann').of('z'), .9, 1)
    near(Pass(read(text.format('0-0')), who='ann').of('z'), 0, .1)


def test_open_is_no_idea():
    g = read(BASE.replace('80-95', 'open'))
    assert g.faith['ann', 'a'][:2] == (0, 100) and 'ann: a open' in write(g)
    near(Pass(g, who='ann').of('z'), 0, 1)


def test_a_rule_that_tells_how_often_learns_in_both_directions():
    text = Q + 'claim u "U."\nclaim v "V."\nclaim s "S."\nagent ann\nrule usual: u {0} v\nrule r by usual: s {0} z\nann: s 100-100\nann: usual open\nrecord: usual 5 held 95 failed'
    assert Pass(read(text.format('tells')), who='ann').of('z').high == 1       # at Ann's word, without the record
    assert Pass(read(text.format('tells'))).of('z').high < .07 < .9 < Pass(read(text.format('so'))).of('z').high
    certain = text.format('tells').split('record')[0]
    held, failed = learn(M.merge(read(certain)), 'z', 0, 0)['ann.usual']
    assert held == 0 and failed > .5


def test_a_claim_read_in_the_same_passage_is_held_in_place_by_it():
    text = Q + 'agent {0}\nsource s "{1}"\nclaim a "The {2} is tired."\nclaim b "It is late."\nrule r: s so a "" "the old {3} fell asleep"\nrule t: s so b "" "it was late by then"\n{0}: s 90-95\n{0}: r 90-95\n{0}: t 90-95'

    def matched(*other):
        g = M.merge(read(text.format('ann', 'The book', 'man', 'man')), read(text.format('bob', *other)))
        M.answer(g, '\n'.join(f'{x[:6]} ' + ('same' if x.count('tired') == 2 else 'neither') for x in M.ask(g)))
        return len(M.matches(g))
    assert matched('The book', 'fellow', 'man') == 1
    assert matched('Another book', 'fellow', 'man') == 0
    assert matched('The book', 'dog', 'dog lay down at once') == 0


# ---------- two chains into one

def library():
    folder = EXAMPLES / 'library'
    g = M.merge(*(read((folder / f'{a}.txt').read_text()) for a in ('ana', 'bo')))
    return g, (folder / 'steps').read_text()


def test_chains_on_different_questions_meet_only_through_the_steps_between_them():
    g, steps = library()
    before = Pass(g).of('open')
    without_bo = M.merge(read((EXAMPLES / 'library' / 'ana.txt').read_text()))
    near(Pass(without_bo).of('open'), before.low, before.high)
    p = Pass(J.take(g, steps))
    assert p.share(p.aside['ana.time']) > .25                       # Ana's weak step is held back by what Bo found
    assert p.of('ana.more').low > .5 and p.of('bo.families').low > .6      # and each chain backs a claim of the other


def test_the_reader_of_chains_is_not_told_who_wrote_what_or_how_sure_they_are():
    g, steps = library()
    seen = J.listing(g)
    assert not re.search(r'\bana\b|\bbo\b|Ana|\d-\d|twelve town', seen)
    assert J.listing(J.take(g, steps)) == seen                      # the numbers stay when steps are added


@pytest.mark.parametrize('line, fault', [('6 so 99', 'no 99 here'), ('6 same 4', 'cannot be read'), ('6 so 4 90-70', 'not a range'), ('4 so 4', 'points back')])
def test_steps_that_do_not_fit_are_rejected(line, fault):
    with pytest.raises(Rejected, match=fault):
        J.take(library()[0], line)


def test_a_step_between_chains_can_be_spoken_against_too():
    g = J.take(library()[0], '7 so 4 80-90\n8 so not j1 60-90')
    J.take(g, '3 so 7 50-70')
    assert g.nodes['reader.j2'].aim == 'reader.j1' and g.nodes['reader.j3'].aim == 'bo.families'
    assert read(write(g)) == g


def test_one_chain_is_told_with_the_strong_parts_of_both_and_what_holds_the_weak_ones_back():
    g, steps = library()
    J.take(g, steps)
    told = J.together(g, 'sunday')
    for text in (n.text.rstrip('.') for x, n in g.of('claim').items() if x != 'fuller'):
        assert text in told
    weak = told.index('Who has time comes')
    assert told[weak:].split('\n')[1].strip().startswith('- Not where this holds: "Most Sunday visitors')
    assert 'gave way' not in told
    g = J.take(library()[0], '6 so not 4a 100-100')
    lost = J.together(g, 'sunday').split('What gave way')[1]
    assert 'The step from "Most people have time on Sundays"' in lost and 'used to come on another day' in lost
    assert J.together(g, 'sunday', down=0).count('**') == 2         # only the answer has a point of its own


def test_claims_that_follow_from_each_other_are_told_as_one():
    g = J.take(library()[0], '3 so 7\n7 so 3\n7 so 4')
    assert 'Also put as: "Families came on Sundays' in J.together(g, 'sunday') or 'Also put as: "Most people have time' in J.together(g, 'sunday')


def test_the_lesson_takes_the_steps_between_the_chains_along():
    g, steps = library()
    assert partings(g, 'ana', 'bo')[1] == []                         # they share nothing, so nothing could be learned
    J.take(g, steps)
    _, parted = partings(g, 'ana', 'bo')
    worst = min((p for p in parted if p.kind == 'step'), key=lambda p: p.after['open'].low)
    assert g.nodes[worst.node].aim == 'ana.time'


def test_the_commands_join_two_chains(tmp_path, capsys):
    f, folder = str(tmp_path / 'lib.txt'), EXAMPLES / 'library'
    assert main(['merge', f, str(folder / 'ana.txt'), str(folder / 'bo.txt')]) == 0
    assert main(['align', f]) == 0 and main(['join', f, str(folder / 'steps')]) == 0 and main(['together', f, '--down', '1']) == 0
    assert '5 steps now join the chains' in capsys.readouterr().out


def test_the_reader_can_say_what_only_shows_together_and_what_is_wrong_with_a_step():
    g = J.take(library()[0], 'claim n1 "Sundays are worth it for the families, not for the rest."\nclaim n2 80-90 "Having time is not coming."\n'
                             '7 + 6 so n1 70-90\nn1 so not 1 60-80\nn2 so not 4a 80-95')
    told = J.together(g, 'sunday')
    assert told.index('The answers, the firmest first') < told.index('What else only shows when') < told.index('2. Sundays are worth it for the families')
    assert 'Together it is set aside in ' in told and '- Against it: "Having time is not coming" (both together' in told
    assert J.listing(g) == J.listing(library()[0])
    assert read(write(g)) == g
    J.take(g, '3 so n1 50-60')                                      # and can go on later
    assert g.nodes['reader.j4'].aim == 'reader.n1'


@pytest.mark.parametrize('lines, fault', [
    ('claim n1 "Out of nowhere."', 'needs a step that leads to it'),
    ('claim n1 "A."\nclaim n2 "B."\nn1 so n2\nn2 so n1', 'needs a step that leads to it'),
    ('claim n1 80-90 "A fact of the reader."\nn1 so 4', 'may only say what is wrong with a step'),
    ('claim n1 80-90 "A fact of the reader."\nn1 so not 4', 'may only say what is wrong with a step'),
    ('claim n1 "A."\n7 so n1\nclaim n1 "B."', 'already a claim')])
def test_the_reader_brings_in_nothing_of_their_own(lines, fault):
    with pytest.raises(Rejected, match=fault):
        J.take(library()[0], lines)


def test_nearly_the_same_is_not_told_as_the_same():
    for low, one in ((70, False), (90, True)):
        g = J.take(library()[0], f'3 so 7 {low}-100\n7 so 3 {low}-100\n7 so 4 90-100')
        assert ('Also put as' in J.together(g, 'sunday')) == one


def test_what_holds_up_but_leads_nowhere_is_not_lost():
    g, _ = library()
    assert '6. Most Sunday visitors used to come on another day before *' in J.listing(g)
    assert 'leads to nothing yet\n\n- Most of the libraries paid' in J.together(g, 'sunday')


def test_an_answer_put_right_takes_over_what_speaks_for_it():
    g = M.merge(*(read('question q "?" asks yes, no\nclaim yes "Yes, and only then."\nclaim no "No."\n' + t) for t in (
        'agent ann\nsource s "S"\nclaim x "X."\nrule r: s so x\nrule t: x so yes\nann: s 90-95\nann: r 95-100\nann: t 80-95',
        'agent bob\nsource u "U"\nclaim y "Y."\nrule r: u so y\nrule t: y so not no\nbob: u 90-95\nbob: r 95-100\nbob: t 80-95')))
    x, y = (J.labels(g)[0][n] for n in ('ann.x', 'bob.y'))
    before = Pass(g)
    J.take(g, f'claim n1 "Yes."\nn1 instead of 1 100-100 "It shows no more"\nclaim n2 90-100 "Beside the question."\nn2 so not 1a 40-60')
    p = Pass(g)
    assert g.questions['q'][1] == ('yes', 'no', 'reader.n1')
    assert before.of('yes').low > .8 and p.of('yes').low < .1       # not even by ruling out the other answer
    assert .3 < p.of('reader.n1').low < before.of('yes').low        # and what speaks against the step still does
    assert J.labels(g)[0][ 'ann.x'] == x and read(write(g)) == g
    told = J.together(g, 'q')
    assert told.index('- ') and told.split('firmest first:')[1].strip().startswith('1. Yes. ') and 'which is all it shows. It shows no more. [' in told
    more = read('question q "?" asks yes, no\nclaim yes "Yes, and only then."\nclaim no "No."\nagent cid\ncid: no 10-20')
    assert M.merge(g, more).questions['q'][1] == M.merge(more, g).questions['q'][1] == ('yes', 'no', 'reader.n1')


@pytest.mark.parametrize('lines', ['n1 instead of 4', 'claim n1 80-90 "A."\nn1 instead of 4', 'claim n1 "A."\nn1 instead of 4a', 'claim n1 "A."\nn1 instead of 99'])
def test_only_a_new_claim_takes_the_place_of_a_claim(lines):
    with pytest.raises(Rejected, match='instead of'):
        J.take(library()[0], lines)


def test_one_line_can_speak_against_several_steps():
    g = J.take(library()[0], 'claim n1 80-90 "Beside the question."\nn1 so not 1a, 4a\n8 so not j1 60-70')
    assert [g.nodes[n].aim for n in ('reader.j1', 'reader.j1-b', 'reader.j2', 'reader.j2-b-all')] == ['ana.worth', 'ana.time', 'reader.j1', 'reader.j1-b']

"""The recorded runs of tests/nuances, put into the engine again and scored. A change to the engine that no longer
follows a nuance it used to follow shows up here."""
import importlib.util
import json
from pathlib import Path

import pytest

from engine.machine import Machine

NUANCES = Path(__file__).parents[1] / 'nuances'
spec = importlib.util.spec_from_file_location('score_nuances', NUANCES / 'score.py')
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)
RUNS = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((NUANCES / 'runs').glob('*.json'))}


@pytest.mark.parametrize('name', [n for n, r in RUNS.items() if 'calls' in r['steps'][0]])
def test_a_recorded_run_still_gives_the_same_answers(name):
    again = score.replay(RUNS[name])
    for then, now in zip(RUNS[name]['steps'], again['steps'], strict=True):
        assert now['faith'] == then['faith'] or not then['faith']       # an answer where there was none is no loss


def test_the_score_sees_what_it_should():
    run = {'ladder': 'wet-road', 'steps': [{'faith': f} for f in (
        [64, 100], [76, 100], [80, 100], [80, 100], [4, 100], [40, 100], [90, 100], [30, 98], [88, 100], [88, 99], [87, 99], [40, 99], [40, 99])]}
    run['steps'][6]['by_hand'] = ['switched off item 6']
    assert score.score(run) == [[], [], [], [], ['won back only 47%'], ['by hand'], [], [], ['high went down, expected same'], [], [],
                                ['nothing moved']]


# Every type of remark, put in the way engine/reading.md says, against one small argument: "It rained. If it rained, the
# road is wet. So the road is wet." Item 1 is the link, item 2 the rain. PART marks what counts only in part.
PART = object()
TYPES = {
    'for': (['Sprayed', '(=> Sprayed Wet)'], 'up', 'same'),
    'against': (['(not Wet)'], 'down', 'down'),
    'backs': (['Rained'], 'up', 'same'),
    'denies': (['(not Rained)'], 'down', 'same'),
    'switches on': (['OpenSky', '(=> OpenSky (=> Rained Wet))'], 'up', 'same'),
    'switches off': (['Roofed', '(=> Roofed (not Item1))'], 'down', 'same'),
    'more': (['Poured', '(=> Poured (=> Rained Wet))'], 'up', 'same'),
    'less': (['Drizzled', ('(=> Drizzled (not Item1))', PART)], 'down', 'same'),
    'turns round': (['Swept', '(=> Swept (and (not Item1) (=> Rained (not Wet))))'], 'down', 'down'),
    'ranks': (['Rained', 'Dusty', ('(=> Dusty (not Item1))', PART), '(=> Rained (not Item5))'], 'up', 'same'),
    'rival': (['Sprayed', '(=> Sprayed (not Item1))'], 'down', 'same'),
    'takes back': (['(not Item2)', '(not Item3)'], 'up', 'same'),
    'in part': (['PartDry', ('(=> PartDry (not Wet))', PART)], 'down', 'down'),
    'no longer': (['DriedSince', '(=> DriedSince (not Item1))'], 'down', 'same'),
    'no bearing': (['Tuesday'], 'same', 'same'),
    'again': (['Rained', 'Rained'], 'same', 'same'),
}


def test_every_type_has_a_case():
    assert list(TYPES) == [t['id'] for t in score.LADDERS['types']]
    assert {f['type'] for l in score.LADDERS['ladders'] for f in l['factors']} == set(TYPES)


@pytest.mark.parametrize('kind', TYPES)
def test_the_engine_can_follow_every_type(kind):
    m, (forms, low, high) = Machine(':memory:'), TYPES[kind]
    m.declare_commitment('the writer', 80, 95, 'test', covers='writer')
    part = m.declare_commitment('what counts only in part', 20, 50, 'test')['commitment_id']
    text = m.take_in(text='If it rained, the road is wet. It rained. So the road is wet.')['text_id']
    arg = m.record_reading(text, point='wet', steps=[{'reasons': ['rule', 'rain'], 'point': 'wet'}],
                           words=[{'name': 'Rained', 'kind': 'claim', 'reading': 'it rained'}, {'name': 'Wet', 'kind': 'claim', 'reading': 'the road is wet'}],
                           statements=[{'key': 'rule', 'words': 'If it rained, the road is wet', 'exact': '(=> Rained Wet)'},
                                       {'key': 'rain', 'words': 'It rained', 'exact': 'Rained'}, {'key': 'wet', 'words': 'the road is wet', 'exact': 'Wet'}])['argument_id']
    known, answers = {'Rained', 'Wet'}, [m.work_out(arg)['faith']]
    for form in forms:
        form, in_part = form if isinstance(form, tuple) else (form, False)
        new = [] if form in known or '(' in form else [{'name': form, 'kind': 'claim', 'reading': form}]
        m.add_item('commitment' if in_part else 'writer', 'the user', form, form, new_words=new, commitment_id=part if in_part else None)
        known.add(form)
        answers.append(m.work_out(arg)['faith'])
    # What changed since before the remark: some types need something else to be said first.
    before = answers[{'ranks': -2, 'takes back': -2, 'again': -2}.get(kind, 0)]
    assert [score.went(b, a) for b, a in zip(before, answers[-1])] == [low, high]

"""The recorded runs of tests/nuances, put into the engine again and scored. A change to the engine that no longer
follows a nuance it used to follow shows up here."""
import importlib.util
import json
from pathlib import Path

import pytest

NUANCES = Path(__file__).parents[1] / 'nuances'
spec = importlib.util.spec_from_file_location('score_nuances', NUANCES / 'score.py')
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)
RUNS = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((NUANCES / 'runs').glob('*.json'))}


@pytest.mark.parametrize('name', [n for n, r in RUNS.items() if 'calls' in r['steps'][0]])
def test_a_recorded_run_still_gives_the_same_answers(name):
    again = score.replay(RUNS[name])
    assert [s['faith'] for s in again['steps']] == [s['faith'] for s in RUNS[name]['steps']]


def test_the_score_sees_what_it_should():
    run = {'ladder': 'wet-road', 'steps': [{'faith': f} for f in (
        [64, 100], [76, 100], [80, 100], [80, 100], [4, 100], [40, 100], [90, 100], [30, 98], [88, 100], [88, 99], [87, 99], [40, 99], [40, 99])]}
    run['steps'][6]['by_hand'] = ['switched off item 6']
    assert score.score(run) == [[], [], [], [], ['won back only 47%'], ['by hand'], [], [], ['high went down, expected same'], [], [],
                                ['nothing moved']]

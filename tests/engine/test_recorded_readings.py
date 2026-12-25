"""The recorded readings of tests/readings, read into the engine again and scored. A change to the engine that breaks
a reading that was right shows up here."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / 'readings'))
import score                                                # noqa: E402

# What the readers got wrong, by the answers in cases.json. Everything else was right.
WRONG = {
    'round1-reader1': {'shop': ['against']}, 'round1-reader2': {'shop': ['against']}, 'round1-reader3': {'shop': ['against']},
    'round2-reader1': {'shop': ['answered'], 'ferry': ['answered']}, 'round2-reader2': {'shop': ['answered'], 'ferry': ['answered']},
    'round3-reader1': {},
}


def test_the_recorded_readings_score_as_before():
    found = {}
    for path in sorted((Path(score.__file__).parent / 'recorded').glob('*.json')):
        machine = score.open_readings(path)
        results = {c['id']: score.score(machine, c) for c in score.CASES}
        found[path.stem] = {k: score.failed(r) for k, r in results.items() if r and score.failed(r)}
    assert found == WRONG

"""Chooses the questions, by a fixed draw and without looking at any outcome. Run once, before anything is drawn.

    python tests/language/outcomes/choose.py PATH-TO-forecastbench-datasets

Writes questions.json. Outcomes are not in it: score.py adds them from the same collection, later.
"""
import datetime as dt
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
MARKETS = 'kalshi', 'polymarket', 'metaculus'
# code -> (question set, last day on which an outcome counts, markets at most, others at most of each kind).
# An outcome counts only if it was known before the next round began. "p" is for practice and never scored.
ROUNDS = {'p': ('2026-10-11', '2026-10-24', 5, 2), 'a': ('2026-11-08', '2026-11-21', 16, 5),
          'b': ('2026-11-22', '2026-12-05', 16, 5), 'c': ('2026-12-06', '2026-12-19', 16, 5),
          'd': ('2026-12-20', '2026-12-28', 16, 5), 'e': ('2026-12-20', '2027-01-10', 12, 0)}
OPEN_FROM = {'e': '2026-12-31'}     # round e: due to close after 2026-12-30, when it was chosen
SETTLED = {'e01'}                   # found settled early, on 2026-12-28, so it is left out. How it came out was not looked at
SAME = r'Spanish general election|Johannesburg|ceasefire|crude|Ethereum|Solana|XRP|Israeli government'


def kind(q):
    if q['source'] == 'serpapi':
        return 'flight' if q['id'].startswith('flight') else 'price' if 'price' in q['id'] else 'other search'
    return 'market' if q['source'] in MARKETS else {'acled': 'unrest', 'fred': 'economy', 'dbnomics': 'europe',
                                                    'yfinance': 'shares'}[q['source']]


def event(q):
    """What several questions hang on together. At most two of one event are taken."""
    if q['source'] == 'kalshi':
        return q['id'].rsplit('-', 1)[0]
    m = re.search(SAME, q['question'])
    return m[0] if m else q['id']


def choose(folder, code):
    day, last, most_markets, most = ROUNDS[code]
    due = dt.date.fromisoformat(day)
    qs = json.loads((folder / f'datasets/question_sets/{day}-llm.json').read_text())['questions']
    qs = sorted((q for q in qs if isinstance(q['id'], str)), key=lambda q: (q['source'], q['id']))
    draw = random.Random(f'rationality {code}')
    draw.shuffle(qs)
    out, taken, events = [], {}, {}
    for q in qs:
        k = kind(q)
        if k == 'market':
            end = q['market_info_close_datetime'][:10]
            if not max(day, OPEN_FROM.get(code, day)) <= end <= last or end == day or q['freeze_datetime_value'] in (None, 'N/A') or not .05 <= float(q['freeze_datetime_value']) <= .95:
                continue
            if events.get(event(q), 0) == 2:
                continue
        else:
            end = str(due + dt.timedelta(days=7))
            if k == 'unrest' and code == 'd':           # these counts are not published yet
                continue
        if taken.get(k, 0) == (most_markets if k == 'market' else most):
            continue
        taken[k] = taken.get(k, 0) + 1
        events[event(q)] = events.get(event(q), 0) + 1
        text = q['question'].replace('{resolution_date}', end).replace('{forecast_due_date}', day)
        row = {'kind': k, 'event': event(q), 'source': q['source'], 'id': q['id'], 'today': day, 'known_by': end, 'question': text,
               'rules': (q['market_info_resolution_criteria'] if k == 'market' else q['resolution_criteria'])[:1800],
               'background': '' if q['background'] in (None, 'N/A') else q['background'][:1200], 'as_of': q['freeze_datetime'][:10],
               'value': q['freeze_datetime_value'], 'value_means': q['freeze_datetime_value_explanation']}
        out.append(row)
    out.sort(key=lambda r: (r['kind'] != 'market', r['kind'], r['id']))
    return [{'code': f'{code}{i:02}', **r} for i, r in enumerate(out, 1)]


if __name__ == '__main__':
    rows = [r for c in ROUNDS for r in choose(Path(sys.argv[1]), c) if r['code'] not in SETTLED]
    (HERE / 'questions.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n')
    print(len(rows), 'questions')

"""Prepares a folder for one AI reader: its questions, the guide, and the general rules.

    python tests/language/outcomes/packet.py FOLDER draw|direct CODE...
    python tests/language/outcomes/packet.py FOLDER check         says whether the chains in it are well formed
"""
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

QUESTIONS = {q['code']: q for q in json.loads((HERE / 'questions.json').read_text(encoding='utf-8'))}


def shown(q):
    """A question as a reader sees it. The price of a market is kept back, so that the readers think for themselves."""
    out = [f"## {q['code']}", f"**Today:** {q['today']}. **The outcome counts as of:** {q['known_by']}.", q['question'].split('\n\ne.g.')[0]]
    out += [f"**How it is settled:** {q['rules']}"]
    if q['background']:
        out += [f"**Background:** {q['background'].strip()}"]
    if q['kind'] != 'market':
        out += [f"**Last known value ({q['as_of']}):** {q['value']}. {q['value_means']}"]
    return '\n\n'.join(out)


def whole(code, folder=HERE):
    """One question with its chain, as a graph in the language."""
    text = QUESTIONS[code]['question'].split('\n')[0].replace('"', "'")
    head = f'question q "{text}" asks yes\nclaim yes "The answer to this question is yes."\nagent claude "Claude Opus 5.6, an AI model"\n'
    return head + (HERE / 'rules.txt').read_text(encoding='utf-8') + (Path(folder) / f'chains/{code}.txt').read_text(encoding='utf-8')


def prepare(folder, job, codes):
    folder = Path(folder)
    (folder / 'chains').mkdir(parents=True, exist_ok=True)
    (folder / 'questions.md').write_text('\n\n'.join(shown(QUESTIONS[c]) for c in codes) + '\n', encoding='utf-8')
    if job == 'draw':
        readme = (ROOT / 'language/README.md').read_text(encoding='utf-8')
        readme = re.search(r'## What it looks like.*?(?=## Running it)', readme, re.S)[0]
        guide = (ROOT / 'language/reading.md').read_text(encoding='utf-8').split('## Comparing pairs')[0]
        (folder / 'language.md').write_text(readme + guide, encoding='utf-8')
        shutil.copy(HERE / 'drawing.md', folder / 'drawing.md')
        shutil.copy(HERE / 'rules.txt', folder / 'rules.txt')


def check(folder):
    from language.form import Rejected, read
    good = True
    for f in sorted((Path(folder) / 'chains').glob('*.txt')):
        try:
            g = read(whole(f.stem, folder))
            loose = [n for n, r in g.rules.items() if not any(x in (n, r.by) for _, x in g.faith)]
            bare = [n for n, x in g.nodes.items() if x.role in ('claim', 'source') and n != 'yes' and not n.startswith('g_')
                    and ('claude', n) not in g.faith and not any(r.aim == n for r in g.rules.values())]
            faults = [f'no faith in rule {n}' for n in loose] + [f'nothing holds up {n}' for n in bare]
        except Rejected as e:
            faults = e.faults
        good &= not faults
        print(f'{f.stem}: ' + ('; '.join(faults) or 'fine'))
    return good


if __name__ == '__main__':
    if sys.argv[2] == 'check':
        sys.exit(not check(sys.argv[1]))
    prepare(sys.argv[1], sys.argv[2], sys.argv[3:])

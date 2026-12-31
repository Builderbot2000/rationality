"""Tests of the Sampling Engine, with made-up sources and no network. Run: python -m pytest tests/sampling (needs only pytest)."""
import pathlib
import re

import pytest

from language import diagram as D
from language.form import read
from language.passes import Pass
from sampling import follow as F, keep as K
from sampling.__main__ import main
from sampling.run import Run, finish

FILLER = ' Nothing else in this made-up text matters, and it is here only to make the page long enough to be taken for a page.' * 2
STUDY = 'The bridge was measured in May. “It moved by 12 millimetres – twice the usual amount”, the engineers wrote. We could not say why.' + FILLER
NEWS = 'Town news. The bridge is safe, said the mayor on Monday. The engineers wrote "Bridge study of May, a long report", as we reported.' + FILLER


@pytest.fixture
def run(tmp_path):
    """A yes or no question, two agents, two sources handed in."""
    (tmp_path / 'study.txt').write_text(STUDY, encoding='utf-8')
    (tmp_path / 'news.txt').write_text(NEWS, encoding='utf-8')
    r = Run.start(tmp_path / 'run', 'Is the bridge safe?', [('safe', 'The bridge is safe.')], {'ann': 'reports', 'bob': 'news'})
    K.keep(r.path, str(tmp_path / 'study.txt'), name='Bridge study of May, a long report', by='Engineers', date='2026-05-20')
    K.keep(r.path, str(tmp_path / 'news.txt'), name='The mayor speaks', by='Town news', date='2026-06')
    return r


def cite(run, title):
    r = next(r for r in K.all_kept(run.path).values() if title in r['title'])
    a, b, both = K.lines(r)
    return f'{a}\n{b}\n', both, b.split()[1], a.split()[1]


def put(run, agent, finds, reasoning=''):
    folder = run.file(agent)
    folder.mkdir(exist_ok=True)
    (folder / 'finds.txt').write_text(finds, encoding='utf-8')
    if reasoning:
        (folder / 'graph.txt').write_text(run.head(agent) + finds + reasoning, encoding='utf-8')


def ann(run, words='It moved by 12 millimetres - twice the usual amount', reasoning=True):
    lines, both, s, by = cite(run, 'study')
    put(run, 'ann', f"{lines}claim moved \"The bridge moved by 12 mm in May.\"\nrule t: {both} so moved \"\" \"{words}\"\n",
        reasoning and f'rule r: moved so not safe\nann: {by} 90-100\nann: {s} 90-100\nann: t 95-100\nann: r 40-80\n')


def bob(run):
    lines, both, s, by = cite(run, 'mayor')
    put(run, 'bob', f'{lines}claim said "The mayor says that the bridge is safe."\nrule t: {both} so said "" "The bridge is safe, said the mayor"\n',
        f'rule r: said so safe\nbob: {by} 90-100\nbob: {s} 90-100\nbob: t 95-100\nbob: r 30-90\n')


def shift(run):
    """Bob reads the same study and says the same in other words."""
    lines, both, s, by = cite(run, 'study')
    put(run, 'bob', f'{lines}claim shift "In May the bridge moved by 12 mm."\nrule t: {both} so shift "" "It moved by 12 millimetres"\n',
        f'rule r: shift so not safe\nbob: {by} 90-100\nbob: {s} 90-100\nbob: t 95-100\nbob: r 40-80\n')


def judge(run, said='yes'):
    run.file('audit-1.txt').write_text('\n'.join(f'{c} {said}' for c in run.quotes()), encoding='utf-8')


# ---------- keeping sources

def test_a_copy_is_kept_untouched_and_cited_in_one_way(run, tmp_path):
    r = next(r for r in K.all_kept(run.path).values() if 'study' in r['title'])
    assert (K.folder(run.path) / f'{r["id"]}.raw.txt').read_bytes() == (tmp_path / 'study.txt').read_bytes()
    again = K.keep(run.path, str(tmp_path / 'study.txt'), name='Another name for it')
    assert again['cite'] == r['cite'] and len(K.all_kept(run.path)) == 2


@pytest.mark.parametrize('words, found', [
    ('It moved by 12 millimetres - twice the usual amount', True),          # other dashes, marks and capitals
    ("'it moved by 12 millimetres – twice the usual amount', the engineers wrote", True),
    ('It moved by 12 millimetres ... the engineers wrote', True),
    ('the engineers wrote ... It moved by 12 millimetres', False),          # out of order
    ('It moved by 13 millimetres', False),
    ('It moved', False),                                                    # too short to show anything
])
def test_exact_words_are_found_and_nothing_else(words, found):
    assert bool(K.find(words, STUDY)) is found


def test_a_skip_may_not_be_long():
    assert not K.find('alpha beta gamma ... delta epsilon', 'alpha beta gamma ' + 'x ' * 400 + 'delta epsilon')


def test_a_page_without_a_copy_is_marked_as_such(run, monkeypatch):
    def closed(url):
        raise K.Refused('closed')
    monkeypatch.setattr(K, 'download', closed)
    with pytest.raises(K.Refused, match='--seen'):
        K.keep(run.path, 'https://example.org/a')
    r = K.keep(run.path, 'http://www.example.org/a/?utm_source=x#top', name='A page', seen='The bridge was closed in July')
    assert (r['place'], r['by'], r['sha256']) == ('https://www.example.org/a', 'example.org', '')
    assert K.where_from(run.path, r, 'bridge was closed in July') == 'seen' and not K.where_from(run.path, r, 'open in July again')


def test_a_web_page_is_read_without_its_scripts(run, monkeypatch):
    page = ('<html><head><title>Bridges &amp; roads</title><meta property="article:published_time" content="2026-03-04T10:00"></head>'
            f'<body><script>var no = 1;</script><p>The bridge<b>was</b> painted.</p><p>{FILLER}</p></body></html>')
    monkeypatch.setattr(K, 'download', lambda url: (page.encode(), 'text/html', 'utf-8'))
    r = K.keep(run.path, 'https://example.org/b')
    assert (r['title'], r['date']) == ('Bridges & roads', '2026-03-04')
    assert 'var no' not in K.copy_text(run.path, r) and 'painted' in K.copy_text(run.path, r)


@pytest.mark.parametrize('date, late', [('2026-05-20', False), ('2026-06-02', True), ('2026-05', False), ('2026-06', True), ('2026', True), ('', True)])
def test_nothing_later_than_the_day_set(date, late):
    assert K.too_late(date, '2026-06-01') is late
    assert not K.too_late(date, '')


# ---------- what is rejected

def test_words_that_are_not_in_the_source_are_named(run):
    ann(run, 'It moved by 99 millimetres in May')
    assert any('these words are not in' in f for f in run.faults('ann', 'finds.txt'))
    ann(run, '')
    assert any('no exact words' in f for f in run.faults('ann', 'finds.txt'))


def test_finds_hold_no_reasoning_and_no_find_may_vanish(run):
    ann(run)
    assert run.faults('ann', 'finds.txt') == run.faults('ann', 'graph.txt') == []
    finds, graph = run.file('ann', 'finds.txt'), run.file('ann', 'graph.txt')
    graph.write_text(graph.read_text().replace('moved by 12 mm in May', 'moved a little'))
    assert any('missing or changed' in f for f in run.faults('ann', 'graph.txt'))
    finds.write_text(finds.read_text() + 'claim odd "It is odd."\nrule x: moved so odd\n')
    assert any('Finds only hold what sources say' in f for f in run.faults('ann', 'finds.txt'))


def test_a_source_nobody_kept_must_stand_behind_the_page_that_names_it(run):
    bob(run)
    finds = run.file('bob', 'finds.txt')
    whole, _, s, _ = cite(run, 'mayor')
    finds.write_text(finds.read_text() + 'source mayor "The mayor of the town"\n')
    assert any('mayor was not kept' in f for f in run.faults('bob', 'finds.txt'))
    finds.write_text(finds.read_text() + f'rule from1: mayor so {s}\n')
    assert run.faults('bob', 'finds.txt') == []


# ---------- from question to verdict

def test_the_whole_way(run, capsys):
    path = str(run.path)
    assert [n for n, _ in run.jobs()] == ['chain-ann', 'chain-bob']         # answers are given, so finding and drawing are one job
    ann(run)
    bob(run)
    (name, brief), = run.jobs()
    assert name == 'audit-1' and '>>>it moved by 12 millimetres' in brief and not re.search(r'\bann\b', brief)
    judge(run, 'no "Too much"')
    assert [n for n, _ in run.jobs()] == ['mend-ann', 'mend-bob'] and 'Too much' in run.jobs()[0][1]
    judge(run)
    (name, brief), = run.jobs()
    assert name == 'alike'
    run.file('alike.txt').write_text(run.listed()[1] + '\n')
    assert main(['next', path]) == 0
    assert 'is finished' in capsys.readouterr().out
    report = run.file('report.md').read_text()
    for part in ('"It moved by 12 millimetres - twice the usual amount"', 'Against it: The bridge moved by 12 mm in May', 'The mayor speaks'):
        assert part in report
    g = read(run.file('federation.txt').read_text())
    a = Pass(g).of('safe')
    assert 0 < a.low < a.high < 1


def test_claims_that_say_the_same_become_one(run):
    ann(run)
    shift(run)
    judge(run)
    (name, brief), = run.jobs()
    assert name == 'alike' and 'bob' not in brief.replace(str(run.path), '')
    codes = re.findall(r'^(c\w{5})  (?:In May the|The) bridge', brief, re.M)
    run.file('alike.txt').write_text(f'{run.listed()[1]}\nsame {" ".join(codes)}\n')
    assert run.jobs() == []
    both, alone = Pass(run.merged()).of('safe'), Pass(run.graph('ann', 'graph.txt')).of('safe')
    assert both.high >= alone.high                                          # two who read one report are not two reasons against it
    run.file('alike.txt').write_text('list 00000\n')                        # a judgement of another list does not count
    assert [n for n, _ in run.jobs()] == ['alike']


def two_reports(run):
    """The codes of two claims that say the same, joined by a blank."""
    ann(run)
    shift(run)
    return ' '.join(c for c, t in run.listed()[0].items() if '12 mm' in t)


def test_a_guess_at_a_contradiction_does_not_count(run):
    pair = two_reports(run)
    clashes = lambda: [r for n, r in run.merged().rules.items() if n.startswith('reader.') and r.sort == 'so not']
    run.file('alike.txt').write_text(f'{run.listed()[1]}\nclash {pair} 50-70\n')
    assert not clashes()
    run.file('alike.txt').write_text(f'{run.listed()[1]}\nclash {pair}\n')
    assert len(clashes()) == 1


def test_the_first_word_on_a_pair_counts(run):
    pair = two_reports(run)
    run.file('alike.txt').write_text(f'{run.listed()[1]}\nsame {pair}\nsame {pair} 40-60\n')
    assert [v[:2] for (a, _), v in run.merged().faith.items() if a == 'reader'] == [(90, 100)]


def test_the_report_says_where_the_reasons_disagree(run):
    ann(run)
    bob(run)
    run.file('alike.txt').write_text(run.listed()[1] + '\n')
    where = finish(run).split('## Where the reasons disagree')[1].split('\n## ')[0]
    assert '- The bridge is safe: ' in where


def test_each_source_is_left_out_in_turn(run, monkeypatch):
    ann(run)
    bob(run)
    g = run.merged()
    exact = {r['title']: then for r, then in F.leaning(run, g, Pass(g))}
    mayor = exact['Bridge study of May, a long report']                     # what is left without the study is the mayor's word alone
    assert exact.keys() == {'Bridge study of May, a long report', 'The mayor speaks'} and mayor['safe'][0] > .15 and mayor['safe'][1] > .99
    monkeypatch.setattr(D, 'LIMIT', 5)                                      # the same from random draws, several sources at a time
    p = Pass(g)
    assert isinstance(p.d, D.Sampled)
    for r, then in F.leaning(run, g, p):
        assert then['safe'] == pytest.approx(exact[r['title']]['safe'], abs=.01)


def test_many_quotes_go_to_several_readers(run, monkeypatch):
    monkeypatch.setattr('sampling.run.AT_ONCE', 1)
    ann(run)
    bob(run)
    assert [n for n, _ in run.jobs()] == ['audit-1', 'audit-2']


def test_open_question_gets_its_answers_from_the_finds(tmp_path):
    r = Run.start(tmp_path / 'r', 'What moved the bridge?', agents={'ann': 'reports'})
    (tmp_path / 's.txt').write_text(STUDY, encoding='utf-8')
    K.keep(r.path, str(tmp_path / 's.txt'), name='Bridge study', by='Engineers')
    assert r.jobs()[0][0] == 'search-ann' and 'answers.txt' in r.jobs()[0][1]
    ann(r, reasoning=False)
    r.file('ann', 'answers.txt').write_text('Nobody knows what moved it.\n')
    (name, brief), = r.jobs()
    assert name == 'settle' and 'Nobody knows what moved it.' in brief
    r.file('answers.txt').write_text('question q "What moved the bridge?" asks unknown\nclaim unknown "Nobody knows what moved it."\n')
    assert [n for n, _ in r.jobs()] == ['draw-ann']


def test_sources_that_name_each_other_are_found(run):
    ann(run)
    bob(run)
    lines, both, *_ = cite(run, 'study')
    bob_graph = run.file('bob', 'graph.txt')
    bob_graph.write_text(bob_graph.read_text() + lines)
    (a, b), = run.repeats('bob')
    assert a.startswith('The mayor speaks') and b.startswith('Bridge study')


def test_one_brief_for_the_same_step_of_several_runs(tmp_path, capsys):
    for n in 'ab':
        Run.start(tmp_path / n, f'Question {n}?', [('yes1', 'Yes.')], {'ann': 'news'})
    assert main(['next', str(tmp_path / 'a'), str(tmp_path / 'b')]) == 0
    text = (tmp_path / 'jobs' / 'chain-ann.md').read_text()
    assert 'Question a?' in text and 'Question b?' in text and 'Job 2 of 2' in text


def test_the_folders_of_the_briefs_hold_no_open_slots(tmp_path):
    r = Run.start(tmp_path / 'r', 'What?', agents={'ann': 'news'}, until='2026-01-01')
    for f in (pathlib.Path(K.__file__).parent / 'briefs').glob('*.md'):
        if f.stem not in ('settle', 'audit', 'alike'):
            assert '{' not in r.brief(f.stem, 'ann')

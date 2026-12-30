"""Tests that the page shows what the chain says, and nothing else. Run: python -m pytest tests/visual

The first half needs only pytest. The second half opens the page in a browser, and is skipped where Playwright or a browser is missing.
"""
import os
import pathlib
from copy import deepcopy

import pytest

from language import merge as M, passes
from language.form import owner, read
from language.lesson import partings
from language.passes import Pass, learn
from visual.__main__ import main, page
from visual.gather import gather, many, pair

EXAMPLES = pathlib.Path(__file__).parents[2] / 'language' / 'examples'
BRIDGE = '''
question go "Should the bridge be closed tonight?" asks close
claim close "The bridge should be closed tonight."
claim high "The river is above the mark." "it stood over the mark"
claim strain "The bridge is under strain."
claim detour "The detour is open."
claim moon "The moon is full."
must safe "People are kept safe."
source gauge "The gauge on the bridge"
source crew "The road crew"
agent eng "An engineer"
rule read: gauge tells high "The gauge is as good as its last check."
rule bears: high so strain
rule road: crew so detour
rule shut: strain + safe so close
rule stuck: strain + not detour so not close "Without a detour, nobody can reach the hospital."
eng: gauge 85-95
eng: crew 70-90
eng: read 80-90
eng: bears 70-95
eng: road 90-100
eng: safe 95-100
eng: shut 80-95
eng: stuck 40-90
eng: detour open
'''
NASTY = '</script><script>window.hurt=1</script><img src=x onerror="window.hurt=1">'


def federation(name):
    files = sorted((EXAMPLES / name).glob('*.txt'))
    return M.answer(M.merge(*(read(f.read_text()) for f in files)), (EXAMPLES / name / 'reader-answers').read_text())


GRAPHS = {name: federation(name) for name in ('wet-road', 'options', 'law')} | {'bridge': read(BRIDGE)}


def both(name):
    g = GRAPHS[name]
    question = next(iter(g.questions))
    return g, question, gather(g, question, name)


@pytest.fixture(scope='module', params=GRAPHS)
def chain(request):
    return both(request.param)


def views(d):
    return [(v, who or None) for who, v in d['views'].items()]


def without(g, names):
    """The same graph as if these steps had not been drawn, with whatever was aimed at them, and as if nobody trusted these claims and sources."""
    g = deepcopy(g)
    gone = {n for n in names if g.nodes[n].role == 'rule'}
    while more := {n for n, r in g.of('rule').items() if n not in gone and {r.aim[1] if isinstance(r.aim, tuple) else r.aim, r.by} & gone}:
        gone |= more
    g.nodes = {n: x for n, x in g.nodes.items() if n not in gone}
    g.faith = {k: v for k, v in g.faith.items() if k[1] not in names | gone}
    return g


@pytest.fixture
def joined(chain, monkeypatch):
    """What counts as one claim is settled by the whole chain, and stays so while steps are left out."""
    found = passes.matches(chain[0])
    monkeypatch.setattr(passes, 'matches', lambda g: found)


def members(g, asks):
    """name -> all the names that count as one with it"""
    return {n: set(names) for names in Pass(g, focus=asks).members.values() for n in names}


def about(a, b, by=.11):
    return a == b or a and b and all(abs(x - y) <= by for x, y in zip(a, b))


# ---------- the numbers are the language's own

def test_every_answer_is_the_verdict(chain):
    g, q, d = chain
    for v, who in views(d):
        p = Pass(g, who=who, focus=tuple(d['asks']))
        assert [v['range'][a] for a in d['asks']] == [pair(p.of(a)) for a in d['asks']]


def test_every_box_shows_how_far_it_is_believed(chain):
    g, q, d = chain
    for v, who in views(d):
        p = Pass(g, who=who, focus=tuple(d['asks']))
        same = members(g, tuple(d['asks']))
        for n, r in v['range'].items():
            assert r in [pair(p.of(m)) for m in same[n] if m in p.here]


def test_without_a_step_is_the_verdict_of_a_chain_without_it(chain, joined):
    g, q, d = chain
    same = members(g, tuple(d['asks']))
    for v, who in views(d):
        for n, less in v['less'].items():
            p = Pass(without(g, same[n]), who=who, focus=tuple(d['asks']))
            assert all(about(a, pair(p.of(x))) for a, x in zip(less['after'], d['asks'])), n


def test_playing_adds_one_step_at_a_time_and_ends_at_the_verdict(chain, joined):
    g, q, d = chain
    same = members(g, tuple(d['asks']))
    for v, who in views(d):
        assert len(v['states']) == len(v['steps']) + 1 and len(set(v['steps'])) == len(v['steps'])
        now = {}
        for k, state in enumerate(v['states']):
            now |= state['range']
            later = {m for n in v['steps'][k:] for m in same[n]}
            p = Pass(without(g, later), who=who, focus=tuple(d['asks']))
            assert all(about(now[a], pair(p.of(a))) for a in d['asks'])
        assert all(about(now[n], r) for n, r in v['range'].items())


def test_a_step_is_played_only_after_what_it_rests_on(chain):
    g, q, d = chain
    for v, who in views(d):
        at = {n: i for i, n in enumerate(v['steps'])}
        for n in v['steps']:
            for r in d['nodes'][n]['reasons']:
                for m in v['steps']:
                    if d['nodes'][m]['aim'] == r and d['nodes'][m]['sort'] == 'so':
                        assert at[m] < at[n]


def test_partings_are_those_of_the_lesson(chain):
    g, q, d = chain
    agents = [a for a in g.of('agent') if a != 'reader']
    assert set(d['pairs']) == {f'{a}|{b}' for a in agents for b in agents if a != b}
    for key, p in d['pairs'].items():
        now, all_ = partings(g, *key.split('|'))
        assert p['now'] == [pair(now[a]) for a in d['asks']]
        assert [(x['kind'], x['moves'], x['after']) for x in p['partings']] == \
            [(x.kind, round(100 * x.moves, 1), [pair(x.after[a]) for a in d['asks']]) for x in all_]


def test_blame_is_that_of_the_backward_pass(chain):
    g, q, d = chain
    same = members(g, tuple(d['asks']))
    assert d['turned']
    for t in d['turned']:
        told = learn(deepcopy(g), t['claim'], t['result'], t['result'])
        for n, (held, failed) in told.items():
            shown = next(t['told'][m] for m in {n} | same.get(n, set()) if m in t['told'])
            assert shown == pytest.approx([held, failed], abs=.006)


# ---------- nothing is left out, nothing is made up

def test_everything_written_is_shown_or_named_as_left_out(chain):
    g, q, d = chain
    said = {(s['who'], s['text']) for x in d['nodes'].values() for s in x['said']}
    for n, x in g.nodes.items():
        if x.role in ('claim', 'source') and x.text:
            assert any(text == x.text for _, text in said) or x.text in d['elsewhere']
        if x.role == 'rule' and x.sort != 'same' and owner(n) != 'reader':
            assert any(s['text'] == x.text for y in d['nodes'].values() if y['role'] == 'rule' for s in y['said'])
    texts = {x.text for x in g.nodes.values()}
    assert {text for _, text in said} <= texts


def test_every_arrow_is_in_the_graph_and_every_arrow_of_the_graph_is_drawn(chain):
    g, q, d = chain
    same = members(g, tuple(d['asks']))
    ident = {m: n for n in d['nodes'] for m in same[n]}
    drawn = {(r, n) for n, x in d['nodes'].items() if x['role'] == 'rule' for r in x['reasons']} | \
        {(n, x['aim']) for n, x in d['nodes'].items() if x['role'] == 'rule'}
    written = set()
    for n, x in g.of('rule').items():
        if n in ident and x.sort != 'same':
            aim = x.aim[1] if isinstance(x.aim, tuple) else x.aim
            written |= {(ident[r], ident[n]) for r in x.reasons} | {(ident[n], ident.get(aim, aim))}
    assert {a for a in drawn if d['nodes'].get(a[1], {}).get('sort') != 'same' and d['nodes'].get(a[0], {}).get('sort') != 'same'} == written


def test_every_kind_of_line_reaches_the_page():
    _, _, d = both('bridge')
    x = d['nodes']
    assert x['stuck']['without'] == ['detour'] and x['stuck']['sort'] == 'so not' and x['read']['tells'] and x['safe']['must']
    assert x['detour']['faith'] == [{'who': 'eng', 'range': [0, 100], 'why': ''}]
    assert x['high']['said'][0]['words'] == 'it stood over the mark'
    assert d['elsewhere'] == ['The moon is full.']


def test_the_order_of_the_files_makes_no_difference():
    files = [read(f.read_text()) for f in sorted((EXAMPLES / 'wet-road').glob('*.txt'))]
    answers = (EXAMPLES / 'wet-road' / 'reader-answers').read_text()
    a, b = (gather(M.answer(M.merge(*fs), answers), 'road') for fs in (files, files[::-1]))
    verdicts = lambda d: {who: [v['range'][x] for x in d['asks']] for who, v in d['views'].items()}
    assert verdicts(a) == verdicts(b)
    assert {k: [x['after'] for x in p['partings']] for k, p in a['pairs'].items()} == {k: [x['after'] for x in p['partings']] for k, p in b['pairs'].items()}


def test_working_side_by_side_gives_the_same():
    g, q, d = both('bridge')
    jobs = [('without', None, n) for n in d['views']['']['less']]
    assert many(g, q, jobs, True, lambda text: None) == many(g, q, jobs, False, None) == [d['views']['']['less'][n]['after'] for _, _, n in jobs]


def test_the_command_writes_a_page(tmp_path, capsys):
    (tmp_path / 'g.txt').write_text(BRIDGE)
    assert main([str(tmp_path / 'g.txt'), '--out', str(tmp_path / 'p.html')]) == 0
    assert 'The river is above the mark' in (tmp_path / 'p.html').read_text()
    (tmp_path / 'bad.txt').write_text('claim a "A."\nx: a 10-20')
    assert main([str(tmp_path / 'bad.txt'), '--out', str(tmp_path / 'q.html')]) == 1 and not (tmp_path / 'q.html').exists()


# ---------- the page itself, in a browser

def launch(p):
    faults = []
    for how in ({}, {'channel': 'chrome'}, {'executable_path': '/opt/pw-browsers/chromium'}):
        try:
            return p.chromium.launch(**how)
        except Exception as e:                      # not on this machine under that name
            faults.append(str(e).splitlines()[0])
    (pytest.fail if os.environ.get('CI') else pytest.skip)('no browser: ' + '; '.join(faults))


@pytest.fixture(scope='module')
def browser():
    api = pytest.importorskip('playwright.sync_api')
    with api.sync_playwright() as p:
        b = launch(p)
        yield b
        b.close()


@pytest.fixture(scope='module')
def chains():
    return [both(name)[2] for name in GRAPHS]


@pytest.fixture
def opened(browser, chains, tmp_path):
    """Open a page on some chains. Fails if the page reports any fault, or cannot be served from the file alone."""
    made = []

    def go(data=None, size=(1280, 800)):
        (tmp_path / 'walk.html').write_text(page(data or chains), encoding='utf-8')
        c = browser.new_context(viewport={'width': size[0], 'height': size[1]}, reduced_motion='reduce')
        c.route('http*://**', lambda r: r.abort())
        pg = c.new_page()
        pg.set_default_timeout(8000)
        faults = []
        pg.on('pageerror', lambda e: faults.append(str(e)))
        made.append((c, faults))
        pg.goto((tmp_path / 'walk.html').as_uri())
        settled(pg)
        return pg
    yield go
    for c, faults in made:
        c.close()
        assert not faults


def settled(pg):
    """Wait until every box stands where the layout puts it, and has done so for a moment."""
    pg.wait_for_function('''() => { if (!window.walk || !walk.ready()) return false;
        const now = [...document.querySelectorAll('.n[data-n]')].map(e => e.dataset.n + e.style.transform).join() + document.getElementById('world').style.transform;
        const same = window.was === now && now.length > 20; window.was = now; return same }''', polling=120)


def press(pg, name):
    pg.get_by_role('button', name=name, exact=True).click()
    settled(pg)


def tab(pg, name):
    pg.get_by_role('tab', name=name).click()
    settled(pg)


def pick(pg, i):
    pg.select_option('#pick', str(i))
    settled(pg)


def open_all(pg):
    if pg.locator('#all').inner_text() == 'Open all':
        press(pg, 'Open all')


def boxes(pg):
    return pg.evaluate('''() => Object.fromEntries([...document.querySelectorAll('#world .n[data-n]')].map(e => [e.dataset.n,
        {text: e.querySelector('.t')?.textContent, ranges: [...e.querySelectorAll('.meta b')].map(b => b.textContent),
         bars: [...e.querySelectorAll('.bar')].map(b => [parseFloat(b.children[0].style.width), parseFloat(b.children[1].style.width)]),
         at: (r => [r.x, r.y, r.right, r.bottom])(e.getBoundingClientRect())}]))''')


def said(r):
    n = lambda x: f'{x:g}'
    return 'contradicts itself' if r is None else 'no idea' if r == [0, 100] else f'{n(r[0])}%' if r[0] == r[1] else f'{n(r[0])} to {n(r[1])}%'


def test_open_all_shows_every_part_with_its_own_number(opened, chains):
    pg = opened()
    for i, d in enumerate(chains):
        if i:
            pick(pg, i)
        for who, v in d['views'].items():
            if who:
                press(pg, who[0].upper() + who[1:])
            open_all(pg)
            got = boxes(pg)
            assert set(got) == set(v['range'])
            for n, b in got.items():
                if d['nodes'][n]['role'] == 'rule':
                    continue
                assert b['text'] == d['nodes'][n]['said'][0]['text'].strip().rstrip('.')
                assert b['ranges'] == [said(v['range'][n])]
                assert b['bars'][0] == pytest.approx([v['range'][n][0], 100 - v['range'][n][1]], abs=.01)
            for a in got.values():                  # no box covers another
                for b in got.values():
                    assert a is b or a['at'][2] <= b['at'][0] + 1 or b['at'][2] <= a['at'][0] + 1 or a['at'][3] <= b['at'][1] + 1 or b['at'][3] <= a['at'][1] + 1


def test_a_closed_box_says_how_much_is_behind_it_and_opens(opened, chains):
    pg = opened(chains[:1])
    press(pg, 'Close all') if pg.locator('#all').inner_text() == 'Close all' else None
    for _ in range(20):
        shut = pg.locator('#world .fold[aria-expanded=false]')
        if not shut.count():
            break
        shut.first.click()
        settled(pg)
    assert set(boxes(pg)) == set(chains[0]['views']['']['range'])


def test_the_player_ends_at_the_verdict(opened, chains):
    pg = opened()
    for i, d in enumerate(chains):
        if i:
            pick(pg, i)
        press(pg, 'Play how it came about')
        pg.get_by_label('Pause').click()
        v = d['views']['']
        for k in range(len(v['steps'])):
            pg.get_by_label('One step on').click()
            settled(pg)
            now = {}
            for s in v['states'][:k + 2]:
                now |= s['range']
            assert [pg.locator('.deck .so .num').nth(j).inner_text() for j in range(len(d['asks']))] == [said(now[a]) for a in d['asks']]
        assert pg.get_by_label('One step on').is_disabled()
        pg.get_by_label('Stop playing').click()
        settled(pg)


def test_two_chains_beside_each_other_show_both_numbers(opened, chains):
    pg = opened(chains[:1])
    d = chains[0]
    tab(pg, 'Where two part ways')
    open_all(pg)
    got = boxes(pg)
    assert set(got) == set(d['views']['ana']['range']) | set(d['views']['bo']['range'])
    for n, b in got.items():
        if d['nodes'][n]['role'] != 'rule' and n not in d['asks']:
            assert b['ranges'] == [said(d['views'][a]['range'][n]) for a in ('ana', 'bo') if n in d['views'][a]['range']]
    pg.locator('.lesson').first.click()
    settled(pg)
    first = d['pairs']['ana|bo']['partings'][0]
    assert boxes(pg)['wet']['ranges'] == [said(d['pairs']['ana|bo']['now'][0]), said(d['pairs']['bo|ana']['now'][0]), said(first['after'][0])]


def test_blame_shows_the_backward_pass(opened, chains):
    pg = opened(chains[:1])
    tab(pg, 'If it turns out otherwise')
    for i, t in enumerate(chains[0]['turned']):
        pg.locator('.who .chip').nth(i).click()
        settled(pg)
        open_all(pg)
        for n, b in boxes(pg).items():
            if n in t['told'] and chains[0]['nodes'][n]['role'] != 'rule':
                assert [float(x) for x in b['ranges']] == pytest.approx(t['told'][n], abs=.006)


def test_what_a_file_says_is_never_run(opened):
    g = read(BRIDGE.replace('The river is above the mark.', NASTY.replace('"', "'")).replace('An engineer', NASTY.replace('"', "'")))
    pg = opened([gather(g, 'go')])
    open_all(pg)
    pg.locator('[data-n=high]').click()
    assert pg.evaluate('window.hurt') is None and not pg.locator('aside img, main img').count()
    assert '</script>' in pg.locator('aside h2').inner_text()


def test_it_fits_a_phone(opened, chains):
    pg = opened(size=(390, 780))
    for i in range(len(chains)):
        if i:
            pick(pg, i)
        assert pg.evaluate('document.documentElement.scrollWidth') == 390
        assert any(b['at'][0] >= 0 and b['at'][2] <= 390 for b in boxes(pg).values())


def test_it_can_be_walked_with_the_keyboard(opened, chains):
    pg = opened(chains[:1])
    pg.locator('[data-n=wet]').focus()
    back, on = pg.evaluate("document.body.dataset.way == 'RIGHT' ? ['ArrowLeft', 'ArrowRight'] : ['ArrowUp', 'ArrowDown']")
    pg.keyboard.press(back)
    settled(pg)
    assert pg.evaluate('document.activeElement.dataset.n') != 'wet'
    pg.keyboard.press(on)
    settled(pg)
    assert pg.evaluate('document.activeElement.dataset.n') == 'wet'


def test_moving_quickly_breaks_nothing(opened, chains):
    pg = opened(chains[:2])
    for _ in range(3):
        for name in ('Where two part ways', 'If it turns out otherwise', 'How the answer came about'):
            pg.get_by_role('tab', name=name).click()
            pg.locator('#all').click()
    settled(pg)
    assert set(boxes(pg)) <= set(chains[0]['views']['']['range'])

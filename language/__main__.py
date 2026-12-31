"""python -m language COMMAND ... See README.md in this folder."""
import argparse
import sys

from . import join, lesson, merge, passes, say, words
from .form import Rejected, notes, read, write


def load(path):
    with open(path, encoding='utf-8') as f:
        try:
            return read(f.read())
        except Rejected as e:
            raise Rejected([f'{path}: {x}' for x in e.faults])


def save(path, g):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(write(g))


def main(argv=None):
    top = argparse.ArgumentParser(prog='python -m language', description='A common language for chains of reasoning.')
    sub = top.add_subparsers(dest='do', required=True)

    def command(name, about, *args):
        c = sub.add_parser(name, help=about, description=about)
        for a in args:
            c.add_argument(a)
        return c
    command('check', 'Say whether a graph is well formed.', 'graph')
    command('trace', 'Hold a graph against the text it was drawn from: which words it rests on, and which it leaves out.', 'graph', 'text')
    command('words', 'Tell each graph in ordinary words, so that it could be drawn again from them.', 'graph')
    command('verdict', 'Work out the answer to every question in a graph.', 'graph').add_argument(
        '--wider', type=float, default=0, help='points by which the answer may widen in exchange for skipping weak branches')
    command('merge', "Join agents' graphs into one federation.", 'federation').add_argument('graphs', nargs='+')
    command('ask', 'List the pairs of texts a reader should compare.', 'federation')
    command('answer', "Take in the reader's answers.", 'federation', 'answers')
    command('align', 'Show all chains to a reader, who draws the steps between them.', 'federation')
    command('join', "Take in the reader's steps between the chains.", 'federation', 'steps')
    c = command('together', 'Tell the one chain that all chains make together, and what gave way in it.', 'federation')
    c.add_argument('--down', type=int, default=2, help='how many steps to go down from the answer (2)')
    c.add_argument('--full', action='store_true', help='leave nothing out, also what the steps between the chains do not touch')
    command('compare', 'Show where two agents part, and how much each parting matters to the first.', 'federation', 'me', 'other')
    command('outcome', 'Take in what turned out, and share out the blame.', 'federation', 'claim', 'result')
    command('draw', 'Write a graph as a Mermaid diagram.', 'graph')
    o = top.parse_args(argv)
    try:
        if o.do == 'merge':
            g = merge.merge(*map(load, o.graphs))
            save(o.federation, g)
            print(f'Wrote {o.federation}. {len(merge.pairs_to_ask(g))} pairs for a reader to compare.')
            return 0
        g = load(o.graph if 'graph' in o else o.federation)
        if o.do == 'check':
            print('\n'.join(['Well formed.', *(f'Worth a look: {x}' for x in notes(g))]))
        elif o.do == 'trace':
            with open(o.text, encoding='utf-8') as f:
                print(words.told(*words.trace(g, f.read())))
        elif o.do == 'words':
            print('\n\n'.join(words.tell(g, a) for a in sorted({a for a, _ in g.faith} - {merge.READER})))
        elif o.do == 'verdict':
            print('\n\n'.join(say.verdict(g, q, o.wider) for q in g.questions))
        elif o.do == 'ask':
            print('\n'.join(['For each pair, answer with its code and one word: same, first (the first, so the second), second (the second,',
                             'so the first), clash (they cannot both hold) or neither. Add a range such as 80-95 if you are not sure.', '']
                            + merge.ask(g)))
        elif o.do == 'answer':
            with open(o.answers, encoding='utf-8') as f:
                save(o.federation, merge.answer(g, f.read()))
            print(f'{len(merge.matches(g))} pairs now count as one. {len(merge.pairs_to_ask(g))} pairs left to compare.')
        elif o.do == 'align':
            print(join.ASK + '\n' + join.listing(g))
        elif o.do == 'join':
            with open(o.steps, encoding='utf-8') as f:
                save(o.federation, join.take(g, f.read()))
            print(f'{sum(n.startswith(merge.READER + ".j") for n in g.nodes)} steps now join the chains.')
        elif o.do == 'together':
            print('\n\n'.join(join.together(g, q, o.down, o.full) for q in g.questions))
        elif o.do == 'compare':
            print(say.lesson(g, o.me, o.other, *lesson.partings(g, o.me, o.other)))
        elif o.do == 'outcome':
            ends = {'yes': ('100', '100'), 'no': ('0', '0')}.get(o.result) or o.result.split('-')
            low, high = map(float, ends)
            if g.nodes.get(o.claim) is None or g.nodes[o.claim].role != 'claim' or not 0 <= low <= high <= 100:
                raise ValueError('an outcome needs a claim of the graph, and yes, no or a range such as 80-95')
            told = passes.learn(g, o.claim, low, high)
            save(o.federation, g)
            print(say.blame(g, o.claim, told))
        elif o.do == 'draw':
            print(say.draw(g))
    except (Rejected, ValueError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

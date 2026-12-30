"""python -m sampling COMMAND ... See README.md in this folder."""
import argparse
import re
import sys
from pathlib import Path

from language.form import NAME, Rejected

from . import keep as K
from .run import Run, finish, load


def pair(text):
    name, _, rest = text.partition('=')
    if not re.fullmatch(NAME, name) or not rest.strip():
        raise argparse.ArgumentTypeError(f'write it as name="words", not {text}')
    return name, rest.strip()


def next_jobs(paths):
    """Write the briefs that are open now, the same step of several runs in one, and finish the runs with none left."""
    together, done = {}, []
    for path in paths:
        run = Run(path)
        jobs = run.jobs()
        for name, brief in jobs:
            together.setdefault(name, []).append((run, brief))
        if not jobs:
            done.append((run, finish(run)))
    where = Path(paths[0]).resolve() / 'jobs' if len(paths) == 1 else Path(paths[0]).resolve().parent / 'jobs'
    if together:
        where.mkdir(exist_ok=True)
        print('Give each of these files to a fresh AI agent that has seen nothing of this, all at once. Then run `next` again.')
    for name, parts in together.items():
        text = '\n\n'.join(b for _, b in parts)
        if len(parts) > 1:
            text = (f'You have {len(parts)} separate jobs of the same kind, one after the other. They have nothing to do with each other. '
                    'Finish each before you begin the next.\n\n') + '\n\n---\n\n'.join(f'(Job {i} of {len(parts)})\n\n{b}' for i, (_, b) in enumerate(parts, 1))
        file = where / f'{name}.md'
        file.write_text(text, encoding='utf-8')
        print(f'  {file}')
    for run, text in done:
        print(f'\n{run.path} is finished. The chains: federation.txt. The verdict, followed back to its sources: report.md')
        print(text.split('\n## How it got there')[0])


def main(argv=None):
    top = argparse.ArgumentParser(prog='python -m sampling', description='From a question to a verdict that can be followed back to its sources.')
    sub = top.add_subparsers(dest='do', required=True)
    c = sub.add_parser('start', help='Begin a run for one question.')
    c.add_argument('run')
    c.add_argument('question')
    c.add_argument('--answer', type=pair, action='append', default=[], metavar='name="sentence"',
                   help='a possible answer, if the question brings them along; one alone makes it a yes or no question. '
                        'Without any, the answers come from what the sources say')
    c.add_argument('--agent', type=pair, action='append', default=[], metavar='name="what it reads"', help='default: papers, records and voices')
    c.add_argument('--until', default='', metavar='2026-12-30', help='use nothing published after this day')
    c.add_argument('--sources', type=int, default=10, help='the most sources one agent may use (10)')
    c.add_argument('--searches', type=int, default=12, help='the most searches one agent may make (12)')
    c.add_argument('--model', default='one AI model', help='the AI model that all agents are copies of')
    c.add_argument('--with', dest='given', default='', metavar='FILE', help='lines in the language that every chain starts with, such as general rules')
    c = sub.add_parser('next', help='Say what an AI has to do next in one or more runs, and finish those where nothing is left.')
    c.add_argument('runs', nargs='+')
    c = sub.add_parser('keep', help='Keep a source: an untouched copy, and the lines that cite it.')
    c.add_argument('run')
    c.add_argument('place')
    for name, about in (('name', 'author or publisher, and title'), ('by', 'who publishes it, if not the site itself'),
                        ('date', 'when it was published: 2026, 2026-12 or 2026-12-30'), ('seen', 'exact words, for a page no copy can be had of'),
                        ('file', 'the text of the page, saved by other means')):
        c.add_argument(f'--{name}', default='', help=about)
    c = sub.add_parser('check', help="Name what is wrong with an agent's finds and chain.")
    c.add_argument('run')
    c.add_argument('agent')
    o = top.parse_args(argv)
    try:
        if o.do == 'start':
            given = load(o.given) if o.given else ''
            if given is None:
                raise K.Refused(f'{o.given} is not there.')
            run = Run.start(o.run, o.question, o.answer, dict(o.agent), o.until, o.sources, o.searches, o.model, given)
            print(f'Began {run.path}. Now: python -m sampling next {o.run}')
        elif o.do == 'next':
            next_jobs(o.runs)
        elif o.do == 'keep':
            run = Run(o.run)
            r = K.keep(run.path, o.place, o.name, o.by, o.date, o.seen, o.file, run.until)
            print('\n'.join(K.lines(r)[:2]) + f'\ncite it as: {K.lines(r)[2]}')
            text = K.copy_text(run.path, r)
            print(f'copy to read: {K.folder(run.path) / (r["id"] + ".txt")} ({len(text.split())} words)' if text else
                  f'no copy; words seen so far: {len(r["seen"])}')
            print('\n'.join(filter(None, [f'published: {r["date"]}' if r['date'] else 'published: not known', r['notes']])))
        elif o.do == 'check':
            run = Run(o.run)
            wrong = [f'finds.txt: {w}' for w in run.faults(o.agent, 'finds.txt')]
            drawn = run.file(o.agent, 'graph.txt').exists()
            wrong += [f'graph.txt: {w}' for w in run.faults(o.agent, 'graph.txt')] if drawn and not wrong else []
            if not wrong:
                for a, b in run.repeats(o.agent):
                    print(f'To know: "{a}" names "{b}". Do they rest on the same facts? Then those facts count once.')
            print('\n'.join(wrong) or 'Nothing is wrong.')
            return int(bool(wrong))
    except (K.Refused, Rejected, ValueError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

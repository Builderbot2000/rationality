"""Command line. `python -m engine --help` lists what it can do."""
import argparse
import json
import sys

from .exact import Refused
from .machine import Machine

# The operations a file of steps may use: the same ones the page and the AI app have.
OPERATIONS = ('take_in', 'record_reading', 'declare_commitment', 'withdraw_commitment', 'add_item', 'change_item',
              'keep_argument', 'correct_word', 'work_out')


def load(machine, path):
    """Carry out a file of operations in order. "as" names a result; "$name.field" uses it later."""
    done, out = {}, []

    def fill(v):
        if isinstance(v, str) and v.startswith('$'):
            name, field = v[1:].split('.')
            return done[name][field]
        return v
    with open(path, encoding='utf-8') as f:
        for step in json.load(f):
            step = dict(step)
            do, name, note = step.pop('do'), step.pop('as', None), step.pop('note', None)
            if do not in OPERATIONS:
                raise Refused(f"'{do}' is not an operation. Use one of: {', '.join(OPERATIONS)}.")
            result = getattr(machine, do)(**{k: fill(v) for k, v in step.items()}, via='file')
            if name:
                done[name] = result
            if do == 'work_out':
                out.append((note, result))
    return out


def tell(r):
    """One map in plain words, for the terminal."""
    if r['status'] == 'not worked out':
        return f"Not worked out: {r['why']}"
    dots = {d['id']: d for d in r['dots']}
    items = {i['id']: (d, i) for d in r['dots'] for i in d['items']}

    def name(k):
        d, i = items[k]
        return f"\"{i['words']}\" ({i['source']}, {i['range'][0]:g} to {i['range'][1]:g}%)"
    out = [f"Point: {r['point']}"]
    if r['status'] == 'clash':
        for c in r['clash']:
            if c['about'] is None:
                out += ['STOP. These are held as certain and cannot all hold:', *[f'  {name(k)}' for k in c['cannot_all_hold']]]
            else:
                out += [f"STOP. Both sides are held as certain, about \"{dots[c['about']]['plain']}\":",
                        '  for:     ' + ' + '.join(map(name, c['for'])), '  against: ' + ' + '.join(map(name, c['against']))]
        return '\n'.join(out)
    low, high = r['faith']
    out.append(f'Faith: {low:g} to {high:g}%. At least {low:g}% speaks for it and at least {round(100 - high, 1):g}% against it; '
               f'the rest, {round(high - low, 1):g}%, is open.')
    for l in r['lines']:
        if 'on_items' in l:
            out.append('  ' + ' + '.join(f"\"{dots[x]['plain']}\"" for x in l['reasons']) + ' speaks against relying on '
                       + ' and on '.join(map(name, l['on_items'])))
            continue
        link = {'forces': 'forces', 'lifts': 'lifts', 'clash': 'clashes with', 'rival': 'is a rival, against',
                'granted': 'is granted by the writer, but does not disprove'}[l['kind']]
        out.append('  ' + ' + '.join(f"\"{dots[x]['plain']}\"" for x in l['reasons']) + f" {link} \"{dots[l['point']]['plain']}\"")
    for m in r['journey']['moved']:
        without = f"{m['without'][0]:g} to {m['without'][1]:g}%" if m['without'] else 'the machine would stop at a certain clash'
        out.append(f"  {m['effect']:<9} {name(m['item'])}; without it {without}")
    for k in r['journey']['unbacked']:
        out.append(f'  no commitment behind {name(k)}')
    for d in r['journey']['circle']:
        out.append(f"  argued in a circle: \"{dots[d]['plain']}\"")
    for g in r['journey']['granted']:
        said, answer = (' and '.join(f"\"{(dots[d]['wordings'] or [dots[d]['plain']])[0]}\"" for d in ds) for ds in (g['reasons'], g['answered_by']))
        out.append(f'  the writer grants {said}' + (f', and answers it with {answer}' if answer else ''))
    for d in r['journey']['given_but_not_needed']:
        out.append(f"  given, but the proof does not need it: \"{dots[d]['plain']}\"")
    return '\n'.join(out)


def main():
    p = argparse.ArgumentParser(prog='python -m engine', description='A machine that reasons from declared commitments.')
    p.add_argument('--store', default='store.db', help='the store file (default: store.db)')
    sub = p.add_subparsers(dest='command', required=True)
    c = sub.add_parser('page', help='open the page that operates the machine')
    c.add_argument('--port', type=int, default=8765)
    sub.add_parser('joint', help='serve the machine to an AI app over MCP')
    c = sub.add_parser('load', help='carry out a file of operations, such as examples/wet-road.json')
    c.add_argument('file')
    c = sub.add_parser('work-out', help='work out the map of one argument')
    c.add_argument('argument', type=int)
    c = sub.add_parser('save-page', help='save the maps as one page that opens anywhere, for reading only')
    c.add_argument('file')
    c = sub.add_parser('recount', help='let Agda recount the latest map of one argument')
    c.add_argument('argument', type=int)
    a = p.parse_args()
    machine = Machine(a.store)
    try:
        if a.command == 'page':
            from .page import serve
            serve(machine, a.port)
        elif a.command == 'joint':
            from .joint import build
            build(machine).run()
        elif a.command == 'load':
            for note, r in load(machine, a.file):
                print(f"\n== {note or r['argument']['title']}\n{tell(r)}")
        elif a.command == 'work-out':
            print(tell(machine.work_out(a.argument)))
        elif a.command == 'save-page':
            from .page import save
            save(machine, a.file)
        elif a.command == 'recount':
            from .recount import recount
            print(recount(machine.latest_map(a.argument)))
    except Refused as e:
        sys.exit(f'Refused: {e}')


if __name__ == '__main__':
    main()

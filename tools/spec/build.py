#!/usr/bin/env python3
"""Build DECLARATION.md and SPEC.md from spec/engine.json, the single source.

Usage (from the repository root):
  python3 tools/spec/build.py          write both files
  python3 tools/spec/build.py --check  report whether both files match the source

Each generated file records the SHA-256 of spec/engine.json it was built from,
so a cold reader can tell in one step whether a view is current.
Python 3, standard library only.
"""
import hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'spec', 'engine.json')


def stamp(digest, as_of):
    return (f'*Generated from `spec/engine.json` (sha256 `{digest}`), as of {as_of}. '
            'Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*')


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return out


def job_lines(d):
    out = []
    for j in d['jobs']:
        out.append(f"{j['id']}. {j['text']}")
        out += [f'   - {s}' for s in j.get('sub', [])]
    return out


def declaration(d, digest):
    dec, m = d['declaration'], d['milestone']
    L = ['# Declaration', '',
         "The owner's picture of the project on one screen. Detail lives in [SPEC.md](SPEC.md).",
         stamp(digest, d['as_of']), '', '## Thesis', '']
    L += [' '.join(dec['thesis']), '', '## The jobs (found by walking examples by hand)', '']
    L += job_lines(d)
    L += ['', '## Nouns (agreed readings)', ''] + table(['Term', 'Reading'], dec['nouns'])
    L += ['', '## Flows', '', 'The one diagram is in [SPEC.md](SPEC.md#diagram); GitHub draws it.', '']
    L += [f'{i}. {f}' for i, f in enumerate(dec['flows'], 1)]
    L += ['', '## Bounds', ''] + [f'- {b}' for b in dec['bounds']]
    L += ['', f"## Milestone {m['number']}", '', f"{m['goal']} Closes when: {m['closes_when'][0].lower()}{m['closes_when'][1:]}",
          f"Status: {m['status']}.", '']
    return '\n'.join(L)


def mermaid(d):
    jobs = {j['id']: j for j in d['jobs']}
    shapes = d['diagram'].get('job_shapes', {})
    L = ['```mermaid', 'flowchart LR']
    for nid, label, kind in d['diagram']['nodes']:
        L.append(f'  {nid}[({label})]' if kind == 'store' else f'  {nid}[{label}]')
    for jid, j in jobs.items():
        lab = f"{jid} {j['name']}"
        L.append(f'  J{jid}{{{lab}}}' if shapes.get(jid) == 'decision' else f'  J{jid}[{lab}]')
    ref = lambda x: f'J{x}' if x in jobs else x
    for a, b, lab in d['diagram']['edges']:
        L.append(f'  {ref(a)} -- {lab} --> {ref(b)}' if lab else f'  {ref(a)} --> {ref(b)}')
    return L + ['```']


def picks(d):
    k, names = d['picks'], {j['id']: j['name'] for j in d['jobs']}
    L = ['', '## Current picks', '', k['note'], '', '### Theories', '', k['theory_shell'], '']
    L += table(['Job', 'Pick'], [[f"{t['job']} {names[t['job']]}", t['pick']] for t in k['theories']])
    L += ['', 'Where the picks work differently from the jobs:', ''] + [f'- {x}' for x in k['mismatches']]
    L += ['', 'Open points:', ''] + [f'- {x}' for x in k['theory_open']]
    L += ['', '### Software', ''] + table(['For', 'Pick'], [[s['for'], s['pick']] for s in k['software']])
    L += ['', "Claude's assumptions behind these picks, not decided by the owner:", ''] + [f'- {x}' for x in k['assumptions']]
    L += ['', 'Open points:', ''] + [f'- {x}' for x in k['software_open']]
    return L


def spec(d, digest):
    m = d['milestone']
    L = ['# Spec', '', "Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.",
         stamp(digest, d['as_of']), '', '## Briefing', '',
         f"Milestone {m['number']}: {m['goal']} Status: {m['status']}.", '']
    L += [f'- {b}' for b in d['briefing']]
    L += ['', '## Index', ''] + table(['Store or service', 'Holds', 'How to reach'],
                                      [[i['store'], i['holds'], i['reach']] for i in d['index']])
    L += ['', '## Diagram', ''] + mermaid(d)
    L += ['', '## Slots', '',
          "Each job is a slot with a fixed input and output. A filler may be swapped as long as it meets them.", '']
    L += table(['Job', 'Takes in', 'Gives out', 'Candidates'],
               [[f"{j['id']} {j['name']}", j['takes'], j['gives'], ', '.join(j['candidates'])] for j in d['jobs']])
    L += ['', '## Machine parts', '']
    L += table(['#', 'Part', 'Jobs'], [[p['id'], p['text'], ', '.join(p['jobs'])] for p in d['machine_parts']])
    L += ['', 'Tests run on the machine (not parts of it):', '']
    L += [f"- {t['text']} ({'jobs' if len(t['jobs']) > 1 else 'job'} {', '.join(t['jobs'])})" for t in d['tests']]
    L += ['', '## Matching table', '', d['candidates_note'], '']
    L += table(['Id', 'Candidate', 'Covers', 'Assumes', 'Needs from outside'],
               [[c['id'], c['name'], c['covers'], c['assumes'], c['needs']] for c in d['candidates']])
    L += picks(d)
    L += ['', '## Examples walked', '']
    for i, e in enumerate(d['examples'], 1):
        s = f"{i}. \"{e['words']}\" Store: {' '.join(e['store'])} {e['shows']}"
        if e.get('variant'):
            s += f" Variant: {e['variant']}"
        L.append(s)
    L += ['', '## Settled decisions', '']
    L += [f"- {x['text']} ({x['by']}, {x['date']})" for x in d['decisions']]
    L += ['', '## Declared gaps', ''] + [f'- {g}' for g in d['gaps']] + ['']
    return '\n'.join(L)


def main():
    raw = open(SRC, 'rb').read()
    digest = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw)
    known = {c['id'] for c in d['candidates']}
    bad = [(j['id'], c) for j in d['jobs'] for c in j['candidates'] if c not in known]
    if bad:
        sys.exit(f'Unknown candidate ids in jobs: {bad}')
    outs = {'DECLARATION.md': declaration(d, digest), 'SPEC.md': spec(d, digest)}
    ok = True
    for name, text in outs.items():
        path = os.path.join(ROOT, name)
        if '--check' in sys.argv:
            cur = open(path, encoding='utf-8').read() if os.path.exists(path) else None
            good = cur == text
            ok &= good
            print(('OK        ' if good else 'STALE     ') + name)
        else:
            open(path, 'w', encoding='utf-8').write(text)
            print('wrote     ' + name)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

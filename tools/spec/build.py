#!/usr/bin/env python3
"""Build DECLARATION.md, SPEC.md and engine/DESIGN.md from spec/project.json, the single source.

Usage (from the repository root):
  python3 tools/spec/build.py          write the three files
  python3 tools/spec/build.py --check  report whether they match the source

Each generated file records the SHA-256 of spec/project.json it was built from,
so a cold reader can tell in one step whether a view is current.
Python 3, standard library only.
"""
import hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'spec', 'project.json')


def stamp(digest, as_of):
    return (f'*Generated from `spec/project.json` (sha256 `{digest}`), as of {as_of}. '
            'Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*')


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    out += ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]
    return out


def bullets(items):
    return [f'- {x}' for x in items]


def numbered(items):
    return [f'{i}. {x}' for i, x in enumerate(items, 1)]


def declaration(d, digest):
    dec = d['declaration']
    L = ['# Declaration', '',
         "The owner's picture of the project on one screen. Detail lives in [SPEC.md](SPEC.md).",
         stamp(digest, d['as_of']), '', '## Thesis', '']
    L += '\n\n'.join(dec['thesis']).split('\n')
    L += ['', '## Nouns (agreed readings)', ''] + table(['Term', 'Reading'], dec['nouns'])
    L += ['', '## Flows', '', 'How a question runs. The diagram is in [SPEC.md](SPEC.md#diagram).', ''] + numbered(dec['flows'])
    L += ['', '## Bounds', ''] + bullets(dec['bounds']) + ['']
    return '\n'.join(L)


def spec(d, digest):
    L = ['# Spec', '',
         "The detailed record. For the one-screen picture, read [DECLARATION.md](DECLARATION.md).",
         stamp(digest, d['as_of']), '', '## Briefing', ''] + bullets(d['briefing'])
    L += ['', '## Index', ''] + table(['Store', 'Holds', 'How to reach'],
                                      [[i['store'], i['holds'], i['reach']] for i in d['index']])
    L += ['', '## Diagram', '', '```mermaid'] + d['diagram'] + ['```']
    L += ['', '## Why the design is this way', '', d['reasons_note'], ''] + bullets(d['reasons'])
    L += ['', '## Theories that cover the design', '', d['cover_note'], '']
    L += table(['Problem', 'Theory', 'What it gives'], d['cover'])
    L += ['', 'What the theories leave over:', ''] + bullets(d['cover_left'])
    L += ['', '## Settled while building the language', '', d['settled_note'], ''] + bullets(d['settled'])
    L += ['', '## Worked out by Claude, not agreed', '', d['not_agreed_note'], ''] + bullets(d['not_agreed'])
    L += ['', '## Open questions', ''] + numbered(d['open'])
    L += ['', '## How we got here', ''] + table(['Date', 'Step', 'What became of it'], d['timeline'])
    L += ['', '## Earlier designs, and what is worth keeping', '']
    for s in d['set_aside']:
        L += [f"**{s['what']}.** {s['why']}", '', f"Worth keeping: {s['keep']}", '']
    L += [f"**Withdrawn drafts.** {d['withdrawn']}", '']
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


def job_lines(d):
    out = []
    for j in d['jobs']:
        out.append(f"{j['id']}. {j['text']}")
        out += [f'   - {s}' for s in j.get('sub', [])]
    return out


def design(d, digest):
    k, m, names = d['picks'], d['milestone'], {j['id']: j['name'] for j in d['jobs']}
    gone = [x for x in d['decisions'] if x['status'] in ('replaced', 'done')]
    L = ['# Design of the built engine', '',
         'What the engine in this folder was made to do, and what fills it. How to run it: [README.md](README.md).',
         stamp(digest, d['as_of']), '',
         '> Built for the goal as it stood before 2026-12-28. What becomes of it under the '
         '[current design](../DECLARATION.md) is an open question.', '',
         '## What it was made for', '', ' '.join(d['original_thesis']), '']
    L += bullets(d['method'])
    L += ['', f"**Last milestone:** {m['goal']} Status: {m['status']}."]
    L += ['', '## The ten jobs', ''] + job_lines(d) + [''] + mermaid(d)
    L += ['', '### What goes in and out', '',
          'Each job has a fixed input and output, so whatever fills it can be swapped.', '']
    L += table(['Job', 'Takes in', 'Gives out'],
               [[f"{j['id']} {j['name']}", j['takes'], j['gives']] for j in d['jobs']])
    L += ['', '### Words used', ''] + table(['Term', 'Reading'], d['nouns'])
    L += ['', '## Machine parts', '']
    L += table(['#', 'Part', 'Jobs'], [[p['id'], p['text'], ', '.join(p['jobs'])] for p in d['machine_parts']])
    L += ['', 'Tests run on the machine (not parts of it):', '']
    L += [f"- {t['text']} ({'jobs' if len(t['jobs']) > 1 else 'job'} {', '.join(t['jobs'])})" for t in d['tests']]
    L += ['', '## Theories', '', k['note'], '', k['theory_shell'], '']
    L += table(['Job', 'Pick'], [[f"{t['job']} {names[t['job']]}", t['pick']] for t in k['theories']])
    L += ['', 'The letters stand for:', '']
    L += table(['Id', 'Theory', 'Assumes', 'Needs from outside'],
               [[c['id'], c['name'], c['assumes'], c['needs']] for c in d['candidates'] if c['id'] in k['rendered_candidates']])
    L += ['', f"All {len(d['candidates'])} candidates that were compared, and what each covers, are in `spec/project.json`."]
    L += ['', 'Where the picks work differently from the jobs:', ''] + bullets(k['mismatches'])
    L += ['', 'Open points:', ''] + bullets(k['theory_open'])
    L += ['', '## Software', ''] + table(['For', 'Pick'], [[s['for'], s['pick']] for s in k['software']])
    L += ['', "Claude's assumptions behind these picks, not decided by the owner:", ''] + bullets(k['assumptions'])
    L += ['', 'Open points:', ''] + bullets(k['software_open'])
    L += ['', '## Examples walked', '']
    for i, e in enumerate(d['examples'], 1):
        s = f"{i}. \"{e['words']}\" Store: {' '.join(e['store'])} {e['shows']}"
        L.append(s + (f" Variant: {e['variant']}" if e.get('variant') else ''))
    L += ['', '## Other decisions that stand', '']
    for x in d['decisions']:
        if x in gone or x.get('said_elsewhere'):
            continue
        flag = '**Open again.** ' if x['status'] == 'open again' else ''
        note = f" *{x['note']}*" if x.get('note') else ''
        L.append(f"- {flag}{x['text']} ({x['by']}, {x['date']}){note}")
    said = sum(1 for x in d['decisions'] if x.get('said_elsewhere'))
    L += ['', f'{said} more stand and are already said above or in [README.md](README.md), and {len(gone)} are finished or were replaced. '
          'All of them are in `spec/project.json`, with what replaced them where something did.']
    L += ['', '## Declared gaps', ''] + bullets(d['gaps']) + ['']
    return '\n'.join(L)


def main():
    raw = open(SRC, 'rb').read()
    digest = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw)
    known = {c['id'] for c in d['engine']['candidates']}
    bad = [(j['id'], c) for j in d['engine']['jobs'] for c in j['candidates'] if c not in known]
    if bad:
        sys.exit(f'Unknown candidate ids in jobs: {bad}')
    outs = {'DECLARATION.md': declaration(d, digest), 'SPEC.md': spec(d, digest),
            'engine/DESIGN.md': design(d['engine'], digest)}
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

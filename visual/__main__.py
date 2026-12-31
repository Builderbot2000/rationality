"""python -m visual GRAPH ... See README.md in this folder."""
import argparse
import json
import pathlib
import sys

from language.__main__ import load
from language.form import Rejected

from .gather import gather

HERE = pathlib.Path(__file__).parent


def page(chains):
    """One self-contained page: the drawing, the layout program and the chains."""
    data = json.dumps(chains, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    out = (HERE / 'page.html').read_text(encoding='utf-8')
    return out.replace('/*ELK*/', (HERE / 'vendor' / 'elk.bundled.js').read_text(encoding='utf-8'), 1).replace('/*DATA*/', data, 1)


def main(argv=None):
    top = argparse.ArgumentParser(prog='python -m visual', description='Make a page on which chains of reasoning can be walked through.')
    top.add_argument('graphs', nargs='+', help='files in the common language, each a single graph or a federation')
    top.add_argument('--out', default='walk.html', help='where to write the page (walk.html)')
    o = top.parse_args(argv)
    try:
        chains = []
        for path in o.graphs:
            g = load(path)
            if not g.questions:
                raise ValueError(f'{path}: a graph without a question has no answer to walk to')
            chains += [gather(g, q, pathlib.Path(path).stem, lambda text: print(text, file=sys.stderr)) for q in g.questions]
        pathlib.Path(o.out).write_text(page(chains), encoding='utf-8')
    except (Rejected, ValueError, OSError) as e:
        print(e, file=sys.stderr)
        return 1
    print(f'Wrote {o.out}. Open it in a browser.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

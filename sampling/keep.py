"""Keeping sources: an untouched copy of each, with who, when and where, and the one name by which everyone cites it.

To add a kind of place, write a function that takes the place and returns Kept or None, and add it to PLACES.
"""
import hashlib
import json
import re
import shutil
import subprocess
import time
import unicodedata
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


class Refused(Exception):
    """A source that cannot be kept, with the reason and what to do about it."""


@dataclass
class Kept:
    place: str                                      # its link, or the name of a file handed in
    title: str = ''
    by: str = ''                                    # who publishes it, always in the same words: a journal, or the site's address
    date: str = ''                                  # when it was published: 2026, 2026-12 or 2026-12-30
    text: str = ''                                  # the words of the copy, for reading and checking quotes
    raw: bytes = b''                                # the untouched copy
    ending: str = 'txt'
    also: list = field(default_factory=list)        # other links to the same source
    notes: str = ''                                 # what the place itself warns of, such as a retraction


# ---------- kinds of places

def download(url):
    ask = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; source-keeper)'})
    try:
        with urllib.request.urlopen(ask, timeout=40) as r:
            return r.read(), r.headers.get_content_type(), r.headers.get_content_charset() or 'utf-8'
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise Refused(f'{url} could not be fetched from here ({e}).')


def pmc(place):
    """PubMed Central's open copies of research papers: full text, free, with a note if a paper was retracted."""
    m = re.fullmatch(r'(?:https://(?:pmc\.ncbi\.nlm\.nih\.gov|www\.ncbi\.nlm\.nih\.gov/pmc)/articles/)?(PMC\d+)(?:/.*)?', place)
    if not m:
        return None
    link, store = f'https://pmc.ncbi.nlm.nih.gov/articles/{m[1]}', 'https://pmc-oa-opendata.s3.amazonaws.com'
    found = re.findall(rf'<Key>({m[1]}\.(\d+)/{m[1]}\.\d+)\.json</Key>', download(f'{store}/?list-type=2&prefix={m[1]}.')[0].decode())
    if not found:
        raise Refused(f'{link} has no open copy.')
    name = max(found, key=lambda f: int(f[1]))[0]
    about, raw = json.loads(download(f'{store}/{name}.json')[0]), download(f'{store}/{name}.txt')[0]
    text = raw.decode('utf-8', 'replace')
    dates = [day(*d) for d in re.findall(r'publication date: (\d{4})(?: ([A-Z][a-z]{2}))?(?: (\d{1,2}))?\b', text[:20000])]
    also = [f'https://doi.org/{about["doi"]}'] if about.get('doi') else []
    also += [f'https://pubmed.ncbi.nlm.nih.gov/{about["pmid"]}'] if about.get('pmid') else []
    journal = re.search(r'NLM Title Abbreviation: (.+)', text)
    return Kept(link, about['title'], journal[1].strip() if journal else site(link), min(dates, default=''), text, raw, 'txt', also,
                'RETRACTED: this paper was withdrawn' if about.get('is_retracted') else '')


def web(place):
    """Any page or file on the web that this computer may reach."""
    if not place.startswith('https://'):
        return None
    raw, kind, letters = download(place)
    if kind == 'application/pdf':
        return Kept(place, by=site(place), text=pdf_text(raw), raw=raw, ending='pdf')
    text = raw.decode(letters, 'replace')
    if kind not in ('text/html', 'application/xhtml+xml'):
        return Kept(place, by=site(place), text=text, raw=raw, ending='txt')
    page = Page()
    page.feed(text)
    return Kept(place, ' '.join(page.title.split()), site(place), page.date[:10], page.words(), raw, 'html')


def handed_in(place):
    """A file someone hands in: a book chapter, notes, or a page saved with a browser."""
    path = Path(place)
    if not path.is_file():
        return None
    raw = path.read_bytes()
    if path.suffix == '.pdf':
        return Kept(path.name, path.stem, 'handed in', text=pdf_text(raw), raw=raw, ending='pdf')
    return Kept(path.name, path.stem, 'handed in', text=raw.decode('utf-8', 'replace'), raw=raw, ending='txt')


PLACES = [pmc, web, handed_in]


def site(link):
    return urlsplit(link).netloc.lower().removeprefix('www.')


class Page(HTMLParser):
    """The words of a web page, without its scripts and styles."""
    HIDDEN = {'script', 'style', 'noscript', 'template', 'svg'}
    BREAKS = {'p', 'div', 'br', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'article', 'table'}

    def __init__(self):
        super().__init__()
        self.parts, self.title, self.date, self.inside = [], '', '', []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta' and not self.date and (a.get('property') or a.get('name') or '').lower() in (
                'article:published_time', 'citation_publication_date', 'dcterms.issued', 'dcterms.date', 'date', 'pubdate'):
            self.date = (a.get('content') or '').replace('/', '-')
        if tag in self.HIDDEN or tag == 'title':
            self.inside.append(tag)
        self.parts.append('\n' if tag in self.BREAKS else ' ' if tag in ('td', 'th') else '')

    def handle_endtag(self, tag):
        if tag in self.inside:
            self.inside.remove(tag)
        self.parts.append('\n' if tag in self.BREAKS else '')

    def handle_data(self, data):
        if 'title' in self.inside:
            self.title += data
        elif not self.inside:
            self.parts.append(data)

    def words(self):
        rows = (' '.join(r.split()) for r in ''.join(self.parts).splitlines())
        return '\n'.join(r for r in rows if r)


def pdf_text(raw):
    if not shutil.which('pdftotext'):
        raise Refused('This is a PDF, and pdftotext (from poppler) is not installed here.')
    return subprocess.run(['pdftotext', '-', '-'], input=raw, capture_output=True, check=True).stdout.decode('utf-8', 'replace')


def day(year, month='', date=''):
    months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    return '-'.join([year] + ([f'{months.index(month) + 1:02d}'] if month in months else []) + ([f'{int(date):02d}'] if month and date else []))


# ---------- the copies of one run

def tidy(place):
    """One link for one place, however it was copied."""
    if not re.match(r'https?://', place):
        return place
    u = urlsplit(place)
    query = urlencode([(k, v) for k, v in parse_qsl(u.query) if not k.startswith('utm_')])
    return urlunsplit(('https', u.netloc.lower(), u.path.rstrip('/'), query, ''))


def too_late(date, until):
    """Whether something may have been published after `until`. A date that is not exact counts by its last day."""
    return bool(until) and (not date or date + '-12-31'[len(date) - 4:] > until)


def folder(run):
    return Path(run) / 'copies'


def all_kept(run):
    """{name by which it is cited: its record}, for every source kept in this run."""
    out = {}
    for f in sorted(folder(run).glob('*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        out[r['cite']] = r
    return out


def copy_text(run, record):
    f = folder(run) / f'{record["id"]}.txt'
    return f.read_text(encoding='utf-8') if record['sha256'] and f.exists() else ''


def keep(run, place, name='', by='', date='', seen='', file='', until=''):
    """Keep a source and return its record. `seen`: exact words as another reader reported them, for a page no copy can be had of.
    `file`: the text of the page, saved by other means."""
    place = tidy(place)
    old = next((r for r in all_kept(run).values() if place in [r['place'], *r['also']]), None)
    got = None
    if not (old and old['sha256']):
        try:
            got = handed_in(file) if file else next((k for k in (p(place) for p in PLACES) if k), None)
            if got and file and place != file:
                got.place, got.title, got.by = place, '', site(place)
            if got is None:
                raise Refused(f'"{place}" is neither a link that starts with https:// nor a file.')
            if len(got.text.split()) < 30:
                raise Refused(f'{place} gave almost no text.')
        except Refused as e:
            if not seen:
                raise Refused(f'{e} If you can read it in another way, pass the exact words you saw with --seen "...", '
                              'and --name and --date, or save its text to a file and add --file PATH.')
        if got and not old:                                         # the same paper under another link
            links = [tidy(x) for x in [got.place, *got.also]]
            old = next((r for r in all_kept(run).values() if set(links) & {r['place'], *r['also']}), None)
    got = got or Kept(place, by=site(place))
    r = old or {'cite': '', 'place': got.place, 'also': [], 'title': '', 'by': '', 'date': '', 'fetched': '', 'sha256': '', 'seen': [], 'notes': ''}
    r['title'], r['by'], r['date'] = r['title'] or name or got.title, r['by'] or by or got.by, r['date'] or date or got.date
    r['also'], r['notes'] = sorted({*r['also'], *map(tidy, got.also)}), r['notes'] or got.notes
    if not r['title']:
        raise Refused(f'{place} does not say what it is called. Give --name "Author or publisher, title".')
    if until and too_late(r['date'], until):
        raise Refused(f'{place} may be later than {until} ({r["date"] or "it gives no date; if you know it, give --date"}), so it cannot be used here.')
    if seen and seen not in r['seen']:
        r['seen'].append(seen)
    r['cite'] = r['cite'] or one_line(f'{r["title"].rstrip(".")}{", " + r["date"][:4] if r["date"] else ""}. {r["place"]}')
    r['id'] = hashlib.sha256(r['place'].encode()).hexdigest()[:8]
    folder(run).mkdir(parents=True, exist_ok=True)
    if got.raw and not r['sha256']:
        r['sha256'], r['fetched'] = hashlib.sha256(got.raw).hexdigest(), time.strftime('%Y-%m-%d', time.gmtime())
        (folder(run) / f'{r["id"]}.raw.{got.ending}').write_bytes(got.raw)
        (folder(run) / f'{r["id"]}.txt').write_text(got.text, encoding='utf-8')
    (folder(run) / f'{r["id"]}.json').write_text(json.dumps(r, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return r


def lines(r):
    """What an agent writes to cite a source: who publishes it, the thing itself, and the two together as a reason."""
    by = 'by_' + re.sub(r'[^\w-]+', '-', plain(r['by']).strip()).strip('-')
    return f'source {by} "{one_line(r["by"])}"', f'source s_{r["id"]} "{r["cite"]}"', f'{by} + s_{r["id"]}'


def one_line(text):
    return ' '.join(text.replace('"', "'").split())


# ---------- checking words against a copy

NEAR = 600                                          # how many letters "..." in a quote may stand for


def plain(text):
    """Text without what differs between copies: kinds of quotation marks and dashes, spaces and line ends, capitals."""
    text = unicodedata.normalize('NFKC', text)
    text = re.sub(r'["\u201c\u201d\u201e\u00ab\u00bb\u2018\u2019\u201a`]', "'", text)
    text = re.sub(r'[\u2010-\u2015\u2212]', '-', text).replace('\u00ad', '')
    return ' '.join(text.split()).casefold()


def find(words, text):
    """Where the exact words stand in a text, as (start, end) in its plain form, or None. "..." may skip a little."""
    whole = plain(text)
    parts = [p for p in re.split(r'\s*\[?\.\.\.\]?\s*', plain(words)) if p]
    if sum(len(p.split()) for p in parts) < 3:
        return None
    start = whole.find(parts[0])
    while start >= 0:
        end = start + len(parts[0])
        for p in parts[1:]:
            at = whole.find(p, end, end + NEAR + len(p))
            if at < 0:
                break
            end = at + len(p)
        else:
            return start, end
        start = whole.find(parts[0], start + 1)
    return None


def where_from(run, record, words):
    """'copy' if the words stand in the untouched copy, 'seen' if only another reader reported them, '' if neither."""
    text = copy_text(run, record)
    if text:
        return 'copy' if find(words, text) else ''
    return 'seen' if any(find(words, s) for s in record['seen']) else ''


def around(run, record, words, wide=350):
    """The words with what stands around them, so that a reader can judge them in their setting."""
    text = plain(copy_text(run, record))
    at = find(words, text) if text else None
    return f'...{text[max(0, at[0] - wide):at[0]]}>>>{text[at[0]:at[1]]}<<<{text[at[1]:at[1] + wide]}...' if at else ''


def cites(run, record, other):
    """Whether the copy of one source names another: by link, by the number of the paper, or by its whole title."""
    text = plain(copy_text(run, record))
    marks = [x.split('doi.org/')[-1] if 'doi.org/' in x else x.rsplit('/', 1)[-1] if 'ncbi' in x else x for x in [other['place'], *other['also']]]
    title = plain(other['title'])
    return bool(text) and (any(plain(m) in text for m in marks if len(m) > 6) or len(title.split()) > 4 and title.rstrip('.') in text)

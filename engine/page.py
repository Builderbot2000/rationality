"""The page that operates the machine: served to this computer only, or saved as one file for reading."""
import base64
import json
import os
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .__main__ import OPERATIONS
from .exact import Refused

PAGE = os.path.join(os.path.dirname(__file__), 'page.html')
MOST_BYTES = 50_000_000


def state(machine):
    look = machine.overview()
    return {**look, 'maps': {a['id']: machine.maps(a['id']) for a in look['arguments']}}


def html(saved=None):
    with open(PAGE, encoding='utf-8') as f:
        page = f.read()
    data = json.dumps(saved, ensure_ascii=False).replace('<', '\\u003c')
    return page.replace('<script type="application/json" id="saved">null</script>',
                        f'<script type="application/json" id="saved">{data}</script>')


def save(machine, path):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html(state(machine)))


def serve(machine, port, open_browser=True):
    lock = threading.Lock()
    hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}

    class Handler(BaseHTTPRequestHandler):
        def answer(self, code, body, kind='application/json'):
            raw = body.encode() if isinstance(body, str) else json.dumps(body, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header('Content-Type', f'{kind}; charset=utf-8')
            self.send_header('Content-Length', str(len(raw)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(raw)

        def ours(self):
            # Other web pages must not reach the machine through the user's browser: the address must be this
            # computer's own, and a change must arrive as JSON, which browsers do not let other sites send here.
            if self.headers.get('Host') in hosts:
                return True
            self.answer(403, {'refused': 'This page answers only on this computer.'})

        def do_GET(self):
            if not self.ours():
                return
            if self.path == '/':
                return self.answer(200, html(), 'text/html')
            if self.path == '/state':
                with lock:
                    return self.answer(200, state(machine))
            self.answer(404, {'refused': 'There is nothing here.'})

        def do_POST(self):
            if not self.ours():
                return
            size = int(self.headers.get('Content-Length') or 0)
            if self.path != '/do' or self.headers.get('Content-Type') != 'application/json' or size > MOST_BYTES:
                return self.answer(400, {'refused': 'This is not a request the page makes.'})
            try:
                given = json.loads(self.rfile.read(size))
                do, upload = given.pop('do'), given.pop('upload', None)
                if do not in OPERATIONS:
                    raise Refused(f"'{do}' is not an operation.")
                with lock, tempfile.TemporaryDirectory() as d:
                    if upload:
                        given['file'] = os.path.join(d, os.path.basename(upload['name']) or 'file')
                        with open(given['file'], 'wb') as f:
                            f.write(base64.b64decode(upload['data']))
                    self.answer(200, getattr(machine, do)(**given, via='page'))
            except (Refused, TypeError, KeyError, ValueError) as e:
                self.answer(400, {'refused': str(e)})

        def log_message(self, *a):
            pass

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    print(f'The machine is at http://localhost:{port}  (Ctrl+C stops it)')
    if open_browser:
        threading.Timer(0.3, webbrowser.open, [f'http://localhost:{port}']).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass

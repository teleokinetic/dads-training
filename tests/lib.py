# Shared by check.py and reliability.py: a small web server that can misbehave
# like gym wifi or a half-finished deploy, and the two browser engines.
import json, os, re, threading, time, mimetypes, email.utils
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
KEY = 'dad-state-v1'


class Site:
    """Serves a folder. edits: {file: fn(text)} changes a file on the way out.
    hang / down / slow: regex of paths that never answer / drop / wait 1 s."""

    def __init__(self, root, port=0):
        self.root, self.edits, self.hang, self.down, self.log = root, {}, None, None, []
        self.stamp, self.stamps, self.release = time.time() - 86400, {}, threading.Event()
        self.polite = False   # answer 503 instead of cutting the line: that crashes the Linux build of Safari's engine
        self.program = os.path.join(HERE, 'program-fixture.js')   # None: his real program.js
        site = self

        class H(BaseHTTPRequestHandler):
            protocol_version = 'HTTP/1.1'

            def log_message(self, *a): pass

            def do_GET(self):
                path = self.path.split('?')[0].lstrip('/') or 'index.html'
                site.log.append(path)
                if site.down and re.search(site.down, path):
                    if site.polite: self.send_response(503); self.send_header('Content-Length', '0'); self.end_headers(); return
                    self.close_connection = True; self.connection.close(); return
                if site.hang and re.search(site.hang, path):
                    site.release.wait(60); self.send_response(503); self.send_header('Content-Length', '0'); self.end_headers(); return
                full = os.path.normpath(os.path.join(site.root, path))
                if not full.startswith(site.root) or not os.path.isfile(full):
                    self.send_response(404); self.send_header('Content-Length', '0'); self.end_headers(); return
                body = open(site.program if site.program and path == 'program.js' else full, 'rb').read()
                if path in site.edits: body = site.edits[path](body.decode()).encode()
                kind = {'.webmanifest': 'application/manifest+json', '.js': 'text/javascript', '.woff2': 'font/woff2'}.get(os.path.splitext(path)[1]) or mimetypes.guess_type(path)[0] or 'application/octet-stream'
                code, rng = 200, self.headers.get('Range')
                head = {}
                if rng:
                    a, b = re.match(r'bytes=(\d+)-(\d*)', rng).groups(); a = int(a); b = int(b) if b else len(body) - 1
                    head['Content-Range'] = f'bytes {a}-{b}/{len(body)}'; body = body[a:b + 1]; code = 206
                self.send_response(code)
                self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body)))
                self.send_header('Accept-Ranges', 'bytes'); self.send_header('Cache-Control', 'max-age=0')
                self.send_header('Last-Modified', email.utils.formatdate(site.stamps.get(path, site.stamp), usegmt=True))
                for k, v in head.items(): self.send_header(k, v)
                self.end_headers()
                try: self.wfile.write(body)
                except OSError: pass

        class S(ThreadingHTTPServer):
            daemon_threads = True
            def handle_error(self, *a): pass
        self.http = S(('127.0.0.1', port), H)
        self.url = f'http://localhost:{self.http.server_port}/'
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def close(self): self.release.set(); self.http.shutdown(); self.http.server_close()


def launch(p, engine):
    """chrome uses CHROME (or Google Chrome); webkit uses WEBKIT (or playwright's own)."""
    if engine == 'chrome':
        path = os.environ.get('CHROME') or next((x for x in ('/usr/bin/google-chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if os.path.exists(x)), None)
        return p.chromium.launch(executable_path=path)
    path = os.environ.get('WEBKIT')
    return p.webkit.launch(executable_path=path) if path else p.webkit.launch()


def state(**k): return {'v': 1, 'log': [], 'goals': {}, 'theme': '', 'active': None, **k}

#!/usr/bin/env python3
"""Lab replika ASIS CI3 login (CVE-2024-45622) untuk validasi template nuclei.

3 mode, bind 127.0.0.1 saja:
  8099 vuln    — POST /asispanel/login/cek dengan username mengandung '#' / '--' →
                 303 ke /asispanel/home (auth bypass), password bebas.
  8100 patched — semua login divalidasi normal: 200 halaman login, tidak pernah bypass.
  8101 decoy   — POST selalu 200 dengan kata 'Logout' di body (umpan untuk uji false positive).

Bukan aplikasi ASIS asli; hanya replika perilaku HTTP (status/redirect/cookie/body) yang
dipakai template untuk memutuskan match. Tidak ada query SQL dijalankan.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Thread
from urllib.parse import parse_qs

LOGIN_HTML = """<!DOCTYPE html>
<html><head><title>ASIS | Aplikasi Sistem Sekolah </title></head>
<body class="hold-transition login-page">
<div class="login-box"><div class="login-logo"><b>ASIS</b> | Aplikasi Sistem Sekolah</div>
<form action="/asispanel/login/cek" method="post">
<input type="text" name="username" class="form-control" placeholder="Username">
<input type="password" name="password" class="form-control" placeholder="Password">
<button type="submit" name="submit" value="LOGIN">LOGIN</button>
</form></div>
<img src="/asispanel/assets/dist/img/bg.jpg">
</body></html>"""

HOME_HTML = """<!DOCTYPE html>
<html><head><title>Dashboard | ASIS | Aplikasi Sistem Sekolah </title></head>
<body><div class="main-header"><span class="logo">ASIS</span>
<a href="/asispanel/logout">Logout</a></div>
<div class="content"><h1>Dashboard</h1><p>Selamat datang, Administrator</p></div>
</body></html>"""


def handler_for(mode):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            sys.stderr.write("[%s] %s\n" % (mode, a[0] % a[1:] if len(a) > 1 else a))

        def _send(self, code, body, headers=None):
            data = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.send_header("Content-Type", "text/html; charset=UTF-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/asispanel", "/asispanel/"):
                self._send(200, LOGIN_HTML, {"Set-Cookie": "ci_session=labdeadbeef; path=/; HttpOnly"})
            elif path == "/asispanel/home":
                if mode == "vuln" and "ci_session=labauth" in (self.headers.get("Cookie") or ""):
                    self._send(200, HOME_HTML)
                else:
                    self._send(302, "", {"Location": "/asispanel/login"})
            elif path == "/asispanel/login":
                self._send(307, "", {"Location": "/asispanel/"})
            else:
                self._send(404, "<html><title>ASIS - 404</title><body>ASIS - 404</body></html>")

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length).decode("utf-8", "replace")
            form = parse_qs(raw)
            user = (form.get("username") or [""])[0]
            injected = any(t in user for t in ("'#", "'--", "'||", "'=' 'or'", "or 1=1", "or 0=0"))

            if self.path.split("?")[0] != "/asispanel/login/cek":
                self._send(404, "<html><title>ASIS - 404</title><body>ASIS - 404</body></html>")
                return

            if mode == "vuln" and injected:
                self._send(303, "", {
                    "Location": "/asispanel/home",
                    "Set-Cookie": "ci_session=labauth; path=/; HttpOnly",
                })
            elif mode == "decoy":
                # umpan: tidak ada bypass, tapi body memuat kata 'Logout'
                self._send(200, LOGIN_HTML.replace("</body></html>", "<a href='/x'>Logout</a></body></html>"))
            else:
                self._send(200, LOGIN_HTML.replace(
                    "<form", "<div class='alert'>Username atau Password salah</div><form"))

    return Handler


if __name__ == "__main__":
    servers = []
    for port, mode in [(8099, "vuln"), (8100, "patched"), (8101, "decoy")]:
        srv = ThreadingHTTPServer(("127.0.0.1", port), handler_for(mode))
        Thread(target=srv.serve_forever, daemon=True).start()
        servers.append(srv)
        print(json.dumps({"mode": mode, "url": "http://127.0.0.1:%d" % port}), flush=True)
    try:
        Event().wait()
    except KeyboardInterrupt:
        for s in servers:
            s.shutdown()

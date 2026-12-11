"""add.py로 올린 페이지(.collect/pages.json)를 집 PC 웹앱으로 보여 주는 작은 서버(Tailscale 안에서만 열림, 토큰 0).

주소: http://100.72.175.24:8801/<앱 id>/   예약 작업 AppHubServe가 늘 켜 둠(install.ps1)
원본 파일을 열 때마다 새로 읽으므로, 파일만 고치면 바로 반영(올리기 없음).
  pages.json: "src": 프로젝트 폴더 기준 HTML 경로, "files": {"이름": "경로"} = 그 앱 주소 밑에 같이 열 파일
  src 파일과 같은 폴더의 그림·영상도 열림. 그 밖의 파일은 안 열림.
"""
import html
import json
import mimetypes
import re
import subprocess
import sys
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent                    # orca/projects
HOST, PORT = "100.72.175.24", 8801    # 이 주소로만 열어 Tailscale 밖에서는 안 보임
HUB = "https://jogong5-bot.github.io/app-hub/"
MEDIA = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".mp4", ".webm", ".mp3", ".m4a"}


def apps():
    data = json.loads((ROOT / ".collect" / "pages.json").read_text(encoding="utf-8"))
    return {k: {"id": k, **v} for k, v in data.items()}


def page(a, src):
    """아티팩트용 조각 HTML에 웹앱 머리(화면 폭·아이콘·홈 화면 이름)를 붙임."""
    t = src.read_text(encoding="utf-8-sig")
    name = html.escape(a["name"], quote=True)
    head = '<meta charset="utf-8">'
    if 'name="viewport"' not in t:
        head += '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
    head += (f'<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="{name}">'
             '<link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">'
             '<link rel="manifest" href="app.webmanifest">')
    if re.match(r"\s*<!doctype", t, re.I):
        return re.sub(r"<head[^>]*>", lambda m: m[0] + head, t, count=1, flags=re.I)
    return f'<!doctype html><html lang="ko"><head>{head}<style>body{{margin:0}}</style></head><body>\n{t}\n</body></html>'


def manifest(a):
    return json.dumps({"name": a["name"], "short_name": a["name"], "start_url": "./", "scope": "./", "display": "standalone",
                       "background_color": "#FFFFFF", "theme_color": "#FFFFFF",
                       "icons": [{"src": f"icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]},
                      ensure_ascii=False)


def find(a, rest):
    """앱 주소 밑의 파일 → 실제 경로(열면 안 되는 것은 None)."""
    m = re.fullmatch(r"icon-(180|192|512)\.png", rest)
    if m:
        return ROOT / "icons" / f"{a['id']}-{m[1]}.png"
    if rest in a.get("files", {}):
        return BASE / a["files"][rest]
    folder = (BASE / a["src"]).resolve().parent
    p = (folder / rest).resolve()
    return p if p.suffix.lower() in MEDIA and p.is_relative_to(folder) else None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60

    def log_message(self, *a):
        pass

    def send(self, code, body=b"", ctype="text/plain; charset=utf-8", **headers):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        for k, v in headers.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        """앱에서 입력 받기: pages.json 의 "api": 스크립트 경로 가 있는 앱만. POST /<id>/api/<이름> (본문 JSON)
        → python -I -X utf8 <스크립트> <이름>, 본문은 stdin, 답은 그 스크립트의 stdout(JSON).
        다른 웹페이지가 몰래 보내지 못하게: 주소가 이 서버이고 JSON 머리글일 때만(브라우저는 남의 페이지에서 JSON을 허락 없이 못 보냄)."""
        path = unquote(urlsplit(self.path).path).lstrip("/")
        m = re.fullmatch(r"([\w-]+)/api/([a-z_]{1,20})", path)
        try:
            a = apps().get(m[1]) if m else None
            if not a or not a.get("api"):
                self.close_connection = True
                return self.send(404, "없는 앱이야".encode())
            n = int(self.headers.get("Content-Length") or 0)
            if not 0 <= n <= 65536:
                self.close_connection = True
                return self.send(413, "너무 커".encode())
            body = self.rfile.read(n) if n else b"{}"
            here = f"{HOST}:{self.server.server_port}"
            if (self.headers.get("Host") != here or not (self.headers.get("Content-Type") or "").startswith("application/json")
                    or self.headers.get("Origin") not in (None, f"http://{here}")):
                return self.send(403, "거절".encode())
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(BASE / a["api"]), m[2]], input=body,
                               capture_output=True, timeout=60, cwd=BASE / a["api"].split("/")[0],
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            out = r.stdout.strip() or json.dumps({"ok": False, "msg": "답 없음"}).encode()
            self.send(200, out, "application/json; charset=utf-8")
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception as e:
            self.send(500, json.dumps({"ok": False, "msg": f"오류: {type(e).__name__}"}).encode(), "application/json")

    def do_GET(self):
        path = unquote(urlsplit(self.path).path).lstrip("/")
        if not path:
            return self.send(302, Location=HUB)
        id_, slash, rest = path.partition("/")
        try:
            a = apps().get(id_)
            if not a:
                return self.send(404, "없는 앱이야".encode())
            if not slash:
                return self.send(302, Location=f"/{id_}/")
            if rest == "app.webmanifest":
                return self.send(200, manifest(a).encode(), "application/manifest+json")
            f = find(a, rest) if rest else BASE / a["src"]
            if not f or not f.is_file():
                return self.send(404, "없는 파일이야".encode())
            stamp = formatdate(f.stat().st_mtime, usegmt=True)
            if self.headers.get("If-Modified-Since") == stamp and "Range" not in self.headers:
                return self.send(304, Last_Modified=stamp)
            if not rest:
                return self.send(200, page(a, f).encode(), "text/html; charset=utf-8", Last_Modified=stamp)
            body = f.read_bytes()
            ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
            if m and (m[1] or m[2]):      # 아이폰은 영상을 조각으로 달라고 함
                n = len(body)
                lo, hi = (int(m[1]), min(int(m[2] or n - 1), n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1)
                if lo > hi:
                    return self.send(416, Content_Range=f"bytes */{n}")
                return self.send(206, body[lo:hi + 1], ctype, Content_Range=f"bytes {lo}-{hi}/{n}", Accept_Ranges="bytes")
            self.send(200, body, ctype, Last_Modified=stamp, Accept_Ranges="bytes")
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception as e:
            self.send(500, f"오류: {type(e).__name__}".encode())


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    ThreadingHTTPServer.allow_reuse_address = False   # 두 개가 같이 켜지지 않게
    ThreadingHTTPServer.daemon_threads = True
    ThreadingHTTPServer((HOST, port), Handler).serve_forever()

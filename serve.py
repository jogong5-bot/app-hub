"""add.py로 올린 페이지(.collect/pages.json)를 집 PC 웹앱으로 보여 주는 작은 서버(Tailscale 안에서만 열림, 토큰 0).

주소: http://100.72.175.24:8801/<앱 id>/   예약 작업 AppHubServe가 늘 켜 둠(install.ps1)
원본 파일을 열 때마다 새로 읽으므로, 파일만 고치면 바로 반영(올리기 없음).
  pages.json: "src": 프로젝트 폴더 기준 HTML 경로, "files": {"이름": "경로"} = 그 앱 주소 밑에 같이 열 파일
  src 파일과 같은 폴더의 그림·영상도 열림. 그 밖의 파일은 안 열림.
  "proxy": "http://127.0.0.1:<포트>" = 제 파이썬 서버가 있는 앱. GET /<id>/api/... 를 그 서버로 넘김(페이지는 api 를 상대 주소로 부를 것)
"""
import html
import json
import mimetypes
import re
import subprocess
import sys
from datetime import datetime
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlsplit
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent                    # orca/projects
HOST, PORT = "100.72.175.24", 8801    # 이 주소로만 열어 Tailscale 밖에서는 안 보임
HUB = "https://jogong5-bot.github.io/app-hub/"
# 12/13 보안 주소(https): 테일스케일 serve 가 https://home.tail3784cb.ts.net:8443 → 127.0.0.1:8801 로 넘김(브라우저 위치 쓰려면 https 필요).
# 테일스케일은 제 100.x 주소로 되돌아오지 못해 127.0.0.1 에도 같이 엶(밖에서는 안 보임). 끄기: tailscale serve --https=8443 off
TS_HOST = "home.tail3784cb.ts.net:8443"
CROSS = {"https://tokyo-c0b420.pages.dev": {"my-schedule/api/here"}}   # 다른 사이트가 보내도 되는 곳(12/14 도쿄 앱 위치)
SAMPLE = {".html", ".css", ".js", ".woff", ".woff2", ".ttf", ".otf", ".pdf", ".pptx", ".docx", ".xlsx", ".csv", ".srt", ".json", ".glb", ".zip"}
MEDIA = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".mp4", ".webm", ".mp3", ".m4a"}


def apps():
    data = json.loads((ROOT / ".collect" / "pages.json").read_text(encoding="utf-8"))
    return {k: {"id": k, **v} for k, v in data.items()}

GROUP = {"aca2000-auto": "학원", "buy-reminder": "일정·데이트", "toeic": "토익", "ootd-cafe-watch": "tongue",
         "claude.md": "팀뷰", "appstore-app": "Dumb 앱"}


def mine():
    """숨김(--hidden) 페이지 목록. 공개 모아보기엔 제목을 못 넣으니 Tailscale 안 이 서버에서만 보여 줌(12/12)."""
    groups = {}
    for a in apps().values():
        f = BASE / a["src"]
        if a.get("hidden") and not a.get("desk_only") and f.is_file():
            g = a["src"].split("/")[0]
            groups.setdefault(GROUP.get(g, g), []).append((f.stat().st_mtime, a))
    rows = []
    try:  # 밖 주소 중 나만 볼 링크(비밀 링크 등). .collect/ 는 git 밖(12/12)
        for g, items in json.loads((ROOT / ".collect" / "links.json").read_text(encoding="utf-8")).items():
            rows.append(f"<h2>{html.escape(g)}</h2><ul>" + "".join(
                f'<li><a href="{html.escape(a["url"])}"><span>{html.escape(a.get("emoji") or "🔗")} {html.escape(a["name"])}</span>'
                f'<small>{html.escape(a.get("desc") or "")}</small></a></li>' for a in items) + "</ul>")
    except (OSError, ValueError):
        pass
    for g, items in sorted(groups.items(), key=lambda kv: -max(m for m, _ in kv[1])):
        rows.append(f"<h2>{html.escape(g)}</h2><ul>")
        for m, a in sorted(items, key=lambda x: -x[0]):
            t = datetime.fromtimestamp(m); d = f"{t.month}/{t.day}"
            rows.append(f'<li><a href="/{html.escape(a["id"])}/"><span>{html.escape(a.get("emoji") or "📄")} {html.escape(a["name"])}</span>'
                        f'<small>{html.escape(a.get("desc") or "")} {d}</small></a></li>')
        rows.append("</ul>")
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>나만 보기</title>
<style>:root{{--bg:#f4f5f3;--card:#fff;--ink:#1c211e;--sub:#656d68;--line:#dfe3df}}
@media(prefers-color-scheme:dark){{:root{{--bg:#121513;--card:#1b1f1d;--ink:#e9ede9;--sub:#9aa39d;--line:#2d3330}}}}
html{{-webkit-tap-highlight-color:transparent;-webkit-text-size-adjust:100%}}a{{touch-action:manipulation}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.4 system-ui,sans-serif;padding:16px max(16px,env(safe-area-inset-right)) 32px max(16px,env(safe-area-inset-left))}}
main{{max-width:1500px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:4px 20px}}
h1{{font-size:20px;margin:4px 0 4px;grid-column:1/-1}}h1+p{{grid-column:1/-1;margin:0 0 8px;color:var(--sub);font-size:14px}}
section{{min-width:0}}h2{{font-size:14px;color:var(--sub);margin:14px 0 6px}}ul{{list-style:none;margin:0;padding:0;display:grid;gap:6px}}
li a{{display:flex;flex-direction:column;gap:2px;padding:12px 14px;background:var(--card);border:1px solid var(--line);border-radius:12px;color:inherit;text-decoration:none}}
li a:active{{transform:scale(.98)}}small{{color:var(--sub);font-size:13px}}</style></head>
<body><main><h1>🔒 나만 보기</h1><p>모아보기에 못 올리는 숨김 페이지·비밀 링크. 집 PC가 켜져 있을 때만 열림.</p>
{"".join(rows).replace("<h2>", "<section><h2>").replace("</ul>", "</ul></section>") or "<p>숨김 페이지 없음</p>"}</main></body></html>"""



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
    if not p.is_relative_to(folder):
        return None
    if p.suffix.lower() in MEDIA:
        return p
    # pages.json "samples": ["kmong/sample"] = 그 밑의 견본(페이지·PDF·문서)도 열기(12/22 승인판 견본 링크)
    shared = any(rest.startswith(s) for s in a.get("samples", []))
    return p if shared and p.suffix.lower() in SAMPLE else None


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

    def proxy(self, base, rest):
        """GET /<id>/api/... → 그 앱의 127.0.0.1 서버(같은 PC 안에서만). 요약·풀이 만들기는 몇 분 걸릴 수 있어 넉넉히 기다림."""
        if not re.fullmatch(r"http://127\.0\.0\.1:\d{2,5}", base):
            return self.send(403, "거절".encode())
        q = urlsplit(self.path).query
        try:
            with urlopen(f"{base}/{quote(rest)}" + (f"?{q}" if q else ""), timeout=900) as r:
                body, code, ctype = r.read(), r.status, r.headers.get("Content-Type", "application/json")
        except HTTPError as e:
            body, code, ctype = e.read(), e.code, e.headers.get("Content-Type", "application/json")
        except (URLError, OSError):
            body, code, ctype = json.dumps({"error": "앱 서버가 꺼져 있어요(10분 안에 다시 켜짐)"}, ensure_ascii=False).encode(), 502, "application/json; charset=utf-8"
        self.send(code, body, ctype)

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
            lim = min(int(a.get("api_max") or 65536), 8 << 20)   # 사진 올리는 앱만 pages.json "api_max"로 늘림(최대 8MB)
            if not 0 <= n <= lim:
                self.close_connection = True
                return self.send(413, "너무 커".encode())
            body = self.rfile.read(n) if n else b"{}"
            here = f"{HOST}:{self.server.server_port}"
            ok = {here: f"http://{here}", TS_HOST: f"https://{TS_HOST}", f"127.0.0.1:{self.server.server_port}": None}
            host = self.headers.get("Host")
            origin = self.headers.get("Origin")
            # 12/14 도쿄 여행 앱(공개 사이트)이 내 위치만 보냄: 이 주소·이 api 하나만, 글 형식(text/plain)이라 미리 묻기(preflight) 없음
            cross = origin in CROSS and path in CROSS[origin] and host == TS_HOST
            if not cross and (host not in ok or not (self.headers.get("Content-Type") or "").startswith("application/json")
                    or origin not in (None, ok[host])):
                return self.send(403, "거절".encode())
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(BASE / a["api"]), m[2]], input=body,
                               capture_output=True, timeout=60, cwd=BASE / a["api"].split("/")[0],
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            out = r.stdout.strip() or json.dumps({"ok": False, "msg": "답 없음"}).encode()
            self.send(200, out, "application/json; charset=utf-8", **({"Access-Control-Allow-Origin": origin} if cross else {}))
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
            if path == "mine/":
                return self.send(200, mine().encode(), "text/html; charset=utf-8")
            a = apps().get(id_)
            if not a:
                return self.send(404, "없는 앱이야".encode())
            if not slash:
                return self.send(302, Location=f"/{id_}/")
            if rest == "app.webmanifest":
                return self.send(200, manifest(a).encode(), "application/manifest+json")
            if a.get("proxy") and rest.startswith("api/"):    # 제 서버가 있는 앱(pages.json "proxy": "http://127.0.0.1:포트"): 읽기 api만 넘김
                return self.proxy(a["proxy"], rest)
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
    main = ThreadingHTTPServer((HOST, port), Handler)
    import threading
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever, daemon=True).start()
    main.serve_forever()

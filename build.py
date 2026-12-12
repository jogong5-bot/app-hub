"""apps.json 을 읽어 아이콘(icons/)과 앱별 홈화면 바로가기(a/<id>/)를 만든다.

사용: python -I build.py
"""
import html
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EMOJI_FONT = "C:/Windows/Fonts/seguiemj.ttf"
TEXT_FONT = "C:/Windows/Fonts/malgunbd.ttf"
TEXT_FONT_FALLBACK = "C:/Windows/Fonts/malgun.ttf"
KINDS = {"web", "homepc", "artifact"}
KIND_NOTE = {
    "web": "",
    "homepc": "집 PC와 휴대폰 Tailscale이 켜져 있어야 열려요.",
    "artifact": "claude.ai 로그인이 필요해요.",
}

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow가 없어요: python -m pip install pillow")


# ---------- 확인 ----------
def load():
    data = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    apps = data["apps"]
    seen_id, seen_url, problems = set(), set(), []
    for a in apps:
        for key in ("id", "name", "emoji", "color", "kind", "url", "desc", "project", "status"):
            if not a.get(key):
                problems.append(f"{a.get('id', '?')}: '{key}' 칸이 비었어요")
        if a.get("kind") not in KINDS:
            problems.append(f"{a.get('id')}: kind는 web/homepc/artifact 중 하나")
        if a.get("status") not in ("active", "archive"):
            problems.append(f"{a.get('id')}: status는 active/archive 중 하나")
        if a.get("status") == "archive" and not a.get("archive_reason"):
            problems.append(f"{a.get('id')}: 보관하면 archive_reason을 적어 주세요")
        if a.get("id") in seen_id:
            problems.append(f"{a.get('id')}: id 중복")
        if a.get("url") in seen_url:
            problems.append(f"{a.get('id')}: 주소 중복 {a.get('url')}")
        seen_id.add(a.get("id"))
        seen_url.add(a.get("url"))
    if problems:
        sys.exit("apps.json 확인 필요:\n- " + "\n- ".join(problems))
    return data


# ---------- 아이콘 ----------
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c, t, k):
    return tuple(round(c[i] + (t[i] - c[i]) * k) for i in range(3))


def draw_glyph(canvas, emoji, name, size):
    d = ImageDraw.Draw(canvas)
    center = (size / 2, size / 2 + size * 0.02)
    try:
        font = ImageFont.truetype(EMOJI_FONT, int(size * 0.56))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text(center, emoji.replace("\ufe0f", ""), font=font, embedded_color=True, anchor="mm")
        if layer.getbbox() is None:
            raise ValueError("빈 그림")
        canvas.alpha_composite(layer)
        return
    except Exception:
        pass
    path = TEXT_FONT if Path(TEXT_FONT).exists() else TEXT_FONT_FALLBACK
    font = ImageFont.truetype(path, int(size * 0.5))
    d.text(center, name.strip()[0], font=font, fill=(255, 255, 255, 255), anchor="mm")


def make_icon(color, emoji, name, rounded, art=None):
    big = 1024
    base = hex_rgb(color)
    top, bottom = mix(base, (255, 255, 255), 0.18), mix(base, (0, 0, 0), 0.12)
    grad = Image.new("RGBA", (1, big))
    for y in range(big):
        grad.putpixel((0, y), mix(top, bottom, y / (big - 1)) + (255,))
    bg = grad.resize((big, big))
    if art:                                # 직접 그린 아이콘(art/<id>.png)이 있으면 그걸로
        bg = Image.open(art).convert("RGBA").resize((big, big), Image.LANCZOS)
    if rounded:
        mask = Image.new("L", (big, big), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, big - 1, big - 1), radius=int(big * 0.22), fill=255)
        bg.putalpha(mask)
    if not art:
        draw_glyph(bg, emoji, name, big)
    return bg


def write_icons(slug, color, emoji, name):
    out = ROOT / "icons"
    out.mkdir(exist_ok=True)
    art = ROOT / "art" / f"{slug}.png"
    art = art if art.exists() else None
    square = make_icon(color, emoji, name, rounded=False, art=art)   # iPhone이 알아서 둥글게 깎음
    rounded = make_icon(color, emoji, name, rounded=True, art=art)
    square.convert("RGB").resize((180, 180), Image.LANCZOS).save(out / f"{slug}-180.png", optimize=True)
    for s in (192, 512):
        rounded.resize((s, s), Image.LANCZOS).save(out / f"{slug}-{s}.png", optimize=True)


# ---------- 앱별 바로가기 ----------
LAUNCHER = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{name}</title>
<meta name="apple-mobile-web-app-title" content="{name}">
<meta name="theme-color" content="{color}">
<meta name="robots" content="noindex">
<link rel="apple-touch-icon" href="../../icons/{id}-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="../../icons/{id}-192.png">
<link rel="manifest" href="manifest.webmanifest">
<script>
  var APP_URL = {url_js};
  if (new URLSearchParams(location.search).get("go") === "1") {{
    location.replace(APP_URL);
  }}
</script>
<link rel="stylesheet" href="../../launcher.css">
<style>:root {{ --app: {color}; }}</style>
</head>
<body>
<main class="go" id="going" hidden>
  <p>여는 중… <a href="{url}">안 열리면 여기를 눌러요</a></p>
</main>
<main class="card" id="page">
  <img class="icon" src="../../icons/{id}-512.png" alt="" width="112" height="112">
  <h1>{name}</h1>
  <p class="desc">{desc}</p>
  {note_html}
  <a class="open" href="{url}">열기</a>
  <section class="how">
    <h2>이 앱만 홈 화면에 추가하기</h2>
    <ol>
      <li><b>아이폰 Safari</b>: 아래쪽 <b>공유 버튼</b>(네모에 위쪽 화살표) → <b>홈 화면에 추가</b></li>
      <li><b>안드로이드 Chrome</b>: 오른쪽 위 <b>⋮</b> → <b>홈 화면에 추가</b></li>
    </ol>
    <p class="tip">추가한 아이콘을 누르면 이 화면 없이 바로 앱이 열려요.</p>
    <p class="tip" id="in-app" hidden>지금은 모아보기 앱 안이라 공유 버튼이 없어요. Safari·Chrome에서 이 주소를 열어 주세요.</p>
  </section>
  <a class="back" href="../../">← 앱 모아보기</a>
</main>
<script>
  if (new URLSearchParams(location.search).get("go") === "1") {{
    document.getElementById("page").hidden = true;
    document.getElementById("going").hidden = false;
  }} else {{
    // 홈 화면에 저장되는 주소가 '바로 열기' 주소가 되도록 몰래 바꿔 둠
    history.replaceState(null, "", "?go=1");
    if (navigator.standalone || matchMedia("(display-mode: standalone)").matches) {{
      document.getElementById("in-app").hidden = false;
    }}
  }}
</script>
</body>
</html>
"""


def write_launcher(a):
    folder = ROOT / "a" / a["id"]
    folder.mkdir(parents=True, exist_ok=True)
    note = KIND_NOTE[a["kind"]]
    esc = {k: html.escape(str(a[k])) for k in ("id", "name", "color", "url", "desc")}
    page = LAUNCHER.format(
        **esc,
        url_js=json.dumps(a["url"]).replace("</", "<\\/"),
        note_html=f'<p class="note">{html.escape(note)}</p>' if note else "",
    )
    (folder / "index.html").write_text(page, encoding="utf-8", newline="\n")
    manifest = {
        "name": a["name"],
        "short_name": a["name"],
        "start_url": "./?go=1",
        "scope": "./",
        "display": "browser",
        "background_color": a["color"],
        "theme_color": a["color"],
        "icons": [
            {"src": f"../../icons/{a['id']}-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": f"../../icons/{a['id']}-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    (folder / "manifest.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def write_hub_manifest(hub):
    manifest = {
        "name": hub["name"],
        "short_name": hub.get("short_name", hub["name"]),
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#F2F4F6",
        "theme_color": hub["color"],
        "icons": [
            {"src": "icons/hub-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/hub-512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    (ROOT / "manifest.webmanifest").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def main():
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    data = load()
    apps = data["apps"]
    hub = data["hub"]
    if any(not a.get("added") for a in apps):   # 새로 넣은 앱엔 넣은 때를 적음 → 목록에서 최신 것이 위로
        for a in apps:
            a.setdefault("added", f"{datetime.now():%Y-%m-%dT%H:%M}")
        (ROOT / "apps.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    # 지난 빌드 결과는 지우고 새로 (apps.json에서 뺀 앱이 남지 않게)
    for d in ("a", "icons"):
        if (ROOT / d).exists():
            shutil.rmtree(ROOT / d)
    write_icons("hub", hub["color"], hub["emoji"], hub["name"])
    for a in apps:
        write_icons(a["id"], a["color"], a["emoji"], a["name"])
        write_launcher(a)  # 보관한 앱도 만듦: 이미 홈 화면에 둔 아이콘이 깨지지 않게
    write_hub_manifest(hub)
    active = sum(a["status"] == "active" for a in apps)
    print(f"완료: 앱 {active}개 + 보관 {len(apps) - active}개, 아이콘 {len(apps) + 1}세트, 바로가기 {len(apps)}개")


if __name__ == "__main__":
    main()

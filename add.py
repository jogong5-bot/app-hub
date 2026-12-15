"""만든 HTML 페이지를 집 PC 웹앱으로 올림(사용자 결정 12/10, 토큰 0). 주소가 바로 열리고, 모아보기에도 들어감.

  python -I add.py <페이지.html> --id <영어-짧은-이름> [--name 제목] [--emoji 🎂] [--desc "한 줄"] [--hidden] [--desk-only] [--proxy http://127.0.0.1:포트]
- 제 서버가 있는 앱은 --proxy: 페이지가 상대 주소 api/... 로 부르면 그 서버로 넘겨 줌(휴대폰에서도 됨).
- 한 번만 하면 됨. 그 뒤로는 그 HTML 파일만 고치면 바로 반영.
- 모아보기 목록(제목·설명)은 공개 페이지라, 제목도 보이면 곤란한 것은 --hidden(목록에 안 넣고 주소만).
- 파일은 프로젝트 폴더 안에 둘 것(임시폴더는 지워짐). 같은 폴더의 그림·영상도 같이 열림.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / ".collect" / "pages.json"    # 공개 저장소엔 안 올림
URL = "http://100.72.175.24:8801/{}/"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--id", required=True)
    ap.add_argument("--name")
    ap.add_argument("--emoji", default="📄")
    ap.add_argument("--desc", default="")
    ap.add_argument("--hidden", action="store_true")
    ap.add_argument("--desk-only", action="store_true", help="예일 데스크 결과물 — 공개 모아보기와 나만 보기 목록에서 숨김")
    ap.add_argument("--proxy", help="http://127.0.0.1:포트 — GET <주소>/api/... 를 이 서버로")
    o = ap.parse_args()

    f = Path(o.file).resolve()
    if not f.is_file() or f.suffix.lower() not in (".html", ".htm"):
        sys.exit(f"HTML 파일이 없어요: {f}")
    if not f.is_relative_to(ROOT.parent) or f.is_relative_to(ROOT):
        sys.exit(f"페이지를 프로젝트 폴더({ROOT.parent}\\<프로젝트>) 안에 두고 다시 하세요. app-hub은 공개 저장소라 안 됨.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,39}", o.id):
        sys.exit("--id 는 영어 소문자·숫자·- 로 짧게")
    src = f.relative_to(ROOT.parent).as_posix()
    pages = json.loads(PAGES.read_text(encoding="utf-8")) if PAGES.exists() else {}
    taken = {a["id"] for a in json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))["apps"]} - set(pages)
    if o.id in taken or pages.get(o.id, {}).get("src", src) != src:
        sys.exit(f"'{o.id}' 는 다른 페이지가 쓰고 있어요. 다른 --id 로.")
    m = re.search(r"<title>([^<]+)</title>", f.read_text(encoding="utf-8-sig"), re.I)
    name = o.name or (html.unescape(m[1]).strip() if m else o.id)
    if o.proxy and not re.fullmatch(r"http://127\.0\.0\.1:\d{2,5}", o.proxy):
        sys.exit("--proxy 는 http://127.0.0.1:포트 (이 PC 안 서버만)")
    entry = pages.get(o.id, {})
    if o.desk_only:
        entry["desk_only"] = True
    hidden = o.hidden or bool(entry.get("desk_only"))
    pages[o.id] = {**entry, "src": src, "name": name, "emoji": o.emoji, "desc": o.desc, "hidden": hidden}
    if o.proxy:
        pages[o.id]["proxy"] = o.proxy
    tmp = PAGES.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(pages, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(PAGES)
    print(URL.format(o.id))
    check = Path.home() / ".claude/skills/team/scripts/screen_check.js"    # PC·아이폰 듀오 네 화면에 맞나(규칙 12/11)
    if check.exists():
        try:
            r = subprocess.run(["node", str(check), str(f)], capture_output=True, timeout=120,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            print(r.stdout.decode("utf-8", "replace").strip() + ("\n→ 위 화면을 고치세요(팀 설명서 '화면 네 가지')" if r.returncode == 1 else ""))
        except (OSError, subprocess.TimeoutExpired):
            print("(화면 점검 못 함 — screen_check.js 를 직접)")
    if not hidden:        # 모아보기 목록에 넣기. 안 되면 1시간마다 도는 자동 모으기가 다시 함
        r = subprocess.run([sys.executable, "-I", str(ROOT / "collect.py")], capture_output=True, timeout=300,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if r.returncode:
            print("(모아보기 목록엔 1시간 안에 들어감)")


if __name__ == "__main__":
    main()

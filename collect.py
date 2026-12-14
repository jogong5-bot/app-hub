"""새로 올린 아티팩트·깃허브 페이지를 찾아 허브에 넣고 올린다. Claude 안 씀(토큰 0).

사용: python -I collect.py [--dry-run]     예약 작업 AppHubCollect가 1시간마다 돌림(install.ps1)
찾는 법: 지난 채팅 기록(~/.claude/projects)에 남은 'Artifact 올리기 결과' + gh 저장소 중 Pages 켜진 것.
공개 페이지라 제목만 넣는다(채팅이 적은 설명·파일 경로는 안 넣음).
"""
import html
import json
import re
import subprocess
import sys
import time
import urllib.request
import zlib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCAL = ROOT / ".collect"            # git에 안 올림
STATE = LOCAL / "state.json"         # since: 이때부터 올린 것만, last: 마지막 실행, seen: 한 번 본 주소(손으로 빼도 다시 안 넣음)
CHATS = Path.home() / ".claude/projects"
PAGES = "https://jogong5-bot.github.io/"
PATHS = ["apps.json", "a", "icons", "manifest.webmanifest"]
COLORS = ["#2F6FDB", "#2E9E5B", "#B23A48", "#6D4AA8", "#2A9D8F", "#9A6234", "#D1406F", "#55657A"]
EMOJI = {"calendar": "📅", "chart": "📊", "dashboard": "📊", "map": "🗺️", "recipe": "🍳", "dinner": "🍽️", "cake": "🎂",
         "gift": "🎁", "wallet": "👛", "money": "💰", "code": "💻", "video": "🎬", "music": "🎵", "book": "📘",
         "home": "🏠", "game": "🎮", "shopping": "🛍️", "travel": "✈️", "phone": "📱", "checklist": "✅", "heart": "❤️"}
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def log(msg):
    line = f"{datetime.now():%m-%d %H:%M} {msg}"
    if sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8")
        print(line)
    with open(LOCAL / "log.txt", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(*cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL, timeout=180, creationflags=NO_WINDOW)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])} 실패: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout.strip()


def published(since, last):
    """채팅 기록에서 올리기 결과만: 주소 → {title, icon} (같은 주소면 나중 것)"""
    found = {}
    for f in CHATS.rglob("*.jsonl"):
        try:
            if f.stat().st_mtime < last - 3600:
                continue
            with open(f, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    if '"toolUseResult"' not in line or "claude.ai/artifact/" not in line:
                        continue
                    try:
                        j = json.loads(line)
                    except ValueError:
                        continue
                    r = j.get("toolUseResult")
                    if not isinstance(r, dict) or not r.get("owned") or not r.get("title") or "updated" not in r:
                        continue
                    if not re.fullmatch(r"https://claude\.ai/artifact/\w+", r.get("url") or ""):
                        continue
                    ts = j.get("timestamp") or ""
                    if ts < since or ts < found.get(r["url"], {}).get("ts", ""):
                        continue
                    icon = r.get("icon") or found.get(r["url"], {}).get("icon")
                    found[r["url"]] = {"ts": ts, "title": r["title"].strip(), "icon": icon}
        except OSError:                # 읽는 사이 지워진 기록
            continue
    return found


def pages():
    """공개 저장소 중 Pages 켜진 것: 주소 → 제목"""
    out = {}
    names = run("gh", "api", "user/repos?per_page=100&affiliation=owner", "--jq", ".[]|select(.has_pages and (.private|not))|.name")
    for name in set(names.split()) - {ROOT.name}:
        url = f"{PAGES}{name}/"
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                m = re.search(r"<title>(.*?)</title>", r.read(20000).decode("utf-8", "ignore"), re.S)
        except OSError:                # 아직 안 열림 → 다음번에
            continue
        out[url] = html.unescape(m.group(1)).strip() if m and m.group(1).strip() else name
    return out


def entry(id_, name, emoji, kind, url, desc):
    return {"id": id_, "name": name[:40], "emoji": emoji, "color": COLORS[zlib.crc32(url.encode()) % len(COLORS)],
            "kind": kind, "url": url, "desc": desc, "project": "자동", "status": "active"}


def main():
    dry = "--dry-run" in sys.argv
    LOCAL.mkdir(exist_ok=True)
    started = time.time()
    if STATE.exists():
        st = json.loads(STATE.read_text(encoding="utf-8"))
    else:
        st = {"since": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), "last": started, "seen": []}

    if not dry:
        if run("git", "status", "--porcelain"):
            return log("누가 고치는 중(저장 안 된 변경) → 다음번에")
        if run("git", "rev-list", "@{u}..HEAD"):
            run("git", "push", "-q")   # 지난번에 못 올린 것

    data = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    apps = data["apps"]
    known = {a["url"].rstrip("/"): a for a in apps}
    seen = set(st["seen"])
    today = f"{datetime.now():%m/%d}"
    added, archived = [], []

    for url, p in sorted(published(st["since"], st["last"]).items(), key=lambda x: x[1]["ts"]):
        a = known.get(url)
        old = p["title"].startswith("옛 ")   # 옮긴 페이지는 제목을 '옛 …'으로 바꿔 둠
        if a and old and a["status"] == "active":
            a.update(status="archive", name=p["title"][:40], archive_reason="새 페이지로 옮겼어요")
            archived.append(p["title"])
        elif not a and not old and url not in seen:
            added.append(entry("art-" + url.rsplit("/", 1)[1][:8].lower(), p["title"],
                               EMOJI.get(p["icon"], "📄"), "artifact", url, f"{today}에 만든 페이지"))
    for url, title in pages().items():
        if url.rstrip("/") not in known and url not in seen:
            added.append(entry("web-" + url.rstrip("/").rsplit("/", 1)[1].lower(), title,
                               "🌐", "web", url, f"{today}에 만든 웹앱"))

    local = LOCAL / "pages.json"       # add.py로 올린 집 PC 웹앱
    for id_, p in (json.loads(local.read_text(encoding="utf-8")) if local.exists() else {}).items():
        url = f"http://100.72.175.24:8801/{id_}/"
        if not p.get("hidden") and url.rstrip("/") not in known and url not in seen and id_ not in {a["id"] for a in apps}:   # 12/14 https로 바꾼 앱(my-schedule) 다시 안 넣게
            added.append(entry(id_, p["name"], p.get("emoji") or "📄", "homepc", url, p.get("desc") or f"{today}에 만든 페이지"))

    for e in added:                    # 같은 종류 맨 앞에
        i = next((i for i, a in enumerate(apps) if a["kind"] == e["kind"] and a["status"] == "active"), 0)
        apps.insert(i, e)
    names = [e["name"] for e in added]
    if dry:
        return log(f"[시험] 새로 {names} / 보관 {archived} ({time.time() - started:.1f}초)")

    if added or archived:
        try:
            (ROOT / "apps.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            py = str(Path(sys.executable).with_name("python.exe"))
            run(py, "-I", "build.py")
            run(py, "-I", str(Path.home() / ".claude/skills/team/scripts/predeploy_check.py"))
            run("git", "add", "-A", "--", *PATHS)
            run("git", "commit", "-qm", f"자동 모으기: 새로 {len(added)}개, 보관 {len(archived)}개")
        except Exception:              # 시작할 때 깨끗했으니 원래대로 돌려도 잃는 것 없음
            run("git", "reset", "-q", "--", *PATHS)
            run("git", "checkout", "--", *PATHS)
            run("git", "clean", "-fdq", "--", "a", "icons")
            raise
    st.update(last=started, seen=sorted(seen | {e["url"] for e in added}))
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    if added or archived:
        run("git", "push", "-q")
        log(f"올림: 새로 {names} / 보관 {archived}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:             # 실패로 끝나면 예약 작업 감시(LowTokenJobs)가 알림
        log(f"실패: {e}")
        sys.exit(1)

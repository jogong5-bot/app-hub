"""claude.ai 아티팩트 실제 내용(안쪽 iframe) 사본 받기 — 디버그 웨일(9222) 사용.
사용: python -I artifact_backup.py <map.json> <저장폴더>
map.json: {"이름": {"slug": "...", "live": "..."}}
"""
import json, os, sys, time
sys.path.insert(0, os.path.expanduser('~/.claude/skills/team/scripts'))
from whale_quiet import Whale

def grab(w, url):
    tid, sid = w.open_hidden(url)
    try:
        w.call("Page.enable", session=sid)
        w.wait_ready(sid, extra=6)
        tree = w.call("Page.getFrameTree", session=sid)["frameTree"]
        kids = tree.get("childFrames", [])
        for k in kids:
            fid = k["frame"]["id"]
            try:
                ctx = w.call("Page.createIsolatedWorld", {"frameId": fid, "worldName": "bk"}, session=sid)["executionContextId"]
                r = w.call("Runtime.evaluate", {"expression": "document.documentElement.outerHTML", "contextId": ctx, "returnByValue": True}, session=sid)
                v = r.get("result", {}).get("value")
                if v: return v, k["frame"].get("url")
            except RuntimeError as e:
                last = str(e)
        # OOPIF: 따로 붙기
        for t in w.call("Target.getTargets")["targetInfos"]:
            if t["type"] == "iframe" and t.get("url", "").startswith(url.split("/_f/")[0]):
                s2 = w.call("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
                v = w.eval(s2, "document.documentElement.outerHTML")
                if v: return v, t["url"]
        return None, json.dumps(tree)[:500]
    finally:
        w.close(tid, sid)

if __name__ == "__main__":
    m = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
    only = sys.argv[3:] 
    w = Whale()
    for k, v in m.items():
        if only and k not in only: continue
        url = f"https://{v['slug']}.frame.claudeusercontent.com/_f/{v['live']}/"
        html, info = grab(w, url)
        if html:
            open(os.path.join(out, f"{k}.html"), "w", encoding="utf-8").write(html)
        print(k, len(html or ""), info[:120] if info else "")

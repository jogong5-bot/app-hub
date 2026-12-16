"""claude.ai 아티팩트 지우기 — 디버그 웨일(9222)의 로그인으로. 사본부터 받을 것(artifact_backup.py).
사용: python -I artifact_delete.py <map.json> [이름...]   (이름 없으면 map 전부)
"""
import json, os, sys
sys.path.insert(0, os.path.expanduser('~/.claude/skills/team/scripts'))
from whale_quiet import Whale

JS = """(async()=>{try{const h={"anthropic-client-platform":"web_claude_ai","anthropic-client-version":"1.0.0","content-type":"application/json","x-frame-platform":"web","x-frame-cp":"go","x-frame-session-id":crypto.randomUUID(),"x-frame-surface":"chat"};
const org=(await (await fetch('/api/organizations')).json()).find(o=>(o.capabilities||[]).includes('claude_max')).uuid;
const S=__S__;const out=[];
for(const [k,s] of S){const r=await fetch('/api/frame/'+encodeURIComponent(s)+'?org='+org,{method:'DELETE',headers:h,body:JSON.stringify({slug:s})});out.push(k+' '+r.status+' '+(await r.text()).slice(0,200))}
const l=await (await fetch('/api/frame/frames?limit=200&org='+org+'&view=compact',{headers:h})).json();const left=new Set(l.frames.map(f=>f.slug));
out.push('still_listed: ['+S.filter(([k,s])=>left.has(s)).map(x=>x[0]).join(',')+'] total_now '+l.frames.length);return out.join(' || ')}catch(e){return 'ERR '+e}})()"""

if __name__ == "__main__":
    m = json.load(open(sys.argv[1], encoding="utf-8")); only = sys.argv[2:]
    s = [[k, v["slug"]] for k, v in m.items() if not only or k in only]
    w = Whale()
    tid, sid = w.open_hidden("https://claude.ai/artifacts")
    try:
        w.wait_ready(sid, extra=3)
        sys.stdout.reconfigure(encoding="utf-8")
        r = w.call("Runtime.evaluate", {"expression": JS.replace("__S__", json.dumps(s)), "returnByValue": True, "awaitPromise": True}, session=sid)
        print(r.get("result", {}).get("value") or json.dumps(r, ensure_ascii=False)[:1500])
    finally:
        w.close(tid, sid)

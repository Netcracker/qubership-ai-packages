#!/usr/bin/env python3
"""audit.py: read every writer's tool calls and flag reads outside the run directory, git/network use, skills, subagents."""
import sys, glob
from lib import *
BAD=[("outside",re.compile(r"/home/t3/(?!tmp/test-survival/runs/(\w+)|\.local/bin|\.t3/userdata/providers/antigravity/\w+/antigravity-acp/brain)[\w./-]*")),("git/net",re.compile(r"(?:^|[;&|(\s])(git|gh|curl|wget|npm|pnpm)\s+[a-z-]")),]
def claude():
    for f in glob.glob("/home/t3/.claude/projects/-home-t3-t3code/*.jsonl"):
        t=open(f).read()
        m=re.search(r"Read /home/t3/tmp/test-survival/runs/(r\w{8})/brief\.md",t[:60000])
        if not m or "2026-12-29-test-survival.md" in t[:60000]: continue
        seen={}
        for l in t.splitlines():
            d=json.loads(l)
            for c in ((d.get("message") or {}).get("content") or []):
                if isinstance(c,dict) and c.get("type")=="tool_use": seen[c["id"]]=(c["name"],json.dumps(c["input"],ensure_ascii=False))
        yield m[1],list(seen.values())
def neon():
    for f in glob.glob("/home/t3/.t3/userdata/providers/antigravity/*/antigravity-acp/brain/*/.system_generated/logs/transcript.jsonl"):
        if os.path.getmtime(f)<1798571000: continue
        t=open(f).read(); m=re.search(r"Read /home/t3/tmp/test-survival/runs/(r\w{8})/brief\.md",t)
        if m: yield m[1],[(c["name"],json.dumps(c["args"],ensure_ascii=False)) for l in t.splitlines() for c in json.loads(l).get("tool_calls") or []]
def flags(rid,calls):
    out=[]
    for n,i in calls:
        if n in("Skill","Agent","Task","WebSearch","WebFetch") or "delegate" in n: out.append((n,i[:150])); continue
        for tag,rx in BAD:
            for m in rx.finditer(i):
                if tag=="outside" and m[0].rstrip("/.") in("/home/t3","/home/t3/t3code") and "ls" not in i: continue
                out.append((tag,i[max(0,m.start()-60):m.end()+60])); break
        for o in set(re.findall(r"test-survival/runs/(r\w{8})",i))-{rid}: out.append(("other run",o))
    return out
if __name__=="__main__":
    for rid,c in [*claude(),*neon()]:
        fl=flags(rid,c); print(rid,len(c),"calls","clean" if not fl else ""); [print("   ",*x) for x in fl[:8]]

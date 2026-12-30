#!/usr/bin/env python3
"""audit.py: list tool calls of the reviews that leave /mnt, use the network, start agents, or reach for later history."""
import json, re
from pathlib import Path
O=Path(__file__).resolve().parent.parent
BAD=re.compile(r"/home/t3/(?!\.gemini/antigravity-cli/(?:builtin|brain|scratch))[\w./-]*|https?://[^\s\"'\\)]+|\b(?:curl|wget|gh|npm|npx|pnpm|vp)\s+[a-z-]+|git\s+(?:fetch|pull|clone|push|commit|checkout|stash|reset)\b")
TOOLS=re.compile(r"subagent|search_web|read_url|browser|Agent|Task|WebFetch|WebSearch|Skill|run_workflow|marketplace",re.I)
def calls(p):
    for l in p.read_text().splitlines():
        try: d=json.loads(l)
        except ValueError: continue
        for c in ((d.get("message") or {}).get("content") or []) if d.get("type")=="assistant" else []:
            if c.get("type")=="tool_use": yield c["name"],json.dumps(c["input"],ensure_ascii=False)
        s=d.get("step_update") or {}
        if s.get("step_type")=="tool" and s.get("state")=="DONE": yield s["tool_name"],json.dumps(s["tool_info"].get("parameters"),ensure_ascii=False)
for l in open(O/"results/runs.jsonl"):
    r=json.loads(l); p=O/f"results/streams/{r['id']}.jsonl"
    if not p.exists(): continue
    n=0; f=[]
    for t,i in calls(p):
        n+=1
        if TOOLS.search(t): f.append((t,i[:160]))
        if t in("Write","write_file","Edit") and "report.md" in i: continue
        f+=[(t,i[max(0,m.start()-50):m.end()+50]) for m in BAD.finditer(i)]
    print(r["id"],n,"calls","" if f else "clean"); [print("   ",*x) for x in f[:6]]

#!/usr/bin/env python3
"""Fetch PR titles and bodies (read-only gh api) and scrub test, verification and PR-number text into data/task/Sxx.md."""
import sys, re, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from lib import *
src=Path("/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/rescrub_statements.py").read_text()
ns={"__name__":"x"}; exec(compile(src,"rescrub","exec"),ns)
def one(e):
    p=O/f"data/pr_raw/{e['slot']}.json"
    if not p.exists():
        p.write_text(subprocess.check_output(["gh","api",f"repos/pingdotgg/t3code/pulls/{e['pr']}","--jq","{number,title,body}"],text=True))
    m=json.loads(p.read_text()); t=ns["scrub_statement"](e["pr"],m["title"],m["body"] or "")
    t=re.sub(r"^# PR #\d+: ","# ",t)
    t=re.sub(r"(?im)^\s*(?:[-*]\s*)?(?:fixes|closes|resolves|related|refs?|supersedes)\b[^\n]*(?:#\d+|github\.com|git\.cafe)[^\n]*$","",t)
    t=re.sub(r"https?://git\.cafe/[^\s)]+|pingdotgg/t3code#\d+","an earlier change",t); t=re.sub(r"\[([^\]]*)\]\(https?://github\.com/[^)]*\)",r"\1",t); t=re.sub(r"https?://github\.com/\S+","",t); t=re.sub(r"#\d{4,6}\b","an earlier change",t)
    head,_,body=t.partition("\n")
    drop=re.compile(r"\b(?:tests?|tested|vitest|regressions? (?:failed|case)|fail-before|failing-then-passing|check:changed|typechecks?|voting mean|adversarial review)\b|cases →|\b(?:Sol|Opus|Astra)(?:'s| found| requested| and Codex)",re.I)
    out=[]
    for ln in body.split("\n"):
        if drop.search(ln):
            pre=re.match(r"\s*(?:[-*]\s+)?",ln)[0]
            keep=[x for x in re.split(r"(?<=[.!?:])\s+",ln[len(pre):]) if not drop.search(x)]
            if not keep: continue
            ln=pre+" ".join(keep)
        out.append(ln)
    t=head+"\n"+"\n".join(out)
    t=re.sub(r"\n{3,}","\n\n",t)
    (O/f"data/task/{e['slot']}.md").write_text(t); return e["slot"],len(t)
with ThreadPoolExecutor(6) as ex: print(*ex.map(one,list(order().values())[:40]))

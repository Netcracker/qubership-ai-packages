#!/usr/bin/env python3
"""review.py [-j N] ID...: run the reviews (at most 8 at a time, a new one only while the load is below 16); keep report and stream."""
import json, os, shutil, subprocess, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O=Path(__file__).resolve().parent.parent; T=Path("/home/t3/tmp/fr-internals"); PROMPT=O/"prompts/reviewer.md"
def command(rev,prompt):
    if rev=="opus": return ["claude-1","-p",prompt,"--model","claude-opus-5-6","--effort","medium","--permission-mode","bypassPermissions","--strict-mcp-config","--tools","Bash,Read,Edit,Write,Grep,Glob","--setting-sources","","--disable-slash-commands","--disallowedTools","Agent,Task,WebFetch,WebSearch,Skill,Workflow,mcp__claude-artifacts","--no-session-persistence","--output-format","stream-json","--verbose"]
    return ["agy-1","-p",prompt,"--model","gemini-4-neon-medium","--dangerously-skip-permissions","--no-server","--disable-slash-commands","--output-format","stream-json"]
def environment():
    e={k:v for k,v in os.environ.items() if not k.startswith(("CLAUDE","ANTHROPIC","T3","GH_","GITHUB_","AGY","ANTIGRAVITY","MCP"))}
    return {**e,"CLAUDE_CODE_ENTRYPOINT":"claude","ANTHROPIC_DEFAULT_HAIKU_MODEL":"claude-opus-5-6","ANTHROPIC_SMALL_FAST_MODEL":"claude-opus-5-6","TMPDIR":str(T/"tmp")}
def run(d,rev,prompt,stream,limit=2700):
    t=time.time()
    with open(stream,"w") as out, open(str(stream)+".err","w") as err:
        p=subprocess.run(["timeout","-k","20",str(limit),str(O/"scripts/jail.sh"),str(d),*command(rev,prompt)],stdin=subprocess.DEVNULL,stdout=out,stderr=err,env=environment())
    return p.returncode,round(time.time()-t)
gate=threading.Lock()
def one(rid):
    r=RUNS[rid]; d=T/"runs"/rid
    with gate:
        while os.getloadavg()[0]>=16: time.sleep(5)
        time.sleep(2)
    rc,sec=run(d,r["reviewer"],PROMPT.read_text(),O/f"results/streams/{rid}.jsonl"); rep=d/"report.md"
    changed=subprocess.run(["git","-C",str(d/"repo"),"diff","HEAD","--stat"],capture_output=True,text=True).stdout!=(O/f"data/diffstat/{r['set']}.txt").read_text()
    if rep.exists(): shutil.copy(rep,O/f"results/reviews/{rid}.md")
    rec=dict(id=rid,rc=rc,sec=sec,report=rep.exists(),words=len(rep.read_text().split()) if rep.exists() else 0,repo_changed=changed,ended=time.strftime("%FT%T"))
    with gate, open(O/"results/done.jsonl","a") as f: f.write(json.dumps(rec)+"\n")
    print(rec,flush=True)
if __name__=="__main__":
    RUNS={json.loads(l)["id"]:json.loads(l) for l in open(O/"results/runs.jsonl")}
    a=sys.argv[1:]; n=8
    if a[0]=="-j": n=min(8,int(a[1])); a=a[2:]
    with ThreadPoolExecutor(n) as p: list(p.map(one,a))

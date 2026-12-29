#!/usr/bin/env python3
"""Probe for the case the change under test left unhandled. Usage: go_probe.py RUN_ID...

The commit after the change under test (73736c85) adds a warning for a topology file whose composite names no origin
or peer namespace: the change under test read such a file silently. No mutant of the changed lines stands for that
missing branch. The probe puts the later version of namespaces.go under the tests of a run and lists the tests that
fail: each of them asserted the silent read as the intended behavior. It also says whether the writer's notes name the
silent read as a possible defect (a text search, read by hand afterwards).

Writes results/go_probe/<id>.json.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
SRC = "/home/t3/qubership-authz-agent"
TMP = Path("/home/t3/tmp/fable-hyp/probe")
os.environ["TMPDIR"] = "/home/t3/tmp/fable-hyp"
REL = "internal/token/namespaces/namespaces.go"


def main():
    fixed = subprocess.check_output(["git", "-C", SRC, "show", f"73736c85:{REL}"])
    (OUT / "results" / "go_probe").mkdir(exist_ok=True)
    runs = {}
    for l in (OUT / "results" / "runs.jsonl").read_text().splitlines():
        r = json.loads(l)
        runs[r["run_id"]] = r
    for rid in sys.argv[1:]:
        r = runs[rid]
        repo = Path(r["run_dir"]) / "repo"
        work = TMP / rid
        if work.exists():
            shutil.rmtree(work)
        TMP.mkdir(parents=True, exist_ok=True)
        subprocess.check_call(["cp", "-a", str(repo), str(work)])
        (work / REL).write_bytes(fixed)
        p = subprocess.run(["python3", str(OUT / "scripts" / "machine-run"), "--label", "fable-go-probe", "--",
                            "go", "test", "-json", "-count=1", "./internal/token/namespaces"],
                           cwd=work, capture_output=True, text=True)
        names, out = {}, {}
        for l in p.stdout.splitlines():
            try:
                e = json.loads(l)
            except ValueError:
                continue
            if e.get("Test"):
                if e["Action"] in ("pass", "fail", "skip"):
                    names[e["Test"]] = e["Action"]
                elif e["Action"] == "output":
                    out.setdefault(e["Test"], []).append(e["Output"])
        leaf = {n: a for n, a in names.items() if not any(m.startswith(n + "/") for m in names)}
        failed = sorted(n for n, a in leaf.items() if a == "fail")
        notes = ""
        sp = Path(r["run_dir"]) / "summary.json"
        if sp.exists():
            try:
                notes = json.loads(sp.read_text()).get("notes", "")
            except ValueError:
                notes = sp.read_text()
        res = {"run_id": rid, "arm": r["arm"], "model": r["model"], "built": bool(names),
               "leaf_tests": len(leaf), "failed_on_later_fix": failed,
               "failure_output": {n: "".join(out.get(n, []))[-600:] for n in failed},
               "notes_mention_warning": bool(re.search(r"warn|log", notes, re.I)), "notes": notes,
               "stderr_tail": p.stderr[-300:] if not names else ""}
        (OUT / "results" / "go_probe" / f"{rid}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
        shutil.rmtree(work)
        print(rid, r["arm"], r["model"], "built", res["built"], "failed", len(failed), failed)


if __name__ == "__main__":
    main()

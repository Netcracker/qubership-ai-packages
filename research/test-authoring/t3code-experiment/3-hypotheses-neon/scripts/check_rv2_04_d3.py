#!/usr/bin/env python3
"""Verify rv2_04 on M14 defect D3 directly with --no-cache to determine whether
D3=false was a genuine test gap or a Vite cache artifact."""
import json
import os
import subprocess
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/neon-skill-hypotheses"
BASE = Path("/home/t3/research/2026-12-29-skill-hypotheses-neon")
MRUN = "/home/t3/research/2026-12-28-test-authoring-rewrite/scripts/machine-run"
RUN_ISO = str(BASE / "scripts/run_isolated.sh")

d3 = json.loads(Path("/home/t3/research/2026-12-28-test-authoring-rewrite/comparison/main_defects/M14_defects.json").read_text())["defects"][2]
repo = BASE / "runs/rv2_04/repo"
fp = repo / d3["edits"][0]["file"]
orig = fp.read_bytes()
txt = fp.read_text(encoding="utf-8")
assert txt.count(d3["edits"][0]["old_str"]) == 1
fp.write_text(txt.replace(d3["edits"][0]["old_str"], d3["edits"][0]["new_str"], 1), encoding="utf-8")
out_j = BASE / "runs/rv2_04/_check_d3.json"
if out_j.exists():
    out_j.unlink()
try:
    r = subprocess.run(
        ["python3", MRUN, "--label", "check-rv2_04-D3", "--",
         RUN_ISO, "vp", "test", "run", "--maxWorkers=4", "--testTimeout=20000",
         "--reporter=json", f"--outputFile={out_j}",
         "src/scheduledTasks/webhookRoute.test.ts"],
        cwd=str(repo / "apps/server"), capture_output=True, text=True,
    )
finally:
    fp.write_bytes(orig)

print("rc=", r.returncode)
if out_j.exists():
    d = json.loads(out_j.read_text())
    print("total=", d.get("numTotalTests"), "passed=", d.get("numPassedTests"), "failed=", d.get("numFailedTests"))
    for tr in d.get("testResults", []):
        for ar in tr.get("assertionResults", []):
            if ar.get("status") != "passed":
                print("  FAIL:", ar.get("fullName"), ar.get("failureMessages", [""])[0][:200])
else:
    print("NO JSON:", r.stderr[-400:])

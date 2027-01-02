#!/usr/bin/env python3
import json, os, subprocess, sys, time
from pathlib import Path
os.makedirs("/home/t3/tmp/t3code-tests-research", exist_ok=True)
os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
RES = Path("/home/t3/research/2026-12-28-t3code-tests")
MARKER = RES / "data/runs/tip_fix.done"
if MARKER.exists(): MARKER.unlink()
rc = 1
try:
    rc = subprocess.run([
        "python3", str(RES / "scripts/run_checkpoint.py"),
        "--label", "tip_plus23d",
        "--sha", "cd484708b0f5e48b21d475656f858973c87a924b",
        "--skip-existing",
    ]).returncode
finally:
    MARKER.write_text(json.dumps({"exit_code": rc, "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2) + "\n")
sys.exit(rc)

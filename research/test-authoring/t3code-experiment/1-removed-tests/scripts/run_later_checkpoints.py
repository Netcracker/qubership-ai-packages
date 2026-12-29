#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import time
from pathlib import Path

os.makedirs("/home/t3/tmp/t3code-tests-research", exist_ok=True)
os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
RES = Path("/home/t3/research/2026-12-28-t3code-tests")
MARKER = RES / "data" / "runs" / "later_checkpoints.done"
if MARKER.exists():
    MARKER.unlink()

CHECKPOINTS = [
    ("plus1d", "8623a6c9c60fe6c6014081c29e14f27992c40fdc"),
    ("plus3d", "3f8d8961ea428fdc3b776e4e03b08ca958b2e819"),
    ("plus7d", "d5d812c3c08ea4e62ef568096147fe452661e768"),
    ("plus14d", "4594b11843236fdb0554daef5ce0b5d1b6a2501a"),
    ("tip_plus23d", "cd484708b0f5e48b21d475656f858973c87a924b"),
]

overall_rc = 0
statuses = {}
try:
    for label, sha in CHECKPOINTS:
        t0 = time.monotonic()
        print(f"\n==================== CHECKPOINT {label} ({sha[:10]}) ====================", flush=True)
        rc = subprocess.run([
            "python3", str(RES / "scripts" / "run_checkpoint.py"),
            "--label", label,
            "--sha", sha,
            "--skip-existing",
        ]).returncode
        dt = round(time.monotonic() - t0, 1)
        statuses[label] = {"sha": sha, "rc": rc, "elapsed_s": dt}
        print(f"=== FINISHED {label} rc={rc} elapsed={dt}s ===", flush=True)
        if rc != 0:
            overall_rc = rc
finally:
    MARKER.write_text(json.dumps({
        "exit_code": overall_rc,
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "checkpoints": statuses,
    }, indent=2) + "\n")
    print(f"\nWROTE MARKER {MARKER} exit_code={overall_rc}", flush=True)
sys.exit(overall_rc)

#!/usr/bin/env python3
"""Sequentially drain pending_harvest.jsonl (one slot at a time) so we never stack
multiple harvest tasks on machine-run, logging results to harvested_done.jsonl."""
import json
import subprocess
import sys
import time
import traceback
from pathlib import Path

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
PENDING = BASE / "arm_r/pending_harvest.jsonl"
DONE = BASE / "arm_r/harvested_done.jsonl"
MARKER = BASE / "arm_r/drain_harvests.marker.json"

def load_done():
    if not DONE.exists():
        return set()
    keys = set()
    for ln in DONE.read_text().splitlines():
        if ln.strip():
            d = json.loads(ln)
            keys.add((d["slot"], d["model"]))
    return keys

def main():
    done = load_done()
    if not PENDING.exists():
        print("No pending harvests.")
        return
    items = []
    seen = set()
    for ln in PENDING.read_text().splitlines():
        if not ln.strip():
            continue
        rec = json.loads(ln)
        k = (rec["slot"], rec["model"])
        if k not in done and k not in seen:
            seen.add(k)
            items.append(rec)

    ok_cnt = 0
    fail_cnt = 0
    skip_cnt = 0
    failures = []
    if MARKER.exists():
        MARKER.unlink()

    print(f"Draining {len(items)} pending harvests sequentially...", flush=True)
    try:
        for rec in items:
            slot, model, run_dir = rec["slot"], rec["model"], rec["run_dir"]
            if not Path(run_dir).exists():
                print(f"  SKIP {slot}_{model}: run_dir missing ({run_dir})", flush=True)
                skip_cnt += 1
                continue
            print(f"  >>> Harvesting {slot}_{model} ...", flush=True)
            r = subprocess.run([
                "python3", str(BASE / "scripts/finish_and_clean.py"),
                "--slot", slot, "--model", model, "--run-dir", run_dir,
            ], capture_output=True, text=True)
            if r.returncode == 0:
                try:
                    out = json.loads(r.stdout.strip())
                except Exception:
                    out = {"slot": slot, "model": model, "raw": r.stdout[-400:]}
                with open(DONE, "a") as f:
                    f.write(json.dumps(out) + "\n")
                ok_cnt += 1
                print(f"  OK {slot}_{model}: orig={out.get('orig_tests')}/{out.get('orig_caught')} rw={out.get('rw_tests')}/{out.get('rw_caught')} mocks={out.get('orig_mocks')}->{out.get('rw_mocks')} fa={out.get('orig_fa')}/{out.get('rw_fa')}", flush=True)
            else:
                fail_cnt += 1
                failures.append({"slot": slot, "model": model, "rc": r.returncode, "err": r.stderr[-400:]})
                print(f"  FAIL {slot}_{model} rc={r.returncode}: {r.stderr[-400:]} {r.stdout[-400:]}", flush=True)
        MARKER.write_text(json.dumps({
            "status": "done" if fail_cnt == 0 else "done_with_failures",
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "total": len(items),
            "ok": ok_cnt,
            "failed": fail_cnt,
            "skipped": skip_cnt,
            "failures": failures,
        }, indent=2))
    except Exception as exc:
        MARKER.write_text(json.dumps({
            "status": "failed",
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "error": str(exc),
            "traceback": traceback.format_exc()[-1000:],
            "ok": ok_cnt,
            "failed": fail_cnt,
        }, indent=2))
        raise

if __name__ == "__main__":
    main()

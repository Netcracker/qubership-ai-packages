#!/usr/bin/env python3
"""Run the extra blind-seeded defects (E1..E8) against graded writer runs of one slot.

Usage (cwd /home/t3/t3code): grade_extra.py SLOT   -- every run of the slot that has results/t3/<id>.json and no
results/t3x/<id>.json. A defect counts as valid for the slot when its edits apply; the analysis drops a defect that
no test set of the slot catches from the denominators shown as "caught by someone".
"""
import json, sys
from pathlib import Path

OUT = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable")
sys.path.insert(0, str(OUT / "scripts"))
from grade_run import apply_edits, RUNNABLE_RE  # noqa: E402
from study_harvest import run_vitest_json  # noqa: E402


def wait_for_other(slot):
    """Two graders of one slot would edit the same product files; wait until the earlier one exits."""
    import os, subprocess, time
    while True:
        out = subprocess.run(["pgrep", "-f", f"grade_extra.py {slot}"], capture_output=True, text=True).stdout.split()
        if not [p for p in out if int(p) < os.getpid() and int(p) != os.getppid()]:
            return
        time.sleep(10)


def main():
    slot = sys.argv[1]
    wait_for_other(slot)
    defects = json.loads((OUT / "results" / "extra_defects" / f"{slot}.json").read_text())["defects"]
    (OUT / "results" / "t3x").mkdir(exist_ok=True)
    for f in sorted((OUT / "results" / "t3").glob("*.json")):
        g = json.loads(f.read_text())
        dst = OUT / "results" / "t3x" / f.name
        if g["slot"] != slot or dst.exists():
            continue
        repo = Path(g["run_dir"]) / "repo"
        runnable = [k for k in g["test_files"] if RUNNABLE_RE.search(k)]
        raw = OUT / "results" / "raw" / g["run_id"]
        res = []
        for d in defects:
            ok, msg, backups = apply_edits(repo, d["edits"])
            try:
                if not ok:
                    res.append({"defect_id": d["defect_id"], "kind": d.get("kind"), "applied": False, "error": msg})
                    continue
                r = run_vitest_json(repo, runnable, raw / f"def_{d['defect_id']}.json", f"fable-x-{g['run_id']}-{d['defect_id']}")
                fn = r["failed_names"]
                broken = any(x.startswith(("FILE_ERROR:", "NO_JSON")) for x in fn)
                res.append({"defect_id": d["defect_id"], "kind": d.get("kind"), "applied": True,
                            "caught": (not r["all_passed"]) and not broken, "load_error": broken,
                            "failed_tests": r["failed_tests"], "failed_names": fn})
            finally:
                for rel, b in backups.items():
                    (repo / rel).write_bytes(b)
        dst.write_text(json.dumps({"run_id": g["run_id"], "slot": slot, "arm": g["arm"], "model": g["model"], "defects": res}, indent=1))
        print(g["run_id"], g["arm"], g["model"], sum(1 for x in res if x.get("caught")), "/", sum(1 for x in res if x.get("applied")), flush=True)


if __name__ == "__main__":
    main()

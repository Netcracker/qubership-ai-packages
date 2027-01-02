#!/usr/bin/env python3
"""Checkout a main commit into worktrees/checkpoint, install deps, overlay pre49319
deleted/trimmed test files, run run_suite.py on ONLY those files, and evaluate every
eligible deleted test (passed / failed / not_measurable)."""
import argparse
import json
import os
os.makedirs("/home/t3/tmp/t3code-tests-research", exist_ok=True)
os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
PRE_SHA = "70ec4c2d737917b35b24889435c2747e86301fc3"
REPO_ROOT = Path("/home/t3/.t3/worktrees/t3code/t3-ce27a635-e8812e13bf578d22")

def run(cmd, cwd=None, check=True):
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(cmd, cwd=cwd, check=check)

def ensure_worktree(wt: Path, sha: str):
    if not wt.exists():
        run(["git", "worktree", "add", "--detach", str(wt), sha], cwd=str(REPO_ROOT))
    else:
        run(["git", "reset", "--hard", "HEAD"], cwd=str(wt))
        run(["git", "clean", "-fd"], cwd=str(wt))
        run(["git", "checkout", "--force", "--detach", sha], cwd=str(wt))
        run(["git", "clean", "-fd"], cwd=str(wt))

    # Install deps using vp i --frozen-lockfile
    run(["python3", str(RES / "scripts" / "machine-run"), "--label", "t3code-research-vpi", "--", "timeout", "-k", "15", "300", str(RES / "scripts" / "run_isolated.sh"), "vp", "i", "--frozen-lockfile", "--", "--store-dir", "/home/t3/.local/share/pnpm/store/v11"], cwd=str(wt))

def overlay_pre49319_files(wt: Path, files_map: dict):
    # Overlay exact repo-relative file paths from deleted_tests_catalog.json
    cat = json.loads((RES / "data" / "deleted_tests_catalog.json").read_text())
    all_rel = sorted({t["file"] for t in cat["deleted_eligible"] if t["file_diff_status"] in ("D", "M")})

    # Check which files currently exist at this commit vs were deleted/renamed
    overlay_info = {"total": len(all_rel), "existed_at_commit": 0, "new_restored": 0, "files": all_rel}
    for rel in all_rel:
        target = wt / rel
        if target.exists():
            overlay_info["existed_at_commit"] += 1
        else:
            overlay_info["new_restored"] += 1
            target.parent.mkdir(parents=True, exist_ok=True)
        content = subprocess.check_output(["git", "show", f"{PRE_SHA}:{rel}"], cwd=str(REPO_ROOT))
        target.write_bytes(content)
    return overlay_info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--sha", required=True)
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    wt = RES / "worktrees" / "checkpoint"
    out_dir = RES / "data" / "runs" / f"ckpt_{args.label}"
    out_dir.mkdir(parents=True, exist_ok=True)
    files_map_path = RES / "data" / "deleted_test_files_map.json"
    files_map = json.loads(files_map_path.read_text())

    man_path = out_dir / "manifest.json"
    ov_path = out_dir / "overlay_info.json"
    is_finished = man_path.exists() and bool(json.loads(man_path.read_text()).get("finished_at"))
    already_overlaid = (
        args.skip_existing
        and ov_path.exists()
        and json.loads(ov_path.read_text()).get("sha") == args.sha
        and (wt / ".git").exists()
    )
    if not (args.skip_existing and is_finished):
        if not already_overlaid:
            ensure_worktree(wt, args.sha)
            run(["python3", str(RES / "scripts" / "machine-run"), "--label", "t3code-research-pw", "--", "timeout", "-k", "15", "300", str(RES / "scripts" / "run_isolated.sh"), "node", "apps/web/node_modules/playwright/cli.js", "install", "--only-shell", "chromium"], cwd=str(wt), check=False)
            ov = overlay_pre49319_files(wt, files_map)
            ov_path.write_text(json.dumps({
                "label": args.label,
                "sha": args.sha,
                "total_files": ov["total"],
                "existed_at_commit": ov["existed_at_commit"],
                "new_restored": ov["new_restored"],
            }, indent=2))
        run([
            "python3", str(RES / "scripts" / "run_suite.py"),
            "--worktree", str(wt),
            "--out-dir", str(out_dir),
            "--files-json", str(files_map_path),
        ] + (["--skip-existing"] if args.skip_existing else []))

    # Evaluate every eligible deleted test
    sys.path.insert(0, str(RES / "scripts"))
    from diff_deleted_tests import parse_run_dir
    tests, file_stats, _ = parse_run_dir(out_dir, str(wt))
    catalog = json.loads((RES / "data" / "deleted_tests_catalog.json").read_text())
    eligible = [t for t in catalog["deleted_eligible"] if t["file_diff_status"] in ("D", "M")]

    by_key = {(t["file"], t["fullName"], t["occurrence"]): t for t in tests}
    # Also fallback match without occurrence if occurrence shifted
    by_pair = defaultdict(list)
    for t in tests:
        by_pair[(t["file"], t["fullName"])].append(t)

    counts = Counter()
    failures = []
    file_errors = {}
    for f, st in file_stats.items():
        if st["status"] == "failed" and st["num_tests"] == 0:
            file_errors[f] = st["message"]

    for dt in eligible:
        k = (dt["file"], dt["fullName"], dt["occurrence"])
        res = by_key.get(k)
        if res is None and by_pair.get((dt["file"], dt["fullName"])):
            res = by_pair[(dt["file"], dt["fullName"])][0]

        if res is not None:
            st = res["status"]
            if st == "passed":
                counts["passed"] += 1
            elif st == "failed":
                counts["failed"] += 1
                failures.append({
                    "file": dt["file"],
                    "fullName": dt["fullName"],
                    "package": dt["package"],
                    "deletion_kind": dt["deletion_kind"],
                    "failureMessages": res.get("failureMessages", []),
                })
            else:
                counts[f"other_{st}"] += 1
        else:
            # Test did not execute (hidden behind compile/import error, suite error, or timeout)
            counts["not_measurable"] += 1
            fstat = file_stats.get(dt["file"])
            if fstat and fstat.get("message"):
                file_errors.setdefault(dt["file"], fstat["message"])

    # Group failures by file for easy analysis
    failures_by_file = defaultdict(list)
    for fl in failures:
        failures_by_file[fl["file"]].append(fl)

    summary = {
        "label": args.label,
        "sha": args.sha,
        "eligible_deleted_tests": len(eligible),
        "counts": dict(counts),
        "measurable_count": counts["passed"] + counts["failed"],
        "measurable_pct": round(100.0 * (counts["passed"] + counts["failed"]) / max(1, len(eligible)), 2),
        "failed_tests_count": len(failures),
        "failed_files_count": len(failures_by_file),
        "file_load_error_files_count": len(file_errors),
    }
    (out_dir / "eval_summary.json").write_text(json.dumps(summary, indent=2))
    (out_dir / "eval_failures.json").write_text(json.dumps(failures, indent=2))
    (out_dir / "eval_file_errors.json").write_text(json.dumps(file_errors, indent=2))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()

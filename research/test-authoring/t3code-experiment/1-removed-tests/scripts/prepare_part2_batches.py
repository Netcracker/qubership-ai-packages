#!/usr/bin/env python3
"""Prepare clean compact JSON batches for Part 2 CI failure classification (PRs, main+reruns, and Opus blind subsample).
Enriches main runs locally with git commit info and whether same failing test repeated on adjacent main runs."""
import json
import random
import subprocess
from collections import Counter
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
d = json.loads((OUT_DIR / "ci_failures_enriched.json").read_text())

tf_runs = [r for r in d["runs"] if r["has_test_job_failure"]]
rr_runs = d.get("rerun_passed_runs", [])

# Build compact record for each run
def compact(r, idx):
    jobs = []
    for j in r.get("test_jobs_detail", []):
        jobs.append({
            "job_id": j["job_id"],
            "job_name": j["job_name"],
            "html_url": j.get("html_url", ""),
            "failed_steps": j.get("failed_steps", []),
            "infra_hints": j.get("infra_hints", []),
            "failed_tests_total": j.get("failed_tests_total", len(j.get("failed_tests", []))),
            "failed_tests": j.get("failed_tests", [])[:8],
            "error_lines": j.get("error_lines", [])[:8],
            "log_tail": (j.get("log_tail") or "")[-600:],
        })
    rec = {
        "idx": idx,
        "kind": r["kind"],
        "run_id": r["run_id"],
        "run_attempt": r.get("run_attempt") or r.get("run_attempt_final") or 1,
        "created_at": r.get("created_at"),
        "html_url": r.get("html_url"),
        "head_sha": r.get("head_sha"),
        "pr_numbers": r.get("pr_numbers", []),
        "display_title": r.get("display_title"),
        "same_sha_passed_later": r.get("same_sha_passed_later", False),
        "same_sha_run_conclusions": r.get("same_sha_run_conclusions", []),
        "pr_state": r.get("pr_state"),
        "pr_merged": r.get("pr_merged"),
        "pr_title": r.get("pr_title"),
        "pr_commits_after_failure": r.get("pr_commits_after_failure", []),
        "followup_diff_files": r.get("followup_diff_files", []),
        "followup_diff_note": r.get("followup_diff_note", ""),
        "jobs": jobs,
    }
    # For main runs, also check local git show --stat of head_sha
    if "main" in r["kind"] and r.get("head_sha"):
        try:
            stat = subprocess.check_output(
                ["git", "show", "--stat", "--format=%s", r["head_sha"]],
                text=True, errors="replace", stderr=subprocess.DEVNULL
            )
            rec["main_commit_stat"] = stat[:800]
        except Exception:
            rec["main_commit_stat"] = ""
    return rec

pr_items = []
main_items = []
idx = 0
for r in tf_runs:
    idx += 1
    c = compact(r, idx)
    if r["kind"].endswith("_pr"):
        pr_items.append(c)
    else:
        main_items.append(c)
for r in rr_runs:
    idx += 1
    c = compact(r, idx)
    main_items.append(c)

(OUT_DIR / "part2_batch_pr.json").write_text(json.dumps(pr_items, indent=2))
(OUT_DIR / "part2_batch_main_reruns.json").write_text(json.dumps(main_items, indent=2))

rng = random.Random(20261230)
opus_sub = sorted(rng.sample(pr_items, 13) + rng.sample(main_items, 13), key=lambda x: x["idx"])
(OUT_DIR / "part2_opus_sub.json").write_text(json.dumps(opus_sub, indent=2))

print(f"Prepared Part 2 batches: PR={len(pr_items)}, main+reruns={len(main_items)}, opus_sub={len(opus_sub)}")
print("PR kinds:", Counter(x["kind"] for x in pr_items))
print("Main+rerun kinds:", Counter(x["kind"] for x in main_items))

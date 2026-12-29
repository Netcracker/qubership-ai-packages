#!/usr/bin/env python3
"""Expand pre_pr and post_pr failed CI run samples from 80 each to 180 each (same seed 20261228,
taking indices 80..180 of the shuffled pools), download logs for new test-job failures, and enrich."""
import json
import random
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
LOG_DIR = OUT_DIR / "logs"
sys.path.insert(0, str(RES / "scripts"))
from reparse_part2_logs import parse_log

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
RATE_FLOOR = 1700

class StripAuthRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is not None:
            new_req.headers.pop("Authorization", None)
            new_req.unredirected_hdrs.pop("Authorization", None)
        return new_req

opener = urllib.request.build_opener(StripAuthRedirectHandler())

def gh_get(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        rem = int(resp.headers.get("X-RateLimit-Remaining", "5000"))
        return json.loads(resp.read().decode()), rem

def download_job_log(job_id):
    log_path = LOG_DIR / f"job_{job_id}.log"
    if log_path.exists() and log_path.stat().st_size > 0:
        return log_path, 200
    req = urllib.request.Request(
        f"https://api.github.com/repos/pingdotgg/t3code/actions/jobs/{job_id}/logs",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    try:
        with opener.open(req, timeout=60) as resp:
            log_path.write_bytes(resp.read())
            return log_path, 200
    except urllib.error.HTTPError as e:
        return None, e.code
    except Exception as e:
        return None, str(e)

def is_test_job(job_name: str):
    n = job_name.lower()
    return n == "test" or n.startswith("test ") or n.startswith("test_") or "test web" in n or "test server" in n or "rust" in n

def main():
    enriched_path = OUT_DIR / "ci_failures_enriched.json"
    d = json.loads(enriched_path.read_text())
    existing_ids = {r["run_id"] for r in d["runs"]}
    rng = random.Random(20261228)

    pre_days = [f"2026-11-{d:02d}" for d in range(27, 31)] + [f"2026-12-{d:02d}" for d in range(1, 5)]
    post_days = [f"2026-12-{d:02d}" for d in range(6, 28)]

    def fetch_pool(days):
        pool = []
        rem = 5000
        for day in days:
            data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=100&event=pull_request&status=failure&created={day}..{day}")
            pool.extend(data.get("workflow_runs", []))
        by_id = {r["id"]: r for r in pool}
        lst = list(by_id.values())
        rng.shuffle(lst)
        return lst, rem

    pre_pool, rem = fetch_pool(pre_days)
    post_pool, rem = fetch_pool(post_days)
    cur_pre = sum(1 for r in d["runs"] if r["kind"]=="pre_pr")
    cur_post = sum(1 for r in d["runs"] if r["kind"]=="post_pr")
    new_pre = [r for r in pre_pool if r["id"] not in existing_ids][:max(0, 180-cur_pre)]
    new_post = [r for r in post_pool if r["id"] not in existing_ids][:max(0, 180-cur_post)]
    print(f"Expanding PR runs: +{len(new_pre)} pre_pr, +{len(new_post)} post_pr (rem={rem})", flush=True)

    added_tf = 0
    for idx, (kind, run) in enumerate([("pre_pr", r) for r in new_pre] + [("post_pr", r) for r in new_post], 1):
        if rem < RATE_FLOOR:
            break
        rid = run["id"]
        head_sha = run["head_sha"]
        pr_nums = [p["number"] for p in run.get("pull_requests", [])]
        try:
            jdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{rid}/jobs?per_page=100")
        except Exception:
            continue
        jobs = jdata.get("jobs", [])
        fj = [j for j in jobs if j.get("conclusion") == "failure"]
        ftj = [j for j in fj if is_test_job(j["name"])]
        foj = [j["name"] for j in fj if not is_test_job(j["name"])]
        rec = {
            "kind": kind,
            "run_id": rid,
            "run_number": run.get("run_number"),
            "run_attempt": run.get("run_attempt", 1),
            "created_at": run.get("created_at"),
            "html_url": run.get("html_url"),
            "head_sha": head_sha,
            "head_branch": run.get("head_branch"),
            "pr_numbers": pr_nums,
            "display_title": run.get("display_title"),
            "total_jobs": len(jobs),
            "failed_job_names": [j["name"] for j in fj],
            "failed_test_job_names": [j["name"] for j in ftj],
            "failed_other_job_names": foj,
            "has_test_job_failure": len(ftj) > 0,
            "same_sha_passed_later": False,
            "test_jobs_detail": [],
        }
        if ftj:
            added_tf += 1
            sdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?head_sha={head_sha}&per_page=10")
            concs = [(r["id"], r.get("run_attempt", 1), r.get("conclusion"), r.get("created_at")) for r in sdata.get("workflow_runs", [])]
            rec["same_sha_run_conclusions"] = concs
            rec["same_sha_passed_later"] = any(c[2] == "success" for c in concs)
            if pr_nums and rem > RATE_FLOOR:
                try:
                    pr_info, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_nums[0]}")
                    rec["pr_state"] = pr_info.get("state")
                    rec["pr_merged"] = pr_info.get("merged")
                    rec["pr_merge_commit_sha"] = pr_info.get("merge_commit_sha")
                    rec["pr_title"] = pr_info.get("title")
                    cdata, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_nums[0]}/commits?per_page=50")
                    shas = [(c["sha"], c["commit"]["message"].splitlines()[0][:120]) for c in cdata]
                    rec["pr_commits_count"] = len(shas)
                    idx_m = [i for i, (s, _) in enumerate(shas) if s == head_sha]
                    after = shas[idx_m[0]+1:idx_m[0]+6] if idx_m else []
                    rec["pr_commits_after_failure"] = after
                    if after and rem > RATE_FLOOR:
                        comp, rem = gh_get(f"repos/pingdotgg/t3code/compare/{head_sha}...{after[-1][0]}")
                        rec["followup_diff_files"] = [
                            {"filename": f["filename"], "status": f["status"], "additions": f["additions"], "deletions": f["deletions"]}
                            for f in comp.get("files", [])[:40]
                        ]
                        rec["followup_diff_total_files"] = len(comp.get("files", []))
                except Exception as e:
                    rec["pr_fetch_error"] = str(e)
            for j in ftj[:3]:
                lp, st = download_job_log(j["id"])
                jrec = {
                    "job_id": j["id"],
                    "job_name": j["name"],
                    "html_url": j.get("html_url"),
                    "failed_steps": [s["name"] for s in j.get("steps", []) if s.get("conclusion") == "failure"],
                    "log_status": st,
                    "log_path": str(lp) if lp else None,
                    "failed_tests": [],
                    "infra_hints": [],
                    "error_lines": [],
                }
                if lp:
                    ft, hints, err_lines = parse_log(lp.read_text(errors="replace"))
                    jrec["failed_tests"] = ft[:30]
                    jrec["failed_tests_total"] = len(ft)
                    jrec["infra_hints"] = hints
                    jrec["error_lines"] = err_lines
                rec["test_jobs_detail"].append(jrec)
        d["runs"].append(rec)
        if idx % 40 == 0:
            enriched_path.write_text(json.dumps(d, indent=2))
            print(f"Progress {idx}/200 | new_test_job_failures={added_tf} | rem={rem}", flush=True)

    d["counts"]["pre_pr_sampled"] = sum(1 for r in d["runs"] if r["kind"] == "pre_pr")
    d["counts"]["post_pr_sampled"] = sum(1 for r in d["runs"] if r["kind"] == "post_pr")
    d["final_rate_remaining"] = rem
    enriched_path.write_text(json.dumps(d, indent=2))
    tf = [r for r in d["runs"] if r["has_test_job_failure"]]
    print("EXPANSION DONE! Test-job failures by kind:", Counter(r["kind"] for r in tf), "rem=", rem)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Collect a seeded random sample of failed CI runs on PRs and failed runs on main,
before (2026-11-27..2026-12-04) and after (2026-12-06..2026-12-27) PR #49319.
Extracts failed test jobs, downloads job logs, parses failed test names, and checks
whether the same commit passed on a rerun (flake check) or what subsequent commits on the PR did.
Respects GitHub rate limit: stops if remaining < 1600."""
import json
import random
import re
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
LOG_DIR = OUT_DIR / "logs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
RATE_FLOOR = 1650

def gh_get(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        rem = int(resp.headers.get("X-RateLimit-Remaining", "5000"))
        data = json.loads(resp.read().decode())
        return data, rem

def download_job_log(job_id):
    log_path = LOG_DIR / f"job_{job_id}.log"
    if log_path.exists() and log_path.stat().st_size > 0:
        return log_path, None
    req = urllib.request.Request(
        f"https://api.github.com/repos/pingdotgg/t3code/actions/jobs/{job_id}/logs",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read()
            log_path.write_bytes(raw)
            return log_path, 200
    except urllib.error.HTTPError as e:
        return None, e.code
    except Exception as e:
        return None, str(e)

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z\s?")

def parse_vitest_failures(log_text: str):
    """Extract failed test file + test names + error snippets from a Vitest / node:test / pytest CI log."""
    lines = [TS_RE.sub("", ANSI_RE.sub("", l)) for l in log_text.splitlines()]
    failed_tests = []
    seen = set()
    # Vitest summary lines: "FAIL  path/to/file.test.ts > describe > test name"
    # or "× test name" / "❯ path/to/file.test.ts"
    for i, line in enumerate(lines):
        m = re.match(r"^\s*FAIL\s+(?:\[[^\]]+\]\s+)?(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)(?:\s+>\s+(.+))?$", line)
        if m:
            fpath = m.group(1)
            tname = (m.group(2) or "<file-level>").strip()
            key = (fpath, tname)
            if key not in seen:
                seen.add(key)
                # Grab next ~8 lines of error context
                ctx = "\n".join(lines[i+1:min(len(lines), i+10)])
                failed_tests.append({"file": fpath, "test": tname, "snippet": ctx[:600]})
        # node --test: "not ok N - name"
        m2 = re.match(r"^\s*not ok \d+\s+-\s+(.+)$", line)
        if m2:
            tname = m2.group(1).strip()
            key = ("node:test", tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+8)])
                failed_tests.append({"file": "node:test", "test": tname, "snippet": ctx[:500]})
    # Also check for infra / runner / OOM / timeout / network signals
    infra_hints = []
    full_tail = "\n".join(lines[-80:])
    for pat, label in [
        (r"The operation was canceled|exceeded the maximum execution time", "timeout_or_canceled"),
        (r"FATAL ERROR:.*heap out of memory|JavaScript heap out of memory|Exit code 137|Killed", "oom_or_sigkill"),
        (r"ETIMEDOUT|ECONNRESET|EAI_AGAIN|502 Bad Gateway|503 Service|429 Too Many|Failed to download|Mirror sync", "network_or_registry"),
        (r"Cache service responded with|task-cache", "cache_service"),
        (r"The runner has received a shutdown signal|lost communication with the server", "runner_shutdown"),
        (r"apt-get.*failed|Failed to fetch", "apt_mirror"),
    ]:
        if re.search(pat, log_text, re.IGNORECASE):
            infra_hints.append(label)
    return failed_tests, infra_hints, full_tail[-1500:]

def is_test_job(job_name: str):
    n = job_name.lower()
    return (
        n == "test"
        or n.startswith("test ")
        or n.startswith("test_")
        or "test web" in n
        or "test server" in n
        or "rust" in n
    )

def list_runs_paged(query_params: str, max_pages=10):
    runs = []
    rem = 5000
    for page in range(1, max_pages + 1):
        data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=100&page={page}&{query_params}")
        batch = data.get("workflow_runs", [])
        runs.extend(batch)
        if len(batch) < 100 or rem < RATE_FLOOR:
            break
    return runs, rem

def sample_pr_runs_across_days(days, target_n, rng):
    """Collect failed PR runs across multiple days (avoiding the 1000-result API cap per query) and randomly sample target_n."""
    pool = []
    rem = 5000
    for d in days:
        data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=100&event=pull_request&status=failure&created={d}..{d}")
        pool.extend(data.get("workflow_runs", []))
        if rem < RATE_FLOOR:
            break
    # Deduplicate by run id
    by_id = {r["id"]: r for r in pool}
    pool = list(by_id.values())
    rng.shuffle(pool)
    return pool[:target_n], len(by_id), rem

def inspect_run(run, kind):
    run_id = run["id"]
    head_sha = run["head_sha"]
    pr_nums = [p["number"] for p in run.get("pull_requests", [])]
    jdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{run_id}/jobs?per_page=100")
    jobs = jdata.get("jobs", [])
    failed_jobs = [j for j in jobs if j.get("conclusion") == "failure"]
    failed_test_jobs = [j for j in failed_jobs if is_test_job(j["name"])]
    failed_other_jobs = [j["name"] for j in failed_jobs if not is_test_job(j["name"])]

    rec = {
        "kind": kind,
        "run_id": run_id,
        "run_number": run.get("run_number"),
        "run_attempt": run.get("run_attempt", 1),
        "created_at": run.get("created_at"),
        "html_url": run.get("html_url"),
        "head_sha": head_sha,
        "head_branch": run.get("head_branch"),
        "pr_numbers": pr_nums,
        "display_title": run.get("display_title"),
        "total_jobs": len(jobs),
        "failed_job_names": [j["name"] for j in failed_jobs],
        "failed_test_job_names": [j["name"] for j in failed_test_jobs],
        "failed_other_job_names": failed_other_jobs,
        "has_test_job_failure": len(failed_test_jobs) > 0,
        "same_sha_passed_later": None,
        "same_sha_run_conclusions": [],
        "test_jobs_detail": [],
    }

    if not failed_test_jobs:
        return rec, rem

    # Check if the SAME commit SHA later passed CI (flake indicator!)
    sdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?head_sha={head_sha}&per_page=10")
    concs = [(r["id"], r.get("run_attempt", 1), r.get("conclusion"), r.get("created_at")) for r in sdata.get("workflow_runs", [])]
    rec["same_sha_run_conclusions"] = concs
    rec["same_sha_passed_later"] = any(c[2] == "success" for c in concs)

    # Check PR status & commits if PR run (to see if subsequent commit fixed product code vs updated tests!)
    if pr_nums and rem > RATE_FLOOR:
        pr_num = pr_nums[0]
        try:
            pr_info, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_num}")
            rec["pr_state"] = pr_info.get("state")
            rec["pr_merged"] = pr_info.get("merged")
            rec["pr_merge_commit_sha"] = pr_info.get("merge_commit_sha")
            rec["pr_title"] = pr_info.get("title")
            # List PR commits to see if there were follow-up commits after head_sha
            cdata, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_num}/commits?per_page=50")
            shas = [(c["sha"], c["commit"]["message"].splitlines()[0][:120]) for c in cdata]
            rec["pr_commits_count"] = len(shas)
            rec["pr_commits_after_failure"] = []
            idx_match = [i for i, (s, _) in enumerate(shas) if s == head_sha]
            if idx_match:
                rec["pr_commits_after_failure"] = shas[idx_match[0]+1:idx_match[0]+6]
        except Exception as e:
            rec["pr_fetch_error"] = str(e)

    # Download logs for up to 3 failed test jobs per run
    for j in failed_test_jobs[:3]:
        log_path, status = download_job_log(j["id"])
        failed_steps = [s["name"] for s in j.get("steps", []) if s.get("conclusion") == "failure"]
        jrec = {
            "job_id": j["id"],
            "job_name": j["name"],
            "html_url": j.get("html_url"),
            "failed_steps": failed_steps,
            "log_status": status,
            "log_path": str(log_path) if log_path else None,
            "failed_tests": [],
            "infra_hints": [],
            "log_tail": "",
        }
        if log_path:
            txt = log_path.read_text(errors="replace")
            ft, hints, tail = parse_vitest_failures(txt)
            jrec["failed_tests"] = ft[:30]
            jrec["failed_tests_total"] = len(ft)
            jrec["infra_hints"] = hints
            jrec["log_tail"] = tail
        rec["test_jobs_detail"].append(jrec)

    return rec, rem

def main():
    rng = random.Random(20261228)
    out_file = OUT_DIR / "ci_failures_raw.json"

    # 1. All failed main runs: pre (Nov 27..Dec 04) and post (Dec 06..Dec 27)
    print("Fetching failed main runs (pre & post)...", flush=True)
    pre_main_runs, rem = list_runs_paged("event=push&branch=main&status=failure&created=2026-11-27..2026-12-04", max_pages=2)
    post_main_runs, rem = list_runs_paged("event=push&branch=main&status=failure&created=2026-12-06..2026-12-27", max_pages=2)
    print(f"Found main failed runs: pre={len(pre_main_runs)}, post={len(post_main_runs)}, rem={rem}", flush=True)

    # 2. Seeded sample of failed PR runs: pre (Nov 27..Dec 04) and post (Dec 06..Dec 27)
    pre_days = [f"2026-11-{d:02d}" for d in range(27, 31)] + [f"2026-12-{d:02d}" for d in range(1, 5)]
    post_days = [f"2026-12-{d:02d}" for d in range(6, 28)]
    print("Sampling failed PR runs across days...", flush=True)
    pre_pr_sample, pre_pr_pool, rem = sample_pr_runs_across_days(pre_days, 80, rng)
    post_pr_sample, post_pr_pool, rem = sample_pr_runs_across_days(post_days, 80, rng)
    print(f"Sampled PR failed runs: pre={len(pre_pr_sample)}/{pre_pr_pool}, post={len(post_pr_sample)}/{post_pr_pool}, rem={rem}", flush=True)

    # Also sample 40 from post_main if >50, or inspect all 42 pre_main and 50 post_main
    rng.shuffle(post_main_runs)
    post_main_sample = post_main_runs[:50]

    results = {
        "seed": 20261228,
        "counts": {
            "pre_main_total": len(pre_main_runs),
            "post_main_total": len(post_main_runs),
            "post_main_sampled": len(post_main_sample),
            "pre_pr_pool": pre_pr_pool,
            "pre_pr_sampled": len(pre_pr_sample),
            "post_pr_pool": post_pr_pool,
            "post_pr_sampled": len(post_pr_sample),
        },
        "runs": [],
    }

    all_targets = (
        [("pre_main", r) for r in pre_main_runs] +
        [("post_main", r) for r in post_main_sample] +
        [("pre_pr", r) for r in pre_pr_sample] +
        [("post_pr", r) for r in post_pr_sample]
    )

    for idx, (kind, run) in enumerate(all_targets, 1):
        if rem < RATE_FLOOR:
            print(f"Stopping early at {idx}/{len(all_targets)} due to rate limit floor rem={rem}", flush=True)
            break
        try:
            rec, rem = inspect_run(run, kind)
            results["runs"].append(rec)
        except Exception as e:
            print(f"Error on {kind} run {run['id']}: {e}", flush=True)
        if idx % 20 == 0:
            out_file.write_text(json.dumps(results, indent=2))
            tf = sum(1 for x in results["runs"] if x["has_test_job_failure"])
            print(f"Progress {idx}/{len(all_targets)} | test_job_failures={tf} | rem={rem}", flush=True)

    results["final_rate_remaining"] = rem
    out_file.write_text(json.dumps(results, indent=2))
    print(f"DONE! Total inspected={len(results['runs'])}, with test job failure={sum(1 for x in results['runs'] if x['has_test_job_failure'])}, rem={rem}", flush=True)

if __name__ == "__main__":
    main()

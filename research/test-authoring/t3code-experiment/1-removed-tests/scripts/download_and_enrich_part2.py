#!/usr/bin/env python3
"""1. Download all 110 failed test job logs from ci_failures_raw.json (stripping Authorization on redirect).
2. Sample rerun-passed runs (status=success, run_attempt>=2) on PRs and main, pre & post #49319,
   and download their attempt-1 failed test job logs (direct proof of flakes!).
3. Enrich PR test failures with the git/GitHub diff of commits after head_sha so we can distinguish
   product-code fixes vs updated test expectations.
4. Parse Vitest / node:test / pytest failed test identities cleanly."""
import json
import random
import re
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
LOG_DIR = OUT_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
RATE_FLOOR = 1650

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
            raw = resp.read()
            log_path.write_bytes(raw)
            return log_path, 200
    except urllib.error.HTTPError as e:
        return None, e.code
    except Exception as e:
        return None, str(e)

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z\s?")

def parse_ci_log(log_text: str):
    lines = [TS_RE.sub("", ANSI_RE.sub("", l)) for l in log_text.splitlines()]
    failed_tests = []
    seen = set()
    for i, line in enumerate(lines):
        # Vitest failure block header:
        # " FAIL  src/foo.test.ts > suite > test name"
        # " FAIL  [browser] src/foo.browser.test.tsx > ..."
        # " FAIL  apps/server/src/foo.test.ts [ apps/server/src/foo.test.ts ]"
        m = re.match(r"^\s*FAIL\s+(?:\[[^\]]+\]\s+)?(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)(?:\s+>\s+(.+))?$", line)
        if m:
            fpath = m.group(1)
            tname = (m.group(2) or "<file-level>").strip()
            key = (fpath, tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+12)])
                failed_tests.append({"file": fpath, "test": tname, "snippet": ctx[:700]})
            continue
        # Vitest summary line: " × path/to/file.test.ts > describe > name" or " ❯ file.test.ts (N tests | M failed)"
        m2 = re.match(r"^\s*[×✕]\s+(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)\s+>\s+(.+)$", line)
        if m2:
            fpath = m2.group(1)
            tname = re.sub(r"\s+\d+ms$", "", m2.group(2)).strip()
            key = (fpath, tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+10)])
                failed_tests.append({"file": fpath, "test": tname, "snippet": ctx[:700]})
            continue
        # node --test: "not ok N - name"
        m3 = re.match(r"^\s*not ok \d+\s+-\s+(.+)$", line)
        if m3:
            tname = m3.group(1).strip()
            key = ("node:test", tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+8)])
                failed_tests.append({"file": "node:test", "test": tname, "snippet": ctx[:500]})
            continue
        # Rust cargo test: "test foo::bar ... FAILED"
        m4 = re.match(r"^test\s+(\S+)\s+\.\.\.\s+FAILED$", line)
        if m4:
            tname = m4.group(1).strip()
            key = ("cargo:test", tname)
            if key not in seen:
                seen.add(key)
                failed_tests.append({"file": "cargo:test", "test": tname, "snippet": ""})

    infra_hints = []
    for pat, label in [
        (r"The operation was canceled|exceeded the maximum execution time", "timeout_or_canceled"),
        (r"FATAL ERROR:.*heap out of memory|JavaScript heap out of memory|Exit code 137|Killed", "oom_or_sigkill"),
        (r"ETIMEDOUT|ECONNRESET|EAI_AGAIN|502 Bad Gateway|503 Service|429 Too Many|Failed to download|Mirror sync", "network_or_registry"),
        (r"Cache service responded with|task-cache.*error", "cache_service"),
        (r"The runner has received a shutdown signal|lost communication with the server", "runner_shutdown"),
        (r"apt-get.*failed|Failed to fetch", "apt_mirror"),
        (r"Error: Test timed out in \d+ms", "vitest_test_timeout"),
        (r"Failed to load url|Cannot find module|SyntaxError|Transform failed", "compile_or_import_error"),
    ]:
        if re.search(pat, log_text, re.IGNORECASE):
            infra_hints.append(label)

    # Also capture Vitest "Test Files" / "Tests" summary lines and "##[error]" lines
    err_lines = [l for l in lines if "##[error]" in l or "AssertionError" in l or "Test Files " in l or "Tests  " in l][:20]
    tail = "\n".join(lines[-50:])
    return failed_tests, infra_hints, err_lines, tail[-1500:]

def is_test_job(job_name: str):
    n = job_name.lower()
    return n == "test" or n.startswith("test ") or n.startswith("test_") or "test web" in n or "test server" in n or "rust" in n

def main():
    raw_path = OUT_DIR / "ci_failures_raw.json"
    d = json.loads(raw_path.read_text())
    rem = 4300

    # Step 1: Download all logs for existing 96 failed test-job runs
    dl_ok = 0
    dl_fail = 0
    for r in d["runs"]:
        if not r["has_test_job_failure"]:
            continue
        for j in r["test_jobs_detail"]:
            lp, st = download_job_log(j["job_id"])
            j["log_status"] = st
            j["log_path"] = str(lp) if lp else None
            if lp:
                dl_ok += 1
                txt = lp.read_text(errors="replace")
                ft, hints, err_lines, tail = parse_ci_log(txt)
                j["failed_tests"] = ft[:30]
                j["failed_tests_total"] = len(ft)
                j["infra_hints"] = hints
                j["error_lines"] = err_lines
                j["log_tail"] = tail
            else:
                dl_fail += 1

        # Enrich PR runs with subsequent commit file changes (compare head_sha..next_or_merge)
        if r["kind"].endswith("_pr") and r.get("pr_numbers") and rem > RATE_FLOOR:
            pr_num = r["pr_numbers"][0]
            after = r.get("pr_commits_after_failure") or []
            if after:
                # Compare head_sha...last_commit_after (or merge commit)
                target_sha = after[-1][0]
                try:
                    comp, rem = gh_get(f"repos/pingdotgg/t3code/compare/{r['head_sha']}...{target_sha}")
                    files_changed = [
                        {"filename": f["filename"], "status": f["status"], "additions": f["additions"], "deletions": f["deletions"]}
                        for f in comp.get("files", [])[:40]
                    ]
                    r["followup_diff_files"] = files_changed
                    r["followup_diff_total_files"] = len(comp.get("files", []))
                except Exception as e:
                    r["followup_diff_error"] = str(e)
            elif r.get("pr_merged") and r.get("pr_merge_commit_sha"):
                # Was head_sha merged directly (e.g. rerun passed or squash of same tree)?
                r["followup_diff_note"] = "no_commits_after_failure_and_pr_merged"

    print(f"Step 1 done: downloaded={dl_ok}, failed_dl={dl_fail}, rem={rem}", flush=True)

    # Step 2: Sample rerun-passed runs (conclusion=success, run_attempt>=2) to capture flakes!
    # Check PR and main runs in pre (Nov27..Dec04) and post (Dec06..Dec27)
    rng = random.Random(20261229)
    rerun_samples = []
    for label, q in [
        ("pre_main_rerun", "event=push&branch=main&status=success&created=2026-11-27..2026-12-04"),
        ("post_main_rerun", "event=push&branch=main&status=success&created=2026-12-06..2026-12-27"),
        ("pre_pr_rerun", "event=pull_request&status=success&created=2026-11-27..2026-12-04"),
        ("post_pr_rerun", "event=pull_request&status=success&created=2026-12-06..2026-12-27"),
    ]:
        if rem < RATE_FLOOR:
            break
        # Fetch up to 4 pages (400 runs) and filter run_attempt >= 2
        pool = []
        total_scanned = 0
        for page in range(1, 5):
            data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=100&page={page}&{q}")
            batch = data.get("workflow_runs", [])
            total_scanned += len(batch)
            for run in batch:
                if (run.get("run_attempt") or 1) >= 2:
                    pool.append(run)
            if len(batch) < 100 or rem < RATE_FLOOR:
                break
        rng.shuffle(pool)
        chosen = pool[:25]
        print(f"Rerun scan {label}: scanned={total_scanned}, run_attempt>=2 found={len(pool)}, inspecting={len(chosen)}, rem={rem}", flush=True)
        for run in chosen:
            if rem < RATE_FLOOR:
                break
            rid = run["id"]
            # Check attempt 1 jobs to see what failed before passing on rerun!
            try:
                jdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{rid}/attempts/1/jobs?per_page=100")
            except Exception:
                continue
            jobs = jdata.get("jobs", [])
            fj = [j for j in jobs if j.get("conclusion") == "failure" and is_test_job(j["name"])]
            if not fj:
                continue
            rec = {
                "kind": label,
                "run_id": rid,
                "run_attempt_final": run.get("run_attempt"),
                "created_at": run.get("created_at"),
                "html_url": run.get("html_url"),
                "head_sha": run.get("head_sha"),
                "pr_numbers": [p["number"] for p in run.get("pull_requests", [])],
                "display_title": run.get("display_title"),
                "same_sha_passed_later": True,
                "scanned_pool_total": total_scanned,
                "scanned_rerun_total": len(pool),
                "test_jobs_detail": [],
            }
            for j in fj[:2]:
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
                    txt = lp.read_text(errors="replace")
                    ft, hints, err_lines, tail = parse_ci_log(txt)
                    jrec["failed_tests"] = ft[:20]
                    jrec["failed_tests_total"] = len(ft)
                    jrec["infra_hints"] = hints
                    jrec["error_lines"] = err_lines
                    jrec["log_tail"] = tail
                rec["test_jobs_detail"].append(jrec)
            rerun_samples.append(rec)

    d["rerun_passed_runs"] = rerun_samples
    d["final_rate_remaining"] = rem
    out_enriched = OUT_DIR / "ci_failures_enriched.json"
    out_enriched.write_text(json.dumps(d, indent=2))

    # Print quick stats
    tf = [r for r in d["runs"] if r["has_test_job_failure"]]
    parsed_runs = sum(1 for r in tf if any(j["failed_tests"] for j in r["test_jobs_detail"]))
    rerun_parsed = sum(1 for r in rerun_samples if any(j["failed_tests"] for j in r["test_jobs_detail"]))
    print(f"ALL DONE! Final-failed test runs={len(tf)} (with parsed tests={parsed_runs}); Rerun-passed test-flake runs={len(rerun_samples)} (with parsed tests={rerun_parsed}); rem={rem}")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Find exact earliest date with available GitHub Actions logs & artifacts, and count failed CI runs."""
import json
import subprocess
import urllib.request
from pathlib import Path

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

def gh_get(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req) as resp:
        rem = resp.headers.get("X-RateLimit-Remaining")
        return json.loads(resp.read().decode()), int(rem) if rem else None

def check_log_status(job_id):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(
        f"https://api.github.com/repos/pingdotgg/t3code/actions/jobs/{job_id}/logs",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    try:
        resp = opener.open(req)
        return resp.status
    except urllib.error.HTTPError as e:
        return e.code

# Check daily log availability from Nov 20 to Dec 2
for day in ["2026-11-18", "2026-11-20", "2026-11-22", "2026-11-24", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28"]:
    data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=1&status=failure&created={day}..{day}")
    runs = data.get("workflow_runs", [])
    if not runs:
        print(f"{day}: no runs")
        continue
    run = runs[0]
    jobs_data, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{run['id']}/jobs?per_page=5")
    jobs = jobs_data.get("jobs", [])
    if not jobs:
        print(f"{day}: run={run['id']} no jobs")
        continue
    code = check_log_status(jobs[0]["id"])
    print(f"{day}: total_failed={data['total_count']} run={run['id']} job={jobs[0]['id']} log_http={code} rem={rem}")

# Count total failed runs on PR vs push(main) before (#49319: 2026-12-05T09:32Z) and after
print("\n=== COUNTS OF FAILED CI RUNS ===")
for label, q in [
    ("pre_PR (Nov27..Dec04)", "event=pull_request&status=failure&created=2026-11-27..2026-12-04"),
    ("pre_main (Nov27..Dec04)", "event=push&branch=main&status=failure&created=2026-11-27..2026-12-04"),
    ("post_PR (Dec06..Dec27)", "event=pull_request&status=failure&created=2026-12-06..2026-12-27"),
    ("post_main (Dec06..Dec27)", "event=push&branch=main&status=failure&created=2026-12-06..2026-12-27"),
]:
    data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=1&{q}")
    print(f"  {label:28s}: total_count={data['total_count']} (rem={rem})")

#!/usr/bin/env python3
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

def gh_get(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req) as resp:
        rem = int(resp.headers.get("X-RateLimit-Remaining", "0"))
        return json.loads(resp.read().decode()), rem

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

# 1. Exact retention boundary check (90 days before 2026-12-28 is 2026-09-29; let's check Sep 28..Nov 18)
print("=== EXACT LOG RETENTION PROBE ===")
for day in ["2026-09-25", "2026-09-30", "2026-10-15", "2026-11-01", "2026-11-10", "2026-11-15", "2026-11-17"]:
    data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=5&status=failure&created={day}..{day}")
    found = False
    for run in data.get("workflow_runs", []):
        jdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{run['id']}/jobs?per_page=5")
        jobs = jdata.get("jobs", [])
        if jobs:
            code = check_log_status(jobs[0]["id"])
            adata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{run['id']}/artifacts?per_page=5")
            arts = [(a["name"], a["expired"]) for a in adata.get("artifacts", [])]
            print(f"  {day}: run={run['id']} job={jobs[0]['id']} log_http={code} artifacts={arts[:3]} rem={rem}")
            found = True
            break
    if not found:
        print(f"  {day}: no run with jobs in first 5 (total_count={data.get('total_count')})")

# Also check post_main failed count
data, rem = gh_get("repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=1&event=push&branch=main&status=failure&created=2026-12-06..2026-12-27")
print(f"\npost_main (Dec06..Dec27) failed runs: {data['total_count']} (rem={rem})")
data2, rem = gh_get("repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page=1&event=push&branch=main&status=failure&created=2026-11-18..2026-12-04")
print(f"pre_main (Nov18..Dec04) failed runs: {data2['total_count']} (rem={rem})")

# 2. Enrich Part 4 sample with PR bodies
p4_path = RES / "data" / "part4_sample.json"
p4 = json.loads(p4_path.read_text())
fetched = 0
for c in p4["commits"]:
    if c.get("pr_body") is not None:
        continue
    pr_num = c.get("pr_number")
    if not pr_num:
        c["pr_body"] = ""
        continue
    try:
        pr, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_num}")
        c["pr_title"] = pr.get("title", "")
        c["pr_body"] = (pr.get("body") or "")[:4000]
        fetched += 1
        if rem < 1600:
            print(f"Stopping PR fetch early: rem={rem}")
            break
    except Exception as e:
        c["pr_body"] = f"ERROR: {e}"
p4_path.write_text(json.dumps(p4, indent=2))
print(f"Enriched {fetched} Part 4 commits with PR bodies. API remaining={rem}")

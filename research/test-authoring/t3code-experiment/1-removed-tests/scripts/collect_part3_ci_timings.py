#!/usr/bin/env python3
"""Collect clean green CI runs on main immediately before and after #49319 (plus a few recent Dec 2026 runs)
to measure exact CI job durations, startup overhead, and per-file test durations for Part 3."""
import json
import os
import re
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/t3code-tests-research"
RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part3_ci_timings"
LOG_DIR = OUT_DIR / "logs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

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

def dl_log(job_id):
    p = LOG_DIR / f"job_{job_id}.log"
    if p.exists() and p.stat().st_size > 0:
        return p
    req = urllib.request.Request(
        f"https://api.github.com/repos/pingdotgg/t3code/actions/jobs/{job_id}/logs",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with opener.open(req, timeout=60) as resp:
        p.write_bytes(resp.read())
    return p

def iso_dur(s, e):
    if not s or not e:
        return None
    t0 = datetime.fromisoformat(s.replace("Z", "+00:00"))
    t1 = datetime.fromisoformat(e.replace("Z", "+00:00"))
    return round((t1 - t0).total_seconds(), 2)

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z\s?")

def parse_vitest_timings(log_text: str):
    """Parse Vitest Duration breakdown and per-file durations from CI job logs."""
    lines = [TS_RE.sub("", ANSI_RE.sub("", l)) for l in log_text.splitlines()]
    summaries = []
    files = []
    # Vitest summary: "   Duration  64.32s (transform 12.3s, setup 1.2s, import 30.1s, tests 45.2s, environment 0ms)"
    dur_re = re.compile(r"^\s*Duration\s+([\d.]+)(ms|s)\s+\(([^)]+)\)")
    # Per-file lines (if printed): " ✓ src/foo.test.ts (12 tests) 345ms"
    file_re = re.compile(r"^\s*[✓✔]\s+(?:(?:browser\s*\([^)]+\)|unit|react|\[[^\]]+\])\s+)?(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)\s+\((\d+)\s+tests?[^)]*\)\s+([\d.]+)(ms|s)")
    for l in lines:
        m = dur_re.match(l)
        if m:
            val = float(m.group(1))
            if m.group(2) == "ms":
                val /= 1000.0
            summaries.append({"duration_s": val, "breakdown": m.group(3)})
        m2 = file_re.match(l)
        if m2:
            val = float(m2.group(3))
            if m2.group(4) == "s":
                val *= 1000.0
            files.append({"file": m2.group(1), "tests": int(m2.group(2)), "ms": round(val, 2)})
    return summaries, files

# Fetch green main runs right before #49319 (2026-12-04..2026-12-05T09:30Z) and right after (2026-12-05T09:35Z..2026-12-06)
# Plus green PR runs before and after to see real CI PR durations too!
results = {"main_pre": [], "main_post": [], "pr_pre_sample": [], "pr_post_sample": []}

for key, q, limit, dl_logs in [
    ("main_pre", "event=push&branch=main&status=success&created=2026-12-04T18:00:00Z..2026-12-05T09:32:00Z", 5, True),
    ("main_post", "event=push&branch=main&status=success&created=2026-12-05T09:32:00Z..2026-12-06T06:00:00Z", 5, True),
    ("pr_pre_sample", "event=pull_request&status=success&created=2026-12-04T00:00:00Z..2026-12-05T08:00:00Z", 30, False),
    ("pr_post_sample", "event=pull_request&status=success&created=2026-12-06T00:00:00Z..2026-12-07T08:00:00Z", 30, False),
]:
    data, rem = gh_get(f"repos/pingdotgg/t3code/actions/workflows/ci.yml/runs?per_page={limit}&{q}")
    runs = data.get("workflow_runs", [])
    print(f"{key}: found {len(runs)} runs (rem={rem})", flush=True)
    for idx, run in enumerate(runs):
        jdata, rem = gh_get(f"repos/pingdotgg/t3code/actions/runs/{run['id']}/jobs?per_page=100")
        jobs_out = []
        for j in jdata.get("jobs", []):
            steps = {s["name"]: iso_dur(s.get("started_at"), s.get("completed_at")) for s in j.get("steps", [])}
            jrec = {
                "job_id": j["id"],
                "name": j["name"],
                "conclusion": j.get("conclusion"),
                "dur_s": iso_dur(j.get("started_at"), j.get("completed_at")),
                "test_step_s": steps.get("Test"),
                "setup_step_s": steps.get("Setup Vite+"),
                "steps": steps,
            }
            # Download logs for first 2 main_pre and first 2 main_post runs (test jobs only)
            if dl_logs and idx < 2 and j.get("conclusion") == "success" and (
                j["name"] == "Test" or j["name"].startswith("Test Web") or j["name"].startswith("Test Server")
            ):
                lp = dl_log(j["id"])
                sums, fls = parse_vitest_timings(lp.read_text(errors="replace"))
                jrec["vitest_summaries"] = sums
                jrec["vitest_file_count_parsed"] = len(fls)
                if fls:
                    (OUT_DIR / f"files_{key}_{run['id']}_{j['id']}.json").write_text(json.dumps(fls))
            jobs_out.append(jrec)
        results[key].append({
            "run_id": run["id"],
            "head_sha": run["head_sha"],
            "created_at": run["created_at"],
            "display_title": run["display_title"],
            "jobs": jobs_out,
        })

(OUT_DIR / "ci_timings_summary.json").write_text(json.dumps(results, indent=2))

# Print clean summary of Test / Test Web / Test Server step durations on main_pre vs main_post
for key in ["main_pre", "main_post", "pr_pre_sample", "pr_post_sample"]:
    print(f"\n=== {key} (n={len(results[key])}) ===")
    for r in results[key][:3]:
        t_jobs = [(j["name"], j["dur_s"], j["test_step_s"]) for j in r["jobs"] if j["conclusion"] == "success" and ("Test" in j["name"])]
        print(f"  run={r['run_id']} sha={r['head_sha'][:8]} | {r['display_title'][:55]}")
        print(f"    jobs (name, total_s, test_step_s): {t_jobs}")
print(f"\nAPI remaining: {rem}")

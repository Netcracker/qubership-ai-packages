#!/usr/bin/env python3
"""Re-parse all downloaded Part 2 CI job logs with full support for Vitest project badges
(e.g. `FAIL   browser (chromium)  src/...`, `FAIL   unit  src/...`, `FAIL  apps/server/...`),
suite-level errors (`FAIL  path [ path ]`), node:test, cargo:test, and infra errors."""
import json
import re
from collections import Counter
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z\s?")

# Matches:
#   FAIL  src/foo.test.ts > a > b
#   FAIL   browser (chromium)  src/foo.browser.test.tsx > a > b
#   FAIL   unit  src/foo.test.ts [ src/foo.test.ts ]
FAIL_LINE_RE = re.compile(
    r"^\s*FAIL\s+(?:(?:browser\s*\([^)]+\)|unit|react|\[[^\]]+\])\s+)?(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)(?:\s+>\s+(.+)|\s+\[\s*\1\s*\])?$"
)
CROSS_LINE_RE = re.compile(
    r"^\s*[×✕]\s+(?:(?:browser\s*\([^)]+\)|unit|react|\[[^\]]+\])\s+)?(\S+\.(?:test|spec|story)\.[cm]?[jt]sx?)\s+>\s+(.+)$"
)

def parse_log(log_text: str):
    lines = [TS_RE.sub("", ANSI_RE.sub("", l)) for l in log_text.splitlines()]
    failed_tests = []
    seen = set()
    for i, line in enumerate(lines):
        m = FAIL_LINE_RE.match(line)
        if m:
            fpath = m.group(1)
            tname = (m.group(2) or "<suite-or-file-error>").strip()
            key = (fpath, tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+12)])
                failed_tests.append({"file": fpath, "test": tname, "snippet": ctx[:700]})
            continue
        m2 = CROSS_LINE_RE.match(line)
        if m2:
            fpath = m2.group(1)
            tname = re.sub(r"\s+\d+ms$", "", m2.group(2)).strip()
            key = (fpath, tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+10)])
                failed_tests.append({"file": fpath, "test": tname, "snippet": ctx[:700]})
            continue
        m3 = re.match(r"^\s*not ok \d+\s+-\s+(.+)$", line)
        if m3:
            tname = m3.group(1).strip()
            key = ("node:test", tname)
            if key not in seen:
                seen.add(key)
                ctx = "\n".join(lines[i+1:min(len(lines), i+8)])
                failed_tests.append({"file": "node:test", "test": tname, "snippet": ctx[:500]})
            continue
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

    err_lines = [l.strip() for l in lines if "##[error]" in l or "AssertionError" in l or "Test Files " in l or "Tests  " in l][:20]
    return failed_tests, infra_hints, err_lines

d = json.loads((OUT_DIR / "ci_failures_enriched.json").read_text())
for section in ["runs", "rerun_passed_runs"]:
    for r in d.get(section, []):
        for j in r.get("test_jobs_detail", []):
            lp = j.get("log_path")
            if lp and Path(lp).exists():
                txt = Path(lp).read_text(errors="replace")
                ft, hints, err_lines = parse_log(txt)
                j["failed_tests"] = ft[:30]
                j["failed_tests_total"] = len(ft)
                j["infra_hints"] = hints
                j["error_lines"] = err_lines

(OUT_DIR / "ci_failures_enriched.json").write_text(json.dumps(d, indent=2))

tf = [r for r in d["runs"] if r["has_test_job_failure"]]
p_pos = [r for r in tf if any(j["failed_tests"] for j in r["test_jobs_detail"])]
p_zero = [r for r in tf if not any(j["failed_tests"] for j in r["test_jobs_detail"])]
rr = d.get("rerun_passed_runs", [])
rr_pos = [r for r in rr if any(j["failed_tests"] for j in r["test_jobs_detail"])]

print(f"Final-failed test runs: {len(tf)} | parsed>0: {len(p_pos)} | parsed==0: {len(p_zero)}")
print("  parsed>0 by kind:", Counter(r["kind"] for r in p_pos))
print("  parsed==0 by kind:", Counter(r["kind"] for r in p_zero))
print("  parsed==0 failed steps:", Counter(tuple(j["failed_steps"]) for r in p_zero for j in r["test_jobs_detail"]).most_common(10))
print(f"Rerun-passed flake runs: {len(rr)} | parsed>0: {len(rr_pos)}")
print("  rerun by kind:", Counter(r["kind"] for r in rr))

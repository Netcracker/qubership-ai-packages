#!/usr/bin/env python3
"""Collect real PR commit profiles (PR number, date, changed files) on main from 2026-11-20 to tip
for Part 3 simulation (PR rate, changed-file distribution, related-test mapping)."""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
out = subprocess.check_output(
    ["git", "log", "--first-parent", "--since=2026-11-20", "--name-only",
     "--format=COMMIT\t%H\t%at\t%aI\t%s", "origin/main"],
    text=True,
    errors="replace",
)

commits = []
cur = None
for line in out.splitlines():
    if line.startswith("COMMIT\t"):
        if cur:
            commits.append(cur)
        parts = line.split("\t", 4)
        subj = parts[4] if len(parts) > 4 else ""
        m = re.search(r"\(#(\d+)\)", subj)
        cur = {
            "sha": parts[1],
            "ts": int(parts[2]),
            "date": parts[3],
            "day": parts[3][:10],
            "pr_number": int(m.group(1)) if m else None,
            "files": [],
        }
    elif cur is not None and line.strip():
        f = line.strip()
        if not f.startswith(".repos/"):
            cur["files"].append(f)
if cur:
    commits.append(cur)

# Separate full days pre (Nov 21..Dec 04 = 14 full days) and post (Dec 06..Dec 27 = 22 full days)
by_day = Counter(c["day"] for c in commits)
pre_days = [by_day[f"2026-11-{d:02d}"] for d in range(21, 31)] + [by_day[f"2026-12-{d:02d}"] for d in range(1, 5)]
post_days = [by_day[f"2026-12-{d:02d}"] for d in range(6, 28)]

def stats(arr):
    s = sorted(arr)
    return {
        "n_days": len(arr),
        "total": sum(arr),
        "mean_per_day": round(sum(arr) / len(arr), 2),
        "median_per_day": s[len(s)//2],
        "min": s[0],
        "max": s[-1],
    }

summary = {
    "total_commits_since_nov20": len(commits),
    "with_pr_number": sum(1 for c in commits if c["pr_number"] is not None),
    "pre_49319_rate_nov21_dec04": stats(pre_days),
    "post_49319_rate_dec06_dec27": stats(post_days),
    "by_day": dict(sorted(by_day.items())),
}
(RES / "data" / "pr_rate_stats.json").write_text(json.dumps(summary, indent=2))
# Save compact post-49319 PR profiles for Part 3 simulation
post_commits = [c for c in commits if c["date"] >= "2026-12-05T09:32:25Z"]
(RES / "data" / "pr_profiles_post49319.json").write_text(json.dumps(post_commits))
print(json.dumps(summary, indent=2))

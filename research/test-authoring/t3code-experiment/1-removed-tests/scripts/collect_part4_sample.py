#!/usr/bin/env python3
"""Collect a seeded random sample of 80 commits on main that edited existing tests
(modifying/deleting lines in existing test files, not pure additions)."""
import json
import random
import re
import subprocess
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
TEST_RE = re.compile(r"\.(?:test|spec|story)\.[cm]?[jt]sx?$|\.test\.(?:py|mjs|cjs)$")
PR49319 = "c4c0b716c2e144c3f8a0ddedd4dbe8a0d19fd616"

# Get all first-parent commits on origin/main from 2026-11-20 to origin/main
out = subprocess.check_output(
    ["git", "log", "--first-parent", "--since=2026-11-20", "--name-status",
     "--format=COMMIT\t%H\t%aI\t%s", "origin/main"],
    text=True,
    errors="replace",
)

candidates = []
cur = None
for line in out.splitlines():
    if line.startswith("COMMIT\t"):
        if cur and cur["modified_tests"]:
            candidates.append(cur)
        parts = line.split("\t", 3)
        cur = {
            "sha": parts[1],
            "date": parts[2],
            "subject": parts[3] if len(parts) > 3 else "",
            "modified_tests": [],
            "other_files": [],
        }
    elif cur is not None and "\t" in line:
        st, *rest = line.split("\t")
        fpath = rest[-1]
        if fpath.startswith(".repos/"):
            continue
        if st.startswith("M") and TEST_RE.search(fpath):
            cur["modified_tests"].append(fpath)
        else:
            cur["other_files"].append((st, fpath))
if cur and cur["modified_tests"]:
    candidates.append(cur)

# Exclude #49319 itself (mass deletion)
candidates = [c for c in candidates if c["sha"] != PR49319]
print(f"Total commits with M on test files (2026-11-20..tip, excl #49319): {len(candidates)}")

rng = random.Random(20261228)
rng.shuffle(candidates)

selected = []
skipped_pure_add = 0
for c in candidates:
    if len(selected) >= 80:
        break
    # Check diff on modified_tests to ensure at least one existing line was deleted/modified (not pure addition)
    diff = subprocess.check_output(
        ["git", "show", "--format=", "-U3", c["sha"], "--"] + c["modified_tests"],
        text=True,
        errors="replace",
    )
    has_minus = any(l.startswith("-") and not l.startswith("---") for l in diff.splitlines())
    if not has_minus:
        skipped_pure_add += 1
        continue
    body = subprocess.check_output(
        ["git", "show", "-s", "--format=%B", c["sha"]],
        text=True,
        errors="replace",
    ).strip()
    m = re.search(r"\(#(\d+)\)", c["subject"])
    pr_num = int(m.group(1)) if m else None
    period = "pre_49319" if c["date"] < "2026-12-05T09:32:25Z" else "post_49319"
    selected.append({
        "idx": len(selected) + 1,
        "sha": c["sha"],
        "date": c["date"],
        "period": period,
        "pr_number": pr_num,
        "url": f"https://github.com/pingdotgg/t3code/commit/{c['sha']}",
        "pr_url": f"https://github.com/pingdotgg/t3code/pull/{pr_num}" if pr_num else "",
        "subject": c["subject"],
        "commit_body": body,
        "modified_tests": c["modified_tests"],
        "other_files_count": len(c["other_files"]),
        "other_files_sample": [f"{st}:{fp}" for st, fp in c["other_files"][:25]],
        "test_diff": diff[:25000],
        "test_diff_truncated": len(diff) > 25000,
    })

out_path = RES / "data" / "part4_sample.json"
out_path.write_text(json.dumps({
    "seed": 20261228,
    "date_range": "2026-11-20..cd484708b0f",
    "population_M_test_commits": len(candidates),
    "skipped_pure_add_in_draw": skipped_pure_add,
    "sample_size": len(selected),
    "pre_49319_count": sum(1 for x in selected if x["period"] == "pre_49319"),
    "post_49319_count": sum(1 for x in selected if x["period"] == "post_49319"),
    "commits": selected,
}, indent=2))
print(f"Saved {len(selected)} commits to {out_path} (skipped {skipped_pure_add} pure-addition commits)")
print("Period split:", sum(1 for x in selected if x["period"] == "pre_49319"), "pre /", sum(1 for x in selected if x["period"] == "post_49319"), "post")

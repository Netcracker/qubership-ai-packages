#!/usr/bin/env python3
"""Extract exact PR numbers for all 66 PR runs in Part 2 from downloaded job logs (refs/pull/N/merge)
or GitHub /commits/<sha>/pulls API, then fetch real PR state, commits after head_sha, and followup diff files."""
import json
import re
import subprocess
import urllib.request
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
OUT_DIR = RES / "data" / "part2_ci"
token = subprocess.check_output(["gh", "auth", "token"], text=True).strip()

def gh_get(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        rem = int(resp.headers.get("X-RateLimit-Remaining", "5000"))
        return json.loads(resp.read().decode()), rem

items = json.loads((OUT_DIR / "part2_batch_pr.json").read_text())
rem = 3800
found_pr = 0
with_followup = 0

for item in items:
    pr_num = None
    # 1. Try parsing refs/pull/(\d+)/ from any job log
    for j in item.get("jobs", []):
        lp = OUT_DIR / "logs" / f"job_{j['job_id']}.log"
        if lp.exists():
            txt = lp.read_text(errors="replace")[:40000]
            m = re.search(r"(?:refs/)?pull/(\d+)", txt)
            if m:
                pr_num = int(m.group(1))
                break
    # 2. Fallback: API /commits/<sha>/pulls
    if pr_num is None and item.get("head_sha") and rem > 1800:
        try:
            pulls, rem = gh_get(f"repos/pingdotgg/t3code/commits/{item['head_sha']}/pulls")
            if pulls:
                pr_num = pulls[0]["number"]
        except Exception:
            pass
    item["resolved_pr_number"] = pr_num
    if pr_num and rem > 1800:
        found_pr += 1
        try:
            pr_info, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_num}")
            item["pr_state"] = pr_info.get("state")
            item["pr_merged"] = pr_info.get("merged")
            item["pr_merge_commit_sha"] = pr_info.get("merge_commit_sha")
            item["pr_title"] = pr_info.get("title")
            item["pr_url"] = pr_info.get("html_url")
            # Fetch PR commits
            cdata, rem = gh_get(f"repos/pingdotgg/t3code/pulls/{pr_num}/commits?per_page=100")
            shas = [(c["sha"], c["commit"]["message"].splitlines()[0][:140]) for c in cdata]
            item["pr_commits_count"] = len(shas)
            item["pr_all_commits_tail"] = shas[-5:]
            # Check if head_sha is in PR commits
            idx_m = [i for i, (s, _) in enumerate(shas) if s == item["head_sha"]]
            if idx_m:
                after = shas[idx_m[0]+1:]
                item["pr_commits_after_failure"] = after[:8]
                if after and rem > 1800:
                    comp, rem = gh_get(f"repos/pingdotgg/t3code/compare/{item['head_sha']}...{after[-1][0]}")
                    item["followup_diff_files"] = [
                        {"filename": f["filename"], "status": f["status"], "additions": f["additions"], "deletions": f["deletions"]}
                        for f in comp.get("files", [])[:40]
                    ]
                    item["followup_diff_total_files"] = len(comp.get("files", []))
                    with_followup += 1
                elif not after:
                    item["followup_diff_note"] = "head_sha_is_last_pr_commit"
            else:
                # Force-pushed or rebased! Compare head_sha to final PR head (or merge_commit_sha)
                target = pr_info.get("head", {}).get("sha") or pr_info.get("merge_commit_sha")
                item["followup_diff_note"] = "head_sha_force_pushed_or_rebased"
                if target and target != item["head_sha"] and rem > 1800:
                    try:
                        comp, rem = gh_get(f"repos/pingdotgg/t3code/compare/{item['head_sha']}...{target}")
                        item["followup_diff_files"] = [
                            {"filename": f["filename"], "status": f["status"], "additions": f["additions"], "deletions": f["deletions"]}
                            for f in comp.get("files", [])[:40]
                        ]
                        item["followup_diff_total_files"] = len(comp.get("files", []))
                        with_followup += 1
                    except Exception as e:
                        item["followup_diff_error"] = str(e)
        except Exception as e:
            item["pr_fetch_error"] = str(e)

out_path = OUT_DIR / "part2_batch_pr_fixed.json"
out_path.write_text(json.dumps(items, indent=2))
print(f"Resolved PRs: {found_pr}/{len(items)} | With real followup diff: {with_followup} | Merged: {sum(1 for x in items if x.get('pr_merged'))} | Unmerged: {sum(1 for x in items if x.get('pr_merged') is False)} | rem={rem}")

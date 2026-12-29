#!/usr/bin/env python3
"""Parse full suite JSON + TAP/unittest outputs from pre49319 and post49319,
compute exact deleted tests (file + fullName), detect moved/renamed tests,
flag baseline failures on pre49319, and generate the targeted file map for Part 1 checkpoints."""
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

RES = Path("/home/t3/research/2026-12-28-t3code-tests")
PRE_SHA = "70ec4c2d737917b35b24889435c2747e86301fc3"
POST_SHA = "c4c0b716c2e144c3f8a0ddedd4dbe8a0d19fd616"

def parse_run_dir(run_dir: Path, worktree_prefix: str):
    """Read all vitest *.json (excluding manifest.json) and nonvitest__*.log files directly from run_dir."""
    manifest = json.loads((run_dir / "manifest.json").read_text()) if (run_dir / "manifest.json").exists() else {}
    tests = []
    file_stats = {}
    occ_counter = Counter()
    norm_prefix = str(Path(worktree_prefix).resolve()) + "/"

    def pkg_from_json_name(name: str):
        stem = name[:-5]  # drop .json
        if stem.startswith("apps__server"):
            return "apps/server"
        if stem.startswith("apps__web__unit"):
            return "apps/web:unit"
        if stem.startswith("apps__web__browser"):
            return "apps/web:browser"
        return stem.replace("__", "/")

    for jpath in sorted(run_dir.glob("*.json")):
        if jpath.name in ("manifest.json", "overlay_info.json", "eval_summary.json", "eval_failures.json", "eval_file_errors.json"):
            continue
        if jpath.stat().st_size == 0:
            continue
        pkg = pkg_from_json_name(jpath.name)
        d = json.loads(jpath.read_text())
        for tr in d.get("testResults", []):
            fname = tr.get("name", "")
            rel = fname[len(norm_prefix):] if fname.startswith(norm_prefix) else fname
            f_dur_ms = (tr.get("endTime", 0) or 0) - (tr.get("startTime", 0) or 0)
            a_res = tr.get("assertionResults", [])
            file_stats[rel] = {
                "package": pkg,
                "status": tr.get("status"),
                "duration_ms": f_dur_ms,
                "num_tests": len(a_res),
                "message": (tr.get("message") or "")[:1000],
            }
            for ar in a_res:
                full_name = ar.get("fullName") or " ".join(ar.get("ancestorTitles", []) + [ar.get("title", "")])
                occ_counter[(rel, full_name)] += 1
                occ = occ_counter[(rel, full_name)]
                tests.append({
                    "file": rel,
                    "fullName": full_name,
                    "occurrence": occ,
                    "title": ar.get("title", ""),
                    "ancestorTitles": ar.get("ancestorTitles", []),
                    "status": ar.get("status"),
                    "duration_ms": ar.get("duration") or 0,
                    "package": pkg,
                    "failureMessages": [str(m or "")[:800] for m in (ar.get("failureMessages") or [])[:2]],
                })

    for lpath in sorted(run_dir.glob("nonvitest__*.log")):
        slug = lpath.name[len("nonvitest__"):-len(".log")]
        rel = slug.replace("__", "/")
        txt = lpath.read_text(errors="replace")
        is_py = rel.endswith(".py")
        file_stats[rel] = {
            "package": "_nonvitest",
            "status": "passed",
            "duration_ms": 0,
            "num_tests": 0,
            "message": "",
        }
        if not is_py:
            for line in txt.splitlines():
                m = re.match(r"^(ok|not ok)\s+\d+\s+-\s+(.+)$", line)
                if m:
                    st = "passed" if m.group(1) == "ok" else "failed"
                    if st == "failed":
                        file_stats[rel]["status"] = "failed"
                    name = m.group(2).strip()
                    occ_counter[(rel, name)] += 1
                    tests.append({
                        "file": rel,
                        "fullName": name,
                        "occurrence": occ_counter[(rel, name)],
                        "title": name,
                        "ancestorTitles": [],
                        "status": st,
                        "duration_ms": 0,
                        "package": "_nonvitest",
                        "failureMessages": [] if st == "passed" else [txt[-500:]],
                    })
                    file_stats[rel]["num_tests"] += 1
        else:
            for line in txt.splitlines():
                m = re.match(r"^(\S+\s+\([^)]+\))\s+\.\.\.\s+(ok|FAIL|ERROR|skipped.*)$", line)
                if m:
                    name = m.group(1).strip()
                    st = "passed" if m.group(2) == "ok" else ("skipped" if m.group(2).startswith("skipped") else "failed")
                    if st == "failed":
                        file_stats[rel]["status"] = "failed"
                    occ_counter[(rel, name)] += 1
                    tests.append({
                        "file": rel,
                        "fullName": name,
                        "occurrence": occ_counter[(rel, name)],
                        "title": name,
                        "ancestorTitles": [],
                        "status": st,
                        "duration_ms": 0,
                        "package": "_nonvitest",
                        "failureMessages": [] if st == "passed" else [txt[-500:]],
                    })
                    file_stats[rel]["num_tests"] += 1

    return tests, file_stats, manifest

def main():
    pre_dir = RES / "data" / "runs" / "pre49319_full"
    post_dir = RES / "data" / "runs" / "post49319_full"
    pre_tests, pre_files, pre_man = parse_run_dir(pre_dir, str(RES / "worktrees" / "pre49319"))
    post_tests, post_files, post_man = parse_run_dir(post_dir, str(RES / "worktrees" / "post49319"))

    print(f"Pre-49319:  {len(pre_tests)} tests across {len(pre_files)} files")
    print(f"Post-49319: {len(post_tests)} tests across {len(post_files)} files")

    # Build sets keyed by (file, fullName, occurrence)
    post_key_set = {(t["file"], t["fullName"], t["occurrence"]) for t in post_tests}
    # Also check moved/renamed tests: build a Counter of (fullName) added in post that didn't exist at the same file in pre
    pre_key_set = {(t["file"], t["fullName"], t["occurrence"]) for t in pre_tests}
    post_new_by_fullname = Counter()
    post_new_examples = defaultdict(list)
    for t in post_tests:
        if (t["file"], t["fullName"], t["occurrence"]) not in pre_key_set:
            post_new_by_fullname[t["fullName"]] += 1
            post_new_examples[t["fullName"]].append(t["file"])

    # Also get git diff status of files in #49319
    name_status = {}
    for line in (RES / "data" / "pr49319_name_status.tsv").read_text().splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            name_status[parts[-1]] = parts[0]

    deleted_all = []
    moved_or_renamed = []
    for t in pre_tests:
        k = (t["file"], t["fullName"], t["occurrence"])
        if k in post_key_set:
            continue
        # Check if same exact fullName appeared in post (moved/renamed file or occurrence shift)
        if post_new_by_fullname[t["fullName"]] > 0:
            post_new_by_fullname[t["fullName"]] -= 1
            moved_or_renamed.append({**t, "post_files_candidate": post_new_examples[t["fullName"]][:3]})
            continue
        f_st = name_status.get(t["file"], "UNTOUCHED_BY_49319")
        deleted_all.append({
            **t,
            "file_diff_status": f_st,
            "deletion_kind": "whole_file" if f_st == "D" else ("intra_file" if f_st == "M" else f"other:{f_st}"),
        })

    # Separate baseline passing vs baseline failing/skipped on pre49319
    deleted_passing = [t for t in deleted_all if t["status"] == "passed"]
    deleted_failed_baseline = [t for t in deleted_all if t["status"] == "failed"]
    deleted_skipped_baseline = [t for t in deleted_all if t["status"] not in ("passed", "failed")]

    # Also check files that failed to load on pre49319 (0 assertionResults, status == failed)
    pre_errored_files = {f: st for f, st in pre_files.items() if st["status"] == "failed" and st["num_tests"] == 0}

    print(f"Moved/renamed matches excluded from deleted: {len(moved_or_renamed)}")
    print(f"Total deleted tests: {len(deleted_all)}")
    print(f"  - Passed on pre49319 (eligible): {len(deleted_passing)}")
    print(f"  - Failed on pre49319 (excluded): {len(deleted_failed_baseline)}")
    print(f"  - Skipped/pending on pre49319 (excluded): {len(deleted_skipped_baseline)}")
    print(f"  - Whole-file deleted (passing): {sum(1 for t in deleted_passing if t['deletion_kind']=='whole_file')}")
    print(f"  - Intra-file deleted (passing): {sum(1 for t in deleted_passing if t['deletion_kind']=='intra_file')}")
    print(f"  - Other/untouched file diff?    {sum(1 for t in deleted_passing if t['deletion_kind'].startswith('other:'))}")
    print(f"Pre49319 file-load errors (0 tests): {len(pre_errored_files)}")

    # Build targeted files map for checkpoints (ONLY files that actually changed in #49319 AND have >=1 passing deleted test)
    pkg_files = defaultdict(set)
    for t in deleted_passing:
        if t["file_diff_status"] not in ("D", "M"):
            continue
        f = t["file"]
        pkg = t["package"]
        if pkg.startswith("apps/web:"):
            pkg = "apps/web"
        if pkg == "_nonvitest":
            pkg_files["_nonvitest"].add(f)
        else:
            rel_in_pkg = f[len(pkg)+1:] if f.startswith(pkg + "/") else f
            pkg_files[pkg].add(rel_in_pkg)

    files_map = {k: sorted(v) for k, v in sorted(pkg_files.items())}

    (RES / "data" / "baseline_pre49319_summary.json").write_text(json.dumps({
        "pre_total_tests": len(pre_tests),
        "pre_total_files": len(pre_files),
        "pre_passed": sum(1 for t in pre_tests if t["status"] == "passed"),
        "pre_failed": sum(1 for t in pre_tests if t["status"] == "failed"),
        "pre_skipped": sum(1 for t in pre_tests if t["status"] not in ("passed", "failed")),
        "pre_errored_files": pre_errored_files,
        "post_total_tests": len(post_tests),
        "post_total_files": len(post_files),
        "post_passed": sum(1 for t in post_tests if t["status"] == "passed"),
        "post_failed": sum(1 for t in post_tests if t["status"] == "failed"),
        "moved_or_renamed_count": len(moved_or_renamed),
        "deleted_total": len(deleted_all),
        "deleted_passing_eligible": len(deleted_passing),
        "deleted_failed_baseline_excluded": len(deleted_failed_baseline),
        "deleted_skipped_baseline_excluded": len(deleted_skipped_baseline),
        "deleted_whole_file_eligible": sum(1 for t in deleted_passing if t["deletion_kind"] == "whole_file"),
        "deleted_intra_file_eligible": sum(1 for t in deleted_passing if t["deletion_kind"] == "intra_file"),
        "deleted_other_diff_status": sum(1 for t in deleted_passing if t["deletion_kind"].startswith("other:")),
        "target_files_count": sum(len(v) for v in files_map.values()),
    }, indent=2))

    (RES / "data" / "pre49319_file_stats.json").write_text(json.dumps(pre_files, indent=2))
    (RES / "data" / "post49319_file_stats.json").write_text(json.dumps(post_files, indent=2))
    (RES / "data" / "deleted_tests_catalog.json").write_text(json.dumps({
        "deleted_eligible": deleted_passing,
        "deleted_failed_baseline": deleted_failed_baseline,
        "deleted_skipped_baseline": deleted_skipped_baseline,
        "moved_or_renamed": moved_or_renamed,
    }))
    (RES / "data" / "deleted_test_files_map.json").write_text(json.dumps(files_map, indent=2))
    print("Saved catalog and files map successfully!")

if __name__ == "__main__":
    main()

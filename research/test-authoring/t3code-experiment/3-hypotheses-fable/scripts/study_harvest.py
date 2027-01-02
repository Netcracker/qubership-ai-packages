#!/usr/bin/env python3
"""Harvest a completed Arm R run, verify isolation/product-integrity, save both
original and rewritten test sets, compute exact Vitest-executed added test counts/fullNames
(by diffing Vitest JSON against parent), static metrics (lines, mocks),
and run both test sets 3 times on unchanged after-PR product code (false alarms + timing)."""
import argparse
import difflib
import json
import os
import re
import shutil
import statistics
import subprocess
import time
from collections import Counter
from pathlib import Path

os.environ["TMPDIR"] = "/home/t3/tmp/fable-hyp/exp"

BASE = Path("/home/t3/research/2026-12-28-test-authoring-rewrite")
SCRIPTS = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/scripts")
DATA = BASE / "data"
MACHINE_RUN = str(SCRIPTS / "machine-run")
RUN_ISO = str(SCRIPTS / "run_isolated.sh")

TEST_FILE_RE = re.compile(r"\.(test|spec)\.(ts|tsx|js|jsx|mts|mjs|cjs)$")

MOCK_PATTERNS = {
    "vi_mock": re.compile(r"\bvi\.(?:mock|doMock)\s*\("),
    "vi_fn": re.compile(r"\bvi\.fn\s*\("),
    "vi_spyOn": re.compile(r"\bvi\.spyOn\s*\("),
    "layer_mock": re.compile(r"\bLayer\.mock\s*\("),
    "layer_succeed_effect": re.compile(r"\bLayer\.(?:succeed|effect|sync)\s*\("),
    "mock_impl": re.compile(r"\.(?:mockImplementation|mockReturnValue|mockResolvedValue|mockRejectedValue)\s*\("),
}

def count_mocks_in_text(text: str) -> dict:
    counts = {k: len(p.findall(text)) for k, p in MOCK_PATTERNS.items()}
    counts["strict_mock_total"] = counts["vi_mock"] + counts["vi_fn"] + counts["vi_spyOn"] + counts["layer_mock"] + counts["mock_impl"]
    counts["all_double_total"] = counts["strict_mock_total"] + counts["layer_succeed_effect"]
    return counts

def added_lines_from_diff(old_text: str, new_text: str) -> str:
    diff = difflib.unified_diff(old_text.splitlines(), new_text.splitlines(), lineterm="", n=0)
    added = [ln[1:] for ln in diff if ln.startswith("+") and not ln.startswith("+++")]
    return "\n".join(added)

def unified_diff_text(old_text: str, new_text: str, rel: str) -> str:
    return "\n".join(difflib.unified_diff(
        old_text.splitlines(), new_text.splitlines(),
        fromfile=f"a/{rel}", tofile=f"b/{rel}", lineterm=""
    )) + "\n"

def verify_product_unchanged(run_dir: Path) -> list:
    repo = run_dir / "repo"
    after_dir = run_dir / "after_pr_product"
    before_dir = run_dir / "before_pr_product"
    manifest = json.loads((before_dir / "manifest.json").read_text())
    issues = []
    for rel in manifest["added"] + manifest["modified"]:
        expected = (after_dir / rel).read_bytes()
        actual_p = repo / rel
        if not actual_p.exists():
            issues.append(f"MISSING product file: {rel}")
        elif actual_p.read_bytes() != expected:
            issues.append(f"MODIFIED product file: {rel}")
    for rel in manifest["deleted"]:
        if (repo / rel).exists():
            issues.append(f"RESTORED deleted product file: {rel}")
    return issues

def pkg_of(rel: str) -> tuple[str, str]:
    parts = Path(rel).parts
    pkg = str(Path(parts[0]) / parts[1])
    inner = str(Path(*parts[2:]))
    return pkg, inner

def run_vitest_json(repo: Path, rel_files: list[str], out_json: Path, label: str):
    """Run Vitest on repo-relative test files (grouped by package) and return merged stats + fullNames."""
    by_pkg = {}
    for rf in rel_files:
        if not (repo / rf).exists():
            continue
        pkg, inner = pkg_of(rf)
        by_pkg.setdefault(pkg, []).append(inner)

    all_passed = True
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    failed_names = []
    all_test_records = []  # list of {file, fullName, title, status, duration_ms}
    total_wall_ms = 0.0
    per_pkg = []

    for pkg, inners in by_pkg.items():
        groups = []
        if pkg == "apps/web":
            bf = [x for x in inners if ".browser.test." in x]
            uf = [x for x in inners if ".browser.test." not in x]
            if uf: groups.append((["--project", "unit"], uf, "unit"))
            if bf: groups.append((["--project", "browser"], bf, "browser"))
        else:
            groups.append(([], inners, "default"))

        for extra, files_g, gname in groups:
            jpath = out_json.with_suffix(f".{pkg.replace('/','_')}_{gname}.json")
            if jpath.exists():
                jpath.unlink()
            cmd = [
                "python3", MACHINE_RUN, "--label", label, "--",
                "timeout", "-k", "15", "300", RUN_ISO,
                "vp", "test", "run", "--maxWorkers=4", "--testTimeout=20000", "--hookTimeout=20000",
                "--reporter=json", f"--outputFile={jpath}",
            ] + extra + files_g
            t0 = time.monotonic()
            proc = subprocess.run(cmd, cwd=str(repo / pkg), capture_output=True, text=True)
            wall_ms = round((time.monotonic() - t0) * 1000.0, 1)
            total_wall_ms += wall_ms
            if proc.returncode != 0:
                all_passed = False
            g_tot = g_pass = g_fail = 0
            g_fail_names = []
            test_dur_ms = 0.0
            if jpath.exists() and jpath.stat().st_size > 0:
                data = json.loads(jpath.read_text())
                for tr in data.get("testResults", []):
                    tname_path = tr.get("name") or ""
                    try:
                        rel_f = str(Path(tname_path).relative_to(repo))
                    except Exception:
                        rel_f = tname_path
                    for a in tr.get("assertionResults", []):
                        g_tot += 1
                        dur = float(a.get("duration") or 0.0)
                        test_dur_ms += dur
                        fn = a.get("fullName") or a.get("title") or ""
                        st = a.get("status") or ""
                        all_test_records.append({
                            "file": rel_f,
                            "fullName": fn,
                            "title": a.get("title") or "",
                            "status": st,
                            "duration_ms": round(dur, 2),
                        })
                        if st == "passed":
                            g_pass += 1
                        elif st == "failed":
                            g_fail += 1
                            g_fail_names.append(fn)
                    if tr.get("status") == "failed" and not tr.get("assertionResults"):
                        all_passed = False
                        g_fail_names.append(f"FILE_ERROR: {(tr.get('message') or '')[:300]}")
            else:
                all_passed = False
                g_fail_names.append(f"NO_JSON rc={proc.returncode}: {(proc.stderr + proc.stdout)[-300:]}")
            total_tests += g_tot
            passed_tests += g_pass
            failed_tests += g_fail
            failed_names.extend(g_fail_names)
            per_pkg.append({
                "pkg": pkg, "group": gname, "rc": proc.returncode,
                "wall_ms": wall_ms, "test_dur_ms": round(test_dur_ms, 1),
                "total": g_tot, "passed": g_pass, "failed": g_fail,
            })

    return {
        "all_passed": all_passed,
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "failed_names": failed_names,
        "all_tests": all_test_records,
        "wall_ms": round(total_wall_ms, 1),
        "per_pkg": per_pkg,
    }

def diff_added_tests(after_run: dict, parent_run: dict | None) -> list[dict]:
    """Return the exact multiset difference of tests executed in after_run minus parent_run."""
    parent_counts = Counter()
    if parent_run:
        for t in parent_run.get("all_tests", []):
            parent_counts[(t["file"], t["fullName"])] += 1
    added = []
    seen = Counter()
    for t in after_run.get("all_tests", []):
        k = (t["file"], t["fullName"])
        seen[k] += 1
        if seen[k] > parent_counts[k]:
            added.append(t)
    return added

def harvest_slot(pr_entry: dict, run_dir: Path, model: str, out_base: Path, repeat_runs: int = 3):
    slot = pr_entry["slot_id"]
    pr = pr_entry["pr"]
    parent = pr_entry["parent"]
    sha = pr_entry["sha"]
    repo = run_dir / "repo"

    prod_issues = verify_product_unchanged(run_dir)
    summary_path = run_dir / "arm_r_summary.json"
    summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}

    cand_rel = set(summary.get("test_files_touched") or []) | set(pr_entry["test_files"])
    touched_pkgs = {pkg_of(f)[0] for f in pr_entry["test_files"] + pr_entry["prod_files"]}
    parent_tree = set(
        subprocess.check_output(["git", "ls-tree", "-r", "--name-only", parent]).decode("utf-8", errors="replace").splitlines()
    )
    for pkg in touched_pkgs:
        pdir = repo / pkg
        if not pdir.exists():
            continue
        for p in pdir.rglob("*"):
            if p.is_file() and "node_modules" not in p.parts and TEST_FILE_RE.search(p.name):
                rel = str(p.relative_to(repo))
                if rel not in parent_tree:
                    cand_rel.add(rel)

    rewrite_files = []
    rewrite_added_blobs = []
    rewrite_full_blobs = []
    rewrite_patches = []
    for rel in sorted(cand_rel):
        fp = repo / rel
        if not fp.exists():
            continue
        new_txt = fp.read_text(encoding="utf-8", errors="replace")
        old_txt = subprocess.check_output(["git", "show", f"{parent}:{rel}"]).decode("utf-8", errors="replace") if rel in parent_tree else ""
        if new_txt != old_txt:
            rewrite_files.append(rel)
            rewrite_added_blobs.append(added_lines_from_diff(old_txt, new_txt))
            rewrite_full_blobs.append(new_txt)
            rewrite_patches.append(unified_diff_text(old_txt, new_txt, rel))

    rw_dir = out_base / "arm_r" / "outputs" / f"{slot}_{model}"
    if rw_dir.exists():
        shutil.rmtree(rw_dir)
    (rw_dir / "files").mkdir(parents=True)
    for rel in rewrite_files:
        dst = rw_dir / "files" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / rel, dst)
    (rw_dir / "rewrite.patch").write_text("\n".join(rewrite_patches))
    if summary_path.exists():
        shutil.copy2(summary_path, rw_dir / "arm_r_summary.json")

    orig_dir = out_base / "arm_r" / "originals" / slot
    (orig_dir / "files").mkdir(parents=True, exist_ok=True)
    orig_files = list(pr_entry["test_files"])
    orig_added_blobs = []
    orig_full_blobs = []
    orig_patches = []
    for rel in orig_files:
        new_txt = subprocess.check_output(["git", "show", f"{sha}:{rel}"]).decode("utf-8", errors="replace")
        old_txt = subprocess.check_output(["git", "show", f"{parent}:{rel}"]).decode("utf-8", errors="replace") if rel in parent_tree else ""
        dst = orig_dir / "files" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(new_txt)
        orig_added_blobs.append(added_lines_from_diff(old_txt, new_txt))
        orig_full_blobs.append(new_txt)
        orig_patches.append(unified_diff_text(old_txt, new_txt, rel))
    (orig_dir / "original.patch").write_text("\n".join(orig_patches))

    # 1. Run Rewrite 3x on after-PR product (already in repo)
    rw_runs = []
    if rewrite_files:
        for i in range(1, repeat_runs + 1):
            rw_runs.append(run_vitest_json(repo, rewrite_files, rw_dir / f"run{i}.json", f"harvest-rw-{slot}-r{i}"))

    # 2. Run Rewrite on before-PR product (--base)
    rw_base_run = None
    if rewrite_files:
        subprocess.run(["python3", str(run_dir / "_swap_product.py"), "to-base"], check=True)
        try:
            rw_base_run = run_vitest_json(repo, rewrite_files, rw_dir / "run_base.json", f"harvest-rw-base-{slot}")
        finally:
            subprocess.run(["python3", str(run_dir / "_swap_product.py"), "restore"], check=True)

    # 3. Revert test files to parent and run parent baseline ONCE (for exact Vitest test count diff!)
    all_touched = sorted(set(rewrite_files) | set(orig_files))
    parent_existing = [f for f in all_touched if f in parent_tree]
    for rel in all_touched:
        fp = repo / rel
        if rel in parent_tree:
            fp.write_bytes(subprocess.check_output(["git", "show", f"{parent}:{rel}"]))
        elif fp.exists():
            fp.unlink()

    parent_run = None
    if parent_existing:
        # Run parent tests on parent product so existing tests pass cleanly and emit full assertion list
        subprocess.run(["python3", str(run_dir / "_swap_product.py"), "to-base"], check=True)
        try:
            parent_run = run_vitest_json(repo, parent_existing, rw_dir / "run_parent_baseline.json", f"harvest-par-{slot}")
        finally:
            subprocess.run(["python3", str(run_dir / "_swap_product.py"), "restore"], check=True)

    # 4. Overlay Original test files, run 3x on after-PR + 1x on before-PR
    for rel in orig_files:
        dst = repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(orig_dir / "files" / rel, dst)

    orig_runs = []
    for i in range(1, repeat_runs + 1):
        orig_runs.append(run_vitest_json(repo, orig_files, orig_dir / f"run{i}.json", f"harvest-orig-{slot}-r{i}"))

    orig_base_run = None
    subprocess.run(["python3", str(run_dir / "_swap_product.py"), "to-base"], check=True)
    try:
        orig_base_run = run_vitest_json(repo, orig_files, orig_dir / "run_base.json", f"harvest-orig-base-{slot}")
    finally:
        subprocess.run(["python3", str(run_dir / "_swap_product.py"), "restore"], check=True)

    # Restore rewrite files back into repo cleanly
    for rel in orig_files:
        fp = repo / rel
        if rel in parent_tree:
            fp.write_bytes(subprocess.check_output(["git", "show", f"{parent}:{rel}"]))
        elif fp.exists():
            fp.unlink()
    for rel in rewrite_files:
        dst = repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(rw_dir / "files" / rel, dst)

    # Exact Vitest-executed added test cases
    rw_added_exec = diff_added_tests(rw_runs[0], parent_run) if rw_runs else []
    orig_added_exec = diff_added_tests(orig_runs[0], parent_run) if orig_runs else []

    rw_added_str = "\n".join(rewrite_added_blobs)
    orig_added_str = "\n".join(orig_added_blobs)

    rw_static = {
        "files": rewrite_files,
        "added_lines": len(rw_added_str.splitlines()) if rw_added_str else 0,
        "added_tests_exact": len(rw_added_exec),
        "added_test_fullnames": [t["fullName"] for t in rw_added_exec],
        "added_test_titles": [t["title"] for t in rw_added_exec],
        "added_test_dur_ms": round(sum(t["duration_ms"] for t in rw_added_exec), 2),
        "mocks_in_added": count_mocks_in_text(rw_added_str),
        "mocks_in_full_files": count_mocks_in_text("\n".join(rewrite_full_blobs)),
        "has_browser_test": any(".browser.test." in f for f in rewrite_files),
    }
    orig_static = {
        "files": orig_files,
        "added_lines": len(orig_added_str.splitlines()) if orig_added_str else 0,
        "added_tests_exact": len(orig_added_exec),
        "added_test_fullnames": [t["fullName"] for t in orig_added_exec],
        "added_test_titles": [t["title"] for t in orig_added_exec],
        "added_test_dur_ms": round(sum(t["duration_ms"] for t in orig_added_exec), 2),
        "mocks_in_added": count_mocks_in_text(orig_added_str),
        "mocks_in_full_files": count_mocks_in_text("\n".join(orig_full_blobs)),
        "has_browser_test": any(".browser.test." in f for f in orig_files),
    }

    def slim_runs(runs):
        return [{k: v for k, v in r.items() if k != "all_tests"} for r in runs]

    meta = {
        "slot_id": slot,
        "pr": pr,
        "model": model,
        "product_integrity_ok": len(prod_issues) == 0,
        "product_integrity_issues": prod_issues,
        "summary_exists": summary_path.exists(),
        "needs_product_change": summary.get("needs_product_change_for_testability", {}),
        "rewrite_static": rw_static,
        "original_static": orig_static,
        "rewrite_runs_3x": slim_runs(rw_runs),
        "rewrite_false_alarms": sum(1 for r in rw_runs if not r["all_passed"]),
        "rewrite_median_wall_ms": statistics.median([r["wall_ms"] for r in rw_runs]) if rw_runs else None,
        "rewrite_base_red": (not rw_base_run["all_passed"]) if rw_base_run else None,
        "rewrite_base_failed_count": rw_base_run["failed_tests"] if rw_base_run else None,
        "original_runs_3x": slim_runs(orig_runs),
        "original_false_alarms": sum(1 for r in orig_runs if not r["all_passed"]),
        "original_median_wall_ms": statistics.median([r["wall_ms"] for r in orig_runs]) if orig_runs else None,
        "original_base_red": (not orig_base_run["all_passed"]) if orig_base_run else None,
        "original_base_failed_count": orig_base_run["failed_tests"] if orig_base_run else None,
    }
    (rw_dir / "harvest_meta.json").write_text(json.dumps(meta, indent=2))
    return meta

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()

    doc = json.loads((DATA / "sample_fixed.json").read_text())
    all_items = {x["slot_id"]: x for x in doc["pilot"] + doc["main"]}
    meta = harvest_slot(all_items[args.slot], Path(args.run_dir), args.model, BASE, repeat_runs=args.repeats)
    print(json.dumps({
        "slot": meta["slot_id"], "pr": meta["pr"], "model": meta["model"],
        "prod_ok": meta["product_integrity_ok"],
        "orig_tests": meta["original_static"]["added_tests_exact"],
        "rw_tests": meta["rewrite_static"]["added_tests_exact"],
        "orig_lines": meta["original_static"]["added_lines"],
        "rw_lines": meta["rewrite_static"]["added_lines"],
        "orig_mocks": meta["original_static"]["mocks_in_added"]["strict_mock_total"],
        "rw_mocks": meta["rewrite_static"]["mocks_in_added"]["strict_mock_total"],
        "orig_fa": meta["original_false_alarms"],
        "rw_fa": meta["rewrite_false_alarms"],
        "orig_base_red": meta["original_base_red"],
        "rw_base_red": meta["rewrite_base_red"],
    }, indent=2))

if __name__ == "__main__":
    main()

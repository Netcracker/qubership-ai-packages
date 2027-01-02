#!/usr/bin/env python3
"""Write results/go_runs.csv: one row per run on the Go task, with the probe for the unhandled case."""
import csv, glob, json
from pathlib import Path

O = Path("/home/t3/research/2026-12-29-skill-hypotheses-fable/results")
BASE_LEAF = 24
rows = []
for f in sorted(glob.glob(str(O / "go" / "*.json"))):
    r = json.load(open(f))
    p = O / "go_probe" / (r["run_id"] + ".json")
    pr = json.load(open(p)) if p.exists() else {}
    d, k = r.get("diff_mutants") or {}, r.get("pkg_mutants") or {}
    rows.append({"run_id": r["run_id"], "model": r["model"], "arm": r["arm"], "leaf_tests": r["leaf_tests"],
                 "leaf_tests_added": r["leaf_tests"] - BASE_LEAF, "failed": len(r["leaf_failed"]),
                 "test_lines_added": r["test_lines_added"], "test_lines_deleted": r["test_lines_deleted"],
                 "diff_mutants": d.get("total", ""), "diff_killed": d.get("killed", ""),
                 "pkg_mutants": k.get("total", ""), "pkg_killed": k.get("killed", ""),
                 "product_changed": len(r["product_changed"]),
                 "asserts_silent_read": len(pr.get("failed_on_later_fix", [])) if pr else "",
                 "test_asserting_silent_read": " ".join(pr.get("failed_on_later_fix", []))})
with open(O / "go_runs.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in sorted(rows, key=lambda r: (r["model"], r["arm"])):
    print(r["model"], r["arm"], r["run_id"], "tests +%d" % r["leaf_tests_added"], "lines +%d -%d" % (r["test_lines_added"], r["test_lines_deleted"]),
          "diff %s/%s" % (r["diff_killed"], r["diff_mutants"]), "pkg %s/%s" % (r["pkg_killed"], r["pkg_mutants"]), "silent-read", r["asserts_silent_read"])
